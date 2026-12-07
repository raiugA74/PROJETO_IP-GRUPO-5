import pygame
from constants import (HAZARD_COLOR, HAZARD_GHOST_COLOR,
                       WORLD_LIGHT, WORLD_SHADOW)
from levels.level_art import tema  # desenho no estilo do tema da fase


class Hazard:
    """Espinho parado que machuca o jogador, existe em um mundo só."""

    def __init__(self, x, y, width, height, world):
        # obriga a escolher Luz ou Sombra, pra nunca existir nos dois
        if world not in (WORLD_LIGHT, WORLD_SHADOW):
            raise ValueError("Hazard precisa de um mundo: WORLD_LIGHT ou WORLD_SHADOW")
        self.rect = pygame.Rect(x, y, width, height)  # posição e tamanho do espinho
        self.world = world                            # em qual mundo ele existe

    def is_active(self, current_world):
        # o espinho só vale se o jogador estiver no mundo dele
        return self.world == current_world

    def update(self):
        # espinho não se mexe, mas tem update() pra ficar igual ao inimigo
        pass

    def hits(self, player, current_world):
        # machuca só se estiver ativo no mundo atual E encostar de verdade no jogador
        caixa_espinho = self.rect.inflate(-8, -4)   # encolhe a área do espinho (4 px de cada lado, 2 em cima e embaixo)
        caixa_jogador = player.rect.inflate(-8, -8) # encolhe a área do jogador (4 px de folga em cada lado)
        return self.is_active(current_world) and caixa_espinho.colliderect(caixa_jogador)  # só conta se as duas caixas menores se tocarem

    def draw(self, screen, current_world):
        if self.is_active(current_world):
            # assim como as plataformas, os espinhos só serão vistos no seu determinado mundo
            tema.draw_hazard(screen, self, current_world)

class River(Hazard):
    """Rio mortal: existe nos dois mundos e mata quem encostar (caiu = morreu).
    Funciona igual a uma fileira de espinhos nos dois mundos, só que desenhado como água."""

    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)  # área que mata ao encostar
        self.world = None                             # None = nos dois mundos

    def is_active(self, current_world):
        return True   # o rio vale na Luz e na Sombra

    def draw(self, screen, current_world):
        tema.draw_river(screen, self, current_world)  # água animada com margens


class SpikePit(Hazard):
    """Fosso de cristais pontudos: existe nos dois mundos e mata quem cair (caiu = morreu)."""

    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)  # área que mata ao encostar
        self.world = None                             # None = nos dois mundos

    def is_active(self, current_world):
        return True   # o fosso vale na Luz e na Sombra

    def draw(self, screen, current_world):
        tema.draw_spike_pit(screen, self, current_world)  # buraco escuro cheio de cristais
