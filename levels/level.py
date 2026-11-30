from levels.data import get_level_1
from levels.level_art import tema  # visual da fase (imagens de fundo e plataformas)

TEMA_DA_FASE = {1: "floresta"}  # "masmorra" também está pronto em levels/level_art.py


class Level:
    def __init__(self, level_number=1):
        self.level_number = level_number

        if level_number == 1:
            data = get_level_1()
        else:
            data = get_level_1()  # Depois adicionamos get_level_2() e get_level_3()

        self.name = data["name"]
        tema.usar(TEMA_DA_FASE.get(level_number, "floresta"))
        self.player_spawn = data["player_spawn"]
        self.platforms = data["platforms"]
        self.collectibles = data["collectibles"]
        self.enemies = data["enemies"]

    def is_completed(self):
        # A fase termina quando todos os coletáveis forem recolhidos
        if len(self.collectibles) == 0:
            return True
        else:
            return False

    def reset_collectibles(self):
        # recria os coletáveis da fase (usado quando o jogador morre ou dá game over)
        if self.level_number == 1:
            data = get_level_1()
        else:
            data = get_level_1()  # Depois adicionamos get_level_2() e get_level_3()
        self.collectibles = data["collectibles"]

    def draw(self, screen, current_world, camera_x=0):
        tema.draw_background(screen, current_world, camera_x)  # fundo da fase (com parallax)
        for platform in self.platforms:
            if platform.is_solid(current_world):           # só aparece no mundo dela
                tema.draw_platform(screen, platform, current_world)
