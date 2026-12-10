# One Vessel

Projeto de Introdução à Programação, CIn/UFPE, Grupo 5.

## Quem fez o jogo

* Luiz Henrique, `<lhso2>`
* Lucas Monteraso, `<lma11>`
* Lucas Aguiar, `<lals>`
* Luís Felipe, `<lfbps>`
* Kaike Silva, `<ksa2>`
* Juan Henrique, `<jhs>`
* Tiago Cardoso, `<tac3>`

---

## Sobre o jogo

One Vessel é um jogo de plataforma 2D feito em Python com Pygame. Você controla um personagem que carrega dois mundos no mesmo corpo: o Mundo da Luz e o Mundo da Sombra. Dois irmãos foram amaldiçoados por uma bruxa e passaram a dividir um só corpo, e com ele os poderes da luz e da escuridão.

A ideia principal é trocar de mundo com a barra de espaço, em tempo real. Plataformas, espinhos, inimigos e cristais existem em apenas um dos mundos. O que você pisa na Luz some na Sombra, e o contrário também. Só tem um cuidado: se você trocar de mundo quando uma plataforma do outro lado estaria bem em cima de você, perde uma vida.

Em cada uma das três fases (Floresta dos Elfos, Caverna dos Anões e Masmorra) é preciso recolher todos os cristais para acender o portal de saída. No caminho tem rios, fossos de cristais e guardas que patrulham. Quanto mais rápido você terminar, melhor.

---

## Itens do jogo

Os itens ficam espalhados pelas fases. Dois deles são obrigatórios e três ajudam a sobreviver.

**Cristal de Luz e Cristal da Sombra** (`LightCrystal` e `DarkCrystal`)
Precisam ser coletados para liberar o portal. O cristal de Luz só aparece e só pode ser pego no Mundo da Luz, e o da Sombra só no Mundo da Sombra. Por isso, quase sempre dá para ver um cristal e não conseguir pegar sem trocar de mundo antes.

**Pó de Penumbra** (`PenumbraDust`)
Durante 10 segundos você enxerga o contorno de tudo o que existe no outro mundo: plataformas, espinhos, inimigos e itens. Ajuda a planejar a troca sem ficar preso dentro de um bloco.

**Escudo** (`Shield`)
Deixa o jogador invulnerável por 3 segundos, o suficiente para cruzar um corredor com guardas ou uma sequência de espinhos.

**Vida Extra** (`ExtraLife`)
Devolve um coração perdido. O máximo continua sendo 3.

O placar, no canto da tela, mostra quantos itens de cada tipo já foram coletados. Para os cristais ele mostra a fração coletados/total da fase.

---

## Capturas de tela

<div align="center">
  <img width="1280" height="720" alt="Menu principal" src="docs/prints/menu.png" />
  <p>Menu principal, com Novo Jogo, Continuar e Opções</p>
</div>

<div align="center">
  <img width="1280" height="720" alt="Tela de história" src="docs/prints/historia.png" />
  <p>Tela de história antes das fases</p>
</div>

<div align="center">
  <img width="1280" height="720" alt="Tela de controles" src="docs/prints/controles.png" />
  <p>Tela de controles, onde dá para trocar as teclas ou usar os botões do mouse</p>
</div>

### Fase 1 — Floresta dos Elfos

<table>
  <tr>
    <td align="center">
      <img src="docs/prints/fase1_luz.png" alt="Fase 1 - Mundo da Luz" width="600" />
      <br />
      <sub>Mundo da Luz</sub>
    </td>
    <td align="center">
      <img src="docs/prints/fase1_sombra.png" alt="Fase 1 - Mundo da Sombra" width="600" />
      <br />
      <sub>Mundo da Sombra</sub>
    </td>
  </tr>
</table>

### Fase 2 — Caverna dos Anões

<table>
  <tr>
    <td align="center">
      <img src="docs/prints/fase2_luz.png" alt="Fase 2 - Mundo da Luz" width="600" />
      <br />
      <sub>Mundo da Luz</sub>
    </td>
    <td align="center">
      <img src="docs/prints/fase2_sombra.png" alt="Fase 2 - Mundo da Sombra" width="600" />
      <br />
      <sub>Mundo da Sombra (com Pó de Penumbra ativo)</sub>
    </td>
  </tr>
</table>

### Fase 3 — Masmorra

<table>
  <tr>
    <td align="center">
      <img src="docs/prints/fase3_luz.png" alt="Fase 3 - Mundo da Luz" width="600" />
      <br />
      <sub>Mundo da Luz</sub>
    </td>
    <td align="center">
      <img src="docs/prints/fase3_sombra.png" alt="Fase 3 - Mundo da Sombra" width="600" />
      <br />
      <sub>Mundo da Sombra</sub>
    </td>
  </tr>
</table>

### Imagens e sons (`assets/`)

```text
assets/
├── images/
│   ├── menu.png, opções.png, controle.png, som.png   # fundos das telas de menu
│   ├── player/                                       # sprites do jogador
│   ├── hud/                                          # corações da vida
│   └── ...                                           # inimigos, itens, fundos e tiles das fases
└── sounds/
    └── click.wav                                     # som de clique dos menus
```

### Objetos do jogo (`classes/`)

```text
classes/
├── camera.py        # câmera que acompanha o jogador pela fase de 3000 px
├── collectible.py   # LightCrystal, DarkCrystal, PenumbraDust, Shield e ExtraLife
├── enemy.py         # guardas que patrulham entre dois limites
├── game_object.py   # Platform: neutra (world=None) ou só da Luz ou da Sombra
├── hazard.py        # Hazard (espinhos), River (rio) e SpikePit (fosso de cristais)
├── player.py        # movimento, gravidade, pulo, dano, vidas e respawn
├── portal.py        # portal de saída, que só abre com todos os cristais
├── scoreboard.py    # placar dos itens e os corações de vida
└── sprite_sheet.py  # animação do jogador nos dois mundos
```

### Fases (`levels/`)

```text
levels/
├── data.py        # get_level_1(), get_level_2() e get_level_3(): plataformas, itens e inimigos
├── level.py       # classe Level: carrega uma fase, escolhe o visual e refaz os itens
└── level_art.py   # desenho dos fundos, tiles e contornos da penumbra
```

### Telas, áudio, save e configurações (raiz do projeto, `interface/` e `audio/`)

```text
├── main.py               # ponto de entrada: cria o Game e roda
├── game.py               # classe Game: loop principal e estados do jogo
├── constants.py          # tamanhos, cores, física e duração dos efeitos
├── interface/
│   ├── menu.py           # menu, opções, som, controles e game over
│   ├── telas.py          # tela de vitória
│   ├── story.py          # telas de história
│   ├── idiomas.py        # textos em português e inglês
│   ├── fontes.py         # fontes usadas nas telas de história
│   └── save_manager.py   # salvar e carregar o progresso
├── audio/
│   └── audio_manager.py  # sons e música
└── save/
    └── controles.json    # teclas escolhidas pelo jogador (criado pelo jogo)
```

---

## Ferramentas que usamos

**Python 3.** É a linguagem da disciplina, fácil de ler, e isso ajudou muito num grupo grande mexendo no mesmo código.

**Pygame.** Cuida da janela, do desenho, do teclado e do mouse, do áudio e dos 60 quadros por segundo. Duas coisas dele foram importantes para a gente:
* A fase inteira (3000 x 720) é desenhada numa superfície só, e a câmera recorta o pedaço que aparece na tela. É assim que a tela rola.
* `pygame.Rect` é a base de todas as colisões: jogador, plataformas, itens, portal e botões dos menus.

**JSON.** Guarda as teclas escolhidas, o idioma e o progresso do jogador, num formato que dá para ler abrindo o arquivo.

**os.** Monta caminhos de arquivo que funcionam em qualquer sistema, confere se existe save e cria pastas quando faltam.

**math e random.** Usados nas animações do menu: o brilho dos botões pulsa com `math.sin`, e as faíscas ao passar o mouse usam `random` para sortear posição e velocidade.

**Git e GitHub.** Uma branch para cada pessoa, pull requests com revisão e merges frequentes.

---

## Divisão do trabalho

| Integrante | Área | O que fez |
| :--- | :--- | :--- |
| Luiz Henrique | Núcleo e integração | O loop principal e os estados do `Game`, a troca de mundo e a integração de todos os módulos. |
| Lucas Monteraso | Jogador | Física, gravidade, pulo com altura variável, colisão com plataformas e vidas. |
| Luís Felipe | Coletáveis e placar | Os cristais, o pó de penumbra, o escudo e a vida extra, a detecção de coleta e o placar. |
| Lucas Aguiar | Fases | A classe `Level`, o `levels/data.py`, as plataformas e o desenho dos mapas. |
| Kaike | Inimigos e obstáculos | A patrulha dos guardas, os espinhos, rios e fossos, e o que aparece em cada mundo. |
| Juan Henrique dos Santos | Menus e história | Menu, opções, controles que podem ser trocados, save em JSON e as telas de história. |
| Tiago Cardoso | Sprites, áudio e efeitos | Animação do personagem, artes, sons e música. |

Além do código, cada um escreveu a sua parte deste README e montou o seu slide.

Para a integração, combinamos os nomes das funções entre os módulos antes de começar (por exemplo, `player.update(...)`). Cada branch passava por revisão de outra pessoa antes de ir para a main.

---

## Conceitos da disciplina que usamos

**Classes e objetos.** O jogo inteiro é feito de classes: `Game`, `Player`, `Level`, `Camera`, `Scoreboard`, `Platform`, `Enemy` e `Portal`. Cada fase cria dezenas de objetos dessas classes.

**Herança.** Os cinco coletáveis herdam de `Collectible` e só mudam o que é diferente: nome, cor, mundo e se é obrigatório. O mesmo vale para `River` e `SpikePit`, que herdam de `Hazard`.

**Polimorfismo.** O `game.py` chama `draw()`, `hits()` e `visible_in()` sem se preocupar com o tipo do objeto. Cada classe responde do seu jeito.

**Listas.** Plataformas, inimigos e itens de cada fase são listas. As partículas do menu também.

**Tuplas.** Coordenadas como `player_spawn` e os controles, como `("key", pygame.K_a)`.

**Dicionários.** Guardam os controles (`binds`), o tempo restante dos efeitos (`efeitos`), o tema visual de cada fase e os dados que `get_level_1()`, `get_level_2()` e `get_level_3()` devolvem.

**Estados.** O atributo `estado` do `Game` diz em que tela estamos (menu, jogo, opções, game over, vitória) e decide o que roda a cada quadro. A troca entre Luz e Sombra funciona de forma parecida.

**Tratamento de erros.** Se uma imagem não carrega, o jogo desenha um retângulo no lugar em vez de quebrar.

**Arquivos.** Leitura e escrita de JSON para salvar controles, idioma e progresso.

---

## Erros, desafios e o que aprendemos

### O maior erro

Integrar tarde demais. Cada um trabalhou na sua parte e, quando juntamos, todo mundo esbarrava no `game.py` e no `constants.py`, o que gerou vários conflitos de merge.

O que fez diferença depois: merges menores e mais frequentes, e cada pessoa passou a colocar as suas constantes em um bloco separado, com um comentário no topo.

### O maior desafio

A física com dois mundos. As plataformas existem em um mundo só, então o que acontece se o jogador troca de mundo no meio de uma delas?

Resolvemos checando antes de trocar. Se o jogador ficaria preso dentro de um bloco, a troca não acontece e ele perde uma vida (`preso_no_mundo`).

### O que aprendemos

* Combinar os nomes das funções entre os módulos antes de começar evitou muito retrabalho.
* Revisar pull requests de outras pessoas fez todo mundo entender mais do que só a própria parte.
* Aprendemos Git e Pygame na prática, errando e corrigindo.
* Separar a lógica (jogador, dados das fases) do visual (`level_art.py`) deixou a gente mudar a aparência de cada fase sem mexer nas colisões.

---

## Como rodar

Você precisa do Python 3.10 ou mais novo.

**1. Baixe o projeto**

```text
git clone https://github.com/raiugA74/PROJETO_IP-GRUPO-5.git
cd PROJETO_IP-GRUPO-5
```

**2. Crie um ambiente virtual** (opcional, mas ajuda a manter tudo separado)

Windows:
```text
python -m venv .venv
```

Linux ou macOS:
```text
python3 -m venv .venv
```

**3. Ative o ambiente virtual**

Windows (PowerShell):
```text
.venv\Scripts\Activate.ps1
```

Windows (Prompt de Comando):
```text
.venv\Scripts\activate.bat
```

Linux ou macOS:
```text
source .venv/bin/activate
```

**4. Instale as dependências**

```text
pip install -r requirements.txt
```

**5. Rode o jogo**

```text
python main.py
```

### Controles

Dá para trocar tudo em Opções, na tela de controles.

| Ação | Tecla padrão |
| :--- | :--- |
| Andar para a esquerda | `A` |
| Andar para a direita | `D` |
| Pular | `W` |
| Trocar de mundo (Luz e Sombra) | `Espaço` |
| Pausar e abrir as opções | `Esc` |