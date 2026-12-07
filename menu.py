import pygame
import math
import random
import json
import os
import story  # Módulo da tela de história e narrativa do jogo
from idiomas import tr, salvar_idioma, _garantir_idioma  # Funções de tradução e idioma

from constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS  # Largura, altura da tela e taxa de quadros por segundo
from save_manager import salvar_jogo, carregar_jogo  # Funções de salvar e carregar progresso

def desenhar_hover_menu(tela, lista_botoes, mouse_pos, particulas):  # Desenha efeitos de hover nos botões do menu
    tempo_ms = pygame.time.get_ticks()  # Tempo decorrido desde o início do pygame (em ms)
    pulso = int((math.sin(tempo_ms * 0.008) + 1) * 20)  # Valor oscilante para pulsar o brilho

    botao_hover = None  # Guarda o botão sob o cursor, se houver
    for rect in lista_botoes:  # Percorre os retângulos dos botões
        if rect.collidepoint(mouse_pos):  # Verifica se o mouse está sobre o botão
            botao_hover = rect  # Marca o botão em hover
            break  # Para no primeiro botão encontrado

    novas_particulas = []  # Lista temporária de partículas ativas
    if botao_hover is not None and random.random() < 0.65:  # Chance de criar nova partícula no hover
        px = random.randint(botao_hover.left - 10, botao_hover.right + 18)  # Posição X inicial da partícula
        py = random.randint(botao_hover.top - 4, botao_hover.bottom + 4)  # Posição Y inicial da partícula
        vx = random.uniform(0.3, 1.2)  # Velocidade horizontal da partícula
        vy = random.uniform(-0.8, 0.8)  # Velocidade vertical da partícula
        particulas.append([px, py, vx, vy, 220])  # Adiciona partícula com transparência inicial 220

    for p in particulas:  # Atualiza e desenha cada partícula
        p[0] += p[2]  # Move partícula em X
        p[1] += p[3]  # Move partícula em Y
        p[4] -= 5  # Reduz transparência (fade out)
        if p[4] > 0:  # Mantém partícula se ainda estiver visível
            surf_p = pygame.Surface((8, 8), pygame.SRCALPHA)  # Superfície pequena com canal alfa
            pygame.draw.circle(surf_p, (255, 235, 160, p[4]), (4, 4), 2)  # Desenha círculo brilhante
            tela.blit(surf_p, (int(p[0]), int(p[1])))  # Desenha partícula na tela
            novas_particulas.append(p)  # Salva partícula viva
    particulas[:] = novas_particulas  # Atualiza lista original de partículas

    if botao_hover is not None:  # Se algum botão está com mouse em cima
        # Brilho encaixado dentro do retângulo branco (descontando 4px em cada lado)
        margem = 4  # Margem interna para o brilho
        largura_glow = max(1, botao_hover.width - margem * 2)  # Largura do brilho (mínimo 1px)
        altura_glow = max(1, botao_hover.height - margem * 2)  # Altura do brilho (mínimo 1px)

        glow = pygame.Surface((largura_glow, altura_glow), pygame.SRCALPHA)  # Superfície transparente do brilho
        glow.fill((255, 230, 150, 35 + pulso))  # Preenche com cor dourada pulsante
        tela.blit(glow, (botao_hover.x + margem, botao_hover.y + margem))  # Desenha brilho dentro do botão

        pygame.draw.rect(tela, (220, 220, 220), botao_hover, 2)  # Desenha borda ao redor do botão

        desloc_seta = int(math.sin(tempo_ms * 0.01) * 3)  # Oscilação horizontal da seta indicadora
        sx = botao_hover.left - 18 + desloc_seta  # Posição X da seta à esquerda do botão
        sy = botao_hover.centery  # Posição Y centralizada no botão
        seta = [(sx, sy - 7), (sx + 10, sy), (sx, sy + 7)]  # Vértices do triângulo da seta
        pygame.draw.polygon(tela, (255, 240, 170), seta)  # Desenha a seta na tela
    else:  # Se não há botão em hover
        particulas.clear()  # Limpa partículas restantes

def tela_menu(game):  # Renderiza e controla a tela inicial do menu
    _garantir_idioma(game)  # Garante que o idioma salvo seja carregado logo no menu
    # Se tiver uma imagem do menu em inglês (ex: game.menu_image_en), troca automaticamente aqui
    if game.idioma == "en" and hasattr(game, "menu_image_en") and game.menu_image_en is not None:
        game.screen.blit(game.menu_image_en, (0, 0))  # Desenha fundo do menu em inglês
    else:
        game.screen.blit(game.menu_image, (0, 0))  # Desenha imagem de fundo do menu
    mouse_pos = pygame.mouse.get_pos()  # Pega posição atual do mouse

    # 1. Efeito visual enquanto segura o clique
    if game.botao_pressionado is not None and pygame.mouse.get_pressed()[0]:  # Se botão esquerdo está seguro em um botão
        overlay = pygame.Surface((game.botao_pressionado.width, game.botao_pressionado.height), pygame.SRCALPHA)  # Cria máscara do tamanho do botão
        overlay.fill((0, 0, 0, 110))  # Escurece levemente o botão pressionado
        game.screen.blit(overlay, game.botao_pressionado.topleft)  # Aplica escurecimento sobre o botão
        pygame.draw.rect(game.screen, (255, 255, 255), game.botao_pressionado.move(2, 2), 2)  # Desenha borda deslocada para simular afundamento
    else:  # Se não está segurando clique
        game.botao_pressionado = None  # Limpa botão pressionado
        desenhar_hover_menu(game.screen, game.botoes_menu, mouse_pos, game.particulas_menu)  # Desenha efeito hover normal

    # 2. Eventos: marca ao apertar (MOUSEBUTTONDOWN) e executa ao soltar (MOUSEBUTTONUP)
    for event in pygame.event.get():  # Lê eventos da fila do pygame
        if event.type == pygame.QUIT:  # Se clicou no fechar da janela
            game.running = False  # Encerra o loop principal do jogo

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Se apertou botão esquerdo do mouse
            pos = event.pos  # Posição do clique
            for rect in game.botoes_menu:  # Verifica qual botão foi atingido
                if rect.collidepoint(pos):  # Se clicou dentro do botão
                    game.botao_pressionado = rect  # Marca o botão como pressionado
                    game.som_clique.play()  # Toca som de clique
                    break  # Para busca nos botões
        # 3. Executa a ação do botão ao soltar o clique
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:  # Se soltou o botão esquerdo do mouse
            pos = event.pos  # Posição do mouse ao soltar
            if game.botao_pressionado is not None and game.botao_pressionado.collidepoint(pos):  # Confirma que soltou no mesmo botão
                if game.botao_pressionado == game.rect_novo_jogo:  # Botão "Novo Jogo"
                    game.reiniciar_partida(fase=1)  # Prepara a partida do zero na Fase 1
                    story.abrir_historia(game, "intro", proximo_estado="jogo", fase_alvo=1)  # Mostra a história antes de começar
                elif game.botao_pressionado == game.rect_continuar:  # Botão "Continuar"
                    carregar_jogo(game)  # Carrega jogo salvo
                elif game.botao_pressionado == game.rect_opcoes:  # Botão "Opções"
                    game.estado_anterior = "menu"  # Salva origem para voltar depois
                    game.estado = "opções"  # Muda para tela de opções
                elif game.botao_pressionado == game.rect_sair:  # Botão "Sair"
                    game.running = False  # Fecha o jogo
            game.botao_pressionado = None  # Reseta botão pressionado ao soltar

    pygame.display.flip()  # Atualiza a tela

# 4. Tela de opções
def tela_opcoes(game):  # Renderiza e controla a tela de opções
    mouse_pos = pygame.mouse.get_pos()  # Posição atual do mouse
    game.screen.blit(game.opções_image, (0, 0))  # Desenha fundo da tela de opções

    font_titulo = pygame.font.SysFont("arial", 30)  # Fonte para títulos e itens do menu de opções
    text_surface = font_titulo.render(tr(game, "opcoes_titulo"), True, (255, 255, 255))  # Texto do título
    text_som = font_titulo.render(tr(game, "som"), True, (255, 255, 255))  # Texto da opção "som"
    text_controle = font_titulo.render(tr(game, "controle"), True, (255, 255, 255))  # Texto da opção "controle"
    text_idioma = font_titulo.render(tr(game, "idioma"), True, (255, 255, 255))  # Texto da opção "idioma"

    game.screen.blit(text_surface, (SCREEN_WIDTH // 2 - text_surface.get_width() // 2, 100))  # Centraliza título em X
    game.screen.blit(text_som, (SCREEN_WIDTH // 2 - text_som.get_width() // 2, 150))  # Centraliza opção "som"
    game.screen.blit(text_controle, (SCREEN_WIDTH // 2 - text_controle.get_width() // 2, 200))  # Centraliza opção "controle"
    game.screen.blit(text_idioma, (SCREEN_WIDTH // 2 - text_idioma.get_width() // 2, 250))  # Centraliza opção "idioma"

    rect_som = text_som.get_rect(center=(SCREEN_WIDTH // 2, 150 + text_som.get_height() // 2)).inflate(20, 6)  # Área clicável de "som"
    rect_controle = text_controle.get_rect(center=(SCREEN_WIDTH // 2, 200 + text_controle.get_height() // 2)).inflate(20, 6)  # Área clicável de "controle"
    rect_idioma = text_idioma.get_rect(center=(SCREEN_WIDTH // 2, 250 + text_idioma.get_height() // 2)).inflate(20, 6)  # Área clicável de "idioma"

    botoes_opcoes = [rect_som, rect_controle, rect_idioma]  # Lista base de botões da tela
    rect_menu = None  # Área de voltar ao menu (só existe se veio do jogo)
    rect_reiniciar = None  # Área de reiniciar (só existe se veio do jogo)

    if game.estado_anterior == "jogo":  # Mostra opções extras quando aberto durante uma partida
        text_menu = font_titulo.render(tr(game, "menu"), True, (255, 255, 255))  # Texto "menu"
        game.screen.blit(text_menu, (SCREEN_WIDTH // 2 - text_menu.get_width() // 2, 300))  # Desenha "menu" centralizado abaixo de idioma
        rect_menu = text_menu.get_rect(center=(SCREEN_WIDTH // 2, 300 + text_menu.get_height() // 2)).inflate(20, 6)  # Área clicável de "menu"
        botoes_opcoes.append(rect_menu)  # Adiciona botão "menu" à lista

        text_reiniciar = font_titulo.render(tr(game, "reiniciar"), True, (255, 255, 255))  # Texto "reiniciar"
        game.screen.blit(text_reiniciar, (SCREEN_WIDTH // 2 - text_reiniciar.get_width() // 2, 350))  # Desenha "reiniciar" centralizado
        rect_reiniciar = text_reiniciar.get_rect(center=(SCREEN_WIDTH // 2, 350 + text_reiniciar.get_height() // 2)).inflate(20, 6)  # Área clicável de "reiniciar"
        botoes_opcoes.append(rect_reiniciar)  # Adiciona botão "reiniciar" à lista

    if game.botao_pressionado is not None and pygame.mouse.get_pressed()[0]:  # Efeito visual enquanto segura clique
        overlay = pygame.Surface((game.botao_pressionado.width, game.botao_pressionado.height), pygame.SRCALPHA)  # Superfície transparente
        overlay.fill((0, 0, 0, 110))  # Escurece botão pressionado
        game.screen.blit(overlay, game.botao_pressionado.topleft)  # Desenha escurecimento
        pygame.draw.rect(game.screen, (255, 255, 255), game.botao_pressionado.move(2, 2), 2)  # Borda deslocada
    else:  # Se não está segurando clique
        game.botao_pressionado = None  # Limpa botão pressionado
        desenhar_hover_menu(game.screen, botoes_opcoes, mouse_pos, game.particulas_menu)  # Aplica hover nos botões de opções

    for event in pygame.event.get():  # Processa eventos da janela/entrada
        if event.type == pygame.QUIT:  # Fechar janela
            game.running = False  # Encerra jogo
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:  # Tecla ESC volta para tela anterior
            game.som_clique.play()  # Toca som
            game.estado = game.estado_anterior  # Retorna ao estado anterior
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Clique esquerdo pressionado
            for rect in botoes_opcoes:  # Verifica qual botão foi clicado
                if rect.collidepoint(event.pos):  # Se acertou o botão
                    game.botao_pressionado = rect  # Marca botão pressionado
                    game.som_clique.play()  # Toca som de clique
                    break  # Para loop de botões
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:  # Soltou botão esquerdo
            if game.botao_pressionado is not None and game.botao_pressionado.collidepoint(event.pos):  # Soltou no mesmo botão
                if game.botao_pressionado == rect_som:  # Abre tela de som
                    game.estado = "som"  # Muda estado para "som"
                elif game.botao_pressionado == rect_controle:  # Abre tela de controle
                    game.aguardando_tecla = None  # Limpa estado antigo de espera de tecla
                    game.estado = "controle"  # Muda estado para "controle"
                elif game.botao_pressionado == rect_idioma:  # Abre tela de idioma
                    game.estado = "idioma"  # Muda estado para "idioma"
                elif rect_menu is not None and game.botao_pressionado == rect_menu:  # Salva e volta ao menu
                    salvar_jogo(game)  # Salva progresso atual
                    game.estado = "menu"  # Vai para o menu principal
                elif rect_reiniciar is not None and game.botao_pressionado == rect_reiniciar:  # Reinicia a fase atual
                    game.reiniciar_partida()  # Reseta a fase atual e começa de novo

            game.botao_pressionado = None  # Limpa botão pressionado

    pygame.display.flip()  # Atualiza tela

def tela_som(game):  # Renderiza e controla configurações de áudio
    mouse_pos = pygame.mouse.get_pos()  # Posição atual do mouse
    if hasattr(game, "som_image") and game.som_image is not None:  # Se há imagem de fundo da tela de som
        game.screen.blit(game.som_image, (0, 0))  # Desenha a imagem de fundo da pasta de imagens
    else:  # Caso contrário, usa fundo preto de segurança
        game.screen.fill((0, 0, 0))  # Preenche fundo com preto

    font_titulo = pygame.font.SysFont("arial", 30)  # Fonte do título
    text_som = font_titulo.render(tr(game, "som_titulo"), True, (255, 255, 255))  # Renderiza título "Som"
    game.screen.blit(text_som, (SCREEN_WIDTH // 2 - text_som.get_width() // 2, 100))  # Centraliza título

    # 1. Botão de Mudo (mostra OFF quando normal, ON quando mutado)
    texto_mudo = tr(game, "mudo_on") if game.mudo else tr(game, "mudo_off")  # Define rótulo do mudo
    mudo_surface = game.font.render(texto_mudo, True, (255, 255, 255))  # Renderiza texto do mudo
    rect_mudo = mudo_surface.get_rect(center=(SCREEN_WIDTH // 2, 170))  # Cria retângulo centralizado
    rect_mudo.inflate_ip(20, 10)  # Aumenta área clicável do botão
    game.screen.blit(mudo_surface, mudo_surface.get_rect(center=rect_mudo.center))  # Desenha texto centralizado no botão

    # 2. Barra de Volume (0 à esquerda, 1 à direita)
    barra_x = SCREEN_WIDTH // 2 - 100  # Posição X inicial da barra
    barra_y = 230  # Posição Y da barra
    barra_largura = 200  # Largura total da barra
    barra_altura = 20  # Altura da barra
    rect_barra = pygame.Rect(barra_x, barra_y, barra_largura, barra_altura)  # Retângulo da barra de volume

    lbl_zero = game.font.render("0", True, (255, 255, 255))  # Rótulo mínimo (0)
    lbl_um = game.font.render("1", True, (255, 255, 255))  # Rótulo máximo (1)
    lbl_valor = game.font.render(f"{game.volume_atual:.1f}", True, (200, 200, 200))  # Valor numérico atual formatado

    game.screen.blit(lbl_zero, (barra_x - lbl_zero.get_width() - 12, barra_y - 2))  # Desenha "0" à esquerda
    game.screen.blit(lbl_um, (barra_x + barra_largura + 12, barra_y - 2))  # Desenha "1" à direita
    game.screen.blit(lbl_valor, (SCREEN_WIDTH // 2 - lbl_valor.get_width() // 2, barra_y + 28))  # Desenha valor abaixo da barra

    # Fundo e preenchimento da barra (0 na tela se mudo, mas volume_atual não é perdido)
    pygame.draw.rect(game.screen, (70, 70, 70), rect_barra)  # Desenha fundo cinza da barra
    nivel_visual = 0.0 if game.mudo else game.volume_atual  # Mostra 0 se estiver mutado
    largura_preenchida = int(barra_largura * nivel_visual)  # Calcula largura branca proporcional ao volume
    if largura_preenchida > 0:  # Se houver preenchimento
        pygame.draw.rect(game.screen, (255, 255, 255), (barra_x, barra_y, largura_preenchida, barra_altura))  # Desenha preenchimento
    pygame.draw.rect(game.screen, (220, 220, 220), rect_barra, 2)  # Desenha contorno da barra

    # Hover no botão de mudo
    if rect_mudo.collidepoint(mouse_pos):  # Se mouse está sobre o botão de mudo
        pygame.draw.rect(game.screen, (220, 220, 220), rect_mudo, 2)  # Destaca botão com borda

    # Arrastar ou clicar na barra para ajustar volume_atual (0.0 a 1.0)
    if pygame.mouse.get_pressed()[0] and rect_barra.collidepoint(mouse_pos):  # Se arrastando clique na barra
        rel_x = (mouse_pos[0] - barra_x) / barra_largura  # Fração horizontal (0.0 a 1.0)
        game.volume_atual = max(0.0, min(1.0, round(rel_x, 1)))  # Limita e arredonda para 1 casa decimal
        game.mudo = False  # Desativa mudo ao ajustar volume
        game.aplicar_audio()  # Aplica novo volume no jogo

    dica = game.font.render(tr(game, "dica_som"), True, (185, 185, 185))  # Texto explicativo para sair da tela de som
    game.screen.blit(dica, (SCREEN_WIDTH // 2 - dica.get_width() // 2, barra_y + 70))  # Centraliza dica abaixo do valor do volume

    for event in pygame.event.get():  # Lê eventos
        if event.type == pygame.QUIT:  # Fechar janela
            game.running = False  # Encerra jogo
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:  # ESC volta para opções
            game.som_clique.play()  # Toca som
            game.estado = "opções"  # Retorna para tela de opções
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Clique esquerdo
            if rect_mudo.collidepoint(event.pos):  # Clicou no botão de mudo
                game.mudo = not game.mudo  # Alterna entre mutado e não mutado
                game.aplicar_audio()  # Atualiza áudio
                if not game.mudo:  # Se saiu do mudo
                    game.som_clique.play()  # Toca som de confirmação
            elif rect_barra.collidepoint(event.pos):  # Clicou diretamente na barra
                rel_x = (event.pos[0] - barra_x) / barra_largura  # Calcula posição relativa na barra
                game.volume_atual = max(0.0, min(1.0, round(rel_x, 1)))  # Atualiza volume entre 0.0 e 1.0
                game.mudo = False  # Desativa mudo
                game.aplicar_audio()  # Aplica volume
                game.som_clique.play()  # Toca som de feedback

    pygame.display.flip()  # Atualiza tela

CAMINHO_CONTROLES = os.path.join("save", "controles.json")  # Caminho do arquivo onde os controles são salvos

def salvar_controles(game):  # Salva os binds configurados em JSON
    os.makedirs(os.path.dirname(CAMINHO_CONTROLES), exist_ok=True)  # Cria pasta "save" se não existir
    dados = {}  # Dicionário serializável para JSON
    for chave, bind in game.binds.items():  # Percorre cada ação e seu bind
        if isinstance(bind, tuple) and len(bind) == 2:  # Valida formato (tipo, código)
            dados[chave] = [bind[0], int(bind[1])]  # Converte tupla para lista no JSON
    with open(CAMINHO_CONTROLES, "w", encoding="utf-8") as f:  # Abre arquivo para escrita
        json.dump(dados, f, indent=2)  # Escreve JSON formatado

def carregar_controles(game):  # Carrega os binds salvos do arquivo JSON
    if not os.path.exists(CAMINHO_CONTROLES):  # Se o arquivo não existe, não faz nada
        return  # Sai da função
    try:  # Protege contra erro de leitura ou JSON corrompido
        with open(CAMINHO_CONTROLES, "r", encoding="utf-8") as f:  # Abre arquivo para leitura
            dados = json.load(f)  # Carrega dicionário do JSON
        for chave, valor in dados.items():  # Percorre binds salvos
            if isinstance(valor, list) and len(valor) == 2 and valor[0] in ("key", "mouse"):  # Valida estrutura
                game.binds[chave] = (valor[0], int(valor[1]))  # Restaura bind como tupla
    except (OSError, ValueError, TypeError):  # Ignora falhas de arquivo ou formato inválido
        pass  # Mantém binds atuais/padrão

def _garantir_binds_controle(game):  # Garante que todas as ações tenham bind válido
    carregar_controles(game)  # Carrega binds salvos se existirem
    padrao = {  # Controles padrão do jogo
        "tras": ("key", pygame.K_a),  # Andar para trás = A
        "frente": ("key", pygame.K_d),  # Andar para frente = D
        "pular": ("key", pygame.K_SPACE),  # Pular = Espaço
        "tema": ("key", pygame.K_e),  # Alternar tema = E
    }

    if not hasattr(game, "binds") or not isinstance(game.binds, dict):  # Se ainda não existe dicionário binds
        game.binds = dict(padrao)  # Cria cópia do padrão
    else:  # Se já existe, valida cada item
        for chave, valor_padrao in padrao.items():  # Percorre ações padrão
            atual = game.binds.get(chave)  # Pega valor atual da ação
            # Se ainda estiver no formato antigo (só o código da tecla), converte para ("key", tecla)
            if isinstance(atual, int):  # Formato antigo numérico
                game.binds[chave] = ("key", atual)  # Converte para tupla de tecla
            elif not (isinstance(atual, tuple) and len(atual) == 2):  # Se formato for inválido
                game.binds[chave] = valor_padrao  # Restaura padrão

    if not hasattr(game, "acao_bindando"):  # Garante existência do atributo de rebind
        game.acao_bindando = None  # Nenhuma ação aguardando tecla no início

def _formatar_bind(bind, game=None):  # Converte um bind (tipo, código) em texto legível
    tipo, codigo = bind  # Separa tipo e código
    if tipo == "mouse":  # Se for botão de mouse
        nomes_mouse = {  # Nomes amigáveis para botões do mouse
            1: tr(game, "mouse_esq") if game else "MOUSE ESQ",  # Botão esquerdo
            2: tr(game, "scroll") if game else "SCROLL",  # Botão do scroll
            3: tr(game, "mouse_dir") if game else "MOUSE DIR",  # Botão direito
            4: tr(game, "mouse_lat1") if game else "MOUSE LATERAL 1 (BTN 4)",  # Botão lateral 1
            5: tr(game, "mouse_lat2") if game else "MOUSE LATERAL 2 (BTN 5)",  # Botão lateral 2
        }
        prefixo = tr(game, "mouse_btn") if game else "MOUSE BTN"
        return nomes_mouse.get(codigo, f"{prefixo} {codigo}")  # Retorna nome ou fallback genérico
    return pygame.key.name(codigo).upper()  # Retorna nome da tecla em maiúsculo

def tela_controle(game):  # Renderiza e controla a tela de configuração de teclas/botões
    _garantir_binds_controle(game)  # Garante binds carregados e válidos
    mouse_pos = pygame.mouse.get_pos()  # Posição atual do mouse

    if hasattr(game, "controle_image") and game.controle_image is not None:  # Se há imagem de fundo própria
        game.screen.blit(game.controle_image, (0, 0))  # Desenha imagem de fundo
    else:  # Caso contrário
        game.screen.fill((15, 15, 20))  # Preenche fundo escuro padrão

    font_titulo = pygame.font.SysFont("arial", 30)  # Fonte do título
    titulo = font_titulo.render(tr(game, "controle_titulo"), True, (255, 255, 255))  # Renderiza título "Controle"
    game.screen.blit(titulo, (SCREEN_WIDTH // 2 - titulo.get_width() // 2, 70))  # Centraliza título

    acoes = [  # Lista de ações configuráveis: (chave_interna, texto_exibido)
        ("tras", tr(game, "acao_tras")),  # Ação de recuar
        ("frente", tr(game, "acao_frente")),  # Ação de avançar
        ("pular", tr(game, "acao_pular")),  # Ação de pulo
        ("tema", tr(game, "acao_tema")),  # Ação de trocar tema visual
    ]

    botoes_escolher = {}  # Dicionário que guarda o rect do botão "Escolher" de cada ação
    y_inicial = 135  # Posição Y da primeira linha
    espacamento = 55  # Distância vertical entre linhas

    for i, (chave, nome_acao) in enumerate(acoes):  # Percorre cada ação configurável
        y = y_inicial + i * espacamento  # Calcula posição Y da linha atual

        texto_acao = game.font.render(nome_acao, True, (255, 255, 255))  # Renderiza nome da ação
        game.screen.blit(texto_acao, (SCREEN_WIDTH // 2 - 220, y))  # Desenha nome da ação à esquerda do centro

        if game.acao_bindando == chave:  # Se esta ação está esperando nova tecla/botão
            rotulo_botao = tr(game, "aguardando_bind")  # Instrução ativa
            cor_borda = (255, 220, 90)  # Borda amarela de destaque
        else:  # Estado normal exibindo bind atual
            nome_bind = _formatar_bind(game.binds[chave], game)  # Formata tecla/botão atual
            rotulo_botao = f"[{nome_bind}]  {tr(game, 'escolher')}"  # Texto do botão
            cor_borda = (220, 220, 220)  # Borda cinza-claro padrão

        texto_btn = game.font.render(rotulo_botao, True, (255, 255, 255))  # Renderiza texto do botão
        rect_btn = texto_btn.get_rect(midleft=(SCREEN_WIDTH // 2 + 20, y + texto_acao.get_height() // 2))  # Posiciona à direita do centro
        rect_btn.inflate_ip(18, 10)  # Expande área clicável do botão
        botoes_escolher[chave] = rect_btn  # Guarda retângulo da ação

        if rect_btn.collidepoint(mouse_pos) or game.acao_bindando == chave:  # Destaca no hover ou quando aguardando bind
            pygame.draw.rect(game.screen, cor_borda, rect_btn, 2)  # Desenha borda do botão

        game.screen.blit(texto_btn, texto_btn.get_rect(center=rect_btn.center))  # Desenha texto centralizado no botão

    dica = game.font.render(tr(game, "dica_controle"), True, (185, 185, 185))  # Texto de ajuda na base
    game.screen.blit(dica, (SCREEN_WIDTH // 2 - dica.get_width() // 2, y_inicial + len(acoes) * espacamento + 20))  # Centraliza dica na tela

    for event in pygame.event.get():  # Processa eventos
        if event.type == pygame.QUIT:  # Fechar janela
            game.running = False  # Encerra jogo

        elif event.type == pygame.KEYDOWN:  # Tecla pressionada
            if game.acao_bindando is not None:  # Se está capturando novo bind
                if event.key != pygame.K_ESCAPE:  # ESC cancela em vez de virar bind
                    game.binds[game.acao_bindando] = ("key", event.key)  # Salva nova tecla
                    salvar_controles(game)  # Persiste no JSON
                    game.som_clique.play()  # Toca som de confirmação
                game.acao_bindando = None  # Sai do modo de captura
            elif event.key == pygame.K_ESCAPE:  # Se não estava capturando, ESC volta para opções
                game.som_clique.play()  # Toca som
                game.estado = "opções"  # Volta para tela de opções

        elif event.type == pygame.MOUSEBUTTONDOWN:  # Botão do mouse pressionado
            if game.acao_bindando is not None:  # Se está capturando novo bind
                # Botão esquerdo (1) serve para clicar na UI sem bindar por acidente
                if event.button != 1:  # Aceita outros botões do mouse (direito, scroll, laterais)
                    game.binds[game.acao_bindando] = ("mouse", event.button)  # Salva novo botão de mouse
                    salvar_controles(game)  # Persiste no JSON
                    game.som_clique.play()  # Toca som de confirmação
                    game.acao_bindando = None  # Sai do modo de captura
            elif event.button == 1:  # Clique normal com botão esquerdo na tela
                clicou_em_algum = False  # Controla se clicou em algum botão "Escolher"
                for chave, rect_btn in botoes_escolher.items():  # Verifica cada botão
                    if rect_btn.collidepoint(event.pos):  # Se clicou em um deles
                        game.acao_bindando = chave  # Entra em modo de captura para essa ação
                        game.som_clique.play()  # Toca som
                        clicou_em_algum = True  # Marca que acertou botão
                        break  # Para busca
                if not clicou_em_algum:  # Se clicou fora dos botões
                    game.acao_bindando = None  # Cancela modo de captura

    pygame.display.flip()  # Atualiza tela

def tela_idioma(game):  # Renderiza e controla a tela de seleção de idioma (Português / Inglês)
    _garantir_idioma(game)  # Garante idioma inicializado
    mouse_pos = pygame.mouse.get_pos()  # Posição atual do mouse
    game.screen.fill((0, 0, 0))  # Preenche fundo com preto

    font_titulo = pygame.font.SysFont("arial", 30)  # Fonte do título
    titulo = font_titulo.render(tr(game, "idioma_titulo"), True, (255, 255, 255))  # Renderiza título da tela
    game.screen.blit(titulo, (SCREEN_WIDTH // 2 - titulo.get_width() // 2, 100))  # Centraliza título

    opcoes_idioma = [  # Lista de idiomas disponíveis: (código, rótulo)
        ("pt", "Português"),
        ("en", "English"),
    ]

    botoes_idioma = {}  # Guarda retângulos clicáveis de cada idioma
    for i, (codigo, nome_idioma) in enumerate(opcoes_idioma):  # Percorre os dois idiomas
        y = 180 + i * 65  # Posição vertical de cada opção
        ativo = (game.idioma == codigo)  # Verifica se este idioma é o ativo no momento
        rotulo = f"> {nome_idioma} <" if ativo else nome_idioma  # Destaca idioma selecionado com setas
        cor_texto = (255, 230, 120) if ativo else (255, 255, 255)  # Dourado para ativo, branco para inativo

        surf_idioma = font_titulo.render(rotulo, True, cor_texto)  # Renderiza texto do botão
        rect_idioma = surf_idioma.get_rect(center=(SCREEN_WIDTH // 2, y))  # Centraliza retângulo na tela
        rect_idioma.inflate_ip(30, 12)  # Expande área clicável
        botoes_idioma[codigo] = rect_idioma  # Armazena retângulo do botão

        if rect_idioma.collidepoint(mouse_pos) or ativo:  # Desenha borda no hover ou no idioma ativo
            cor_borda = (255, 230, 120) if ativo else (220, 220, 220)  # Cor da borda
            pygame.draw.rect(game.screen, cor_borda, rect_idioma, 2)  # Desenha contorno

        game.screen.blit(surf_idioma, surf_idioma.get_rect(center=rect_idioma.center))  # Desenha texto centralizado

    dica = game.font.render(tr(game, "dica_idioma"), True, (185, 185, 185))  # Texto de ajuda na base
    game.screen.blit(dica, (SCREEN_WIDTH // 2 - dica.get_width() // 2, 330))  # Centraliza dica

    for event in pygame.event.get():  # Processa eventos
        if event.type == pygame.QUIT:  # Fechar janela
            game.running = False  # Encerra jogo
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:  # ESC volta para opções
            game.som_clique.play()  # Toca som
            game.estado = "opções"  # Retorna para tela de opções
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Clique esquerdo no idioma
            for codigo, rect_idioma in botoes_idioma.items():  # Verifica qual idioma foi clicado
                if rect_idioma.collidepoint(event.pos):  # Se clicou no botão
                    game.idioma = codigo  # Altera idioma do jogo ("pt" ou "en")
                    salvar_idioma(game)  # Salva escolha em save/idioma.json
                    game.som_clique.play()  # Toca som de clique
                    break  # Sai do loop

    pygame.display.flip()  # Atualiza tela

# para tela de game over com opções de continuar ou voltar ao menu
def tela_game_over(game):  # Renderiza e controla a tela de Game Over
    game.screen.fill((0, 0, 0))  # Fundo preto
    font_titulo = pygame.font.SysFont("palatinolinotype", 30)  # Fonte do título
    t1 = font_titulo.render("Fim de Jogo", True, (255, 255, 255))  # Texto principal "Game Over"
    t2 = game.font.render("ENTER: Tentar de novo   |   ESC: Menu", True, (200, 200, 200))  # Instruções de teclas
    game.screen.blit(t1, (SCREEN_WIDTH // 2 - t1.get_width() // 2, 250))  # Centraliza "Game Over"
    game.screen.blit(t2, (SCREEN_WIDTH // 2 - t2.get_width() // 2, 310))  # Centraliza instruções

    for event in pygame.event.get():  # Processa eventos
        if event.type == pygame.QUIT:  # Fechar janela
            game.running = False  # Encerra jogo
        elif event.type == pygame.KEYDOWN:  # Tecla pressionada
            if event.key == pygame.K_RETURN:  # ENTER reinicia a fase atual (mantém o progresso de fases)
                game.reiniciar_partida()  # Recomeça na fase onde morreu
            elif event.key == pygame.K_ESCAPE:  # ESC volta ao menu
                game.estado = "menu"  # Muda estado para menu

    pygame.display.flip()  # Atualiza tela
    game.clock.tick(FPS)  # Limita taxa de atualização aos FPS configurados

def tela_vitoria(game):  # Renderiza e controla a tela de vitória
    game.screen.fill((0, 0, 0))  # Fundo preto
    font_titulo = pygame.font.SysFont("arial", 30)  # Fonte do título
    t1 = font_titulo.render(tr(game, "vitoria"), True, (255, 255, 255))  # Texto principal "Vitória"
    t2 = game.font.render(tr(game, "dica_vitoria"), True, (200, 200, 200))  # Instruções de teclas
    game.screen.blit(t1, (SCREEN_WIDTH // 2 - t1.get_width() // 2, 250))  # Centraliza "Vitória"
    game.screen.blit(t2, (SCREEN_WIDTH // 2 - t2.get_width() // 2, 310))  # Centraliza instruções

    for event in pygame.event.get():  # Processa eventos
        if event.type == pygame.QUIT:  # Fechar janela
            game.running = False  # Encerra jogo
        elif event.type == pygame.KEYDOWN:  # Tecla pressionada
            if event.key == pygame.K_RETURN:  # ENTER reinicia o jogo do início
                game.reiniciar_partida(fase=1)  # Começa na fase inicial
            elif event.key == pygame.K_ESCAPE:  # ESC volta ao menu
                game.estado = "menu"  # Muda estado para menu

    pygame.display.flip()  # Atualiza tela
    game.clock.tick(FPS)  # Limita taxa de atualização aos FPS configurados