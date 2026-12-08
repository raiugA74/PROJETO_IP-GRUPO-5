import pygame
from constants import (COLLECTIBLE_SIZE, COLLECTIBLE_OUTLINE_COLOR,
                       LIGHT_CRYSTAL_COLOR, DARK_CRYSTAL_COLOR,
                       PENUMBRA_DUST_COLOR, WORLD_LIGHT, WORLD_SHADOW)
from levels.level_art import tema  # sprites dos coletáveis


class Collectible:
    """Classe base de todos os coletáveis."""
    type_name = "coletavel"        # cada subclasse define o seu (igual à chave do placar)
    color = (255, 255, 255)
    world = None                   # None = aparece nos dois mundos; WORLD_LIGHT ou WORLD_SHADOW = só nesse mundo

    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, COLLECTIBLE_SIZE, COLLECTIBLE_SIZE)

    def is_active(self, current_world):
        # o item só existe (aparece e pode ser pego) no mundo dele
        return self.world is None or self.world == current_world

    def collect(self, scoreboard):
        # soma 1 ao contador do tipo deste item
        scoreboard.add(self.type_name)

    def draw(self, screen, current_world=None):
        # sprite do tipo, flutuando e brilhando, só no mundo dele
        if current_world is not None and not self.is_active(current_world):
            return
        tema.draw_collectible(screen, self)


class LightCrystal(Collectible):
    type_name = "cristal de luz"
    color = LIGHT_CRYSTAL_COLOR
    world = WORLD_LIGHT


class DarkCrystal(Collectible):
    type_name = "cristal da sombra"
    color = DARK_CRYSTAL_COLOR
    world = WORLD_SHADOW


class PenumbraDust(Collectible):
    type_name = "pó de penumbra"
    color = PENUMBRA_DUST_COLOR
    world = None                   # item especial: existe nos dois mundos


def collect_touching(player_rect, collectibles, scoreboard, current_world):
    """Coleta os itens do mundo atual que o jogador está tocando e os remove da lista."""
    for item in collectibles[:]:          # [:] percorre uma cópia, para poder remover
        if item.is_active(current_world) and player_rect.colliderect(item.rect):
            item.collect(scoreboard)
            collectibles.remove(item)