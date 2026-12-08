import pygame
from constants import (COLLECTIBLE_SIZE, COLLECTIBLE_OUTLINE_COLOR,
                       LIGHT_CRYSTAL_COLOR, DARK_CRYSTAL_COLOR,
                       PENUMBRA_DUST_COLOR, EXTRA_LIFE_COLOR, SHIELD_COLOR,
                       WORLD_LIGHT, WORLD_SHADOW)
from levels.level_art import tema  # sprites dos coletáveis


class Collectible:
    """Classe base de todos os coletáveis."""
    type_name = "coletavel"        # cada subclasse define o seu (igual à chave do placar)
    color = (255, 255, 255)
    world = None        # WORLD_LIGHT, WORLD_SHADOW ou None (None = existe nos dois mundos)
    required = False    # True = precisa ser coletado para liberar o portal (só os cristais)

    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, COLLECTIBLE_SIZE, COLLECTIBLE_SIZE)

    def collect(self, scoreboard):
        # soma 1 ao contador do tipo deste item
        scoreboard.add(self.type_name)

    def visible_in(self, mundo):
        # o item aparece no mundo informado? (world None = aparece nos dois)
        return self.world is None or self.world == mundo

    def collectable_in(self, mundo):
        # o item pode ser coletado no mundo informado?
        return self.world is None or self.world == mundo

    def draw(self, screen, world=None, so_contorno=False):
        # world: mundo atual; so_contorno: desenha só o contorno (item do outro mundo na penumbra)
        if world is not None and not so_contorno and not self.visible_in(world):
            return   # item de outro mundo não aparece (a não ser como contorno da penumbra)
        tema.draw_collectible(screen, self, world, so_contorno)


class LightCrystal(Collectible):
    type_name = "cristal de luz"
    color = LIGHT_CRYSTAL_COLOR
    world = WORLD_LIGHT
    required = True


class DarkCrystal(Collectible):
    type_name = "cristal da sombra"
    color = DARK_CRYSTAL_COLOR
    world = WORLD_SHADOW
    required = True


class PenumbraDust(Collectible):
    type_name = "pó de penumbra"   # efeito: mostra o outro mundo por 10 s (ativado no game.py)
    color = PENUMBRA_DUST_COLOR


class ExtraLife(Collectible):
    type_name = "vida max"         # efeito: +1 coração, até o máximo (ativado no game.py)
    color = EXTRA_LIFE_COLOR


class Shield(Collectible):
    type_name = "escudo"           # efeito: invulnerável por 3 s (ativado no game.py)
    color = SHIELD_COLOR


def collect_touching(player_rect, collectibles, scoreboard, mundo=None):
    """Coleta os itens tocados, remove da lista e devolve a lista dos itens coletados."""
    coletados = []
    for item in collectibles[:]:          # [:] percorre uma cópia, para poder remover
        if mundo is not None and not item.collectable_in(mundo):
            continue                      # item de outro mundo não pode ser coletado aqui
        if player_rect.colliderect(item.rect):
            item.collect(scoreboard)
            collectibles.remove(item)
            coletados.append(item)
    return coletados