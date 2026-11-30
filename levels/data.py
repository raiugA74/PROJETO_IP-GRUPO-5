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
        Platform(1095, 530, 185, 130, world=WORLD_SHADOW), # Rocha roxa da transição (130px de altura)

        # =====================================================================
        # ATO 2: VALE DOS ESPINHOS E GALHOS SUSPENSOS
        # =====================================================================
        # Tronco cortado neutro (175px de altura: bloqueia o pulo direto de dentro do buraco)
        Platform(1330, 485, 140, 175, world=None),

        # Galhos alternados sobre o fosso (distância horizontal <= 95px entre eles)
        Platform(1535, 445, 130, 28, world=WORLD_LIGHT),   # 1º galho (Luz)
        Platform(1730, 365, 130, 28, world=WORLD_SHADOW),  # 2º galho mais alto (Sombra)
        Platform(1925, 435, 130, 28, world=WORLD_LIGHT),   # 3º galho de descida (Luz)
        Platform(2100, 515, 135, 28, world=WORLD_SHADOW),  # 4º galho de saída (Sombra)

        # =====================================================================
        # ATO 3: SUBIDA PELA GRANDE ÁRVORE ÉLFICA (Zigue-zague obrigatório)
        # =====================================================================
        # Base do tronco milenar (neutro nos dois mundos)
        Platform(2290, 540, 120, 120, world=None),

        # Galhos alternados: o Galho 3 (Luz) agora é obrigatório para alcançar o topo
        Platform(2455, 460, 130, 28, world=WORLD_LIGHT),   # Galho 1 (Luz - direita)
        Platform(2645, 375, 130, 28, world=WORLD_SHADOW),  # Galho 2 (Sombra - mais à direita)
        Platform(2455, 280, 130, 28, world=WORLD_LIGHT),   # Galho 3 (Luz - volta à esquerda)

        # Copa / Santuário Final (Sombra): 175px acima do Galho 2 (sem atalho direto)
        Platform(2720, 200, 250, 32, world=WORLD_SHADOW),
    ]

    collectibles = [
        # x = esquerda da plataforma + metade da largura - 12 | y = topo da plataforma - 34

        # Cristais de LUZ: só sobre plataformas do mundo da Luz
        LightCrystal(468, 436),      # galho baixo
        LightCrystal(825, 281),      # galho alto
        LightCrystal(1588, 411),     # 1º galho do fosso
        LightCrystal(2508, 426),     # galho 1 da grande árvore
        LightCrystal(2508, 246),     # galho 3 da grande árvore (recompensa o desvio à esquerda)

        # Cristais de SOMBRA: só sobre plataformas do mundo da Sombra
        DarkCrystal(643, 356),       # ponte de cipós
        DarkCrystal(1783, 331),      # 2º galho do fosso
        DarkCrystal(2698, 341),      # galho 2 da grande árvore
        DarkCrystal(2833, 166),      # copa final (y = 200 - 34)

        # Pó de penumbra: só sobre plataformas neutras (existem nos dois mundos)
        PenumbraDust(43, 411),       # barranco alto esquerdo
        PenumbraDust(250, 526),      # rocha baixa esquerda
        PenumbraDust(1388, 451),     # tronco cortado (y = 485 - 34)
        PenumbraDust(2338, 506),     # base da grande árvore
    ]

    enemies = [
        # --- ATO 1: ESPINHOS E GUARDAS DA CLAREIRA ---
        Hazard(450, ground_y - 20, 48, 20, world=WORLD_LIGHT),
        Hazard(640, ground_y - 20, 48, 20, world=WORLD_SHADOW),
        Hazard(810, ground_y - 20, 48, 20, world=WORLD_LIGHT),
        Hazard(865, 315 - 20, 36, 20, world=WORLD_LIGHT),
        Hazard(1225, 530 - 20, 45, 20, world=WORLD_SHADOW),  # ajustado para y = 530

        Enemy(370, ground_y - ENEMY_SIZE, 345, 730, world=WORLD_LIGHT),
        Enemy(750, ground_y - ENEMY_SIZE, 700, 1065, world=WORLD_SHADOW),

        # --- ATO 3: DEFESA DA GRANDE ÁRVORE ---
        Hazard(2480, ground_y - 20, 60, 20, world=WORLD_SHADOW),
        Hazard(2680, ground_y - 20, 60, 20, world=WORLD_LIGHT),
        Hazard(2860, ground_y - 20, 60, 20, world=WORLD_SHADOW),

        # Guarda da raiz da Grande Árvore
        Enemy(2520, ground_y - ENEMY_SIZE, 2420, 2960, world=WORLD_SHADOW),

        # Guarda da Copa Final (ajustado para y = 200, deixando 110px livres à esquerda)
        Enemy(2845, 200 - ENEMY_SIZE, 2830, 2960, world=WORLD_SHADOW),
    ]

    # --- ATO 2: FOSSO MORTAL NOS DOIS MUNDOS (x = 1470 até x = 2290) ---
    # Preenche todo o vão entre o tronco cortado e a Grande Árvore (caiu = morreu)
    for x_fosso in range(1470, 2290, 41):
        enemies.append(Hazard(x_fosso, ground_y - 20, 41, 20, world=WORLD_LIGHT))
        enemies.append(Hazard(x_fosso, ground_y - 20, 41, 20, world=WORLD_SHADOW))

    return {
        "name": "Floresta dos Elfos",
        "player_spawn": player_spawn,
        "platforms": platforms,
        "collectibles": collectibles,
        "enemies": enemies,
    }