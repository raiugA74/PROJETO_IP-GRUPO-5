# para mudar fontes da história. não altera da interface, nem no painel de vitória, nem o menu, que é uma imagem
import os
import pygame

RESERVA = "palatinolinotype,georgia,timesnewroman"  # serifadas comuns no Windows/Mac/Linux
FONTES = {
    "titulo": (os.path.join("assets", "fonts", "Cinzel-Bold.ttf"), RESERVA),         # títulos e menus
    "texto": (os.path.join("assets", "fonts", "Cinzel-Bold.ttf"), RESERVA),   # txtos e diálogos
}
_cache = {}


def fonte(papel, tamanho): 
    chave = (papel, tamanho)
    if chave not in _cache:
        caminho, reserva = FONTES[papel]
        if os.path.exists(caminho):
            _cache[chave] = pygame.font.Font(caminho, tamanho)
        else:
            _cache[chave] = pygame.font.SysFont(reserva, tamanho)
    return _cache[chave]
