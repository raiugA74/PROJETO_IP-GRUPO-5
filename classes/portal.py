import pygame
from classes.sprite_sheet import load_image, draw_image_or_rect


class Portal:
    """Portal de saída da fase que leva para o próximo nível."""

    def __init__(self, x, y, width=44, height=64, sprite_path=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.imagem = load_image(sprite_path) if sprite_path else None

    def can_enter(self, player_rect, remaining_collectibles):
        # Só libera passagem se o jogador encostar E não faltar nenhum coletável
        return remaining_collectibles == 0 and self.rect.colliderect(player_rect)

    def draw(self, screen, ativo=True):
        # 
        if self.imagem is not None:
            draw_image_or_rect(screen, self.imagem, self.rect, (100, 220, 255))
            return

        # Visual provisório: cinza apagado enquanto faltam itens, ciano brilhante quando libera
        cor_borda = (80, 240, 255) if ativo else (110, 110, 130)
        cor_centro = (200, 255, 255) if ativo else (60, 60, 75)

        pygame.draw.rect(screen, cor_borda, self.rect, border_radius=20)
        interno = self.rect.inflate(-12, -12)
        pygame.draw.rect(screen, cor_centro, interno, border_radius=14)