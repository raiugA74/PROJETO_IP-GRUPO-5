import pygame
import os
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS  # Dimensões da tela e FPS
from interface.idiomas import tr  # Função de tradução (pt / en)

HISTORIAS = {  # Textos das cenas de história por chave (ex: "intro", "fase_1", "fase_2", "fase_3", "fase_4")
    "pt": {
        "intro": [  # História principal ao iniciar Novo Jogo: maldição, Radiância e o chamado para a jornada
            "Há quase duas décadas, uma bruxa teve a visão de que dois irmãos nasceriam na Cidade da Luz e a levariam à ruína.",
            "Para impedir esse destino, ela os amaldiçoou no nascimento, condenando suas almas a dividirem o mesmo corpo.",
            "Quinze anos depois, Radiância surge em sonhos e concede a eles os poderes da luz e da escuridão.",
            "A divindade revela a fórmula de uma poção capaz de quebrar a maldição e três locais com os ingredientes — mas o elixir só fará efeito no castelo da bruxa, após derrotá-la.",
            "Após um ano de treino para dominar luz e escuridão, é hora de partir em busca dos três ingredientes e do confronto final."
        ],
        "fase_1": [  # 1º mapa: Floresta dos Elfos (primeiro ingrediente)
            "O primeiro destino é a Floresta dos Elfos, lar de seres ancestrais de grande poder e longevidade.",
            "A mata está tomada por um clima sombrio causado pela bruxa — encontre o primeiro ingrediente antes que a floresta caia em ruínas."
        ],
        "fase_2": [  # 2º mapa: Caverna dos Anões (segundo ingrediente)
            "O próximo caminho leva à Caverna dos Anões, mestres da forja e da mineração.",
            "O lugar está vazio: os anões fugiram quando a magia da bruxa abriu uma fenda profunda para uma masmorra. Recupere o segundo ingrediente."
        ],
        "fase_3": [  # 3º mapa: Masmorra (terceiro ingrediente)
            "Nas entranhas do castelo da bruxa fica a masmorra, onde criaturas são presas para experimentos e poções sombrias.",
            "Enfrente os perigos deste lugar e garanta o terceiro e último ingrediente da poção."
        ],
        "fase_4": [  # 4º mapa: Castelo da Bruxa (batalha final e escolha)
            "Com os três ingredientes em mãos, os irmãos sobem ao castelo sombrio, cheio de plantas exóticas e artefatos alquímicos.",
            "A bruxa está à frente para a batalha decisiva — e, depois dela, Radiância trará a escolha final: beber o elixir e viver separados sem os poderes, ou mantê-los ligados ao mesmo corpo como parte do panteão da divindade."
        ],
    },
    "en": {
        "intro": [
            "Nearly two decades ago, a witch foresaw that two brothers born in the City of Light would bring her ruin.",
            "To stop that fate, she cursed them at birth, binding their souls to share a single body.",
            "Fifteen years later, Radiance appears in their dreams and grants them the powers of light and darkness.",
            "The deity reveals a potion formula that can break the curse and three locations holding the ingredients — yet it will only work inside the witch's castle, after defeating her.",
            "After a year of training to master light and darkness, it is time to set out for the three ingredients and the final showdown."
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
        "fase_4": [
            "With all three ingredients gathered, the brothers climb the gloomy castle filled with exotic plants and alchemical artifacts.",
            "The witch awaits for the decisive battle — and afterward, Radiance will offer the final choice: drink the elixir to live separate lives without powers, or stay bound in one body as part of the deity's pantheon."
        ],
    },
}

IMAGENS_POR_CENA = {  # Liga cada cena ao nome exato do arquivo de imagem
    "intro": "historia_intro.jpg",
    "fase_1": "floresta.jpg",
    "fase_2": "caverna.jpg",
    "fase_3": "masmorra.jpg",
    "fase_4": "castelo.jpg",
}

_IMAGENS_HISTORIA = {}  # Cache de Surfaces carregadas por cena


def _obter_fundo_historia(cena_chave):  # Carrega imagem apenas nas demais cenas; "intro" usa fundo preto
    if cena_chave == "intro":  # Na introdução, não carrega imagem para manter a tela preta
        _IMAGENS_HISTORIA["intro"] = None  # Garante que não fique nenhuma imagem salva no cache da intro
        return None  # Faz tela_historia usar o fundo escuro/preto

    if cena_chave in _IMAGENS_HISTORIA:  # Retorna do cache apenas se for uma Surface válida
        cached = _IMAGENS_HISTORIA[cena_chave]
        if cached is None or isinstance(cached, pygame.Surface):
            return cached
        del _IMAGENS_HISTORIA[cena_chave]  # Remove item inválido (ex.: str) do cache

    nome_arquivo = IMAGENS_POR_CENA.get(cena_chave)
    pastas_base = [  # Pastas onde as imagens das telas podem estar
        os.path.join("assets", "imagem", "telas"),
        os.path.join("assets", "images", "telas"),
        os.path.join(".", "imagens", "telas"),
    ]

    nomes_candidatos = []
    if nome_arquivo:
        nomes_candidatos.append(nome_arquivo)
    nomes_candidatos.extend([
        f"historia_{cena_chave}.png",
        f"historia_{cena_chave}.jpg",
        f"historia_{cena_chave}.jpeg",
        f"{cena_chave}.png",
        f"{cena_chave}.jpg",
        "historia.png",
        "historia.jpg",
    ])

    for pasta in pastas_base:
        for nome in nomes_candidatos:
            caminho = os.path.join(pasta, nome)
            if os.path.exists(caminho):
                try:
                    img = pygame.image.load(caminho).convert()  # Carrega imagem como Surface
                    img = pygame.transform.scale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))  # Ajusta ao tamanho da tela (ex.: 1280x720)
                    _IMAGENS_HISTORIA[cena_chave] = img  # Guarda Surface no cache
                    return img
                except pygame.error:
                    pass

    _IMAGENS_HISTORIA[cena_chave] = None  # Marca que não há imagem disponível para essa cena
    return None


def _quebrar_texto(texto, fonte, largura_maxima):  # Divide um texto longo em várias linhas que cabem na tela
    palavras = texto.split(" ")  # Separa o parágrafo por espaços
    linhas_quebradas = []  # Lista final de linhas ajustadas
    linha_atual = ""  # Linha sendo montada no momento

    for palavra in palavras:  # Percorre cada palavra
        teste = f"{linha_atual} {palavra}".strip() if linha_atual else palavra  # Testa adicionar a próxima palavra
        if fonte.size(teste)[0] <= largura_maxima:  # Se couber na largura permitida
            linha_atual = teste  # Mantém na linha atual
        else:  # Se estourar a largura máxima
            if linha_atual:  # Salva a linha que já estava pronta
                linhas_quebradas.append(linha_atual)
            linha_atual = palavra  # Começa nova linha com a palavra atual

    if linha_atual:  # Adiciona a última linha restante
        linhas_quebradas.append(linha_atual)

    return linhas_quebradas  # Retorna lista de linhas prontas para desenhar


def _preparar_linha_atual(game):  # Prepara contagem de palavras e cronômetro da linha atual
    linhas = getattr(game, "historia_linhas", [])
    idx = getattr(game, "historia_indice", 0)
    if linhas and 0 <= idx < len(linhas):
        total_palavras = len(linhas[idx].split())
    else:
        total_palavras = 0

    game.historia_palavras_visiveis = 1 if total_palavras > 0 else 0  # Começa exibindo a 1ª palavra
    game.historia_total_palavras = total_palavras  # Total de palavras da linha atual
    game.historia_timer_palavra = 0.0  # Acumulador de tempo para próxima palavra
    game.historia_timer_pos_linha = 0.0  # Tempo aguardando após a linha terminar antes de emendar na próxima


def abrir_historia(game, cena_chave, proximo_estado="jogo", fase_alvo=None):  # Prepara uma cena de história para ser exibida
    idioma = getattr(game, "idioma", "pt")  # Pega idioma atual ou usa "pt"
    linhas = HISTORIAS.get(idioma, HISTORIAS["pt"]).get(cena_chave, [])  # Busca parágrafos da cena

    game.historia_cena = cena_chave  # Identificador da cena atual
    game.historia_linhas = linhas  # Lista de trechos da história
    game.historia_indice = 0  # Começa no primeiro trecho
    game.historia_proximo_estado = proximo_estado  # Estado para onde ir ao terminar/pular
    game.historia_fase_alvo = fase_alvo  # Fase a carregar quando for para o jogo (se aplicável)
    game.historia_intervalo_palavra = 0.14  # Segundos entre cada palavra (ritmo confortável de leitura)
    game.historia_pausa_proxima = 1.6  # Pausa em segundos após a linha terminar antes de emendar na próxima
    _preparar_linha_atual(game)  # Inicializa timers da primeira linha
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


def _avancar_ou_concluir(game):  # Avança para a próxima linha da cena ou encerra a cena se acabou
    linhas = getattr(game, "historia_linhas", [])
    idx = getattr(game, "historia_indice", 0)
    if idx + 1 < len(linhas):  # Ainda há próxima linha na cena
        game.historia_indice += 1
        _preparar_linha_atual(game)
    else:  # Terminou todas as linhas (ex.: as 5 linhas da intro)
        _concluir_historia(game)


def tela_historia(game):  # Renderiza e controla a cutscene de história com palavras surgindo e avanço automático
    dt = game.clock.tick(FPS) / 1000.0  # Delta time em segundos para manter ritmo constante em qualquer FPS
    mouse_pos = pygame.mouse.get_pos()  # Posição atual do mouse
    cena_chave = getattr(game, "historia_cena", "intro")  # Cena de história atual
    fundo = _obter_fundo_historia(cena_chave)  # Busca imagem de fundo da cena

    if isinstance(fundo, pygame.Surface):  # Garante que fundo é uma Surface válida do Pygame
        game.screen.blit(fundo, (0, 0))  # Desenha imagem de fundo da cutscene
        veuzinho = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)  # Camada escura suave para contraste
        veuzinho.fill((0, 0, 0, 125))  # Mantém arte visível e texto fácil de ler
        game.screen.blit(veuzinho, (0, 0))  # Aplica camada sobre o fundo
    else:  # Se ainda não há imagem criada ou carregada
        game.screen.fill((10, 10, 14))  # Fundo escuro para leitura confortável

    linhas = getattr(game, "historia_linhas", [])  # Trechos da história atual
    idx = getattr(game, "historia_indice", 0)  # Índice do trecho atual

    if not hasattr(game, "historia_palavras_visiveis"):
        _preparar_linha_atual(game)

    intervalo_palavra = getattr(game, "historia_intervalo_palavra", 0.14)  # Velocidade entre palavras
    pausa_proxima = getattr(game, "historia_pausa_proxima", 1.6)  # Tempo de leitura antes de emendar na próxima linha

    font_titulo = pygame.font.SysFont("arial", 30)  # Fonte do título da cena
    titulo_texto = tr(game, "historia_titulo")  # Título traduzido via tr
    surf_titulo = font_titulo.render(titulo_texto, True, (255, 255, 255))  # Renderiza título
    game.screen.blit(surf_titulo, (SCREEN_WIDTH // 2 - surf_titulo.get_width() // 2, 80))  # Centraliza título

    if linhas and idx < len(linhas):  # Se há trechos para mostrar
        palavras_originais = linhas[idx].split()
        total_palavras = len(palavras_originais)

        # Atualiza aparição palavra por palavra e emenda automática na próxima linha
        if game.historia_palavras_visiveis < total_palavras:
            game.historia_timer_palavra += dt
            while game.historia_timer_palavra >= intervalo_palavra and game.historia_palavras_visiveis < total_palavras:
                game.historia_timer_palavra -= intervalo_palavra
                game.historia_palavras_visiveis += 1
        else:
            game.historia_timer_pos_linha += dt
            if game.historia_timer_pos_linha >= pausa_proxima:
                _avancar_ou_concluir(game)
                idx = getattr(game, "historia_indice", 0)
                palavras_originais = linhas[idx].split() if idx < len(linhas) else []
                total_palavras = len(palavras_originais)

        if linhas and idx < len(linhas):
            visiveis = min(getattr(game, "historia_palavras_visiveis", total_palavras), total_palavras)
            texto_parcial = " ".join(palavras_originais[:visiveis])  # Monta apenas as palavras já reveladas
            linhas_exibidas = _quebrar_texto(texto_parcial, game.font, SCREEN_WIDTH - 140)  # Quebra texto para caber na tela
            altura_linha = game.font.get_linesize() + 4  # Espaçamento entre linhas
            bloco_altura = len(linhas_exibidas) * altura_linha  # Altura total do bloco de texto
            y_inicial = SCREEN_HEIGHT // 2 - bloco_altura // 2 - 20  # Centraliza verticalmente o bloco

            for i, linha in enumerate(linhas_exibidas):  # Desenha cada linha centralizada
                surf_texto = game.font.render(linha, True, (235, 235, 235))  # Renderiza linha
                game.screen.blit(surf_texto, (SCREEN_WIDTH // 2 - surf_texto.get_width() // 2, y_inicial + i * altura_linha))  # Posiciona linha

            contador = f"{idx + 1}/{len(linhas)}"  # Mostra em qual parte da história está (ex.: 1/5)
            surf_cont = game.font.render(contador, True, (180, 180, 180))  # Renderiza contador
            game.screen.blit(surf_cont, (SCREEN_WIDTH // 2 - surf_cont.get_width() // 2, y_inicial + bloco_altura + 25))  # Posiciona abaixo do texto
    else:
        _concluir_historia(game)  # Se não houver linhas, segue direto
        pygame.display.flip()
        return

    # Botão de Pular no canto inferior direito (ótimo para apresentações rápidas)
    rotulo_pular = tr(game, "pular_historia")  # Texto do botão pular via tr
    surf_pular = game.font.render(rotulo_pular, True, (255, 230, 120))  # Renderiza botão pular
    rect_pular = surf_pular.get_rect(bottomright=(SCREEN_WIDTH - 40, SCREEN_HEIGHT - 35)).inflate(24, 12)  # Área clicável

    if rect_pular.collidepoint(mouse_pos):  # Destaca botão ao passar o mouse
        pygame.draw.rect(game.screen, (255, 230, 120), rect_pular, 2)  # Desenha borda de hover

    game.screen.blit(surf_pular, surf_pular.get_rect(center=rect_pular.center))  # Desenha texto do botão

    # Dica simples na parte inferior esquerda
    dica = tr(game, "dica_historia")  # Dica traduzida via tr
    surf_dica = game.font.render(dica, True, (195, 195, 195))  # Renderiza dica
    game.screen.blit(surf_dica, (40, SCREEN_HEIGHT - 28))  # Posiciona dica na base

    for event in pygame.event.get():  # Processa eventos da tela de história
        if event.type == pygame.QUIT:  # Fechar janela
            game.running = False  # Encerra jogo

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Clique esquerdo
            if rect_pular.collidepoint(event.pos):  # Clicou em Pular
                if hasattr(game, "som_clique"):
                    game.som_clique.play()  # Toca som de clique
                _concluir_historia(game)  # Vai para próxima cena da cadeia ou para o jogo/fase
                break
            else:  # Clicou na tela: revela o resto da linha atual ou já avança para a próxima
                if hasattr(game, "som_clique"):
                    game.som_clique.play()
                total_palavras = getattr(game, "historia_total_palavras", 0)
                if getattr(game, "historia_palavras_visiveis", 0) < total_palavras:
                    game.historia_palavras_visiveis = total_palavras
                    game.historia_timer_pos_linha = 0.0
                else:
                    _avancar_ou_concluir(game)
                    break

        elif event.type == pygame.KEYDOWN:  # Teclas de atalho
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):  # ENTER ou ESPAÇO revela linha ou avança
                total_palavras = getattr(game, "historia_total_palavras", 0)
                if getattr(game, "historia_palavras_visiveis", 0) < total_palavras:
                    game.historia_palavras_visiveis = total_palavras
                    game.historia_timer_pos_linha = 0.0
                else:
                    _avancar_ou_concluir(game)
                    break
            elif event.key == pygame.K_ESCAPE:  # ESC também permite pular rápido na apresentação
                _concluir_historia(game)
                break

    pygame.display.flip()  # Atualiza tela