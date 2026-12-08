from levels.data import get_level_1, get_level_2, get_level_3  # ADIÇÃO: importa get_level_3 para carregar a Fase 3
from levels.level_art import tema  # visual da fase (imagens de fundo e plataformas)

TEMA_DA_FASE = {
    1: "floresta",
    2: "caverna",   # Caverna dos Anões
    3: "masmorra",  # ADIÇÃO: associa a Fase 3 ao tema visual da Masmorra (fundo, tochas e tiles)
}


def contar_por_tipo(itens):
    # conta quantos itens existem de cada tipo, ex.: {"light cristal": 5, ...}
    totais = {}
    for item in itens:
        totais[item.type_name] = totais.get(item.type_name, 0) + 1
    return totais


class Level:
    def __init__(self, level_number=1):
        self.level_number = level_number

        # ADIÇÃO: verifica se o número da fase é 3 antes de checar a Fase 2 e a Fase 1
        if level_number == 3:
            data = get_level_3()  # ADIÇÃO: carrega o dicionário de plataformas, itens, inimigos e portal da Fase 3
        elif level_number == 2:
            data = get_level_2()
        else:
            data = get_level_1()

        self.name = data["name"]
        tema.usar(TEMA_DA_FASE.get(level_number, "floresta"))
        self.player_spawn = data["player_spawn"]
        self.platforms = data["platforms"]
        self.collectibles = data["collectibles"]
        self.enemies = data["enemies"]
        tema.numerar_inimigos(self.enemies)  # cada inimigo ganha um visual diferente (monstros da masmorra)
        self.portal = data.get("portal")
        self.totais = contar_por_tipo(self.collectibles)  # quantos existem de cada tipo nesta fase (para a fração do HUD)

    def is_completed(self):
        # A fase termina quando todos os coletáveis forem recolhidos
        return len(self.collectibles) == 0

    def reset_collectibles(self):
        # recria os coletáveis da fase (usado quando o jogador morre ou dá game over)
        # ADIÇÃO: garante que, ao morrer ou reiniciar na Fase 3, os coletáveis dela sejam recriados
        if self.level_number == 3:
            data = get_level_3()  # ADIÇÃO: recarrega a lista original de coletáveis da Fase 3
        elif self.level_number == 2:
            data = get_level_2()
        else:
            data = get_level_1()
        self.collectibles = data["collectibles"]

    def draw(self, screen, current_world, camera_x=0):
        tema.draw_background(screen, current_world, camera_x)  # fundo da fase (com parallax)
        for platform in self.platforms:
            if platform.is_solid(current_world):           # só aparece no mundo dela
                tema.draw_platform(screen, platform, current_world)