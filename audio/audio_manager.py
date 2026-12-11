# sons do jogo - Thiago
import pygame

PASTA_SONS = "assets/sounds/"

# nome do som : arquivo dentro de assets/sounds
# pra colocar um som novo é só botar o arquivo na pasta e adicionar aqui
SONS = {
    "coletar": "coletar.wav",
    "pulo": "pulo.wav",
    "morte": "morte.wav",
}
# volume de cada som em relação ao volume geral (quem não está aqui usa 1.0)
FORCA_SONS = {
    "coletar": 0.10,   # o arquivo é bem forte, então fica bem baixo
    "pulo": 0.4,       # toca toda hora, então fica baixinho
    "morte": 0.6,
}

PASTA_MUSICAS = "assets/music/"

# número da fase : (música de fundo, volume dela). Toca em loop. Fase sem música aqui fica em silêncio.
MUSICAS = {
    1: ("fase1.wav", 0.3),
    2: ("fase2.wav", 0.3),   # som ambiente da caverna (mesmo volume da fase 1)
    3: ("fase3.wav", 0.3),   # som ambiente da masmorra (mesmo volume da fase 1)
}
VOLUME_MUSICA = 1.0  # a música fica bem mais baixa que os efeitos


class AudioManager:
    def __init__(self, volume=0.5):
        self.sons = {}
        self.ligado = True
        self.volume = volume       # volume geral (o jogo atualiza junto com a música: barra de volume e mudo)
        self.musica_atual = None   # arquivo que está tocando agora
        try:
            pygame.mixer.init()
        except pygame.error:
            print("Sem placa de som: o jogo vai rodar sem áudio.")  # o jogo continua mesmo sem som
            self.ligado = False
        self.canais = {}
        if self.ligado:
            # cada som tem um canal só dele: tocar de novo substitui o anterior em vez de empilhar
            # (sons empilhados somam volume e o áudio estoura/distorce)
            pygame.mixer.set_reserved(len(SONS))
            for i, nome in enumerate(SONS):
                self.sons[nome] = self.carregar_som(PASTA_SONS + SONS[nome], volume)
                self.canais[nome] = pygame.mixer.Channel(i)

    def carregar_som(self, caminho, volume):
        try:
            som = pygame.mixer.Sound(caminho)
            som.set_volume(volume)
            return som
        except (pygame.error, FileNotFoundError):
            print("Som não encontrado:", caminho)
            return None

    def play(self, nome):
        # ex: audio.play("coletar")
        if nome in self.sons and self.sons[nome] is not None:
            self.sons[nome].set_volume(self.volume * FORCA_SONS.get(nome, 1.0))
            self.canais[nome].play(self.sons[nome])

    def tocar_musica(self, fase, volume):
        # pode ser chamado todo quadro: só troca a música quando a fase muda
        if not self.ligado:
            return
        self.volume = volume   # os efeitos seguem o mesmo volume (e o mudo)
        arquivo, volume_fase = MUSICAS.get(fase, (None, 0.0))
        if arquivo != self.musica_atual:
            self.musica_atual = arquivo
            pygame.mixer.music.stop()
            if arquivo is not None:
                try:
                    pygame.mixer.music.load(PASTA_MUSICAS + arquivo)
                    pygame.mixer.music.play(-1)   # -1 = repete para sempre
                except (pygame.error, FileNotFoundError):
                    print("Música não encontrada:", PASTA_MUSICAS + arquivo)
        pygame.mixer.music.set_volume(volume * VOLUME_MUSICA * volume_fase)
