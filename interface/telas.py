#criei aqui pq menu tá abarrotado

import pygame

from constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from interface.save_manager import salvar_jogo

def tela_vitoria(game):  #renderiza e controla a tela de fim de jogo
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            game.running = False
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                game.reiniciar_partida(fase=1)  # jogar de novo desde a Fase 1
                return
            if event.key == pygame.K_ESCAPE:
                game.estado = "menu"
                return

    minutos, segundos = divmod(int(game.tempo_jogo), 60)
    game.screen.fill((15, 15, 30))
    titulo = pygame.font.SysFont("palatinolinotype", 56).render("Você venceu!", True, (255, 220, 100))
    game.screen.blit(titulo, titulo.get_rect(center=(SCREEN_WIDTH // 2, 240)))
    fonte = pygame.font.SysFont("palatinolinotype", 28)
    linhas = [f"Tempo total: {minutos:02d}:{segundos:02d}",
              "ENTER: Jogar de novo   |   ESC: Menu"]
    for i, txt in enumerate(linhas):
        img = fonte.render(txt, True, (255, 255, 255))
        game.screen.blit(img, img.get_rect(center=(SCREEN_WIDTH // 2, 340 + i * 45)))

    pygame.display.flip()
    game.clock.tick(FPS)