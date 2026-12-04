import pygame
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS  # Dimensões da tela e FPS
from idiomas import tr  # Função de tradução (pt / en)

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

def abrir_historia(game, cena_chave, proximo_estado="jogo", fase_alvo=None):  # Prepara uma cena de história para ser exibida
    idioma = getattr(game, "idioma", "pt")  # Pega idioma atual ou usa "pt"
    linhas = HISTORIAS.get(idioma, HISTORIAS["pt"]).get(cena_chave, [])  # Busca parágrafos da cena

    game.historia_cena = cena_chave  # Identificador da cena atual
    game.historia_linhas = linhas  # Lista de trechos da história
    game.historia_indice = 0  # Começa no primeiro trecho
    game.historia_proximo_estado = proximo_estado  # Estado para onde ir ao terminar/pular
    game.historia_fase_alvo = fase_alvo  # Fase a carregar quando for para o jogo (se aplicável)
    game.estado = "historia"  # Muda o estado atual para a tela de história

def _concluir_historia(game):  # Avança para o próximo estado/fase ao terminar ou pular a história
    if getattr(game, "historia_fase_alvo", None) is not None and hasattr(game, "carregar_fase"):
        game.carregar_fase(game.historia_fase_alvo)  # Carrega a fase indicada, se existir esse método no Game
    game.estado = getattr(game, "historia_proximo_estado", "jogo")  # Vai para a tela/estado seguinte

def tela_historia(game):  # Renderiza e controla a tela de história e o botão de pular
    mouse_pos = pygame.mouse.get_pos()  # Posição atual do mouse
    game.screen.fill((10, 10, 14))  # Fundo escuro para leitura confortável

    linhas = getattr(game, "historia_linhas", [])  # Trechos da história atual
    idx = getattr(game, "historia_indice", 0)  # Índice do trecho atual

    font_titulo = pygame.font.SysFont("arial", 30)  # Fonte do título da cena
    titulo_texto = tr(game, "historia_titulo")  # Título traduzido via tr
    surf_titulo = font_titulo.render(titulo_texto, True, (255, 255, 255))  # Renderiza título
    game.screen.blit(surf_titulo, (SCREEN_WIDTH // 2 - surf_titulo.get_width() // 2, 80))  # Centraliza título

    if linhas and idx < len(linhas):  # Se há trechos para mostrar
        texto_atual = linhas[idx]  # Trecho exibido agora
        linhas_exibidas = _quebrar_texto(texto_atual, game.font, SCREEN_WIDTH - 140)  # Quebra texto para caber na tela
        altura_linha = game.font.get_linesize() + 4  # Espaçamento entre linhas
        bloco_altura = len(linhas_exibidas) * altura_linha  # Altura total do bloco de texto
        y_inicial = SCREEN_HEIGHT // 2 - bloco_altura // 2 - 20  # Centraliza verticalmente o bloco

        for i, linha in enumerate(linhas_exibidas):  # Desenha cada linha centralizada
            surf_texto = game.font.render(linha, True, (235, 235, 235))  # Renderiza linha
            game.screen.blit(surf_texto, (SCREEN_WIDTH // 2 - surf_texto.get_width() // 2, y_inicial + i * altura_linha))  # Posiciona linha

        contador = f"{idx + 1}/{len(linhas)}"  # Mostra em qual parte da história está
        surf_cont = game.font.render(contador, True, (150, 150, 150))  # Renderiza contador
        game.screen.blit(surf_cont, (SCREEN_WIDTH // 2 - surf_cont.get_width() // 2, y_inicial + bloco_altura + 25))  # Posiciona abaixo do texto
    else:
        _concluir_historia(game)  # Se não houver linhas, segue direto
        pygame.display.flip()
        game.clock.tick(FPS)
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
    surf_dica = game.font.render(dica, True, (175, 175, 175))  # Renderiza dica
    game.screen.blit(surf_dica, (40, SCREEN_HEIGHT - 28))  # Posiciona dica na base

    for event in pygame.event.get():  # Processa eventos da tela de história
        if event.type == pygame.QUIT:  # Fechar janela
            game.running = False  # Encerra jogo

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Clique esquerdo
            if rect_pular.collidepoint(event.pos):  # Clicou em Pular
                if hasattr(game, "som_clique"):
                    game.som_clique.play()  # Toca som de clique
                _concluir_historia(game)  # Vai direto para o jogo/fase
            else:  # Clicou em qualquer outro lugar: avança o texto
                if hasattr(game, "som_clique"):
                    game.som_clique.play()
                if idx + 1 < len(linhas):  # Ainda tem trecho seguinte
                    game.historia_indice += 1  # Avança trecho
                else:  # Acabaram os trechos da cena
                    _concluir_historia(game)  # Vai para o próximo estado/fase

        elif event.type == pygame.KEYDOWN:  # Teclas de atalho
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):  # ENTER ou ESPAÇO avança o texto
                if idx + 1 < len(linhas):
                    game.historia_indice += 1
                else:
                    _concluir_historia(game)
            elif event.key == pygame.K_ESCAPE:  # ESC também permite pular rápido na apresentação
                _concluir_historia(game)

    pygame.display.flip()  # Atualiza tela
    game.clock.tick(FPS)  # Mantém FPS estável