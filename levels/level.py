from levels.data import get_level_1, get_level_2
from levels.level_art import tema  # visual da fase (imagens de fundo e plataformas)

TEMA_DA_FASE = {
    1: "floresta",
    2: "masmorra",  # tema já pronto em levels/level_art.py para testar a transição
}


class Level:
    def __init__(self, level_number=1):
        self.level_number = level_number

        if level_number == 2:
            data = get_level_2()
        else:
            data = get_level_1()

        self.name = data["name"]
        tema.usar(TEMA_DA_FASE.get(level_number, "floresta"))
        self.player_spawn = data["player_spawn"]
        self.platforms = data["platforms"]
        self.collectibles = data["collectibles"]
        self.enemies = data["enemies"]
        self.portal = data.get("portal")

    def is_completed(self):
        # A fase termina quando todos os coletáveis forem recolhidos
        return len(self.collectibles) == 0

    def reset_collectibles(self):
        # recria os coletáveis da fase (usado quando o jogador morre ou dá game over)
        if self.level_number == 2:
            data = get_level_2()
        else:
            data = get_level_1()
        self.collectibles = data["collectibles"]

    def draw(self, screen, current_world, camera_x=0):
        tema.draw_background(screen, current_world, camera_x)  # fundo da fase (com parallax)
        for platform in self.platforms:
            if platform.is_solid(current_world):           # só aparece no mundo dela
                tema.draw_platform(screen, platform, current_world)