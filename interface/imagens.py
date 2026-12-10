import pygame

from constants import SCREEN_WIDTH, SCREEN_HEIGHT


def carregar_fundo(caminho):
    """Carrega uma imagem de fundo e ajusta para a tela sem distorcer.

    A imagem é redimensionada mantendo a proporção até cobrir a tela inteira
    e o excesso é cortado pelo centro.
    """
    imagem = pygame.image.load(caminho).convert()
    larg, alt = imagem.get_size()

    escala = max(SCREEN_WIDTH / larg, SCREEN_HEIGHT / alt)
    nova_larg = round(larg * escala)
    nova_alt = round(alt * escala)
    imagem = pygame.transform.smoothscale(imagem, (nova_larg, nova_alt))

    recorte = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
    recorte.center = (nova_larg // 2, nova_alt // 2)
    return imagem.subsurface(recorte).copy()