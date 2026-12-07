import pygame
from constants import (ENEMY_COLOR, ENEMY_SPEED, ENEMY_SIZE,
                       WORLD_LIGHT, WORLD_SHADOW)
from levels.level_art import tema  # desenho no estilo do tema da fase


class Enemy:
    """Inimigo que patrulha de um lado ao outro, existe em um mundo só."""

    def __init__(self, x, y, left_limit, right_limit, world, speed=ENEMY_SPEED):
        # obriga a escolher Luz ou Sombra, pra nunca existir nos dois
        if world not in (WORLD_LIGHT, WORLD_SHADOW):
            raise ValueError("Enemy precisa de um mundo: WORLD_LIGHT ou WORLD_SHADOW")
        self.rect = pygame.Rect(x, y, ENEMY_SIZE, ENEMY_SIZE)  # posição e tamanho do inimigo
        self.left_limit = left_limit     # até onde ele vai pra esquerda
        self.right_limit = right_limit   # até onde ele vai pra direita
        self.speed = speed         # velocidade de cada inimigo
        self.world = world               # em qual mundo ele existe

    def is_active(self, current_world):
        # o inimigo só vale se o jogador estiver no mundo dele
        return self.world == current_world

    def update(self):
        self.rect.x += self.speed  # anda um passo na direção atual
        if self.rect.left <= self.left_limit or self.rect.right >= self.right_limit:
            self.speed = -self.speed  # chegou no limite: vira pro outro lado

    def hits(self, player, current_world):
        # usa uma caixa menor que o desenho: só recebe dano se encostar de verdade
        caixa_inimigo = self.rect.inflate(-8, -8)    # 4 px de folga em cada lado
        caixa_jogador = player.rect.inflate(-8, -8)    # 4 px de folga em cada lado
        return self.is_active(current_world) and caixa_inimigo.colliderect(caixa_jogador)

    def draw(self, screen, current_world):
        if self.is_active(current_world):
            tema.draw_enemy(screen, self, current_world)  # só aparece no mundo dele