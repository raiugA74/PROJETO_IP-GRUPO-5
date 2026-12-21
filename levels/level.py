from levels.data import (
    get_level_1, get_level_2, get_level_3,
    get_level_4, get_level_5, get_level_6,
)
from levels.level_art import tema  # visual da fase (imagens de fundo e plataformas)

TEMA_DA_FASE = {
    1: "floresta",
    2: "floresta",
    3: "caverna",
    4: "caverna",
    5: "masmorra",
    6: "masmorra",
}

FASES = {
    1: get_level_1,
    2: get_level_2,
    3: get_level_3,
    4: get_level_4,
    5: get_level_5,
    6: get_level_6,
}


class Level:
    def __init__(self, level_number=1):
        self.level_number = level_number
        data = FASES.get(level_number, get_level_1)()

        self.name = data["name"]
        tema.usar(TEMA_DA_FASE.get(level_number, "floresta"))
        self.player_spawn = data["player_spawn"]
        self.platforms = data["platforms"]
        self.collectibles = data["collectibles"]
        self.enemies = data["enemies"]
        tema.numerar_inimigos(self.enemies)
        self.portal = data.get("portal")

    def is_completed(self):
        return len(self.collectibles) == 0

    def reset_collectibles(self):
        data = FASES.get(self.level_number, get_level_1)()
        self.collectibles = data["collectibles"]

    def draw(self, screen, current_world, camera_x=0):
        tema.draw_background(screen, current_world, camera_x)
        for platform in self.platforms:
            if platform.is_solid(current_world):
                tema.draw_platform(screen, platform, current_world)