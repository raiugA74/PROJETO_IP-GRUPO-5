import pygame

from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WINDOW_TITLE,
    WORLD_LIGHT, WORLD_SHADOW, BG_LIGHT, BG_SHADOW,
    PLAYER_LIGHT, PLAYER_SHADOW,
    LEVEL_WIDTH, LEVEL_HEIGHT, ULTIMA_FASE,
    MAX_VIDAS, PENUMBRA_DURATION, SHIELD_DURATION, PLAT_LIGHT, PLAT_SHADOW
)
from classes.player import Player                    # a classe do jogador
from classes.scoreboard import Scoreboard            # a classe do placar
from classes.collectible import collect_touching     # coleta de itens
from classes.camera import Camera                    # camera que se move
from levels.level import Level                       # a classe da fase
from classes.sprite_sheet import PlayerAnimator      # animação do jogador
from audio import AudioManager                       # sons do jogo
from levels.level_art import tema                   # desenho dos contornos do outro mundo (quando coleta a penumbra)
from interface import menu  # Módulo das telas de menu, opções, som, controle e game over
from interface import telas # tela final de vitória
from interface.save_manager import salvar_jogo  # Função para salvar o progresso do jogo
from interface import story  # Módulo da tela de história e narrativa do jogo
from interface.imagens import carregar_fundo  # Fundos das telas ajustados sem distorcer


def bind_pressionado(bind, keys=None, mouse_pressed=None, evento=None):  # Verifica se uma ação (tecla/mouse) foi ativada
    if not (isinstance(bind, tuple) and len(bind) == 2):  # Garante que o bind seja uma tupla (tipo, código)
        return False  # Retorna falso se o formato for inválido

    tipo, codigo = bind  # Separa o tipo de entrada ("key" ou "mouse") e o código

    if evento is not None:  # Verifica evento pontual (apertou agora)
        if tipo == "key" and evento.type == pygame.KEYDOWN:  # Tecla pressionada no evento
            return evento.key == codigo  # Verdadeiro se for a tecla configurada
        if tipo == "mouse" and evento.type == pygame.MOUSEBUTTONDOWN:  # Botão do mouse pressionado no evento
            return evento.button == codigo  # Verdadeiro se for o botão configurado
        return False  # Outro tipo de evento não ativa

    if tipo == "key" and keys is not None:  # Verifica estado contínuo do teclado
        return bool(keys[codigo])  # Verdadeiro se a tecla está segurada

    if tipo == "mouse" and mouse_pressed is not None:  # Verifica estado contínuo do mouse
        idx = codigo - 1  # Ajusta índice (botão 1 vira índice 0)
        if 0 <= idx < len(mouse_pressed):  # Garante índice dentro do limite
            return bool(mouse_pressed[idx])  # Verdadeiro se o botão está segurado

    return False  # Nenhuma condição satisfeita


class Game:  # Classe principal que gerencia o jogo e seus estados
    def __init__(self):  # Inicializa recursos, entidades e estados iniciais
        pygame.init()  # liga o PyGame e inicia o jogo
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))  # cria a janela
        pygame.display.set_caption(WINDOW_TITLE)  # define o título da janela
        self.clock = pygame.time.Clock()  # controla a velocidade do jogo

        self.som_clique = pygame.mixer.Sound("assets/sounds/click.wav")  # carrega o som de clique
        self.som_clique.set_volume(0.5)  # define o volume do som de clique (0.0 a 1.0)

        self.volume_atual = 0.5  # variáveis do áudio fora do while
        self.mudo = False  # Indica se o áudio está mutado

        self.level = Level(1)  # carrega a Fase 1
        spawn_x, spawn_y = self.level.player_spawn  # Obtém coordenadas iniciais do jogador na fase
        self.player = Player(spawn_x, spawn_y)  # cria o jogador no canto esquerdo sobre o chão
        self.animador = PlayerAnimator()        # sprite do jogador (parado/andando)
        self.audio = AudioManager()             # gerenciador de sons

        self.current_world = WORLD_LIGHT  # começa no mundo da Luz

        self.camera = Camera()  # Instancia a câmera do jogo
        self.mundo_surface = pygame.Surface((LEVEL_WIDTH, LEVEL_HEIGHT))  # a camera movel

        self.font = pygame.font.SysFont("palatinolinotype", 22)  # fonte do placar
        self.scoreboard = Scoreboard()                # placar com a contagem por tipo

        self.estado = "menu"  # menu do jogo
        self.menu_image = carregar_fundo("assets/images/telas/menu.png")          # carrega a imagem do menu
        self.opções_image = carregar_fundo("assets/images/telas/opções.png")      # carrega a imagem da tela de opções
        self.controle_image = carregar_fundo("assets/images/telas/controle.png")  # carrega a imagem da tela de controle
        self.som_image = carregar_fundo("assets/images/telas/som.png")            # carrega a imagem da tela de som

        # retângulos dos botões do menu (posição e tamanho)
        self.rect_novo_jogo = pygame.Rect(550, 505, 181, 37)  # Área clicável de Novo Jogo
        self.rect_continuar = pygame.Rect(545, 552, 190, 31)  # Área clicável de Continuar
        self.rect_opcoes = pygame.Rect(577, 595, 125, 38)  # Área clicável de Opções
        self.rect_sair = pygame.Rect(602, 643, 78, 30)  # Área clicável de Sair

        self.botoes_menu = [self.rect_novo_jogo, self.rect_continuar, self.rect_opcoes, self.rect_sair]  # Lista de botões do menu
        self.botao_pressionado = None  # botão que está sendo pressionado no momento

        self.particulas_menu = []  # cada item: [x, y, vx, vy, alpha]

        self.running = True  # Controla se o loop principal do jogo continua rodando

        self.binds = {  # Mapeamento padrão de controles do jogador
            "tras": ("key", pygame.K_a),  # Andar para trás = A
            "frente": ("key", pygame.K_d),  # Andar para frente = D
            "pular": ("key", pygame.K_w),  # Pular = W
            "tema": ("key", pygame.K_SPACE),  # Alternar mundo Luz/Sombra = Espaço
        }
        menu.carregar_controles(self)  # usa as teclas que o jogador já salvou

        self.tempo_jogo = 0.0  # Cronômetro acumulado da partida em segundos

        self.efeitos = {"penumbra": 0, "escudo": 0}  # tempo restante de cada efeito dos coletaveis que tem tempo limite

    def resetar_efeitos(self):  # desliga todos os efeitos (respawn e reinício)
        for nome in self.efeitos:
            self.efeitos[nome] = 0

    def atualizar_efeitos(self):  # diminui 1 quadro(segundo) de cada efeito ativo
        for nome in self.efeitos:
            if self.efeitos[nome] > 0:
                self.efeitos[nome] -= 1

    def aplicar_efeito(self, item):  # ativa o efeito do item coletado
        if item.type_name == "pó de penumbra":
            self.efeitos["penumbra"] = PENUMBRA_DURATION  # 10 s vendo o outro mundo
        elif item.type_name == "escudo":
            self.efeitos["escudo"] = SHIELD_DURATION      # 3 s invulnerável
        elif item.type_name == "vida max":
            self.player.vidas = min(self.player.vidas + 1, MAX_VIDAS)  # +1 coração, até o máximo

    def desenhar_contornos(self, surface):  # efeito da penumbra: contorno do que é do outro mundo
        for p in self.level.platforms:  # plataformas do outro mundo (só contorno)
            if p.world is not None and p.world != self.current_world:
                cor = PLAT_LIGHT if p.world == WORLD_LIGHT else PLAT_SHADOW
                pygame.draw.rect(surface, cor, p.rect, 2, border_radius=4)
        for item in self.level.collectibles:
            if not item.visible_in(self.current_world):
                item.draw(surface, self.current_world, so_contorno=True)
        for e in self.level.enemies:
            if e.world is None or e.is_active(self.current_world):
                continue  # rio e fosso valem nos dois mundos; o resto do mundo atual já é desenhado
            if hasattr(e, "left_limit"):
                tema.draw_enemy_outline(surface, e, self.current_world)
            else:
                tema.draw_hazard_outline(surface, e, self.current_world)

    def aplicar_audio(self):  # função definida fora e antes do while
        volume_efetivo = 0.0 if self.mudo else self.volume_atual  # Zera volume se mutado, senão usa volume_atual
        self.som_clique.set_volume(volume_efetivo)  # Atualiza volume do som de clique
        if pygame.mixer.music.get_busy():  # Verifica se há música tocando
            pygame.mixer.music.set_volume(volume_efetivo)  # Atualiza volume da música

    def reiniciar_coletaveis(self):  # Reseta itens colecionáveis e pontuação
        # coletáveis voltam ao cenário e o placar zera
        self.scoreboard.reset()  # Zera o placar
        self.level.reset_collectibles()  # Recoloca os coletáveis na fase

    def respawnar(self):  # Reposiciona jogador e câmera após perder vida ou reiniciar
        # leva o jogador de volta ao ponto de respawn, sem perder o progresso
        self.player.respawnar()                        # posição, velocidade de queda e invulnerabilidade
        self.resetar_efeitos()                         # penumbra e escudo reiniciam ao renascer
        self.current_world = WORLD_LIGHT               # volta ao mundo da Luz
        self.animador.olhando_esquerda = False         # renasce olhando para a direita, no sentido da fase até então
        self.animador.ultimo_x = self.player.rect.x    # o teleporte não conta como "andou para a esquerda"
        self.camera.update(self.player.rect, suave=False)  # Centraliza a câmera imediatamente no jogador

    def perder_vida(self):  # Trata perda de vida do jogador
        self.audio.play("morte")       # som de morte
        if self.player.tomar_dano():   # perde 1 vida e vê se ainda restam
            self.respawnar()           # volta ao ponto de respawn
        else:  # Se não restam vidas
            self.estado = "game_over"  # fim de jogo quando acabarem as vidas

    def carregar_fase(self, numero_fase):  # Carrega uma fase específica e reseta estado local da fase
        self.level = Level(numero_fase)                        # Carrega a nova fase
        self.scoreboard.reset()                                # Zera o placar de coletáveis para a nova fase
        self.player.respawn_point = self.level.player_spawn    # Atualiza o spawn para o início da nova fase
        self.respawnar()                                       # Posiciona o jogador no início da nova fase

    def avancar_fase(self):  # Carrega a próxima fase quando o jogador entra no portal
        proximo_numero = self.level.level_number + 1  # Calcula o número da próxima fase
        if proximo_numero > ULTIMA_FASE:
            story.abrir_historia(self, "final", proximo_estado="vitoria")  # parte final e depois a tela de vitória
            return

        cena_por_fase = {  # Liga cada número de fase à chave da história correspondente
            2: "fase_2",
            3: "fase_3",
            4: "fase_4",
        }
        cena_chave = cena_por_fase.get(proximo_numero)

        if cena_chave and cena_chave in story.HISTORIAS.get(getattr(self, "idioma", "pt"), {}):
            story.abrir_historia(self, cena_chave, proximo_estado="jogo", fase_alvo=proximo_numero)
            return

        self.carregar_fase(proximo_numero)  # Se não houver história para essa fase, carrega direto

    def reiniciar_partida(self, fase=None):  # Reinicia a fase atual (Game Over/Pausa) ou começa da Fase 1 (Novo Jogo)
        fase_alvo = fase if fase is not None else self.level.level_number  # Mantém a fase atual se nenhuma fase for passada
        self.level = Level(fase_alvo)                        # Recarrega a fase escolhida do início
        self.player.reiniciar_vidas()                        # Restaura as 3 vidas e zera os danos
        self.reiniciar_coletaveis()                          # Recoloca os coletáveis da fase e zera o placar
        self.player.respawn_point = self.level.player_spawn  # Define o spawn no início da fase alvo
        if fase is not None : # Novo Jogo / jogar de novo: partida do zero
            self.tempo_jogo = 0.0  # cronometro agora acumula mesmo com game over e só reseta quando o player desiste
        self.respawnar()       # Coloca o jogador no início e centraliza a câmera
        self.estado = "jogo"   # Entra no estado de jogo ativo

    def run(self):  # Loop principal que direciona para a tela do estado atual
        while self.running:  # loop principal: repete até fechar a janela

            if self.estado == "menu":  # Tela do menu principal
                menu.tela_menu(self)  # Executa tela de menu

            elif self.estado == "historia":  # Tela de história
                story.tela_historia(self)  # Executa tela de história

            elif self.estado == "opções":  # Tela de opções
                menu.tela_opcoes(self)  # Executa tela de opções

            elif self.estado == "som":  # Tela de som
                menu.tela_som(self)  # Executa tela de som

            elif self.estado == "controle":  # Tela de controle
                menu.tela_controle(self)  # Executa tela de controle

            elif self.estado == "game_over":  # Tela de game over
                menu.tela_game_over(self)  # Executa tela de game over

            elif self.estado == "jogo":  # Gameplay principal
                self.tela_jogo()  # Executa um quadro da fase

            elif self.estado == "vitoria":
                telas.tela_vitoria(self) # acabou o jogo.tela de vitória

    def tela_jogo(self):  # Atualiza eventos, lógica e desenho da fase
        # música da fase (só troca quando a fase muda; respeita o volume e o mudo)
        self.audio.tocar_musica(self.level.level_number, 0.0 if self.mudo else self.volume_atual)

        # 1. Eventos: o que o jogador fez?

        for event in pygame.event.get():  # Lê eventos da fila do pygame
            if event.type == pygame.QUIT:  # Se clicou no botão fechar da janela
                salvar_jogo(self)  # Salva progresso antes de sair
                self.running = False  # Encerra o loop principal
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:  # ESC abre opções
                self.som_clique.play()  # Toca som de clique
                self.estado_anterior = "jogo"  # Guarda que veio da partida
                self.estado = "opções"  # Muda para tela de opções
            elif bind_pressionado(self.binds["tema"], evento=event):  # Alterna entre mundo Luz e Sombra
                novo = WORLD_SHADOW if self.current_world == WORLD_LIGHT else WORLD_LIGHT  # Escolhe o outro mundo
                if self.player.preso_no_mundo(self.level.platforms, novo):  # Se ficaria preso dentro de plataforma sólida
                    self.perder_vida()  # Aplica penalidade de perder vida
                else:  # Caso contrário
                    self.current_world = novo  # Troca para o novo mundo

        # 2. Atualizar: movimento do jogador
        vel_antes = self.player.vel_y  # pra saber se o pulo começou neste quadro
        keys = pygame.key.get_pressed()
        mouse = pygame.mouse.get_pressed()
        self.player.update(                                   # usa as binds(teclas) selecionadas pelo usuario previamente no menu do jogo
            keys, self.level.platforms, self.current_world,
            bind_pressionado(self.binds["tras"], keys, mouse),
            bind_pressionado(self.binds["frente"], keys, mouse),
            bind_pressionado(self.binds["pular"], keys, mouse),
        )
        if self.player.vel_y < 0 and vel_antes >= 0:  # começou a subir agora: pulou
            self.audio.play("pulo")

        coletados = collect_touching(self.player.rect, self.level.collectibles, self.scoreboard, self.current_world)  # coleta itens que o jogador toca
        if coletados:  # som de coleta (uma vez só, mesmo pegando dois itens no mesmo quadro)
            self.audio.play("coletar")
        for item in coletados:  # aplica o efeito de cada item pego
            self.aplicar_efeito(item)

        if self.level.portal is not None:  # Verifica se a fase atual possui portal de saída
            if self.level.portal.can_enter(self.player.rect, sum(1 for c in self.level.collectibles if c.required)):  # Se pegou tudo e encostou no portal
                self.avancar_fase()  # Avança para a próxima fase
                return  # Encerra o quadro atual para já desenhar a nova fase

        for enemy in self.level.enemies:  # passa por cada inimigo e espinho da fase
            enemy.update()                # inimigo dá um passo (espinho não faz nada)

        self.player.atualizar_invulnerabilidade()  # diminui 1 por quadro (60 = 1 segundo)
        self.atualizar_efeitos()                   # diminui os timers de penumbra e escudo

        tocou = any(e.hits(self.player, self.current_world) for e in self.level.enemies)  # algo perigoso encostou
        if tocou and not self.player.invulneravel() and self.efeitos["escudo"] == 0:  # encostou, sem invulnerabilidade e sem escudo
            self.perder_vida()                      # perde 1 vida, renasce ou fim de jogo

        self.camera.update(self.player.rect)  # camera segue o jogador

        # 3. Cor da tela e animação do jogador conforme o mundo
        if self.current_world == WORLD_LIGHT:  # Se está no mundo da Luz
            bg_color = BG_LIGHT  # Usa cor de fundo da Luz
            self.player.color = PLAYER_LIGHT  # Usa cor do jogador na Luz
        else:  # Se está no mundo da Sombra
            bg_color = BG_SHADOW  # Usa cor de fundo da Sombra
            self.player.color = PLAYER_SHADOW  # Usa cor do jogador na Sombra

        self.animador.update(self.player, self.current_world)  # escolhe a animação (parado ou andando)

        # 4. Desenhar
        self.mundo_surface.fill(bg_color)                        # pinta o fundo no "mundo inteiro" (3000 px), não só na tela
        self.level.draw(self.mundo_surface, self.current_world, self.camera.x)  # fundo (segue a câmera) e plataformas

        if self.level.portal is not None:  # Verifica se a fase atual possui um portal de saída
            portal_ativo = sum(1 for c in self.level.collectibles if c.required) == 0  # Fica True quando todos os coletáveis da fase já foram pegos
            self.level.portal.draw(self.mundo_surface, ativo=portal_ativo)  # Desenha o portal (apagado se faltam itens, aceso se já liberou)

        for item in self.level.collectibles:  # desenha só os itens do mundo atual
            if item.visible_in(self.current_world):
                item.draw(self.mundo_surface, self.current_world)

        if self.efeitos["penumbra"] > 0:                        # penumbra ativa: mostra o contorno do outro mundo
            self.desenhar_contornos(self.mundo_surface)

        for enemy in self.level.enemies:                        # passa por cada inimigo e espinho
            enemy.draw(self.mundo_surface, self.current_world)  # desenha no mundo inteiro

        if self.player.hit_timer == 0 or (self.player.hit_timer // 5) % 2 == 0:  # pisca enquanto está invulnerável
            self.animador.draw(self.mundo_surface, self.player)    # desenha o jogador no mundo inteiro

        if self.player.hit_timer == 0 or (self.player.hit_timer // 5) % 2 == 0:  # pisca enquanto está invulnerável
            self.animador.draw(self.mundo_surface, self.player)    # desenha o jogador no mundo 
        self.player.desenhar_escudo(self.mundo_surface, self.efeitos["escudo"])  # animação do escudo

        # recorta só a parte que a câmera enxerga (um retângulo do tamanho da tela)
        area = pygame.Rect(int(self.camera.x), int(self.camera.y), SCREEN_WIDTH, SCREEN_HEIGHT)  # Define retângulo visível da câmera
        self.screen.blit(self.mundo_surface, (0, 0), area)  # cola esse recorte na tela, começando no canto (0, 0)

        self.scoreboard.draw(self.screen, self.font, self.player.vidas, self.current_world, self.level.collectibles, self.efeitos)  # mostra o placar junto as vidas em formato de coração

        # Formata o tempo em MM:SS
        segundos_totais = int(self.tempo_jogo)  # Converte tempo decorrido para segundos inteiros
        minutos = segundos_totais // 60  # Calcula minutos completos
        segundos = segundos_totais % 60  # Calcula segundos restantes
        texto_tempo = self.font.render(f"Tempo: {minutos:02d}:{segundos:02d}", True, (255, 255, 255))  # Renderiza cronômetro formatado
        self.screen.blit(texto_tempo, (SCREEN_WIDTH - 140, 50))  # Desenha cronômetro abaixo das vidas
        pygame.display.flip()  # Atualiza o display com tudo que foi desenhado no quadro

        self.clock.tick(FPS)  # limita a 60 quadros por segundo
        self.tempo_jogo += 1.0 / FPS  # Incrementa o tempo de jogo proporcional ao FPS