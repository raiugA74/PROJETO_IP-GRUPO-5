import pygame

from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WINDOW_TITLE,
    WORLD_LIGHT, WORLD_SHADOW, BG_LIGHT, BG_SHADOW,
    PLAYER_LIGHT, PLAYER_SHADOW,
    LEVEL_WIDTH, LEVEL_HEIGHT
)
from classes.player import Player                    # a classe do jogador
from classes.scoreboard import Scoreboard            # a classe do placar
from classes.collectible import collect_touching     # coleta de itens
from classes.camera import Camera                    # camera que se move
from levels.level import Level                       # a classe da fase
from classes.sprite_sheet import PlayerAnimator      # animação do jogador
from audio import AudioManager                       # sons do jogo
import menu
from save_manager import salvar_jogo

def bind_pressionado(bind, keys=None, mouse_pressed=None, evento=None):
    if not (isinstance(bind, tuple) and len(bind) == 2):
        return False

    tipo, codigo = bind

    if evento is not None:
        if tipo == "key" and evento.type == pygame.KEYDOWN:
            return evento.key == codigo
        if tipo == "mouse" and evento.type == pygame.MOUSEBUTTONDOWN:
            return evento.button == codigo
        return False

    if tipo == "key" and keys is not None:
        return bool(keys[codigo])

    if tipo == "mouse" and mouse_pressed is not None:
        idx = codigo - 1
        if 0 <= idx < len(mouse_pressed):
            return bool(mouse_pressed[idx])

    return False

class Game:
    def __init__(self):
        pygame.init()  # liga o PyGame e inicia o jogo
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))  # cria a janela
        pygame.display.set_caption(WINDOW_TITLE)  # define o título da janela
        self.clock = pygame.time.Clock()  # controla a velocidade do jogo

        self.som_clique = pygame.mixer.Sound("assets/sounds/click.wav")  # carrega o som de clique
        self.som_clique.set_volume(0.5)  # define o volume do som de clique (0.0 a 1.0)

        self.volume_atual = 0.5  # variáveis do áudio fora do while
        self.mudo = False

        self.level = Level(1)  # carrega a Fase 1
        spawn_x, spawn_y = self.level.player_spawn
        self.player = Player(spawn_x, spawn_y)  # cria o jogador no canto esquerdo sobre o chão
        self.animador = PlayerAnimator()        # sprite do jogador (parado/andando)
        self.audio = AudioManager()             # gerenciador de sons

        self.current_world = WORLD_LIGHT  # começa no mundo da Luz

        self.camera = Camera()
        self.mundo_surface = pygame.Surface((LEVEL_WIDTH, LEVEL_HEIGHT))  # a camera movel

        self.font = pygame.font.SysFont("arial", 22)  # fonte do placar
        self.scoreboard = Scoreboard()                # placar com a contagem por tipo

        self.estado = "menu"  # menu do jogo
        self.menu_image = pygame.image.load("assets/images/menu.png")          # carrega a imagem do menu
        self.opções_image = pygame.image.load("assets/images/opções.png")      # carrega a imagem da tela de opções
        self.controle_image = pygame.image.load("assets/images/controle.png")  # carrega a imagem da tela de controle
        self.som_image = pygame.image.load("assets/images/som.png")            # carrega a imagem da tela de som

        # retângulos dos botões do menu (posição e tamanho)
        self.rect_novo_jogo = pygame.Rect(550, 505, 181, 37)
        self.rect_continuar = pygame.Rect(545, 552, 190, 31)
        self.rect_opcoes = pygame.Rect(577, 595, 125, 38)
        self.rect_sair = pygame.Rect(602, 643, 78, 30)

        self.botoes_menu = [self.rect_novo_jogo, self.rect_continuar, self.rect_opcoes, self.rect_sair]
        self.botao_pressionado = None  # botão que está sendo pressionado no momento

        self.particulas_menu = []  # cada item: [x, y, vx, vy, alpha]

        self.running = True

        self.binds = {
            "tras": ("key", pygame.K_a),
            "frente": ("key", pygame.K_d),
            "pular": ("key", pygame.K_SPACE),
            "tema": ("key", pygame.K_e),
        }

        self.tempo_jogo = 0.0
    
    def aplicar_audio(self):  # função definida fora e antes do while
        volume_efetivo = 0.0 if self.mudo else self.volume_atual
        self.som_clique.set_volume(volume_efetivo)
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.set_volume(volume_efetivo)

    def reiniciar_coletaveis(self):
        # coletáveis voltam ao cenário e o placar zera
        self.scoreboard.reset()
        self.level.reset_collectibles()

    def respawnar(self):
        # leva o jogador de volta ao ponto de respawn, sem perder o progresso
        self.player.respawnar()                        # posição, velocidade de queda e invulnerabilidade
        self.current_world = WORLD_LIGHT               # volta ao mundo da Luz
        self.animador.olhando_esquerda = False         # renasce olhando para a direita, no sentido da fase até então
        self.animador.ultimo_x = self.player.rect.x    # o teleporte não conta como "andou para a esquerda"
        self.camera.update(self.player.rect, suave=False)

    def perder_vida(self):
        if self.player.tomar_dano():   # perde 1 vida e vê se ainda restam
            self.respawnar()           # volta ao ponto de respawn
        else:
            self.estado = "game_over"  # fim de jogo quando acabarem as vidas

    def reiniciar_partida(self):
        # começa tudo do zero: vidas, danos e posição
        self.player.reiniciar_vidas()                        # vidas e danos voltam ao início
        self.reiniciar_coletaveis()
        self.player.respawn_point = self.level.player_spawn  # onde o jogador renasce
        self.tempo_jogo = 0.0
        self.respawnar()
        self.estado = "jogo"

    def run(self):
        while self.running:  # loop principal: repete até fechar a janela

            if self.estado == "menu":
                menu.tela_menu(self)

            elif self.estado == "opções":
                menu.tela_opcoes(self)

            elif self.estado == "som":
                menu.tela_som(self)

            elif self.estado == "controle":
                menu.tela_controle(self)

            elif self.estado == "game_over":
                menu.tela_game_over(self)

            elif self.estado == "jogo":
                self.tela_jogo()

    def tela_jogo(self):
        # 1. Eventos: o que o jogador fez?
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                salvar_jogo(self)
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.som_clique.play()
                self.estado_anterior = "jogo"
                self.estado = "opções"
            elif bind_pressionado(self.binds["tema"], evento=event):
                novo = WORLD_SHADOW if self.current_world == WORLD_LIGHT else WORLD_LIGHT
                if self.player.preso_no_mundo(self.level.platforms, novo):
                    self.perder_vida()
                else:
                    self.current_world = novo

        # 2. Atualizar: movimento do jogador
        self.player.update(
            pygame.key.get_pressed(),
            self.level.platforms,
            self.current_world,
            self.binds,
            pygame.mouse.get_pressed(),
        )

        collect_touching(self.player.rect, self.level.collectibles, self.scoreboard)  # coleta itens que o jogador toca

        for enemy in self.level.enemies:  # passa por cada inimigo e espinho da fase
            enemy.update()                # inimigo dá um passo (espinho não faz nada)

        self.player.atualizar_invulnerabilidade()  # diminui 1 por quadro (60 = 1 segundo)

        tocou = any(e.hits(self.player, self.current_world) for e in self.level.enemies)  # algo perigoso encostou
        if tocou and not self.player.invulneravel():  # encostou e já passou o tempo de espera
            self.perder_vida()                      # perde 1 vida, renasce ou fim de jogo

        self.camera.update(self.player.rect)  # camera segue o jogador

        # 3. Cor da tela e animação do jogador conforme o mundo
        if self.current_world == WORLD_LIGHT:
            bg_color = BG_LIGHT
            self.player.color = PLAYER_LIGHT
        else:
            bg_color = BG_SHADOW
            self.player.color = PLAYER_SHADOW

        self.animador.update(self.player, self.current_world)  # escolhe a animação (parado ou andando)

        # 4. Desenhar
        self.mundo_surface.fill(bg_color)                        # pinta o fundo no "mundo inteiro" (3000 px), não só na tela
        self.level.draw(self.mundo_surface, self.current_world, self.camera.x)  # fundo (segue a câmera) e plataformas

        for item in self.level.collectibles:  # desenha os coletáveis no mundo inteiro
            item.draw(self.mundo_surface)

        for enemy in self.level.enemies:                        # passa por cada inimigo e espinho
            enemy.draw(self.mundo_surface, self.current_world)  # desenha no mundo inteiro

        if self.player.hit_timer == 0 or (self.player.hit_timer // 5) % 2 == 0:  # pisca enquanto está invulnerável
            self.animador.draw(self.mundo_surface, self.player)    # desenha o jogador no mundo inteiro

        # recorta só a parte que a câmera enxerga (um retângulo do tamanho da tela)
        area = pygame.Rect(int(self.camera.x), int(self.camera.y), SCREEN_WIDTH, SCREEN_HEIGHT)
        self.screen.blit(self.mundo_surface, (0, 0), area)  # cola esse recorte na tela, começando no canto (0, 0)

        self.scoreboard.draw(self.screen, self.font)  # placar direto na tela, por isso fica parado (não anda com a câmera)

        # vidas no canto direito como contador numérico (talvez três corações representem melhor)
        texto_vidas = self.font.render(f"Vidas: {self.player.vidas}", True, (255, 255, 255))
        self.screen.blit(texto_vidas, (SCREEN_WIDTH - 140, 10))

        # Formata o tempo em MM:SS
        segundos_totais = int(self.tempo_jogo)
        minutos = segundos_totais // 60
        segundos = segundos_totais % 60
        texto_tempo = self.font.render(f"Tempo: {minutos:02d}:{segundos:02d}", True, (255, 255, 255))
        self.screen.blit(texto_tempo, (SCREEN_WIDTH - 140, 38))     
        pygame.display.flip()

        self.clock.tick(FPS)  # limita a 60 quadros por segundo
        self.tempo_jogo += 1.0 / FPS