import json
import os

CAMINHO_IDIOMA = os.path.join("save", "idioma.json")  # Caminho do arquivo onde o idioma é salvo

TEXTOS = {  # Dicionário de traduções do jogo (Português e Inglês)
    "pt": {
        "opcoes_titulo": "Opções do Jogo",
        "som": "som",
        "controle": "controle",
        "idioma": "idioma",
        "menu": "menu",
        "reiniciar": "reiniciar",
        "som_titulo": "Som",
        "mudo_on": "Mudo: ON",
        "mudo_off": "Mudo: OFF",
        "dica_som": "ESC: sair",
        "controle_titulo": "Controle",
        "acao_tras": "Andar para trás",
        "acao_frente": "Andar para frente",
        "acao_pular": "Pular",
        "acao_tema": "Alternar tema (Claro/Escuro)",
        "aguardando_bind": "Aperte uma tecla ou botão do mouse...",
        "escolher": "Escolher",
        "dica_controle": "Clique em 'Escolher' e aperte a tecla ou botão lateral   |   ESC: voltar",
        "mouse_esq": "MOUSE ESQ",
        "scroll": "SCROLL",
        "mouse_dir": "MOUSE DIR",
        "mouse_lat1": "MOUSE LATERAL 1 (BTN 4)",
        "mouse_lat2": "MOUSE LATERAL 2 (BTN 5)",
        "mouse_btn": "MOUSE BTN",
        "idioma_titulo": "Idioma",
        "dica_idioma": "Clique para escolher o idioma   |   ESC: voltar",
        "game_over": "Game Over",
        "dica_game_over": "ENTER: tentar de novo   |   ESC: menu",
        "vidas": "Vidas",
        "tempo": "Tempo",
        "historia_titulo": "História",
        "pular_historia": "Pular >>",
        "dica_historia": "Clique ou ENTER: próximo trecho   |   Pular >>: ir direto",
    },
    "en": {
        "opcoes_titulo": "Game Options",
        "som": "sound",
        "controle": "controls",
        "idioma": "language",
        "menu": "menu",
        "reiniciar": "restart",
        "som_titulo": "Sound",
        "mudo_on": "Mute: ON",
        "mudo_off": "Mute: OFF",
        "dica_som": "ESC: exit",
        "controle_titulo": "Controls",
        "acao_tras": "Move left",
        "acao_frente": "Move right",
        "acao_pular": "Jump",
        "acao_tema": "Switch theme (Light/Dark)",
        "aguardando_bind": "Press a key or mouse button...",
        "escolher": "Choose",
        "dica_controle": "Click 'Choose' and press a key or side button   |   ESC: back",
        "mouse_esq": "LEFT CLICK",
        "scroll": "SCROLL",
        "mouse_dir": "RIGHT CLICK",
        "mouse_lat1": "SIDE MOUSE 1 (BTN 4)",
        "mouse_lat2": "SIDE MOUSE 2 (BTN 5)",
        "mouse_btn": "MOUSE BTN",
        "idioma_titulo": "Language",
        "dica_idioma": "Click to choose the language   |   ESC: back",
        "game_over": "Game Over",
        "dica_game_over": "ENTER: try again   |   ESC: menu",
        "vidas": "Lives",
        "tempo": "Time",
        "historia_titulo": "History",
        "pular_historia": "Skip >>",
        "dica_historia": "Click or ENTER: next passage   |   Skip >>: go directly",
    },
}

def salvar_idioma(game):  # Salva o idioma selecionado em JSON
    os.makedirs(os.path.dirname(CAMINHO_IDIOMA), exist_ok=True)  # Cria pasta "save" se não existir
    with open(CAMINHO_IDIOMA, "w", encoding="utf-8") as f:  # Abre arquivo para escrita
        json.dump({"idioma": game.idioma}, f, indent=2)  # Grava idioma atual

def carregar_idioma(game):  # Carrega o idioma salvo do arquivo JSON
    if not os.path.exists(CAMINHO_IDIOMA):  # Se não houver arquivo salvo
        return  # Mantém idioma padrão
    try:  # Protege contra erro de leitura
        with open(CAMINHO_IDIOMA, "r", encoding="utf-8") as f:  # Abre arquivo para leitura
            dados = json.load(f)  # Lê JSON
        if dados.get("idioma") in TEXTOS:  # Verifica se o idioma salvo é válido ("pt" ou "en")
            game.idioma = dados["idioma"]  # Aplica idioma salvo
    except (OSError, ValueError, TypeError):  # Ignora arquivo inválido
        pass  # Mantém idioma atual

def _garantir_idioma(game):  # Garante que o atributo idioma exista no objeto game
    if not hasattr(game, "idioma"):  # Se ainda não foi inicializado
        game.idioma = "pt"  # Define português como padrão
        carregar_idioma(game)  # Tenta carregar preferência salva

def tr(game, chave):  # Retorna o texto traduzido conforme o idioma atual do jogo
    _garantir_idioma(game)  # Garante que game.idioma exista
    return TEXTOS.get(game.idioma, TEXTOS["pt"]).get(chave, chave)  # Busca tradução da chave