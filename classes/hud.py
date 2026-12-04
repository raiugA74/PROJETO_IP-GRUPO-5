import pygame
from constants import PLAYER_LIVES

# Coração em pixel art (9x8, '.' = vazio)
_CORACAO = [
    ".OO...OO.",
    "OVVO.OVVO",
    "OVWVOVVVO",
    "OVVVVVVVO",
    ".OVVVVVO.",
    "..OVVVO..",
    "...OVO...",
    "....O....",
]
_CORES_CHEIO = {"O": (40, 8, 16), "V": (226, 40, 64), "W": (255, 200, 210)}
_CORES_VAZIO = {"O": (40, 8, 16), "V": (70, 60, 72), "W": (100, 90, 104)}
ESCALA = 3
_cache = {}


def _coracao(cheio):
    if cheio not in _cache:
        cores = _CORES_CHEIO if cheio else _CORES_VAZIO
        spr = pygame.Surface((len(_CORACAO[0]), len(_CORACAO)), pygame.SRCALPHA)
        for y, linha in enumerate(_CORACAO):
            for x, c in enumerate(linha):
                if c in cores:
                    spr.set_at((x, y), cores[c])
        _cache[cheio] = pygame.transform.scale(spr, (spr.get_width() * ESCALA, spr.get_height() * ESCALA))
    return _cache[cheio]


def desenhar_vidas(screen, vidas, x, y):
    """Desenha um coração por vida: cheio para as que restam, apagado para as perdidas."""
    for i in range(PLAYER_LIVES):
        img = _coracao(i < vidas)
        screen.blit(img, (x + i * (img.get_width() + 6), y))
