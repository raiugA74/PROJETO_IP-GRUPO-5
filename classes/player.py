import pygame
from constants import (PLAYER_SIZE, PLAYER_SPEED, PLAYER_COLOR,
                       LEVEL_WIDTH, LEVEL_HEIGHT,
                       GRAVITY, JUMP_FORCE, MAX_FALL_SPEED, JUMP_CUT,
                       PLAYER_LIVES, INVULN_FRAMES,
                       SHIELD_DURATION, SHIELD_COLOR)


class Player:
    def __init__(self, x, y):
        # guarda posição e tamanho na tela
        self.rect = pygame.Rect(x, y, PLAYER_SIZE, PLAYER_SIZE)
        self.color = PLAYER_COLOR
        self.vel_y = 0            # velocidade vertical (positivo = descendo)
        self.on_ground = False    # True quando está pisando em algo
        self.coyote_timer = 0.5   # tempo extra para pular logo depois de sair da borda
        # vidas e dano
        self.vidas = PLAYER_LIVES                         # vidas restantes
        self.hits = 0                                     # quantas vezes tomou dano
        self.hit_timer = 0                                # frames de invulnerabilidade restantes
        self.respawn_point = (self.rect.x, self.rect.y)   # onde o jogador renasce

    def update(self, keys, platforms, current_world, esquerda=False, direita=False, pular=False):
        # Atualiza o jogador em um quadro, sempre nesta ordem.   

        # keys: teclas pressionadas 
        # platforms: lista de plataformas da fase.
        # current_world: mundo atual (luz ou sombra).
        
        # Só as plataformas sólidas no mundo atual contam como obstáculo.
        # As do outro mundo aparecem como contorno e podem ser atravessadas.
        solid_platforms = [p for p in platforms if p.is_solid(current_world)]

        self.move_horizontally(keys, solid_platforms, esquerda, direita)
        self.apply_jump_and_gravity(keys, pular)
        self.land_on_platforms(solid_platforms)
        self.keep_inside_screen()

    def move_horizontally(self, keys, solid_platforms, esquerda, direita): # função da movimentaçã lateral em função de x
            dx = 0
            if keys[pygame.K_LEFT] or esquerda:
                dx = -PLAYER_SPEED   # esquerda: diminui x
            if keys[pygame.K_RIGHT] or direita:
                dx = PLAYER_SPEED    # direita: aumenta x

            self.rect.x += dx

            # Se entrou em uma plataforma, volta para a borda dela
            for platform in solid_platforms:
                if self.rect.colliderect(platform.rect):
                    if dx > 0:    # indo para a direita: bateu no lado esquerdo da plataforma
                        self.rect.right = platform.rect.left
                    elif dx < 0:  # indo para a esquerda: bateu no lado direito da plataforma
                        self.rect.left = platform.rect.right

    def apply_jump_and_gravity(self, keys, pular):       # função controla a gravidadee e o deslocamento vertical
        pressing_jump = keys[pygame.K_UP] or pular

        # Pulo: só começa se estava no chão (evita pulo infinito no ar)
        if pressing_jump and (self.on_ground or self.coyote_timer > 0):
            self.vel_y = JUMP_FORCE
            self.coyote_timer = 0

        if not self.on_ground:
            self.coyote_timer -= 0.1
        else: # significa que ele está no chão
            self.coyote_timer = 0.5

        # Pulo variável: soltou a tecla enquanto ainda subia, então o pulo fica incompleto(menor).
        # Toque rápido dá um pulo baixo, segurar dá o pulo completo.
        if not pressing_jump and self.vel_y < 0:
            self.vel_y *= JUMP_CUT

        # Gravidade: a cada quadro a velocidade de queda aumenta, até o limite
        self.vel_y = min(self.vel_y + GRAVITY, MAX_FALL_SPEED)
        self.rect.y += self.vel_y

    def land_on_platforms(self, solid_platforms):     # resolve a colisão de cair em cima da plataforma e ao bater a cabeça na plataforma não atravesar ela
        self.on_ground = False   # recalculado a cada quadro

        for platform in solid_platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_y > 0:      # caindo: do alto em cima da plataforma
                    self.rect.bottom = platform.rect.top
                    self.on_ground = True
                elif self.vel_y < 0:    # subindo: bateu a cabeça embaixo dela
                    self.rect.top = platform.rect.bottom
                self.vel_y = 0          # para de subir ou de cair

    def keep_inside_screen(self):     # função do limite do mapa inteiro
        tamanho_mapa = pygame.Rect(0, 0, LEVEL_WIDTH, LEVEL_HEIGHT)
        self.rect.clamp_ip(tamanho_mapa)

        if self.rect.bottom >= LEVEL_HEIGHT:   # tocou o chão do mapa ai pode pular
            self.vel_y = 0
            self.on_ground = True
            self.on_ground = False  # correção de pulo duplo 

    def atualizar_invulnerabilidade(self):
        if self.hit_timer > 0:   # se ainda está no tempo de espera...
            self.hit_timer -= 1  # diminui 1 por quadro (60 = 1 segundo)

    def invulneravel(self):
        return self.hit_timer > 0  # True enquanto o tempo de espera não acabou

    def tomar_dano(self):
        self.hits += 1             # conta 1 dano
        self.vidas -= 1            # perde 1 vida
        return self.vidas > 0      # True se ainda tem vidas, False se acabaram

    def respawnar(self):
        # leva o jogador de volta ao ponto de respawn, sem perder o progresso
        self.rect.x, self.rect.y = self.respawn_point
        self.vel_y = 0                  # zera a velocidade de queda
        self.hit_timer = INVULN_FRAMES  # invulnerável por um tempo logo após renascer

    def reiniciar_vidas(self):
        # usado ao começar uma partida nova
        self.vidas = PLAYER_LIVES  # vidas voltam ao máximo
        self.hits = 0              # zera o contador de danos

    def preso_no_mundo(self, plataformas, mundo):
        # só morre se estiver totalmente dentro de um bloco grande (engolido por ele)
        corpo = self.rect.inflate(-8, -8)  # tolerância: ~4 px de folga em cada lado
        for p in plataformas:              # passa por cada plataforma da fase
            if p.is_solid(mundo) and p.rect.contains(corpo):  # sólida no mundo novo e contém o jogador inteiro
                return True                # engolido pelo bloco
        return False                       # não está dentro de nenhum bloco

    def draw(self, screen):                             # desenha o jogador na tela
        pygame.draw.rect(screen, self.color, self.rect)

    def desenhar_escudo(self, surface, tempo_restante):
        if tempo_restante <= 0:   # sem escudo, não mostra o escudo visualmente
            return

        raio = self.rect.height   # tamanho da bolha bolha
        passado = SHIELD_DURATION - tempo_restante   # tempo que passou desde a coleta do escudo

        # área transparente onde os círculos são desenhados
        tam = raio * 6
        camada = pygame.Surface((tam, tam), pygame.SRCALPHA)
        centro = (tam // 2, tam // 2)

        # onda de coleta: cresce e some nos primeiros 20 quadros
        if passado < 20:
            raio_onda = raio + passado * raio // 12
            alfa = 255 - passado * 12
            pygame.draw.circle(camada, (*SHIELD_COLOR, alfa), centro, raio_onda, 4)

        # bolha: pisca no último segundo para o jogador saber quando vai acabar
        if tempo_restante > 60 or (tempo_restante // 6) % 2 == 0:
            pygame.draw.circle(camada, (*SHIELD_COLOR, 70), centro, raio)       # preenchimento
            pygame.draw.circle(camada, (*SHIELD_COLOR, 220), centro, raio, 2)   # borda

        surface.blit(camada, camada.get_rect(center=self.rect.center))