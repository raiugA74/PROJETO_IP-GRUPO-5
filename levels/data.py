from constants import (
    LEVEL_WIDTH, SCREEN_HEIGHT, PLAYER_SIZE, ENEMY_SIZE,
    WORLD_LIGHT, WORLD_SHADOW
)
from classes.game_object import Platform
from classes.hazard import Hazard, River, SpikePit
from classes.enemy import Enemy
from classes.collectible import LightCrystal, DarkCrystal, PenumbraDust, ExtraLife, Shield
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

        # Utilitários estratégicos:
        PenumbraDust(560, 620),      # chão inicial, entre os espinhos, ajuda a enxergar a 1ª subida
        ExtraLife(2315, 506),        # vida extra na chegada à base da Grande Árvore (recupera pós-rio)
        Shield(2385, 506),           # escudo na borda da base da Grande Árvore (protege contra o guarda e espinhos da raiz)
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
        Enemy(2830, 200 - ENEMY_SIZE, 2810, 2895, world=WORLD_SHADOW, speed=1),  # mais lento para dar tempo de pegar o cristal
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
        # ATO 1: CHAMINÉ DA MINA E GALERIA SUBTERRÂNEA LIMPA (SEM PLATAFORMA NO MEIO)
        # =====================================================================
        # Paredão neutro que bloqueia a passagem pelo chão (obriga a escalar à esquerda)
        Platform(330, 340, 85, 320, world=None),

        # Degraus de escalada do poço (alternando Luz e Sombra até o topo do paredão)
        Platform(165, 555, 115, 28, world=WORLD_LIGHT),    # 1º degrau (Luz)
        Platform(35, 455, 115, 28, world=WORLD_SHADOW),    # 2º degrau (Sombra)
        Platform(185, 355, 120, 28, world=WORLD_LIGHT),    # 3º degrau (Luz - alcança y = 340)

        # Galeria logo após o paredão (plataforma central removida; subida em 2 degraus alternados):
        Platform(420, 535, 115, 28, world=WORLD_LIGHT),    # 1º degrau da galeria (Luz)
        Platform(545, 440, 130, 28, world=WORLD_SHADOW),   # 2º degrau alto da galeria (Sombra)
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

        # --- ATO 1: POÇO E GALERIA ---
        DarkCrystal(78, 421),          # 2º degrau da chaminé (Sombra)
        LightCrystal(533, 626),        # chão da galeria (Luz)
        DarkCrystal(598, 406),         # degrau alto da galeria (Sombra)

        # --- ATO 2: RIO SUBTERRÂNEO EM DOIS ANDARES ---
        LightCrystal(1205, 266),       # 2ª passarela superior (Luz)
        LightCrystal(1463, 226),       # 3ª passarela superior (Luz)
        DarkCrystal(1098, 471),        # 1ª ponte inferior (Sombra)
        DarkCrystal(1378, 431),        # 2ª ponte inferior (Sombra)
        DarkCrystal(1638, 481),        # 3ª ponte inferior (Sombra)
        PenumbraDust(1913, 396),       # pilar neutro após o rio

        # --- ATO 3: PONTE DO ANÃO E SUBIDA FINAL ---
        LightCrystal(2085, 356),       # degrau de entrada (Luz)
        Shield(2225, 336),             # escudo na entrada da Ponte Grande (direto na rota antes do guarda da ponte)
        PenumbraDust(2368, 336),       # centro da ponte grande neutra
        DarkCrystal(2370, 145),        # cristal alto acima da plataforma suspensa (Sombra)
        ExtraLife(2495, 336),          # vida extra após passar pelo guarda da Ponte Grande (antes da subida final)
        LightCrystal(2655, 251),       # degrau de conexão (Luz)
        DarkCrystal(2830, 161),        # santuário do portal (Sombra - y = 195 - 34)
    ]

    enemies = [
        # --- ATO 1: ESPINHO DA ENTRADA E GUARDAS LIVRES NA GALERIA ---
        Hazard(235, ground_y - 20, 50, 20, world=WORLD_SHADOW),
        Enemy(610, ground_y - ENEMY_SIZE, 420, 670, world=WORLD_LIGHT),   # patrulha a galeria toda na Luz
        Enemy(440, ground_y - ENEMY_SIZE, 420, 670, world=WORLD_SHADOW),  # patrulha a galeria toda na Sombra

        # --- ATO 2: FOSSO DE CRISTAIS MORTAL NOS DOIS MUNDOS (x = 830 até x = 1860) ---
        SpikePit(830, ground_y - 20, 1030, 20),

        Hazard(1250, 300 - 20, 30, 20, world=WORLD_LIGHT),              # espinho na ponta da 2ª passarela
        Hazard(1710, 330 - 20, 30, 20, world=WORLD_LIGHT),              # espinho que obriga a pular antes de sair da passarela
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
# FASE 3 (MASMORRA) — MODO DIFÍCIL: PLATAFORMAS ESTREITAS, ESPINHOS AÉREOS E GUARDAS VELOZES
# =============================================================================
def get_level_3():
    """Fase 3: Masmorra — desafio máximo com plataformas estreitas, troca rápida e guardas velozes."""
    ground_height = 60
    ground_y = SCREEN_HEIGHT - ground_height  # y = 660 (altura padrão do piso da fase)

    # Ponto inicial do jogador à esquerda, na entrada da Galeria dos Ecos
    player_spawn = (80, ground_y - PLAYER_SIZE)

    platforms = [
        # --- PISO DA MASMORRA E 2 PILARES DIVISORES ALTOS (world=None) ---
        Platform(0, ground_y, LEVEL_WIDTH, ground_height, world=None),
        Platform(975, 515, 65, 145, world=None),           # Pilar alto 1: separa a Galeria do Poço de Cristal
        Platform(1805, 515, 70, 145, world=None),          # Pilar alto 2: separa o Poço da Torre Sepultada

        # =====================================================================
        # ATO I: GALERIA DOS ECOS (x = 0 até 975) — Plataformas mais estreitas (95px)
        # =====================================================================
        Platform(155, 560, 95, 28, world=WORLD_LIGHT),     # 1º degrau (Luz)
        Platform(310, 470, 95, 28, world=WORLD_SHADOW),    # 2º degrau (Sombra)
        Platform(465, 395, 100, 28, world=WORLD_LIGHT),    # 3º degrau de bifurcação (só na Luz)

        # Rota Alta (Sombra -> Luz, espaçada e estreita)
        Platform(620, 305, 95, 28, world=WORLD_SHADOW),    # Passarela superior (Sombra)
        Platform(775, 365, 95, 28, world=WORLD_LIGHT),     # Saída superior (Luz)

        # Rota Baixa (Sombra -> Luz, bem separada da Rota Alta e do pilar)
        Platform(665, 505, 95, 28, world=WORLD_SHADOW),    # Passarela inferior (Sombra)
        Platform(825, 495, 95, 28, world=WORLD_LIGHT),     # Saída inferior (Luz)

        # =====================================================================
        # ATO II: POÇO DE CRISTAL (x = 1040 até 2140) — Saltos longos com espinhos aéreos
        # =====================================================================
        Platform(1055, 405, 95, 28, world=WORLD_SHADOW),   # Entrada do Poço (só na Sombra)

        # Desvio Superior / Cristais (Luz -> Sombra -> Luz -> Sombra -> Luz -> Sombra)
        Platform(1205, 310, 95, 28, world=WORLD_LIGHT),    # Subida do desvio (Luz)
        Platform(1365, 255, 95, 28, world=WORLD_SHADOW),   # Platô alto do desvio (Sombra)
        Platform(1530, 310, 95, 28, world=WORLD_LIGHT),    # Travessia superior (Luz)
        Platform(1685, 395, 90, 28, world=WORLD_SHADOW),   # Ponte estreita antes do 2º pilar (Sombra)
        Platform(1885, 310, 95, 28, world=WORLD_LIGHT),    # Salto alto após o pilar divisor (Luz)
        Platform(2040, 260, 95, 28, world=WORLD_SHADOW),   # Crista antes da Torre Sepultada (Sombra)

        # Rota Baixa Paralela sobre os fossos de cristais (Luz -> Sombra -> Luz)
        Platform(1225, 505, 95, 28, world=WORLD_LIGHT),    # Calha baixa 1 (Luz)
        Platform(1390, 465, 95, 28, world=WORLD_SHADOW),   # Calha baixa 2 (Sombra)
        Platform(1555, 500, 95, 28, world=WORLD_LIGHT),    # Calha baixa 3 (Luz)

        # =====================================================================
        # ATO III: TORRE SEPULTADA (x = 2180 até 3000) — Escalada final dupla com guardas
        # =====================================================================
        Platform(2190, 400, 95, 28, world=WORLD_LIGHT),    # Entrada da Torre (só na Luz)

        # Ramo Superior da Torre (Sombra -> Luz)
        Platform(2345, 320, 95, 28, world=WORLD_SHADOW),   # Degrau superior 1 (Sombra)
        Platform(2505, 280, 95, 28, world=WORLD_LIGHT),    # Degrau superior 2 (Luz)

        # Ramo Inferior / Reencontro (Sombra -> Luz)
        Platform(2365, 500, 95, 28, world=WORLD_SHADOW),   # Passagem baixa (Sombra)
        Platform(2525, 455, 100, 28, world=WORLD_LIGHT),   # Ponto de Reencontro (Luz)

        # Escalada Final em escada diagonal até o Portal (vão livre, sem sobreposição)
        Platform(2675, 385, 95, 28, world=WORLD_LIGHT),    # 1º patamar de escalada (Luz - com guarda!)
        Platform(2635, 285, 95, 28, world=WORLD_SHADOW),   # 2º patamar deslocado à esquerda (Sombra - com guarda!)
        Platform(2825, 205, 155, 32, world=WORLD_LIGHT),   # Santuário Final do Portal (Luz - vão livre de 95px)
    ]

    collectibles = [
        # Fórmula: x = plataforma.x + (largura / 2) - 12 | y = plataforma.y - 34

        # --- ATO I: GALERIA DOS ECOS ---
        LightCrystal(190, 526),        # degrau 1 (Luz)
        LightCrystal(503, 361),        # bifurcação (Luz)
        DarkCrystal(655, 271),         # Rota Alta (Sombra)
        DarkCrystal(700, 471),         # Rota Baixa (Sombra)
        LightCrystal(810, 331),        # saída superior antes do pilar (Luz)

        # --- ATO II: POÇO DE CRISTAL ---
        DarkCrystal(1400, 221),        # platô alto do Desvio Superior (Sombra)
        LightCrystal(1565, 276),       # travessia superior (Luz)
        LightCrystal(1260, 471),       # calha baixa 1 (Luz)
        DarkCrystal(1425, 431),        # calha baixa 2 (Sombra)
        LightCrystal(1590, 466),       # calha baixa 3 (Luz)
        DarkCrystal(2075, 226),        # crista antes da Torre (Sombra)

        # --- ATO III: TORRE SEPULTADA ---
        DarkCrystal(2400, 466),        # passagem baixa do Reencontro (Sombra)
        LightCrystal(2563, 421),       # ponto de Reencontro (Luz)
        LightCrystal(2540, 246),       # degrau superior 2 (Luz)
        DarkCrystal(2670, 251),        # patamar alto antes do portal (Sombra)
        LightCrystal(2850, 171),       # cristal final no Santuário do Portal (Luz)

        # --- Utilitários estratégicos ---
        PenumbraDust(1240, 636),       # chão entre os dois primeiros fossos (ajuda a ler a travessia do Poço)
        ExtraLife(1828, 481),          # vida extra no topo do 2º pilar divisor (recuperação merecida pós-Poço)
        PenumbraDust(2225, 366),       # pó de penumbra na entrada da Torre (mostra a bifurcação alta/baixa)
        Shield(2640, 351),             # escudo na base da escalada final (3s protegem contra os 2 guardas finais)
    ]

    enemies = [
        # --- ATO I: GALERIA DOS ECOS (Fosso inicial + Espinhos aéreos + 6 guardas no chão) ---
        SpikePit(285, ground_y - 20, 95, 20),                                       # fosso de cristais logo no início
        Hazard(622, 305 - 20, 26, 20, world=WORLD_SHADOW),                          # espinho na ponta da Rota Alta
        Hazard(985, 515 - 20, 45, 20, world=WORLD_LIGHT),                           # espinhos no topo do 1º pilar (impede descanso!)

        # Patrulhas antes do fosso inicial:
        Enemy(165, ground_y - ENEMY_SIZE, 145, 270, world=WORLD_LIGHT, speed=3),    # guarda rápido 1 (Luz)
        Enemy(235, ground_y - ENEMY_SIZE, 145, 270, world=WORLD_SHADOW, speed=3),   # guarda rápido 1 (Sombra)

        # Patrulhas no corredor longo entre o fosso inicial (380) e o 1º pilar (975):
        Enemy(420, ground_y - ENEMY_SIZE, 395, 960, world=WORLD_LIGHT, speed=4),    # guarda muito rápido (Luz)
        Enemy(680, ground_y - ENEMY_SIZE, 395, 960, world=WORLD_LIGHT, speed=3),    # 2º guarda rápido (Luz)
        Enemy(540, ground_y - ENEMY_SIZE, 395, 960, world=WORLD_SHADOW, speed=4),   # guarda muito rápido (Sombra)
        Enemy(890, ground_y - ENEMY_SIZE, 395, 960, world=WORLD_SHADOW, speed=3),   # 2º guarda rápido (Sombra)

        # --- ATO II: POÇO DE CRISTAL (Fossos + Espinhos aéreos + Corredor denso pós-pilar) ---
        SpikePit(1110, ground_y - 20, 115, 20),                                     # 1º fosso de cristais no Poço
        SpikePit(1295, ground_y - 20, 115, 20),                                     # 2º fosso de cristais no Poço
        SpikePit(1485, ground_y - 20, 125, 20),                                     # 3º fosso de cristais no Poço
        Hazard(1690, ground_y - 20, 95, 20, world=WORLD_SHADOW),                    # espinhos antes do 2º pilar (Sombra)

        # Espinhos aéreos nas travessias do Poço:
        Hazard(1532, 310 - 20, 26, 20, world=WORLD_LIGHT),                          # espinho na ponta da travessia superior
        Hazard(1455, 465 - 20, 26, 20, world=WORLD_SHADOW),                         # espinho na ponta da calha baixa 2

        # Corredor inferior entre o 2º pilar (1875) e o fosso da Torre (2585):
        Enemy(1900, ground_y - ENEMY_SIZE, 1885, 2565, world=WORLD_LIGHT, speed=4), # guarda muito rápido (Luz)
        Enemy(2150, ground_y - ENEMY_SIZE, 1885, 2565, world=WORLD_LIGHT, speed=3), # 2º guarda (Luz)
        Enemy(2040, ground_y - ENEMY_SIZE, 1885, 2565, world=WORLD_SHADOW, speed=4),# guarda muito rápido (Sombra)
        Enemy(2450, ground_y - ENEMY_SIZE, 1885, 2565, world=WORLD_SHADOW, speed=3),# 2º guarda (Sombra)

        # --- ATO III: TORRE SEPULTADA (Corredor final lotado + Dupla guarda na escalada) ---
        SpikePit(2585, ground_y - 20, 120, 20),                                     # fosso de cristais na base da Torre
        Hazard(2825, ground_y - 20, 60, 20, world=WORLD_LIGHT),                     # espinhos no piso sob o portal (Luz)

        # Quarteto de guardas no piso final da Torre (entre 2715 e 2975):
        Enemy(2720, ground_y - ENEMY_SIZE, 2715, 2975, world=WORLD_LIGHT, speed=4), # guarda veloz 1 (Luz)
        Enemy(2920, ground_y - ENEMY_SIZE, 2715, 2975, world=WORLD_LIGHT, speed=3), # guarda veloz 2 (Luz)
        Enemy(2760, ground_y - ENEMY_SIZE, 2715, 2975, world=WORLD_SHADOW, speed=4),# guarda veloz 1 (Sombra)
        Enemy(2950, ground_y - ENEMY_SIZE, 2715, 2975, world=WORLD_SHADOW, speed=3),# guarda veloz 2 (Sombra)

        # Dupla de guardas protegendo os dois últimos degraus da subida ao portal:
        Enemy(2680, 385 - ENEMY_SIZE, 2678, 2750, world=WORLD_LIGHT, speed=1),      # guarda no 1º patamar (Luz)
        Enemy(2640, 285 - ENEMY_SIZE, 2638, 2710, world=WORLD_SHADOW, speed=1),     # guarda no 2º patamar (Sombra)
    ]

    # Portal de conclusão da Fase 3 no Santuário Superior (Luz - topo em y = 205 -> 205 - 64 = 141)
    portal = Portal(2915, 205 - 64)

    return {
        "name": "Masmorra",
        "player_spawn": player_spawn,
        "platforms": platforms,
        "collectibles": collectibles,
        "enemies": enemies,
        "portal": portal,
    }