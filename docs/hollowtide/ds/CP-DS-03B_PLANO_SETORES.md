# CP-DS-03B — Plano de setores: Dawnmere Village e Route 1 (24/11/2026)

Primeira localidade original, depois da prova do CP-DS-03A. Este documento define **a função de cada setor antes
de construir** (pedido do diretor). Referência autoral prioritária: os mapas do GBA 23ap, Dawnmere = `LittlerootTown`
(34×29) e Route 1 = `Route101` (40×53, alongada de norte a sul). Referências de composição do DS: Route 30 (casas,
árvores, mato alto em ilhas), Route 38 (cercas e pastos), Route 47 (desníveis). Nenhum mapa existente é copiado.

## 1. Geografia (do GBA, confirmada pelas decisões do diretor)

```
             [ Route 1 — setor N ]   ← entra pelo oeste, vindo de Dawnmere
[Dawnmere] → [ Route 1 — setor C ]   (canal e ponte)
             [ Route 1 — setor S ]
             [ Harvestvale        ]   ← entra pelo norte
```

- Dawnmere tem uma só saída, a leste. No GBA ela é a placa "East exit: Route 1". No DS ela volta a ser **leste**:
  as adaptações para "oeste", feitas no protótipo, deixam de valer quando este mapa entrar.
- A Route 1 corre **norte → sul** em três setores de 32×32 (um bloco cada), como pede a decisão do diretor e como
  é o `Route101` do GBA. Fala do Prof. Alex no GBA: "Follow Route 1 east, then head south across the river."
- Harvestvale fica ao sul da Route 1. A Route 2 sai do sudeste de Harvestvale (decisão do diretor); fica para a
  etapa seguinte.

## 2. Setores e função

| Setor | Função na jogabilidade | Composição (do `Route101` do GBA, adaptada ao DS) | Eventos de Lunia já existentes |
|---|---|---|---|
| **Dawnmere** (1 bloco) | vila inicial: casa, laboratório, vizinhos; ensina a andar e a ler placas; saída única a leste, travada sem Pokémon | laboratório do Prof. Alex ao norte, num pátio cercado com canteiros; lago cercado ao nordeste; casa do jogador e a dos vizinhos no centro; caminhos de terra em grade; laguinho a oeste; floresta na borda sul; flores nos cantos das casas | mãe, Prof. Alex, guia, vizinha, mirante, 4 placas, trava da saída (todos já portados, CP-DS-01/02) |
| **Route 1 N** | primeiro contato com mato alto e treinadores; espaço aberto e seguro | entrada pelo oeste por um caminho entre flores; casa isolada a oeste com cerca e horta; caminho de terra sinuoso descendo para o sul; lagoa grande a nordeste; ilhas de mato alto a leste; árvores soltas e em pares | andarilho, Kai (visão), Oran (árvore pendente) |
| **Route 1 C** | travessia: o canal cortando a rota de leste a oeste, a ponte como ponto de passagem obrigatório | canal largo de margens de pedra (água animada), ponte de madeira no centro, árvores e postes na margem norte; um degrau de altura (a ponte acima da água) | Min (visão) perto da ponte; placa "Route 1 / South: Harvestvale" |
| **Route 1 S** | chegada ao campo agrícola: prenuncia Harvestvale (irrigação, plantações) | lagoa a sudoeste com saída de água; plantação cercada a sudeste (horta, espantalho); mato alto entre as duas; caminho de pedra na saída sul; desnível suave com rampa | placa "Route 1 / South: Harvestvale"; Potion |

Para cada setor, antes de gerar: grade de colisão (bloqueado, mato alto, água, livre), alturas, materiais e objetos,
conferidos nas divisas (as colunas abertas e a altura têm de ser iguais nos dois lados).

## 3. O que o gerador precisa ganhar (a partir de `mapa_teste.py`)

| Recurso | Para quê | Como |
|---|---|---|
| desenho por grade de texto | um setor = uma grade 32×32 legível no repositório, revisável pelo diretor | letras por tipo de tile (grama, caminho, mato alto, água, flor, árvore, cerca, penhasco, rampa) e um mapa de alturas |
| água (lagoa, canal) | Route 1 C e S, lagos de Dawnmere | materiais `pond_on`/`pond_edge`/`pond_line` e `sea_*` da área 2, com borda; colisão de água (comportamento de surf) |
| penhasco com borda e cantos | desníveis como os do HGSS (Route 47) | peças do `wall01_*`/`cliff01` do HGSS, copiadas do bloco doador e posicionadas, em vez de faces retas |
| variação de árvore | florestas sem repetição | os vários quads de árvore do HGSS (`tree01`, `_re`, `_un`) em carimbos 2×2 e 4×2 alternados |
| cercas, flores, horta | Dawnmere e Route 1 S | `fence_a/b`, `flower01-03`, `grass02`; casas e postes pela lista de construções da área (a/0/4/3) |
| header e célula próprios | sair da célula da Route 39 do teste | células livres da matriz 0 (linhas 13-16, abaixo de Dawnmere/Route 29, hoje vazias) + headers de Lunia; os eventos já portados mudam de coordenada |

## 4. Decisões abertas para o diretor

1. **Onde na matriz:** proponho as células livres abaixo do protótipo atual (linhas 13-16 da matriz 0) para os
   4 blocos (Dawnmere + 3 setores). O protótipo do caminho A fica intacto até a troca. A alternativa é substituir
   direto os blocos de New Bark e da Route 29.
2. **Dawnmere entra junto?** Proponho começar pela Route 1 N (setor de grama, sem água) para estabilizar o gerador
   v2. Depois vêm a Route 1 C (água e ponte), a S e Dawnmere.
3. **Saída de Dawnmere:** volta a ser leste, como no GBA, com as placas e falas do GBA sem adaptação.

## 5. Rascunho do setor N (24/11) — funciona no jogo; qualidade visual ainda básica

`hollowtide_ds/provas/cp03b/rota1_n.txt` (grade) → `mapa_grade.py` → bloco 11, na célula (22,12): vizinha leste de
Dawnmere, da Route 27, livre no protótipo. Só na build de prova, sem mexer na matriz definitiva. Materiais da área 2,
de 4 blocos doadores (New Bark e Route 29/Cherrygrove). No DeSmuME (`qa_cp03b.py`) passaram:
- entrada pelo oeste (712, 390);
- caminho sinuoso até o fim da área de prova (721, 414);
- colisão contra a lagoa (721, 391), contra uma árvore (712, 408) e contra o fim do caminho.

Capturas: `CP-DS-03B_rota1n.png`, entregue ao diretor.

Melhorado (24/11):
- bordas do caminho com as peças do HGSS (`road01_r`): faixa de 1 tile do lado da grama (u 250 → 6) e cantos externos
  com a outra metade da textura, como na Route 29;
- caminho redesenhado em trechos retos com curvas em L, de 3 tiles de largura. O desenho anterior, em degraus de
  1 tile, gerava dezenas de cantos sobrepostos;
- sentido do v das bordas como na Route 29: caminho ao norte +x, ao sul −x, a leste +z, a oeste −z. Espelhada, a
  textura fazia riscos em diagonal.

- cercas como as de New Bark (`fence_b`: trecho horizontal inclinado, trecho vertical em faixa) e uma horta cercada
  com três tipos de flor (`flower01-03`, alinhamento de UV corrigido como o do HGSS).

Ainda não está no padrão artístico pedido:

- a casa da horta (só entra com interior funcional);
- (resolvido) cantos da lagoa: convexos e côncavos com o perfil da margem girado em volta da quina.

Ao sul da célula de prova aparece o mar do bloco vazio; no definitivo ali fica o setor C.

## 6. Decisões do diretor (24/11) e plano de execução

O diretor deixou as células comigo; a geometria segue o GBA à risca; a saída de Dawnmere é a leste.

**Conversão fiel.** Cada mapa do GBA (`LittlerootTown` 34×29 = Dawnmere, `Route101` 40×53 = Route 1, `OldaleTown`
39×37 = Harvestvale) é convertido tile a tile para a grade do gerador:
- tabela explícita metatile do GBA → letra da grade;
- alturas pelos bits de elevação;
- construções do GBA → modelos de construção da área com a porta no tile do warp;
- NPCs, placas e gatilhos nas posições do `map.json` do GBA.

**Ligações do GBA, que viram divisas naturais no DS:**
- saída leste de Dawnmere (x 33, linhas 21–22) ↔ entrada oeste da Route 1 (linhas 4–5);
- saída sul da Route 1 (colunas 9–10, linha 52) ↔ entrada norte de Harvestvale (colunas 8–11, linha 0).

**Células (decisão minha).** Um só desenho contínuo, recortado em blocos de 32×32, nas linhas 13–16 da matriz 0
(livres, logo abaixo do protótipo):
- Dawnmere a oeste;
- a Route 1 encostada no leste de Dawnmere, deslocada 17 linhas para baixo (a divisa fica nas mesmas linhas do GBA);
- Harvestvale logo abaixo da Route 1, 1 coluna à direita.

Cada célula recebe o header do mapa que ocupa a maior parte dela. O protótipo do caminho A fica intacto até a
troca.

**Etapas:**
1. tabela de metatiles + conversor → desenho global → blocos;
2. Dawnmere na build de prova (visual, colisão, alturas);
3. eventos de Dawnmere nas posições do GBA;
4. Route 1;
5. Harvestvale;
6. troca do protótipo pela versão original na build de conteúdo, com QA completo do Cap. 1.

### Andamento (24/11, à tarde)

Etapa 1 feita e testada no DeSmuME (`provas/cp03c`, `qa_cp03c.py`):
- `gba2grade.py` converte Littleroot → Dawnmere e Route101 → Route 1, com a tabela de metatiles e esta regra de
  fidelidade: sem colisão no GBA, o tile é andável no DS.
- `mapa_global.py` gera a malha do desenho inteiro, reparte por bloco e acrescenta 16 blocos novos (676–691) nas
  células (21,13)–(24,16) da matriz 0. Cada célula recebe o header do mapa que ocupa a maior parte dela
  (Dawnmere 60, Route 1 33, Harvestvale 67).
- Orçamento de vértices: faixas de margem e de borda de caminho juntadas em trechos de até 4 tiles, perfis
  reduzidos e cantos em 1 segmento. O bloco mais pesado tem ~2,3 mil vértices, como os do HGSS.
- No jogo, com o atalho de QA do PC, a Dawnmere convertida aparece com ruas, cercas, canteiros, o pátio elevado do
  laboratório e o lago. A saída leste (x 707) leva à Route 1 (header 33), e a Route 1 aparece com florestas,
  caminhos floridos, lago, canal e ponte. A ponte é atravessável; por enquanto é uma faixa de terra, sem modelo de
  ponte.
- A fresta preta nas divisas de bloco foi fechada nas divisas verticais: o chão avança 1/16 de tile.

Construções (24/11, fim da tarde), testadas no DeSmuME (`qa_cp03c.py`, mesmas 8 paradas, todas ok):
- `gba2grade.py` (tabela `CONSTRUCOES`) põe um modelo do HGSS sobre cada planta do GBA, com a porta no tile do
  warp. A colisão é a união da planta do GBA com a do modelo. O tile da porta vira D (0x69).
- Casa do warp MAYS_HOUSE → `wk_hhouse`. Fica com a porta em (20,16), como no GBA.
- Casa do warp BRENDANS_HOUSE → `wk_h01`. Porta em (2,9), como no GBA.
- As duas casas sem porta do GBA → `yo_h01` e `yo_h02`, com a porta decorativa e bloqueada.
- Laboratório do Prof. Alex → `mst_okl` (o laboratório de Pallet).
  - O `wk_labo` de New Bark tem a porta 2 tiles a oeste do centro e não cabe na planta.
  - O `mst_okl` cabe exatamente nas colunas 10–16 do GBA. Como a porta dele é central, ela fica 1 tile a oeste do warp
    do GBA (14,8 → 13,8), e a escada do pátio vai junto (14,9 → 13,9, agora uma rampa).
  - O modelo e a porta (0x13A, 0x137) entram na lista de construções 0 (a/0/4/3), que é a lista da área 2.
- Casa da horta da Route 1 → `wk_hhouse`, com a porta decorativa no tile do GBA.
  - A casa de Pallet (telhado vermelho, mais parecida) ficou sem textura no jogo: a lista de construções só tem VRAM
    para mais dois modelos.
- A linha escura na divisa horizontal era a altitude da matriz. As células da linha 13 tinham altitude 1–2, restos
  da Route 29, e as de baixo tinham 0. O desenho global agora zera a altitude das células que ocupa.

Eventos de Dawnmere (etapa 3, 24/11), na build de prova (`provas/cp03c`, patches 0922/0923 gerados por
`eventos_gba.py`). Os eventos já portados no CP-DS-01/02 continuam com os mesmos scripts e textos; só mudam para os
tiles do `LittlerootTown` do GBA:
- warps: a casa do jogador (T20R0201) vai para a porta de BRENDANS_HOUSE (2,9), onde o jogo novo do GBA começa. O
  laboratório (T20R0101) vai para a porta do modelo (13,8), e a casa vizinha (T20R0301) para a de MAYS_HOUSE (20,16).
  Os dois warps do HGSS sem par no GBA ficam nas portas decorativas, que são bloqueadas;
- as 4 placas nos tiles do GBA, com o modelo de placa do HGSS (`board_b`). A placa do mirante (`Palm064_RiverLookout`)
  tem só o modelo: o texto dela ainda não foi portado;
- guia, vizinho e mirante nos tiles do GBA;
- trava da saída a leste, numa coluna inteira (x 31, a última da célula de Dawnmere). O passo de volta agora é para
  oeste;
- a placa da Route 1 (script 19, do CP-DS-01) sai de Dawnmere, porque no GBA ela não fica lá. Volta na etapa 4.

`qa_cp03d.py` testa tudo pelo fluxo do jogo, sem atalho. Passou:
- sair da casa pela porta do GBA (676,428);
- ler a placa da casa ("A's House");
- a trava sem Pokémon (fala do GBA e um passo para oeste, 702);
- ler a placa do laboratório;
- entrar no laboratório pela porta nova e receber o inicial do Prof. Alex;
- sair dele em (687,427);
- passar pela saída leste até a Route 1 (header 33), com o inicial seguindo.

Capturas: `CP-DS-03B_eventos_dawnmere.png`.

Notas:
- As colunas 32–35 de Dawnmere caem na célula de header da Route 1: o nome do lugar muda 4 tiles antes da divisa do
  GBA.
- O guia anda (tipo de movimento do HGSS), e o GBA o deixa parado olhando para baixo. Acertar na troca.
- As falas com direções adaptadas ao protótipo ("to the west"…) voltam ao texto do GBA na troca (etapa 6).

Route 1 e Harvestvale (etapas 4 e 5, 24/11), na build de prova (`provas/cp03c`).
- Eventos da Route 1 (patch 0924, `eventos_gba.py`) nos tiles do `Route101` do GBA:
  - andarilho, Potion e as placas norte e sul;
  - Kai e Min parados, olhando para o lado do GBA, com o alcance de visão do GBA.
  - Os tipos de movimento do HGSS (14 cima, 15 baixo, 16 esquerda, 17 direita) foram conferidos nos eventos
    originais. O guia, o vizinho e o mirante de Dawnmere também ficam parados olhando para baixo, como no GBA.
- Harvestvale:
  - tabela de metatiles do `OldaleTown`: árvores grandes, terra arada, areias e construções dos tilesets General e
    secundário. Nenhum metatile ficou sem tabela;
  - construções nas portas do GBA: ginásio do Nevard → `ta_gym` (o de Celadon, tipo Planta), Centro → `pc`,
    Mart → `fs`, casas → `wk_hhouse` e `kn_h01`;
  - lista de construções 0: entram o ginásio e a porta de ginásio, e sai o `wk_labo` de New Bark, sem uso com a
    Dawnmere original. O total de texturas fica em 51.200 bytes, abaixo do original.
- `qa_cp03d.py`, com o Tyranitar de `provas/qa_forte`: o inicial de nível 6 perdeu para o Kai com o robô. Passou em
  tudo, do quarto até o Mart de Harvestvale:
  - placa norte, andarilho, Potion;
  - Kai e Min, que veem o jogador e lutam;
  - placa sul;
  - entrada em Harvestvale (header 67) e as ruas entre casas, ginásio, Centro e Mart.
- Capturas: `CP-DS-03B_eventos_dawnmere.png`, `CP-DS-03B_route1_harvestvale.png`.

Eventos de Harvestvale (24/11, noite), nos patches 0925/0926 gerados por `eventos_gba.py`. Vão para os tiles do
`OldaleTown` do GBA:
- o fazendeiro, parado olhando para a esquerda, e o recruta do quiosque;
- as 8 placas;
- a válvula, que no GBA é a placa da água (`Palm062_WaterSign`, 27,23);
- os 5 warps: ginásio, Centro, Mart, `HOUSE1` e `HOUSE2`;
- a chegada (linha 2, colunas 8–11);
- a trava do ginásio, no tile abaixo da porta;
- a saída para a Route 2, que volta a ser **ao sul** como no GBA (`Palm080_LeaveColheita`, 17–19, 35). O passo de
  volta dela agora é para cima.

`qa_cp03d.py` testou a história de Harvestvale pelo fluxo do jogo. Passou, junto com o resto (13 checagens):
- o fazendeiro chama na chegada;
- placa de boas-vindas;
- ginásio fechado (fala e um passo para baixo);
- batalha com o recruta;
- válvula ("A turned the valve!");
- saída sul fechada antes do Nevard (um passo para cima);
- ginásio aberto depois da água (interior do Nevard).

Capturas: `CP-DS-03B_eventos_harvestvale.png`.

### Etapa 6 (24/11, noite): troca do protótipo na build de conteúdo

Dawnmere, a Route 1 e Harvestvale originais estão agora na **build de conteúdo**:
- `patches/content/land.json`: o desenho global e a lista de construções;
- `0700`–`0704`: os eventos nas posições do GBA;
- `0705`: a ponte provisória.

Os mapas do caminho A (New Bark, Route 29, Cherrygrove) ficam nas células antigas, sem eventos e inalcançáveis.

- **Textos:** as 11 falas e placas que tinham direções adaptadas ao protótipo voltam ao texto do GBA (`texts.json`,
  sem `replace`): mãe, missão, guia, placa da vila, trava, andarilho, placas norte e sul da Route 1, boas-vindas e
  estrada fechada de Harvestvale. As adaptações da Route 2 e de Breezeport ficam, porque esses mapas continuam no
  protótipo.
- **Ponte provisória** (`ponte_route2.py`, 0705). A Route 2 original ainda não existe:
  - depois do Nevard, a saída sul de Harvestvale (GBA) leva ao começo da Route 2 do protótipo (548,382);
  - descendo a Route 2, a última linha antes das células antigas leva de volta à saída sul de Harvestvale.
  - Sai quando a Route 2 for convertida.
- **QA** (`qa_cp03d.py --cap1`, build de conteúdo + `provas/qa_forte`, ROM recém-construída). Passou nas 18 checagens,
  do quarto até Breezeport:
  - porta da casa, placas, trava;
  - laboratório e inicial;
  - Route 1 (Kai, Min, placas);
  - Harvestvale (chegada, ginásio fechado, recruta, válvula, saída sul fechada, ginásio aberto);
  - Nevard e a volta pela porta do GBA;
  - a ponte nos dois sentidos;
  - a Route 2 do protótipo até Breezeport (5 batalhas).
  - Capturas: `CP-DS-03B_etapa6_cap1.png`.
- **Falha registrada:** na primeira tentativa, a build falhou num trecho do 0705 (arquivo sem quebra de linha no fim)
  e o QA rodou numa ROM antiga. Os geradores de patch agora escrevem a marca `\ No newline at end of file`, e a
  sequência build → QA para no primeiro erro.

### Route 2 original e nova posição na matriz (24/11, noite)

**Um header por célula.** Cada célula de 32×32 tem um só header: zona de eventos, encontros e música. Com as divisas
do GBA fora das divisas das células, as últimas 8 linhas da Route 1 caíam numa célula de Harvestvale, e por isso:
- a placa sul da Route 1 não lia;
- o mato alto daquele trecho ficava sem encontros.

O QA conferia só a posição e não pegou; a falha foi achada ao planejar a Route 2.

**Nova posição.** O desenho foi para o canto superior esquerdo da matriz 0, células (0,0)–(3,5), vazias no HGSS, onde
cabe a cadeia vertical do GBA até Breezeport. Ele fica deslocado (30,21) para que quase toda célula tenha um mapa só:
- Dawnmere na coluna de blocos 1;
- a Route 1 nas colunas 2–3;
- Harvestvale na linha 3;
- a Route 2 nas linhas 4–5.

Sobram as 5 primeiras linhas de Harvestvale (árvores e caminho) numa célula da Route 1. Por isso o fazendeiro e o
gatilho da chegada descem 3 linhas, a única adaptação. A trava de Dawnmere volta ao tile exato do GBA (33, 21–22).
`tools/hollowtide_ds/lunia_mundo.py` dá a origem de cada mapa do GBA, e os geradores e os QAs usam coordenadas do GBA
por mapa.

**Route 2** (`PalmRoute02`, 40×48), convertida abaixo de Harvestvale como no GBA:
- **Mapa:**
  - ressaltos de pulo para o sul (`v`, 0x803B, com uma beirada desenhada);
  - o cercado elevado com a escada como rampa (alturas calculadas no desenho inteiro, porque a rampa termina na
    divisa de bloco);
  - a areia e a poça rasa como chão andável;
  - a casa de porta trancada (`yo_h01`).
- **Headers:** R30 nas linhas 0–31 do GBA e R31 nas 32–47 (`headers_celula` no `land.json`), as zonas que já eram a
  Route 2 do protótipo.
- **Eventos** (0706–0708):
  - Liang, Mei Lan, Qin, Potion e as placas norte e sul nos tiles do GBA;
  - a porta trancada, com a fala do GBA no banco da R31;
  - a saída sul leva à guarita do protótipo, e dali a Breezeport. É a nova ponte provisória, até Breezeport ser
    convertida;
  - a ponte antiga (0705, saída sul de Harvestvale → Route 2 do protótipo) saiu: agora se desce de Harvestvale para
    a Route 2 a pé.
- **Texto:** a placa norte da Route 2 volta ao GBA ("North: Harvestvale").

**QA** (`qa_cp03d.py --cap1`, build de conteúdo + `qa_forte`). Passou nas 21 checagens, do quarto até Breezeport:
- a placa sul da Route 1 agora lê;
- Route 2 a pé desde Harvestvale;
- Liang, Mei Lan e Qin com a visão do GBA;
- porta trancada, placas, guarita e Breezeport.
- Capturas: `CP-DS-03B_route2.png`.

Falta:
- o item da Route 2 é Potion; no GBA é Super Potion (já estava no backlog);
- modelos para o armazém, as barracas do mercado e o celeiro de Harvestvale (hoje são só colisão). As árvores soltas
  em volta deles saem cortadas;
- a porta do laboratório (vão claro) e a do ginásio (branca): os modelos de porta de fora da área ficam sem textura,
  mesmo dentro do total de bytes;
- placa e falas com direções adaptadas ao protótipo ("East: Dawnmere"…): voltam ao texto do GBA na troca;
- Harvestvale (metatiles do tileset Slateport ainda sem tabela);
- troca do protótipo.

### Plano de Breezeport (estudado em 24/11, noite; próxima frente)

- **A matriz não cresce.** `MAP_MATRIX_MAX_SIZE` do HeartGold é 799 células, exatamente as 47×17 da matriz 0
  (pokeheartgold, `include/map_matrix.h`). A área vazia do canto superior esquerdo tem 7 linhas de células.
- **Avaliação dos deslocamentos.** Testei todos os deslocamentos verticais que fariam a cadeia inteira (Dawnmere →
  Breezeport, 214 linhas) caber nas linhas 0–6. Todos deixam de 7 a 15 eventos e de 60 a 230 tiles de mato alto
  numa célula de outro mapa. Fica a posição atual (30,21), sem conflito até a Route 2.
- **Onde Breezeport entra.** Abaixo da Route 2, nas linhas de blocos 5–7 e colunas 2–4.
  - As células (2..4, 7) hoje são só mar de preenchimento do HGSS (bloco 208, header 0), ao lado de uma área de Johto
    na linha 8. Elas são substituídas.
  - A última linha do desenho fica com colisão, para ninguém surfar até os mapas do HGSS.
- **Linha de blocos 5, dividida.** A Route 2 (GBA 32–47) e Breezeport (GBA 0–15) dividem essa linha; as células
  ficam com o header de Breezeport.
  - Os 3 eventos da Route 2 ali passam para a zona de Breezeport: Qin (script padrão de treinador), a placa sul e a
    porta trancada (2 scripts e 2 falas novas no banco de Breezeport).
  - A Route 2 não tem mato alto nessas linhas.
  - Sem guarita: da Route 2 se desce a pé para Breezeport, como no GBA e como o diretor pediu.
- **Área 7.** As células de Breezeport ficam com o header de Olivine (T26), que é da área 7: outro conjunto de texturas
  de terreno e outra lista de construções, com os modelos de Olivine, inclusive o farol. Os blocos de Breezeport têm
  de ser compostos com doadores da área 7:
  - Olivine (blocos 58–61) tem `grass01`, `road01`, árvores, `wall01_g`, `cliff01`, mar, `pond_line`/`sea_line02`,
    `beach01`, `fence_a` e `sea_rock`;
  - faltam `road01_r`, `egrass`, flores e `fence_b`. Procurar na Route 39 (área 7) ou trocar a letra pelo material
    disponível;
  - o gerador precisa de doadores por mapa (`doadores_por_mapa` no `land.json`).
- **Tabela de metatiles.** Os metatiles de 0x200 em diante são do tileset secundário. As entradas desse trecho valem
  só para os tilesets em que foram conferidas (EverGrande e Petalburg). Breezeport (Lilycove) está toda na tabela.
- **Pendente:** a Route 3 sai pela borda oeste de Breezeport (GBA: `Palm090_ToRoute03`, linhas 48–59, deslocamento
  −20). Não começar.

### Breezeport original (24/11, noite)

`PalmBrisa` (72×60) convertida abaixo da Route 2, nas linhas de blocos 5–7, como no plano acima.

- **Mapa:** a montanha com platô (altura 2) e cume (3), com as escadas como rampas; avenida, praça, praia e mar. O mar
  segue pelas áreas sem mapa vizinhas a ele, e a borda externa do desenho tem colisão (`barreira`).
- **Área 7:** os blocos com o header de Olivine usam doadores de Olivine (58–61) e da Route 39 (54–57); as flores de
  outros tipos viram `flower01`. Correção: a área 7 usa a lista de construções 6 e o conjunto de texturas 7. Achei
  isso em a/0/4/2 (área → lista, texturas); antes eu supunha lista = área, o que só valia por acaso para a área 2.
- **Construções** (lista 6):
  - casas → `as_h01` e `tn_h01`;
  - Teatro → `as_gym`, com a porta central como no GBA;
  - PC e Mart nas portas do GBA;
  - loja de departamentos → `tn_photo`, decorativa e trancada (decisão do diretor: não existe no jogo);
  - casa de praia → `as_restaurant`.
  - As 3 casas do GBA sem interior no DS ficam com a porta decorativa.
- **Eventos** (0710–0712):
  - os 11 NPCs e as 9 placas do protótipo nos tiles do GBA, inclusive os 3 lampiões do festival;
  - 6 warps (Teatro, PC, Mart e 3 casas);
  - a trava do Teatro, no tile abaixo da porta;
  - a saída para a Route 3, na borda oeste como no GBA (antes era ao norte). Antes da Jay, a fala e um passo para
    leste; depois, a ponte provisória para a Route 39, a Route 3 do protótipo. Descendo a Route 39, volta-se à borda
    oeste de Breezeport;
  - Qin, a placa sul e a porta trancada da Route 2 passaram para a zona de Breezeport (linha de blocos dividida);
  - sem guarita: da Route 2 se desce a pé para Breezeport.
- **QA** (`qa_cp03d.py --cap1`): passou nas 22 checagens, do quarto até Breezeport:
  - porta trancada, Qin e placa sul da Route 2 já na zona de Breezeport;
  - entrada a pé e placa de Breezeport;
  - Teatro fechado (fala e um passo para baixo);
  - saída oeste fechada (fala e um passo para leste).
  - Capturas: `CP-DS-03B_breezeport.png`.
- **Falha registrada:** a primeira build falhou porque dei ao Qin um id textual sem símbolo no hg-engine; agora o id é
  numérico.
- **Encontros:** os do GBA (terra, surf, varas) estão na tabela de Olivine (ENCDATA_T26 = 40, a do header 77;
  `map_bindings.json`). No QA, um selvagem aparece no mato alto de Breezeport (23/23).
- **Falta em Breezeport:**
  - modelo para os postes da avenida;
- **Farol** (decisão do diretor 24/11: o farol de Olivine). Entra na ponta de areia abaixo do faroleiro (GBA 64,46)
  e da casa dele, em GBA 61–68 × 48–54. É decorativo e sem entrada, porque o GBA não tem interior de farol.
  `qa_farol.py` parte do estado depois do Nevard e vai até a praia. Capturas: `CP-DS-03B_farol.png`.
- **Portas:** a porta de Pallet (0x137) e a de ginásio (0x10) ficavam sem textura na área 2. O laboratório e o ginásio
  de Harvestvale passam a usar a `p_door` (0x0F), nativa da área, e as duas aparecem. A lista de construções 0 fica
  com 32 modelos.

### Observações do diretor (25/11) e correções

1. **Textos sem coesão ou em branco.** A conversão trocava os códigos do DS. No HGSS, `\r` limpa a caixa e começa
   página nova, e `\f` rola uma linha; o padrão das falas originais é `linha1\nlinha2\r...`. O `\l` do GBA (rolar)
   virava página nova, deixando caixas com uma linha só, e o `\p` (página nova) virava rolagem, emendando parágrafos.
   - Agora `\l` → `\f` e `\p` → `\r`.
   - Cada fala do GBA é repaginada pela largura real da fonte (`gba_text.paginar`): páginas de 2 linhas inteiras,
     com as linhas equilibradas para nenhuma página ficar com uma palavra só. Parágrafo de até 2 linhas que já cabe
     (placas) fica igual.
   - O mesmo vale para as falas de treinador.
2. **Texturas em movimento.** Os blocos do HGSS começam sempre com os mesmos 8 materiais de água, e as animações da
   área atuam pela posição do material. Nos blocos gerados, essas posições ficavam com grama, caminho e árvores.
   `nsbmd.compose` agora reserva as 8 posições para a água, e o resto parou de ondular: 0 pixels mudam entre dois
   quadros (eram 2.559). A água continua ondulando.
3. **Árvore de frutas da Route 1** → árvore de Apricorn (número 5, livre) no tile da Oran do GBA (37,46).
4. **Lago do fim da Route 1** → campo: a água que encostava em terra vira flor, o miolo vira mato alto, e a trilha da
   saída fica entre flores (`REDESENHO` em `gba2grade.py`).
5. **Barracas invisíveis.** Barracas, armazém e celeiro de Harvestvale ganharam modelos (`as_bench` e `r39_naya`).
6. **Ginásio branco.** As construções usam o conjunto de texturas da lista da área (`a/0/7/0`, um NSBTX por lista),
   procurado pelo nome, e não as texturas embutidas no modelo. Por isso os modelos de fora saíam brancos, e o
   laboratório de Pallet só com as janelas de nome igual ao de Johto. `nsbtx.py` lê e remonta os 100 conjuntos
   byte a byte.
   - O gerador junta ao conjunto da área as texturas dos modelos de fora.
   - Saem da lista 0 os 14 modelos que só os mapas antigos do protótipo usavam. Isso libera 16 KB: somar tudo sem
     tirar nada estourou o teto do conjunto, e a ROM travou.
   - O ginásio do Nevard é o de Azalea (`hw_gym`). O laboratório agora aparece inteiro.

**Próxima tarefa: interiores.** A auditoria (`audit_dialogos.py`) acha 50 falas originais do HGSS alcançáveis nos
interiores de Lunia: Prof. Elm, Communication Center, Ball Capsules, Seals, o pescador de Olivine. Os interiores
precisam receber os NPCs e as falas dos interiores do GBA (casas de Littleroot e Oldale, Centro e Mart, casas de
Breezeport), ou ter os NPCs do HGSS tirados.

**Interiores, primeira passada (25/11, `0713` + `texts.json`).** Gerador: `tools/hollowtide_ds/interiores.py`.
- Falas que contradiziam Lunia trocadas pela do interior que o GBA liga à mesma porta:
  - mãe do jogador (545/33): falava do Prof. Elm → `Palm040_TextMomIntro`;
  - Centro de Breezeport (607/1): o farol de Olivine e o Amphy → `DewfordTown_PokemonCenter_1F_Text_FaintedMonCanUseHM`;
  - Mart de Breezeport (605/1): o Butterfree do namorado → `SlateportCity_Mart_Text_GreatBallIsBetter`;
  - casa de Breezeport (609/1): "o papai me assusta", resposta a uma fala de Cianwood que não existe aqui →
    `LilycoveCity_House2_Text_SleepIsEssential`.
- NPCs de mecânica do HGSS sem lugar no Cap. 1 escondidos com `hidden_flag FLAG_GOT_TRAINER_CARD` (o cartão vem no
  início do jogo, então ficam sempre escondidos): a moça da Ball Capsule (Centro de Breezeport) e a menina dos Seals
  (casa de Breezeport). A auditoria não lê `hidden_flag`, por isso ainda lista as falas deles.
- Segunda passada (25/11): os interiores de Harvestvale recebem as falas dos de Oldale, que o GBA liga às mesmas
  portas (Centro 552/0-3, Mart 551/0-2, casas 553/1 e 555/0-1). Os atendentes do Union Room e do Colosseum ficam
  (funcionais). Auditoria: 36 falas originais alcançáveis (eram 50).
- O resto das falas originais alcançáveis é neutro (TV, pia, geladeira, livros do laboratório, PC, Union Room) ou
  funcional (o pescador da Old Rod em T26R0601) e fica.

## Auditoria corretiva de acabamento (25/11)

Ordem do diretor: corrigir paths, sobreposições, relevo, bordas, entorno das construções e colisão, com varredura do
mapa inteiro e não só dos pontos marcados. Escopo: os mapas do DS do Cap. 1 (Dawnmere, Route 1, Harvestvale,
Route 2, Breezeport). O GBA continua congelado em 23ap; toda correção é no conversor e no gerador, então vale para o
mapa inteiro.

**Ferramentas novas**
- `qa_visual.py` + `provas/visual` (só QA): o PC do quarto espera 20 quadros e faz um warp. O robô troca o destino na
  RAM e visita qualquer ponto do mundo com o mapa carregado de verdade. Varre cada mapa em grade de 12x8 tiles (114
  capturas), com o relógio fixado em 13h (`faketime`), e monta folhas de contato. `--interior MAPA X Z` fotografa um
  interior.
- `check_construcoes.py`: todo modelo de um bloco tem de estar na lista de construções da célula dele e das células
  vizinhas pisáveis. Senão o HGSS não o carrega e ele some.
- `check_colisao.py ROM --antes ROM`: lista cada tile cuja colisão mudou entre duas builds.
- `qa_acabamento.py`: teste dirigido nas áreas corrigidas (8 casos).
- `comparativo.py`: capturas ANTES/DEPOIS (`docs/hollowtide/ds/capturas/acabamento_2026-11-25/`).

**Tipos de erro e correção (todas as ocorrências)**
1. Árvores cortadas e em fatias (todos os mapas). Medido na Route 29: `tree01` é UMA árvore inteira num quad de 4
   tiles (u 0-1024), e `tree01_re` é a fileira que repete uma árvore a cada 2 tiles. O gerador usava meia textura na
   árvore sozinha e a fatia do meio nas sobras de 1 tile. Agora: árvore 2x2 sozinha = árvore inteira; 2x2 lado a
   lado = fileira `tree01_re` (até 4 por quad); sobras de 1 tile (arbustos e cercas vivas do GBA) = arbusto em meia
   escala, que não cobre mais os telhados (torre de Harvestvale).
2. Cantos de caminho (todos). Grama com caminho em dois lados vizinhos recebia as duas faixas de borda inteiras, uma
   por cima da outra: quadrado escuro no canto. Agora cada faixa é cortada em meia-esquadria na diagonal. Grama entre
   dois caminhos opostos leva meia faixa de cada lado. A borda passa também por baixo de flores, mato, árvores,
   cercas e ressaltos, onde antes o caminho acabava num corte reto.
3. Frestas de pixel (pontinhos e linhas pretas entre tiles, todos). Juntas em T entre quads do chão de tamanhos
   diferentes. Um forro de grama 0,03 tile abaixo do chão, em retângulos de até 8x8, cobre a fresta.
4. Falha do caminho na divisa entre mapas. A Route 101 do GBA começa com uma coluna de grama, e a saída leste de
   Dawnmere parava nela. Tile de grama na borda de um mapa, com caminho dos dois lados de mapas diferentes, vira
   caminho.
5. Lampiões invisíveis (Breezeport e Route 2, 18). A base do lampião do GBA (0x361/0x364 do tileset Lilycove) era
   tile bloqueado sem modelo: um quadrado de grama na calçada e uma parede invisível. Agora recebe o poste de Olivine
   (`as_light`, 0xF8), acrescentado às listas 0 e 6.
6. Casa da Route 2 sumia. O bloco dela fica numa célula com o header de Breezeport (lista 6), sem o modelo 0x25 e a
   porta 0x32. `land.json` aceita `modelos_area` por lista; as listas 0 e 6 recebem o que é visto delas.
7. Penhascos em pedaços (montanha de Breezeport, cercado da Route 2, lagoa de Dawnmere).
   - A faixa de rocha (`#`) fica na altura do lado de cima, e a face sai na borda de fora, contínua.
   - "Poço": um grupo de grama/árvore cercado só de tiles mais altos sobe para o nível em volta.
   - Passagem de elevação 0 do GBA entre alturas diferentes vira rampa (entrada da lagoa de Dawnmere).
   - Árvores logo atrás de um patamar sobem para o nível dele, até 3 tiles; antes a beirada cortava o pé delas.
   - As faces leste/oeste avançam 0,5 tile para o lado baixo: verticais, a câmera as via de quina, como uma linha
     escura solta.
8. Grama sob construções e objetos na areia (casas da praia, lampiões). Cada grupo de tiles bloqueados pega o chão da
   maioria dos vizinhos andáveis.
9. Pedras soltas da praia e do mar (21 tiles) viravam ilhas de grama. Agora são blocos de rocha `R`, 1 tile acima do
   chão.

**Validação**
- Varredura completa depois das correções: 114 capturas, revistas.
- `check_construcoes`: ok.
- `check_colisao --antes`: 0 tiles com colisão mudada. Nenhum bloqueio novo e nenhuma passagem nova; lampiões e
  pedras já bloqueavam, agora se veem.
- `qa_acabamento`: 8/8.
- Cap. 1 inteiro (`qa_cp03d --cap1`) e SAVE/CONTINUE (`qa_save`).

**Pendente, sem a captura marcada do diretor:** o "equipamento do laboratório". O interior do laboratório é o do Elm
do HGSS, sem alteração; as capturas (`--interior 61 ...`) não mostram nada quebrado. Falta saber qual peça é.

## Route 3 original (25/11)

Ordem do diretor: deixar o laboratório de lado e seguir. A Route 3 (GBA `PalmRoute03`, 56x80) entra no desenho
global a oeste de Breezeport, como na ligação do GBA (`left`, deslocamento −20): desenho (9,156)–(64,235), células
(0,4)–(1,7). A saída norte (Ferralia) ainda termina na floresta; Ferralia não começou.

- **Header:** o da Route 39 (43), a Route 3 do protótipo, área de Olivine: lista de construções 6 e doadores de
  Breezeport. As células (0,7) e (1,7), que o mar levava ao header de Breezeport, agora são da Route 3.
- **Relevo:** no GBA a Route 3 é plana em elevação; os paredões de pedra e as escadas são só desenho. `terracos()`
  monta os patamares:
  - cada escada sobe um nível para o norte; a praia é o nível 1 e o alto, o 4;
  - os bolsões sem escada pegam o patamar alcançado mais perto, por árvores e grama, sem atravessar pedra;
  - as árvores pegam o patamar da mesma linha;
  - a pedra fica no lado de cima, como na montanha de Breezeport.
- **Construções:** a casa azul da praia (porta trancada, `Palm280_DoorLocked`), as pedras soltas como rocha e o
  lampião com o poste de Olivine.
- **Eventos** (`0714`–`0716`, gerados por `eventos_gba.py`):
  - os 4 treinadores da Route 39 viram Rui, Tomás, Bento e Iara (ids do `0100`, sprites de pescador, caçador de
    insetos, montanhista e piquenique), e o Davi (campista) entra como objeto novo;
  - itens do GBA: Big Pearl, Great Ball e Revive, nos scripts de item da Route 39 (TM60) e da Route 38;
  - as 3 placas (praia, platô, porta) com as falas do GBA (banco 396);
  - os NPCs do HGSS (Miltanks, fazendeiro, Cameron, Jasmine, árvore de Apricorn) ficam escondidos, e os itens
    escondidos do HGSS saem;
  - encontros: os da Route 3 do GBA na tabela da Route 39 (`map_bindings.json`); nome do lugar: "Route 3".
- **Ligação com Breezeport:** a trava da borda oeste continua até vencer a Jay; depois ela só libera a passagem, a
  pé. A ponte provisória para a Route 39 antiga (`0712`) saiu.

**Validação:** varredura visual (50 capturas); `check_construcoes` ok (agora pela distância da câmera, não só pela
célula vizinha); colisão da Route 3 igual à do GBA tile a tile, e nenhum tile fora dela mudou; `qa_route3.py` 7/7
(escadas, batalha com o Tomás, 3 placas, Great Ball, praia até Breezeport).

## Ferralia original, etapas 1 e 2 (25/11)

**Desenho global uma célula para leste.** Ferralia fica acima da Route 3 (ligação `up` do GBA, deslocamento −16) e
passava da borda oeste do desenho. `MARGIN` foi de (30,21) para (62,21): +32, uma célula inteira, para que a
partição das células entre os mapas não mudasse. O desenho agora tem 6x8 células (192x256).
- Tudo que usa `lunia_mundo`/`ORIGENS` acompanha: eventos, robôs de QA, atalho do PC.
- O que tinha coordenada fixa foi ajustado: `headers_celula` e o atalho `0921` (48,20).
- A regressão do Cap. 1 passou com o desenho deslocado (24/24).

**Mapa** (GBA `PalmFerralia`, 72x64, tileset Rustboro): desenho (25,92)–(96,155), células (0..2, 2..4).
- **Altura:** no nível do platô da Route 3 (`ALTURA_BASE` +3; no nível 1 a divisa virava um degrau de 3 tiles).
- **Cerca e lampiões:** a cerca de ferro e os trilhos do pátio do GBA viram cerca, e não mais paredes invisíveis
  (`SECUNDARIOS`). Os 19 lampiões ganham o poste de Goldenrod (`ko_light`).
- **Header e materiais:** o de Goldenrod (T25, área 5, lista de construções 4, doadores 38–43). Calçada, borda,
  mato e cerca do gerador viram os materiais de Goldenrod (`substituir_por_header`; `mapa_global` passou a aceitar
  troca por header).
- **25 construções** com modelos nativos de Goldenrod. A caixa foi medida nos vértices e a porta nos warps do
  Goldenrod do HGSS:
  - estação (`ko_station`, porta dupla) e ginásio (`ko_gym`);
  - Centro e Mart;
  - prédios grandes: loja de departamentos, cassino e a casa do avaliador de nomes;
  - casas (`ko_h01`), floricultura e bicicletaria;
  - prédios altos sem porta (`ko_h03x`) e a fonte da praça (`ko_funsui`).
- **Portas e interiores:** as portas do GBA levam aos interiores de Goldenrod no mesmo papel:
  - Centro → Centro;
  - Mart → loja de departamentos;
  - estação → estação do Magnet Train;
  - casas e prédios → casas de Goldenrod.
  As 11 portas trancadas do GBA têm a placa "a porta está trancada".

**Eventos** (`0717`–`0718`):
- **NPCs:** os 8 NPCs simples do GBA (recepcionista, operário do pátio, fã do ginásio, garoto da fonte, passageiro,
  moradora, guarda da sede, senhora do parque) nos scripts de Goldenrod, com as falas do GBA (banco 581) e sprites
  equivalentes. Os outros NPCs de Goldenrod (invasão Rocket) ficam escondidos.
- **Placas:** as placas da cidade, do ginásio, da sede, do pátio e da Route 4. A placa do platô da Route 3 cai numa
  célula de Ferralia e foi para a zona dela.
- **Portão leste:** gatilho sempre armado, porque a Route 4 ainda não existe.
- **Nome do lugar:** "Ferralia City".

**Etapa 3 (25/11): pátio de cargas e ginásio**
- **Pátio de cargas** (`0718`): Vessel (o líder, no pátio) e os dois recrutas da Team Palm nas posições do GBA, nos
  objetos escondidos de Goldenrod.
  - Os recrutas lutam pela visão (treinadores 448 e 447 do `0100`).
  - Sem vencer os dois, Vessel pede ajuda. Depois ele agradece, liga `FLAG_HT_FERRALIA_CARGO_DONE` e os três somem.
  - O fã do ginásio muda de fala.
- **Porta do ginásio:** é um warp de verdade. O gatilho no tile da frente fala e devolve o jogador até o pátio; no GBA
  era um metatile de porta fechada.
- **Ginásio** (`0719` e overlay `scr_seq_0886_T25GYM0101.s`), no interior do ginásio de Goldenrod:
  - Vessel (513) dá a 3ª insígnia (Resonance Badge, no lugar da Plain Badge) e a TM91 Flash Cannon, como no GBA;
  - Kirk, Shawn, Ben e Vivian lutam pela visão; o guia e as estátuas têm as falas do GBA.
- **Adaptações** (registradas): o quebra-cabeça de chaves e portões elétricos do GBA não foi portado, e a frase do guia
  sobre ele saiu. O 5º treinador (Angelo) ficou de fora, porque o ginásio de Goldenrod não tem um tile livre que não
  feche o caminho. O interior continua com o visual de Goldenrod.
- **Teste:** `qa_ferralia_ginasio.py` 8/8, numa sessão só: porta fechada, Vessel pede ajuda, os dois recrutas, Vessel
  agradece, a porta abre e o jogador entra; dentro, o guia fala e Vessel luta.

**Etapa 4 (30/11): interiores com os NPCs do GBA** (`texts.json`, `0720`, overlays `0890`/`0892`/`0893`;
gerador `tools/hollowtide_ds/ferralia_interiores.py`)
- O GBA liga as portas de Ferralia a interiores de Rustboro (Centro, Mart, casas, prédios) e à estação
  PalmStationFerralia. Cada NPC de Goldenrod que tem par no GBA recebe a fala dele:
  - Centro: o homem e o garoto (a fala do HGSS citava o Prof. Oak);
  - loja, 1º andar: os três clientes (Parlyz Heals, Super Potions, Escape Rope) e "Ferralia Department Store";
  - bicicletaria (Flat1 no GBA): o dono fala a do morador. Ele não empresta a bicicleta, porque Lunia não tem
    bicicleta no GBA;
  - casa do Bill (House2 no GBA): a mãe e a irmã falam a da moradora e a da menina (a do Vessel). O Bill e o Eevee saem;
  - casas House1 e House3: o andarilho, o senhor dos apelidos e a senhora do Pekachu.
- **Estação:** o guarda na frente da catraca é o atendente da Lunia Railway ("trens suspensos até Voltara voltar");
  a catraca do Magnet Train dá a fala de staff do GBA e devolve o jogador. Entram o funcionário do PORYGON e os dois
  viajantes do GBA. O PORYGON (nível 24) vem depois da insígnia do Vessel, com a pergunta do apelido
  (`FLAG_HT_GIFT_PORYGON`).
- **Saem** os NPCs do HGSS sem par no GBA (`hidden_flag FLAG_GOT_TRAINER_CARD`): o Bill, o rapaz do rádio e a
  Whitney do terraço, a menina do Abra do Game Corner (2º andar). Nos outros andares, só "Goldenrod" virou "Ferralia"
  (sorteio do terraço, cliente do 2º andar); as falas da invasão Rocket só aparecem durante ela, que Lunia não tem.
- **Ficam** (funcionais e neutros): o Name Rater (o Flat2 do GBA é a casa dos operários, mas a sala é a do Name
  Rater), a senhora da amizade, o sorteio, o elevador, as vendedoras. Ficam de fora: a menina do HM Cut do Centro (a
  casa do cortador não é uma porta de Ferralia), a troca do Seedot (House1) e o Pikachu (House3).
- **Ferramentas:** `flags.py` não conta como uso do HGSS os arquivos que os patches de Lunia mexem (a zona de Ferralia
  usa a flag do pátio como `hidden_flag`); `audit_dialogos.py` expande também a Route 3 e Ferralia.
- **Teste:** `qa_ferralia_interiores.py` 18/18 (cada NPC trocado fala a do GBA; as salas sem os NPCs do HGSS) e
  `--porygon` com a prova `provas/porygon` (o warp do QA recarrega o estado diante do PC, então a flag do Vessel vem
  da prova): oferta, "received PORYGON!", apelido recusado e a fala de depois.

## Route 4 (30/11)

**Onde fica.** No GBA a Route 4 sai do lado leste de Ferralia e leva a Tradepost; dali a Route 5 sobe para Pillarton,
a Route 6 e Serenia seguem para leste, e a Route 7 sobe para Horizon. No desenho, o lado leste de Ferralia já é
Harvestvale e a Route 2 (as ligações do GBA não formam um plano). A sequência vai para o fundo do desenho:
- O desenho passou de 6×8 para 9×16 células (288×512 tiles; a matriz 0 do HGSS tem 47×17). A área antiga ficou
  idêntica (0 tiles diferentes).
- A Route 4 fica em (12,480), no fundo da coluna 0. A divisa Route 4 | Tradepost cai numa divisa de célula.
- Sobra espaço ao norte para Route 5, Pillarton, Route 6, Serenia, Route 7 e Horizon nas posições das ligações do GBA.
- O mar além dos mapas agora vai só até uma célula abaixo de cada mapa: com o desenho maior, o mar de Breezeport descia
  até o fim e cobria a Route 4.

**Portão de Ferralia.** Ferralia liga a Route 4 por uma casa de portão, como os portões do HGSS:
- O fim da estrada leste de Ferralia (70,40 e 70,41) é uma seta de warp (comportamento 0x62, o dos tapetes das casas
  de portão; letra `>` no `mapa_grade.py`). A coluna 71 cai na célula da Route 2, onde o warp do header de Ferralia não
  vale; ela virou árvore, porque a seta só dispara quando o passo esbarra.
- A seta leva à casa de portão do HGSS entre a Route 31 e Violet (R31R0101, portas oeste e leste; `0723`). A porta
  leste leva ao começo da Route 4 (0,16 e 0,17), que tem a seta de volta (`<`, 0x63).
- O porteiro fica, com a fala genérica de ginásio. Sai o gatilho do portão fechado de Ferralia.

**Mapa.** Header da Route 34 (área 5, a de Goldenrod: mesma lista de construções e texturas de Ferralia).
- Doadores: os blocos da Route 34 (35-37) e os de Goldenrod (39 e 41, com flores e paredão).
- A cerca do gerador vira a `fence_a` da Route 34.
- O galpão do comerciante é o prédio da Route 34 (`r34_educate`), com a porta trancada do GBA.

**Eventos** (`0721`, `0722`; textos no banco 384):
- Yue, Qiao e Mara lutam pela visão, nos objetos dos treinadores da Route 34 (ids já convertidos no `0100`).
- O comerciante e as placas oeste e leste têm as falas do GBA; a porta do galpão está trancada.
- Os itens são os do GBA: Super Potion e duas Oran Berries. Usam as bolas da Route 34 e uma da Route 35, que fica fora
  de Lunia.
- Saem a creche, os policiais, as gêmeas e o Brandon; os warps da creche vão para o telhado do galpão.
- Nome do lugar "Route 4"; encontros do GBA na tabela da Route 34.

**Teste:** `qa_route4.py` 13/13:
- Ferralia → portão → Route 4, e a volta ao portão.
- Os três treinadores.
- As duas placas e a porta do galpão.
- O comerciante e os três itens.

Varredura visual da Route 4: 16 capturas, mais a casa de portão por dentro.

## Tradepost (30/11), etapa 1: mapa, portas e eventos

**Mapa.** PalmTradepost à direita da Route 4 (origem GBA (2,459); a divisa cai numa divisa de célula).
- Header de Vermilion (T06, área 11: a cidade do porto), com doadores dos blocos de Vermilion (126-129). A cerca do
  gerador vira a `fence_a`.
- O terreno de Saffron, que tem estação de verdade, não tem estrada nem paredão; por isso ficou o de Vermilion.

**Construções** (lista 10):
- Estação: a do Magnet Train de Saffron (`ybc_lnr`). A porta fica um tile à direita da do GBA (15,7), porque a porta
  do modelo está no terço direito e o prédio precisava caber na planta.
- Casa, quiosque e casa do relembrador: a casa de Vermilion (`kbc_h01`). Centro e Mart: os modelos padrão.
- Sede da Associação: a casa grande de Saffron (`ybc_mmc`), que cabe nas 5 linhas do GBA. As colunas que sobram da
  planta viram calçada.
- Fonte da praça (3×3 no GBA): o modelo de fonte do HGSS mede 7,5 tiles; vira um espelho d'água.
- Postes: o de Goldenrod (`ko_light`).
- Entram na lista a estação, a casa grande, as portas e o poste. Saem os modelos de Vermilion que Lunia não usa (fã-
  clube, terminal, ginásio, iate, portas e placa deles, escada do metrô). O conjunto de texturas ganha 40 texturas.
- As placas de Centro e Mart do GBA (na fachada) não viram mais placa solta. Em Ferralia, quatro delas eram
  desenhadas dentro dos prédios; a correção vale para as duas cidades.

**Eventos** (overlay `scr_seq_0776_T06.s` com 18 scripts; zona `0724`; include e item `0725`; textos no banco 483):
- **Licença de carga, como no GBA:** Wen pede a licença original, o operador da estação entrega, Wen resolve. A
  mensageira da Team Palm vai embora, o operário do norte sai e Wen dá a Amulet Coin. Flags
  `FLAG_HT_TRADEPOST_WEN_ASKED`, `_PERMIT` e `_DONE`.
- Fruteira (a fala muda depois), carregador, marinheiro, as cinco placas e as duas portas trancadas.
- **Portão norte (Route 5):** fechado até a licença. Depois dele, árvores: a Route 5 ainda não existe.
- **As quatro trocas do GBA** (Kadabra, Machoke, Graveler, Haunter) nas vagas 0-3 do `trades.json`, com as flags de
  troca do HGSS dessas vagas. A pergunta e o "não é esse" do GBA bufferizam os nomes das espécies; aqui eles estão
  escritos no texto.
- **Portas:** casa, Centro e Mart levam aos interiores de Vermilion; a estação, à estação do Magnet Train de Saffron
  (T11R0601); a casa do relembrador, à de Blackthorn (T30R0601). As saídas desses dois interiores voltam a Tradepost
  (`0726`). Os interiores ainda têm os NPCs do HGSS: é a etapa 2.
- **Bolas de item:** a do GBA é uma Great Ball; a de Vermilion sobra e fica escondida.
- **Script de carga de Vermilion:** rodava o script 10 ao entrar no mapa (e o 14 com uma variável do HGSS). No script
  novo esses números são NPCs, e o jogo travava ao chegar por warp. Tradepost ficou sem script de carga.
- **Trocador do 5º andar da loja de Ferralia:** escondido (`0720`). A vaga dele virou a troca do Machoke de Tradepost,
  e ele pediria um Drowzee pelo Machop com a fala do HGSS.

**Teste:** `qa_tradepost.py` 24/24:
- A Route 4 leva a Tradepost a pé.
- As cinco portas levam a um interior.
- As duas portas trancadas, as cinco placas e os cinco NPCs falam.
- Os quatro trocadores fazem a pergunta.
- O portão norte devolve o jogador.
- O evento da licença numa sessão só.

As capturas foram revisadas fala por fala: a primeira rodada passou com os NPCs trocados (o teste só confere a caixa
de texto), e a zona foi corrigida. Na varredura visual de Tradepost, 12 capturas. A auditoria de diálogos não acha
linha larga nem fala do HGSS na cidade.

## Tradepost (30/11), etapa 2: interiores com os NPCs do GBA

Os interiores que o GBA liga às portas de Tradepost: Centro, Mart e casa de Verdanturf, a casa do relembrador de
Fallarbor e a estação PalmStationTradepost. Textos nos bancos 486, 484, 487 e 535; zonas no `0726` e no `0727`.
- **Centro** (T06PC0101): o senhor da confiança e o comerciante das histórias, nos NPCs do Snorlax e do Fast Ship. O
  garoto das insígnias de Johto sai.
- **Mart** (T06FS0101): a artesa (a taxa da Team Palm) e o garoto do X Special. A moça da Nest Ball do GBA fica de
  fora: a loja do HGSS só tem dois clientes.
- **Casa** (T06R0101, overlay `0781`): a dona do salão dá o FURFROU (nível 27) depois da licença de carga, como no GBA;
  antes, ela fala da Liga. A moradora fala da Elite Four. Flag `FLAG_HT_GIFT_FURFROU`.
- **Relembrador** (T30R0601): fica só o relembrador de golpes, como na casa do GBA. Saem o esquecedor de golpes, o
  tutor dos golpes finais, a Wilma e o cartaz deles.
- **Estação** (T11R0601, a do Magnet Train de Saffron):
  - o guarda é o atendente da Lunia Railway, com os trens suspensos;
  - a catraca e a menina do passe (agora o funcionário do GBA) falam a fala de staff;
  - os dois passageiros são os viajantes do GBA;
  - o Lt. Surge sai.
- **QA:** os NPCs escondidos usam a flag da cena da mãe (`FLAG_GOT_TRAINER_CARD`), e o estado de QA parte do quarto,
  antes dela. A prova `provas/porygon` liga essa flag (e a da licença de carga) para o teste ver as salas como no jogo.
- **Ferramenta:** `flags.py` aceita uma flag reservada que perdeu o único uso do HGSS. É o caso de uma flag do script
  de Vermilion, que agora é o de Tradepost.
- **Teste:** `qa_tradepost_interiores.py` 13/13: cada NPC fala a fala do GBA; as salas aparecem sem os NPCs que saíram.
  Com `--presente`: oferta, "received FURFROU!", apelido recusado e a fala de depois. As capturas foram revisadas.

## Route 5 (30/11)

**Mapa.** PalmRoute05 (42×52, o delta do rio) acima de Tradepost (origem GBA (8,407), (70,428) no desenho). A divisa
com Tradepost cai numa divisa de célula, e o rio continua o canal de Tradepost.
- Header da Route 6 (área 11, a de Vermilion: no HGSS ela fica ao norte de Vermilion), com o mesmo texturizado de
  Tradepost. Doadores: o bloco da Route 6 (130) e os de Vermilion (126-129, com flores e paredão).
- Metatiles novos na tabela geral: a grama clara (0x002) e dois cantos de margem (0x0D3, 0x0D4) viram grama.
- As pontes de madeira do GBA viram caminho sobre o rio, como a de Tradepost. As pedras do areal viram rocha solta
  (bloco de pedra 1 tile acima do chão, como na Route 3).

**Eventos** (`0728`, `0729`; textos no banco 334):
- Tiago, Odair, Lia e Dudu lutam pela visão, nos dois treinadores e nas gêmeas da Route 6 (ids já convertidos no
  `0100`).
- As placas sul e norte têm as falas do GBA. O guarda da estrada fechada da Route 6 sai, e o script dele vira a placa
  norte.
- Os itens são os do GBA: Super Potion, Soft Sand e Ether, nas bolas da Route 6, da Route 11 e da Route 35 (fora de
  Lunia).
- Nome do lugar "Route 5"; encontros do GBA na tabela da Route 6.
- O portão norte de Tradepost abre depois da licença de carga. As saídas norte (Pillarton) e oeste (Route 12) dão em
  árvores: esses mapas ainda não existem.

**Teste:** `qa_route5.py` 11/11, na ROM com `provas/porygon` (licença ligada):
- Tradepost → Route 5 a pé e a volta.
- Os quatro treinadores.
- As duas placas e os três itens.

Varredura visual: 21 capturas.

## Pillarton (01/12), etapa 1: mapa, represa e portas

**Mapa.** PalmPillarton (56×44) acima da Route 5 (origem GBA (4,363), (66,384) no desenho).
- O GBA desenha a cidade plana, com paredões de pedra e uma escada. Como a Route 3, ela passou pelos patamares
  (`TERRACOS`): o platô da represa fica 1 tile acima da cidade, com a escada como rampa.
- Header da Route 11 (área 11, a de Vermilion): o mesmo texturizado de Tradepost e da Route 5, sem emenda no meio da
  cidade. Doadores: a Route 11 (131-132) e Vermilion (126-129).
- **Faixa sul:** as linhas 32-43 do GBA caem nas células da Route 5 (linha 13), que ficam com o header dela (a Route
  5 ocupa a maior parte delas).
  - Ali o nome do lugar ainda é "Route 5", até o jogador entrar no centro da cidade.
  - Os eventos dessa faixa (o Tchum, a placa da cidade, a casa e as duas portas trancadas) estão na zona da Route 6.
    O script dela virou overlay inteiro (`scr_seq_0184_R06.s`: as placas da Route 5 e esses eventos).
- **Construções** (lista 10):
  - usina: o terminal do porto de Vermilion;
  - Centro, Mart e ginásio (o de Vermilion);
  - prédio alto de apartamentos: a loja de departamentos de Goldenrod, 5 das 8 linhas do GBA;
  - casas: a de Vermilion.

  O carimbo ganhou `limpar`: o que sobra da planta do GBA além do modelo vira calçada. O ginásio e o terminal de
  Vermilion voltam à lista; o prédio de Goldenrod entra.
- As três válvulas da represa ficam como placas: o HGSS não tem modelo de válvula.

**Eventos** (overlay `scr_seq_0197_R11.s`, 14 scripts; zona `0730`; include e script de carga `0731`; textos no banco
346 e no 334):
- **A represa, como no GBA:**
  - as três válvulas (`FLAG_HT_PILLARTON_VALVE_1-3`);
  - os dois recrutas da Team Palm, que lutam pela visão;
  - a admin Lela, que provoca até as válvulas abertas e depois luta (treinador 500);
  - ao vencer, a Lela sai, a água volta (`FLAG_HT_PILLARTON_WATER`), o Tchum deixa a rua e a porta do ginásio abre.
- **A porta do ginásio** fica fechada antes disso. Gatilho no tile da frente: no GBA é um metatile de porta fechada,
  sem fala; aqui vale a fala da porta trancada.
- **O portão leste (Route 6, Serenia)** abre com a 4ª insígnia, como no GBA. A Route 6 ainda não existe.
- NPCs (senhor do canal, moça do jardim, menina, fã do ginásio), placas (cidade, ginásio, usina, represa) e as portas
  trancadas, com as falas do GBA. O script de carga da Route 11 sai, porque o número dele agora é de um NPC.
- **Portas:** o Centro e o Mart de Saffron, o ginásio de Vermilion e a casa de Vermilion (T06R0401). As saídas foram
  trocadas no `0732`. Os interiores ainda são os do HGSS (etapas 2 e 3).
- Nome do lugar "Pillarton City". Flags novas do HT nas de TM de Kanto (as do diploma da Pokédex o jogo pode ligar
  sozinho).

**Teste:** `qa_pillarton.py` 24/24:
- A Route 5 leva a Pillarton e a volta.
- As três portas.
- O ginásio fechado e o portão leste.
- Placas, portas trancadas, NPCs, a válvula 1 e a Lela provocando.
- Os dois recrutas.
- Numa sessão só: as três válvulas, a Lela, a água e o ginásio aberto.

Varredura visual: 30 capturas.

**Próximo:** etapa 2, o ginásio do Tchum (no interior do ginásio de Vermilion); etapa 3, os interiores de Pillarton.

## Pillarton (01/12), etapa 2: o ginásio do Tchum

**Interior:** o ginásio de Vermilion (mapa 365, `T06GYM0101`), onde a porta da cidade já levava. O conteúdo é o do
`FortreeCity_Gym` do GBA. Arquivos: overlay `scr_seq_0778_T06GYM0101.s`, zona no `0732`, textos no banco 485.
- **Tchum** (treinador 515) fica no lugar do Lt. Surge, com o sprite que usa na rua. Ele luta e dá a 4ª insígnia,
  que ocupa a vaga da Fog Badge. É a insígnia que o portão leste de Pillarton confere
  (`FLAG_HT_DEFEATED_TCHUM`, na flag do TM34 do Lt. Surge, que só o script deste ginásio usava).
- **Treinadores:** os seis do GBA lutam pela visão (`std_npc_trainer`, falas do `0100`). Ficam nos tiles livres do
  ginásio de Vermilion que não fecham o caminho, porque a planta do GBA é outra:
  - Jared, Darius e Flint nos três treinadores de Vermilion;
  - Humberto, Ashley e Edwardo como objetos novos (`novos_obj` com `pos`, o tile do interior).
- O guia e as estátuas têm as falas do GBA. A frase do guia sobre os portões giratórios saiu.
- **Adaptações** (registradas em `DECISOES.md`):
  - o quebra-cabeça dos portões giratórios não foi portado, porque o HGSS não tem portão giratório;
  - sai a barreira elétrica. A colisão vinha de objetos, agora escondidos com `FLAG_GOT_TRAINER_CARD`. Os feixes
    eram os modelos 199 e 200 do bloco 313 e foram tirados no `land.json`. O `vermilion_gym_init` (decomp:
    `InitVermilionGym`) só abre os feixes se o jogador tiver a Thunder Badge, e o `vermilion_gym_lock_action` anima a
    trava e trava o jogo num script de nível. Os scripts de nível ficam vazios;
  - as latas de lixo continuam como cenário, mas sem as placas.
- ~~Pendente do diretor~~ (decidido em 02/12, ver "TMs do GBA" no fim): o Tchum dá a TM106, trocada para Bulldoze.

**Teste:** `qa_pillarton_ginasio.py`, numa ROM com as provas `visual` e `porygon`. A `porygon` liga
`FLAG_GOT_TRAINER_CARD`, que no jogo vem da cena da mãe, e com isso esconde a barreira.
- A saída leva à frente da porta em Pillarton.
- A estátua da direita e o guia falam. A da esquerda fica na visão do Humberto.
- Os seis treinadores lutam pela visão.
- O corredor até o Tchum está livre.
- Numa sessão só, o Tchum fala, luta e dá a insígnia, e depois tem a fala de depois.
- Saindo para Pillarton e voltando, o corredor continua livre.

**Ferramenta:** o estado base do QA (`ds_intro.py`) é refeito para cada ROM. Com um estado de outra ROM, o warp do PC
não acontece: o jogo guarda em RAM onde fica cada arquivo do pacote de scripts, e esse pacote muda de tamanho entre
as builds.

**Próximo:** etapa 3, os interiores de Pillarton (Centro, Mart, casa).

## Pillarton (01/12), etapa 3: interiores com os NPCs do GBA

O GBA liga as portas de Pillarton aos interiores de Lavaridge (Centro, Mart e casa); no DS elas levam ao Centro e ao
Mart de Saffron e à casa de Vermilion. Cada NPC do HGSS que tem par no GBA fala a fala do GBA, nas posições do HGSS.
Textos nos bancos 532, 530 e 489; zonas no `0732`.
- **Centro** (T11PC0101): a moça, o senhor (no lugar do alpinista da usina) e o garoto. As atendentes do Union Room,
  do Colosseum e do cartão de treinador ficam.
- **Mart** (T11FS0101): o especialista do X Speed e a senhora. O 2º balcão de Saffron sai, porque o GBA tem um vendedor
  só.
- **Casa** (T06R0401): o senhor, no lugar da senhora. Ficam de fora o ZIGZAGOON e o tutor do Mimic, e o garoto do HGSS
  sai.
  - O HGSS não tem sprite parado do ZIGZAGOON.
  - O sprite de Pokémon que segue (`SPRITE_FOLLOWER_MON_ZIGZAGOON`), posto como objeto do mapa, deixa a tela preta ao
    entrar. Foi conferido no teste.
- **Textos de Hoenn:** o GBA não editou estes interiores. As falas citam fontes termais, o Mt. Chimney e a Day Care,
  que Lunia não tem. Entram como estão, pelo critério de seguir o GBA (como as de Verdanturf em Tradepost), e ficam
  marcadas para o diretor Decidido em 02/12: ficam como no GBA.

**Teste:** `qa_pillarton_interiores.py` (o laço do `qa_tradepost_interiores`, que ganhou os parâmetros `casos` e
`rotulo`), numa ROM com as provas `visual` e `porygon`: 8/8, com cada NPC trocado falando a fala do GBA e as salas sem
os NPCs que saíram. As capturas foram revisadas.
Depois, a Route 6 e Serenia a leste, e a Route 12 a oeste da Route 5.

**Validação:**
- Varredura visual de Ferralia (48 capturas).
- `check_construcoes` ok. Os modelos vistos de outra área entraram nas listas dela: hw_gym e as_bench na lista 4;
  ko_game e ko_seimei na lista 0.
- `qa_ferralia.py` 9/9: portas do Centro, Mart, estação e casa; ginásio trancado; placa; recepcionista; portão
  leste; descida para a Route 3.

## Route 6 (01/12)

**Mapa.** PalmRoute06 (54×36) à direita de Pillarton (origem GBA (60,363), (122,384) no desenho), na ligação "right"
do GBA. A estrada do portão leste de Pillarton continua na da Route 6.
- **Header:** o da Route 25 (área 13, a de Cerulean). A área de Vermilion não tem mais header livre, e a 13 tem uma
  cidade (Cerulean) para Serenia, logo a leste. Doadores: os blocos da Route 25 (146-149).
- **Célula (3,12):** as 6 primeiras colunas da Route 6 caem nela, que fica com o header de Pillarton. A placa oeste
  (3,19) fica por isso na zona de Pillarton, como script 014 do overlay `0197` (banco 346, fala 18).
- A cerca de flores, a areia com pedras, a lagoa e o mato vêm do GBA tile a tile, sem metatile novo.

**Eventos** (zona `0733`; script de nível vazio e itens no `0734`; overlay `scr_seq_0216_R25.s`; textos no banco 363):
- Ren, Mika, Sayo e Hana lutam pela visão (treinadores 504, 478, 502 e 496 do `0100`), nos quatro primeiros
  treinadores da Route 25.
- Placas: a leste e o santuário, nos scripts 005/006 (eram do Eusine).
- Itens: o Twisted Spoon (bola da Route 25), o PP Up e o Revive (bolas da Route 9, fora de Lunia).
- Sai o resto da Route 25:
  - os outros treinadores, a Misty, o Suicune, o Eusine e a árvore de corte;
  - o gatilho e a porta da casa do Bill. O gerador ganhou `tirar_warps`.
- Nome "Route 6" e os encontros do GBA (`ENCDATA_R25_ROUTE_25`).

**Teste:** `qa_route6.py` 12/12, numa ROM com as provas `visual` e `porygon`. A prova agora dá também a 4ª insígnia,
que abre o portão leste.
- Pillarton → Route 6 pelo portão, e a volta.
- Os quatro treinadores.
- As três placas.
- Os três itens.

Varredura visual: 20 capturas.

**Próximo:** Serenia.

## Serenia (01/12), etapa 1: mapa, santuário e portas

**Mapa.** PalmSerenia (44×40) à direita da Route 6 (origem GBA (114,363), (176,384) no desenho). A estrada da Route 6
continua na de Serenia.
- **Header:** o de Cerulean (T04, área 13): a mesma área da Route 6, sem emenda de textura na divisa. Doadores: os
  blocos de Cerulean (141-144) e o 146 da Route 25, para o mato alto da ponta leste da Route 6.
- **Célula (5,12):** tem metade da Route 6 e metade de Serenia, 16 colunas cada. Fica com Serenia (`headers_celula`),
  porque o Centro, o Mart, duas casas, a placa da cidade e a senhora estão nela.
  - A Hana, a placa leste e o PP Up da Route 6 vão para a zona de Serenia. A placa leste é o script 016 do overlay
    `0758`.
  - O mato da ponta leste da Route 6 nessa célula fica sem encontros.
- **Construções** (lista 12, a de Cerulean):
  - Centro e Mart;
  - o ginásio de Cerulean (`hd_gym`, 0x11C) para o da Jade;
  - a casa de Cerulean (`hd_h01`, 0x114) para as três casas.

  As caixas vêm do cabeçalho do nsbmd, e as portas foram medidas nos objetos de Cerulean contra os warps. O tanque de
  pedra vira água por dentro.
- **Água (resolvido na rodada da Route 7):** o tanque e a lagoa saíam brancos. O `nsbmd.compose` pega cada material
  de um doador que o desenha. Quando nenhum desenha, ele pega o primeiro que só o lista, e esse material não tem
  textura ligada (registro de 0x2c bytes). Na área 13, só o bloco 149 da Route 25 desenha o mar (`sea_on`/`sea_un`).
  Ele entrou nos doadores de Serenia (header 52), e a água sai azul.

**Eventos** (overlay `scr_seq_0758_T04.s`, 17 scripts; zona `0735`; include e script de nível no `0736`; textos no
banco 467):
- **O santuário, como no GBA:**
  - a Jade (lider) conta da ilusão;
  - depois disso, as três pedras de ilusão do corredor das sebes somem ao toque, e antes delas são firmes (objetos
    novos 8-13);
  - o fragmento no alto vai para o altar do tanque: o ginásio abre e a Jade sai (`FLAG_HT_SERENIA_DONE`).
- **A porta do ginásio** fica fechada antes do santuário, com a fala da porta trancada, como em Pillarton.
- **O portão norte (Route 7)** abre com a 5ª insígnia (`BADGE_STORM`). A Route 7 ainda não existe.
- O jardineiro dá o EEVEE (nível 30) depois do santuário (`FLAG_HT_GIFT_EEVEE`). A senhora, a menina, o guarda do
  ginásio e as placas (cidade, ginásio, fonte) têm as falas do GBA.
- **Portas:** Centro, Mart, ginásio e três casas de Cerulean. Saem a quarta casa e a caverna, os dois últimos warps
  (`tirar_warps`), e com isso os ids dos outros não mudam.
- **Fica de fora** a LAU, o ESPEON da Jade: o HGSS não tem sprite parado de ESPEON. A fala de abertura da Jade ainda
  fala com ela.
- **Flags novas.** Duas são as de presente da Whitney e do Bill, cujos scripts já são overlays do Hollowtide. As outras
  livres eram de diploma da Pokédex, que o jogo pode ligar sozinho.

**Teste:** `qa_serenia.py`, numa ROM com as provas `visual` e `porygon`: 18 casos e o santuário numa sessão.
- A Route 6 leva a Serenia e a volta.
- As cinco portas, o ginásio fechado e o portão norte.
- As placas, o altar vazio, os NPCs e a pedra firme.
- Numa sessão: a Jade, as três pedras, o fragmento, o altar e o ginásio aberto.

Varredura visual: 20 capturas.

**Próximo:** etapa 2, o ginásio da Jade.

## Serenia (01/12), etapa 2: o ginásio da Jade

**Interior:** o ginásio de Cerulean (mapa 427, `T04GYM0101`), onde a porta da cidade já levava. O conteúdo é o do
`PalmJadeGym` do GBA. Arquivos: overlay `scr_seq_0760_T04GYM0101.s`, zona e script de nível vazio no `0737`, textos
no banco 469.
- **Jade** (treinador 481) fica no lugar da Misty. Dá a 5ª insígnia e a TM29 Psychic, como no GBA (a TM29 do HGSS já é
  Psychic).
  - A insígnia é a Serenity Badge na vaga da Storm Badge, a que o portão norte de Serenia confere.
  - A vitória fica em `FLAG_HT_DEFEATED_JADE`, na flag da TM23 da Jasmine, cujo script já é overlay do Hollowtide.
- **Treinadores:** os três do GBA (495, 474, 402) lutam pela visão, no corredor da direita. É o caminho a pé: a piscina
  do meio só se atravessa nadando.
- O guia tem a fala do GBA, sem as frases dos espelhos e das portas.
- **Adaptações:**
  - o quebra-cabeça dos espelhos e portas do GBA não foi portado;
  - saem as nadadoras, o Rocket, a máquina e as falas das estátuas. As estátuas de Cerulean ficam no mapa como
    modelos, sem fala, porque o GBA não tem estátua;
  - a fala de abertura da Jade fala dos espelhos e da LAU, como no GBA.

**Teste:** `qa_serenia_ginasio.py` 6/6, numa ROM com as provas `visual` e `porygon`:
- a saída leva à frente da porta em Serenia;
- o guia fala;
- os três treinadores lutam;
- numa sessão só, a Jade fala, luta e dá a insígnia e a TM. A captura confirma a insígnia e a TM.

**Próximo:** etapa 3, os interiores de Serenia.

## Serenia (01/12), etapa 3: interiores com os NPCs do GBA

As portas de Serenia levam aos interiores de Cerulean, onde a porta da cidade já levava. No GBA elas levam aos
interiores de Fortree. Cada NPC de Cerulean que tem par no GBA fala a fala do GBA, nas posições do HGSS. Textos nos
bancos 470, 468, 471 e 473; zonas no `0738`.
- **Centro:** o senhor e o homem. O garoto do PokéNav fica de fora: a sala só tem dois NPCs livres.
- **Mart:** a moça do Super Repel e a menina. Ficam de fora o garoto da Rare Candy e o 2º balcão de Cerulean, porque
  o GBA tem um vendedor só.
- **Casa 1:** a especialista. Ficam de fora a troca do PLUSLE e o ZIGZAGOON.
- **Casa 2:** fica vazia. Os dois NPCs do GBA são o jogo da moeda da TM Hidden Power e o tutor do Sleep Talk, e saem
  os três NPCs de Cerulean.
- **Casa 3:** o colecionador (que fala do Steven) e o garoto.
- **Textos de Hoenn:** o GBA não editou estes interiores, e as falas citam o Safari Zone, o Record Corner, o Steven e
  outras coisas de Hoenn. Entram como estão, pelo critério de Pillarton e Tradepost, e ficam marcados para o diretor.
  Decidido em 02/12: ficam como no GBA.

**Teste:** `qa_serenia_interiores.py` (o laço do `qa_tradepost_interiores`), numa ROM com as provas `visual` e
`porygon`.

## Route 7 (01/12)

**Mapa.** PalmRoute07 (36×56) acima de Serenia (origem GBA (132,307), (194,328) no desenho), na ligação "up" do GBA
com deslocamento 18. A estrada de baixo encaixa no portão norte de Serenia.
- **Header:** o da Route 9 (área 13). Doadores: os blocos da Route 9 (137-139) e o 148 da Route 25, que tem a borda
  da lagoa (`pond_line`).
- O círculo de pedra (o Moon Circle) vem do GBA com a elevação dele: paredes e a escada.

**Eventos** (zona `0739`; include e itens no `0740`; overlay `scr_seq_0190_R09.s`; textos no banco 340):
- Henry, Connie, Celia e Colin lutam pela visão (456, 419, 415, 418), nos treinadores da Route 9. Os outros dois e as
  árvores de corte saem.
- Placas: a sul, a norte e a do Moon Circle.
- Itens: a Moon Stone, a Pixie Plate e a Mystic Water. Vêm das bolas da TM91 e do Full Restore da Route 9 e do HP Up da
  Route 4 do HGSS.
  - As bolas da Max Potion e da Light Clay da Route 9 já são o PP Up e o Revive da Route 6 e de Serenia: mesmo script,
    mesma flag. Aqui ficam escondidas.
- Nome "Route 7" e os encontros do GBA (`ENCDATA_R09_ROUTE_9`).
- **Ferramenta:** o `mover` aceita zona sem `warp_events`.

**Água da lagoa (resolvido):** a causa é a mesma de Serenia. Nenhum doador desenhava o mar, e o `nsbmd.compose`
pegava um material sem textura ligada. O bloco 149 da Route 25 entrou nos doadores (header 17), e a lagoa sai azul.
- O que não resolvia, e por quê:
  - trocar o header (Route 9 ou Route 24): o header não entra na conta;
  - pôr a água da Route 25 primeiro: os blocos 146-148 só listam o mar, e só o 149 o desenha.
- Captura de conferência: o tanque e a lagoa de Serenia, a lagoa da Route 7 e a água da Route 6, todos azuis.
- Regra para as próximas áreas: todo material de água precisa de um doador que o **desenhe**.

**Teste:** `qa_route7.py` 11/11 (ROM com as provas `visual` e `porygon`):
- a Route 7 leva a Serenia a pé;
- os quatro treinadores. O `andar` espera mais, porque a Celia anda 4 tiles antes de falar;
- as três placas;
- os três itens.

Varredura visual: 21 capturas.

**Próximo:** Horizon (ao norte da Route 7) e a Route 13 (a leste).

## Horizon (01/12) — etapa 1

**Mapa.** PalmHorizon (56×44) acima da Route 7 (origem GBA (122,263), (184,284) no desenho), na ligação "up" do GBA
com deslocamento −10. A estrada de baixo encaixa na de cima da Route 7.
- **Header:** o de Celadon (T07, área 15). É uma cidade com ginásio, e a lista de construções 14 tem a Celadon Mansion
  (o Star Pavilion). O ginásio de estufa da Erika serve à líder de Fada.
- **Doadores:** os blocos de Celadon (170-173) e o 174, da área 15. Os de Celadon só desenham a lagoa (`pond_*`); o
  174 é o único da área que desenha o mar, o material do lago.
- **Células:** Horizon ocupa as células 5-7 × 8-10. A linha 10 (y 36-43 do GBA) fica com o header da Route 7 nas
  células (6,10) e (7,10), onde a Route 7 tem mais tiles. A célula (5,10) é só de Horizon.
- **Construções** (caixas do cabeçalho do nsbmd; portas e `dtile` medidos no Celadon do HGSS):
  - Centro (`pc`) e Mart (`fs`);
  - o ginásio de Celadon (`ta_gym`, 0xF5) para o da Chelsia;
  - a casa de Kanto (`kn_h01`, 0x29) para as três casas;
  - a Celadon Mansion (`ta_mansion`, 0xF4) para o Star Pavilion. A porta fica atrás de um patamar, como no GBA;
  - a loja de departamentos de Celadon (`ta_depart`, 0xF2) para a estação de controle do lago. É o único prédio da
    lista com a largura da planta do GBA (7 colunas) e a porta no meio.

  A estação e o Star Pavilion ficam com a porta bloqueada até a etapa 2.
- **Vista da Route 7:**
  - As casas, a porta delas, o ginásio e os postes entram na lista 12 (a da Route 7), porque são vistos de lá.
  - A calçada de Celadon entra no conjunto de texturas de chão da área 13. É a textura do material `road01` nos blocos
    de Horizon. Sem ela, o caminho ficava branco visto da Route 7: o HGSS carrega só o conjunto de chão da área do
    header em que o jogador está.
  - **Ferramenta nova:** `texturas_area` no `land.json`, aplicada pelo `mapa_global.py`. Copia texturas e paletas de
    chão de um conjunto `a/0/4/4` para outro.

**Eventos** (overlay `scr_seq_0785_T07.s`, 19 scripts; zona e saídas dos interiores no `0741`; script de nível vazio
no `0742`; textos no banco 491):
- **A Chelsia**, na beira do lago, conta da cheia e vai para a estação. `FLAG_HT_HORIZON_CHELSIA_MET` destranca a porta
  da estação.
  - O PIPLUP fica de fora: o HGSS não tem sprite parado de PIPLUP. O grito e a fala dele ficam na cena.
  - A barreira de cerca que o GBA põe na beira do lago até o fim do evento não foi portada.
- **NPCs do GBA:** o senhor, o pescador, o astrônomo, a menina, o operário e o guarda do ginásio. Ficam nos objetos de
  Celadon; os outros saem.
- **Placas:** a da estação, a do Star Pavilion (muda depois do lago) e a do ginásio.
- **Gatilhos**, que mostram a fala e devolvem o jogador um passo:
  - a estação, trancada até a Chelsia;
  - o portão norte (Route 8), aberto com a 6ª insígnia (a vaga da Mineral Badge);
  - o Star Pavilion e a porta do ginásio, fechados até o lago (`FLAG_HT_HORIZON_DONE`).
- **Na zona da Route 7** (a faixa de baixo cai nas células dela): a casa 3, a mulher do jardim e a placa da cidade.
  Os scripts 003-004 vão para o overlay da Route 9.
- **Warps:** os 7 de Celadon ficam, e os ids dos interiores não mudam.
  - O Centro é o de Celadon.
  - O Mart é o de Fuchsia, porque Celadon só tem a loja de departamentos.
  - As casas 1 e 4 são a R0501 de Celadon e a R0601 de Fuchsia. A casa 3 é a R0401 de Fuchsia.
  - Os warps da loja de departamentos e do cassino ficam nas portas bloqueadas da estação e do Star Pavilion.
  - O do ginásio ainda leva ao interior do de Celadon (o do Nevard), atrás da porta fechada. A etapa 2 escolhe o
    interior do ginásio da Chelsia.
- **Flags:** o `flags.py` escolheu de novo as flags de certificado. Foram trocadas à mão por duas sem uso:
  - `FLAG_GOT_TM19_FROM_ERIKA`, que só o ginásio de Celadon usava, hoje o do Nevard;
  - `FLAG_GOT_TWISTEDSPOON_FROM_TUSCANY`, de um script de Goldenrod trocado.

  O conjunto de flags livres de Kanto acabou.
- Nome "Horizon City" (`MAPSEC_CELADON_CITY`). O GBA não tem encontros em Horizon.

**Teste:** `qa_horizon.py` 23/23 (ROM com as provas `visual` e `porygon`):
- a Route 7 leva a Horizon a pé e a volta;
- as cinco portas (Centro, Mart e três casas);
- os quatro gatilhos e as quatro placas;
- os sete NPCs;
- numa sessão só: a Chelsia fala e some, e a porta da estação deixa de devolver o jogador.

Varredura visual: 16 capturas de Horizon e 12 da Route 7.

**Próximo:** Horizon etapa 2 (o evento do lago: a estação, o laboratório debaixo d'água e o ginásio da Chelsia).

## Horizon (01/12) — etapa 2: o evento do lago e o ginásio da Chelsia

**Estação do lago** (GBA `PalmLakeStation`) no Rocket Hideout B1F de Mahogany (`MAP_D35R0102`). A planta do GBA é a
do Aqua Hideout; o B1F é a base do HGSS com corredores e máquinas.
- A porta da estação em Horizon passou a ser de verdade: o warp do cassino de Celadon (id 3) leva ao B1F. A escada de
  entrada do B1F leva de volta à porta.
  - A escada do HGSS dá um passo na direção dela ao chegar, então o jogador sai no degrau ao lado da porta (6,15).
- **Eventos** (overlay `scr_seq_0089_D35R0102.s`; zona e script de nível vazio no `0743`; textos no banco 112):
  - a Chelsia perto da entrada, escondida depois do lago;
  - os três recrutas da Team Palm (441-443) lutam pela visão;
  - os amplificadores (Sim/Não) são placas novas nos armários e numa máquina da sala do meio;
  - o MARILL e o PSYDUCK presos em redes (sprites parados do HGSS);
  - o terminal é o computador do HGSS. Com os amplificadores desligados e os POKéMON soltos, ele mostra o registro e
    liga `FLAG_HT_HORIZON_DONE`: o lago volta, o ginásio e o Star Pavilion abrem.
- **Fica de fora:** o LOTAD, porque o HGSS não tem sprite parado dele (o terminal pede os dois que ficam), e o PIPLUP.
- **Sai do HGSS:** as estátuas de Persian, o alarme, o piso elétrico (22 gatilhos), os itens e a escada para o B2F
  (o último warp).
- **Flags:** cinco flags sem uso, de scripts de Johto já trocados (Dawnmere e Harvestvale). O conjunto de Kanto acabou.

**Ginásio da Chelsia** (GBA `SootopolisCity_Gym`) no interior do ginásio de Pewter (`MAP_T03GYM0101`), porque o de
Celadon já é o do Nevard. O warp do ginásio em Horizon (id 5) leva até lá.
- A Chelsia (464) dá a 6ª insígnia, na vaga da Mineral Badge, a mesma que o portão norte de Horizon confere.
- ~~TM pendente do diretor~~ (decidido em 02/12, ver "TMs do GBA" no fim): a Chelsia dá a TM127, trocada para Dazzling
  Gleam, com a fala inteira do GBA.
- Os treinadores A, B e C (403, 423, 414) lutam pela visão. Dois estão nos objetos de Pewter e o C é objeto novo.
- O guia, sem as frases das estrelas de gelo: o quebra-cabeça do GBA não foi portado. As estátuas falam com o nome do
  jogador depois da insígnia.
- "Venceu a Chelsia" é a própria insígnia (`check_badge`): sem flag nova.

**Teste:**
- `qa_horizon_estacao.py` 7/7: a saída, a Chelsia, o terminal antes, os três recrutas, e o evento inteiro numa sessão
  (amplificadores, redes e terminal, depois de volta a Horizon).
- `qa_horizon_ginasio.py` 7/7: a saída, a estátua, o guia, os três treinadores e a Chelsia (luta, insígnia e a fala
  de depois).

**Correção na regressão (Tradepost):** a artesa do Mart e a viajante 2 da estação andavam pela sala, como os NPCs
do HGSS. Com a ROM nova, o passeio delas mudou e o teste não as achava. A viajante também não atendia de baixo.
- No GBA as duas ficam paradas olhando para a esquerda (ExpertF do Mart de Verdanturf e `Palm250_TradTraveler2`).
  Agora ficam assim também (zonas `317_T06FS0101` e `357_T11R0601`).
- O mesmo nos interiores de Ferralia: a menina da casa 2, o andarilho da casa 1 e a senhora da casa 3 andavam pela
  sala e ficam parados como no GBA (casas de Rustboro: FACE_UP, FACE_DOWN, FACE_LEFT). Ferramenta: `PARADOS` no
  `ferralia_interiores.py` (`0720`).
- Varredura dos outros interiores com NPCs que ainda andavam (faixa de movimento > 0): o garoto do Mart de Tradepost,
  o garoto e a mulher do Centro de Pillarton, o senhor do Mart de Pillarton e os dois do Centro de Serenia
  (`LOOK_AROUND` no GBA, que só vira no lugar). Todos ficam parados, virados como no GBA.
- O teste espera um tempo diferente em cada tentativa: o estado salvo é o mesmo, então a mesma espera repetia o mesmo
  passeio.

**Ficou para a etapa 3:** o Star Pavilion e os NPCs do GBA nos interiores (Centro, Mart e casas).

## Horizon (02/12) — etapa 3: o Star Pavilion e os interiores

**Star Pavilion** (GBA `PalmStarPavilion`) na Celadon Mansion 1F (`MAP_T07R0201`). A porta de Horizon passou a ser
de verdade (o warp 1 de Celadon); o gatilho na frente dela segue devolvendo o jogador até o lago.
- **NPCs:** os cinco do GBA. Os 4 objetos de Celadon (a senhora e três Pokémon) viram o atendente perto da escada, a
  guia na entrada, o astrônomo e o garoto diante dos quadros. A visitante entra como objeto novo.
- **Exposições:** placas novas. Os quadros da parede de cima são a Lanterna, a Coroa, o PIPLUP, as Gêmeas, o Espelho
  do lago e o Andarilho. Na lateral do bloco da escada ficam a luneta, a tábua de pedra e a Moon Stone.
- **Sai do HGSS:** a placa de Celadon, a escada para o 2º andar e a porta dos fundos. O GBA não tem andar de cima.
- Overlay `scr_seq_0796_T07R0201.s` (15 scripts), zona no `0745`, textos no banco 501.

**Interiores** (falas do GBA nos interiores que as portas de Horizon já usavam):
- **Centro** (o de Celadon): a mulher e a menina. O homem de óculos sai.
- **Mart** (o de Fuchsia): a mulher, o rapaz e o marinheiro. O marinheiro ocupa o balcão especial, porque o GBA tem
  um balcão só; ganha um script novo no overlay `0808`.
- **Casa 1** (a R0501 de Celadon): o homem e a mulher. O terceiro sai.
- **Casa 3** (a R0401 de Fuchsia): o pescador da SUPER ROD do Emerald, com as falas do GBA (o GBA não editou esta
  casa). Sem flag nova: ele confere se a vara já está na bolsa (`hasitem`). Overlay `0813`.
- **Casa 4** (a R0601 de Fuchsia): a mulher e o garoto. O garoto fica no objeto do 1º AIPOM, sem o grito (overlay
  `0814`); os outros AIPOM saem. O SKITTY fica de fora: o HGSS não tem sprite parado dele.
- **NPCs que andam no GBA ficam parados:** o garoto do pavilhão, o rapaz e o marinheiro do Mart, o homem da casa 1 e
  o garoto da casa 4. O objeto do HGSS no lugar deles não anda, e o teste fica determinístico.

**Teste:** `qa_horizon_interiores.py` 20/20:
- os 18 casos de fala (pavilhão, Centro, Mart e casas 1 e 4);
- a saída do pavilhão;
- o pescador: a oferta e, falando de novo, a fala de quem já tem a vara.

**Próximo:** a Route 13 (a leste da Route 7) e a Route 8 (ao norte de Horizon).

## Route 13 (02/12)

**Mapa:** GBA `PalmRoute13` (40×32), à direita da Route 7 (ligação "right", deslocamento 8): origem (168,315) do GBA,
(230,336) no desenho. Header da Route 24 (R24, área 13, a mesma da Route 7); doadores iguais aos da Route 7 (137-139
da Route 9, 148 e o 149 da Route 25, que desenha a água das lagoas).

**Células:** 26 das 40 colunas caem na coluna de células 7, que também tem as 6 últimas colunas da Route 7.
- A célula (7,10) fica com o header da Route 7 (`headers_celula`): o Colin, treinador da Route 7, está nela. A placa
  oeste e a Spell Tag da Route 13, que caem nessa faixa, ficam na zona da Route 7 (script 005 novo no overlay 0190,
  texto 340/5). A placa é lida de baixo, da estrada na célula (7,11), e o HGSS só carrega os eventos do header em
  que o jogador está. Por isso ela entra também na zona da Route 24, com o script 000 do overlay novo
  `scr_seq_0215_R24.s` e o texto 362/0.
- A célula (7,11) fica com o header da Route 13. A bola da Pixie Plate da Route 7 (32,30) cai nela e vai para a zona
  da Route 24.
- Na faixa de grama da Route 13 que fica na célula (7,10), os encontros são os da Route 7.

**Eventos (zona 025_R24, patch 0746):**
- Os três NPCs da Route 24 (os dois da ponte e o Rocket) viram a Luna, o Kaio e o Raul, que lutam pela visão
  (`TRAINER_PALM_ROUTE13_*`, ids 479, 425 e 434 do 0100).
- Sprites das classes mais próximas do HGSS: Medium (`SPRITE_ITAKO`) para a Hex Maniac, Psychic (`SPRITE_MYSTERY_2`)
  e Hiker (`SPRITE_MOUNT_2`).
- Sai o gatilho do Rocket e o script de nível da Route 24 (0747).
- Itens nos scripts de bola da Route 44, fora de Lunia (0747 troca os itens): Spell Tag, Dusk Stone e Big Mushroom.
- Encontros: tabela do GBA na `ENCDATA_R24_ROUTE_24` (`map_bindings.json`). Nome do lugar: `MAPSEC_ROUTE_24` →
  "Route 13".

**Teste:** `qa_route13.py`:
- a ida a pé até a Route 7;
- os três treinadores: o caso passa quando a batalha começa. O time do save de teste perde para a Luna e para o Raul;
  o teste do ginásio de Horizon usa o mesmo critério;
- a placa oeste;
- os três itens.

O `qa_route7.py` continua lendo a Pixie Plate da mesma posição.

**Pedras soltas na grama (correção no gerador):**
- A pedra de um tile do GBA (metatile 0x0E2) no meio da grama virava parede invisível sem modelo: 4 tiles na Route 13,
  8 na Route 7 (inclusive o anel do Moon Circle), 2 em Serenia e 2 em Pillarton.
- Agora ela vira um bloco de rocha um tile acima do chão, como as pedras de Breezeport (`rochas_soltas` em
  `gba2grade.py`).
- A colisão não muda: o tile já era bloqueado.

## Route 8 (02/12)

**Mapa:** GBA `PalmRoute08` (34×48), acima de Horizon (ligação "up", deslocamento 36): origem (158,215) do GBA,
(220,236) no desenho. Header da Route 7 de Kanto (R07, área 15, a mesma de Horizon). Doadores: o bloco 169 da Route 7
de Kanto (penhasco, rampa, mato e árvores) e os de Celadon (170-173).

**Patamares:** o GBA desenha a rota plana, com três paredões de montanha e uma escada em cada. No DS cada escada sobe um
nível (`TERRACOS`): a rota vai do nível 1, na divisa com Horizon, ao 4, no alto. A Passway Village, quando entrar, vai
precisar ficar no nível 4.

**Células:**
- A célula (6,8) tem mais tiles de Horizon (as 4 linhas de árvores do topo) do que da Route 8. Ela fica com o header da
  Route 8 (`headers_celula`), porque a Never-Melt Ice da Route 8 está nela.
- As 4 linhas de cima de Horizon nas células (6,8) e (7,8) ficam com o header da Route 8. O gatilho do portão norte de
  Horizon (Horizon 52,1) saiu da zona de Celadon e foi para a da Route 7 de Kanto (script 003 do overlay novo).

**Mar além dos mapas:** o mar de Breezeport descia pela quina sudeste até a coluna 287 e aparecia nas laterais da
Route 8. A leste, ele agora vai só até uma célula além do mapa. O resto do desenho não mudou.

**Árvores fora dos mapas (correção no gerador):**
- As árvores sem mapa ficavam no nível 1. Ao lado de um mapa alto, como o patamar de cima da Route 8, saíam como uma
  faixa vazia lá embaixo, com as copas soltas.
- Agora elas pegam a altura do mapa mais perto, até 8 tiles. A mesma borda melhora em volta de Ferralia, do alto da
  Route 3 e de Pillarton.
- Só mudam as alturas, nenhum tile.

**Eventos (zona 012_R07, patch 0748):**
- Os quatro treinadores do GBA entram como objetos novos: o Alan, o Kiyo, a Cora e o Auron (ids 400, 468, 421 e 408 do
  0100). Sprites: Hiker (`SPRITE_MOUNT_2`), Black Belt (`SPRITE_GSFIGHTER`) e, para os Expert, os Ace Trainer
  (`SPRITE_GSWOMAN3`, `SPRITE_GSMAN3`).
- Itens: a bola da Route 7 de Kanto e duas da Route 45 (0749 troca os itens): Ice Stone, Never-Melt Ice e Hyper Potion.
- Placas: a da Route 7 de Kanto vira a placa sul; o mirante do lago e a placa norte são novas. Overlay
  `scr_seq_0186_R07.s`, textos no banco 336.
- Os warps para a casa de portão de Saffron saem.
- Encontros: tabela do GBA na `ENCDATA_R07_ROUTE_7`. Nome do lugar: `MAPSEC_ROUTE_7` → "Route 8".

**Teste:** `qa_route8.py`:
- a ida a pé até Horizon e o portão fechado visto de Horizon;
- uma escada entre patamares;
- os quatro treinadores: vale a batalha começar;
- as três placas e os três itens.


**Regressão 54 (26/26).** Dois testes de Horizon foram ajustados, sem mudança no jogo:
- `qa_horizon`, portão norte: o gatilho agora fica na zona da Route 8, então o jogador é devolvido no header 15 (Route 8), não mais no 55 (Horizon). O teste aceita os dois, com a fala e o jogador ao sul do portão.
- `qa_horizon_ginasio`, Chelsia: o time do save de teste é fraco, e o resultado da luta muda com o estado do emulador, que muda a cada ROM nova. Nesta ROM ele perdeu e voltou para casa (mapa 63). Se o jogador desmaiar, o teste repete a luta até 3 vezes, esperando um número diferente de quadros antes de falar com ela.

## Passway Village (02/12) — etapa 1

**Mapa:** o GBA `PalmPassway` (36×32) fica acima da Route 8, numa ligação "up" com deslocamento 2. A origem é
(160,183) no GBA e (222,204) no desenho.

**Header:** `MAP_R16R0301`, o trecho da Route 16 a oeste do portão. Ele é da área 15, a mesma da Route 8 e de Horizon.
A área 15 só tem três headers no mundo: R07, T07 e este. Com ele, a vila usa a lista de construções 14 (Centro, Mart e a
casa de Kanto) e as mesmas texturas da Route 8, sem emenda na divisa.

**Ajuste no arm9 (patch 0750, `armips/asm/hollowtide_cabecalhos.s`):**
- O header original aponta para o banco de textos 3, que guarda as falas de golpes das batalhas. Ele passa a apontar
  para o banco 354, o da Route 16, que o jogador não alcança.
- A música de dia e de noite vira `SEQ_GS_T_HIWADA` (1021), a de Azalea.
- O script de nível do header foi esvaziado (0752). Sem isso, ele rodaria o script 000, que agora é o do guardião.
- O 0750 cria um arquivo novo no hg-engine. O `build.sh` agora também limpa `armips/asm`; sem isso, a build seguinte
  achava o arquivo da anterior e o patch falhava.

**Níveis:**
- A vila fica no nível 4 (`ALTURA_BASE`), o mesmo do patamar de cima da Route 8.
- O largo de cima, atrás do paredão com a escada do guardião, fica no nível 5 (`TERRACOS`). A escada vira rampa.
- A fonte termal do GBA (25-30, 4-8) vira água no nível 4.

**Construções:**
- Centro (4,13), com porta em (5,16).
- Mart (10,13), com porta em (11,16).
- Três casas de Kanto, com portas em (23,15), (23,24) e (5,23).
- Os interiores são os de Lavender:
  - Centro → `T05PC0101`;
  - Mart → `T05FS0101`;
  - casas 1, 2 e 3 → `T05R0201`, `T05R0301` e `T05R0401` (a casa 3 passou para `T03R0601` na etapa 2).
- Cada saída volta para a porta certa da vila.

**Células:** as linhas de baixo da vila (y 20-31 do GBA) caem na linha 7 de células, que é da Route 8. Por isso ficam na
zona 012_R07: as casas 2 e 3, a placa da cidade e o menino. A placa da cidade e o menino são os scripts 004 e 005 do
`scr_seq_0186_R07.s`.

**Eventos (zona 377_R16R0301, patches 0751 e 0752, overlay `scr_seq_0208_R16R0301.s`, banco 354):**
- NPCs do GBA:
  - o guardião da escada (`SPRITE_GSMAN2`, no lugar do Cut da zona);
  - o observador (`SPRITE_GSOLDMAN1`);
  - o viajante (`SPRITE_CAMPBOY`);
  - o operário (`SPRITE_MOUNT_2`);
  - a banhista (`SPRITE_WOMAN2`).
- Placas: o mural e a placa da trilha.
- Fonte termal: falar com a água pergunta se o jogador quer descansar. Se ele aceitar, a tela escurece, o time é curado
  e toca a fanfarra.
- Escada do guardião: fica sempre fechada. Um gatilho em (17,9) mostra a fala e devolve o jogador um passo. No GBA ela
  abre no pós-jogo, mas a flag desse pós-jogo ainda não existe no DS.
- Os warps para os portões da Route 16 saem.
- Nome do lugar: `MAPSEC_ROUTE_16` → "Passway Village". A Route 16 de Kanto, que divide esse mapsec, não é alcançável.

~~**Fica para a etapa 2:** os NPCs dos interiores do GBA (`Palm182_*`). Os interiores ainda têm os NPCs de Lavender.~~
Feito na etapa 2 (abaixo).

**Teste:** `qa_passway.py`, com 20 casos:
- a ida e a volta a pé com a Route 8;
- as cinco portas;
- a saída do Centro e a da casa 2, que voltam para a porta certa;
- a escada fechada;
- as quatro placas;
- os seis NPCs.

**Regressão 55 (27/27).** Nesta rodada, a regressão:
- passou a incluir o `qa_passway`;
- foi interrompida uma vez pelo limite de 2 horas e retomada pelos marcadores.

O `qa_pillarton` saiu sem imprimir resultado, uma falha de execução do emulador, já que as capturas saíram e o teste
parou no meio. Rodado sozinho na mesma ROM, ele passou em todos os casos.

## TMs do GBA no Tchum e na Chelsia (02/12)

Foi decidido por delegação do diretor (ver `DECISOES.md`).

**Patch 0753 (`data/MachineMoves.c` do hg-engine):**
- a TM106 (Drill Run) vira Bulldoze;
- a TM127 (Play Rough) vira Dazzling Gleam.

Essas TMs extras não aparecem em nenhum mapa. A lista de quem aprende cada TM é refeita na build pelo golpe
(`build_learnsets.py`), então a compatibilidade sai certa.

**Scripts:**
- O Tchum (`scr_seq_0778`) dá a TM106 depois da insígnia e diz a fala da TM do GBA (banco 485, mensagem 7).
- A Chelsia (`scr_seq_0752`) dá a TM127 entre a fala da insígnia e a fala da TM. As duas falas voltam inteiras.

**Testes:** `qa_pillarton_ginasio` e `qa_horizon_ginasio` agora guardam uma captura de cada caixa depois da luta (a
insígnia, o item e a fala da TM).

**Falas de Hoenn nos interiores de Pillarton e Serenia:** ficam como no GBA. Não há mais pendência.

**Regressão 56 (27/27).** Os ginásios do Tchum e da Chelsia passam com a TM e a fala. As caixas foram revisadas nas
capturas. A regressão foi interrompida uma vez pelo limite de 2 horas e retomada pelos marcadores.

## Passway Village (02/12) — etapa 2: interiores com os NPCs do GBA

**Qual porta leva a qual sala** (conferido nos `map.json` do GBA):

| Porta | Interior do GBA | Interior do DS |
|---|---|---|
| Centro (5,16) | `FallarborTown_PokemonCenter_1F` | `T05PC0101`, o de Lavender |
| Mart (11,16) | `FallarborTown_Mart` | `T05FS0101`, o de Lavender |
| casa 1 (23,15) | `PacifidlogTown_House1`, a pousada | `T05R0201`, a casa 1 de Lavender |
| casa 2 (23,24) | `SootopolisCity_House7`, a casa da anciã | `T05R0301`, a casa 2 de Lavender |
| casa 3 (5,23) | `PacifidlogTown_House4`, a casa da família | `T03R0601`, uma casa simples de Pewter |

**Por que a casa 3 mudou:** na etapa 1 ela era o teatro do Name Rater de Lavender (`T05R0401`), que não combina com a
casa de uma família. `T03R0601` é uma casa comum de Pewter, com cozinha e mesa, e nenhum patch a usava. A porta da vila
(zona 012_R07) e a saída da casa foram trocadas. O teatro volta a ser o original de Lavender, que não é alcançável.

**Eventos (patch 0754, gerado por `eventos_gba.py`):** as cinco zonas dos interiores saíram do 0751, que agora só tem
a vila. Os NPCs ficam nos lugares dos NPCs do HGSS, porque as salas são outras, e olham para o lado do GBA:
- **Centro:** a menina (`SPRITE_GSGIRL1`), a mulher (`SPRITE_WOMAN2`) e o alpinista (`SPRITE_GSOLDMAN1`), no lugar
  dos três NPCs de Lavender. Banco 477, mensagens 0-2.
- **Mart:** o homem (`SPRITE_GSMIDDLEMAN1`) e a mulher (`SPRITE_WOMAN2`). Banco 476, mensagens 0-1. O balcão especial
  sai, porque no GBA há um atendente só.
- **Pousada:** o estalajadeiro (`SPRITE_GSMAN1`) e a hóspede (`SPRITE_WOMAN3`); saem o PSYDUCK, o NIDORINO e o PIDGEY
  da casa de Lavender. Overlay `scr_seq_0771_T05R0201.s`: o estalajadeiro se apresenta e pergunta se o jogador quer
  descansar. Se ele aceitar, a tela escurece, toca a fanfarra da manhã, o time é curado e ele diz bom dia. Se recusar,
  ele diz que a porta está sempre aberta. Banco 478: mensagens 0 e 1, e as novas 5, 6 e 7.
- **Casa da anciã:** a anciã (`SPRITE_GSOLDWOMAN1`, no lugar da senhora) e a neta (`SPRITE_GSWOMAN1`, objeto novo com
  o script novo 001). Overlay `scr_seq_0772_T05R0301.s`, banco 479.
- **Casa da família:** a menina (`SPRITE_GSGIRL1`, no lugar do velho de Pewter), e o menino (`SPRITE_GSBOY1`) e a mãe
  (`SPRITE_WOMAN2`), objetos novos com os scripts novos 001 e 002. Overlay `scr_seq_0757_T03R0601.s`, banco 466.

**Ficam de fora:**
- O SKITTY do Mart, porque o HGSS não tem sprite parado dele (como o da casa 4 de Horizon).
- A tutora do Metronome do Mart, um tutor do Emerald (como os do Mimic e do Sleep Talk).
- As duas variantes da fala da hóspede, depois de Voltara e no pós-jogo, porque as flags dessas partes ainda não
  existem no DS. Por enquanto ela diz a fala base, que é a do momento da história em que o jogador chega.
- Os NPCs que andam no GBA (a mulher do Mart, a neta, a menina e o menino da família) ficam parados.

**Testes:**
- `qa_passway_interiores.py` (novo), com 14 casos: os 12 NPCs, o descanso da pousada (a pergunta, a tela escura e a
  fala da manhã) e a saída da casa da família, que volta para a porta da vila.
- `qa_passway.py` agora confere que cada porta leva ao interior certo, e não só a algum interior. Também ganhou a volta
  da casa 3. São 22 casos.
- As caixas de fala foram revisadas nas capturas.

**Regressão 57 (28/28).** Nesta rodada, a regressão:
- passou a incluir o `qa_passway_interiores`;
- foi interrompida uma vez pelo limite de 2 horas e retomada pelos marcadores.

## Route 9 (02/12)

**Desenho (`gba2grade.py`):** a Route 9 do GBA (`PalmRoute09`, o Iron Corridor, 48×36) entra inteira, tile a tile,
na área livre de cima do desenho, em (176..223, 32..67), nas células (5,1), (6,1), (5,2) e (6,2).
- A leste da Passway não há largura: a vila acaba no x 257 e a rota tem 48 de largura. Voltara, a leste da rota, vai
  para (224..283, 32..75), alinhada às células 7-8.
- Os trilhos do GBA (linhas 8 e 10) viram cercas. A subestação (`Palm190_SubstationDoor`) é o modelo `kn_chika`, a
  entrada do metrô de Kanto, com a caixa lida do nsbmd (MODELOS 0x122). As três pedras (20,22), (8,25) e (44,15) são
  pedras soltas, como nas rotas anteriores.
- Setas de warp no fim das estradas: (35,18) e (35,19) na Passway, e (0,18) e (0,19) na Route 9.

**Header:** `MAP_R10`, a Route 10 de Kanto (área 13, lista de construções 12).
- Ficam o banco de textos 341, a música 1053 (a mesma da Route 7) e o nome do lugar, que vira "Route 9" pelo
  `MAPSEC_ROUTE_10`.
- Doadores: o bloco 140 da Route 10 e os da área 13 (137-139 e 148-149).
- A cerca do gerador vira a `fence_a` da área (`substituir_por_header` "18"). Sem essa troca, a troca geral tirava a
  `fence_b` e os trilhos ficavam sem grade.
- O script de nível da Route 10 fica vazio (patch 0756).

**Eventos (patch 0755, gerado por `eventos_gba.py`):**
- **Treinadores:** Joseph (8,17), Drew (16,15), Heidi (30,14) e Fabian (42,16) são objetos novos, cópias de um
  treinador da Route 9 de Kanto. Usam os ids 462, 430, 455 e 435 do 0100, a visão do GBA (2, 1, 1, 1) e os sprites das
  classes do HGSS: Guitarist = `SPRITE_GSMAN2`, como o guitarrista do HGSS; Camper = `SPRITE_CAMPBOY_2`;
  Picnicker = `SPRITE_PICNICGIRL_2`.
- **Itens:** três bolas de outras rotas, com o item trocado no `scr_seq_0141` (patch 0756):

  | Item do GBA | Posição | Bola do HGSS usada |
  |---|---|---|
  | Magnet | (5,22) | Hyper Potion da Route 36 |
  | Thunder Stone | (33,16) | Revive da Route 45 |
  | Electric Seed | (36,26) | X Speed da Route 46 |

- **Placas:** as quatro do GBA (oeste, leste, subestação e a porta trancada), no overlay `scr_seq_0191_R10.s`
  (scripts 000-003; os 004-006 ficam vazios para os `.equ` do include). Banco 341, mensagens 0-3. A placa da subestação
  tem a última linha numa página própria; a rolagem do GBA era juntada às linhas de cima.
- **Saem:** o Lt. Surge e o Zapdos (escondidos), a placa e o item escondido da Route 10, os três warps (Rock Tunnel,
  usina e Centro) e o gatilho da usina.
- **Portão:** casa de portão `R07R0101` (zona 445), com as portas trocadas. A oeste (warp 1) leva à seta (35,18) da
  Passway, que é o warp 3 da zona `377_R16R0301`. A leste (warp 0) leva à seta (0,18) da Route 9, o warp 0 da Route 10.
  O guarda sai, porque as falas dele são da usina de Kanto e de Lavender.
- **Portões do GBA:** `Palm181_EastGate` e `Palm190_EastGate` não têm gatilho em nenhum mapa do GBA congelado, e a flag
  `FLAG_HT_PASSWAY_EAST_OPEN` nunca é ligada. A estrada é livre no GBA, então no DS também.
- **Encontros:** a tabela do GBA da Route 9 (Electrike, Blitzle, Shinx, Joltik, Helioptile, Luxio, Elekid, Nv. 42-45)
  substitui a da Route 10 (`map_bindings.json`, patch 0200).

**Testes:**
- `qa_route9.py` (novo), com 15 casos: Passway → portão → Route 9 e a volta, os quatro treinadores pela visão, as
  quatro placas e os três itens.
- As mensagens dos itens ("found a Magnet!", "Thunder Stone", "Electric Seed") e as placas foram conferidas nas
  capturas.
- A vista geral da rota foi revisada: cercas, estrada, mato, subestação e pedras.
- `check_construcoes.py`: ok. A lista 12 já tem o `kn_chika`.

**Regressão 58 (29/29).** Nesta rodada, a regressão:
- passou a incluir o `qa_route9`;
- foi interrompida uma vez por um reinício do container e retomada pelos marcadores.

## Voltara (03/12) — etapa 1

**Desenho (`gba2grade.py`):** Voltara do GBA (`PalmVoltara`, 60×44, tileset Rustboro) entra tile a tile em
(224..283, 32..75), a leste da Route 9 (ligação "right", deslocamento 0), nas células (7,1), (8,1), (7,2) e (8,2).
- Construções (MODELOS novos: `ya_gym` 0xFA, `ybc_h01` 0xFB, `ybc_h04` 0xFE, `ybc_slf` 0x101; portas e dtile medidos
  no Saffron do HGSS, com os objetos dos blocos 133-136 e os warps da zona 056_T11):

  | Prédio do GBA | Planta | Modelo do HGSS | Porta no DS |
  |---|---|---|---|
  | Escritórios do alto (portas trancadas) | (22..28, 2..6) e (34..39, 3..6) | `ybc_h04` | sem porta |
  | Estação | (22..30, 13..17) | `ybc_lnr` | (27,17), fechada |
  | Data Center | (44..53, 8..15) | `ybc_slf` (Silph Co.) | (48-49,16), fechada |
  | Centro / Mart | (8..11, 23..25) / (14..17, 23..25) | `pc` / `fs` | (9,25) / (15,25) |
  | Ginásio do Hoc | (38..43, 26..30) | `ya_gym` | (41,30), fechada |
  | Prédio alto da direita | (53..56, 23..29) | `ybc_h04` | sem porta |
  | Prédio grande de apartamentos | (2..8, 31..38) | `ybc_h04` atrás e `ybc_mmc` na frente | (4,38), trancada |
  | Casa 1 / Casa 2 | (14..18, 32..35) / (21..25, 32..35) | `ybc_h01` / `ybc_mmc` | (16,35) / (23,35) |

- O que sobra das plantas do GBA vira calçada. Os lampiões (base 0x21A do tileset Rustboro) recebem o poste de
  Goldenrod (`ko_light`), como em Ferralia.

**Header:** `MAP_T11`, Saffron (área 12, lista de construções 11).
- Ficam o banco de textos 529 e a música de Saffron. O nome do lugar vira "Voltara City" (`MAPSEC_SAFFRON_CITY`).
- Doadores: os blocos de Saffron (133-136), mais o 140 da Route 10 e os 137-139 da área 13. Os blocos de Saffron não
  desenham `road01`, `egrass` nem `fence_a`.
- Trilhos: `fence_b` → `fence_a` (`substituir_por_header` "59").
- Flores: a `flower01` vem do conjunto de texturas 13 (`texturas_area`). Sem ela, os canteiros ficavam brancos.
- Lista 11: `ko_light` acrescentado. Lista 12: `ko_light`, `ybc_h04`, `ybc_mmc` e `ybc_dor1`, porque a borda oeste de
  Voltara é vista das células da Route 9 (`check_construcoes.py`).
- O script de nível de Saffron fica vazio (patch 0758).

**Eventos (patch 0757, gerado por `eventos_gba.py`; scripts no overlay `scr_seq_0827_T11.s`, banco 529):**
- **NPCs:** os 7 primeiros objetos de Saffron viram os 7 do GBA:

  | NPC do GBA | Posição | Sprite do HGSS | Observação |
  |---|---|---|---|
  | Hoc | (27,18) | `SPRITE_GSMAN1` | some com `FLAG_HT_VOLTARA_DONE`; a fala liga `FLAG_HT_VOLTARA_HOC_MET` |
  | Operário | (12,20) | `SPRITE_WORKMAN` | outra fala depois de `FLAG_HT_VOLTARA_DONE` |
  | Cientista | (40,20) | `SPRITE_GSASSISTANTM` | |
  | Menina | (20,26) | `SPRITE_GSGIRL1` | parada (no GBA anda) |
  | Recruta da Team Palm | (49,17) | `SPRITE_ROCKETM` | some com `FLAG_HT_VOLTARA_HOC_MET` |
  | Guarda da saída sul | (32,40) | `SPRITE_POLICEMAN` | |
  | Velho | (50,37) | `SPRITE_GSOLDMAN1` | |

  O 8º NPC e os dois de dia da semana de Saffron saem.
- **Placas:** cidade (3,17), estação (31,17), Data Center (52,17), ginásio (36,30) e as três portas trancadas (25,6),
  (36,6) e (4,38). As seis placas de Saffron saem.
- **Gatilhos:**
  - (48,17): o recruta barra a porta do Data Center até o Hoc dar a missão.
  - (30-31,41): a saída sul (Route 10) só abre com a 7ª insígnia, a Glacier.
- **Portas:**
  - O Centro e o Mart usam os interiores de Viridian (`T02PC0101`, `T02FS0101`): os de Saffron já são os de
    Pillarton.
  - As casas usam as de Saffron. Na `T11R0801`, a escada para o andar de cima sai.
  - O Data Center e o ginásio ficam com os warps nos tiles das portas do GBA (`T11R0701`, `T11GYM0101`), ainda
    bloqueados.
  - Saem os portões de Saffron, a estação (o interior é o de Tradepost), o dojo e a casa de portão da Route 7 de
    Kanto (é a da Passway e da Route 9).
- Os NPCs dos interiores ficam para uma etapa seguinte (Palm192_*).

**Placas de Kanto (acabamento, todos os mapas com header de Kanto):** o `board_b` é a placa de Johto. Nas áreas de
Kanto ele sai como uma caixa de correio vermelha. As placas desses mapas passam a usar o `board_c`, a placa que os
blocos de Kanto usam:
- Tradepost, Route 5 e Pillarton;
- Route 6, Serenia, Route 7, Route 13 e Route 9;
- Horizon, Route 8 e Passway.

**Testes:**
- `qa_voltara.py` (novo), com 27 casos:
  - Route 9 → Voltara a pé e a volta;
  - as quatro portas e as saídas de volta para a frente de cada porta;
  - o ginásio fechado;
  - os sete NPCs;
  - as quatro placas e as três portas trancadas;
  - os dois gatilhos.
- Capturas revisadas: placas, flores, trilhos e os prédios vistos da Route 9.
- `check_construcoes.py`: ok.

**Regressão 59 (30/30).** Nesta rodada, a regressão:
- passou a incluir o `qa_voltara`;
- conferiu de novo as falas de todas as placas dos mapas de Kanto, com o modelo novo.

## Voltara (03/12) — etapa 2: o Data Center
**Porta:** a porta dupla (48-49,16) vira de verdade (`gba2grade.py`: `warp=True` e o ajuste do tile 49,16 para 'D').
Os warps 1-2 de Voltara levam ao warp 0 do saguão.

**Interior (patch 0759, gerado por `eventos_gba.py`; scripts nos overlays 0837 e 0838, bancos 537 e 538):**
- **Saguão da Silph (`T11R0701`, mapa 402) = PalmDataCenter1F:**
  - a recepcionista vira o recruta 1 (449, `SPRITE_ROCKETM`, em 20,7, visão 5 para a esquerda);
  - o guarda vira o recruta 2 (450, `SPRITE_ROCKETW`, em 6,3, visão 3 para a esquerda, até o elevador);
  - o Steven sai;
  - as telas (`Palm193_Screen`) ficam nas placas (5,2) e (17,2);
  - a saída leva ao warp 1 de Voltara; o elevador (3,2), ao 2º andar.
- **2º andar (`T11R0702`, mapa 403) = PalmDataCenter2F:**
  - o Vega (475, em 7,6, visão 2 para cima) vigia a saída do elevador;
  - relé 1: a máquina hexagonal da esquerda (placas 1,4 e 2,4);
  - relé 2: o console da esquerda (3,3 e 4,3);
  - relé 3: a máquina hexagonal da direita (12,4, só de baixo);
  - o log: o console da direita (10,3 e 11,3);
  - o Rotom: o aparelho em (4,6), escondido com `FLAG_HT_GIFT_ROTOM`;
  - os outros quatro aparelhos, o bebê e as cinco placas dos aparelhos saem;
  - o elevador volta ao saguão.
- **Scripts:**
  - relé: com o Vega de pé, ele está de guarda. Senão, pergunta (sim/não) e desliga. Com os três desligados, liga
    `FLAG_HT_VOLTARA_DONE`: o Hoc sai da praça, como no GBA.
  - Rotom: antes dos relés, preso; depois, `give_mon` Lv40 com apelido. Com a equipe cheia, ele espera.
  - Os scripts de nível dos dois andares ficam vazios.
- **Flags novas:** `FLAG_HT_VOLTARA_RELAY_1-3` e `FLAG_HT_GIFT_ROTOM`. `flags.py` ganhou a segunda faixa (`EXTRA`).

**Testes:**
- `qa_voltara_datacenter.py` (novo), com 12 casos e uma sessão:
  - a porta e a saída;
  - o elevador nos dois sentidos;
  - as duas telas;
  - os dois recrutas e o Vega lutam pela visão;
  - o relé de guarda, o log e o Rotom preso;
  - a sessão: vence o Vega, desliga os três relés, pega o Rotom (o aparelho some) e o relé 1 diz que já está
    desligado.
- A prova visual dá um Tyranitar Lv100 com Crunch. O Lv60 com Thrash perdia para os times Lv42-45.

**Regressão 60 (31/31).** Nesta rodada, a regressão:
- passou a incluir o `qa_voltara_datacenter`;
- foi retomada pelos marcadores depois de um reinício do container, sem repetir os testes que já tinham passado.

## Voltara (03/12) — etapa 3: o ginásio do Hoc
**Porta (`gba2grade.py`):** a do ginásio (41,30) vira warp (`warp=True`). O warp 3 de Voltara leva à entrada do
ginásio de Saffron. O gatilho novo em (41,31) (script 014 do overlay de Voltara, `VAR_TEMP_x4007`) diz a fala da porta
trancada e devolve o jogador enquanto `FLAG_HT_VOLTARA_DONE` estiver desligada.

**Interior (patch 0760, gerado por `eventos_gba.py`; scripts no overlay 0829, banco 531):**
- Ginásio de Saffron (`T11GYM0101`, mapa 410) = PalmHocGym. Fica o labirinto de painéis. O caminho mais curto até o
  Hoc é entrada → sala de baixo à direita → sala do meio à direita → sala do meio à esquerda → sala de cima à
  esquerda → centro.
  - Hoc (437, `SPRITE_GSMAN1`) no lugar da Sabrina (15,13).
  - Marcos (473, `SPRITE_GSMAN2`) em (26,24), olhando para a direita, visão 2: a coluna entre os painéis 2 e 3.
  - Conor (420, `SPRITE_GSMAN3`) em (26,14), olhando para a direita, visão 2: a coluna entre os painéis 4 e 5.
  - Paxton (493, `SPRITE_GSMAN3`) em (5,15), olhando para a esquerda, visão 3: a coluna entre os painéis 6 e 7.
  - O guia e as estátuas ficam nos do HGSS. O 4º treinador sai.
  - O painel do centro (12,17) volta à entrada, como no HGSS. O script de nível da Sabrina sai.
- O Hoc dá a 7ª insígnia (vaga da Glacier), a TM161 (Volt Switch, trocada no 0753 no lugar do Trick Room repetido) e o
  recado do Riven.

**Correção: travamento nas saídas de Voltara (`land.json`, lista 11).** Desde a etapa 1, sair de qualquer porta de
Voltara travava o jogo. A lista de construções 11 tinha o poste `ko_light` a mais (26 modelos). Saem seis modelos de
Saffron que os blocos de Voltara não usam (`kn_gate_a`/`b` 246-247, `ybc_h02`/`h03` 252-253, `ybc_fgm` 255,
`ymbk_sl` 330), e a lista fica com 20 modelos. Conferido no DeSmuME com uma ROM editada: sem o poste, ou sem os seis,
a saída do Centro anda.

**Teste dirigido (`qa_voltara_ginasio.py`, 9 casos + as saídas + 2 sessões):**
- a porta trancada e a saída;
- depois de sair de cada porta de Voltara (Centro, Mart, as duas casas, o Data Center e o ginásio), o jogador anda;
- as estátuas e o guia;
- o 1º painel e o painel da sala de cima à esquerda (até o centro);
- os três treinadores, cada um pela visão;
- a sessão do Hoc: luta, insígnia, TM e o recado do Riven; falando de novo, não luta; o painel do centro volta à
  entrada e o guia diz a fala de depois;
- a sessão da porta: Vega e os três relés no Data Center, o elevador, a saída, e a pé até o ginásio, que agora abre.

**Ajuste no `qa_voltara.py`:** o caso `ginasio_fechado` é da etapa 1, quando a porta não era warp. Ele começava em
cima do gatilho (41,31) e subia direto para a porta, sem passar pelo gatilho. Agora começa em (41,32), como o jogador,
e espera a fala e o passo para trás.

**Regressão 61 (32/32).** Nesta rodada, a regressão passou a incluir o `qa_voltara_ginasio`, com a conferência de que o
jogador anda depois de sair de cada porta de Voltara.

## Voltara (03/12) — etapa 4a: a estação e os trens de Lunia

**Porta (`gba2grade.py`):** a da estação (27,17) vira warp (`warp=True`). O warp 7 de Voltara (novo, `novos_warp`)
leva ao warp 0 do terminal do porto de Olivine.

**Interior (patch 0761, gerado por `eventos_gba.py`; scripts no overlay 0152, banco 255):**
- Estação de Voltara (PalmStationVoltara) = terminal do porto de Olivine (`P01R0101`, mapa 240).
  - Atendente (`SPRITE_WOMAN3`) em (7,3), na frente da porta de embarque, olhando para baixo.
  - Funcionário (`SPRITE_ASSISTANTM`, no lugar do Oak) em (2,7), na frente da porta lateral, olhando para a direita.
  - Viajantes (`SPRITE_MAN1`, `SPRITE_WOMAN2`) em (2,5) e (12,4), parados.
  - A porta de embarque sai. A lateral vai para um canto fora da sala (0,0); ela e a saída voltam ao warp 7 de
    Voltara. O script de nível do porto sai.

**Trens (overlays 0152, 0893 e 0834; bancos 255, 587 e 535):** o atendente de cada estação, depois de
`FLAG_HT_VOLTARA_DONE`, diz as boas-vindas e pergunta os dois outros destinos, um de cada vez, com o menu SIM/NÃO.
Num sim, vêm a fala do embarque, a tela escura, o sinal e o warp para a frente do outro atendente:

| Estação | Mapa | Atendente | Chegada | Destinos (na ordem) |
|---|---|---|---|---|
| Voltara | `P01R0101` (240) | (7,3) | (7,4) | Ferralia, Tradepost |
| Ferralia | `T25R0501` (197) | o guarda (6,8) | (6,9) | Voltara, Tradepost |
| Tradepost | `T11R0601` (400) | o guarda (14,9) | (14,10) | Voltara, Ferralia |

O overlay 0834 (estação de Saffron) é novo: só o script do atendente muda; o resto é o do HGSS.

**Teste dirigido (`qa_voltara_estacao.py`, 6 casos + 1 sessão):**
- antes do Data Center, os três atendentes dizem que os trens estão suspensos; o funcionário e os dois viajantes
  falam;
- a sessão: Vega e os três relés no Data Center, o elevador, a saída, a pé até a estação (o Hoc saiu da frente) e
  para dentro; o trem para Ferralia; em Ferralia, recusa Voltara e vai para Tradepost; de Tradepost, volta para Voltara;
  sai da estação e anda.

## Voltara (03/12) — etapa 4b: os NPCs dos interiores

**Interiores (zonas no patch 0757; textos nos bancos 455, 453, 534 e 540; overlay 0833):** os NPCs do GBA
(`Palm192_*`) entram nos NPCs de fala simples do HGSS, nos lugares deles, parados:

| Interior do DS | NPC do GBA | Posição | Sprite | NPC do HGSS que sai do lugar |
|---|---|---|---|---|
| Centro (`T02PC0101`) | mulher do gerador | (6,13) | `SPRITE_GSWOMAN1` | mulher |
| | viajante de Ferralia | (14,13) | `SPRITE_GSWOMAN3` | homem (as duas falas dele) |
| | garoto do ROTOM | (4,17) | `SPRITE_BOY1` | menino pequeno |
| Mart (`T02FS0101`) | Expert das pilhas | (10,4) | `SPRITE_GSMAN3` | menina |
| | homem da Team Palm | (7,9) | `SPRITE_MAN3` | homem |
| Casa 1 (`T11R0501`) | técnico de computadores | (8,5) | `SPRITE_GSASSISTANTM` | Mr. Psychic (a TM29 sai, overlay 0833) |
| Casa 2 (`T11R0801`) | moradora | (2,8) | `SPRITE_WOMAN3` | mulher (as duas falas dela) |

Na casa 2, o homem e a BLISSEY do HGSS saem.

**Teste dirigido (`qa_voltara_interiores.py`, 9 casos):** os sete NPCs falam, e não há fala nos lugares do homem e da
BLISSEY da casa 2.

**Regressão 62 (34/34).** A regressão passou a incluir o `qa_voltara_estacao` (atendente, funcionário e viajantes da
estação de Voltara; trens suspensos nas três estações; depois do Data Center, as viagens Voltara → Ferralia →
Tradepost → Voltara e a saída da estação) e o `qa_voltara_interiores` (os NPCs do GBA no Centro, no Mart e nas duas
casas). Tudo o mais passou como antes, com o Cap. 1 inteiro e SAVE/CONTINUE.

## Route 10 (03/12)

**Mapa (`gba2grade.py`):** `"Route10": ("PalmRoute10", 174, 55)`, logo abaixo de Voltara (ligação "down" do GBA,
deslocamento 12). No desenho, ela ocupa as colunas 236-273 e as linhas 76-135.

**Header (`land.json`):** `"Route10": 91` (`MAP_W19`, a Route 19 de Kanto, área 18). Os doadores de blocos são os da
Route 19 (186-189) e mais dois da Route 1 de Kanto (199, 200), para a grama alta. As células (7,2) e (8,2) recebem as
20 linhas de cima da rota, mas ficam com Voltara (`headers_celula` → 59). Sem isso, a maioria dos tiles daria o header
91 a elas, e 16 construções de Voltara se perderiam (`check_construcoes`). `check_construcoes.py` ganhou `91: 17` (a
lista de construções da área 18).

**Mar nas células de Voltara:** a varredura visual mostrou o mar das linhas de cima (x 0-12, y 10-20) branco. Os doadores
do header 59 (Saffron) não desenham `sea_un` nem `sea_on`. O bloco 186 da Route 19 entrou no fim da lista do header 59
(ele desenha `sea_un`, `sea_on` e `sea_line02`). Em `texturas_area`, o conjunto 12 recebe `sea_line02` e a paleta dela do
conjunto 18 (o 12 já tinha o mar). A varredura de Voltara saiu igual à de antes.

**Nome, selvagens e textos:**
- `MAPSEC_ROUTE_19` → "Route 10" (`place_names.json`).
- `ENCDATA_W19_ROUTE_19` = `MAP_PALM_ROUTE10` (`map_bindings.json`).
- Banco 740: placa sul (0) e placa do farol (1). A do farol ganha uma quebra de página depois do título.
- Banco 529, mensagem 16: a placa norte.

**Eventos (patch 0762, zona `088_W19`; scripts no overlay 0958):**

| Evento do GBA | Posição | Evento do HGSS | Sprite |
|---|---|---|---|
| Rita (Tuber F, trainer 453) | (13,26), olha para a direita | nadador Jerome | `SPRITE_GSGIRL1` |
| Jonas (pescador, 459) | (20,36), para a esquerda | nadador Harold | `SPRITE_FISHING_2` |
| Luana (nadadora, 427) | (22,48), para a esquerda | nadador Tucker | `SPRITE_GSSWIMMERW` |
| Deep Sea Scale | (6,21) | bola da TM55 | — |
| Damp Rock | (7,42) | bola do Calcium da Route 12 (`novos_obj`) | — |
| Max Repel | (26,22) | bola da Yellow Flute da Route 12 (`novos_obj`) | — |
| placa sul | (21,54) | script 004 do overlay 0958 | — |
| placa do farol | (8,23) | script 005 do overlay 0958 | — |

- Saem: a nadadora Debbie, as placas de PARE, a pedra quebrável, os operários (scripts 000-003, agora vazios), os
  cinco itens escondidos e o warp do portão de Fuchsia (`W19R0101`).
- Nas células de Voltara (zona `056_T11`, patch 0757): Tomas (marinheiro, 431) em (21,18), olhando para a esquerda,
  copiado de um nadador da Route 19 (`SPRITE_SEAMAN_2`); a placa norte em (20,4) (script 015 do overlay 0827).
- Os itens trocados ficam no `scr_seq_0141` (patch 0763): 229 → Deep Sea Scale, 207 → Damp Rock, 208 → Max Repel.

**Teste dirigido (`qa_route10.py`, 12 casos + 1 sessão):**
- a divisa nos dois sentidos (Route 10 → Voltara e Voltara → Route 10);
- os quatro treinadores pela visão;
- as três placas e os três itens;
- a sessão: vence o Hoc, sai do ginásio, anda até a saída sul de Voltara e desce a pé pela estrada até a Route 10.

**Regressão 63 (35/35).** A regressão passou a incluir o `qa_route10`. Tudo o mais passou como antes, com o Cap. 1
inteiro e SAVE/CONTINUE.

## Tidemouth (08/12) — etapa 1

**Mapa (`gba2grade.py`):** `"Tidemouth": ("PalmTidemouth", 162, 115)`, abaixo da Route 10 (ligação "down",
deslocamento -12). No desenho, ela ocupa as colunas 224-287 e as linhas 136-183. A linha de células 4 (linhas 128-159)
fica com Tidemouth: nela caem as 8 linhas de baixo da Route 10, entre elas a placa sul.

**Header (`land.json`):** `"Tidemouth": 57` (`MAP_T09`, Cinnabar, área 18, a mesma da Route 10). Os doadores de chão são
os da Route 10 (186-189, 199, 200). As células (6,4) e (6,5), a oeste, só têm mar e árvores, mas ficam com o header 57
(`headers_celula`): o motel e a casa 1 são vistos delas, e com o header padrão os modelos sumiam. `check_construcoes.py`
ganhou `57: 17`.

**Construções (`CONSTRUCOES["Tidemouth"]`, `modelos_area` da lista 17):**

| Prédio do GBA | Porta | Modelo do HGSS |
|---|---|---|
| motel (Cove Lily Motel) | (7,13) | casa grande de Saffron (0x102) |
| Centro Pokémon | (21,14) | Centro (0x28) |
| Poké Mart | (27,14) | Mart (0x27) |
| Grand Hotel | (44,16) | loja de departamentos de Celadon (0xF2) |
| ginásio da Nami | (18,24) | ginásio de Vermilion (0xDB), porta no tile da esquerda |
| casa 2 / casa 4 | (5,27) / (45,25) | casa de Vermilion (0xD7) |
| terminal do porto | (33,36), sem warp | terminal do porto de Vermilion (0xDA) |

Os lampiões do GBA são o poste de Olivine.

**Nome, selvagens e textos:**
- `MAPSEC_CINNABAR_ISLAND` → "Tidemouth" (`place_names.json`).
- `ENCDATA_T09_CINNABAR_ISLAND` = `MAP_PALM_TIDEMOUTH` (`map_bindings.json`).
- Banco 519 (17 mensagens): as falas do GBA. A placa do ginásio ganha uma quebra de página depois do título.
- Flag: `FLAG_HT_TIDEMOUTH_NAMI_MET` = `FLAG_GOT_HM08`. O espaço livre de flags acabou; a etapa 2 precisa de uma faixa
  nova para `FLAG_HT_TIDEMOUTH_COMPLEX_DONE`.

**Eventos (patch 0764, zona `054_T09`; scripts no overlay 0815; patch 0765: `.equ` 005-016 no `event_T09.inc` e o
script de nível de Cinnabar vazio):**

| Evento do GBA | Posição | Script | Sprite |
|---|---|---|---|
| Nami | (31,18), olha para cima | 000 (marca NAMI_MET) | `SPRITE_GSWOMAN2` |
| marinheiro | (24,19) | 001 | `SPRITE_SEAMAN_2` |
| turista | (10,18) | 002 | `SPRITE_GSWOMAN1` |
| recepcionista do hotel | (46,18) | 003 | `SPRITE_GSMAN3` |
| marinheiro do porto | (35,38), para a esquerda | 004 | `SPRITE_SEAMAN` |
| homem do ginásio | (16,28), para cima | 005 | `SPRITE_GSMAN2` |
| garoto | (50,38) | 006 | `SPRITE_GSBOY1` |
| senhora | (8,29) | 007 | `SPRITE_GSOLDWOMAN1` |
| placas: cidade, hotel, porto, ginásio, terminal | (29,8), (39,14), (29,37), (13,27), (33,36) | 008-012 | — |
| gatilhos: porto, ginásio (2 tiles), hotel | (33,37), (18-19,25), (44,17) | 013-015 | — |
| placa sul da Route 10 | (21,54) da Route 10 | 016 | — |

- Os 2 NPCs de Cinnabar e a bola da Magmarizer viram a Nami, o marinheiro e a turista. Os outros cinco são cópias do
  objeto da Nami (`novos_obj`). Saem as placas e os itens escondidos de Cinnabar.
- A placa sul da Route 10 saiu da zona `088_W19` (patch 0762); o script 004 do overlay 0958 ficou sem uso.
- Warps na ordem do GBA:
  - 0 → Centro de Cinnabar (`T09PC0101`);
  - 1 → Mart de Pewter (`T03FS0101`);
  - 2 → casa 2 de Pewter (`T03R0201`, motel);
  - 3 → casa 2 de Viridian (`T02R0201`);
  - 4 → casa 6 de Lavender (`T05R0601`);
  - 5-6 → ginásio de Viridian (`T02GYM0101`, fechado);
  - 7 → casa 7 de Lavender (`T05R0701`, hotel, fechado).
  - O warp 0 de cada interior volta para a porta dele.

**Teste dirigido (`qa_tidemouth.py`, 31 casos):**
- a divisa com a Route 10 nos dois sentidos, a pé pela estrada do norte (a troca de header fica na linha 128 do
  desenho);
- as cinco portas abertas, com a ida e a volta;
- os três gatilhos (o do ginásio pelas duas colunas);
- os oito NPCs, a Nami duas vezes;
- as cinco placas e a placa sul da Route 10.

**Regressão 64 (36/36).** A regressão passou a incluir o `qa_tidemouth`. Tudo o mais passou como antes, com o Cap. 1
inteiro e SAVE/CONTINUE.

**Próximas etapas:**
- 2: a balsa ao complexo da Team Palm, com uma faixa nova de flags.
- 3: o ginásio da Nami e o hotel abertos.
- Interiores com os NPCs do GBA (Palm202_*): feito em 09/12, abaixo.

## Tidemouth (09/12) — interiores

**Casa 4:** a casa 6 de Lavender (`T05R0601`) é o memorial com túmulos do HGSS. O warp 4 de Tidemouth passa a levar à
casa 7 de Cianwood (`T24R0701`, header 235, banco de texto 579), sem uso em Lunia. O warp 0 dela volta para a porta 4.

**NPCs (zonas em `eventos_gba.py`, falas no `texts.json`):**

| Interior | NPC do GBA | Objeto do HGSS | Posição | Sprite |
|---|---|---|---|---|
| Centro (`T09PC0101`, banco 520) | velho | script 001 | (11,18), para a esquerda | `SPRITE_GSOLDMAN1` |
| | moça | script 002 | (6,15) | `SPRITE_GSWOMAN1` |
| | menina | objeto novo, script 003 (overlay 0816) | (4,17) | `SPRITE_GSGIRL1` |
| Mart (`T03FS0101`, banco 461) | homem da capa de chuva | script 002 | (6,9) | `SPRITE_GSMIDDLEMAN1` |
| | senhor do barco | script 003 | (10,9) | `SPRITE_GSGENTLEMAN` |
| Motel (`T03R0201`, banco 465) | dono | script 000 | (4,5) | — |
| Casa 2 (`T02R0201`, banco 456) | moradora do WAILMER | script 000 | (5,6), para a direita | `SPRITE_GSOLDWOMAN1` |
| Casa 4 (`T24R0701`, banco 579) | morador | script 000 | (5,5) | `SPRITE_GSMAN1` |
| | moradora | script 001 | (8,7) | `SPRITE_GSWOMAN2` |

- Escondidos: o balconista especial do Mart (000), o NIDORAN do motel (001), o homem, a menina, o SPEAROW e o RATTATA
  da casa 2 (001-003) e a menininha da casa 4 (002).
- O overlay `scr_seq_0816_T09PC0101.s` é o script do Centro de Cinnabar com o script 003 a mais. O `.equ` dele entra
  no `event_T09PC0101.inc` pelo patch 0765.
- O AZUMARILL da casa 4 fica de fora (sem sprite parado no HGSS).

**Teste dirigido (`qa_tidemouth_interiores.py`, 12 casos):** as falas dos nove NPCs, com o jogador de frente para
cada um, e três lugares vazios onde ficavam o NIDORAN, a menina da casa 2 e a menininha da casa 4. O
`qa_tidemouth.py` passou a esperar o header 235 na porta da casa 4.

**Regressão 65 (37/37).** A regressão passou a incluir o `qa_tidemouth_interiores`. Tudo o mais passou como antes,
com o Cap. 1 inteiro e SAVE/CONTINUE. O container reiniciou no meio, e o script continuou pelos marcadores.

**Próximas etapas:** 2 (a balsa ao complexo da Team Palm, com uma faixa nova de flags) e 3 (o ginásio da Nami e o
hotel).

## Tidemouth (09/12) — etapa 2: a balsa e o complexo da Team Palm

**Flags (`flags.py`):** terceira faixa, `JOHTO`: flags do HGSS que só os mapas da história de Johto ligam (todos fora de
Lunia). `FLAG_HT_RECEIVED_SURF` = `FLAG_GOT_HM03` (162, só `T27R0501`) e `FLAG_HT_TIDEMOUTH_COMPLEX_DONE` =
`FLAG_BEAT_RADIO_TOWER_ROCKETS` (198, só `D23R0106`, `D36R0101` e `T28R0201`). Patch 0070 e `flags.json` regenerados.

**Balsa (script 013 de `scr_seq_0815_T09.s`, o gatilho do porto):** antes da Nami, a fala de sempre e um passo para
trás. Depois dela, o marinheiro pergunta (Palm201_TextBoat; depois do complexo, Palm201_TextBoatCalm, msgs 17-18 do
banco 519). SIM leva a `MAP_D35R0103` (11,29), para o oeste.

**Mapas:** B2F (`D35R0103`, header 248, banco 113) = `PalmOceanComplex1F`; B3F (`D35R0104`, header 249, banco 114) =
`PalmOceanComplexCore`. Zonas `234_D35R0103` e `235_D35R0104` no `eventos_gba.py`, patch 0766 (eventos e level
scripts vazios nos dois headers). Overlays `scr_seq_0090_D35R0103.s` e `scr_seq_0091_D35R0104.s`.

| Andar | Evento do GBA | No DS | Posição |
|---|---|---|---|
| B2F | marinheiro (Palm203_Boat) | objeto do Lance, script 000, `SPRITE_SEAMAN`; SIM volta ao porto (257,174) | (10,29), para a direita |
| | recruta 1 (444) | recruta do HGSS, `SPRITE_ROCKETM`, visão 5 para a esquerda | (38,25) |
| | recruta 2 (445) | `SPRITE_ROCKETW`, visão 5 para baixo | (48,25) |
| | recruta 3 (446) | `SPRITE_ROCKETM`, visão 3 para baixo, guarda a escada (10,4) | (13,3) |
| | turbina | seis placas na frente da máquina (script 010) | (28-33,17) |
| | reservatório | placa nova (script 002) | (24,2) |
| B3F | Nami (Palm204_Nami) | objeto do Petrel, script 001, `SPRITE_GSWOMAN2` | (24,7), para a esquerda |
| | Abelf (406) | objeto do Giovanni, `SPRITE_RKANBUM`, visão 4 para baixo; some com COMPLEX_DONE | (21,7) |
| | console principal | placas na mesa (script 002) | (21-22,6) |
| | monitor | placas nos computadores da parede (script 003) | (20-27,3) |

- **Console:** antes do Abelf, "guarded". Depois dele, a pergunta; SIM desliga (som de PC), liga COMPLEX_DONE, e a Nami
  fala e dá a HM03 (`_HT_GiveSurf`, uma vez só, com `FLAG_HT_RECEIVED_SURF`). Depois, "off".
- **Nami:** antes da batalha, msg 0; com o Abelf vencido, msg 1; depois do console, msg 2 e a HM03 se ainda não deu.
- **Saem:** no B2F o Lance, a Ariana, os Electrodes, os Murkrows, a TM46, os itens escondidos e os gatilhos de senha; no
  B3F os cientistas, os recrutas, o rival, o Lance, os Murkrows, os itens e os gatilhos do Petrel.
- **Escadas:** como no HGSS. O warp do B1F sai do B2F, e os ids dos warps do B3F para o B2F caem um (`destinos`).
  Caminho: B2F (51,29) → B3F (51,29) → B3F (51,4) → B2F (51,4) → corredor de cima → B2F (10,4) → B3F (10,4) → escritório.

**Nome do lugar (`map_headers.py` + `headers.json`, ferramenta nova):** o hg-engine não tem fonte para a tabela de map
headers do arm9. O `build.sh` aplica, depois do make, os `headers.json` das pastas de patches, como o `matrix.json`.
Hoje só o MAPSEC (byte baixo do u16 em +18): header 247 (B1F, estação do lago) → `MAPSEC_CELADON_CITY` ("Horizon
City"); 248 e 249 (B2F e B3F) → `MAPSEC_CINNABAR_ISLAND` ("Tidemouth"). Antes, os três eram `MAPSEC_TEAM_ROCKET_HQ`.
O ndspy grava o arm9 sem compressão (de 0,76 MB para 1,1 MB); o jogo carrega normalmente.

**Teste dirigido (`qa_tidemouth_complexo.py`, 22 passos numa sessão só):** a Nami na cidade; a pé até o porto; a balsa
ao B2F; o marinheiro de volta ao porto e a balsa de novo; os três recrutas pela visão; a turbina; as escadas até o
reservatório e o núcleo; a Nami e o console antes do Abelf; a batalha; a Nami depois; o console desligado; a Nami e o
monitor. O Tyranitar da prova só tem o Crunch e perdia para o Abelf (desmaio, de volta para casa), mesmo descansado: a
prova visual passou a dar a ele a Choice Band (só QA), e antes do Abelf o QA volta ao PC (PP cheio) e vai direto ao
escritório (23,8). O escritório não depende de nenhuma flag do caminho.

**Regressão 66 (38/38).** A regressão passou a incluir o `qa_tidemouth_complexo`. Tudo o mais passou como antes, com a
Choice Band no Tyranitar da prova visual, o arm9 sem compressão (`map_headers.py`), o Cap. 1 inteiro e SAVE/CONTINUE.

## Tidemouth (09/12) — etapa 3: o ginásio da Nami e o Grand Hotel

**Abertura (`scr_seq_0815_T09.s`):** os gatilhos do ginásio (014) e do hotel (015) terminam sem fazer nada quando
`FLAG_HT_TIDEMOUTH_COMPLEX_DONE` está ligada (Palm201_GymLock e Palm270_HotelClosed do GBA). A placa do hotel (009)
mostra Palm270_TextSignOpen (msg 19 do banco 519; a msg 19 original, a do álbum de fotos do Blaine, não tem mais uso).

**Ginásio (`T02GYM0101`, header 496, banco 454, overlay novo `scr_seq_0743_T02GYM0101.s`):** o labirinto de setas de
Viridian fica; as piscinas e as alavancas do GBA, não.

| Evento do GBA | No DS | Posição |
|---|---|---|
| Nami (Palm205_Nami, treinador 505) | objeto do Blue, script 000, `SPRITE_GSWOMAN2`, sem a flag dos dias da semana | (5,4) |
| nadadora A (465) | objeto da Salma, visão 1 do HGSS | (2,37) |
| nadador B (480) | objeto do Bonita | (2,23) |
| nadadora C (458) | objeto da Elan (sai o Ida, o 2º objeto da dupla) | (5,11) |
| guia (Palm205_Guide) | o guia do HGSS, script 001 (msgs 6-7) e gatilho 003 da 1ª visita (msg 8) | (7,46) |
| quadro (Palm205_Board) | as duas estátuas, script 004 (msg 9; com a insígnia, msg 10) | (3,45), (7,45) |

- **Nami (script 000):** `check_badge BADGE_RISING` → depois (msg 3). Senão msg 0, `trainer_battle 505`, `give_badge
  BADGE_RISING`, fanfarra com a msg 1 (insígnia e explicação), `ITEM_HM07` pelo `std_obtain_item_verbose`, msg 2 (fala do
  Waterfall). A Rising Badge é a que libera o Waterfall no HGSS.
- **Script de nível (002):** `viridian_gym_init` (as setas) e `VAR_UNK_4127 = 0` (arma o gatilho do guia), sem a lógica
  do Blue.
- **Guia:** o script 003 do HGSS fica inteiro: na 1ª visita (`FLAG_UNK_13A`) ele vem até a entrada; em toda visita o
  Pokémon que segue é guardado (o chão de setas não o aceita). A fala é a do GBA sem as frases das piscinas, com o aviso
  do HGSS no lugar delas.
- **Saem:** o Arabella e o Ida; o WAILMER da Nami (sem sprite parado).

**Grand Hotel (`T05R0701`, header 439, banco 482, overlay novo `scr_seq_0775_T05R0701.s`):**

| NPC do GBA (Palm271_*) | Objeto do HGSS | Script | Posição |
|---|---|---|---|
| recepcionista (descanso grátis, cura) | a recepcionista | 000 (msgs 0-3) | (7,10), atrás do balcão |
| concierge | o diretor (1º objeto) | 001 | (10,8) |
| funcionário ("Guests only") | o policial, `SPRITE_GSMAN2` | 002 | (16,3), ao pé da escada |
| homem do elevador | o diretor (2º objeto), `SPRITE_GSMAN2` | 003 | (5,3) |
| hóspede 1 | o homem parado, `SPRITE_WOMAN3` | 004 | (14,5), para a esquerda |
| hóspede 2 (menina, anda à toa) | objeto novo (cópia do homem que anda), `SPRITE_GSGIRL1` | 005 | (4,4) |
| hóspede 3 | o homem que anda, `SPRITE_GSMIDDLEMAN1`, parado | 006 | (3,6), para a direita |

Saem as duas placas da Radio Tower; o AZUMARILL fica de fora (sem sprite parado).

**Teste dirigido (`qa_tidemouth_ginasio.py`, 24 passos):** a flag do complexo é ligada direto na RAM. O endereço das
flags sai da própria ROM: o teste compara a RAM antes e depois da fala da Nami em Tidemouth (que liga
`FLAG_GOT_HM08`) e fica com o único byte que, além disso, tem ligadas as três flags que a prova liga no PC do quarto e
desligada a do complexo. Sem o complexo: o gatilho do ginásio fala e devolve, a placa do hotel diz fechado. Com ele: a
placa aberta, os dois gatilhos passam, as portas levam ao ginásio e ao hotel, o guia vem até a entrada. No ginásio: o
guia, a estátua, os três nadadores, a Nami (luta, insígnia, HM07, fala do Waterfall) e a Nami de novo, sem luta. No
hotel: a recepcionista (NÃO e SIM) e os seis outros NPCs (a menina, que anda, por tentativas de vários lados).

**Regressão 67 (39/39).** A regressão passou a incluir o `qa_tidemouth_ginasio`. Tudo o mais passou como antes, com o
complexo, o Cap. 1 inteiro e SAVE/CONTINUE.

**Próxima etapa:** a Route 11 (GBA `PalmRoute11`, 48x36, a oeste de Tidemouth; portão das oito insígnias na
saída leste e a entrada da caverna para a Liga).

## Route 11 (09/12) — a estrada da Liga

**Mapa (`gba2grade.py`):** `"Route11": ("PalmRoute11", 114, 123)`, a oeste de Tidemouth (ligação "left" do GBA,
deslocamento 8). No desenho, ela ocupa as colunas 176-223 e as linhas 144-179, nas células (5,4), (6,4), (5,5) e (6,5)
(antes mar e árvores).
- Entra em `TERRACOS`: a praia fica no nível 1 e a estrada de cima, depois da escada do meio (30-31, 15-16), no nível 2.
- `NIVEL_FIXO` (novo): depois dos patamares, um retângulo do mapa do GBA vai para um nível dado, e a pedra em volta é
  recalculada pela regra da rocha. É usado no planalto fechado de cima à esquerda (x 3-21, y 0-4), que ficava no nível
  1, um buraco abaixo da estrada; agora fica no nível 3.
- O túnel da Liga (warp 9,7): `CONSTRUCOES["Route11"]` põe a `kn_chika` (0x122) com a porta no tile do GBA, encostada no
  paredão (altura 2). O `dtile` dela foi medido no HGSS: objeto do bloco 153 (1307; 184,5) e warp da Route 5 de Kanto
  (1306, 185), o que dá (-0,5; 1,0).
- Placas: `PLACA_MODELO` passa a dar o `board_c` também à Route 10, a Tidemouth e à Route 11 (área 18). Antes, as placas
  da Route 10 e de Tidemouth tinham ficado com o `board_b`, que nessa área sai como caixa de correio (5 placas
  corrigidas, mais as 2 da Route 11).

**Header (`land.json`):** `"Route11": 93` (`MAP_W21`, a Route 21 de Kanto, área 18), com os doadores da Route 10 (186-189,
199, 200). Saem os `headers_celula` "6,4" e "6,5" → 57: essas células eram de Tidemouth só porque estavam vazias; agora
são da Route 11, da mesma área (lista de construções 17). A lista 17 recebe a `kn_chika` (290). `check_construcoes.py`
ganhou `93: 17`.

**Nome, selvagens e textos:**
- `MAPSEC_ROUTE_21` → "Route 11" (`place_names.json`).
- `ENCDATA_W21_ROUTE_21` = `MAP_PALM_ROUTE11` (`map_bindings.json`).
- Banco 743: placa leste (0), placa do túnel (1), fala do guarda do portão (2).

**Eventos (patch 0767, zona `090_W21`; scripts no overlay novo `scr_seq_0961_W21.s`; patch 0768):**

| Evento do GBA | Posição | Evento do HGSS | Sprite |
|---|---|---|---|
| Vincent (Cooltrainer, 508, visão 2) | (36,18), olha para baixo | pescador Arnold | `SPRITE_GSMAN3` |
| Felix (Cooltrainer, 436, visão 1) | (24,12), para cima | pescador Murphy | `SPRITE_GSWOMAN3` |
| Leroy (Cooltrainer, 469, visão 1) | (14,9), para baixo | pescador Liam | `SPRITE_GSMAN3` |
| Full Restore | (4,22) | bola do Rose Incense da Route 15 (`novos_obj`) | — |
| Max Revive | (38,4) | bola da TM41 da Route 8 de Kanto (`novos_obj`) | — |
| PP Max | (21,27) | bola do PP Up da Route 15 (`novos_obj`) | — |
| placa leste | (44,19) | script 002 | — |
| placa do túnel | (11,8) | script 003 | — |
| portão das insígnias (Palm210_BadgeGate) | gatilho (46,20), 1x2 | script 004 | — |
| túnel da Liga | warp (9,7) → `MAP_T10`, warp 0 | `novos_warp` | — |

- O portão (script 004): com `BADGE_RISING` (a insígnia da Nami) termina; sem ela, a fala do guarda e um passo para
  leste (`MOVEMENT_STEP_RIGHT`), como no GBA.
- Saem: os outros nove treinadores da Route 21, o Cameron (scripts 000-001, agora vazios, e o script de nível dos dias
  da semana) e o homem sem script; os quatro itens escondidos.
- Indigo Plateau (zona `055_T10`): o warp 0 (a saída para o Victory Road) passa a levar ao túnel (warp 0 da Route 21). O
  `mover()` passou a aceitar zona sem objetos (o Plateau não tem nenhum).
- Os itens trocados ficam no `scr_seq_0141`: 210 → Full Restore, 192 → Max Revive, 209 → PP Max.

**Teste dirigido (`qa_route11.py`):**
- a divisa nos dois sentidos (Route 11 → Tidemouth e Tidemouth → Route 11) e a escada do meio;
- os três treinadores pela visão; as duas placas e os três itens;
- o portão sem a 8ª insígnia (vindo de Tidemouth: a fala e o passo de volta);
- o túnel: a porta leva ao Indigo Plateau, e a saída do Plateau volta ao túnel;
- com a insígnia: vence a Nami no ginásio, acha na RAM o byte das insígnias e, na Route 11, liga o bit da Rising Badge.
  O portão deixa passar. O byte é aquele em que o bit 7 liga na luta e que fica no perfil do jogador: logo antes vêm o
  idioma (inglês), o sexo, o dinheiro (até 999999) e o nome, que termina em 0xFFFF. Só com o idioma e o sexo sobravam 4
  candidatos (cópias fora do save); com o nome e o dinheiro sobra 1.

**Varredura visual (`qa_visual.py Route11`, 20 capturas):** os paredões com face de pedra, o planalto de cima, a escada,
a entrada do túnel com textura, os treinadores, os itens e a praia.

**Regressão 68 (40/40).** A regressão passou a incluir o `qa_route11`. Tudo o mais passou como antes, com o Cap. 1 inteiro e SAVE/CONTINUE.

**Próxima etapa:** a Liga (League Island do GBA no Indigo Plateau: Centro, Liga, Elite Four e o campeão Doge).

## Liga, etapa 1 (09/12) — a ilha da Liga

**Mapa (`gba2grade.py`):**
- `CORTE` (novo): recorta um mapa do GBA a partir do canto de cima à esquerda. Ever Grande entra com 40x33 (a parte
  alta). Os eventos fora do recorte saem.
- `MAPS["Liga"]`: origem (44, 300) do desenho, células (1-2, 9-10), todas só da ilha; o prédio sobe 2 linhas acima.
- Tabela de metatiles do `gTileset_EverGrande` conferida na folha de contato: grama da praça, calçadas, moitas e
  árvores, canteiros de flores, escada branca (0x0CF) e as muretas de pedra como `#`. Sem isso a regra dos tilesets
  secundários fazia das muretas construção (`B`) e os patamares não saíam. A Route 1 usa o mesmo tileset e não mudou
  (diff do desenho: só a região da ilha).
- `RAMPAS` (novo): rampas por retângulo, para o metatile que é escada num lugar e chão plano em outro (o arco de cima
  e a escada branca).
- `NIVEL_FIXO["Liga"]`: alto 3, meio 2, largo do túnel 1. Os patamares sozinhos punham tudo no nível 1 (a faixa de
  flores da direita e os pilares dos arcos ligavam os patamares sem degrau).
- `ROCHA_ALTA` (novo): a pedra sem nenhum tile andável a 1 tile (o miolo da montanha) sobe para o nível 5.
- Construções: `pke_league` (0x92, porta `pke_door1`, medidos no bloco 115 do Plateau) com a porta em (18,5);
  `kn_chika` na boca do túnel (18,27); dois `pke_gate` (0x93) nos arcos, com pilares de 2 tiles. Placa `board_c`.

**Header e área:** `MAP_T10` (área 10, lista 9), com o `kn_chika` acrescentado à lista 9. Doadores: os blocos de Kanto da
área 10 (115-124). Nome do lugar: `MAPSEC_INDIGO_PLATEAU` → "Pokémon League".

**Eventos (`055_T10`, patch 0767):** saída do túnel (warp 0) em (18,27), porta da Liga (warp 1, `T10R0101`) em (18,5),
placa em (23,15) com o texto do GBA (banco 521), sem o Rare Candy escondido.

**Teste dirigido (`qa_liga.py`):** a escada branca, o portal de baixo, a escada do portal de cima, a placa (a janela de
placa do HGSS é cinza: o teste reconhece as duas janelas), a porta da Liga (saguão e volta) e a saída do túnel para a
Route 11. O `qa_route11` passou a voltar do túnel pela porta da ilha (desce do tile da porta e entra de novo).

**Varredura visual (`qa_visual.py Liga`, 12 capturas):** o prédio da Liga, os portais, as muretas como penhascos
baixos, os jardins, a placa e a saída do túnel.

**Regressão 69 (41/41).** A regressão passou a incluir o `qa_liga`. Tudo o mais passou como antes, com o Cap. 1 inteiro e SAVE/CONTINUE (retomada em 16/12 depois da pausa pedida pelo diretor; o conteúdo do jogo não mudou entre as duas partes).

**Próxima etapa:** a Liga por dentro (guardas do saguão com a 8ª insígnia, as quatro salas com Angelic, Riven, Du e
Pkas, o campeão Doge e o Hall da Fama).

## Liga, etapas 2 e 3 e Voar (16–17/12)

**Voar (`voo.py`, `voo.json`, passo novo do `build.sh`):** a tabela de destinos do Voar no arm9 (30 entradas de 18 bytes,
a mesma que o whiteout usa) passa a apontar para as cidades de Lunia: Dawnmere, Harvestvale, Ferralia, Breezeport,
Serenia, Tradepost, Horizon, Tidemouth, Voltara e a ilha da Liga (no lugar do Indigo Plateau, na frente da porta).
Pillarton e Passway ficam sem destino (decisão do diretor). O mapa do Voar ainda é o desenho de Johto.
Teste: `qa_voo.py` (voa para cada cidade e confere a chegada) e o caso `voo_para_a_liga` do `qa_liga`.

**Liga etapa 2 (patch 0769):** o saguão (`T10R0101`) com dois guardas em (11,8) e (12,8) que só abrem passagem com a
8ª insígnia; as quatro salas com Angelic, Riven, Du e Pkas (scripts 0820–0823, textos 522–526).
Teste: `qa_liga2.py` (39 casos).

**Liga etapa 3 (patch 0770):** a sala do campeão Doge (script 0824; Mary e Oak escondidos), o Hall da Fama, o save e os
créditos (script 0825; sem as leituras de Zapdos e Mewtwo do original). O CONTINUE depois dos créditos começa no quarto
do jogador. Textos 527 e 528. Teste: `qa_liga3.py` (15 conferências).

**Bonecos provisórios (patch 0771):** Riven e Du com bonecos de mapa próprios. Os retratos de batalha da Elite
continuam os de Elite (um retrato de classe comum trava a luta na sala; causa não achada). Angelic, Pkas e Doge
aguardam a escolha do diretor.

**Regressão 70 (44/44).** A regressão passou a incluir `qa_liga2`, `qa_liga3` e `qa_voo`. Tudo o mais passou como
antes, com o Cap. 1 inteiro e SAVE/CONTINUE. O `qa_voltara_ginasio` ficou sem resultado na primeira passada: o teste
às vezes perde a luta com o recruta 2 do saguão do Data Center e acorda em casa. Agora o teste refaz a sessão
(até 2 vezes a mais) quando isso acontece. Na retomada passou de primeira. O conteúdo do jogo não mudou.

**Próxima etapa:** o pós-créditos (o quarto, o PC e a flag do pós-jogo) e depois o Cap. 12.

## Pós-créditos (17/12)

**O PC do quarto (patch 0772, `scr_seq_0846_T20R0202.s`):** o quarto (`T20R0202`) ganhou um script de entrada no mapa.
Só roda com o jogo zerado (`FLAG_GAME_CLEAR`) e sem `FLAG_HT_POSTGAME_DATA`: o PC apita e mostra os dados de Hoc, Riven
e Jade e a convocação do Doge (falas do GBA, banco 546, mensagens 3-7), e liga a flag. Não repete e não prende o
jogador. Os scripts 000 e 001 do quarto não mudaram (a `provas/visual` ainda troca o 000).
**A flag:** `FLAG_HT_POSTGAME_DATA` reaproveita a flag 110 (`FLAG_GOT_TM05_FROM_ROUTE_32_MAN`), que só aparece no
script da Route 32; Lunia não usa esse mapa. A escadaria da Passway que ela abre é do Cap. 12.
**Teste dirigido (`qa_poscreditos.py`, 19 conferências):** do Hall ao CONTINUE com o emulador reaberto, as 18 páginas
do PC, a flag antes e depois, o jogador andando e a cena que não volta.

**Regressão 71 (45/45).** Entrou o `qa_poscreditos`. Dois testes falharam na 1ª passada e foram corrigidos (só os
testes; o jogo não mudou): o `qa_liga3` tentava andar no quarto no meio da cena nova do PC (agora espera a cena
inteira), e o `qa_tidemouth_ginasio` achava um 2º bloco de flags que era lixo da memória (agora exige o bloco
alinhado e igual ao que o jogo usa). Na retomada os dois passaram.

**Próxima etapa:** o Cap. 12 (plano em `CP-DS-12_PLANO.md`).

## Cap. 12 — Storm Mountain (17-18/12)

Plano e detalhes em `CP-DS-12_PLANO.md` (seção 7) e `DECISOES.md` (seções de 17/12 e 18/12). Commits, todos aprovados
pelo testador: mapas da trilha (b65db71c), crista/cume/cabana/caverna/câmara (a950945b), passagem Passway→trilha,
copas no degrau e nome Marine Cave (586e99ad), eventos da trilha/cabana/Cynthia (3e594128), cume/Tavinho/Kyogre
Primal/epílogo/Mega Ring/hóspede da pousada (a9aa8064), músicas definitivas (4d818950).
**Copas no degrau:** o `build_mesh` do `mapa_grade.py` agora quebra a fileira de árvores onde a altura muda (258
fileiras; só visual, a colisão não mudou). Por isso a regressão 72 foi completa.

**Regressão 72 (50/50).** Entraram `qa_storm`, `qa_storm_mapas`, `qa_storm2`, `qa_storm3` e `qa_musica`. Tudo passou
na 1ª passada, com o Cap. 1 inteiro e SAVE/CONTINUE. A execução foi cortada pelo limite de tempo depois de 35 testes e
retomada pelos marcadores (o teste cortado foi refeito do zero). ROM de entrega `conteudo72.nds` (SHA-1 d4ee3798…),
montada com a ROM do Platinum presente (temas oficiais da Cynthia).

**Pendente:** o sol depois do epílogo (precisa de gancho no hg-engine; hoje a trovoada continua depois de "The storm
was gone."). **Próxima etapa:** rota opcional 12; ferrovia, estalagem e página do Hollowtide nos créditos.

## Route 12 (18/12) — River Bend, rota opcional, etapa 1: mapa

**Mapa (`gba2grade.py`):** `"Route12": ("PalmRoute12", -32, 422)`, a oeste da Route 5 (ligação "left" da Route 5 no
GBA, deslocamento 15). No desenho ela ocupa as colunas 30-69 e as linhas 443-472, nas células (0,13), (1,13), (0,14) e
(1,14), que até aqui eram só árvores.
- **Divisa contínua:** a estrada das linhas 14-15 da Route 12 continua o tabuado do braço oeste da Route 5 (linhas
  29-30 dela). O map.bin da Route 5 já trazia o tabuado (linhas 28-31), e a Route 5 do DS já o desenhava até a borda
  oeste. Nada muda na Route 5: grade, alturas e colisão ficam idênticas.
- **Conversão:** todos os metatiles já estavam na tabela, e o mapa é plano (sem `TERRACOS`).
  - O rio em S, o remanso e a poça do sul são água.
  - O tabuado sobre o rio (15-18, 14-15) vira caminho, como as pontes da Route 5.
  - A areia vira caminho; os prados, mato alto; os canteiros, flores.
  - As pedras (18,5) e (18,25) viram blocos de rocha.
- **Bordas:** o rio sai pelas bordas norte e sul, como no GBA. Ao sul, a regra geral do gerador continua a água 7 tiles
  pelas árvores (colunas 48-51, linhas 473-479). Ela acaba nas árvores de cima da Route 4, e só dá para chegar lá com
  Surf.
- **Placa:** `PLACA_MODELO` dá o `board_c` (placa de Kanto) à Route 12.

**Header (`land.json`):** `"Route12": 20` (`MAP_R12`, a Route 12 de Kanto, área 14: lista de construções 13 e texturas
de chão 14), com `_route12_por_que`.
- **Por que este header:**
  - A área 11 da Route 5 não tem header livre.
  - Nenhum header da área 14 é usado em Lunia.
  - O MAPSEC já é `MAPSEC_ROUTE_12`, "Route 12": o nome do lugar aparece ao cruzar a divisa (conferido na captura) sem
    mexer em `place_names`.
- **Texturas:** as que o gerador desenha estão nos conjuntos 11 e 14. São elas: `grass01gs`, `road01`, `road01_r`,
  `egrass`, `sea_un`, `sea_on`, `sea_line02`, `pond_line`, `flower01`, `tree01gs`, `tree01_re`, `tree01_un` e
  `wall01_g`. A divisa troca de área sem tile branco. A troca geral de `flower02`/`flower03` por `flower01` vale também
  aqui.
- **Doadores:** Route 12 de Kanto (158-160), Route 13 (161, 163), Route 15 (165) e Route 14 (168).
- **Construções:** a lista 13 não precisou de modelo novo. `check_construcoes.py` ganhou `20: 13`.
- **Faixa leste:** as colunas 64-69 da Route 12 (com a placa leste) caem nas células (2,13)-(2,14), que ficam com a Route
  5 (a maior parte delas é dela). Ali o nome continua "Route 5", e os eventos são da zona da Route 5, como na faixa sul
  de Pillarton.
- **O que ainda é de Kanto:** a célula antiga da Route 12 de Kanto (44, 8-10) fica sem acesso. Os eventos de Kanto
  ficam nas coordenadas de lá, fora de Lunia. Até a etapa 2, o mato alto usa a tabela de selvagens 92 (Route 12 de
  Kanto), e a música é a do header (1060).

**Posições para a etapa 2 (programador)** — tile do GBA → tile do desenho, e a zona onde cai:

| Evento do GBA | GBA | Desenho | Zona (header) |
|---|---|---|---|
| Artur (Fisherman, visão 2, olha para a esquerda; vaga de Hoenn Barny) | (20,12) | (50,455) | 20 (Route 12) |
| Bia (Picnicker, visão 1, olha para a direita; vaga Hailey) | (4,18) | (34,461) | 20 |
| Nico (Camper, visão 1, olha para a direita; vaga Clark) | (29,20) | (59,463) | 20 |
| Mystic Water (`FLAG_HT_R12_ITEM_1`) | (14,6) | (44,449) | 20 |
| Water Stone (`FLAG_HT_R12_ITEM_2`) | (19,23) | (49,466) | 20 |
| Big Pearl (`FLAG_HT_R12_ITEM_3`) | (33,25) | (63,468) | 20 |
| placa leste (`Palm250_SignEast`) | (37,13) | (67,456) | 14 (Route 5) |

- Encontros: em terra, surf e pesca, Lv 26-29 (AUDITORIA_GBA seção 34), na tabela 92 do header 20.
- Atenção: a Route 10 já usa duas bolas copiadas da zona `017_R12`, com as flags `FLAG_HIDE_ITEMBALL_R12_CALCIUM` e
  `FLAG_HIDE_ITEMBALL_R12_YELLOW_FLUTE`. Os itens da Route 12 não podem reusar essas flags.

**Teste dirigido (`qa_route12.py`, 11/11):**
- a divisa nos dois sentidos (Route 5 → Route 12 troca para o header 20, e a volta para o 14);
- o tabuado da Route 12 e o da Route 5;
- a água bloqueando a pé: as duas margens do rio, o rio embaixo do tabuado e o braço oeste da Route 5;
- as bordas oeste, norte e sul.

**Outras conferências:**
- `check_colisao.py --antes` (contra a ROM da regressão 72): 873 tiles mudados, 845 na Route 12 e 28 na água além da
  borda sul; nenhum em outro mapa.
- `check_colisao.py`: Route 12 sem passagem nem bloqueio novo em relação ao GBA.
- `check_construcoes.py`: ok.
- `qa_route5` 11/11 e `qa_tradepost` 24/24.
- Varredura visual `qa_visual.py Route12`: 12 capturas.

## Route 12 (18/12) — River Bend, etapa 2: eventos

**Eventos (zona `017_R12`, patch 0777; script de nível vazio e item no 0778; gerador `eventos_gba.py`, função
`route12`):**

| Evento do GBA | Posição (GBA) | Evento do DS | Boneco |
|---|---|---|---|
| Artur (Fisherman, slot 409, visão 2) | (20,12), olha para a esquerda | pescador Kyle da Route 12 de Kanto | `SPRITE_FISHING_2` |
| Bia (Picnicker, slot 454, visão 1) | (4,18), olha para a direita | pescador Martin | `SPRITE_PICNICGIRL_2` |
| Nico (Camper, slot 417, visão 1) | (29,20), olha para a direita | pescador Stephen | `SPRITE_CAMPBOY_2` |
| Mystic Water (`FLAG_HT_R12_ITEM_1`) | (14,6) | bola do Ice Heal das Seafoam (D11R0102), item trocado no 0141 (222) | — |
| Water Stone (`FLAG_HT_R12_ITEM_2`) | (19,23) | bola da Water Stone das Seafoam (D11R0103) | — |
| Big Pearl (`FLAG_HT_R12_ITEM_3`) | (33,25) | bola da Big Pearl das Seafoam (D11R0104) | — |
| placa leste (`Palm250_SignEast`) | (37,13) | zona da Route 5 (`011_R06`, 0728): script 005 do overlay 0184 (`.equ` no 0729) | — |

- **Treinadores:** times, classes (Fisherman, Picnicker, Camper do HGSS) e falas do GBA já estavam no `0100` desde a
  Fase 1; aqui só entram no mapa, parados e com a visão do GBA.
- **Saem da Route 12 de Kanto** (escondidos com `FLAG_GOT_TRAINER_CARD`): os outros treinadores (6 bonecos), o Cameron, a mulher,
  o Snorlax e os meninos, as árvores de corte e as 2 bolas (Calcium e Yellow Flute, que são a Damp Rock e o Max Repel
  da Route 10). Tirados: as 2 placas, o Elixir escondido e os 2 warps (portão da Route 11 e casa do pescador, sem acesso
  em Lunia). O script de nível (dia do Cameron e Snorlax) fica vazio.
- **Flags dos itens:** `flags.py` ganhou as 3 flags das bolas das Seafoam na quarta faixa (`INALCANCAVEIS`). A prova roda
  a cada execução: todos os usos nas zonas `D11R0102-0104`, nenhum desses mapas alcançável, nada no código C. As flags da
  Route 10 (`FLAG_HIDE_ITEMBALL_R12_CALCIUM` e `_YELLOW_FLUTE`) não são usadas aqui.
- **Placa:** texto do GBA no banco 334, mensagem 6 (`texts.json`), na janela de placa do HGSS (`trainer_tips 6` +
  `std_signpost`, como a placa da Route 12 de Kanto). As placas antigas da Route 5 continuam na caixa de fala.
- **Selvagens:** `map_bindings.json` liga `MAP_PALM_ROUTE12` à `ENCDATA_R12_ROUTE_12` (tabela 92 do header 20):
  - terra Lv 26-29: Tympole, Ducklett, Corphish e Froakie;
  - surf: Basculin, Ducklett e Corphish;
  - pesca (vara velha, boa e super): Basculin e Corphish;
  - taxas 20/4/30.

  A conversão é a de sempre do `convert_encounters.py` (patch 0200).
- **Música:** fica a do header (a da Route 12 de Kanto). No GBA é `MUS_ROUTE104`. A escolha está em aberto com o diretor.
- **Regeneração:** com 0700-0774 desfeitos (e 0750 e 0753 reaplicados, porque o `storm_trilha` precisa do
  `hollowtide_cabecalhos.s`), o `eventos_gba.py` só mudou o 0728 e o 0729 e criou o 0777 e o 0778. Os outros 64 patches
  saíram iguais.

**Teste dirigido (`qa_route12_eventos.py`, 23/23)**, na ROM com `provas/visual` e `provas/porygon`:
- Arquivos:
  - a placa no banco 334;
  - os 3 times e falas no 0100;
  - as 3 bolas no `scr_seq_0141`;
  - a tabela 92 do `encounters.narc` igual à do GBA (taxas, terra, surf e as três varas).
- Cada treinador, numa sessão só:
  - antes: a flag de vencido desligada, e ele vê, vem e fala a abertura (páginas contadas);
  - a luta: o time do slot (espécie e nível de cada Pokémon na memória da batalha);
  - depois: a flag ligada, e a fala de depois sem nova luta.
- Os 3 itens: a caixa aparece e a flag nova liga; as 2 flags da Route 10 continuam desligadas.
- A placa leste abre a janela de placa (não a caixa de fala), no header da Route 5.
- A tabela 92 inteira aparece na RAM depois de entrar na Route 12. No mato alto começa uma luta com um Pokémon da tabela
  do GBA.

**Outras conferências:**
- Na ROM com `provas/visual` e `provas/porygon`:
  - `qa_route12` 11/11;
  - `qa_route5` 11/11;
  - `qa_route10` 12/12 + sessão: as bolas da Route 10 que usam as flags da Route 12 de Kanto continuam dando a Damp
    Rock e o Max Repel.
- Na ROM só com `provas/visual`: `qa_tradepost` 24/24.
- `flags.py`: sem nenhuma flag nova "deixou de ser exclusiva".

**Regressão 73 (52/52).** Entraram `qa_route12` e `qa_route12_eventos`. O `qa_voltara_ginasio` falhou três vezes
igual: o recruta 2 do saguão do Data Center leva ~390 quadros para chegar e falar, e o teste só esperava 360, então a
luta caía no meio do caminho e era perdida. Corrigido só o teste (8cbc786c; o jogo não mudou) e o teste passou. A
execução foi cortada pelo limite de tempo e retomada pelos marcadores. ROM de entrega `conteudo73.nds` (SHA-1
ad7e216b…), com a ROM do Platinum presente.

**Próxima etapa:** ferrovia, estalagem e página do Hollowtide nos créditos.

## Ferrovia, estalagem e páginas do Hollowtide nos créditos (18/12)

**Levantamento (GBA, `AUDITORIA_GBA_2026-11-18.md` seção 30):**

| Item do GBA | No DS | Onde |
|---|---|---|
| Ferrovia: estações de Voltara, Tradepost e Ferralia com saguão, bilheteira (as outras duas cidades), dois viajantes, funcionário; trens suspensos até `FLAG_HT_VOLTARA_DONE` | já estava | Voltara etapa 4a (03/12), interiores de Ferralia e Tradepost (30/11); `qa_voltara_estacao` |
| Estalagem da Passway: pernoite que cura | já estava | Passway (02/12), overlay 0771; `qa_passway_interiores` |
| Hóspede acompanhando a história (trens depois de Voltara; trilha do cume no pós-jogo) | já estava | Cap. 12 etapa 2b (17/12); `qa_storm3` |
| Créditos: título do Hollowtide e duas páginas depois dele; os originais continuam | **faltava** | esta etapa |

**Créditos (o staff roll do HeartGold é o overlay 76):**
- Título (banco 440, mensagem 0): "POKéMON HOLLOWTIDE / Created by respectlol1", no lugar de "Pokémon HeartGold Version /
  Staff Credits" (o GBA troca o título do Emerald do mesmo jeito).
- Páginas 1 e 2, novas: "Built on" / "BluRosie / hg-engine" e "A fan project" / "POKéMON belongs to / Nintendo,
  Creatures / and GAME FREAK" (mensagens 253-256 do banco 440, vazias no HGSS). Título verde em x 20, nomes em x 40,
  como as páginas do HeartGold. O "Built on" do GBA (pret / pokeemerald, RHH / pokeemerald-expansion) vira o hg-engine
  (`DECISOES.md`, 18/12).
- As 42 páginas do HeartGold seguem, todas, na mesma ordem (agora páginas 3-44).
- **Tempo:** os créditos acabam no quadro 4976, com a música. As páginas novas duram 105 (como o título). As originais
  seguintes ficam cerca de 5% mais curtas (×0,953: 100 em vez de ~105), com as mesmas folgas entre elas; a última
  termina no mesmo quadro de antes (4987).
- **Ferramenta:** `creditos.py` (passo novo do `build.sh`, depois das músicas) com `patches/content/creditos.json`.
  - Lê as duas tabelas do overlay 76 na ROM: tempos (43 × início/duração) e linhas (251 × página, x, y, mensagem).
  - Grava as novas no fim do overlay, que cresce de 0x2EA0 para 0x374C bytes e vai sem compressão. Nenhum overlay
    começa nessa faixa.
  - Troca os três ponteiros e os três limites: 45 páginas e 255 linhas. A linha é um u8, então este é o máximo.
  - Nada da Nintendo vai para o git: as tabelas saem da ROM a cada build.

**Teste dirigido (`qa_creditos.py`, 13 conferências, na ROM de conteúdo + `provas/visual` + `provas/porygon`):**
- textos do banco 440;
- tabelas na ROM: 45/255, as páginas novas, as 251 linhas do HGSS mantidas, o fim e as folgas;
- com o `hof_credits` posto pelo PC da prova:
  - os ponteiros e os limites na RAM;
  - as 45 páginas em ordem, cada uma no seu quadro (lido da estrutura dos créditos);
  - a última linha lida, a 255;
  - capturas das duas telas de cada página (o texto troca de tela com a cena);
- o CONTINUE de volta ao quarto.

As capturas foram revistas: título, "Built on", "A fan project", "Director" e a última página ("Executive Producer /
Tsunekazu Ishihara", na tela de baixo).

**Testes vizinhos** (mesma ROM, novo estado do quarto): `qa_creditos` ok, `qa_liga3` ok (Hall da Fama, créditos e
CONTINUE) e `qa_poscreditos` ok. Logs em `$S/fer`. A ferrovia e a estalagem não mudaram e não foram testadas de novo.

**Perguntas ao diretor:**
1. Citar também a base do jogo original no "Built on" ("pret / pokeemerald, RHH / pokeemerald-expansion")?
2. Manter as páginas do HeartGold 5% mais curtas, ou deixar as páginas novas mais curtas?
