from constants import (
    LEVEL_WIDTH, SCREEN_HEIGHT, PLAYER_SIZE, ENEMY_SIZE,
    WORLD_LIGHT, WORLD_SHADOW
)
from classes.game_object import Platform
from classes.hazard import Hazard
from classes.enemy import Enemy
from classes.collectible import LightCrystal, DarkCrystal, PenumbraDust


def get_level_1():
    ground_height = 60
    ground_y = SCREEN_HEIGHT - ground_height  # y = 660 (solo da floresta)

    # Nasce no canto esquerdo, na entrada da floresta
    player_spawn = (130, ground_y - PLAYER_SIZE)

    platforms = [
        # --- CHÃO PRINCIPAL E MONTANHAS INICIAIS (Aparecem na Luz e na Sombra) ---
        Platform(0, ground_y, LEVEL_WIDTH, ground_height, world=None),
        Platform(190, 560, 145, 100, world=None),   # Rocha baixa esquerda (nos dois mundos)
        Platform(0, 445, 110, 215, world=None),     # Barranco alto esquerdo (nos dois mundos)

        # =====================================================================
        # ATO 1: CLAREIRA INICIAL E ROCHAS ANTIGAS
        # =====================================================================
        # MUNDO DA LUZ
        Platform(415, 470, 130, 28, world=WORLD_LIGHT),    # Galho baixo centro-esquerda
        Platform(770, 315, 135, 28, world=WORLD_LIGHT),    # Galho alto centro-direita
        Platform(1010, 365, 115, 28, world=WORLD_LIGHT),   # Ramo elevado direito

        # MUNDO DA SOMBRA
        Platform(590, 390, 130, 28, world=WORLD_SHADOW),   # Ponte de cipós central
        Platform(910, 460, 130, 28, world=WORLD_SHADOW),   # Galho sombrio direito
        Platform(1095, 555, 185, 105, world=WORLD_SHADOW), # Rocha roxa da transição

        # =====================================================================
        # ATO 2: VALE DOS ESPINHOS E GALHOS SUSPENSOS
        # =====================================================================
        # Tronco cortado neutro (ponto seguro antes do fosso de espinhos)
        Platform(1330, 535, 140, 125, world=None),

        # Galhos alternados sobre o fosso (distância horizontal <= 95 de largua(px) entre eles)
        Platform(1535, 445, 130, 28, world=WORLD_LIGHT),   # 1º galho (Luz)
        Platform(1730, 365, 130, 28, world=WORLD_SHADOW),  # 2º galho mais alto (Sombra)
        Platform(1925, 435, 130, 28, world=WORLD_LIGHT),   # 3º galho de descida (Luz)
        Platform(2100, 515, 135, 28, world=WORLD_SHADOW),  # 4º galho de saída (Sombra)

        # =====================================================================
        # ATO 3: SUBIDA PELA GRANDE ÁRVORE ÉLFICA
        # =====================================================================
        # Base do tronco milenar (neutro nos dois mundos)
        Platform(2290, 540, 120, 120, world=None),

        # Galhos em zigue-zague subindo o tronco (todos com <= 120 de largura(px) de vão)
        Platform(2455, 445, 130, 28, world=WORLD_LIGHT),   # Galho 1 (direita)
        Platform(2645, 355, 130, 28, world=WORLD_SHADOW),  # Galho 2 (mais à direita)
        Platform(2455, 275, 130, 28, world=WORLD_LIGHT),   # Galho 3 (volta à esquerda)

        # Copa / Santuário Final (Sombra): vão de apenas 120 de largura(px) a partir do Galho 3
        Platform(2705, 235, 265, 32, world=WORLD_SHADOW),
    ]

    collectibles = [
        # x = esquerda da plataforma + metade da largura - 12 | y = topo da plataforma - 34

        # Cristais de LUZ: só sobre plataformas do mundo da Luz
        LightCrystal(468, 436),      # galho baixo
        LightCrystal(825, 281),      # galho alto
        LightCrystal(1588, 411),     # 1º galho do fosso
        LightCrystal(2508, 411),     # galho 1 da grande árvore

        # Cristais de SOMBRA: só sobre plataformas do mundo da Sombra
        DarkCrystal(643, 356),       # ponte de cipós
        DarkCrystal(1783, 331),      # 2º galho do fosso
        DarkCrystal(2698, 321),      # galho 2 da grande árvore
        DarkCrystal(2825, 201),      # copa final

        # Pó de penumbra: só sobre plataformas neutras (existem nos dois mundos)
        PenumbraDust(43, 411),       # barranco alto esquerdo
        PenumbraDust(250, 526),      # rocha baixa esquerda
        PenumbraDust(1388, 501),     # tronco cortado
        PenumbraDust(2338, 506),     # base da grande árvore
    ]

    enemies = [
        # --- ATO 1: ESPINHOS E GUARDAS DA CLAREIRA ---
        Hazard(450, ground_y - 20, 48, 20, world=WORLD_LIGHT),
        Hazard(640, ground_y - 20, 48, 20, world=WORLD_SHADOW),
        Hazard(810, ground_y - 20, 48, 20, world=WORLD_LIGHT),
        Hazard(865, 315 - 20, 36, 20, world=WORLD_LIGHT),
        Hazard(1225, 555 - 20, 45, 20, world=WORLD_SHADOW),

        Enemy(370, ground_y - ENEMY_SIZE, 345, 730, world=WORLD_LIGHT),
        Enemy(750, ground_y - ENEMY_SIZE, 700, 1065, world=WORLD_SHADOW),

        # --- ATO 2: FOSSO DE RAÍZES ESPINHOSAS ---
        Hazard(1500, ground_y - 20, 180, 20, world=WORLD_LIGHT),
        Hazard(1680, ground_y - 20, 180, 20, world=WORLD_SHADOW),
        Hazard(1860, ground_y - 20, 180, 20, world=WORLD_LIGHT),
        Hazard(2040, ground_y - 20, 180, 20, world=WORLD_SHADOW),

        # Patrulha na clareira após o fosso
        Enemy(2110, ground_y - ENEMY_SIZE, 2050, 2280, world=WORLD_LIGHT),

        # --- ATO 3: DEFESA DA GRANDE ÁRVORE ---
        Hazard(2480, ground_y - 20, 60, 20, world=WORLD_SHADOW),
        Hazard(2680, ground_y - 20, 60, 20, world=WORLD_LIGHT),
        Hazard(2860, ground_y - 20, 60, 20, world=WORLD_SHADOW),

        # Guarda da raiz da Grande Árvore
        Enemy(2520, ground_y - ENEMY_SIZE, 2420, 2960, world=WORLD_SHADOW),

        # Guarda da Copa Final (patrulha só a metade direita, deixando 115 de largura(px) livres para pousar)
        Enemy(2840, 235 - ENEMY_SIZE, 2820, 2960, world=WORLD_SHADOW),
    ]

    return {
        "name": "Floresta dos Elfos",
        "player_spawn": player_spawn,
        "platforms": platforms,
        "collectibles": collectibles,
        "enemies": enemies,
    }