import os

import pygame

from constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS  # Dimensões da tela e FPS
from interface.fontes import fonte  # Fontes centralizadas 
from interface.idiomas import tr  # Função de tradução

HISTORIAS = {  # texto de cada cena
    "pt": {
        "intro": [  # introdução 
            "Há muito tempo atrás, uma bruxa teve a visão de que dois irmãos nasceriam na Cidade da Luz e Sombra e a levariam à ruína.",
            "Para impedir esse destino, ela os amaldiçoou no nascimento, condenando suas almas a dividirem o mesmo corpo.",
            "Quinze anos depois, uma Divindade surge em sonhos e concede a eles os poderes da luz e da escuridão.",
            "A Divindade revela a fórmula de uma poção capaz de quebrar a maldição e três locais com os ingredientes — mas é preciso enfrentar muitos desafios no caminho.",
            "Chegou a hora de partir em busca dos três ingredientes e quebrar a maldição."
        ],
        "fase_1": [  # primeira fase. a imagem será a da floresta mesmo. de igual forma pra 2 e 3
            "O primeiro destino é a Floresta dos Elfos, lar de seres ancestrais de grande poder e longevidade.",
            "A mata está tomada por um clima sombrio causado pela bruxa — encontre o primeiro ingrediente antes que a floresta caia em ruínas."
        ],
        "fase_2": [  
            "O próximo caminho leva à Caverna dos Anões, mestres da forja e da mineração.",
            "O lugar está vazio: os anões fugiram quando a magia da bruxa abriu uma fenda profunda para uma masmorra. Recupere o segundo ingrediente."
        ],
        "fase_3": [  
            "Nas entranhas do castelo da bruxa fica a masmorra, onde criaturas são presas para experimentos e poções sombrias.",
            "Enfrente os perigos deste lugar e garanta o terceiro e último ingrediente da poção."

        ],
        "final": [  # trecho final
            "Com o terceiro ingrediente em mãos, os irmãos sentem que finalmente chegaram no objetivo.",
            "Os três ingredientes brilham juntos. Eles parecem refletir os desafios que passaram, enquanto cada um assume seu próprio corpo pela primeira vez."
        ],
    },
    "en": {
        "intro": [
            "A long time ago, a witch foresaw that two brothers born in the City of Light would bring her ruin.",
            "To stop that fate, she cursed them at birth, binding their souls to share a single body.",
            "Fifteen years later, a Deity appears in their dreams and grants them the powers of light and darkness.",
            "The Deity reveals a potion formula that can break the curse and three locations holding the ingredients — but many challenges must be faced along the way.",
            "It's time to set out in search of the three ingredients and break the curse."
        ],
        "fase_1": [
            "The first destination is the Elven Forest, home to ancient beings of great power and longevity.",
            "A dark atmosphere from the witch now hangs over the woods — claim the first ingredient before the forest falls into ruin."
        ],
        "fase_2": [
            "The next path leads to the Dwarven Cave, land of master smiths and miners.",
            "It stands deserted: the dwarves fled after the witch's magic tore open a deep rift leading to a dungeon. Retrieve the second ingredient."
        ],
        "fase_3": [
            "Deep within the witch's castle lies the dungeon, where creatures are held for dark potions and experiments.",
            "Brave the dangers inside and claim the third and final ingredient."
       
        ],
        "final": [
            "With the final ingredient in hand, the siblings feel their goal is finally within reach.",
            "The three ingredients shine as one. They reflect on the trials they overcame as each claims their own body for the first time."

        ],
    },
}


IMAGENS_POR_CENA = {  # Arte padrão de cada cena (usada quando não há arte por trecho)
    "intro": "historia_intro.jpg",
    "fase_1": "floresta.jpg",
    "fase_2": "caverna.jpg",
    "fase_3": "masmorra.jpg",
    "fase_4": "castelo.jpg",
    "final": "castelo.jpg",
}

# assets/images/telas/
ARTE_TELA_CHEIA = False 
if ARTE_TELA_CHEIA:  # Desenhos de 320x180 (4x) ou 640x360 (2x) enchem a tela sem distorcer
    ARTE_RECT = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
else:  # Desenhos de 400x225 (2x) ou 160x90 (5x) enchem a moldura sem distorcer
    ARTE_RECT = pygame.Rect((SCREEN_WIDTH - 800) // 2, 28, 800, 450)
CAIXA_RECT = pygame.Rect(60, 514, SCREEN_WIDTH - 120, 176)  # Caixa de diálogo, na base da tela
PADDING_CAIXA = 30  # Espaço entre a borda da caixa e o texto
TAMANHO_TEXTO = 26  # Tamanho da fonte do diálogo
TAMANHO_NOME = 22  # Tamanho da fonte da etiqueta de nome
VELOCIDADE_TEXTO = 45  # Caracteres por segundo no efeito de digitação
DURACAO_TROCA_ARTE = 0.4  # Segundos para a nova arte aparecer por cima da anterior

COR_DOURADO = (255, 230, 120)
COR_FUNDO = (10, 10, 14)


_ARTES = {}  # Cache por nome de arquivo (None = o arquivo não existe)
_PASTAS_ARTE = (
    os.path.join("assets", "imagem", "telas"),
    os.path.join("assets", "images", "telas"),
    os.path.join(".", "imagens", "telas"),
)


def _ajustar_arte(img):  # Coloca a imagem no tamanho da moldura
    if img.get_width() <= ARTE_RECT.width // 2:  # Pixel art (até metade da moldura): amplia sem suavizar
        return pygame.transform.scale(img, ARTE_RECT.size)
    return pygame.transform.smoothscale(img, ARTE_RECT.size)  # Arte grande: reduz com suavização


def _carregar_arte(nome_arquivo):  # Procura o arquivo nas pastas de telas e guarda no cache
    if nome_arquivo not in _ARTES:
        img = None
        for pasta in _PASTAS_ARTE:
            caminho = os.path.join(pasta, nome_arquivo)
            if os.path.exists(caminho):
                try:
                    img = _ajustar_arte(pygame.image.load(caminho).convert())
                    break
                except pygame.error:
                    pass
        _ARTES[nome_arquivo] = img
    return _ARTES[nome_arquivo]


def _arte_da_cena(cena_chave):  # Arte padrão da cena inteira
    candidatos = [IMAGENS_POR_CENA.get(cena_chave)] + [
        f"historia_{cena_chave}.png", f"historia_{cena_chave}.jpg", f"historia_{cena_chave}.jpeg",
        f"{cena_chave}.png", f"{cena_chave}.jpg", "historia.png", "historia.jpg",
    ]
    for nome in candidatos:
        if nome:
            img = _carregar_arte(nome)
            if img:
                return img
    return None


def _arte_do_trecho(cena_chave, indice):  # A deste trecho, a mais recente antes dele, ou a da cena
    for n in range(indice + 1, 0, -1):  # Trecho 1 = primeiro texto da cena
        for extensao in (".png", ".jpg", ".jpeg"):
            img = _carregar_arte(f"historia_{cena_chave}_t{n}{extensao}")
            if img:
                return img
    return _arte_da_cena(cena_chave)


# ---------------- Texto ----------------
def _quebrar_texto(texto, fonte_, largura_maxima):  # Divide o texto em linhas que cabem na largura
    linhas, atual = [], ""
    for palavra in texto.split(" "):
        teste = (atual + " " + palavra).strip()
        if fonte_.size(teste)[0] <= largura_maxima or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    linhas.append(atual)
    return linhas


def _entrada_atual(game):  # Devolve (nome, texto) do trecho atual
    linhas = getattr(game, "historia_linhas", [])
    idx = getattr(game, "historia_indice", 0)
    if not linhas or idx >= len(linhas):
        return "", ""
    entrada = linhas[idx]
    if isinstance(entrada, dict):
        return entrada.get("nome", ""), entrada.get("texto", "")
    return "", entrada


def _preparar_linha_atual(game):  # Recomeça o efeito de digitação para o trecho atual
    game.historia_chars = 0.0  # Quantos caracteres já apareceram
    game.historia_texto_linhas = None  # Linhas quebradas (calculadas no primeiro desenho)
    game.historia_tempo_trecho = 0.0  # Para o triângulo piscando


# ---------------- Fluxo ----------------
def abrir_historia(game, cena_chave, proximo_estado="jogo", fase_alvo=None):  # Prepara uma cena para ser exibida
    idioma = getattr(game, "idioma", "pt")  # Pega idioma atual ou usa "pt"
    linhas = HISTORIAS.get(idioma, HISTORIAS["pt"]).get(cena_chave, [])  # Busca os trechos da cena

    game.historia_cena = cena_chave  # Identificador da cena atual
    game.historia_linhas = linhas  # Lista de trechos da história
    game.historia_indice = 0  # Começa no primeiro trecho
    game.historia_proximo_estado = proximo_estado  # Estado para onde ir ao terminar/pular
    game.historia_fase_alvo = fase_alvo  # Fase a carregar quando for para o jogo (se aplicável)
    game.historia_arte_atual = None  # A arte da cena aparece com a transição suave
    game.historia_arte_anterior = None
    game.historia_arte_fade = 1.0
    _preparar_linha_atual(game)  # Inicializa a digitação do primeiro trecho
    game.estado = "historia"  # Muda o estado atual para a tela de história


def _concluir_historia(game):  # Avança para a próxima história em cadeia, próximo estado ou fase
    cena_atual = getattr(game, "historia_cena", None)  # Cena que acabou de encerrar
    idioma = getattr(game, "idioma", "pt")  # Idioma atual
    prox_estado = getattr(game, "historia_proximo_estado", "jogo")  # Estado final desejado
    fase_alvo = getattr(game, "historia_fase_alvo", None)  # Fase final a carregar quando for jogar

    if cena_atual == "intro" and "fase_1" in HISTORIAS.get(idioma, HISTORIAS["pt"]):  # Da intro, emenda na história da Fase 1
        abrir_historia(game, "fase_1", proximo_estado=prox_estado, fase_alvo=fase_alvo)  # Preserva destino final para após a fase_1
        return

    if fase_alvo is not None and hasattr(game, "carregar_fase"):
        game.carregar_fase(fase_alvo)  # Carrega a fase indicada, se existir esse método no Game
    game.estado = prox_estado  # Vai para a tela/estado seguinte


def _avancar_ou_concluir(game):  # Avança para o próximo trecho da cena ou encerra a cena se acabou
    linhas = getattr(game, "historia_linhas", [])
    idx = getattr(game, "historia_indice", 0)
    if idx + 1 < len(linhas):  # Ainda há próximo trecho na cena
        game.historia_indice += 1
        _preparar_linha_atual(game)
    else:  # Terminou todos os trechos
        _concluir_historia(game)


def _confirmar(game):  # ENTER / clique: completa o texto ou avança
    _, texto = _entrada_atual(game)
    if game.historia_chars < len(texto):
        game.historia_chars = float(len(texto))  # Mostra o trecho inteiro de uma vez
    else:
        _avancar_ou_concluir(game)


def _desenhar_arte(game, arte):  # Arte da cena (com transição suave) ou fundo liso
    game.screen.fill(COR_FUNDO)
    if not isinstance(arte, pygame.Surface):
        return
    if game.historia_arte_fade < 1.0:  # A nova arte aparece aos poucos sobre a anterior
        anterior = getattr(game, "historia_arte_anterior", None)
        if isinstance(anterior, pygame.Surface):
            game.screen.blit(anterior, ARTE_RECT.topleft)
        nova = arte.copy()
        nova.set_alpha(int(255 * game.historia_arte_fade))
        game.screen.blit(nova, ARTE_RECT.topleft)
    else:
        game.screen.blit(arte, ARTE_RECT.topleft)
    if not ARTE_TELA_CHEIA:
        pygame.draw.rect(game.screen, COR_DOURADO, ARTE_RECT.inflate(10, 10), 3)  # Moldura dourada


def _desenhar_caixa(game, nome, texto):  # Caixa de diálogo: painel, nome, texto digitado e triângulo
    painel = pygame.Surface(CAIXA_RECT.size, pygame.SRCALPHA)
    painel.fill((10, 10, 25, 225))
    game.screen.blit(painel, CAIXA_RECT.topleft)
    pygame.draw.rect(game.screen, COR_DOURADO, CAIXA_RECT, 3)

    if nome:  # Etiqueta com o nome de quem fala, sobre a borda de cima
        img_nome = fonte("titulo", TAMANHO_NOME).render(nome, True, COR_DOURADO)
        etiqueta = img_nome.get_rect(topleft=(CAIXA_RECT.x + 24, CAIXA_RECT.y - 22)).inflate(36, 18)
        pygame.draw.rect(game.screen, (10, 10, 25), etiqueta)
        pygame.draw.rect(game.screen, COR_DOURADO, etiqueta, 3)
        game.screen.blit(img_nome, img_nome.get_rect(center=etiqueta.center))

    f_texto = fonte("texto", TAMANHO_TEXTO)
    if game.historia_texto_linhas is None:  # Quebra o texto inteiro uma vez, para as palavras não "pularem" de linha
        game.historia_texto_linhas = _quebrar_texto(texto, f_texto, CAIXA_RECT.width - 2 * PADDING_CAIXA)
    restante = int(game.historia_chars)
    y = CAIXA_RECT.y + PADDING_CAIXA - 4
    for linha in game.historia_texto_linhas:
        parte = linha[:restante]
        restante -= len(linha) + 1  # +1: o espaço que a quebra de linha consumiu
        if parte:
            game.screen.blit(f_texto.render(parte, True, (255, 255, 255)), (CAIXA_RECT.x + PADDING_CAIXA, y))
        y += f_texto.get_linesize() + 6
        if restante <= 0:
            break

    if game.historia_chars >= len(texto) and int(game.historia_tempo_trecho * 2) % 2 == 0:  # Triângulo piscando: pode apertar ENTER
        cx, cy = CAIXA_RECT.right - 36, CAIXA_RECT.bottom - 26
        pygame.draw.polygon(game.screen, COR_DOURADO, [(cx - 10, cy - 8), (cx + 10, cy - 8), (cx, cy + 6)])


def tela_historia(game):  # Renderiza e controla a cena de história com caixa de diálogo
    dt = min(game.clock.tick(FPS) / 1000.0, 0.1)  # Tempo do quadro (limitado para não "pular" texto)
    if not hasattr(game, "historia_chars"):
        _preparar_linha_atual(game)

    f_botao = fonte("texto", 22)
    surf_pular = f_botao.render(tr(game, "pular_historia"), True, COR_DOURADO)
    rect_pular = surf_pular.get_rect(topright=(SCREEN_WIDTH - 36, 24)).inflate(24, 12)  # pular

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            game.running = False
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:  # ESC encerra a cena
                _concluir_historia(game)
                return
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                _confirmar(game)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if rect_pular.collidepoint(event.pos):
                game.som_clique.play()
                _concluir_historia(game)
                return
            _confirmar(game)
        if game.estado != "historia":
            return

    # Arte do trecho atual, com transição quando muda
    idx = getattr(game, "historia_indice", 0)
    arte = _arte_do_trecho(getattr(game, "historia_cena", "intro"), idx)
    if arte is not getattr(game, "historia_arte_atual", None):
        game.historia_arte_anterior = getattr(game, "historia_arte_atual", None)
        game.historia_arte_atual = arte
        game.historia_arte_fade = 0.0
    game.historia_arte_fade = min(1.0, getattr(game, "historia_arte_fade", 1.0) + dt / DURACAO_TROCA_ARTE)

    nome, texto = _entrada_atual(game)
    game.historia_tempo_trecho += dt
    if game.historia_chars < len(texto):  # Efeito de digitação
        game.historia_chars = min(float(len(texto)), game.historia_chars + VELOCIDADE_TEXTO * dt)

    _desenhar_arte(game, arte)
    _desenhar_caixa(game, nome, texto)

    hover = rect_pular.collidepoint(pygame.mouse.get_pos())  # pular
    pygame.draw.rect(game.screen, (10, 10, 25), rect_pular)
    pygame.draw.rect(game.screen, (255, 255, 255) if hover else COR_DOURADO, rect_pular, 2)
    game.screen.blit(surf_pular, surf_pular.get_rect(center=rect_pular.center))

    pygame.display.flip()