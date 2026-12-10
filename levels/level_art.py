# Visual das fases (tema "floresta" na Fase 1, "masmorra" pronto para usar depois)
# Só muda a aparência: posições e colisões continuam vindo de levels/data.py.
#
# - Fundo: assets/images/fases/<tema>_fundo.png
#     Luz    = a imagem um pouco escurecida e desfocada (pra não confundir com as plataformas de verdade)
#     Sombra = a mesma imagem tingida com a cor do mundo da Sombra
# - Plataformas: pedaços recortados de assets/images/fases/<tema>_tiles.png
# - Espinhos e inimigos: pixel art desenhada por código, combinando com o tema
# Se alguma imagem não carregar, o jogo desenha cores simples e não quebra.

import math
import random
import pygame

from constants import (SCREEN_WIDTH, SCREEN_HEIGHT, WORLD_LIGHT, LEVEL_WIDTH,
                       BG_LIGHT, BG_SHADOW, PLAT_LIGHT, PLAT_SHADOW)

PASTA = "assets/images/fases/"
ESCALA = 2   # tamanho de cada "pixel" dos espinhos
ESCALA_INIMIGO = 1.44  # desenho dos inimigos 44% maior (20% + 20%) (a colisão continua do tamanho original)

# Parallax: o fundo anda mais devagar que a câmera (0.5 = metade da velocidade).
# Isso dá sensação de profundidade e faz a imagem cobrir a fase inteira sem esticar.
PARALLAX = 0.5
LARGURA_FUNDO = SCREEN_WIDTH + int((LEVEL_WIDTH - SCREEN_WIDTH) * PARALLAX)

# ---------------------------------------------------------------------------
# Configuração de cada tema
#   fundo_zoom / fundo_corte_x: amplia a imagem pro chão dela bater com o chão do jogo (y = 660)
#                               e escolhe qual parte dela aparece (ela é mais larga que a tela)
#   tampa:  recorte (x, y, largura, altura) do topo das plataformas na imagem de peças
#   superficie: em que linha da tampa fica o "chão" onde o jogador pisa (o que fica acima é enfeite, ex: folhas)
#   corpo:  recorte da parte de baixo das plataformas (repetido como azulejo)
#   ponte:  recorte do enfeite pendurado embaixo das plataformas finas
#   zoom_pecas: quanto as peças são ampliadas
# ---------------------------------------------------------------------------
TEMAS = {
    "floresta": {
        "fundo": "floresta_fundo.png", "fundo_zoom": 660 / 435, "fundo_corte_x": 250,
        "tiles": "floresta_tiles.png",
        "tampa": (356, 32, 182, 38), "superficie": 14, "ponta_esq": 18, "ponta_dir": 18,
        "corpo": (840, 70, 56, 58),
        "ponte": (556, 58, 92, 42),
        "zoom_pecas": 1.4,
        "escurecer_luz": (196, 190, 180),       # a Luz fica quase igual à foto
        "cor_sombra": (112, 80, 192),           # Sombra roxa (como o canto direito da imagem)
        "cor_sombra_plat": (214, 184, 255),
        "tochas": [],
        "particulas": True,                     # pólen dourado (Luz) / faíscas roxas (Sombra)
        "brilho_luz": (255, 220, 120), "brilho_sombra": (190, 110, 255),
        "espinhos": {"light": "espinho_floresta.png", "shadow": "espinho_floresta.png"},  # em assets/images/espinhos/
        "escurecer_espinho_sombra": (150, 105, 225),  # na Sombra o mesmo espinho fica escuro e roxo (como o cenário)
    },
    "masmorra": {
        "fundo": "masmorra_fundo.png", "fundo_zoom": 1.25, "fundo_corte_x": 180,
        "tiles": "masmorra_tiles.png",
        "tampa": (360, 26, 184, 18), "superficie": 0, "ponta_esq": 22, "ponta_dir": 22,
        "corpo": (364, 45, 112, 46),
        "ponte": (560, 44, 104, 52),
        "zoom_pecas": 28 / 18,
        "escurecer_luz": (128, 118, 116),
        "cor_sombra": (78, 96, 170),
        "cor_sombra_plat": (150, 170, 245),
        "tochas": [(230, 152), (1005, 402), (1550, 175), (1727, 410)],  # posição na imagem original
        "particulas": False,
        "brilho_luz": (255, 150, 60), "brilho_sombra": (80, 140, 255),
        "espinhos": {"light": "espinho_masmorra.png", "shadow": "espinho_masmorra.png"},
        "escurecer_espinho_sombra": (150, 105, 225),
        "fosso_espinho": "espinho_masmorra.png",   # fossos com os espinhos vermelhos
        "fosso_uma_fileira": True,
        "clarear_espinho_sombra": True,            # o vermelho fica escuro demais quando vira roxo
        # monstros de assets/images/monstros/<nome>_luz.png e <nome>_sombra.png (True = flutua)
        "monstros": [("esqueleto", False), ("mago", False), ("golem", False), ("gosma", False),
                     ("aranha", False), ("mimico", False), ("chama", True), ("olho", True), ("fantasma", True)],
    },
    "caverna": {
        "fundo": "caverna_fundo.jpg", "fundo_zoom": 660 / 545, "fundo_corte_x": 0,
        "tiles": "caverna_tiles.jpg", "recorte_pela_borda": True,
        "tampa": (498, 41, 244, 34), "superficie": 3, "ponta_esq": 26, "ponta_dir": 26,
        "corpo": (1156, 76, 86, 58),
        "ponte": (776, 72, 114, 50),
        "zoom_pecas": 0.95,
        "escurecer_luz": (165, 165, 180),
        "cor_sombra": (150, 115, 235),
        "cor_sombra_plat": (205, 175, 255),
        "tochas": [],
        "particulas": True,                     # faíscas azuis (Luz) / roxas (Sombra)
        "brilho_luz": (110, 210, 255), "brilho_sombra": (190, 110, 255),
        "espinhos": {"light": "espinho_pedra.png", "shadow": "espinho_pedra.png"},
        "escurecer_espinho_sombra": (150, 105, 225),
    },
}


def _carregar(nome):
    try:
        return pygame.image.load(PASTA + nome).convert_alpha()
    except (pygame.error, FileNotFoundError):
        print("Imagem não encontrada:", PASTA + nome)
        return None


def _sem_fundo(sup, limite=30):
    # deixa transparente o azul-marinho bem escuro que fica atrás das peças
    sup = sup.copy()
    for x in range(sup.get_width()):
        for y in range(sup.get_height()):
            r, g, b, a = sup.get_at((x, y))
            if max(r, g, b) < limite:
                sup.set_at((x, y), (0, 0, 0, 0))
    return sup


def _sem_fundo_pela_borda(sup, limite=30):
    # igual ao _sem_fundo, mas só apaga o escuro que está ligado à borda do recorte
    # (as frestas escuras de dentro das pedras continuam)
    sup = sup.copy()
    w, h = sup.get_size()
    vistos = set()
    pilha = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while pilha:
        x, y = pilha.pop()
        if (x, y) in vistos or not (0 <= x < w and 0 <= y < h):
            continue
        if max(sup.get_at((x, y))[:3]) >= limite:
            continue
        vistos.add((x, y))
        sup.set_at((x, y), (0, 0, 0, 0))
        pilha += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return sup


def _tingir(sup, cor):
    # versão "mundo da Sombra": tira a cor e pinta com a cor do tema
    tinta = pygame.transform.grayscale(sup)
    tinta.fill(cor, special_flags=pygame.BLEND_RGB_MULT)
    return tinta


def _escalar(sup, fator):
    return pygame.transform.scale(sup, (max(1, round(sup.get_width() * fator)),
                                        max(1, round(sup.get_height() * fator))))


def _corte_x(largura_imagem, cfg):
    # quanto cortar da esquerda da imagem, sem deixar faltar imagem no fim da fase
    return max(0, min(cfg["fundo_corte_x"], largura_imagem - LARGURA_FUNDO))


def construir_fundo(imagem, cfg, world):
    """Prepara o fundo do mundo (feito uma vez só e guardado).
    Ele tem LARGURA_FUNDO de largura: o suficiente para a fase toda com parallax."""
    if imagem is None:
        s = pygame.Surface((LARGURA_FUNDO, SCREEN_HEIGHT))
        s.fill(BG_LIGHT if world == WORLD_LIGHT else BG_SHADOW)
        return s

    grande = _escalar(imagem, cfg["fundo_zoom"])
    s = pygame.Surface((LARGURA_FUNDO, SCREEN_HEIGHT))
    x = -_corte_x(grande.get_width(), cfg)
    espelhar = False
    while x < LARGURA_FUNDO:  # se a imagem for curta, continua com ela espelhada (emenda sem corte)
        s.blit(pygame.transform.flip(grande, True, False) if espelhar else grande, (x, 0))
        x += grande.get_width()
        espelhar = not espelhar

    # desfoque leve (diminui e aumenta de novo): o fundo fica "atrás" e as plataformas reais ganham destaque
    s = pygame.transform.smoothscale(s, (LARGURA_FUNDO // 2, SCREEN_HEIGHT // 2))
    s = pygame.transform.smoothscale(s, (LARGURA_FUNDO, SCREEN_HEIGHT))

    if world == WORLD_LIGHT:
        s.fill(cfg["escurecer_luz"], special_flags=pygame.BLEND_RGB_MULT)
    else:
        s = _tingir(s, cfg["cor_sombra"])
    return s.convert()


def _brilho_radial(cor, raio):
    # círculo de luz que vai sumindo nas bordas (é somado à tela, então preto = sem luz)
    sup = pygame.Surface((raio * 2, raio * 2))
    sup.fill((0, 0, 0))
    for r in range(raio, 0, -1):
        k = 0.45 * (1 - r / raio) ** 2
        pygame.draw.circle(sup, tuple(int(c * k) for c in cor), (raio, raio), r)
    return sup


# ---------------------------------------------------------------------------
# Plataformas montadas com as peças da imagem
# ---------------------------------------------------------------------------
def _tampa(pecas, largura):
    """Topo na largura pedida: ponta esquerda + meio repetido + ponta direita."""
    tampa = pecas["tampa"]
    h = tampa.get_height()
    pe, pd = pecas["ponta_esq"], pecas["ponta_dir"]
    esq = tampa.subsurface((0, 0, pe, h))
    dir_ = tampa.subsurface((tampa.get_width() - pd, 0, pd, h))
    meio = tampa.subsurface((pe, 0, tampa.get_width() - pe - pd, h))

    s = pygame.Surface((largura, h), pygame.SRCALPHA)
    if largura <= pe + pd:
        s.blit(esq, (0, 0))
        s.blit(dir_, (largura - pd, 0))
    else:
        x = pe
        fim = largura - pd
        while x < fim:
            s.blit(meio, (x, 0), (0, 0, fim - x, h))
            x += meio.get_width()
        s.blit(esq, (0, 0))
        s.blit(dir_, (fim, 0))
    return s


def construir_plataforma(pecas, cfg, largura, altura, world, semente):
    """Devolve (imagem, deslocamento_y). O deslocamento é negativo quando
    algo (folhas, grama) passa acima do topo da plataforma."""
    if pecas is None:   # sem imagem: retângulo simples
        s = pygame.Surface((largura, altura))
        s.fill(PLAT_LIGHT if world == WORLD_LIGHT else PLAT_SHADOW)
        return s, 0

    acima = pecas["superficie"]                 # pixels da tampa acima do topo da plataforma
    tampa = _tampa(pecas, largura)
    alt_tampa_dentro = tampa.get_height() - acima
    s = pygame.Surface((largura, acima + max(altura, alt_tampa_dentro)), pygame.SRCALPHA)

    # corpo (só nas plataformas grossas), um pouco recuado como na arte
    if altura > alt_tampa_dentro * 0.6:
        recuo = 4 if largura > 40 else 0
        topo_corpo = acima + alt_tampa_dentro // 2
        corpo = pygame.Rect(recuo, topo_corpo, largura - 2 * recuo, acima + altura - topo_corpo)
        tij = pecas["corpo"]
        desloc = semente % tij.get_width()
        y = corpo.top
        while y < corpo.bottom:
            x = corpo.left - desloc
            while x < corpo.right:
                s.blit(tij, (x, y))
                x += tij.get_width()
            y += tij.get_height()
        # corta o que passou das bordas do corpo
        mascara = pygame.Surface(s.get_size(), pygame.SRCALPHA)
        mascara.fill((255, 255, 255, 255), corpo)
        s.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        # sombra: escurece de cima para baixo
        sombra = pygame.Surface(corpo.size, pygame.SRCALPHA)
        for i in range(corpo.height):
            a = int(140 * (i / corpo.height) ** 1.2)
            pygame.draw.line(sombra, (0, 0, 0, a), (0, i), (corpo.width, i))
        s.blit(sombra, corpo.topleft)
        pygame.draw.rect(s, (10, 8, 16), corpo, 1)

    s.blit(tampa, (0, 0))

    if world != WORLD_LIGHT:
        s = _tingir(s, cfg["cor_sombra_plat"])
    return s, -acima


def construir_enfeite_flutuante(pecas, cfg, largura, world):
    """Enfeite pendurado embaixo das plataformas finas (pedras/raízes ou correntes)."""
    if pecas is None:
        return None
    enfeite = pygame.transform.scale(pecas["ponte"], (largura, pecas["ponte"].get_height()))
    if world != WORLD_LIGHT:
        enfeite = _tingir(enfeite, cfg["cor_sombra_plat"])
    return enfeite


# ---------------------------------------------------------------------------
# Espinhos
# ---------------------------------------------------------------------------
CORES_ESPINHOS = {
    # (claro, escuro, ponta, contorno, base)
    ("floresta", "light"): ((176, 122, 74), (104, 66, 40), (240, 226, 180), (40, 24, 16), (92, 150, 40)),    # espinhos de madeira
    ("floresta", "shadow"): ((210, 150, 255), (126, 64, 210), (255, 240, 255), (36, 12, 60), (90, 50, 150)),  # cristais roxos
    ("masmorra", "light"): ((196, 196, 206), (112, 112, 128), (214, 48, 44), (30, 24, 30), None),            # ferro
    ("masmorra", "shadow"): ((236, 150, 230), (150, 70, 170), (255, 220, 255), (40, 10, 50), None),          # cristal fantasma
}


ALTURA_DESENHO_ESPINHO = 1.7   # o desenho é 70% mais alto que a área que machuca (as pontas sobem um pouco)


def _tingir_espinho(s, cor, clarear=False):
    """Versão roxa do espinho (mundo da Sombra); clarear = dobra o brilho para espinhos escuros."""
    s = _tingir(s, cor)
    if clarear:
        s.blit(s.copy(), (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    return s


def construir_espinhos_imagem(arquivo, largura, altura, escurecer=None, clarear=False):
    """Espinhos a partir da imagem: se a área for larga, repete o desenho lado a lado."""
    try:
        img = pygame.image.load("assets/images/espinhos/" + arquivo).convert_alpha()
    except (pygame.error, FileNotFoundError):
        print("Imagem não encontrada:", "assets/images/espinhos/" + arquivo)
        return None
    alt = round(altura * ALTURA_DESENHO_ESPINHO)
    larg_peca = alt * img.get_width() / img.get_height()      # largura de um desenho nessa altura
    n = max(1, round(largura / larg_peca))                    # quantos cabem
    s = pygame.Surface((largura, alt), pygame.SRCALPHA)
    x = 0
    for i in range(n):
        w = round(largura * (i + 1) / n) - x                  # divide a largura certinho entre as peças
        s.blit(pygame.transform.smoothscale(img, (w, alt)), (x, 0))
        x += w
    if escurecer is not None:   # versão do mundo da Sombra: tira a cor e pinta de roxo escuro
        s = _tingir_espinho(s, escurecer, clarear)
    # contorno escuro em volta, pra o perigo se destacar da grama e do chão
    silhueta = pygame.mask.from_surface(s, 60).to_surface(setcolor=(12, 8, 10, 255), unsetcolor=(0, 0, 0, 0))
    final = pygame.Surface((largura + 2, alt + 2), pygame.SRCALPHA)
    for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2)):
        final.blit(silhueta, (dx, dy))
    final.blit(s, (1, 1))
    return final


def construir_fosso_cristais(nome_tema, largura, world):
    """Buraco escuro no chão com duas fileiras de cristais pontudos (a de trás menor e mais escura)."""
    alt_total = 160                                   # do topo dos cristais até o fim da tela (y 560 a 720)
    s = pygame.Surface((largura, alt_total), pygame.SRCALPHA)

    # fundo do buraco: escuro, ficando mais preto para baixo
    topo_buraco = 92                                  # = y 652 na tela (logo abaixo do chão)
    for i in range(topo_buraco, alt_total):
        k = (i - topo_buraco) / (alt_total - topo_buraco)
        cor = (int(34 - 22 * k), int(30 - 20 * k), int(44 - 28 * k), 255)
        pygame.draw.line(s, cor, (0, i), (largura, i))
    pygame.draw.line(s, (10, 8, 14), (0, topo_buraco), (largura, topo_buraco), 2)   # borda do buraco

    arquivo = TEMAS[nome_tema].get("fosso_espinho", "espinho_pedra_grande.png")   # cada tema tem o seu
    try:
        cristal = pygame.image.load("assets/images/espinhos/" + arquivo).convert_alpha()
    except (pygame.error, FileNotFoundError):
        print("Imagem não encontrada: assets/images/espinhos/" + arquivo)
        return s

    cfg = TEMAS[nome_tema]
    cor_sombra = cfg.get("escurecer_espinho_sombra")
    if cfg.get("fosso_uma_fileira"):   # armadilha com base: uma fileira só, lado a lado
        alt = 78
        n = max(1, round(largura / (alt * cristal.get_width() / cristal.get_height())))
        x = 0
        for i in range(n):
            w = round(largura * (i + 1) / n) - x
            s.blit(pygame.transform.smoothscale(cristal, (w, alt)), (x, alt_total - 4 - alt))
            x += w
        if world != WORLD_LIGHT and cor_sombra:
            s = _tingir_espinho(s, cor_sombra, cfg.get("clarear_espinho_sombra"))
        return s

    rnd = random.Random(largura)
    for fileira, (alt_base, base_y, escurecer) in enumerate(((64, 128, (120, 116, 132)), (84, 156, None))):
        x = -rnd.randint(10, 30)
        while x < largura:
            alt = round(alt_base * rnd.uniform(0.85, 1.15))
            larg = round(alt * cristal.get_width() / cristal.get_height())
            peca = pygame.transform.smoothscale(cristal, (larg, alt))
            if rnd.random() < 0.5:
                peca = pygame.transform.flip(peca, True, False)
            if escurecer:                              # fileira de trás: mais escura (dá profundidade)
                peca.fill(escurecer, special_flags=pygame.BLEND_RGB_MULT)
            s.blit(peca, (x, base_y - alt))
            x += round(larg * rnd.uniform(0.55, 0.75))

    if world != WORLD_LIGHT and cor_sombra:
        s = _tingir_espinho(s, cor_sombra, cfg.get("clarear_espinho_sombra"))
    return s


def construir_espinhos(nome_tema, largura, altura, world):
    arquivo = TEMAS[nome_tema].get("espinhos", {}).get("light" if world == WORLD_LIGHT else "shadow")
    if arquivo:
        escurecer = TEMAS[nome_tema].get("escurecer_espinho_sombra") if world != WORLD_LIGHT else None
        s = construir_espinhos_imagem(arquivo, largura, altura, escurecer,
                                      TEMAS[nome_tema].get("clarear_espinho_sombra"))
        if s is not None:
            return s
    # sem imagem: espinhos desenhados por código
    lw = max(2, math.ceil(largura / ESCALA))
    lh = max(2, math.ceil(altura / ESCALA))
    s = pygame.Surface((lw, lh), pygame.SRCALPHA)
    claro, escuro, ponta, contorno, base = CORES_ESPINHOS[(nome_tema, "light" if world == WORLD_LIGHT else "shadow")]
    n = max(1, round(lw / 6))
    larg = lw / n
    for i in range(n):
        x0 = i * larg
        meio = x0 + larg / 2
        pygame.draw.polygon(s, claro, [(x0, lh - 1), (meio, 0), (meio, lh - 1)])
        pygame.draw.polygon(s, escuro, [(meio, 0), (x0 + larg - 1, lh - 1), (meio, lh - 1)])
        pygame.draw.polygon(s, contorno, [(x0, lh - 1), (meio, 0), (x0 + larg - 1, lh - 1)], 1)
        s.set_at((int(meio), 0), ponta)
        s.set_at((int(meio), 1), ponta)
    pygame.draw.line(s, contorno, (0, lh - 1), (lw - 1, lh - 1))
    if base is not None:  # folhinhas/grama na base
        for x in range(0, lw, 3):
            s.set_at((x, lh - 2), base)
            if x + 1 < lw:
                s.set_at((x + 1, lh - 1), base)
    return pygame.transform.scale(s, (largura, altura))


# ---------------------------------------------------------------------------
# Inimigos (sprites 14x16 desenhados com letras: '.' = vazio)
# ---------------------------------------------------------------------------
_COGUMELO = [
    "....OOOOOO....",
    "..OORRWWRROO..",
    ".ORRRWWRRRRRO.",
    "ORRWRRRRRWWRRO",
    "ORWWRRRRRWWRRO",
    "ORRRRRRRRRRRRO",
    ".OOOOOOOOOOOO.",
    "...OSSSSSSO...",
    "...OSESSESO...",
    "...OSESSESO...",
    "...OSSMMSSO...",
    "...OSSSSSSO...",
    "..OSSSSSSSSO..",
    "..OOSOOOOSOO..",
    "..OFFO..OFFO..",
    "..OOOO..OOOO..",
]
_ESQUELETO = [
    "....OOOOOO....",
    "...OWWWWWWO...",
    "..OWWWWWWWWO..",
    "..OWWWWWWWWO..",
    "..OWEEWWEEWO..",
    "..OWEROWERWO..",
    "..OWWWWWWWWO..",
    "...OWWOOWWO...",
    "...OWTWTWTO...",
    "....OOOOOO....",
    "...OCCCCCCO...",
    "..OCCWCCWCCO..",
    "..OCCCWWCCCO..",
    "..OCCCCCCCCO..",
    "...OWO..OWO...",
    "...OOO..OOO...",
]
_FANTASMA = [
    "....OOOOOO....",
    "...OGGGGGGO...",
    "..OGGGGGGGGO..",
    ".OGGGGGGGGGGO.",
    ".OGGEEGGGEEGO.",
    ".OGGERGGGERGO.",
    ".OGGGGGGGGGGO.",
    ".OGGGGOOGGGGO.",
    ".OGGGGOOGGGGO.",
    ".OGGGGGGGGGGO.",
    ".OGGGGGGGGGGO.",
    ".OGGGGGGGGGGO.",
    ".OGGGGGGGGGGO.",
    ".OGGOGGGOGGGO.",
    ".OGO.OGO.OGO..",
    "..O...O...O...",
]
_ANAO = [   # anão gordinho de capacete com a picareta na mão (18x18, olhando pra direita)
    "...........OOOOOO.",
    "...OOOOO..OMMMMMMO",
    "..OHHHHHO..OOWOOO.",
    ".OHHHHHLHO...W....",
    ".OOOOOOOOOO..W....",
    "..OSSSESNO...W....",
    "..OBSSSSNO...W....",
    ".OBBBBBBBBO..W....",
    ".OBBBBBBBBOOSW....",
    "OTTTBBBBBTTTSW....",
    "OTTTTBBBTTTTOW....",
    "OTTTTTTTTTTO.W....",
    "OKKKKKGGKKKO.W....",
    "OTTTTTTTTTTO.W....",
    ".OPPPPPPPPO..W....",
    ".OPPPO.OPPPO.W....",
    ".OFFFFOOFFFFO.....",
    ".OOOOOO.OOOOOO....",
]
INIMIGOS = {
    ("caverna", "light"): (_ANAO, {"O": (35, 22, 18), "H": (170, 172, 186), "L": (255, 232, 120),
                                   "S": (240, 190, 150), "E": (20, 14, 14), "N": (222, 140, 110),
                                   "B": (222, 112, 40), "T": (172, 42, 42), "K": (92, 56, 30),
                                   "G": (250, 202, 60), "P": (82, 72, 112), "F": (102, 62, 30),
                                   "W": (152, 102, 52), "M": (205, 210, 222)}, False),
    ("caverna", "shadow"): (_ANAO, {"O": (20, 8, 36), "H": (130, 116, 186), "L": (240, 180, 255),
                                    "S": (196, 166, 232), "E": (255, 90, 255), "N": (170, 136, 214),
                                    "B": (168, 96, 236), "T": (104, 58, 170), "K": (60, 32, 96),
                                    "G": (236, 196, 255), "P": (76, 52, 130), "F": (56, 34, 90),
                                    "W": (130, 100, 170), "M": (214, 204, 255)}, False),
    ("floresta", "light"): (_COGUMELO, {"O": (40, 20, 20), "R": (206, 56, 48), "W": (250, 240, 220),
                                        "S": (238, 222, 190), "E": (20, 14, 14), "M": (130, 60, 60),
                                        "F": (120, 80, 50)}, False),
    ("floresta", "shadow"): (_FANTASMA, {"O": (30, 10, 50), "G": (150, 90, 230, 225), "E": (16, 6, 30),
                                         "R": (255, 190, 255)}, True),
    ("masmorra", "light"): (_ESQUELETO, {"O": (30, 20, 22), "W": (230, 218, 198), "E": (40, 20, 20),
                                         "R": (230, 40, 40), "T": (120, 100, 90), "C": (140, 30, 36)}, False),
    ("masmorra", "shadow"): (_FANTASMA, {"O": (20, 14, 50), "G": (120, 150, 230, 220), "E": (10, 10, 30),
                                         "R": (120, 255, 240)}, True),
}


def construir_inimigo(nome_tema, world, tamanho):
    linhas, cores, _ = INIMIGOS[(nome_tema, "light" if world == WORLD_LIGHT else "shadow")]
    w, h = len(linhas[0]), len(linhas)
    spr = pygame.Surface((w, h), pygame.SRCALPHA)
    for y, linha in enumerate(linhas):
        for x, c in enumerate(linha):
            if c in cores:
                spr.set_at((x, y), cores[c])
    return pygame.transform.scale(spr, (tamanho * w // h, tamanho))


def construir_monstro(nome, world, tamanho):
    """Monstro da masmorra a partir da imagem (versão dourada na Luz, roxa na Sombra)."""
    img = _carregar("../monstros/%s_%s.png" % (nome, "luz" if world == WORLD_LIGHT else "sombra"))
    if img is None:
        return None
    fator = tamanho / max(img.get_height(), img.get_width() * 0.85)
    return pygame.transform.smoothscale(img, (round(img.get_width() * fator), round(img.get_height() * fator)))


ESP_CONTORNO = 2   # quão grossa é a linha do contorno (em pixels)


def _contorno(img, cor):
    # recebe uma imagem e devolve outra com SÓ a linha em volta do desenho (o meio fica vazio)
    e = ESP_CONTORNO
    mascara = pygame.mask.from_surface(img, 60)                                         # descobre onde a imagem tem desenho e onde é vazio
    desenho_pintado = mascara.to_surface(setcolor=cor + (255,), unsetcolor=(0, 0, 0, 0))  # o desenho todo pintado de uma cor só
    miolo = mascara.to_surface(setcolor=(0, 0, 0, 255), unsetcolor=(0, 0, 0, 0))          # o desenho todo preto: serve pra apagar o meio
    s = pygame.Surface((img.get_width() + 2 * e, img.get_height() + 2 * e), pygame.SRCALPHA)  # imagem vazia um pouco maior, pra linha caber
    for dx in range(-e, e + 1):                                                         # cola o desenho pintado várias vezes,
        for dy in range(-e, e + 1):                                                     # um pouquinho deslocado pra cada lado
            s.blit(desenho_pintado, (e + dx, e + dy))                                   # isso deixa o desenho "mais gordinho"
    s.blit(miolo, (e, e), special_flags=pygame.BLEND_RGBA_SUB)                          # apaga o meio: sobra só a linha de fora
    return s


# ---------------------------------------------------------------------------
# Rio (água azul-esverdeada na Luz, água roxa brilhante na Sombra)
# ---------------------------------------------------------------------------
CORES_AGUA = {
    "light": {"topo": (64, 170, 196), "fundo": (14, 52, 86), "crista": (206, 246, 255),
              "reflexo": (160, 230, 245), "espuma": (240, 252, 255)},
    "shadow": {"topo": (128, 78, 208), "fundo": (26, 10, 58), "crista": (232, 206, 255),
               "reflexo": (196, 160, 255), "espuma": (244, 230, 255)},
}


# ---------------------------------------------------------------------------
# Coletáveis (sprites 12x12, ampliados para o tamanho do coletável)
# ---------------------------------------------------------------------------
_CRISTAL = [
    ".....OO.....",
    "....OWCO....",
    "...OWCCCO...",
    "..OWCCCCDO..",
    ".OWCCCCCDDO.",
    "OWWCCCCCDDDO",
    "OCCCCCCDDDDO",
    ".OCCCCCDDDO.",
    "..OCCCDDDO..",
    "...OCCDDO...",
    "....OCDO....",
    ".....OO.....",
]
_FRASCO = [
    "....OOOO....",
    "....OKKO....",
    "....OOOO....",
    ".....OWO....",
    "....OWGGO...",
    "...OWGGGGO..",
    "..OWGGLGGGO.",
    "..OGGGGGLGO.",
    "..OGLGGGGGO.",
    "..OGGGGLGGO.",
    "...OGGGGGO..",
    "....OOOOO...",
]
COLETAVEIS = {
    # type_name do coletável: (desenho reserva, cores, cor do brilho, imagem em assets/images/)
    # Se a imagem existir, ela é usada; o desenho por letras só aparece se a imagem não carregar.
    "cristal de luz": (_CRISTAL, {"O": (90, 50, 10), "W": (255, 255, 230), "C": (250, 200, 60),
                                 "D": (200, 130, 30)}, (255, 190, 60), "coletaveis/cristal_luz.png"),
    "cristal da sombra": (_CRISTAL, {"O": (20, 6, 30), "W": (190, 140, 255), "C": (90, 40, 150),
                                "D": (50, 20, 90)}, (150, 70, 240), "coletaveis/cristal_sombra.png"),
    "pó de penumbra": (_FRASCO, {"O": (20, 40, 20), "K": (140, 90, 50), "W": (230, 255, 230),
                                 "G": (130, 215, 110), "L": (245, 255, 210)}, (170, 90, 255), "coletaveis/penumbra.png"),
    "escudo": (_CRISTAL, {"O": (20, 30, 50), "W": (200, 230, 255), "C": (90, 170, 255),
                          "D": (50, 100, 170)}, (90, 190, 255), "coletaveis/escudo.png"),
    "vida max": (_CRISTAL, {"O": (60, 10, 10), "W": (255, 200, 200), "C": (226, 40, 64),
                            "D": (150, 20, 40)}, (255, 80, 60), "coletaveis/vida.png"),
}


def construir_coletavel(tipo, tamanho):
    imagem = COLETAVEIS[tipo][3]
    if imagem is not None:
        try:
            return pygame.image.load("assets/images/" + imagem).convert_alpha()
        except (pygame.error, FileNotFoundError):
            print("Imagem não encontrada:", "assets/images/" + imagem)
    linhas, cores = COLETAVEIS[tipo][0], COLETAVEIS[tipo][1]
    spr = pygame.Surface((12, 12), pygame.SRCALPHA)
    for y, linha in enumerate(linhas):
        for x, c in enumerate(linha):
            if c in cores:
                spr.set_at((x, y), cores[c])
    return pygame.transform.scale(spr, (tamanho, tamanho))


# ---------------------------------------------------------------------------
# Tema: carrega as imagens, guarda tudo pronto e desenha a cada quadro
ALTURA_PORTAL = 1.5      # desenho do portal 50% mais alto que a área de entrada
QUADROS_PORTAL = 24      # quadros do giro (feitos uma vez só)


def construir_portal(altura):
    """Quadros do portal girando (colorido e acinzentado) e o buraco escuro do meio."""
    try:
        img = pygame.image.load("assets/images/portal/portal.png").convert_alpha()
    except (pygame.error, FileNotFoundError):
        print("Imagem não encontrada: assets/images/portal/portal.png")
        return None
    largura = round(img.get_width() * altura / img.get_height())
    # gira um redemoinho redondo e depois achata de volta para o formato oval
    redondo = pygame.transform.smoothscale(img, (altura, altura))
    cores, cinzas = [], []
    for i in range(QUADROS_PORTAL):
        girado = pygame.transform.rotate(redondo, -i * 360 / QUADROS_PORTAL)
        oval = pygame.transform.smoothscale(girado, (round(girado.get_width() * largura / altura), girado.get_height()))
        corte = oval.subsurface(pygame.Rect(0, 0, largura, altura).move(
            (oval.get_width() - largura) // 2, (oval.get_height() - altura) // 2)).copy()
        cores.append(corte)
        cinza = _tingir(corte, (150, 150, 180))                 # trancado: sem cor e mais apagado
        cinza.fill((255, 255, 255, 150), special_flags=pygame.BLEND_RGBA_MULT)
        cinzas.append(cinza)
    buraco = pygame.Surface((largura, altura), pygame.SRCALPHA)
    for k in range(10, 0, -1):                                    # centro escuro, borda suave
        r = pygame.Rect(0, 0, largura * k // 14, altura * k // 14)
        r.center = (largura // 2, altura // 2)
        pygame.draw.ellipse(buraco, (14, 6, 30, 255 - k * 18), r)
    return cores, cinzas, buraco


# ---------------------------------------------------------------------------
class LevelTheme:
    def __init__(self, nome="floresta"):
        self.usar(nome)

    def usar(self, nome):
        # troca de tema (chamado quando a fase é carregada)
        self.nome = nome
        self.cfg = TEMAS[nome]
        self.carregado = False
        self.fundos = {}
        self.cache = {}
        self.pecas = None
        self.brilhos = {}

    def _carregar(self):
        # só carrega na primeira vez que for desenhar (a janela já precisa existir)
        if self.carregado:
            return
        self.carregado = True
        cfg = self.cfg

        imagem_fundo = _carregar(cfg["fundo"]) if cfg["fundo"] else None
        for world in (WORLD_LIGHT, "shadow"):
            self.fundos[world] = construir_fundo(imagem_fundo, cfg, world)
        self.brilhos[WORLD_LIGHT] = _brilho_radial(cfg["brilho_luz"], 110)
        self.brilhos["shadow"] = _brilho_radial(cfg["brilho_sombra"], 110)

        # tochas da imagem -> posição dentro do fundo pronto
        self.tochas = []
        if imagem_fundo is not None:
            corte = _corte_x(round(imagem_fundo.get_width() * cfg["fundo_zoom"]), cfg)
            for (x, y) in cfg["tochas"]:
                self.tochas.append((int(x * cfg["fundo_zoom"]) - corte, int(y * cfg["fundo_zoom"])))

        # partículas flutuando (pólen / faíscas)
        rnd = random.Random(3)
        self.particulas = []
        if cfg["particulas"]:
            for _ in range(40):
                self.particulas.append([rnd.uniform(0, SCREEN_WIDTH), rnd.uniform(60, 640),
                                        rnd.uniform(0, 6.28), rnd.uniform(0.2, 0.6), rnd.choice((2, 2, 4))])

        folha = _carregar(cfg["tiles"])
        if folha is not None:
            z = cfg["zoom_pecas"]
            recortar = _sem_fundo_pela_borda if cfg.get("recorte_pela_borda") else _sem_fundo
            self.pecas = {
                "tampa": _escalar(recortar(folha.subsurface(cfg["tampa"])), z),
                "superficie": round(cfg["superficie"] * z),
                "ponta_esq": round(cfg["ponta_esq"] * z),
                "ponta_dir": round(cfg["ponta_dir"] * z),
                "corpo": _escalar(folha.subsurface(cfg["corpo"]).copy(), z),
                "ponte": _escalar(recortar(folha.subsurface(cfg["ponte"])), z),
            }

    def draw_background(self, screen, world, camera_x=0):
        # screen é a superfície do mundo inteiro; camera_x diz onde a tela começa nela
        self._carregar()
        camera_x = int(camera_x)
        self.camera_x = camera_x            # guardado para o rio (ele redesenha um pedaço do fundo)
        fundo_x = int(camera_x * PARALLAX)  # parte do fundo que aparece (anda mais devagar)
        screen.blit(self.fundos[world], (camera_x, 0), (fundo_x, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        t = pygame.time.get_ticks() / 1000
        brilho = self.brilhos[world]

        # brilho tremendo em cima das tochas da imagem
        for i, (tx, y) in enumerate(self.tochas):
            x = camera_x + tx - fundo_x
            if not -150 < x - camera_x < SCREEN_WIDTH + 150:
                continue
            pisca = 0.9 + 0.08 * math.sin(t * 9 + i * 1.7) + 0.04 * math.sin(t * 23 + i)
            tam = int(brilho.get_width() * pisca)
            b = pygame.transform.scale(brilho, (tam, tam))
            screen.blit(b, (x - tam // 2, y - tam // 2), special_flags=pygame.BLEND_RGB_ADD)

        # pólen dourado (Luz) ou faíscas roxas (Sombra) subindo devagar
        cor = self.cfg["brilho_luz"] if world == WORLD_LIGHT else self.cfg["brilho_sombra"]
        for p in self.particulas:
            p[1] -= p[3]
            if p[1] < 40:
                p[1] = 650
            x = p[0] + math.sin(t * 0.8 + p[2]) * 14
            alfa = 0.5 + 0.5 * math.sin(t * 2 + p[2] * 3)
            c = tuple(int(v * alfa) for v in cor)
            screen.fill(c, (camera_x + int(x), int(p[1]), p[4], p[4]), special_flags=pygame.BLEND_RGB_ADD)

    def draw_platform(self, screen, platform, world):
        self._carregar()
        r = platform.rect
        chave = ("plat", r.topleft, r.size, world)
        if chave not in self.cache:
            self.cache[chave] = construir_plataforma(self.pecas, self.cfg, r.width, r.height, world, r.x * 7 + r.y)
            enfeite = None
            if r.height <= 32:   # plataformas finas (flutuantes) ganham enfeite embaixo
                enfeite = construir_enfeite_flutuante(self.pecas, self.cfg, r.width, world)
            self.cache[("enfeite",) + chave[1:]] = enfeite
        enfeite = self.cache[("enfeite",) + chave[1:]]
        if enfeite is not None:
            screen.blit(enfeite, (r.x, r.bottom - 4))
        img, dy = self.cache[chave]
        screen.blit(img, (r.x, r.y + dy))

    def draw_collectible(self, screen, item, world=None, so_contorno=False):
        # world: mundo atual, desenha só o contorno (item do outro mundo na penumbra)
        tipo = item.type_name
        if tipo not in COLETAVEIS:   # tipo novo sem sprite: quadrado simples
            pygame.draw.rect(screen, item.color, item.rect)
            return
        chave = ("col", tipo, item.rect.size)
        if chave not in self.cache:
            self.cache[chave] = (construir_coletavel(tipo, item.rect.width),
                                 _brilho_radial(COLETAVEIS[tipo][2], item.rect.width))
        img, brilho = self.cache[chave]
        t = pygame.time.get_ticks() / 1000
        fase = item.rect.x * 0.01                 # cada item flutua num ritmo diferente
        cx = item.rect.centerx
        cy = item.rect.centery + int(math.sin(t * 3 + fase) * 3)   # sobe e desce
        tam = int(brilho.get_width() * (1 + 0.15 * math.sin(t * 4 + fase)))  # brilho pulsando
        screen.blit(pygame.transform.scale(brilho, (tam, tam)), (cx - tam // 2, cy - tam // 2),
                    special_flags=pygame.BLEND_RGB_ADD)
        screen.blit(img, (cx - img.get_width() // 2, cy - img.get_height() // 2))
        if COLETAVEIS[tipo][3] is None and int(t * 2 + fase) % 3 == 0:   # brilhinho piscando
            screen.fill((255, 255, 255), (cx + 4, cy - 8, 2, 2))      # (as imagens já têm brilhos próprios)

    def draw_spike_pit(self, screen, fosso, world):
        """Fosso escuro cheio de cristais pontudos (feito uma vez só e guardado)."""
        self._carregar()
        r = fosso.rect
        chave = ("fosso", r.topleft, r.size, world)
        if chave not in self.cache:
            self.cache[chave] = construir_fosso_cristais(self.nome, r.width, world)
        img = self.cache[chave]
        # a imagem começa 80 px acima da área mortal (pontas dos cristais) e vai até o fim da tela
        screen.blit(img, (r.x, SCREEN_HEIGHT - img.get_height()))

    def draw_river(self, screen, rio, world):
        """Rio animado: ondas na superfície, reflexos correndo e espuma nas margens."""
        self._carregar()
        cores = CORES_AGUA["light" if world == WORLD_LIGHT else "shadow"]
        r = rio.rect
        superficie = r.top + 12                     # altura da água (um pouco abaixo do topo da área mortal)
        camera_x = getattr(self, "camera_x", 0)

        # só desenha a parte que está na tela
        esq = max(r.left, camera_x)
        dir_ = min(r.right, camera_x + SCREEN_WIDTH)
        if esq >= dir_:
            return
        largura = dir_ - esq
        t = pygame.time.get_ticks() / 1000

        # 1. apaga a grama do chão que fica acima da água, redesenhando o fundo por cima
        topo_faixa = r.top - 30
        fundo_x = int(camera_x * PARALLAX) + (esq - camera_x)
        screen.blit(self.fundos[world], (esq, topo_faixa), (fundo_x, topo_faixa, largura, superficie - topo_faixa + 4))

        # 2. corpo da água (degradê do claro para o escuro, feito uma vez só)
        chave = ("rio", r.width, superficie, world)
        if chave not in self.cache:
            alt = SCREEN_HEIGHT - superficie
            corpo = pygame.Surface((r.width, alt))
            for i in range(alt):
                k = (i / alt) ** 0.7
                cor = tuple(int(cores["topo"][c] + (cores["fundo"][c] - cores["topo"][c]) * k) for c in range(3))
                pygame.draw.line(corpo, cor, (0, i), (r.width, i))
            self.cache[chave] = corpo.convert()
        screen.blit(self.cache[chave], (esq, superficie + 2), (esq - r.left, 0, largura, SCREEN_HEIGHT))

        # 3. ondas na superfície (colunas de 4 px, estilo pixel art)
        for x in range(esq - (esq - r.left) % 4, dir_, 4):
            onda = 2 * math.sin(x * 0.045 + t * 2.4) + math.sin(x * 0.13 - t * 3.7)
            y = superficie + int(round(onda))
            screen.fill(cores["topo"], (x, y, 4, superficie + 3 - y + 2))   # preenche até o corpo
            screen.fill(cores["crista"], (x, y, 4, 2))                      # crista clara

        # 4. reflexos de luz correndo com a correnteza (para a direita)
        rnd = random.Random(11)
        for _ in range(r.width // 18):
            base_x = rnd.uniform(0, r.width)
            prof = rnd.uniform(8, SCREEN_HEIGHT - superficie - 6)
            comp = rnd.choice((6, 8, 10, 14))
            vel = 18 + 30 * (1 - prof / (SCREEN_HEIGHT - superficie))   # perto da superfície corre mais
            x = r.left + (base_x + t * vel) % r.width
            if esq <= x < dir_:
                brilho = 0.55 + 0.45 * math.sin(t * 3 + base_x)
                cor = tuple(int(c * brilho + cores["topo"][i] * (1 - brilho)) for i, c in enumerate(cores["reflexo"]))
                screen.fill(cor, (int(x), superficie + int(prof), comp, 2))

        # 5. espuma batendo nas margens
        for lado, x_margem in ((1, r.left), (-1, r.right)):
            for i in range(4):
                bolha_x = x_margem + lado * (2 + i * 6 + int(2 * math.sin(t * 5 + i)))
                bolha_y = superficie + int(math.sin(t * 6 + i * 1.3) * 2) - 1
                if esq <= bolha_x < dir_:
                    screen.fill(cores["espuma"], (bolha_x - 2, bolha_y, 5 - i, 3))

    def draw_hazard(self, screen, hazard, world):
        chave = ("esp", hazard.rect.size, world)
        if chave not in self.cache:
            self.cache[chave] = construir_espinhos(self.nome, hazard.rect.width, hazard.rect.height, world)
        img = self.cache[chave]
        x = hazard.rect.centerx - img.get_width() // 2
        screen.blit(img, (x, hazard.rect.bottom - img.get_height() + 1))  # apoiado no chão

    def draw_enemy_outline(self, screen, enemy, world):
        # desenha só a LINHA EM VOLTA de um inimigo que é do OUTRO mundo
        # (só aparece quando o jogador pega o pó de penumbra)
        mundo_dele = enemy.world                                  # o mundo a que esse inimigo pertence
        tamanho = round(enemy.rect.height * ESCALA_INIMIGO)       # mesmo tamanho do desenho normal do inimigo
        monstros = self.cfg.get("monstros")                       # lista de monstros do tema (só a masmorra tem)
        img = None                                                # a imagem do inimigo, ainda não achei
        voa = False                                               # se o inimigo fica flutuando
        if monstros:                                              # se o tema tem monstros com imagem...
            nome, voa = monstros[getattr(enemy, "indice_visual", enemy.left_limit) % len(monstros)]  # escolhe o monstro desse inimigo
            chave = ("mon", nome, tamanho, mundo_dele)            # nome da gaveta onde a imagem fica guardada
            if chave not in self.cache:                           # se ainda não está guardada...
                self.cache[chave] = construir_monstro(nome, mundo_dele, tamanho)  # carrega e guarda
            img = self.cache[chave]                               # pega a imagem da gaveta
        if img is None:                                           # se não achou imagem, usa o desenho feito por código
            chave = ("ini", enemy.rect.size, mundo_dele)
            if chave not in self.cache:
                self.cache[chave] = construir_inimigo(self.nome, mundo_dele, tamanho)
            img = self.cache[chave]
            voa = INIMIGOS[(self.nome, "light" if mundo_dele == WORLD_LIGHT else "shadow")][2]

        chave_cont = ("cont",) + chave                            # gaveta do contorno (assim ele é feito uma vez só)
        if chave_cont not in self.cache:                          # se o contorno ainda não foi feito...
            cor = self.cfg["brilho_luz"] if mundo_dele == WORLD_LIGHT else self.cfg["brilho_sombra"]  # dourado (Luz) ou roxo (Sombra)
            self.cache[chave_cont] = _contorno(img, cor)          # faz o contorno e guarda
        cont = self.cache[chave_cont]                             # pega o contorno pronto

        if enemy.speed < 0:                                       # se o inimigo anda pra esquerda...
            cont = pygame.transform.flip(cont, True, False)       # vira o contorno pro mesmo lado
        flutua = 0                                                # quanto o inimigo sobe e desce
        if voa:                                                   # fantasma, olho e chama ficam flutuando
            flutua = int(math.sin(pygame.time.get_ticks() / 200 + enemy.left_limit) * 3) - 6
        x = enemy.rect.centerx - cont.get_width() // 2            # centraliza o contorno no inimigo
        screen.blit(cont, (x, enemy.rect.bottom - cont.get_height() + ESP_CONTORNO + flutua))  # cola na tela, com os pés no chão

    def draw_hazard_outline(self, screen, hazard, world):
        # desenha só a LINHA EM VOLTA de um espinho que é do OUTRO mundo
        # (só aparece quando o jogador pega o pó de penumbra)
        mundo_dele = hazard.world                                 # o mundo a que esse espinho pertence
        chave = ("esp", hazard.rect.size, mundo_dele)             # mesma gaveta que o draw_hazard usa
        if chave not in self.cache:                               # se a imagem do espinho ainda não existe...
            self.cache[chave] = construir_espinhos(self.nome, hazard.rect.width, hazard.rect.height, mundo_dele)
        chave_cont = ("cont",) + chave                            # gaveta do contorno
        if chave_cont not in self.cache:                          # se o contorno ainda não foi feito...
            cor = self.cfg["brilho_luz"] if mundo_dele == WORLD_LIGHT else self.cfg["brilho_sombra"]  # dourado (Luz) ou roxo (Sombra)
            self.cache[chave_cont] = _contorno(self.cache[chave], cor)
        cont = self.cache[chave_cont]                             # pega o contorno pronto
        x = hazard.rect.centerx - cont.get_width() // 2           # centraliza no espinho
        screen.blit(cont, (x, hazard.rect.bottom - cont.get_height() + 1 + ESP_CONTORNO))  # cola na tela, apoiado no chão

    def numerar_inimigos(self, inimigos):
        # numera só os inimigos de verdade (a lista também pode ter espinhos)
        i = 0
        for e in inimigos:
            if hasattr(e, "left_limit"):
                e.indice_visual = i
                i += 1

    def draw_enemy(self, screen, enemy, world):
        tamanho = round(enemy.rect.height * ESCALA_INIMIGO)  # desenhado maior que a colisão, igual ao jogador
        monstros = self.cfg.get("monstros")
        img = None
        if monstros:
            # cada inimigo ganha um monstro fixo, na ordem em que aparece na fase
            nome, voa = monstros[getattr(enemy, "indice_visual", enemy.left_limit) % len(monstros)]
            chave = ("mon", nome, tamanho, world)
            if chave not in self.cache:
                self.cache[chave] = construir_monstro(nome, world, tamanho)
            img = self.cache[chave]
        if img is None:
            chave = ("ini", enemy.rect.size, world)
            if chave not in self.cache:
                self.cache[chave] = construir_inimigo(self.nome, world, tamanho)
            img = self.cache[chave]
            voa = INIMIGOS[(self.nome, "light" if world == WORLD_LIGHT else "shadow")][2]
        if enemy.speed < 0:  # olha para o lado que está andando
            img = pygame.transform.flip(img, True, False)
        flutua = 0
        if voa:  # fantasmas, olhos e chamas ficam flutuando
            flutua = int(math.sin(pygame.time.get_ticks() / 200 + enemy.left_limit) * 3) - 6
        x = enemy.rect.centerx - img.get_width() // 2
        screen.blit(img, (x, enemy.rect.bottom - img.get_height() + flutua))

    def draw_portal(self, screen, portal, ativo):
        """Portal girando: acinzentado e lento enquanto faltam cristais, colorido quando libera."""
        if "portal" not in self.cache:
            self.cache["portal"] = construir_portal(round(portal.rect.height * ALTURA_PORTAL))
        quadros = self.cache["portal"]
        if quadros is None:   # sem imagem: desenho provisório
            pygame.draw.rect(screen, (80, 240, 255) if ativo else (110, 110, 130), portal.rect, border_radius=20)
            return
        cores, cinzas, buraco = quadros
        t = pygame.time.get_ticks() / 1000
        lista = cores if ativo else cinzas
        img = lista[int(t * (14 if ativo else 4)) % len(lista)]
        cx = portal.rect.centerx
        base = portal.rect.bottom + 4                         # apoiado na plataforma
        cy = base - buraco.get_height() // 2
        screen.blit(buraco, (cx - buraco.get_width() // 2, cy - buraco.get_height() // 2))
        screen.blit(img, (cx - img.get_width() // 2, cy - img.get_height() // 2))


tema = LevelTheme()   # um tema só, compartilhado por fase, espinhos e inimigos
