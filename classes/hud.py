from constants import (SCREEN_WIDTH, WORLD_LIGHT, NOMES_INGREDIENTES,
                       TEXTO_LUZ, TEXTO_SOMBRA)


class HUD:
    """Desenha as informações da tela: ingredientes, vidas, tempo e nome da fase."""

    def __init__(self, font):
        self.font = font

    def _cor(self, world):
        # a cor do texto muda com o mundo, para ficar legível nos dois fundos
        return TEXTO_LUZ if world == WORLD_LIGHT else TEXTO_SOMBRA

    def draw(self, screen, world, scoreboard, totais, vidas, tempo_segundos, nome_fase):
        cor = self._cor(world)

        # canto superior esquerdo: ingredientes coletados
        y = 10
        for tipo, quantidade in scoreboard.counts.items():
            total = totais.get(tipo, 0)  # quantos existem nesta fase
            texto = self.font.render(f"{NOMES_INGREDIENTES[tipo]}: {quantidade}/{total}", True, cor)
            screen.blit(texto, (10, y))
            y += 26

        # canto superior direito: fase, vidas e tempo
        minutos = int(tempo_segundos) // 60
        segundos = int(tempo_segundos) % 60
        linhas = [nome_fase, f"Vidas: {vidas}", f"Tempo: {minutos:02d}:{segundos:02d}"]
        y = 10
        for linha in linhas:
            texto = self.font.render(linha, True, cor)
            screen.blit(texto, (SCREEN_WIDTH - texto.get_width() - 12, y))
            y += 26