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


# =============================================================================
# NOVA FUNÇÃO DA FASE 3 (MASMORRA) BASEADA NO ESBOÇO DE 3 SETORES
# =============================================================================
def get_level_3():
    """Fase 3: Masmorra — dividida em Galeria dos Ecos, Poço de Cristal e Torre Sepultada."""
    ground_height = 60
    ground_y = SCREEN_HEIGHT - ground_height  # y = 660 (altura padrão do piso da fase)

    # Ponto inicial do jogador à esquerda, na entrada da Galeria dos Ecos
    player_spawn = (80, ground_y - PLAYER_SIZE)

    platforms = [
        # --- PISO DA MASMORRA E PILARES NEUTROS DE APOIO (world=None: visíveis nos dois mundos) ---
        Platform(0, ground_y, LEVEL_WIDTH, ground_height, world=None),
        Platform(530, 545, 70, 115, world=None),           # Pilar baixo: permite subir de volta se cair na Galeria
        Platform(950, 545, 70, 115, world=None),           # Pilar divisor: marca a entrada do Poço de Cristal
        Platform(1780, 545, 75, 115, world=None),          # Pilar divisor: marca a saída do Poço de Cristal
        Platform(2470, 545, 75, 115, world=None),          # Pilar final: permite retornar ao Reencontro da Torre

        # =====================================================================
        # ATO I: GALERIA DOS ECOS (x = 0 até 980) — Entrada e 1ª Bifurcação
        # =====================================================================
        Platform(165, 565, 115, 28, world=WORLD_LIGHT),    # 1º degrau de entrada (só existe na Luz)
        Platform(310, 480, 120, 28, world=WORLD_SHADOW),   # 2º degrau de entrada (só existe na Sombra)
        Platform(475, 415, 125, 28, world=None),           # Plataforma neutra onde o jogador escolhe Rota Alta ou Baixa

        # Rota Alta (caminho superior da Galeria dos Ecos)
        Platform(645, 340, 130, 28, world=WORLD_LIGHT),    # Passarela superior (Luz)
        Platform(815, 395, 120, 28, world=WORLD_SHADOW),   # Descida para reagrupar na entrada do Ato II (Sombra)

        # Rota Baixa (caminho inferior alternativo da Galeria dos Ecos)
        Platform(645, 495, 125, 28, world=WORLD_SHADOW),   # Passarela inferior (Sombra)
        Platform(815, 470, 125, 28, world=WORLD_LIGHT),    # Saída inferior (Luz)

        # =====================================================================
        # ATO II: POÇO DE CRISTAL (x = 980 até 2150) — Desvio Superior e Rota Baixa
        # =====================================================================
        Platform(985, 415, 125, 28, world=None),           # Plataforma neutra de entrada do Poço de Cristal

        # Desvio Superior / Cristais (rota alta com cristais extras sobre os fossos)
        Platform(1135, 330, 120, 28, world=WORLD_LIGHT),   # Subida do desvio (Luz)
        Platform(1300, 275, 125, 28, world=WORLD_SHADOW),  # Platô mais alto do desvio (Sombra)
        Platform(1470, 315, 125, 28, world=WORLD_LIGHT),   # Travessia superior (Luz)
        Platform(1645, 385, 125, 28, world=None),          # Plataforma neutra intermediária para trocar de rota
        Platform(1815, 320, 120, 28, world=WORLD_LIGHT),   # Salto alto após o pilar divisor (Luz)
        Platform(1975, 275, 125, 28, world=WORLD_SHADOW),  # Crista elevada antes da Torre Sepultada (Sombra)

        # Rota Baixa Paralela (passagem inferior logo acima dos fossos de cristais)
        Platform(1135, 485, 125, 28, world=WORLD_SHADOW),  # Calha baixa 1 (Sombra)
        Platform(1300, 455, 125, 28, world=WORLD_LIGHT),   # Calha baixa 2 (Luz)
        Platform(1470, 475, 125, 28, world=WORLD_SHADOW),  # Calha baixa 3 (Sombra)

        # =====================================================================
        # ATO III: TORRE SEPULTADA (x = 2150 até 3000) — Reencontro e Escalada ao Portal
        # =====================================================================
        Platform(2145, 405, 125, 28, world=None),          # Plataforma neutra de entrada da Torre Sepultada

        # Ramo Superior da Torre
        Platform(2310, 335, 120, 28, world=WORLD_LIGHT),   # Degrau superior 1 (Luz)
        Platform(2475, 295, 125, 28, world=WORLD_SHADOW),  # Degrau superior 2 (Sombra)
        Platform(2645, 335, 125, 28, world=WORLD_LIGHT),   # Ponte pré-escalada (Luz)

        # Ramo Inferior (ponto de Reencontro das duas rotas)
        Platform(2310, 480, 125, 28, world=WORLD_SHADOW),  # Passagem baixa (Sombra)
        Platform(2475, 445, 130, 28, world=WORLD_LIGHT),   # Ponto de Reencontro (Luz)
        Platform(2645, 470, 125, 28, world=WORLD_LIGHT),   # Base direita da torre (Luz)

        # Escalada Final em zigue-zague até o Portal no topo direito
        Platform(2790, 385, 115, 28, world=WORLD_SHADOW),  # 1º patamar de escalada (Sombra)
        Platform(2730, 290, 115, 28, world=WORLD_SHADOW),  # 2º patamar de escalada à esquerda (Sombra)
        Platform(2825, 205, 155, 32, world=None),          # Santuário Neutro Final onde fica o Portal (y = 205)
    ]

    collectibles = [
        # Fórmula usada: x = plataforma.x + (largura / 2) - 12 | y = plataforma.y - 34

        # --- ATO I: GALERIA DOS ECOS ---
        LightCrystal(210, 531),        # cristal na entrada (Luz)
        PenumbraDust(553, 511),        # pó de penumbra no pilar baixo da Galeria (neutro)
        LightCrystal(698, 306),        # recompensa da Rota Alta (Luz)
        DarkCrystal(695, 461),         # recompensa da Rota Baixa (Sombra)

        # --- ATO II: POÇO DE CRISTAL ---
        PenumbraDust(973, 511),        # pó de penumbra no pilar antes do Poço (neutro)
        DarkCrystal(1350, 241),        # cristal no platô alto do Desvio Superior (Sombra)
        LightCrystal(1520, 281),       # cristal na travessia superior (Luz)
        DarkCrystal(1185, 451),        # cristal na calha baixa 1 (Sombra)
        LightCrystal(1350, 421),       # cristal na calha baixa 2 (Luz)
        DarkCrystal(1995, 241),        # cristal na crista antes da Torre (Sombra)

        # --- ATO III: TORRE SEPULTADA ---
        DarkCrystal(2360, 446),        # cristal na passagem baixa do Reencontro (Sombra)
        LightCrystal(2528, 411),       # cristal no ponto de Reencontro (Luz)
        DarkCrystal(2525, 261),        # cristal no degrau superior 2 (Sombra)
        DarkCrystal(2775, 256),        # cristal no patamar final antes do portal (Sombra)
        PenumbraDust(2860, 171),       # pó de penumbra final no Santuário do Portal (neutro)
    ]

    enemies = [
        # --- ATO I: GALERIA DOS ECOS (Chão bem patrulhado nos dois mundos!) ---
        # Entrada da Galeria (antes do pilar x = 530): 1 monstro na Luz e 1 na Sombra
        Enemy(230, ground_y - ENEMY_SIZE, 190, 520, world=WORLD_LIGHT),    # patrulha o chão inicial na Luz
        Enemy(460, ground_y - ENEMY_SIZE, 190, 520, world=WORLD_SHADOW),   # patrulha o chão inicial na Sombra

        # Corredor abaixo das rotas Alta/Baixa (entre os pilares x = 530 e x = 950):
        # (Era o esqueleto que estava flutuando — agora patrulha o chão nos 2 mundos!)
        Enemy(620, ground_y - ENEMY_SIZE, 605, 940, world=WORLD_LIGHT),    # guarda do corredor na Luz
        Enemy(880, ground_y - ENEMY_SIZE, 605, 940, world=WORLD_SHADOW),   # guarda do corredor na Sombra

        # --- ATO II: POÇO DE CRISTAL (Fossos de cristais + Monstros nos trechos de chão) ---
        SpikePit(1055, ground_y - 20, 115, 20),                          # 1º fosso de cristais no fundo do Poço
        SpikePit(1235, ground_y - 20, 115, 20),                          # 2º fosso de cristais no fundo do Poço
        SpikePit(1425, ground_y - 20, 125, 20),                          # 3º fosso de cristais no fundo do Poço
        Hazard(1655, ground_y - 20, 95, 20, world=WORLD_SHADOW),         # espinhos de chão antes do pilar (Sombra)

        # Patrulha no trecho de chão após o pilar x = 1780 (entre 1860 e 2460) nos dois mundos:
        Enemy(1920, ground_y - ENEMY_SIZE, 1860, 2460, world=WORLD_LIGHT), # guarda do piso após o Poço (Luz)
        Enemy(2360, ground_y - ENEMY_SIZE, 1860, 2460, world=WORLD_SHADOW),# guarda do piso após o Poço (Sombra)

        # Guarda na plataforma alta (Luz — plataforma em y = 320 existe na Luz, não flutua!)
        Enemy(1825, 320 - ENEMY_SIZE, 1818, 1930, world=WORLD_LIGHT),

        # --- ATO III: TORRE SEPULTADA (Mais monstros no chão + Guarda do topo) ---
        SpikePit(2570, ground_y - 20, 120, 20),                          # fosso de cristais na base da Torre

        # Dupla de monstros patrulhando o piso final da Torre (entre 2695 e 2970):
        Enemy(2710, ground_y - ENEMY_SIZE, 2695, 2970, world=WORLD_LIGHT), # guarda final do piso (Luz)
        Enemy(2920, ground_y - ENEMY_SIZE, 2695, 2970, world=WORLD_SHADOW),# guarda final do piso (Sombra)

        # Guarda final no patamar superior (y = 290 existe na Sombra — bem apoiado!)
        Enemy(2740, 290 - ENEMY_SIZE, 2732, 2840, world=WORLD_SHADOW),
    ]

    # Portal de conclusão da Fase 3 posicionado no canto direito do Santuário (205 - 64 = 141)
    portal = Portal(2915, 205 - 64)

    return {
        "name": "Masmorra",
        "player_spawn": player_spawn,
        "platforms": platforms,
        "collectibles": collectibles,
        "enemies": enemies,
        "portal": portal,
    }