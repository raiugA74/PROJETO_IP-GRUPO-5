import pygame
from constants import (PLAYER_SIZE, PLAYER_SPEED, PLAYER_COLOR,  # Importa tamanho, velocidade e cor do jogador
                       LEVEL_WIDTH, LEVEL_HEIGHT,  # Importa largura e altura da fase
                       GRAVITY, JUMP_FORCE, MAX_FALL_SPEED, JUMP_CUT,  # Importa parâmetros de física e pulo
                       PLAYER_LIVES, INVULN_FRAMES)  # Importa vidas iniciais e frames de invulnerabilidade


def bind_pressionado(bind, keys=None, mouse_pressed=None):  # Verifica se uma tecla ou botão do mouse está pressionado
    if isinstance(bind, int):  # Se o bind for apenas um código numérico de tecla
        return bool(keys[bind]) if keys is not None else False  # Retorna se a tecla está ativa

    if not (isinstance(bind, tuple) and len(bind) == 2):  # Garante que o bind seja uma tupla de 2 itens
        return False  # Retorna falso se o formato for inválido

    tipo, codigo = bind  # Separa o tipo de entrada ("key" ou "mouse") e seu código
    if tipo == "key" and keys is not None:  # Se for tecla do teclado
        return bool(keys[codigo])  # Retorna se a tecla está pressionada
    if tipo == "mouse" and mouse_pressed is not None:  # Se for botão do mouse
        idx = codigo - 1  # Ajusta o índice do botão (1 vira 0, etc.)
        if 0 <= idx < len(mouse_pressed):  # Verifica se o índice está dentro do vetor de botões
            return bool(mouse_pressed[idx])  # Retorna se o botão do mouse está pressionado
    return False  # Retorna falso se nenhuma condição bater


class Player:  # Define a classe do jogador
    def __init__(self, x, y):  # Inicializa o jogador na posição (x, y)
        self.rect = pygame.Rect(x, y, PLAYER_SIZE, PLAYER_SIZE)  # Cria o retângulo de posição e tamanho do jogador
        self.color = PLAYER_COLOR  # Define a cor do jogador
        self.vel_y = 0  # Velocidade vertical inicial
        self.on_ground = False  # Indica se está no chão
        self.coyote_timer = 0.5  # Tempo extra para pular logo após sair do chão
        self.vidas = PLAYER_LIVES  # Quantidade atual de vidas
        self.hits = 0  # Contador de acertos/danos sofridos
        self.hit_timer = 0  # Temporizador de invulnerabilidade após dano
        self.respawn_point = (self.rect.x, self.rect.y)  # Salva o ponto inicial de renascimento

    def update(self, keys, platforms, current_world, binds=None, mouse_pressed=None):  # Atualiza o estado do jogador a cada frame
        if binds is None:  # Se não receber mapeamento de controles, usa o padrão
            binds = {  # Dicionário de controles padrão
                "tras": ("key", pygame.K_a),  # Mover para a esquerda com A
                "frente": ("key", pygame.K_d),  # Mover para a direita com D
                "pular": ("key", pygame.K_SPACE),  # Pular com Espaço
            }

        solid_platforms = [p for p in platforms if p.is_solid(current_world)]  # Filtra apenas plataformas sólidas no mundo atual

        self.move_horizontally(keys, solid_platforms, binds, mouse_pressed)  # Movimenta e resolve colisões horizontais
        self.apply_jump_and_gravity(keys, binds, mouse_pressed)  # Aplica pulo, coyote time e gravidade
        self.land_on_platforms(solid_platforms)  # Resolve colisões verticais com plataformas
        self.keep_inside_screen()  # Impede que o jogador saia dos limites da fase

    def move_horizontally(self, keys, solid_platforms, binds, mouse_pressed):  # Move o jogador na horizontal
        dx = 0  # Deslocamento horizontal neste frame
        bind_tras = binds.get("tras", ("key", pygame.K_a))  # Obtém controle de ir para trás
        bind_frente = binds.get("frente", ("key", pygame.K_d))  # Obtém controle de ir para frente

        if bind_pressionado(bind_tras, keys, mouse_pressed):  # Se pressionou para trás
            dx = -PLAYER_SPEED  # Move para a esquerda
        if bind_pressionado(bind_frente, keys, mouse_pressed):  # Se pressionou para frente
            dx = PLAYER_SPEED  # Move para a direita

        self.rect.x += dx  # Atualiza a posição X do jogador

        for platform in solid_platforms:  # Percorre todas as plataformas sólidas
            if self.rect.colliderect(platform.rect):  # Se colidiu com a plataforma
                if dx > 0:  # Se estava indo para a direita
                    self.rect.right = platform.rect.left  # Encosta na borda esquerda da plataforma
                elif dx < 0:  # Se estava indo para a esquerda
                    self.rect.left = platform.rect.right  # Encosta na borda direita da plataforma

    def apply_jump_and_gravity(self, keys, binds, mouse_pressed):  # Calcula pulo e gravidade
        bind_pular = binds.get("pular", ("key", pygame.K_SPACE))  # Obtém controle de pulo
        pressing_jump = bind_pressionado(bind_pular, keys, mouse_pressed)  # Verifica se o botão de pulo está pressionado

        if pressing_jump and (self.on_ground or self.coyote_timer > 0):  # Permite pular no chão ou no coyote time
            self.vel_y = JUMP_FORCE  # Aplica impulso vertical do pulo
            self.coyote_timer = 0  # Consome o coyote time

        if not self.on_ground:  # Se estiver no ar
            self.coyote_timer -= 0.1  # Diminui o coyote time
        else:  # Se estiver no chão
            self.coyote_timer = 0.5  # Reseta o coyote time

        if not pressing_jump and self.vel_y < 0:  # Se soltou o pulo subindo
            self.vel_y *= JUMP_CUT  # Reduz a subida para um pulo mais curto

        self.vel_y = min(self.vel_y + GRAVITY, MAX_FALL_SPEED)  # Aplica gravidade respeitando a velocidade máxima de queda
        self.rect.y += self.vel_y  # Atualiza a posição Y do jogador

    def land_on_platforms(self, solid_platforms):  # Trata pouso e batida de cabeça nas plataformas
        self.on_ground = False  # Assume que não está no chão até confirmar colisão por cima

        for platform in solid_platforms:  # Verifica colisão com cada plataforma sólida
            if self.rect.colliderect(platform.rect):  # Se houve colisão
                if self.vel_y > 0:  # Se estava caindo
                    self.rect.bottom = platform.rect.top  # Coloca os pés em cima da plataforma
                    self.on_ground = True  # Marca que está no chão
                elif self.vel_y < 0:  # Se estava subindo
                    self.rect.top = platform.rect.bottom  # Bate a cabeça na parte de baixo da plataforma
                self.vel_y = 0  # Zera a velocidade vertical após colidir

    def keep_inside_screen(self):  # Mantém o jogador dentro dos limites do nível
        tamanho_mapa = pygame.Rect(0, 0, LEVEL_WIDTH, LEVEL_HEIGHT)  # Cria retângulo com o tamanho total da fase
        self.rect.clamp_ip(tamanho_mapa)  # Trava o jogador dentro dos limites do mapa

        if self.rect.bottom >= LEVEL_HEIGHT:  # Se encostou no fundo da fase
            self.vel_y = 0  # Para a queda
            self.on_ground = True  # Considera apoiado no chão inferior

    def atualizar_invulnerabilidade(self):  # Diminui o contador de invulnerabilidade a cada frame
        if self.hit_timer > 0:  # Se ainda houver tempo de invulnerabilidade
            self.hit_timer -= 1  # Decrementa o cronômetro

    def invulneravel(self):  # Informa se o jogador está invulnerável
        return self.hit_timer > 0  # Retorna True se o timer ainda estiver ativo

    def tomar_dano(self):  # Registra dano sofrido e desconta uma vida
        self.hits += 1  # Incrementa total de hits
        self.vidas -= 1  # Diminui uma vida
        return self.vidas > 0  # Retorna True se ainda restam vidas

    def respawnar(self):  # Devolve o jogador ao ponto inicial
        self.rect.x, self.rect.y = self.respawn_point  # Restaura posição inicial
        self.vel_y = 0  # Zera velocidade vertical
        self.hit_timer = INVULN_FRAMES  # Ativa invulnerabilidade temporária ao renascer

    def reiniciar_vidas(self):  # Restaura vidas e zera contagem de hits
        self.vidas = PLAYER_LIVES  # Reseta vidas para o valor inicial
        self.hits = 0  # Zera contador de hits

    def preso_no_mundo(self, plataformas, mundo):  # Verifica se o jogador ficou preso dentro de uma plataforma sólida
        corpo = self.rect.inflate(-8, -8)  # Reduz levemente a caixa para evitar falsos positivos nas bordas
        for p in plataformas:  # Percorre todas as plataformas
            if p.is_solid(mundo) and p.rect.contains(corpo):  # Se a plataforma é sólida e cobre o corpo
                return True  # Indica que o jogador está preso
        return False  # Caso contrário, não está preso

    def draw(self, screen):  # Desenha o jogador na tela
        pygame.draw.rect(screen, self.color, self.rect)  # Desenha o retângulo colorido do jogador