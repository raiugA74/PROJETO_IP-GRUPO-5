import pygame
from constants import (PLAYER_SIZE, PLAYER_SPEED, PLAYER_COLOR,
                       LEVEL_WIDTH, LEVEL_HEIGHT,
                       GRAVITY, JUMP_FORCE, MAX_FALL_SPEED, JUMP_CUT,
                       PLAYER_LIVES, INVULN_FRAMES)


def bind_pressionado(bind, keys=None, mouse_pressed=None):
    if isinstance(bind, int):
        return bool(keys[bind]) if keys is not None else False

    if not (isinstance(bind, tuple) and len(bind) == 2):
        return False

    tipo, codigo = bind
    if tipo == "key" and keys is not None:
        return bool(keys[codigo])
    if tipo == "mouse" and mouse_pressed is not None:
        idx = codigo - 1
        if 0 <= idx < len(mouse_pressed):
            return bool(mouse_pressed[idx])
    return False


class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, PLAYER_SIZE, PLAYER_SIZE)
        self.color = PLAYER_COLOR
        self.vel_y = 0
        self.on_ground = False
        self.coyote_timer = 0.5
        self.vidas = PLAYER_LIVES
        self.hits = 0
        self.hit_timer = 0
        self.respawn_point = (self.rect.x, self.rect.y)

    def update(self, keys, platforms, current_world, binds=None, mouse_pressed=None):
        if binds is None:
            binds = {
                "tras": ("key", pygame.K_a),
                "frente": ("key", pygame.K_d),
                "pular": ("key", pygame.K_SPACE),
            }

        solid_platforms = [p for p in platforms if p.is_solid(current_world)]

        self.move_horizontally(keys, solid_platforms, binds, mouse_pressed)
        self.apply_jump_and_gravity(keys, binds, mouse_pressed)
        self.land_on_platforms(solid_platforms)
        self.keep_inside_screen()

    def move_horizontally(self, keys, solid_platforms, binds, mouse_pressed):
        dx = 0
        bind_tras = binds.get("tras", ("key", pygame.K_a))
        bind_frente = binds.get("frente", ("key", pygame.K_d))

        if bind_pressionado(bind_tras, keys, mouse_pressed):
            dx = -PLAYER_SPEED
        if bind_pressionado(bind_frente, keys, mouse_pressed):
            dx = PLAYER_SPEED

        self.rect.x += dx

        for platform in solid_platforms:
            if self.rect.colliderect(platform.rect):
                if dx > 0:
                    self.rect.right = platform.rect.left
                elif dx < 0:
                    self.rect.left = platform.rect.right

    def apply_jump_and_gravity(self, keys, binds, mouse_pressed):
        bind_pular = binds.get("pular", ("key", pygame.K_SPACE))
        pressing_jump = bind_pressionado(bind_pular, keys, mouse_pressed)

        if pressing_jump and (self.on_ground or self.coyote_timer > 0):
            self.vel_y = JUMP_FORCE
            self.coyote_timer = 0

        if not self.on_ground:
            self.coyote_timer -= 0.1
        else:
            self.coyote_timer = 0.5

        if not pressing_jump and self.vel_y < 0:
            self.vel_y *= JUMP_CUT

        self.vel_y = min(self.vel_y + GRAVITY, MAX_FALL_SPEED)
        self.rect.y += self.vel_y

    def land_on_platforms(self, solid_platforms):
        self.on_ground = False

        for platform in solid_platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_y > 0:
                    self.rect.bottom = platform.rect.top
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = platform.rect.bottom
                self.vel_y = 0

    def keep_inside_screen(self):
        tamanho_mapa = pygame.Rect(0, 0, LEVEL_WIDTH, LEVEL_HEIGHT)
        self.rect.clamp_ip(tamanho_mapa)

        if self.rect.bottom >= LEVEL_HEIGHT:
            self.vel_y = 0
            self.on_ground = True

    def atualizar_invulnerabilidade(self):
        if self.hit_timer > 0:
            self.hit_timer -= 1

    def invulneravel(self):
        return self.hit_timer > 0

    def tomar_dano(self):
        self.hits += 1
        self.vidas -= 1
        return self.vidas > 0

    def respawnar(self):
        self.rect.x, self.rect.y = self.respawn_point
        self.vel_y = 0
        self.hit_timer = INVULN_FRAMES

    def reiniciar_vidas(self):
        self.vidas = PLAYER_LIVES
        self.hits = 0

    def preso_no_mundo(self, plataformas, mundo):
        corpo = self.rect.inflate(-8, -8)
        for p in plataformas:
            if p.is_solid(mundo) and p.rect.contains(corpo):
                return True
        return False

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)