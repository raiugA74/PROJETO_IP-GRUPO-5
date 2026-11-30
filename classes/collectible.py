import pygame
from constants import (COLLECTIBLE_SIZE, COLLECTIBLE_OUTLINE_COLOR,
                       LIGHT_CRYSTAL_COLOR, DARK_CRYSTAL_COLOR,
                       PENUMBRA_DUST_COLOR)


class Collectible:
    """Classe base de todos os coletáveis."""
    type_name = "coletavel"        # cada subclasse define o seu (igual à chave do placar)
    color = (255, 255, 255)

    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, COLLECTIBLE_SIZE, COLLECTIBLE_SIZE)

    def collect(self, scoreboard):
        # soma 1 ao contador do tipo deste item
        scoreboard.add(self.type_name)

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, COLLECTIBLE_OUTLINE_COLOR, self.rect, 2)


class LightCrystal(Collectible):
    type_name = "light cristal"
    color = LIGHT_CRYSTAL_COLOR


class DarkCrystal(Collectible):
    type_name = "dark cristal"
    color = DARK_CRYSTAL_COLOR


class PenumbraDust(Collectible):
    type_name = "pó de penumbra"
    color = PENUMBRA_DUST_COLOR


def collect_touching(player_rect, collectibles, scoreboard):
    """Coleta todos os itens que o jogador está tocando e os remove da lista."""
    for item in collectibles[:]:          # [:] percorre uma cópia, para poder remover
        if player_rect.colliderect(item.rect):
            item.collect(scoreboard)
            collectibles.remove(item)