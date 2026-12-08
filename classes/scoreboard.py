import pygame
from constants import WORLD_LIGHT, WORLD_SHADOW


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

    def draw(self, screen, font, vidas, mundo, collectibles=()):   # mostra corações + coletáveis
        self.desenhar_vidas(screen, vidas, mundo)   # corações no canto superior direito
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
                texto = f"{name}: {amount}"
            text = font.render(texto, True, cor)
            screen.blit(text, (10, y))
            y += 26