from constants import (
    LEVEL_WIDTH, SCREEN_HEIGHT, PLAYER_SIZE, ENEMY_SIZE,
    WORLD_LIGHT, WORLD_SHADOW
)
from classes.game_object import Platform
from classes.hazard import Hazard, River, SpikePit
from classes.enemy import Enemy
from classes.collectible import LightCrystal, DarkCrystal, PenumbraDust
from classes.portal import Portal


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
        # ATO 2: VALE DO RIO E GALHOS SUSPENSOS
        # =====================================================================
        # Tronco cortado neutro (175px de altura: bloqueia o pulo direto de dentro do buraco)
        Platform(1330, 485, 140, 175, world=None),

        # Galhos alternados sobre o rio (distância horizontal <= 95px entre eles)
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
        LightCrystal(1588, 411),     # 1º galho do rio
        LightCrystal(2508, 426),     # galho 1 da grande árvore
        LightCrystal(2508, 246),     # galho 3 da grande árvore (recompensa o desvio à esquerda)

        # Cristais de SOMBRA: só sobre plataformas do mundo da Sombra
        DarkCrystal(643, 356),       # ponte de cipós
        DarkCrystal(1783, 331),      # 2º galho do rio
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
        Hazard(1225, 530 - 20, 45, 20, world=WORLD_SHADOW),

        Enemy(370, ground_y - ENEMY_SIZE, 345, 730, world=WORLD_LIGHT),
        Enemy(750, ground_y - ENEMY_SIZE, 700, 1065, world=WORLD_SHADOW),

        # --- ATO 2: RIO MORTAL NOS DOIS MUNDOS (x = 1470 até x = 2290) ---
        River(1470, ground_y - 20, 820, 20),

        # --- ATO 3: DEFESA DA GRANDE ÁRVORE ---
        Hazard(2480, ground_y - 20, 60, 20, world=WORLD_SHADOW),
        Hazard(2680, ground_y - 20, 60, 20, world=WORLD_LIGHT),
        Hazard(2860, ground_y - 20, 60, 20, world=WORLD_SHADOW),

        # Guarda da raiz da Grande Árvore
        Enemy(2520, ground_y - ENEMY_SIZE, 2420, 2960, world=WORLD_SHADOW),

        # Guarda da Copa Final (patrulha entre 2810 e 2895, sem cobrir o portal em 2905)
        Enemy(2830, 200 - ENEMY_SIZE, 2810, 2895, world=WORLD_SHADOW),
    ]

    # Portal no canto direito da Copa Final (topo da plataforma em y = 200 -> 200 - 64 = 136)
    portal = Portal(2905, 200 - 64)

    return {
        "name": "Floresta dos Elfos",
        "player_spawn": player_spawn,
        "platforms": platforms,
        "collectibles": collectibles,
        "enemies": enemies,
        "portal": portal,
    }


def get_level_2():
    """Fase 2: Caverna dos Anões — poço inicial, rio subterrâneo em 2 andares e ponte do guarda."""
    ground_height = 60
    ground_y = SCREEN_HEIGHT - ground_height  # y = 660 (solo da caverna)

    # Nasce no canto esquerdo, na entrada do poço da mina
    player_spawn = (90, ground_y - PLAYER_SIZE)

    platforms = [
        # --- CHÃO PRINCIPAL DA CAVERNA (Aparece na Luz e na Sombra) ---
        Platform(0, ground_y, LEVEL_WIDTH, ground_height, world=None),

        # =====================================================================
        # ATO 1: CHAMINÉ DA MINA E GALERIA FECHADA SUBTERRÂNEA
        # =====================================================================
        # Paredão neutro que bloqueia a passagem pelo chão (obriga a escalar à esquerda)
        Platform(330, 340, 85, 320, world=None),

        # Degraus de escalada do poço (alternando Luz e Sombra até o topo do paredão)
        Platform(165, 555, 115, 28, world=WORLD_LIGHT),    # 1º degrau (Luz)
        Platform(35, 455, 115, 28, world=WORLD_SHADOW),    # 2º degrau (Sombra)
        Platform(185, 355, 120, 28, world=WORLD_LIGHT),    # 3º degrau (Luz - alcança y = 340)

        # Galeria fechada logo após o paredão:
        Platform(415, 450, 260, 28, world=WORLD_SHADOW),   # Teto da galeria (só existe na Sombra!)
        Platform(500, 555, 90, 28, world=None),            # Plataforma suspensa central (permite alcançar o teto y = 450)
        Platform(675, 480, 155, 180, world=None),          # Parede leste da galeria (neutro nos dois mundos)

        # =====================================================================
        # ATO 2: RIO SUBTERRÂNEO E PASSARELAS EM DOIS ANDARES
        # =====================================================================
        # Andar Superior (Mundo da Luz — rota alta sobre o rio subterrâneo)
        Platform(910, 360, 130, 28, world=WORLD_LIGHT),    # 1ª passarela superior (Luz)
        Platform(1150, 300, 135, 28, world=WORLD_LIGHT),   # 2ª passarela superior (Luz)
        Platform(1410, 260, 130, 28, world=WORLD_LIGHT),   # 3ª passarela superior (Luz)
        Platform(1660, 330, 130, 28, world=WORLD_LIGHT),   # 4ª passarela superior (Luz)

        # Andar Inferior (Mundo da Sombra — pontes próximas ao nível da água)
        Platform(1020, 505, 180, 28, world=WORLD_SHADOW),  # 1ª ponte inferior (Sombra)
        Platform(1290, 465, 200, 28, world=WORLD_SHADOW),  # 2ª ponte inferior (Sombra - com guarda)
        Platform(1560, 515, 180, 28, world=WORLD_SHADOW),  # 3ª ponte inferior (Sombra)
        

        # Pilar neutro de chegada após o rio subterrâneo (y = 430)
        Platform(1860, 430, 130, 230, world=None),

        # =====================================================================
        # ATO 3: PONTE DE ROCHA DO ANÃO E SUBIDA FINAL AO PORTAL
        # =====================================================================
        Platform(2040, 390, 115, 28, world=WORLD_LIGHT),   # Degrau de entrada (Luz)

        # Plataforma grande central (340px de largura, neutra nos dois mundos)
        Platform(2210, 370, 340, 32, world=None),

        # Plataforma suspensa (Sombra): obrigatória para alcançar o cristal alto em y = 145
        Platform(2325, 265, 115, 28, world=WORLD_SHADOW),

        # Conexão da ponte grande até o Santuário Superior do portal
        Platform(2605, 285, 125, 28, world=WORLD_LIGHT),   # Degrau de conexão (Luz)
        Platform(2775, 195, 205, 32, world=WORLD_SHADOW),  # Santuário do Portal (Sombra - y = 195)
    ]

    collectibles = [
        # x = esquerda da plataforma + metade da largura - 12 | y = topo da plataforma - 34

        # --- ATO 1: POÇO E GALERIA FECHADA ---
        DarkCrystal(78, 421),          # 2º degrau da chaminé (Sombra)
        LightCrystal(533, 626),        # chão da galeria fechada (Luz - abaixo da plataforma central)
        DarkCrystal(533, 416),         # em cima do teto da galeria (Sombra)

        # --- ATO 2: RIO SUBTERRÂNEO EM DOIS ANDARES ---
        LightCrystal(1205, 266),       # 2ª passarela superior (Luz)
        LightCrystal(1463, 226),       # 3ª passarela superior (Luz)
        DarkCrystal(1098, 471),        # 1ª ponte inferior (Sombra)
        DarkCrystal(1378, 431),        # 2ª ponte inferior (Sombra)
        DarkCrystal(1638, 481),        # 3ª ponte inferior (Sombra)
        PenumbraDust(1913, 396),       # pilar neutro após o rio

        # --- ATO 3: PONTE DO ANÃO E SUBIDA FINAL ---
        LightCrystal(2085, 356),       # degrau de entrada (Luz)
        PenumbraDust(2368, 336),       # centro da ponte grande neutra
        DarkCrystal(2370, 145),        # cristal alto acima da plataforma suspensa (Sombra)
        LightCrystal(2655, 251),       # degrau de conexão (Luz)
        DarkCrystal(2830, 161),        # santuário do portal (Sombra - y = 195 - 34)
    ]

    enemies = [
        # --- ATO 1: ESPINHO DA ENTRADA E GUARDAS LIVRES NA GALERIA ---
        Hazard(235, ground_y - 20, 50, 20, world=WORLD_SHADOW),
        Enemy(610, ground_y - ENEMY_SIZE, 420, 670, world=WORLD_LIGHT),   # patrulha a galeria toda na Luz
        Enemy(440, ground_y - ENEMY_SIZE, 420, 670, world=WORLD_SHADOW),  # patrulha a galeria toda na Sombra

        # --- ATO 2: FOSSO DE CRISTAIS MORTAL NOS DOIS MUNDOS (x = 830 até x = 1860) ---
        # (antes era um rio subterrâneo; trocado por cristais pontudos, que combinam mais com a caverna)
        SpikePit(830, ground_y - 20, 1030, 20),

        Hazard(1250, 300 - 20, 30, 20, world=WORLD_LIGHT),              # espinho na ponta da 2ª passarela
        Hazard(1710, 330 - 20, 30, 20, world=WORLD_LIGHT),   # espinho que obriga a pular antes de sair da passarela
        Enemy(1310, 465 - ENEMY_SIZE, 1295, 1475, world=WORLD_SHADOW),  # guarda na 2ª ponte inferior
        Enemy(1120, 505 - ENEMY_SIZE, 1085, 1195, world=WORLD_SHADOW, speed=1),  # guarda da 1ª ponte inferior
        Enemy(1660, 515 - ENEMY_SIZE, 1625, 1735, world=WORLD_SHADOW, speed=1),  # guarda da 3ª ponte inferior

        # --- ATO 3: ESPINHOS NO FUNDO DA CAVERNA E GUARDA DA PONTE GRANDE ---
        Hazard(2080, ground_y - 20, 55, 20, world=WORLD_LIGHT),
        Hazard(2310, ground_y - 20, 55, 20, world=WORLD_SHADOW),
        Hazard(2540, ground_y - 20, 55, 20, world=WORLD_LIGHT),
        Hazard(2770, ground_y - 20, 55, 20, world=WORLD_SHADOW),

        # Patrulhas no fundo da caverna (caso o jogador caia das plataformas)
        Enemy(2150, ground_y - ENEMY_SIZE, 2010, 2500, world=WORLD_SHADOW),
        Enemy(2620, ground_y - ENEMY_SIZE, 2480, 2960, world=WORLD_LIGHT),
        

        # Guarda da Ponte Grande (futuro Anão Rabugento! Patrulha entre 2220 e 2535 na Luz)
        Enemy(2230, 370 - ENEMY_SIZE, 2220, 2535, world=WORLD_LIGHT),
    ]

    # Portal no canto direito do Santuário Superior (topo em y = 195 -> 195 - 64 = 131)
    portal = Portal(2915, 195 - 64)

    return {
        "name": "Caverna dos Anões",
        "player_spawn": player_spawn,
        "platforms": platforms,
        "collectibles": collectibles,
        "enemies": enemies,
        "portal": portal,
    }