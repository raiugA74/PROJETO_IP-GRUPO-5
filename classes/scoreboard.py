import pygame
from constants import WORLD_LIGHT, WORLD_SHADOW, FPS, PENUMBRA_DUST_COLOR, SHIELD_COLOR
from levels.level_art import COLETAVEIS   # imagem de cada coletável (a mesma usada na fase)

TAMANHO_ICONE = 22   # altura do ícone ao lado do texto do placar


class Scoreboard:
    """Conta os itens coletados e mostra as vidas em corações (um sprite por mundo)."""

    CRISTAIS = ("cristal de luz", "cristal da sombra")  # os que precisam ser coletados (contador x/total)

    def __init__(self, vidas_max=3):
        self.counts = {"cristal de luz": 0, "cristal da sombra": 0, "pó de penumbra": 0,
                       "vida max": 0, "escudo": 0}  # dicionario dos coletaveis
        self.vidas_max = vidas_max  # quantos corações aparecem no total
        self.coracoes = {  # para cada mundo: (coração cheio, coração vazio)
            WORLD_LIGHT: self._carregar_coracao("assets/images/hud/coracao_luz.png"),
            WORLD_SHADOW: self._carregar_coracao("assets/images/hud/coracao_sombra.png"),
        }
        self.icones = {name: self._carregar_icone(name) for name in self.counts}   # ícone de cada linha

    def _carregar_icone(self, nome):   # imagem do coletável pelo nome dele, diminuída para caber na linha
        arquivo = COLETAVEIS.get(nome, (None,) * 4)[3]
        if arquivo is None:
            return None                       # coletável sem imagem: a linha fica só com o texto
        try:
            img = pygame.image.load("assets/images/" + arquivo).convert_alpha()
        except (pygame.error, FileNotFoundError):
            print("Imagem não encontrada:", "assets/images/" + arquivo)
            return None
        largura = round(img.get_width() * TAMANHO_ICONE / img.get_height())
        return pygame.transform.smoothscale(img, (largura, TAMANHO_ICONE))

    def _carregar_coracao(self, caminho):   # carrega o sprite e cria a versão escura (vida perdida)
        img = pygame.image.load(caminho).convert_alpha()
        cheio = pygame.transform.scale(img, (32, 32))   # 16x16 -> 32x32 (exatamente o dobro)
        vazio = cheio.copy()
        vazio.fill((60, 60, 60, 255), special_flags=pygame.BLEND_RGB_MULT)   # escurece a cópia
        return cheio, vazio

    def add(self, type_name):   # soma 1 ao tipo de coletavel pego
        self.counts[type_name] += 1

    def reset(self):   # zera a contagem de todos os tipos
        for name in self.counts:
            self.counts[name] = 0

    def desenhar_vidas(self, tela, vidas, mundo, y=10, espaco=8, margem=10):   # fileira de corações no canto direito
        cheio, vazio = self.coracoes[mundo]   # escolhe o sprite conforme o mundo
        largura = cheio.get_width()
        total = self.vidas_max * largura + (self.vidas_max - 1) * espaco   # largura da fileira inteira
        x = tela.get_width() - total - margem   # encosta a fileira na borda direita
        for i in range(self.vidas_max):
            img = cheio if i < vidas else vazio   # vida que ainda tem = cheio, perdida = escuro
            tela.blit(img, (x + i * (largura + espaco), y))

    def desenhar_efeitos(self, tela, font, efeitos, y=80, margem=20):   # timers dos coletaveis abaixo do cronômetro
        for nome, rotulo, cor in (("penumbra", "Penumbra", PENUMBRA_DUST_COLOR),
                                  ("escudo", "Escudo", SHIELD_COLOR)):
            restante = efeitos.get(nome, 0)   # em quadros p segundo
            if restante <= 0:
                continue                      # efeito inativo: não aparece o timer na tela
            texto = f"{rotulo}: {(restante + FPS - 1) // FPS}s"   # arredonda para cima (teto)
            imagem = font.render(texto, True, cor)
            posicao = imagem.get_rect(topright=(tela.get_width() - margem, y))
            tela.blit(font.render(texto, True, (0, 0, 0)), posicao.move(2, 2))   # sombra
            tela.blit(imagem, posicao)
            y += 30

    def draw(self, screen, font, vidas, mundo, collectibles=(), efeitos=None):   # mostra corações + coletáveis
        self.desenhar_vidas(screen, vidas, mundo)   # corações no canto superior direito
        self.desenhar_efeitos(screen, font, efeitos or {})   # timers dos efeitos ativos
        cor = (255, 255, 255)  # placar sempre branco, nos dois mundos
        y = 10
        for name, amount in self.counts.items():
            if name in self.CRISTAIS:
                restantes = sum(1 for c in collectibles if c.type_name == name)
                total = amount + restantes           # já coletados + os que faltam
                if total == 0:
                    continue                         # a fase não tem esse cristal: não mostra
                texto = f"{name}: {amount}/{total}"
            else:
                rotulo = "vida extra" if name == "vida max" else name   # muda só o que aparece na tela
                texto = f"{rotulo}: {amount}"
            text = font.render(texto, True, cor)
            icone = self.icones.get(name)
            if icone is not None:   # ícone centralizado no espaço à esquerda, na altura do texto
                screen.blit(icone, (10 + (TAMANHO_ICONE - icone.get_width()) // 2,
                                    y + (text.get_height() - icone.get_height()) // 2))
            screen.blit(text, (10 + TAMANHO_ICONE + 6, y))
            y += 26