# Decisões de produção — trilha GBA (respondidas em 18/11/2026)

Fonte: respostas do diretor criativo (via ChatGPT) às perguntas de abertura. Prevalecem sobre documentos históricos.
GBA e DS compartilham cânone, personagens, narrativa e progressão; diferenças de engine não autorizam mudanças criativas.

## Identidade

- Região: **Lunia**. Título: **Pokémon Hollowtide**. Créditos: **"Created by respectlol1"**.
- Jogo integralmente em **inglês**.

| Original (PT, DS) | GBA (EN) | Líder / função |
|---|---|---|
| Vila Inicial | Dawnmere Village | casa, Prof. Alex |
| Rota 01 | Route 1 | |
| Vila da Colheita | Harvestvale | Nevard (Grass) |
| Rota 02 | Route 2 | |
| Cidade da Brisa | Breezeport City | Jay (Ghost) |
| Rota 03 | Route 3 | |
| Ferrália | Ferralia City | Vessel (Steel) |
| Rota 04 | Route 4 | |
| Entreposto Comercial | Tradepost | sem ginásio |
| Rota 05 | Route 5 | |
| Cidade dos Pilares | Pillarton City | Tchum (Ground) |
| Rota 06 | Route 6 | |
| Vila Serenia | Serenia Village | Jade (Psychic) |
| Rota 07 | Route 7 | |
| Cidade do Horizonte | Horizon City | Chelsia (Fairy) |
| Rota 08 | Route 8 | |
| Vila da Passagem | Passway Village | sem ginásio |
| Rota 09 | Route 9 | |
| Voltara | Voltara City | Hoc (Electric) |
| Rota 10 | Route 10 | |
| Cidade das Marés | Tidemouth City | Nami (Water) |
| Rota 11 | Route 11 | |
| Liga Pokémon | Pokémon League | Elite + Doge |
| Rota 12 Desvio do Rio | Route 12 (River Bend) | opcional |
| Rota 13 Bosque Espelhado | Route 13 (Mirror Grove) | opcional |
| Rota 14 Mirante de Atlas | Route 14 (Atlas Lookout) | opcional |
| Rota 15 Gruta Costeira | Route 15 (Coastal Grotto) | opcional |

## Sistemas

- Dificuldade moderada, sem punição artificial; IA inteligente nos líderes; sem level cap.
- **Exp. Share sempre ativo** (flag ligada no início); balancear níveis considerando isso.
- Mecânicas modernas até Gen 9 (Fada, físico/especial, habilidades). **Sem Dynamax, Z-Moves e Tera** para ninguém.
- **Mega Evolução do jogador só após a Liga** (Key Stone/Mega Ring no pós-jogo). Pkas é a primeira Mega mostrada (Mega Charizard X); Doge fecha com Mega Latios.
- Pokédex regional curada (~250 espécies, todas as gerações, por bioma). Iniciais Snivy/Fennekin/Mudkip e espécies dos times principais obrigatórias. **Kyogre e Lugia nunca como encontro selvagem comum.**
- Pokémon seguidor e dia/noite por relógio: ativos, com verificação de sprites/paletas.
- Sem HMs obrigatórias: habilidades de campo/itens-chave, mantendo bloqueios que fazem sentido.
  - 20/11 (diretor: "você decide" / "o ponto mais coeso para entregar o surf"): a Nami entrega a **HM03 Surf** no fim
    do Complexo Oceânico (ela chega montada no Wailord; levou o jogador de barco até ali). A **HM07 Waterfall** continua HM
    (trocar por TM renumeraria as HMs dos saves), mas as HMs passam a poder ser esquecidas (`P_CAN_FORGET_HIDDEN_MOVE`).
- **Sem rival.**
- Rotas 12–15 no jogo base, com exploração e recompensas.
- Sem Battle Frontier/revanches extensas. Pós-jogo obrigatório: Cynthia, Tavinho, Primal Kyogre, Medalhão de Atlas, resolução em Hoenn — com narrativa, não batalha avulsa.

## Narrativa e arte

- Sem bordões obrigatórios; personalidade documentada, diálogos naturais. Tchum tem trocadilhos.
- Medalhão de Atlas: a mãe entrega no prólogo como herança, item-chave sem poder; origem revelada aos poucos até o pós-jogo; **sem parentesco biológico** do protagonista com Atlas.
- Corcovado, Paulista, Serra do Mar etc. só como referência; locais com nomes fictícios.
- Team Palm: recoloração provisória verde-oliva escura de sprites existentes, sem alterar globalmente sprites usados em outros lugares; sem futebol.
- Música: faixas existentes do Emerald/Expansion por atmosfera.
- Cynthia (20/11, pedido do diretor): retrato de batalha e boneco de mapa extraídos da hack *PK Black Pearl EMR*
  (ROM fornecida pelo diretor; o retrato é o sprite oficial de Platinum convertido para GBA). Arquivos
  `graphics/trainers/front_pics/champion_cynthia.png`, `graphics/object_events/pics/people/champion_cynthia.png` e
  `graphics/object_events/palettes/champion_cynthia.pal`. A hack não tem tema musical da Cynthia (tabela de músicas igual
  à do Emerald). As músicas vieram depois, em MIDI enviado pelo diretor: tema de pré-batalha (só no diálogo antes da luta)
  e tema de batalha próprios.

## Versão DS (HeartGold + hg-engine)

- 24/11 (diretor): a Jay entrega o **TM65 Shadow Claw** no lugar do TM Hex do GBA (o hg-engine não tem TM de Hex).
- 24/11 (diretor, resposta à auditoria CP-DS-00/01): **mapas originais são obrigatórios**. O caminho A (mapas de
  Johto intactos com eventos de Lunia) vale só como protótipo funcional; a versão final tem geografia, rotas e
  ambientes próprios de Lunia, coerentes com o Town Map (recursos, objetos, tilesets e técnicas de HGSS podem ser
  reutilizados; mapas inteiros de Johto como localidades definitivas, não).
  - Route 1: três setores, direção **norte → sul**.
  - Route 2: sai do **sudeste de Harvestvale**, perto do ginásio; campo → vegetação costeira → praia → Breezeport,
    por conexões exteriores naturais (sem guarita/porta).
  - Breezeport: **6 setores em 3 × 2**, com praia, orla, farol, **montanha (obrigatória)**, residências, comércio,
    Centro, Mart, ginásio da Jay.
  - Route 3: sai pelo **oeste/noroeste** de Breezeport; praia → costa → encosta → serra → planalto → Ferralia. A saída
    norte de Olivine não é definitiva; pendente até haver o mapa.
  - Ferralia: metrópole (São Paulo; referências Goldenrod, Saffron, Castelia), sem áreas vazias.
  - Textos: livro do laboratório = "A field guide to Pokémon habitats and care. Professor Alex has marked several
    pages for new Trainers."; sem loja de departamentos: "You can stock up on supplies at the Poké Mart."
  - SAVE/CONTINUE só vale validado com o emulador encerrado e reaberto (sem savestate).
  - Antes de construir Lunia: prova de terreno 3D próprio (caminho, vegetação, desnível real, objeto, colisão,
    alturas, conexão, entrada e retorno) validada no DeSmuME.
  - **Push remoto suspenso** até o diretor pedir a publicação; commits locais e ramos isolados; nada de force push.
  - Ordem: CP-DS-02 → CP-DS-02B (save) → CP-DS-03A (pipeline de mapas) → CP-DS-03B (primeira localidade original).
- 24/11 (diretor, decisões do CP-DS-03B): células do mapa-múndi **a critério do Claude**; **seguir à risca o GBA**
  (os mapas autorais do GBA 23ap, convertidos para o DS, com a mesma geometria); saída de Dawnmere **a leste**, como
  no GBA (as adaptações para "oeste" do protótipo deixam de valer quando os mapas originais entrarem).

## Entrega

- Patch `.xdelta` sobre Pokémon Emerald (U), SHA-1 `f3ae088181bf583e55daf962a92bb46f4f1d07b7`, com conferência de hash; código-fonte, build e instruções. Sem ROM comercial.
- Ambiente de teste do usuário: **mGBA no Windows** — verificar saves e integridade do patch.

## 24/11/2026 (noite) — CP-DS-03B etapa 6: mapas originais na build de conteúdo

- Dawnmere, Route 1 e Harvestvale convertidos do GBA substituem o protótipo do caminho A na build de conteúdo.
- As adaptações de direção feitas para o protótipo nesses três mapas voltam ao texto do GBA.
- Ponte provisória (decisão minha, para o jogo seguir jogável): a saída sul de Harvestvale (GBA) leva à Route 2 do
  protótipo, e descendo a Route 2 volta-se a Harvestvale. Sai quando a Route 2 for convertida (Route 2 = etapa
  seguinte, saindo do sudeste de Harvestvale, como o diretor definiu).
- Construções: o laboratório do Prof. Alex usa o modelo do laboratório de Pallet, com a porta 1 tile a oeste do GBA.
  É o único laboratório do HGSS que cabe na planta. O ginásio do Nevard usa o de Celadon (tipo Planta).

## 24/11/2026 (noite) — CP-DS-03B: Route 2 original e nova posição do desenho

- O desenho de Lunia foi para as células (0,0) em diante da matriz 0 (vazias no HGSS), deslocado (30,21). Cada
  célula tem um header só, e esse deslocamento faz cada célula ter um mapa só. Corrige a placa sul e os encontros do
  fim da Route 1, que estavam numa célula de Harvestvale.
- Adaptação mínima: o fazendeiro e a chegada de Harvestvale descem 3 linhas, porque as 5 primeiras linhas de
  Harvestvale ficam numa célula da Route 1.
- Route 2 convertida do GBA, abaixo de Harvestvale, com ligação a pé. A ponte provisória passa para a saída sul da
  Route 2 → guarita → Breezeport do protótipo.

## 24/11/2026 (noite) — publicação

- O diretor autorizou voltar a publicar ("volta com os pushes quando julgar necessário, e vai seguindo"). Publico as
  entregas validadas no branch claude/new-session-tnwrgl, sem force push e sem ROM ou save.

## 24/11/2026 (noite) — Breezeport original

- Breezeport convertida do GBA abaixo da Route 2, com ligação a pé (sem a guarita do protótipo).
- A saída para a Route 3 volta a ser a borda oeste (GBA). A Route 3 ainda é a do protótipo (Route 39), então há uma
  ponte provisória nos dois sentidos, depois da Jay.
- O teatro usa o modelo do ginásio de Olivine (a porta central coincide com a do GBA). A loja de departamentos fica
  decorativa, como o diretor decidiu.
- Farol: o diretor autorizou o farol de Olivine. Ele fica na ponta de areia abaixo do faroleiro e da casa dele
  (GBA 61–68 × 48–54), decorativo.

## 25/11/2026 — auditoria corretiva de acabamento dos mapas do DS
- Correções de acabamento entram no conversor e no gerador (`gba2grade.py`, `mapa_grade.py`, `mapa_global.py`),
  nunca à mão num mapa: assim cada tipo de erro sai do mapa inteiro. O GBA segue congelado em 23ap.
- Árvores no padrão da Route 29: `tree01` (árvore inteira, 4 tiles) e `tree01_re` (fileira). Os arbustos de 1 tile
  do GBA viram árvores em meia escala.
- Lampiões do GBA → poste de Olivine (`as_light`). Pedras soltas → bloco de rocha. Nenhum tile bloqueado fica sem
  modelo visível.
- A colisão não muda numa rodada de acabamento sem estar listada: `check_colisao.py --antes` compara as builds.
- Um modelo de construção tem de estar na lista de toda célula de onde é visto (`check_construcoes.py`).

## 25/11/2026 — Route 3 original
- O diretor mandou seguir (o laboratório fica de lado): a Route 3 do GBA entra no desenho, a oeste de Breezeport, no
  header da Route 39 (a Route 3 do protótipo). Ferralia ainda não.
- Mapas que o GBA desenha planos, com paredões e escadas só no desenho, ganham patamares no DS: cada escada sobe um
  nível (`TERRACOS` em `gba2grade.py`).
- Os NPCs do HGSS que não existem em Lunia ficam escondidos (`hidden_flag FLAG_GOT_TRAINER_CARD`), em vez de apagados:
  os ids dos objetos e dos scripts continuam válidos.
- Depois da Jay, a saída oeste de Breezeport leva à Route 3 a pé; a ponte provisória para a Route 39 saiu.

## 18/12/2026 — Ferrovia, estalagem e páginas do Hollowtide nos créditos
- **Ferrovia e estalagem já estavam no DS** (nada refeito): as três estações com saguão, atendente que oferece as
  outras duas cidades depois de `FLAG_HT_VOLTARA_DONE`, dois viajantes e funcionário (Voltara etapa 4, 03/12;
  `qa_voltara_estacao`); a pousada da Passway com pernoite que cura (02/12; `qa_passway_interiores`) e a hóspede com as
  duas variantes do GBA (17/12; `qa_storm3`).
- **Créditos, como no GBA (`src/data/credits.h`):** o título do HeartGold ("Pokémon HeartGold Version / Staff Credits",
  banco 440, mensagem 0) vira o do GBA, "POKéMON HOLLOWTIDE / Created by respectlol1"; logo depois entram duas páginas,
  "Built on" e "A fan project — POKéMON belongs to / Nintendo, Creatures / and GAME FREAK"; os créditos do HeartGold
  continuam todos, na mesma ordem.
- **"Built on" no DS = "BluRosie / hg-engine".** _Por quê:_ o GBA diz "pret / pokeemerald, RHH /
  pokeemerald-expansion", que é a base dele; o DS é feito sobre o hg-engine (da BluRosie). Os créditos do hg-engine
  no repositório dele (`CREDITS.md`) não mudam. Citar também a base do GBA é pergunta ao diretor.
- **Visual e tempo:** as páginas novas seguem o padrão do HeartGold (título em verde, nomes uma linha abaixo) e duram
  o mesmo que o título (105). _Por quê:_ os créditos acabam junto com a música (quadro 4976); para caber, as 42 páginas
  originais seguintes ficam cerca de 5% mais curtas (100 em vez de ~105), com as mesmas folgas entre elas.
- **Como:** passo novo do build, `tools/hollowtide_ds/creditos.py` com `patches/content/creditos.json`: lê as tabelas
  do overlay 76 na ROM, põe as novas no fim do overlay e troca os ponteiros e os limites (45 páginas, 255 linhas;
  a linha é um u8, então cabem no máximo 4 linhas novas). Nada da Nintendo vai para o git.

## 18/12/2026 — Route 12 River Bend (rota opcional), etapa 1: mapa
- **Lugar:** a oeste da Route 5, na posição da ligação do GBA (deslocamento 15): colunas 30-69 e linhas 443-472 do
  desenho, nas células (0-1, 13-14), que eram só árvores. A divisa é contínua, sem portão: a estrada da Route 12 continua
  o tabuado do braço oeste da Route 5, que o mapa da Route 5 já trazia. _Por quê:_ é a ligação do GBA, e a Route 5 já
  estava no lugar.
- **Faixa leste:** as 6 colunas do leste da Route 12 (com a placa) caem nas células da Route 5. Ali o nome do lugar
  continua "Route 5" até o jogador passar da 7ª coluna, e a placa fica na zona de eventos da Route 5. _Por quê:_ cada
  célula de 32×32 tem um só header; é o mesmo caso da faixa sul de Pillarton.
- **Header:** a Route 12 de Kanto (`MAP_R12`, área 14, a de Lavender). Ela já se chama "Route 12" no jogo, sem mexer no
  texto. _Por quê:_ a área da Route 5 (Vermilion) não tem header livre. Esta tem as mesmas texturas de chão que o
  gerador usa (grama, caminho, mato, rio, flores, árvores), então a divisa troca de área sem tile branco. A Route 12 de
  Kanto também é a rota do rio e da pesca.
- **Conversão fiel:** rio em S, tabuado, prados com mato alto, areia, flores e as duas pedras (blocos de rocha), sem
  nenhum metatile novo na tabela. O tabuado vira caminho sobre o rio, como na Route 5. O rio sai pelas bordas norte e
  sul, como no GBA. Ao sul ele segue 7 tiles pelas árvores, pela regra geral do gerador (a água continua além do mapa), e
  acaba antes da Route 4.
- **Fica para a etapa 2:** Artur, Bia, Nico, os três itens, o texto da placa e os encontros. Até lá, o mato alto usa
  os selvagens da Route 12 de Kanto, e a música é a do header de Kanto.

## 18/12/2026 — Route 12 River Bend, etapa 2: eventos
- **Treinadores:** Artur (pescador), Bia (piquenique) e Nico (campista) nas posições, direções e visões do GBA (2, 1 e
  1), com os times e as falas do GBA que o `0100` já tinha (slots 409, 454 e 417, as vagas de Barny, Hailey e Clark).
  Ficam em três pescadores da Route 12 de Kanto, com os bonecos que Lunia já usa para essas classes (`SPRITE_FISHING_2`,
  `SPRITE_PICNICGIRL_2`, `SPRITE_CAMPBOY_2`). _Por quê:_ o HGSS tem as três classes, então título e retrato de batalha
  são os do GBA.
- **O resto da Route 12 de Kanto sai:** os outros treinadores, o Cameron, o Snorlax, as árvores de corte e as duas
  bolas ficam escondidos. As placas, o item escondido e as duas portas (portão da Route 11 e casa do pescador) saem. O
  script de nível (Cameron e Snorlax) fica vazio. _Por quê:_ o mapa do GBA não tem nada disso.
- **Itens com flags próprias:** as duas bolas da Route 12 de Kanto já são a Damp Rock e o Max Repel da Route 10, com as
  flags delas. Os itens da River Bend usam três bolas das Seafoam Islands, que Lunia não alcança:
  - a do Ice Heal vira a Mystic Water;
  - a da Water Stone e a da Big Pearl ficam como estão.

  As flags são as dessas bolas (`FLAG_HT_R12_ITEM_1-3`), provadas livres pelo `flags.py` (quarta faixa: todos os usos
  em mapas que Lunia não alcança). _Por quê:_ reusar as flags da Route 12 de Kanto faria um item sumir quando o
  jogador pegasse o outro.
- **Placa leste:** cai nas células da Route 5, então é o script 005 do overlay da Route 5, com o texto do GBA no banco
  334. Abre a janela de placa do HGSS, como a placa da Route 12 de Kanto. _Por quê:_ é uma placa de rota; as placas
  novas abrem a janela de placa (como a da Storm Ridge).
- **Selvagens:** a tabela da Route 12 de Kanto (92) passa a ter terra, surf e pesca do GBA, na conversão de sempre
  (`convert_encounters.py`). O surf abre com a HM03 da Nami, como no GBA. _Por quê:_ fiel ao GBA.
- **Música:** fica a do header da Route 12 de Kanto. Está em aberto com o diretor.
- **Teste (`qa_voltara_ginasio.py`, regressão 73):** na sessão da porta, o teste agora espera até 540 quadros pela luta
  com o recruta 2 do saguão, depois de descer pelo elevador (antes eram 360). Se o jogador não sair para Voltara, o
  teste falha com o motivo, em vez de dar erro no `goto`. O jogo não mudou. _Por quê:_ o recruta (6,3) vê o jogador
  chegar em (3,3), anda até ele e só abre a fala uns 390 quadros depois do passo no elevador. Com a espera curta, a luta
  começava dentro do `goto` do saguão, com o `fight()` do `qa_cap1`, que perdeu. O jogador acordava em casa e o `goto`
  de Voltara dava `KeyError`. Nenhuma conferência saiu.

## 18/12 Cap. 12 músicas
- **Onde entram:** cinco sequências novas nas vagas vazias do SDAT do HGSS entre `SEQ_BGM_END` e os efeitos do Platinum
  (1362-1366, `SEQ_HT_*`, patch 0776), montadas na ROM pronta por `sdat_musica.py` a partir de `musica.json` (passo
  novo do `build.sh`). Os bancos novos ficam nas vagas 739-743. _Por quê:_ nenhuma música usada em Lunia é trocada; um
  banco acrescentado no fim da lista (≥ 778) não carrega no jogo (testado).
- **Cynthia (encontro e luta):** as sequências oficiais do Platinum EUA (`SEQ_EYE_CHAMP` no aviso da Storm Ridge,
  `SEQ_BA_CHANP` na luta, pela classe `TRAINERCLASS_CHAMPION_CYNTHIA` com a combinação nova
  `ANIM_MUSIC_COMBO_HT_CYNTHIA`; a animação de entrada continua a do campeão). O build tira as sequências e as ondas da
  ROM do Platinum do diretor (`HT_PLATINUM_ROM` ou `../platinum/platinum_us.nds` ao lado da pasta da ROM do HeartGold,
  SHA-1 conferido); nada do Platinum vai para o git. Sem a ROM, as vagas recebem as provisórias de 17/12 (tema do
  Eusine e luta do campeão do HGSS) e o build segue com aviso.
- **Memória do som:** o HGSS deixa ~430 KB de amostras comuns e os efeitos sonoros sempre carregados; para a música do
  momento sobram ~62 KB no campo e ~78 KB na luta da crista (medido). As ondas do Platinum que o HGSS já tem iguais
  ficam com as dele; o tema de encontro cabe inteiro; o de luta precisa de ~106 KB de ondas que o HGSS não tem, então
  as maiores tocam com metade da taxa (algumas, de taxa alta, com 1/4 ou 1/8). Notas, arranjo e instrumentos são os do
  Platinum. _Por quê:_ é o único jeito de a luta ter som sem tirar efeitos sonoros do jogo.
- **Hoenn (Route 120, Cave of Origin, Abnormal Weather):** convertidas dos MIDIs do repositório GBA com as amostras do
  próprio voicegroup de cada música (não com um banco do HGSS): Route 120 na trilha, na crista e no cume (headers 32 e
  90), Cave of Origin na caverna do Steven (462) e Abnormal Weather no epílogo (header 526 e a cena, overlay 0135), como
  no GBA. Volume do MIDI corrigido para a escala do DS; as vozes do Game Boy (quadrada, onda, ruído) viram amostras curtas.
  Para caber na memória do campo, algumas amostras grandes viram ADPCM e poucas (trompa, cordas) tocam com metade ou 1/4
  da taxa. _Por quê:_ decisão do diretor (17/12, item 3): as músicas do jogo original, não equivalentes do HeartGold.
- **Fica como estava:** a música do Tavinho antes da luta (`SEQ_GS_VS_KODAI`, o arranjo do HGSS do mesmo tema do GBA) e a
  da cabana da Joy (header do HGSS).
- **Teste (`qa_storm2.py`):** a página só conta como pronta com o texto parado por duas amostras seguidas (16 quadros).
  _Por quê:_ o texto anda de 4 em 4 quadros com pausas de 8; com a música nova o tempo mudou 2 quadros e a amostra única
  caía na pausa, dando "Will you turn back?" por pronta antes do fim (o menu SIM/NÃO do jogo aparece 8 quadros depois
  do texto nas duas versões; não é atraso do jogo).
- **Levado ao diretor (18/12; sem resposta = manter como está):** (a) qualidade reduzida de algumas amostras na luta
  da Cynthia e na trompa/cordas de Hoenn, ou trocar esses instrumentos pelos do HGSS; (b) tema de encontro da Cynthia
  mais alto que as músicas de campo; (c) músicas do Tavinho e da cabana mantidas. WAVs enviados ao diretor.
- **Regressão 72 (50/50)** com as músicas e as copas novas; registro em `CP-DS-03B_PLANO_SETORES.md`.

## 17/12 Cap. 12 etapa 2b
- **Cume (Palm240_*):** Tavinho em (11,6) e Doge em (12,15), escondido até a cena (`FLAG_HT_HIDE_SUMMIT_DOGE`, ligada
  pelo header ao carregar o mapa antes do epílogo). Os gatilhos (11-12,9) fazem a cena do GBA: o jogador olha para cima,
  o Tavinho fala, o Kyogre grita e vem a luta com o slot 476 (o time do GBA; o Kyogre com a Blue Orb vira Primal ao
  entrar, recurso do próprio hg-engine). Depois: Medalhão de Atlas, o Doge chega, a entrega, `VAR_HT_EPILOGUE` = 1 e
  warp para a câmara do epílogo. Falando com o Tavinho antes da luta, ele só olha (como no GBA).
- **Vento:** o gatilho (7,14) na frente da boca da caverna mostra a fala do GBA e faz o jogador descer um passo até
  `FLAG_HT_SUMMIT_DONE`. _Por quê:_ `Palm242_HollowWind`.
- **Epílogo ("Marine Cave", `D52R0103`):** o Rayquaza vira o Kyogre (boneco parado do HGSS, no lugar onde a câmara do
  Kyogre o mostra) e o Doge fica 5 tiles abaixo, como no GBA. A cena roda pela tabela de quadros do header
  (`VAR_HT_EPILOGUE` = 1): o jogador fica invisível (e o Pokémon que o segue, se houver), as três falas, o brilho da orbe
  (`SEQ_SE_GS_TAMA`, o equivalente do `SE_ORB`/`SE_TAMA`), o Kyogre some, `VAR_HT_EPILOGUE` = 2 e a volta ao cume (11,8).
- **Fim (Palm240_Ending):** tabela de quadros do cume com `VAR_HT_EPILOGUE` = 2: as falas da volta, a tela final e o
  Mega Ring; a variável vai a 3. Depois o Doge fica em (12,7) olhando para baixo (script do header).
- **Tela escura com texto:** no GBA a entrega e a frase final aparecem com a tela já escura. No HGSS o escurecimento é
  o brilho das duas telas inteiras e apaga também a caixa de texto (testado: tela toda preta e o script parado na fala).
  A fala vem logo antes de escurecer; na tela final a tela fica escura ~1,5 s e volta. _Por quê:_ sem comando de script
  para escurecer só o mapa; mostrar texto no preto pediria código novo no hg-engine.
- **Mega Ring:** quem entrega é o Doge, no fim, com a dica da caverna, e pela fala dele se o jogador sair antes (decisão
  do diretor registrada no GBA, auditoria seção 33). O item é o `ITEM_MEGA_RING` do hg-engine; além dele, a cena liga a
  `FLAG_MEGA_EVOLUTION_ENABLED` (2518). _Por quê:_ no GBA ter o Mega Ring libera a Mega Evolução; no hg-engine quem
  libera o botão é essa flag (reservada pelo próprio hg-engine, sem uso no HGSS).
- **Bonecos provisórios:** Doge = o da Liga (`SPRITE_WATARU`) no cume e no epílogo; Tavinho = o Red do HGSS
  (`SPRITE_RED`), o mesmo do retrato de batalha dele (classe `PKMN_TRAINER_RED`, slot 476).
- **Músicas provisórias (pontos de troca):** antes da luta, `HT_MUS_TAVINHO` no overlay 0949 = `SEQ_GS_VS_KODAI` (a luta
  contra Kyogre/Groudon do HGSS; no GBA `MUS_VS_KYOGRE_GROUDON`); a luta segue a classe do slot 476; epílogo,
  `HT_MUS_EPILOGO` no overlay 0135 = a do header da câmara (no GBA `MUS_ABNORMAL_WEATHER`); montanha, a dos headers 32
  e 90 (`armips/asm/hollowtide_cabecalhos.s`).
- **Clima:** trilha, crista e cume com trovoada (byte do clima dos headers 32 e 90 = 4), como o
  `WEATHER_RAIN_THUNDERSTORM` do GBA. **Pendente:** o sol depois do epílogo (`Palm24x_Sunny`). O HGSS não tem comando de
  script para trocar o clima; pediria um gancho no hg-engine. Até lá a trovoada continua depois do epílogo.
- **Hóspede da pousada:** as duas variantes do GBA (`Palm182_InnGuest`): os trens depois de Voltara e a trilha do cume
  no pós-jogo (esta vale primeiro).

## 17/12 Cap. 12 etapa 2a
- **Flags livres de verdade:** as 8 bolas da montanha usavam flags de bolas de outros mapas (Mt. Silver de dentro,
  Diglett's Cave, Mt. Mortar, Bell Tower). Agora têm flags próprias em `flags.json` (`FLAG_HT_STORM_TRAIL_ITEM_1-3`,
  `FLAG_HT_STORM_RIDGE_ITEM_1-2`, `FLAG_HT_HOLLOW_ITEM_1-3`), e também as da história do Cap. 12 (`FLAG_HT_STEVEN_MET`,
  `_LEON_MET`, `_CYNTHIA_DONE`, `_SUMMIT_DONE`, `_HIDE_SUMMIT_DOGE`, `_RECEIVED_KEY_STONE`) e a `VAR_HT_EPILOGUE`.
  _Por quê:_ as três faixas do `flags.py` acabaram. A quarta faixa usa flags (bolas da Bell Tower; presentes de NPCs de
  Mahogany, Lake of Rage, Route 37, 40 e 43 e Dark Cave; a `VAR_UNK_4086` da Route 14) cujos usos estão todos em mapas
  que Lunia não alcança. O `flags.py` prova isso a cada execução: busca a partir do desenho, dos pontos de Voar e do
  quarto, seguindo warps e qualquer mapa citado num script alcançável (conservadora: o Mt. Silver de dentro conta
  como alcançável, por isso as bolas dele saíram).
- **Steven e Leon na trilha:** cenas únicas do GBA, sem luta (o GBA não tem luta com eles; seção 29 da auditoria): os
  gatilhos (19-20,38) e (7-11,20) fazem o jogador olhar e eles falam; depois, a outra fala. O grito do Charizard fica
  na cena do Leon. _Por quê:_ roteiro do GBA. Bonecos: Steven com o do HGSS (`SPRITE_DAIGO`, o do museu de Pewter);
  Leon provisório (Ace Trainer do HGSS). Metagross e Charizard não aparecem (decisão do diretor); as falas deles não
  entram.
- **Leon duas vezes:** a linha dele (18) é a divisa entre o `MAP_R28` e o `MAP_T31`, e o HGSS só mostra os objetos do
  header onde o jogador está. Uma cópia dele (mesma posição e fala) fica na zona do `T31`. _Por quê:_ sem ela o Leon
  sumia quando o jogador passava para a linha 17.
- **Cabana:** a Joy no lugar da mulher do HGSS, que já curava ali (mesma cura); a Chansey com o boneco parado do HGSS.
  Posições proporcionais às do GBA (casa de outro tamanho).
- **Cynthia:** boneco oficial do HGSS (`SPRITE_CHAMPION`, o das Sinjoh Ruins). Como no GBA: SIM recua um passo; NÃO
  duas vezes leva à luta (slot 503, o time do GBA); depois a Joy cura, ela dá um passo para o lado e a flag liga. Ao
  recarregar a crista, um script do header (tipo 3) a põe de lado. _Por quê:_ roteiro do GBA (`Palm230_*`).
- **Músicas provisórias da Cynthia:** encontro = tema do Eusine (`SEQ_GS_E_MINAKI`); luta = a do campeão do HGSS (classe
  `CHAMPION_CYNTHIA` na tabela de músicas, patch 0775). _Por quê:_ as definitivas (Platinum) vêm numa etapa separada;
  ponto de troca: `HT_MUS_CYNTHIA_ENCONTRO` no overlay 0949 e a linha da classe em `src/music_tables.c` (0775).
- **Placa da crista:** passa a abrir a janela de placa do HGSS (antes, caixa de fala).
- **Selvagens:** trilha, crista e caverna com as tabelas do GBA (`map_bindings.json`: `R28`, `T31`, `D41R0105`). As 18
  linhas de cima da trilha ficam com os da crista (mesmo header).
- **Fora desta etapa (2b):** Tavinho e o Kyogre, Doge no cume, epílogo, tela final, Mega Ring.

## 17/12 Cap. 12: passagem da Passway e copas
- **Passway ↔ trilha:** setas para o norte no alto da escada da Passway (17-18, 0) e para o sul no pé da trilha
  (19-20, 49); cada par leva ao outro, com a tela escurecendo (warps 5-6 do `MAP_R16R0301`, 3-4 do `MAP_R28`). Substitui
  a saída sul provisória (que levava à porta do Centro). Ao chegar na seta da Passway o HGSS anda sozinho um passo
  para o sul (17-18, 1), como na saída de uma porta. _Por quê:_ decisão do diretor (passagem direta, sem portaria);
  no GBA a trilha continua a Passway para o norte pelo mesmo caminho (trilha x = Passway x + 2), mas no desenho do DS a
  trilha fica longe (acima da Passway está o mar de Tidemouth), então a ligação a pé virou warp.
- **Escada do guardião:** o gatilho (17-18, 9) passa a deixar subir com `FLAG_HT_POSTGAME_DATA` (antes ficava sempre
  fechado). _Por quê:_ é a regra do GBA (`Palm181_StairGate`); a flag só passou a existir no DS com o pós-créditos.
- **Copas no degrau:** a faixa de árvores (`tree01_re`, até 4 árvores) só junta árvores na mesma altura; num degrau a
  fileira se parte e cada árvore fica na altura do seu tile (`mapa_grade.py`). Eram 258 faixas (a maioria no
  enchimento em volta da Liga, da trilha, da Route 8 e de Ferralia). _Por quê:_ a faixa saía inteira na altura da 1ª
  árvore, com copas flutuando ou enterradas. Só muda o desenho: a colisão não muda (`check_colisao --antes`).
- **Nome do epílogo:** a câmara (`D52R0103`) mostra "Marine Cave". _Por quê:_ é o nome do GBA (decisão do diretor). O
  header volta ao MAPSEC dele (Embedded Tower), renomeado; os outros dois headers da torre não são usados em Lunia.

## 17/12/2026 — Cap. 12 etapa 1: a Storm Trail
- **Mapa:** a trilha do GBA (`PalmStormTrail`, 40×50), tile a tile: encosta de baixo, encosta do Steven, largo e
  desfiladeiro do Leon, e o alto. _Por quê:_ regra dos mapas originais.
- **Lugar no mundo:** a trilha fica no bloco vazio das células (3-4, 10-11), colunas 104-143, linhas 334-383. _Por quê:_
  acima da Passway não há lugar (Tidemouth ocupa as linhas de cima). A crista e o cume entram acima dela, nas próximas
  etapas.
- **Header:** `MAP_R28` (Route 28) na parte de baixo; as 18 linhas de cima ficam com `MAP_T31` (Mt. Silver por fora), o
  header da crista. _Por quê:_ os dois são da área 10, a da Liga (mesmas texturas e construções), e não têm uso em
  Lunia. O nome do lugar dos dois é "Storm Mountain" (o nome do GBA). O Max Revive (14,3) fica na zona do `T31`.
- **Patamares:** o GBA desenha a trilha plana, com 3 paredões e escadas. No DS cada escada sobe um nível: encosta de
  baixo 1, encosta do Steven 2, largo e desfiladeiro 3, o alto 4 (ele cerca o desfiladeiro pelos dois lados).
  _Por quê:_ mesma regra da Route 8 e da Route 11 (`TERRACOS`).
- **Pedras soltas:** as 16 pedras da trilha viram bloco de rocha, também as que encostam num paredão ou numa árvore.
  _Por quê:_ ficavam como parede invisível no nível do chão. A regra vale só para a trilha (`PEDRA_SOLTA`), para não
  mexer nos mapas prontos.
- **Itens:** Max Elixir (30,47), Full Restore (36,28) e Max Revive (14,3), com as bolas do Mt. Silver de dentro (o mesmo
  item, flag própria, mapa sem acesso em Lunia).
- **Saída sul PROVISÓRIA:** duas setas no caminho (19-20, 49) levam à porta do Centro da Passway; a Passway não mudou.
  _Por quê:_ o diretor ainda não escolheu entre passagem direta e casa de portão. Até lá não há caminho para a trilha
  no jogo (só pelo atalho de teste).
- **Usina de Pillarton:** ela é vista do pé da trilha; o modelo entra na lista de construções da área 10. _Por quê:_
  sem isso ela sumia da tela quando o jogador estava na trilha (`check_construcoes`).
- **Fora desta etapa:** Steven, Leon, Metagross, Charizard e os 7 gatilhos das cenas (programador, etapa 2); os
  selvagens (hoje valem as tabelas da Route 28 e do Mt. Silver); chuva e trovão; as ligações com a crista.

## 17/12/2026 — Cap. 12 etapa 1b: a crista, o cume e os interiores
- **Mapas:** a crista (`PalmStormRidge`, 36×46) e o cume (`PalmStormSummit`, 24×22) do GBA, tile a tile, acima da
  trilha: crista nas colunas 104-139, linhas 288-333 (divisa com a trilha sem deslocamento, como no GBA); cume nas
  colunas 110-133, linhas 266-287 (deslocamento 6). Header `MAP_T31` nos dois (células 3-4, 8 e 9). _Por quê:_ plano
  CP-DS-12, seções 1 e 2; a trilha, a crista e o cume andam a pé um no outro, como no GBA.
- **Patamares:** crista em 4 níveis (4 a 7, continuando o alto da trilha), pé do cume em 7, topo cercado de pedra em 8.
  O alto da crista (dos dois lados da escada longa) fica fixo no nível do pé do cume (`NIVEL_FIXO`). _Por quê:_ a escada
  longa começa na borda do mapa e os patamares não a enxergavam; o alto ficava num buraco abaixo do cume.
- **Escada longa:** as duas muretas de pedra que ladeiam a escada (x 16 e 19) sobem um nível acima do alto
  (`ROCHA_FIXA`). _Por quê:_ a escada desce só um nível em 12 tiles; no alto as muretas eram grama bloqueada, sem nada
  visível.
- **Mar:** o mar de Breezeport não entra mais nas células do cume (`SEM_MAR`); ali o enchimento é floresta. _Por quê:_
  ele encostava no topo do cume (aberto no GBA) e, com Surf, o jogador sairia do cume para Breezeport. Só muda o
  enchimento dessas duas células.
- **Cabana da Joy:** a casa de Kanto (`kn_h01`), com a porta em (13,37) e a placa do GBA ao lado. Por dentro, a casa de
  descanso da Route 26 (`R26R0101`); a mulher do HGSS sai. _Por quê:_ a casa do GBA é de telhado vermelho, como as de
  Passway e Horizon; a Joy e a Chansey entram com as cenas (programador).
- **Boca da caverna:** no paredão do cume (7,13), com a entrada do Underground de Kanto (`kn_chika`), como na Route 11 e
  na Liga. O fundo do modelo bloqueia 4 tiles do topo do cume (linha 11), que no GBA são chão. _Por quê:_ o HGSS não tem
  modelo de boca de caverna.
- **Caverna do Steven:** por dentro, a caverna do Moltres do Mt. Silver (`D41R0105`, uma entrada); o Moltres e dois itens
  escondidos do HGSS saem. O montanhista fica parado perto da entrada, com a fala do GBA. Os 3 itens vão para os
  corredores, na mesma proporção do GBA: Salamencite no alto à direita, Full Restore no meio do corredor da direita,
  Garchompite no meio do da esquerda. _Por quê:_ a outra sala candidata (`D41R0104`) tem só 7×7; a caverna do GBA é um
  labirinto de 30×32 que nenhuma sala de uma entrada do Mt. Silver reproduz.
- **Epílogo:** a câmara da Embedded Tower (`D52R0103`); o Rayquaza sai. A porta do corredor, que o GBA não tem, leva de
  volta à boca da caverna. _Por quê:_ no GBA a cena entra e sai por warp silencioso (programador); a porta é só uma
  saída de segurança.
- **Nome do lugar:** cabana, caverna e epílogo mostram "Storm Mountain". _Por quê:_ os nomes do HGSS (Route 26, Mt.
  Silver Cave, Embedded Tower) não existem em Lunia. No GBA o epílogo é "Marine Cave" (sem nome na tela): fica para o
  diretor.
- **Itens (flags PROVISÓRIAS, como as da trilha):** crista: PP Max (26,42) com a bola da Diglett's Cave e Full Restore
  (10,16) com a do Mt. Mortar; caverna: Full Restore com a da Bell Tower, Salamencite e Garchompite com duas bolas do Mt.
  Silver de dentro, com o item trocado. _Por quê:_ todas são de mapas sem acesso em Lunia; o programador troca por flags
  livres.
- **Fora desta etapa:** a Cynthia e os gatilhos dela, Joy e Chansey, Tavinho, Doge, os gatilhos do cume (cena e vento),
  o Kyogre e a cena do epílogo, selvagens, músicas, chuva; a ligação com a Passway.

## 17/12/2026 — Pós-créditos
- **A cena:** na 1ª vez no quarto (`T20R0202`) depois do Hall da Fama, o PC apita, como no GBA
  (`LittlerootTown_BrendansHouse_2F`, `PalmPost_Data`). Vêm as mensagens de Hoc, Riven e Jade (o cume acima da
  Passway) e a convocação do Doge. As falas do GBA estão no banco 546 (mensagens 3-7). No fim, a cena liga a
  `FLAG_HT_POSTGAME_DATA`.
- **Como "o PC apita" virou no HGSS:** o GBA arma uma variável temporária ao entrar no quarto e roda a cena no
  quadro seguinte. No DS:
  - o header do quarto (`scr_seq_0619`, gerado pelo `eventos_gba.py`, patch 0772) ganha uma tabela de quadros;
  - a tabela roda o script 002 do overlay 0846 quando `VAR_TEMP_x4009` é 0 (ela zera ao entrar no mapa);
  - o 002 marca 1 e só faz a cena com `FLAG_GAME_CLEAR` ligada e sem a `FLAG_HT_POSTGAME_DATA`.

  Não há gatilho de chão: a cena vem ao entrar no quarto, como no GBA, e o jogador não anda. Os scripts 000 (o PC)
  e 001 do quarto não mudam, e a `provas/visual` continua trocando o 000.
- **Sons:** `SE_PC_ON` vira `SEQ_SE_DP_PC_ON`; `SE_PIN` (antes da mensagem do Doge) vira `SEQ_SE_DP_PINPON`, como no
  complexo e em Voltara; `SE_PC_OFF` vira `SEQ_SE_DP_PC_LOGOFF`.
- **Flag:** `FLAG_HT_POSTGAME_DATA` usa `FLAG_GOT_TM05_FROM_ROUTE_32_MAN` (110), da terceira faixa do `flags.py`. Essa
  flag só aparece no script da Route 32, que não é header, célula nem destino de warp de Lunia. A escadaria da
  Passway (Cap. 12) ainda não existe e não mudou.
- **Testes:** o `qa_liga3.py` passa as falas do PC antes de andar no quarto. O teste dirigido é o
  `qa_poscreditos.py`, que segue o caminho do `qa_liga3` até os créditos e depois fecha e reabre o emulador no
  CONTINUE. Ele confere:
  - a cena e as páginas;
  - as flags na RAM;
  - que o jogador anda;
  - que, ao descer a escada e voltar, a cena não se repete.

## 17/12/2026 — Liga, etapa 3
- **Sala do campeão (`T10R0601`, overlay 0824, eventos no 0770):** a sala do Lance passa a ser do Doge (slot 511,
  `TRAINER_WALLACE`). A entrada é a do HGSS:
  - a porta de trás fecha;
  - o gatilho no meio da sala leva o jogador até o campeão.

  Depois da vitória, a ordem é a do GBA:
  - a porta do fundo abre;
  - o Doge diz a fala de depois;
  - ele olha para a porta e de volta para o jogador, e diz "come with me";
  - os dois saem pela porta (o Doge na frente) e o jogo leva ao Hall da Fama.

  As falas são as do GBA (banco 527). A fala da derrota já vinha do `Trainers.c`.
- **Saiu do HGSS:**
  - a cena da Mary e do Prof. Oak: os dois objetos ficam escondidos e as falas deles ficam sem uso no banco 527;
  - o Oak do porto de Olivine que a cena liberava (`FLAG_HIDE_OLIVINE_PORT_OAK`, `VAR_UNK_411A`);
  - a revanche do Lance (o 2º time com 8 insígnias de Kanto).
- **Hall da Fama (`T10R0701`, overlay 0825):** o Doge entra com o jogador e diz as duas falas do GBA (banco 528).
  Depois vêm o registro, o save e os créditos do HGSS (`hof_credits`). O `hof_credits` liga a `FLAG_GAME_CLEAR`, salva
  e, no fim dos créditos, volta à tela de título. No CONTINUE, o jogador está no quarto da casa de Dawnmere
  (`T20R0202`, o header da New Bark), como no `setrespawn` do GBA.
- **Saiu do Hall do HGSS** o que Lunia não tem:
  - o S.S. Ticket: a cena da mãe falando do Prof. Elm (`VAR_SCENE_PLAYERS_HOUSE_1F` 3). Em Lunia essa mensagem da mãe
    já é a fala de apresentação do GBA, que se repetiria;
  - o Pryce no Lake of Rage e o Red no Mt. Silver (`FLAG_UNK_25F`);
  - a volta dos lendários de Johto e Kanto;
  - a volta dos Pokémon errantes.

  Esses testes liam `FLAG_CAUGHT_MEWTWO` e `FLAG_CAUGHT_ZAPDOS`, que em Lunia são `FLAG_HT_GIFT_ROTOM` e
  `FLAG_HT_VOLTARA_RELAY_1`. Agora nada no Hall lê ou mexe nessas flags. Ficam as flags de sistema do HGSS que o
  registro liga (`FLAG_UNK_97E`, e `FLAG_UNK_998` na 1ª vez) e a estatística do Hall da Fama.
- **Bonecos provisórios:** o Doge usa o boneco do Lance nas duas salas, até o agente de arte trocar.
- **Teste dirigido (`qa_liga3.py`):**
  - confere os textos na ROM;
  - entra pela porta da sala do Pkas com as 4 vitórias, escritas na RAM antes do warp da prova;
  - confere a porta de trás, a fala de antes e a luta com o slot 511 (pelo time na memória da batalha, com o Latios);
  - confere a fala de depois, a ida ao Hall e as falas do Hall;
  - acompanha o registro, os créditos e a volta ao título;
  - fecha e reabre o emulador para o CONTINUE e confere o quarto;
  - lê as flags na RAM: `FLAG_GAME_CLEAR` liga e as duas flags do Hollowtide não mudam;
  - anda no quarto.

  Durante os créditos o teste só aperta A; do registro ao quarto são uns 14 mil quadros (cerca de 4 minutos).
- **Para o pós-créditos (próxima etapa):**
  - no CONTINUE depois do Hall, o jogador aparece no quarto (`T20R0202`, 6,6);
  - o header do quarto (`scr_seq_0619`) não tem script de mapa;
  - o PC do quarto é o script 000 do 0846, que a `provas/visual` troca pelo warp da prova;
  - a `FLAG_HT_POSTGAME_DATA` ainda não existe em `flags.json`.

## 16/12/2026 — Liga, etapa 2
- **Saguão (`T10R0101`, overlay 0819, eventos no 0769):** ficam a enfermeira, o Mart, as atendentes do Union Room e
  do Colosseum e o quadro de rankings, como nos Centros de Lunia. O lutador, o velho e o Abra do HGSS ficam escondidos:
  o saguão do GBA não os tem. Saem o rival do HGSS e o gatilho dele, porque o cânone não tem rival.
- **Guardas:** o GBA tem dois guardas na porta das salas. O HGSS tem um, na frente da porta (11,8), e a porta só tem
  um tile. O segundo guarda é uma cópia do primeiro, ao lado dele (12,8). Falando com qualquer um dos dois, como no
  GBA:
  - os guardas leem a fala das insígnias;
  - sem a 8ª insígnia (Tide Badge, na vaga da `BADGE_RISING`), toca o som de erro do DS (`SEQ_SE_DP_BOX03`, no lugar do
    `SE_FAILURE` do GBA) e eles recusam;
  - com ela, os dois saem do caminho, um para cada lado, toca a fanfarra e eles dizem "go forth";
  - quem fala pelo lado é levado antes para a frente deles.
- **Guardas não guardam a passagem para sempre:** o GBA lembra com `FLAG_ENTERED_ELITE_FOUR` que os guardas já
  saíram. Aqui fica a marca do HGSS (`VAR_TEMP_x4005`, que zera ao sair do mapa), porque as flags livres do HGSS
  acabaram. Quando o jogador volta ao saguão (por exemplo, depois de perder), os guardas estão de novo na porta e
  conferem a insígnia outra vez.
- **Salas (overlays 0820-0823):** as salas do Will, do Koga, do Bruno e da Karen passam a ser de Angelic (440), Riven
  (494), Du (501) e Pkas (429), na ordem do GBA (sala de gelo, sala roxa, tatame, sala laranja). A mecânica é a do
  HGSS:
  - a porta de trás fecha ao entrar;
  - a porta da frente abre depois da vitória;
  - o saguão zera a Elite.
  As falas de antes e de depois da luta são as do GBA (bancos 523-526). Falar de novo repete a fala de depois, como no
  GBA. A fala da derrota já vinha do `Trainers.c`. Sai a revanche do HGSS (o segundo time com 8 insígnias ou mais).
- **Sprites de mapa provisórios:** cada um usa o boneco que já está na sala (Will, Koga, Bruno, Karen), até o agente de
  arte. O segundo guarda usa o sprite do guarda do HGSS.
- **Sala do campeão:** não mudou (etapa 3). A porta da sala do Pkas leva a ela como no HGSS.
- **Teste dirigido (`qa_liga2.py`):**
  - confere os textos na ROM;
  - sem a insígnia, o guarda barra; com ela (`give_badge` escrito na RAM antes do warp da prova), passa;
  - numa sessão só, em cada sala: portas, falas, a luta e a fala ao falar de novo;
  - chega à sala do campeão.
  O treinador da luta é conferido pelos golpes e níveis dos Pokémon do adversário na memória da batalha, que precisam
  bater com o time do slot no 0100. O teste confere os scripts, não o balanceamento. Por isso mantém, durante a luta,
  o Tyranitar da prova com HP cheio e os adversários com 1 HP, como o modo de QA do GBA.

## 16/12/2026 — Voar para as cidades de Lunia
- **Regra:** o Voar chega um tile abaixo da porta do Centro Pokémon, como no HGSS (e é também o heal location do GBA
  em todas as cidades). Dawnmere não tem Centro: como na New Bark, chega em frente à casa do jogador. Ao desmaiar, o
  jogador volta ao Centro da cidade (o interior da entrada já é o Centro de Lunia; não mudou).
- **Tabela** (spawns do arm9, `voo.json`; coordenadas locais do GBA e de mundo):

| Cidade | Entrada (mapa) | Porta do Centro | Voar |
|---|---|---|---|
| Dawnmere | 1 (MAP_T20) | casa do jogador 2,9 | 2,10 = 64,31 |
| Harvestvale | 2 (MAP_T21) | 12,21 | 12,22 = 109,113 |
| Ferralia | 6 (MAP_T25) | 20,24 | 20,25 = 45,117 |
| Breezeport | 7 (MAP_T26) | 23,16 | 23,17 = 120,193 |
| Serenia | 16 (MAP_T04) | 6,17 | 6,18 = 182,402 |
| Tradepost | 18 (MAP_T06) | 13,14 | 13,15 = 77,495 |
| Horizon | 19 (MAP_T07) | 7,28 | 7,29 = 191,313 |
| Tidemouth | 21 (MAP_T09) | 21,14 | 21,15 = 245,151 |
| Liga | 22 (MAP_T10) | Liga 18,5 | 18,6 = 62,306 (já feito) |
| Voltara | 23 (MAP_T11) | 9,25 | 9,26 = 233,58 |

- **Sem destino de Voar:** Pillarton (header da Route 11) e Passway (header R16R0301) usam headers de rota e não têm
  entrada na tabela. O Centro da Passway é o interior da entrada 17 (Lavender). Fica pendente de decisão.
- **Mapa de voo:** é o do HGSS. Os ícones das cidades ficam nas posições de Johto e Kanto (Dawnmere no lugar da New
  Bark, Ferralia no de Goldenrod). Serenia, Tradepost, Horizon, Tidemouth, Voltara e a Liga ficam na página de Kanto.
  Isso não mudou e é decisão criativa.

## 09/12/2026 — Liga, etapa 1: a ilha da Liga
- **Mapa:** a ilha da Liga é a parte alta de Ever Grande no GBA (linhas 0-32: o prédio da Liga, os jardins, os dois
  arcos laranja, a escada branca e o largo com a saída do túnel). A parte baixa (Victory Road, Centro, placa da cidade)
  não tem acesso no GBA desde o Cap. 11 e ficou de fora.
- **Lugar no mundo:** a ilha não liga a pé com nada (no GBA o túnel da Route 11 sai nela por warp). Ela fica isolada
  numa área vazia do desenho, a oeste de Horizon, em quatro células só dela.
- **Header:** é o do Indigo Plateau (`MAP_T10`). Ficam o nome do lugar, agora "Pokémon League" (o nome do GBA), a
  música, os warps da Liga e da saída para o túnel. A célula antiga do Plateau fica no HGSS, sem acesso.
- **Patamares:** no GBA a ilha é toda plana e as muretas separam três patamares. No DS o largo da Liga e os jardins
  ficam no alto (nível 3), o patamar do meio e o corredor no nível 2, e o largo do túnel no nível 1. A montanha rosada
  que cerca a ilha sobe acima das praças (nível 5).
- **Prédio da Liga:** entra o prédio da Liga do Indigo Plateau (`pke_league`), com a porta no tile do GBA. O saguão é
  o do HGSS (enfermeira e Mart), como o 1º andar da Liga no GBA.
- **Arcos laranja:** o de cima é uma escada (a mureta só abre embaixo dele); o de baixo fica no plano (as faixas dos
  lados ligam os dois lados sem degrau). Os dois viram o portal do caminho do Indigo Plateau (`pke_gate`), que no HGSS
  também fica nos degraus do caminho até a Liga.
- **Saída do túnel:** a mesma escada coberta do Underground de Kanto (`kn_chika`) da Route 11, na boca de caverna do
  GBA. Ela volta à Route 11.
- **Placa:** a placa do Plateau vai para a posição da placa do GBA, com o texto do GBA ("Lunia Pokémon League / Only
  the strongest may enter."). Sai o Rare Candy escondido do Plateau (o GBA não tem item na ilha).
- **Voar (Fly):** o voo para o Indigo Plateau chega na ilha, no caminho de areia logo abaixo da porta da Liga (18,6 do
  GBA). É a mesma posição do HGSS, onde o voo chega um tile abaixo da porta. O ponto fica na tabela de spawns do arm9,
  editada por `voo.json` (`tools/hollowtide_ds/voo.py`). Ao desmaiar, o jogador continua voltando ao saguão da Liga.

## 09/12/2026 — Route 11: a estrada da Liga
- **Lugar:** a Route 11 original fica a oeste de Tidemouth, na posição da ligação do GBA (colunas 176-223, linhas
  144-179 do desenho). Ela usa o header da Route 21 de Kanto (o mar entre Pallet e Cinnabar). É a mesma área de
  Tidemouth e da Route 10, então a divisa não troca texturas nem a lista de construções.
- **Patamares:** o GBA desenha a rota plana, com paredões e uma escada no meio. No DS a praia fica embaixo, a estrada de
  cima um nível acima, e a escada liga as duas. O planalto fechado de cima à esquerda (sem escada, como no GBA) fica no
  nível 3, o alto do paredão.
- **Túnel da Liga:** o HGSS não tem modelo de boca de caverna (as cavernas fazem parte do terreno dos mapas originais).
  A entrada do túnel é a escada coberta do Underground de Kanto (`kn_chika`), encostada no paredão, com a porta no
  tile do GBA.
- **Destino do túnel:** no GBA o túnel leva à League Island (EverGrande). No DS ele leva ao Indigo Plateau, que fará esse
  papel, e a saída do Plateau para o Victory Road volta ao túnel. O resto do Plateau continua como no HGSS até a
  conversão da Liga, que é a próxima etapa.
- **Portão das insígnias:** é um gatilho na entrada leste, como no GBA (sem NPC do guarda). Sem a insígnia da Nami (a
  8ª), aparece a fala do guarda e o jogador dá um passo de volta para leste.
- **Treinadores e itens:**
  - Os três Cooltrainers ficam com os sprites dos Ace Trainers do HGSS. A Felix tem retrato e sprite de mulher no GBA, e
    isso fica.
  - Os itens (Full Restore, Max Revive, PP Max) usam bolas de rotas de Kanto fora de Lunia, com o item trocado.
- **Placas de Kanto na área 18:** as placas da Route 10 e de Tidemouth tinham ficado com a placa de Johto, que nas áreas
  de Kanto aparece como caixa de correio vermelha. As três rotas da área passam a usar a placa de Kanto (`board_c`).

## 09/12/2026 — Tidemouth (etapa 3): o ginásio da Nami e o Grand Hotel
- **Abertura:** depois do complexo (`FLAG_HT_TIDEMOUTH_COMPLEX_DONE`), os gatilhos do ginásio e do hotel deixam o
  jogador passar e a placa do hotel diz "Rest where the tide sings.", como no GBA. Antes do complexo, nada muda.
- **Ginásio ("the Locks"):** usa o interior do ginásio de Viridian (`T02GYM0101`), escolhido na etapa 1.
  - O quebra-cabeça das três piscinas e das três alavancas fica de fora: o HGSS não tem piscina que se esvazia. Fica o
    labirinto de setas de Viridian (mesmo caso dos portões do Tchum e dos feixes do Hoc). Saem as frases das piscinas e
    das alavancas na fala do guia e no quadro da entrada.
  - O guia continua vindo até a entrada na primeira visita e guardando o Pokémon que segue, como no HGSS: o chão de
    setas não aceita o Pokémon que segue. No lugar das frases das alavancas, a fala do guia tem o aviso do HGSS ("put
    away your Pokémon"), com "unstable" trocado pelo que o chão faz ("spins you around").
  - A Nami fica no lugar do Blue, sempre no palco (sai a regra dos dias da semana). Ela dá a 8ª insígnia (Tide Badge,
    na vaga da Rising Badge, que no HGSS libera o Waterfall) e o HM07 Waterfall, com as falas do GBA.
  - Os três nadadores do GBA ficam nos lugares de três treinadores do HGSS, de baixo para cima (A, B, C), com a visão
    do HGSS (1 tile): com a visão 4 do GBA, a luta começaria no meio de um giro das setas. Os sprites de nadador do HGSS
    são de dentro da água; ficam os sprites dos treinadores do HGSS. As falas dos nadadores ficam como no GBA, mesmo as
    que falam das alavancas (texto canônico das batalhas, como no Hoc).
  - As estátuas mostram o título do quadro do GBA. Depois da insígnia mostram o "Certified Trainer" do HGSS, com o nome
    do ginásio e da Nami (o GBA não tem fala de estátua depois da vitória).
  - O WAILMER da Nami fica de fora: o HGSS não tem sprite parado dele.
- **Grand Hotel:** usa o 1º andar da Radio Tower de Lavender (`T05R0701`). A recepcionista oferece o descanso de graça
  e cura o time (sim/não), como no GBA. O concierge fica ao lado do balcão; o funcionário que barra os andares de cima
  fica ao pé da escada, no lugar do policial do HGSS; o do elevador e os três hóspedes ficam nas posições do GBA (a
  menina anda à toa, como no GBA). Saem o diretor e as duas placas da Radio Tower. O AZUMARILL mascote fica de fora
  (sem sprite parado).
- **Teste:** `qa_tidemouth_ginasio.py` liga a flag do complexo direto na RAM. O endereço das flags sai da própria ROM:
  o teste compara a RAM antes e depois da fala da Nami em Tidemouth, que liga a flag dela. O caminho do complexo até o
  console já é testado no `qa_tidemouth_complexo.py`.

## 09/12/2026 — Tidemouth (etapa 2): o complexo da Team Palm
- **Flags:** a faixa de flags do HGSS sem uso em Lunia tinha acabado. O `flags.py` passou a ter uma terceira faixa: flags
  de Johto que só os mapas da história de Johto usam (fora de Lunia). `FLAG_HT_RECEIVED_SURF` usa `FLAG_GOT_HM03` e
  `FLAG_HT_TIDEMOUTH_COMPLEX_DONE` usa `FLAG_BEAT_RADIO_TOWER_ROCKETS`.
- **Mapas:** o complexo oceânico usa os andares B2F (`D35R0103`) e B3F (`D35R0104`) do esconderijo Rocket de Mahogany.
  O B1F já é a estação do lago de Horizon, também da Team Palm. O 1º andar do GBA (`PalmOceanComplex1F`) é o B2F, e o
  núcleo (`PalmOceanComplexCore`) é o B3F, com o escritório do chefe.
- **Balsa:** depois de falar com a Nami, o marinheiro do porto pergunta se o jogador quer ir ao complexo. Ele deixa o
  jogador ao lado do marinheiro do B2F, na escada de baixo, que volta ao porto. Antes da Nami, o porto continua fechado.
- **Caminho entre os andares:** as escadas entre B2F e B3F ficam como no HGSS. Do B2F se desce ao B3F pela escada da
  direita, de lá se sobe ao corredor de cima do B2F, e do fim desse corredor se desce ao escritório. São mais idas e
  voltas que no GBA, que tem um andar só antes do núcleo; os três recrutas, a turbina e o reservatório estão no caminho.
- **Abelf:** no GBA ele usa o sprite do Archie, que o HGSS não tem. Usa o sprite de executivo da Team Rocket
  (`SPRITE_RKANBUM`), no lugar do Giovanni.
- **Texto do 3º recruta:** a fala do GBA diz "ABELF is upstairs". No DS o núcleo fica no andar de baixo. A fala fica
  como no GBA (texto canônico).
- **SURF:** depois do console, a Nami dá a HM03, como no GBA. Para usar SURF fora da batalha vale a regra de insígnia
  do HGSS, que não mudou nesta etapa.
- **Nome do lugar:** os três andares do esconderijo mostravam "Team Rocket HQ" ao entrar (desde a estação do lago de
  Horizon, 01/12). No GBA, a estação está na seção de mapa de Horizon e o complexo na de Tidemouth. O MAPSEC dos headers
  passou a seguir isso: o B1F mostra "Horizon City", e o B2F e o B3F mostram "Tidemouth". Não se inventou um nome novo.
- O ginásio e o hotel continuam fechados; abriram na etapa 3 (seção acima).

## 09/12/2026 — Interiores de Tidemouth
- **Casa 4:** a casa 6 de Lavender, escolhida na etapa 1, é no HGSS o memorial com túmulos. A casa 4 passa para a
  casa 7 de Cianwood (`T24R0701`), uma casa comum sem uso em Lunia.
- **NPCs do GBA (Palm202_*):** como em Voltara, os NPCs do HGSS com fala simples ficam nos lugares deles, com a fala e
  o sprite do NPC do GBA, parados. Os outros saem (`hidden_flag`).
  - Centro: o velho e a moça nos dois NPCs de Cinnabar. A menina entra num objeto novo, com um script novo no overlay
    do Centro.
  - Mart: o homem da capa de chuva e o senhor que vendeu o barco. Sai o balconista da loja especial de Pewter.
  - Motel: o dono. Sai o NIDORAN.
  - Casa 2: a moradora do WAILMER. Saem o homem, a menina, o SPEAROW e o RATTATA.
  - Casa 4: o morador e a moradora. Sai a menininha.
  - O AZUMARILL da casa 4 fica de fora: o HGSS não tem sprite parado dele (mesmo caso do PIPLUP da Chelsia e do ESPEON
    da Jade).
- O ginásio e o hotel continuam fechados; abrem na etapa 3.

## 08/12/2026 — Tidemouth (etapa 1)
- **Header:** Tidemouth usa o de Cinnabar (`MAP_T09`, área 18), a mesma área da Route 10. Assim a linha de células que as
  duas dividem não troca de conjunto de texturas nem de lista de construções. A placa no mapa passa a dizer
  "Tidemouth", e a tabela de selvagens de Cinnabar recebe a de Tidemouth do GBA.
- **Construções:** a lista de Cinnabar só tem o Centro e o Mart. Entram nela modelos de outras cidades, na planta do GBA:
  - o motel é a casa grande de Saffron;
  - o Grand Hotel é a loja de departamentos de Celadon;
  - o ginásio da Nami é o de Vermilion, com a porta no tile da esquerda da porta dupla do GBA;
  - as duas casas são casas simples;
  - o terminal do porto é o de Vermilion, sem porta (no GBA ele também não tem warp).
- **Portas:** os interiores são do HGSS e não tinham uso em Lunia:
  - o Centro de Cinnabar e o Mart de Pewter;
  - a casa 2 de Pewter (motel), a casa 2 de Viridian e a casa 6 de Lavender (as duas casas);
  - o ginásio de Viridian e a casa 7 de Lavender. Esses dois ficam fechados nesta etapa.
  - Nesta etapa os interiores têm só as saídas. Os NPCs do GBA entram na etapa seguinte, como em Voltara.
- **NPCs e placas:** os oito NPCs do GBA ficam nas posições do GBA, parados (a turista e o garoto andam à toa no GBA).
  Ficam também as cinco placas e a placa sul da Route 10, que cai numa célula de Tidemouth.
  - A Nami conversa e marca a flag dela (`FLAG_HT_TIDEMOUTH_NAMI_MET`, no lugar da `FLAG_GOT_HM08`). O espaço livre de
    flags acabou. A flag do complexo (`FLAG_HT_TIDEMOUTH_COMPLEX_DONE`) fica para a etapa 2, que precisa de uma faixa
    nova.
  - A placa do ginásio tem três linhas no GBA. O título vai numa página própria, como a do farol da Route 10.
- **Bloqueios:** o porto, o ginásio e o hotel falam e devolvem o jogador um passo, como no GBA.
  - O gatilho do ginásio cobre as duas colunas da escada. No GBA ele cobre só a da esquerda, e dava para passar pela
    da direita.
  - Nesta etapa o porto não leva ao complexo, mesmo depois da Nami. A balsa e o complexo da Team Palm são a etapa 2.

## 03/12/2026 — Route 10: a costa do farol
- **Header:** a Route 10 usa o da Route 19 de Kanto (`MAP_W19`, área 18: praia, mar e grama alta). Ele não tinha uso
  em Lunia. A placa no mapa passa a dizer "Route 10", e a tabela de selvagens da Route 19 recebe a da Route 10 do GBA.
- **Divisa com Voltara:** a Route 10 fica logo abaixo de Voltara, e as 20 linhas de cima dela caem nas células de
  Voltara. Essas células continuam com o header de Saffron, para Voltara não perder construções nem eventos. Por isso
  o Tomas e a placa norte, que ficam nessas linhas, entram na zona de Voltara. Andar pela divisa troca de header sem
  parar o jogador.
  - O mar dessas linhas saía branco, porque nenhum bloco de Saffron desenha o mar. O bloco 186 da Route 19 entrou nos
    doadores de Voltara. A margem do mar (`sea_line02`) foi copiada para o conjunto de texturas da área 12, que já
    tinha o mar mas não a margem.
- **Treinadores:** os quatro do GBA ficam nas posições do GBA e olham para o mesmo lado:
  - Tomas (marinheiro) e Jonas (pescador) com os sprites dessas classes no HGSS;
  - Luana (nadadora) com o sprite de nadadora;
  - Rita (Tuber F): o HGSS não tem a classe, então ela usa o sprite de uma menina.
  - O quinto nadador, as placas de PARE, as pedras quebráveis e os operários da obra da Route 19 saem.
- **Itens:** os três do GBA ficam nas posições do GBA.
  - A Deep Sea Scale é a bola da TM55 da Route 19, com o item trocado.
  - A Damp Rock e o Max Repel são duas bolas da Route 12 de Kanto (fora de Lunia), com os itens trocados.
  - Os itens escondidos da Route 19 e o portão de Fuchsia saem.
- **Placas:** norte, sul e do farol, com as falas do GBA. A do farol tem três linhas no GBA; no DS o título "Guide
  Beacon" fica numa página própria, porque a caixa tem duas linhas.

## 03/12/2026 — Voltara (etapa 4): a estação, os trens de Lunia e os interiores
- **Onde fica:** o interior da estação de Saffron já é a estação de Tradepost, e o de Goldenrod é a de Ferralia. A
  estação de Voltara é o terminal do porto de Olivine (`P01R0101`). Ele está livre desde que o porto de Breezeport
  perdeu a porta para ele. Tem balcão, mesas e duas portas, como um saguão de estação.
  - A porta da estação (27,17, um tile à direita da do GBA, como em Tradepost) vira warp e leva à entrada do terminal.
  - A porta de embarque sai, e o atendente fica na frente dela. A porta lateral fica sem uso: o funcionário (só
    plataforma) fica na frente dela.
  - Os dois viajantes ficam nos lugares da mulher e do garoto do HGSS (à esquerda e à direita, como no GBA), parados.
  - O script de nível do porto (S.S. Aqua) sai. A música do terminal fica a do HGSS.
- **Trens:** antes do Data Center, os trens estão suspensos nas três estações. Depois de `FLAG_HT_VOLTARA_DONE`, cada
  atendente oferece os dois outros destinos, um de cada vez, como no GBA:
  - Voltara: Ferralia e Tradepost;
  - Ferralia: Voltara e Tradepost;
  - Tradepost: Voltara e Ferralia.
  - A pergunta ganha o menu SIM/NÃO do HGSS. A viagem é a tela escura e o sinal da estação (no GBA, o som do trem e o
    "ding dong"). O jogador chega de frente para o atendente da outra estação.
  - Em Tradepost, a fala e o passo para o lado do guarda do HGSS (com a energia restaurada) saem.
- **Diferença do GBA:** no GBA a porta da estação fica ao lado do Hoc e dá para entrar antes do Data Center. No DS a
  porta fica um tile à direita, atrás do Hoc, então a estação de Voltara só abre quando o Hoc sai, com
  `FLAG_HT_VOLTARA_DONE`. A fala dos trens suspensos continua nas estações de Ferralia e Tradepost.
- **Etapa 4b (os interiores):** os sete NPCs do GBA (`Palm192_*`) só falam. Eles entram nos NPCs de fala simples
  do HGSS, nos lugares deles, com a fala e um sprite parecido com o do GBA, parados.
  - Centro: a mulher do gerador, a viajante de Ferralia e o garoto do ROTOM. A enfermeira e as três atendentes do 2º
    andar ficam.
  - Mart: o Expert das pilhas e o homem da Team Palm.
  - Casa 1 (a do Mr. Psychic de Saffron): o técnico de computadores. A TM29 do Mr. Psychic sai, porque a casa do GBA
    não dá item.
  - Casa 2: a moradora da geladeira. O homem e a BLISSEY do HGSS saem.

## 03/12/2026 — Voltara (etapa 3): o ginásio do Hoc
- **Onde fica:** o ginásio de Voltara é o interior do de Saffron. A porta (41,30) abre de verdade e leva à entrada.
  Até `FLAG_HT_VOLTARA_DONE` (os três relés do Data Center), o gatilho do tile da frente (41,31) diz a fala da porta
  trancada e devolve o jogador. No GBA a porta fica fechada pelo metatile, sem fala. Este é o mesmo critério da porta
  do ginásio de Pillarton.
- **Quebra-cabeça:** os feixes e os quatro consoles do GBA ficam de fora, porque o HGSS não tem feixe que se desliga.
  Fica o labirinto de painéis de Saffron. O diagrama da parede sai, e as frases do guia sobre feixes e consoles também,
  como as dos portões do Tchum. As falas dos treinadores ficam como no GBA, mesmo as que citam os consoles.
- **Conteúdo do GBA:** o Hoc no lugar da Sabrina, os três treinadores, o guia e as estátuas.
  - Os treinadores ficam na ordem do GBA, nas três salas do caminho mais curto até o Hoc, com a visão do GBA.
  - Sprites: o Hoc usa o mesmo homem genérico da cidade. O Guitarist usa `SPRITE_GSMAN2` (como na Route 9) e os
    Expert usam `SPRITE_GSMAN3` (como na Route 8).
  - O 4º treinador do HGSS sai.
  - O painel do centro volta à entrada, como no HGSS.
- **Insígnia e TM:** a 7ª insígnia ocupa a vaga da Glacier Badge, a que a saída sul de Voltara já confere. "Venceu o
  Hoc" é a própria insígnia, como na Chelsia.
  - A TM Volt Switch do GBA é a TM161 do hg-engine (patch 0753).
  - Essa vaga repetia o Trick Room da TM092, então nenhum golpe sai do jogo.
  - Depois da TM vem o recado do Riven, como no GBA.
- **Fica de fora:** o ROTOM do Hoc, porque o HGSS não tem sprite parado de ROTOM (só o que segue, que trava o mapa),
  como o LOTAD e o PIPLUP.
- **Correção (travamento nas saídas de Voltara):** desde a etapa 1, o jogo travava ao sair de qualquer porta de
  Voltara. O jogador saía, e nada mais andava. O letreiro do nome ficava na tela, e o START não abria o menu.
  - A causa é a lista de construções 11 (a de Saffron) com o poste `ko_light` a mais. Sem o poste, ou sem seis
    modelos de Saffron que Voltara não usa, a saída anda. As outras cidades não travam.
  - Saem os seis modelos sem uso (os portões de Kanto, duas casas, o dojo e o `ymbk_sl`), como na Tradepost, e o poste
    fica.
  - O limite exato não foi achado: a lista 4 de Ferralia é maior e não trava.
  - Os testes antigos só conferiam onde o jogador chegava. O teste do ginásio agora anda depois de cada saída de
    Voltara.

## 03/12/2026 — Voltara (etapa 2): o Data Center
- **Interior:** os dois andares da Silph Co. de Saffron. O saguão (`T11R0701`) é o 1º andar do GBA; o 2º andar
  (`T11R0702`, o laboratório dos aparelhos do Rotom) é o 2º. O elevador leva direto de um andar ao outro, no lugar da
  escada do GBA: a cabine do HGSS escolhe andares que Lunia não tem. A porta dupla de Voltara abre.
- **Posições:** as salas do HGSS não têm a forma das do GBA. Os eventos ficam onde fazem o mesmo papel:
  - o recruta 2 guarda o elevador (no GBA, a escada);
  - o recruta 1 vigia a passagem da direita do saguão;
  - o Vega fica na frente da saída do elevador, olhando para ela;
  - os três relés e o log são as máquinas da parede de cima do 2º andar.
- **Rotom:** o HGSS não tem sprite parado de Rotom. O de Pokémon que segue, como objeto do mapa, deixa a tela preta
  (como o do Zigzagoon de Tradepost). O Rotom preso é o aparelho do HGSS que fica no lugar do forno, com as falas do
  GBA ("preso na corrente do relé"). Depois do presente, o aparelho some. Os outros aparelhos e o bebê saem. Com a
  equipe cheia, o Rotom espera (como o Eevee de Serenia).
- **Treinadores:** os recrutas e o Vega já estavam convertidos (vagas 449, 450 e 475, falas do GBA no Trainers.c). O
  Vega usa o sprite de recruta, como no GBA.
- **Flags:** as de uso único em scripts de Kanto acabaram. `flags.py` ganha uma segunda faixa, conferida à mão:
  flags usadas em mais de um script, todos de mapas de Kanto fora do mundo de Lunia (Pallet, Viridian, o portão da
  Route 22, a Cerulean Cave e o Indigo Plateau). Quatro flags novas: os três relés e o presente do Rotom.
- **QA:** o Tyranitar da prova visual perdia para o time Lv42-45 da Team Palm (o Thrash confundia). Ele passa a nível
  100 com Crunch no 1º golpe. A prova só existe no QA.

## 03/12/2026 — Voltara (etapa 1)
- **Onde fica no desenho:** a leste da Route 9, em (224..283, 32..75), na ligação "right" do GBA (deslocamento 0). A
  Route 9 e Voltara emendam a pé, sem casa de portão.
- **Header:** o de Saffron (`MAP_T11`, área 12, lista de construções 11), o único de Kanto livre com prédios de
  cidade grande. A Silph Co. vira o Data Center: é a única torre do HGSS com porta dupla, nos mesmos tiles do GBA
  (48-49,16). A estação é a de Saffron, com a porta um tile à direita da do GBA, como em Tradepost. O ginásio é o de
  Saffron. As casas usam as de Saffron que têm interior próprio (T11R0501 e T11R0801).
- **Fechado nesta etapa:** a estação, o Data Center e o ginásio ficam com a porta bloqueada. Abrem nas próximas etapas:
  o Data Center depois do Hoc, o ginásio depois do Data Center (`FLAG_HT_VOLTARA_DONE`, como no GBA).
- **Chão:** os blocos de Saffron não desenham calçada nem mato. Os doadores incluem os da Route 10 e da área 13, que
  desenham `road01`, `egrass` e `fence_a`. A área 12 tem essas texturas. A flor (`flower01`) não tem: vem do conjunto
  13 (`texturas_area`).
- **Placas de Kanto:** o `board_b` (a placa das áreas de Johto) sai como uma caixa de correio vermelha nas áreas de
  Kanto. Isso afetava as placas já entregues da Route 7, da Route 9 e da Passway. Todos os mapas com header de Kanto
  passam a usar o `board_c`, a placa que os blocos de Kanto usam. Em Voltara, a placa da cidade é o `board_a` e a do
  ginásio é o `board_e`, como em Saffron. Regra: uma placa usa um modelo que a área do header usa.
- **Sprites:** o recruta da Team Palm usa `SPRITE_ROCKETM`, como os recrutas anteriores. O guarda da saída sul usa o
  policial. O Hoc usa um homem genérico (`SPRITE_GSMAN1`), não o sprite de um líder do HGSS.
- **Duas flags novas:** `FLAG_HT_VOLTARA_HOC_MET` e `FLAG_HT_VOLTARA_DONE`.

## 02/12/2026 — Route 9
- **Onde fica no desenho:** a leste da Passway não há largura (a vila acaba no x 257 e a rota tem 48 tiles). A Route 9
  vai para a área livre de cima do desenho (células 5-6, linhas 1-2). Voltara, a leste dela, fica nas células 7-8.
- **Ligação a pé:** uma casa de portão do HGSS (a da Route 7 de Kanto, `R07R0101`), como entre Ferralia e a Route 4.
  As setas da borda leste da Passway levam à porta oeste; as da borda oeste da Route 9, à porta leste. O guarda do
  HGSS sai, porque as falas dele são da usina de Kanto e de Lavender, e o GBA não tem casa de portão ali.
- **Os portões do GBA ficam abertos:** `Palm181_EastGate` e `Palm190_EastGate` existem nos scripts, mas nenhum mapa do
  GBA congelado os liga (não há gatilho), e a flag `FLAG_HT_PASSWAY_EAST_OPEN` nunca é ligada. No GBA a estrada é
  livre, então no DS também.
- **Header:** o da Route 10 de Kanto (`MAP_R10`, área 13, a das Routes 7 e 13). A subestação usa a entrada do metrô de
  Kanto (`kn_chika`), que já está na lista de construções da área. O Lt. Surge, o Zapdos e os warps da Route 10 saem.
- **Conteúdo do GBA inteiro:** os quatro treinadores, os três itens (Magnet, Thunder Stone, Electric Seed), as quatro
  placas (com a porta trancada da subestação) e os encontros selvagens (tabela da Route 10).

## 02/12/2026 — TMs do Tchum e da Chelsia e falas de Hoenn (decididas por delegação do diretor)
O diretor pediu: "Decida por mim". As três pendências ficaram assim.
- **TM Bulldoze do Tchum e TM Dazzling Gleam da Chelsia:** os dois líderes dão os golpes exatos do GBA.
  - O hg-engine tem TMs extras (TM100 a TM229) que nenhum mapa do HGSS ou de Lunia entrega. A lista de quem aprende
    cada TM é gerada pelo golpe na build.
  - Por isso, trocar o golpe de uma vaga basta para a TM ensinar o golpe certo aos Pokémon certos.
  - A TM106 (era Drill Run) vira Bulldoze e a TM127 (era Play Rough) vira Dazzling Gleam (patch 0753).
  - As falas da TM voltam inteiras, como no GBA.
  - Por que não uma TM parecida, como na Jay: o golpe exato existe no hg-engine, então seguir o GBA não exige
    adaptação. O TR92 (Dazzling Gleam) foi descartado, porque se gasta ao usar e a TM do GBA não.
  - A TM65 da Jay continua como o diretor decidiu em 24/11.
- **Falas de Hoenn nos interiores de Pillarton e de Serenia:** ficam como no GBA, que é o cânone e está congelado.
  - O GBA já editou parte delas: o Safari Zone virou uma dica de Pokédex, e o Steven não é citado pelo nome.
  - O que sobrou (fontes termais, Mt. Chimney, Day Care, Record Corner) não contradiz Lunia: Hoenn existe no cânone,
    no pós-jogo, e Lunia tem fonte termal, na Passway.
  - Reescrever seria inventar texto que o GBA não tem.

## 02/12/2026 — Passway Village (etapa 2)
- A casa da família (casa 3) passa a usar uma casa simples de Pewter (`T03R0601`), no lugar do teatro do Name Rater de
  Lavender, que não combina com uma casa de família.
- Os NPCs do GBA ficam nos lugares dos NPCs do HGSS, porque as salas são outras, e olham para o lado do GBA. Os que
  andam no GBA ficam parados.
- A pousada cura o time como no GBA: o estalajadeiro pergunta, a tela escurece e toca a fanfarra da manhã.
- Ficam de fora o SKITTY do Mart (sem sprite parado no HGSS), a tutora do Metronome (tutor do Emerald, como os do Mimic
  e do Sleep Talk) e o 2º balcão do Mart.
- A hóspede da pousada diz a fala base. As variantes dela, depois de Voltara e no pós-jogo, entram quando essas flags
  existirem no DS.

## 02/12/2026 — Passway Village (etapa 1)
- A vila usa o header da Route 16 de Kanto (trecho R16R0301), o único header livre da área da Route 8. Um patch no arm9
  troca o banco de textos e a música desse header. A música é a de Azalea.
- A fonte termal do GBA vira água no DS. Falar com ela cura o time, porque no HGSS não há como andar dentro de uma fonte.
- A escada do guardião fica fechada até existir no DS a flag do pós-jogo.
- Os interiores são os de Lavender até a etapa 2, que traz os NPCs dos interiores do GBA (feito; ver abaixo).
- O menino, que no GBA anda pela praça, fica parado e virado para baixo no DS. O objeto dele é copiado de um NPC de
  Celadon.
- Sprites: o Guardian usa `SPRITE_GSMAN2`, o Watcher `SPRITE_GSOLDMAN1`, o Traveler `SPRITE_CAMPBOY`, o Worker
  `SPRITE_MOUNT_2` e a Bather `SPRITE_WOMAN2`.

## 02/12/2026 — Route 8
- A Route 8 usa o header da Route 7 de Kanto, da mesma área de Horizon.
- Os três paredões da montanha viram patamares, um nível por escada, como na Route 3 e em Pillarton.
- A Expert não tem classe no HGSS. A Cora e o Auron usam os sprites de Ace Trainer.
- O portão norte de Horizon fica na zona da Route 8, porque o topo de Horizon cai nas células dela. A regra continua a
  mesma: sem a 6ª insígnia, o jogador volta.

## 02/12/2026 — Route 13
- A Route 13 usa o header da Route 24, da mesma área da Route 7.
- A coluna de células que a Route 13 divide com a Route 7 segue a regra de Horizon. Cada célula fica com o header de
  um mapa, e os eventos do outro mapa naquela célula vão para a zona desse header.
- Uma placa que fica numa célula e é lida da célula vizinha entra nas zonas das duas células.
- A Hex Maniac não tem classe no HGSS e usa o sprite da Medium. O Psychic e o Hiker usam os sprites das classes deles.

## 02/12/2026 — Horizon (etapa 3)
- O Star Pavilion é a Celadon Mansion 1F. Os quadros da parede são as exposições do GBA; a escada para o 2º andar sai.
- Os interiores de Horizon recebem as falas do GBA. Na casa 3 fica o pescador da SUPER ROD do Emerald; sem flag
  nova, ele confere a vara na bolsa.
- O SKITTY da casa 4 fica de fora, porque não há sprite parado dele no HGSS.
- Os NPCs que andam no GBA ficam parados nestes interiores: o objeto do HGSS no lugar deles não anda.

## 01/12/2026 — Horizon (etapa 2)
- A estação do lago é o Rocket Hideout B1F de Mahogany. Os amplificadores ficam nos armários e numa máquina; o
  terminal é o computador do HGSS.
- O LOTAD e o PIPLUP ficam de fora: o HGSS não tem sprite parado deles, e o de Pokémon que segue trava o mapa. O
  terminal pede o MARILL e o PSYDUCK.
- O ginásio da Chelsia é o interior do de Pewter. A 6ª insígnia ocupa a vaga da Mineral Badge.
- ~~Pendente do diretor~~ (decidido em 02/12, ver acima): a Chelsia dá a TM127, trocada para Dazzling Gleam.
- Sem flags livres em Kanto, as cinco flags novas vêm de scripts de Johto já trocados e sem uso. "Venceu a Chelsia"
  usa a própria insígnia.
- Os NPCs dos interiores que andavam pela sala ficam parados, como no GBA: dois de Tradepost, três das casas de
  Ferralia, mais o garoto do Mart de Tradepost, três de Pillarton e dois do Centro de Serenia. Andando pela sala,
  como no HGSS, a viajante não atendia de baixo. Regra: um NPC que fica parado no GBA fica parado no DS.

## 01/12/2026 — Horizon (etapa 1)
- Header de Celadon (área 15). Tem ginásio, e a Celadon Mansion vira o Star Pavilion. A estação de controle do lago é a
  loja de departamentos de Celadon, o único prédio da lista com a largura da planta do GBA.
- A faixa de baixo de Horizon fica com o header da Route 7. A casa 3, a mulher do jardim e a placa da cidade estão na
  zona da Route 7.
- O PIPLUP da Chelsia fica de fora, porque não há sprite parado dele no HGSS. A cena guarda o grito e a fala.
- O Mart é o interior do de Fuchsia (Celadon não tem Mart). A casa 4 é uma casa de Fuchsia.
- O caminho de Horizon visto da Route 7 ficava branco. A calçada de Celadon foi copiada para o conjunto de texturas de
  chão da área 13 (`texturas_area`). Regra: um bloco visto de células de outra área só usa texturas que o conjunto
  dessa área também tenha.
- O conjunto de flags livres de Kanto acabou. As duas flags novas são de scripts já trocados e não têm mais uso.

## 01/12/2026 — Route 7
- Header da Route 9 (área 13).
- **Água branca resolvida (Serenia e Route 7).** Cada material vem de um doador que o desenha. Sem esse doador, o
  material vem sem textura. Na área 13, só o bloco 149 da Route 25 desenha o mar, e ele entrou nos doadores dos
  headers 52 e 17. Regra: todo material de água precisa de um doador que o desenhe.
- Duas bolas da Route 9 ficam escondidas porque o script delas já é usado na Route 6 e em Serenia.

## 01/12/2026 — Serenia
- Header de Cerulean (área 13, a mesma da Route 6). A célula dividida meio a meio entre a Route 6 e Serenia fica com
  Serenia, onde estão o Centro, o Mart e as casas. Três eventos da Route 6 passam para a zona de Serenia, e um pedaço
  de mato da Route 6 fica sem encontros. (Substituído em 23/12: esse mato dá os Pokémon da Route 6; ver "Selvagens
  iguais ao GBA".)
- A LAU (ESPEON da Jade) fica de fora: o HGSS não tem sprite parado de ESPEON.
- A água do tanque e da lagoa vem do bloco 149 da Route 25 (ver Route 7).
- **Ginásio da Jade (etapa 2)** no interior do ginásio de Cerulean, com o conteúdo do GBA: a Jade, os três treinadores
  e o guia. A insígnia ocupa a vaga da Storm Badge (a 5ª). A TM29 do HGSS já é Psychic, então não houve troca. O
  quebra-cabeça dos espelhos e portas fica de fora.
- **Interiores de Serenia (etapa 3):** os de Cerulean, com as falas de Fortree que o GBA não editou (Hoenn: Safari
  Zone, Record Corner). (Decidido em 02/12: ficam.) Ficam de fora a troca do PLUSLE, o jogo da moeda da Hidden Power e o tutor do Sleep Talk, e a
  casa 2 fica vazia.

## 01/12/2026 — Route 6
- Header da Route 25, da área de Cerulean. A de Vermilion não tem mais header livre, e a de Cerulean tem a cidade
  para Serenia. Na divisa com Pillarton muda a textura do chão, como entre a Route 4 e Tradepost.
- A placa oeste fica na zona de Pillarton, porque a coluna dela cai numa célula com o header de Pillarton.
- O teste da Route 6 usa a prova `porygon`, que agora dá a 4ª insígnia (só QA).

## 01/12/2026 — Pillarton
- Header da Route 11, o último da área de Vermilion: com outro, a textura do chão mudaria no meio da cidade (a faixa sul
  cai nas células da Route 5).
- A faixa sul da cidade (12 linhas) fica com o header da Route 5; o nome "Pillarton" aparece ao entrar no centro. A
  alternativa (as células com o header de Pillarton) levaria o nome da cidade e a falta de encontros para o mato do alto
  da Route 5.
- As válvulas da represa são placas (o HGSS não tem modelo de válvula). A porta do ginásio fechada tem a fala da porta
  trancada.
- **Ginásio do Tchum (etapa 2)** no interior do ginásio de Vermilion, com o conteúdo do GBA: o Tchum, os seis
  treinadores, o guia e as estátuas.
  - A insígnia ocupa a vaga da Fog Badge (a 4ª), a que o portão leste confere.
  - O quebra-cabeça dos portões giratórios do GBA fica de fora, porque o HGSS não tem portão giratório. A frase do
    guia sobre os portões também sai.
  - A barreira elétrica de Vermilion sai inteira, objetos e feixes. As latas ficam como cenário, sem fala.
  - As falas dos treinadores ficam como no GBA, mesmo as duas que citam os portões. É o mesmo critério de Ferralia.
  - ~~Pendente do diretor~~ (decidido em 02/12, ver acima): o Tchum dá a TM106, trocada para Bulldoze, com a fala da
    TM do GBA.
- **Interiores (etapa 3):** o GBA deixou os interiores de Lavaridge sem editar, com falas sobre fontes termais, o
  Mt. Chimney e a Day Care. Elas entram como estão, por fidelidade ao GBA, e ficam como ponto para o diretor revisar. (Decidido em 02/12: ficam.)
  Ficam de fora o tutor do Mimic, o ZIGZAGOON da casa e o 2º balcão do Mart de Saffron. O ZIGZAGOON sai porque o
  HGSS não tem sprite parado dele, e o sprite de Pokémon que segue trava o mapa.

## 30/11/2026 — Route 5
- Header da Route 6 (área de Vermilion), para a Route 5 ter o mesmo chão de Tradepost. As pontes de madeira do GBA
  viram caminho sobre o rio, e as pedras do areal viram blocos de rocha.

## 30/11/2026 — Tradepost
- Header de Vermilion: a cidade do porto, com estrada e paredão no terreno. A estação de verdade vem de Saffron (modelo
  acrescentado à lista). A porta da estação fica um tile à direita da do GBA.
- A sede da Associação é a casa grande de Saffron, menor que a do GBA; a fonte 3×3 vira espelho d'água (a fonte do
  HGSS mede 7,5 tiles).
- As quatro trocas do GBA usam as vagas 0-3; o trocador do HGSS que oferecia a vaga 1 em Ferralia sai.
- A casa do relembrador leva à de Blackthorn (o relembrador do HGSS); lá fica só ele, como no GBA.
- Interiores de Tradepost com as falas do GBA; o FURFROU da casa vem depois da licença, como no GBA. A moça da Nest
  Ball do Mart fica de fora (a loja do HGSS tem dois clientes).

## 30/11/2026 — Route 4 no fundo do desenho, com casa de portão
- As ligações do GBA não formam um plano: o lado leste de Ferralia, onde o GBA liga a Route 4, já é Harvestvale e a
  Route 2 no desenho. A Route 4 e o que vem depois (Tradepost, Route 5, Pillarton...) vão para o fundo do desenho, que
  cresceu para 9×16 células. Entre eles, as posições relativas das ligações do GBA ficam.
- A quebra entre Ferralia e a Route 4 é uma casa de portão do HGSS (a da Route 31): seta de warp no fim da estrada de
  Ferralia, porta leste para a Route 4. É como os portões entre rota e cidade do HGSS. Os mapas continuam tile a
  tile; só a ligação muda.
- Route 4 com o header da Route 34 (mesma área de Ferralia) e o galpão da Route 34 no lugar do galpão do GBA.

## 30/11/2026 — Interiores de Ferralia
- As portas de Ferralia continuam nos interiores de Goldenrod, mas cada NPC com par no interior que o GBA liga à mesma
  porta (Rustboro e a estação) fala a do GBA. Os do HGSS sem par saem (Bill, rádio, Whitney, Abra); os funcionais
  e neutros ficam (Name Rater, senhora da amizade, sorteio, elevador).
- A bicicletaria não empresta bicicleta: Lunia não tem bicicleta no GBA.
- A estação é a da Lunia Railway com os trens suspensos (o GBA os religa depois de Voltara). O PORYGON da estação vem
  depois da insígnia do Vessel, como no GBA (lá, a 3ª insígnia).
- Ficam de fora a menina do HM Cut (a casa do cortador não é porta de Ferralia), a troca do Seedot e o Pikachu.

## 25/11/2026 — Ferralia original e desenho deslocado
- O desenho global andou uma célula para leste (+32 em x): Ferralia, acima da Route 3, passava da borda. Deslocar uma
  célula inteira preserva a partição de células e headers de todos os mapas já prontos.
- Ferralia usa o header de Goldenrod (a metrópole do HGSS): os modelos nativos da área cabem na cidade (estação do
  Magnet Train, ginásio, Centro, loja, prédios, fonte, postes) sem mexer no teto de texturas.
- Ferralia fica no nível do platô da Route 3, como diz a placa do GBA.
- O evento do pátio de cargas (que destrava o ginásio) e o ginásio ficam para a etapa seguinte; até lá a porta do
  ginásio fica trancada, para não abrir um ginásio com o interior de Goldenrod.
- Ginásio de Ferralia no interior de Goldenrod, com o conteúdo do GBA (Vessel, treinadores, insígnia, TM91). O
  quebra-cabeça de portões elétricos do GBA e o 5º treinador ficam de fora por falta de lugar no mapa de Goldenrod.
  A frase do guia sobre o quebra-cabeça saiu do texto.

## 17/12/2026 — Liga: bonecos provisórios
- **Regra:** só entram os equivalentes diretos da escolha do GBA (`AUDITORIA_GBA_2026-11-18.md`, seção 28) que o HGSS tem.
  O resto fica como estava, até o diretor escolher.
- **Riven = Psychic M, só o boneco de mapa** (sala do Koga, `T10R0301`): `SPRITE_MYSTERY_2`, o mesmo dos Psychic de
  Lunia (`273_T10R0301`, patch 0771, `eventos_gba.py`).
  - **O retrato de batalha NÃO mudou:** com a classe `PSYCHIC_M` no slot 494 (e também com `BLACK_BELT`) a luta do Riven
    não começa: a sala fica parada depois da última fala. Com `ELITE_FOUR_WILL` a luta começa (testado com
    `qa_liga2.py`). A causa não foi achada. Pendente: investigar por que classe comum trava essa luta.
- **Du = Black Belt** (sala do Bruno, `T10R0401`):
  - boneco de mapa `SPRITE_GSFIGHTER`, o mesmo dos Black Belt de Lunia (`274_T10R0401`, patch 0771);
  - retrato de batalha `TRAINERCLASS_BLACK_BELT` (slot 501, `NAME_CLASS` em `convert_trainers.py` → 0100). No HGSS a
    classe define retrato e título: a batalha mostra "Black Belt Du", sem o "Elite Four".
- **Ficam como estavam (HGSS não tem o sprite do GBA):** Angelic (Sidney), Pkas (Drake) e Doge (Wallace). Propostas
  para o diretor:
  - Angelic (Gelo): Pryce (líder de gelo; `SPRITE_GSLEADER7`, retrato `LEADER_PRYCE`); ou Skier (`SPRITE_SKIERW`,
    retrato `SKIER`); ou seguir com o Will atual (`GSBIGFOUR1`, retrato `ELITE_FOUR_KOGA`).
  - Pkas (Dragão): Clair (`SPRITE_GSLEADER8`, retrato `LEADER_CLAIR`); ou Dragon Tamer (retrato `DRAGON_TAMER`, boneco
    ainda a escolher); ou seguir com o Karen atual (`GSBIGFOUR4`, retrato `ELITE_FOUR_BRUNO`).
  - Doge (campeão): seguir com o Lance (`SPRITE_WATARU`, retrato `CHAMPION`), que já está nas duas salas; ou o Blue
    (retrato `LEADER_BLUE`); ou o Red (`SPRITE_RED`), mas o Red é o retrato do Tavinho.
- Nada gerado por IA; nenhum sprite global mudou (só `graphics_id` de dois objetos e a classe de um slot).

## 17/12/2026 — Respostas do diretor (Cap. 12, bonecos e gerador)
1. **Passway → trilha:** passagem direta, com a tela escurecendo (seta), sem casa de portão.
2. **Copas de árvore no degrau** (fileira de árvores que cruza um degrau sai na altura da 1ª árvore): corrigir agora,
   no gerador, mesmo mexendo em mapas prontos (Liga, Route 8 e outros); regressão completa depois.
3. **Músicas do Cap. 12** (montanha, caverna, epílogo): as do jogo original (GBA: Route 120, Cave of Origin, Abnormal
   Weather), não equivalentes do HeartGold.
4. **Bonecos:** Cynthia com o boneco oficial dela; Steven, Leon e quem não tiver boneco oficial ficam com provisório.
   Metagross e Charizard **não** andam ao lado deles.
5. **Temas da Cynthia:** os do jogo original, tanto o de antes da luta quanto o da luta.
6. **Angelic, Pkas e Doge:** seguem com bonecos provisórios por enquanto (os atuais).
- 17/12 (complemento): o diretor forneceu o Platinum US para os temas da Cynthia (encontro e luta) — usar as sequências oficiais do DS em vez de converter os MIDIs do GBA (mesma música, mais fiel). As três músicas de Hoenn (Route 120, Cave of Origin, Abnormal Weather) serão convertidas dos MIDIs do GBA; o diretor autorizou instalar o conversor. A ROM do Platinum fica só no scratchpad e nunca é commitada.
  _por_que_: nenhum jogo de DS tem as músicas de Hoenn; a Cynthia já existe em formato DS no Platinum.

## 20/12/2026 — Breezeport: saída das casas para o vazio (correção, sem mudança criativa)
- Causa: o 0690 tirou dois warps de Olivine (farol e porto); os ids dos warps seguintes caíram um ou dois números, mas
  as três casas continuavam saindo nos ids antigos. A casa R0501 saía no warp 7, que não existe mais (o jogador caía na
  "Mystery Zone"); a R0301 saía na porta da R0501; a R0601 saía na porta decorativa da loja.
- Ajuste: cada casa sai na própria porta (warps 5, 6 e 3 da zona 077), no gerador (`eventos_gba.py`, zonas
  `214_T26R0301`, `215_T26R0501` e `216_T26R0601`, com conferência dos ids) → `0710-breezeport-eventos-gba.patch`.
  Prova: `qa_breezeport_portas.py`.

## 21/12/2026 — Acabamento das cenas V01–V07 do diretor (correção, sem mudança criativa)
- V01 (Route 1, cruzamento): canto de caminho em diagonal ganhou peça de canto (`mapa_grade.py`). V03/V07 (Dawnmere,
  casas): a planta das casas recebe a borda do caminho. V04 (lagoa de Dawnmere): tile de água isolado pega a altura da
  lagoa; a cerca sobe ao nível 2. V06 (entrada do laboratório): escada com 2 tiles (`gba2grade.py`). V02 e as linhas
  finas da V03 já estavam corrigidas; V05 é a máquina das Poké Balls do HGSS (intencional).
- Colisão igual à da conteudo74 (`check_colisao.py --antes`: 0 tiles). Pendente com o diretor: dois pontos perto do
  laboratório onde o jogador desce um penhasco desenhado (bloqueado no GBA).

## 20/12/2026 — Exp. Share coletivo (regra do diretor, 1ª versão)
- Ligado para a equipe toda desde a primeira batalha que dá experiência, sem segurar item
  (`0080-exp-share-coletivo.patch`: `include/config.h` + `src/battle/battle_script_commands.c` do hg-engine).
- Base de cálculo, por Pokémon adversário derrotado (ou capturado): R = fórmula atual do hg-engine
  (`EXPERIENCE_FORMULA_GEN` 5+, escalada pelo nível de quem recebe). Participante de pé: floor(R / participantes de pé),
  mínimo 1 (o ganho normal, igual ao de antes). Reserva apta (de pé, não é ovo, abaixo do nível 100/limite de nível, não
  lutou): floor(ganho normal × `HT_EXP_SHARE_RESERVA_PCT` / 100), mínimo 1; o 50 % é o único `#define` a ajustar.
  Depois entram os bônus de sempre (Lucky Egg, treinador, Pokémon de troca: ×1,5 ou ×1,7, floor).
- Sem duplicar: cada Pokémon recebe uma parte só (participante ou reserva); com troca, os participantes continuam
  dividindo R; o item Exp. Share continua existindo, mas não soma nada. As reservas também ganham os pontos de esforço
  (como o Exp. Share das gerações novas).
  _por_que_: regra do diretor; o hg-engine só tinha o Exp. Share de item (metade dividida entre quem segura).

## 21/12/2026 — Pátio do laboratório de Dawnmere fechado como no GBA (decisão do diretor)
- O diretor mandou bloquear os pontos onde o jogador descia o penhasco desenhado perto do laboratório ("igual ao
  original"; "coesão dos landscapes, sempre, principalmente nos corners"). Fechada toda a beirada que o GBA bloqueia:
  47 tiles (linhas 2 e 3, x 9–17; colunas 8, 9, 17 e 18, linhas 3–9; (10,9), (9,10), (10,10)), menos a escada de 2
  tiles (13,9)–(14,9), que é o acesso.
- Método: bloqueio só na direção do degrau (comportamento de tile do HGSS), pela tabela `BORDAS` do `gba2grade.py` →
  seção `[bordas]` do `lunia_cap1.txt` → `mapa_global.py`/`mapa_grade.py`. O desenho não muda; a colisão muda só
  nesses 47 tiles (`check_colisao.py --antes`).

## 21/12/2026 — Ginásio do Nevard: as 3 comportas (etapa de eventos)
- Regras do GBA (`RustboroCity_Gym`, `Palm065_Gate1-3`/`Palm066_*`): ordem 1→2→3 ("No pressure in this channel yet…"),
  a 2ª pede o Josh (463) e a 3ª o Tommy (507) ("Beat the grower beside the field on the right/left."), já aberta =
  "Water flows through this channel."; o Marc (471) segue opcional. Textos do GBA em `texts.json` (492: 7–13).
- Cada comporta é um bg_event no canal, ao lado da passarela, na margem sul: 1 em (6,42), 2 em (2,29), 3 em (5,22)
  (o jogador fica em (6,43), (2,30), (5,23)); na própria passarela o bg_event não responde com ela aberta (tile livre). Ligar grava a flag e recarrega o mapa no mesmo ponto (warp, ~1 s de tela
  preta); o gancho `HT_MapMatrix_Load` (`src/ht_matrix.c`, `0779-nevard-comportas.patch`) troca o bloco pela flag ao
  carregar a matriz 258. A vitória sobre o Nevard liga as 3 e o gancho também abre tudo com `FLAG_HT_DEFEATED_NEVARD`.
  _por_que_: no DS cada canal bloqueia a passagem (arte de 21/12), então a ordem também é garantida pelo mapa: as
  comportas 2 e 3 ficam atrás do canal anterior; o teste de ordem do script fica como no GBA.
- O Tommy (507) sai de (7,17) para (1,24), olhando para leste, entre as comportas 2 e 3 (no GBA ele fica entre as duas,
  à esquerda; em (7,17) ele ficava atrás da comporta 3, que o exige). O Josh (13,34) e o Marc (10,17) não mudam.
- Blocos novos e tabela do gancho: `tools/hollowtide_ds/comportas.py` (o gerador da arte, `provas/nevard_arte`), chamado
  pelo `build.sh` com `comportas.json`; os blocos entram no primeiro índice livre de a/0/6/5 na hora (hoje 820–822) e
  as flags saem do `hollowtide_flags.inc`. O `build.sh` limpa os `.c` que os patches criam em `src/` do hg-engine.
- Flags: quinta faixa do `flags.py` (FLAG_UNK_52D…543, entre a última bola de item do HGSS, 1310, e as de treinador,
  1360): sem nenhum uso em script, zona, hg-engine ou como constante no binário do HeartGold; dentro de NUM_FLAGS
  (vão no save), fora das que zeram (MAPTEMP, TEMP, diárias) e das de sistema. FLAG_HT_NEVARD_GATE_1/2/3 = 1325/1326/1327.

## 21/12/2026 — Ginásio do Nevard: eventos na estufa nova
- A estufa nova (matriz 258, `estufa_nevard.txt`, x 0–20, y 0–45) substitui o desenho de Celadon; os eventos da zona
  352 (`0779-nevard-comportas.patch`) passam para ela e o que valia no mapa antigo (comportas no canal, Tommy em (1,24),
  Josh em (13,34), Marc em (10,17), Nevard em (7,3), estátuas da entrada) deixa de valer.
- Comportas = rodas na parede (bg_event no tile da roda, bloqueado): 1 em (1,36) e 3 em (1,12), faladas de (2,y)
  olhando para oeste; 2 em (19,24), falada de (18,24) olhando para leste. O script recarrega o mapa no mesmo ponto e
  na mesma direção. No campo `player_facing_dir` do HGSS, oeste = 2 e leste = 1 (o 3 não responde olhando para leste;
  conferido no emulador).
- Personagens: Nevard (10,2) no palco, olhando para o sul; Tommy (10,16) e Josh (10,26) no corredor do meio, olhando
  para o sul (visão 3, como antes); Marc (17,8), olhando para leste com a visão de antes (opcional, como no GBA).
- Saída: 3 warps no tapete (9..11,44), todos para a porta do ginásio em Harvestvale (MAP_T21, warp 3); o warp 0 é o do
  meio, onde o jogador chega. Nenhum tile do tapete fica sem saída. As estátuas (bg_event do script 1) saíram: a estufa
  não tem estátuas (a fala continua no arquivo de texto, sem uso). As bolas de item e a pedra que apareciam nas capturas
  da arte vinham do teletransporte de teste (objetos de Harvestvale), não da zona: jogando, não aparecem.
- Header 395: MAPSEC_CHERRYGROVE_CITY (Harvestvale), como o GBA (RustboroCity_Gym, MAPSEC_OLDALE_TOWN); antes ficava o
  de Celadon e a tela de salvar dizia "Horizon City" (`headers.json`).
- _por_que_: a planta aprovada pelo diretor em 21/12 põe as rodas nas paredes e os treinadores no corredor central; as
  regras do GBA (ordem 1→2→3, Josh antes da 2, Tommy antes da 3, porta trancada até a irrigação) não mudam.
- Dicas das rodas 2 e 3 (decisão do diretor, 22/12): "Beat the grower on the center path.", no lugar de "beside the
  field on the right/left": na estufa os dois treinadores ficam no corredor do meio.
- Lado de fora da estufa (decisão do diretor, 22/12): nada de jardim ou fundo verde em volta. "Isso não é de Pokémon. Tem
  que ser como nos jogos oficiais": o entorno, as paredes e os cantos seguem os interiores do HGSS.
- Peças do HGSS na estufa (22/12): fora das paredes é preto; canteiros verdes com a grama, os arbustos e as flores do
  ginásio de Celadon; seco = terra clara com tufos oficiais; tapete vermelho com moldura, sobre os 3 tiles de saída.
  _por_que_: a manivela de Cianwood é um objeto à parte, não uma peça do mapa, e não deu para copiar; a roda é nossa,
  com o formato e as cores dela. Aberta ou fechada aparece pela posição e por uma luz pequena.

## 22/12/2026 — Quinas unidas e subidas em escada de pedra (pedidos do diretor)
- **Quinas:** o diretor viu que as quinas dos penhascos estavam separadas em todos os mapas. As duas faces acabavam sem
  se tocar; agora uma peça de rocha une a borda de cima aos pés das duas (`mapa_grade.py`, vale para todos os mapas).
- **Subidas:** "pegasse exemplos oficiais e replicasse, para dar naturalidade à rampa". Onde um caminho sobe um nível
  de penhasco (23 pontos), a areia inclinada virou a escada baixa de pedra do HGSS (Routes 30, 32 e 46), com a mureta
  estreita de cada lado cobrindo a ponta da rocha. A areia fica plana em cima e embaixo.
  _Por quê:_ é assim que o HGSS atravessa um degrau de terreno num caminho; no GBA esses pontos são escada ou rampa.
  Continuam rampa a subida longa de Storm Ridge e as planas da Liga e da Route 7.
- **Pedras soltas:** o topo usava a faixa de grama da textura do penhasco (parecia rasgado); agora são rocha maciça.
- A colisão não mudou (`check_colisao.py`); só o desenho e a altura do chão nas escadas. A textura da escada vem do
  bloco 6 (Route 30), acrescentado aos doadores da área de Dawnmere.

## 22/12/2026 — Pontas das fileiras de árvores (pedido do diretor)
- O diretor viu as laterais das florestas cortadas em linha reta ("rebarbas das árvores"). A faixa que repete as árvores
  (`tree01_re`) traz o lado da vizinha embutido, e a fileira acabava nesse corte. Agora as duas pontas de cada fileira
  são a árvore inteira, com a copa redonda, como na Route 29 do HGSS; o miolo continua na faixa (`mapa_grade.py`).
- Validação: contagem do testador no desenho inteiro, 2374 cortes retos antes e 0 depois. A colisão não mudou.

## 22/12/2026 — Ilha da Liga redesenhada (diretor: "Autorizado"; floresta nos altos: "claro pode sim")
- O diretor marcou barrancos soltos e pediu opinião. Agora cada andar tem um paredão contínuo, os dois arcos ficam
  encostados na pedra, o de cima ganhou uma escada larga, os canteiros de flores acabam antes da beira e os arbustos
  ficam em pares (regras `PATAMARES` e `floresta` do `gba2grade.py`, só para a Liga).
- **Floresta:** cobre os altos sem acesso, a leste e a oeste, emendada com a mata de fora. Só usa quadrados 2x2 inteiros,
  para não deslocar os pares de árvores de Pillarton e da Route 12.
- **Saída do túnel:** as árvores ao sul do largo escondiam o jogador em (19,30); o muro virou uma fileira de arbustos e
  as duas primeiras linhas da mata recuaram. Fora dos arcos, nenhum tile esconde o jogador.
- **Peça de emenda** (`mapa_grade.py`, todos os mapas): fecha o vão onde um paredão lateral muda de altura entre duas
  linhas.
- _Por quê:_ no GBA a ilha é chapada; os degraus do DS deixavam à vista pontas de rocha que o GBA não tem. A Liga
  não copia nenhum mapa oficial: segue o jeito do Indigo Plateau (paredões inteiros, escada larga e mata fechada).
- O alcance do jogador é o mesmo (195 tiles e as 2 portas); mudam 29 tiles, todos no alto sem acesso.

## 22/12/2026 — Liga: saída do túnel (acabamento da ilha)
- O paredão a oeste do largo desce reto, da lateral do prédio do túnel até a mata; antes começava solto na grama.
- Três tiles bloqueados que ficaram com cara de grama livre, (18,30), (18,31) e (19,31), viraram arbustos (regra `chao_falso`).
  A colisão não mudou.
- _Por quê:_ ficam como estão a linha marrom em Breezeport (97,178) e a copa sobre o telhado em Pillarton (114,416): as
  correções tentadas saíram piores que o defeito.

## 22/12/2026 — Qualidade do jogo oficial em tudo (regra do diretor)
- "Sempre almejando a qualidade do jogo oficial. Para qualquer coisa." Vale para mapas, interiores, bonecos, eventos e
  telas: comparar com a peça equivalente do HGSS antes de entregar e, na dúvida, copiar o jogo oficial.
- **Estufa do Nevard:** piso C (pedra cinza) no lugar do piso marrom com verde, e canteiros coesos.
- **Só recursos dos jogos (regra do diretor, 22/12):** "Evite fazer e utilizar tiles inventadas. Use apenas recursos dos
  jogos." Tiles e texturas saem do HGSS ou do Platinum, com os pixels originais. Sem peça oficial, relatar ao diretor.

## 22/12/2026 — Dificuldade do primeiro capítulo (aprovado pelo diretor: "pode sim")
- O Zigzagoon do Kai perde o Sand Attack; o resto do time fica igual. O Shroomish do Nevard baixa do Nv. 12 para o 11; o
  Treecko continua no Nv. 14. A fala da mãe depois da derrota não muda.
- _Por quê:_ no ensaio das três partidas, a Snivy vencia o Kai em 6 de 10 tentativas (Fennekin e Mudkip, 10 de 10), e o
  Mudkip perdeu 4 vezes para o Nevard antes de vencer no Nv. 15.
- **Quem mede a dificuldade é o diretor (22/12):** ele joga e traz os ajustes. As partidas de validação passam pela
  história com Pokémon Nv. 100 que obedecem, só na ROM de teste, para achar travamentos e bloqueios.
- **Alavanca no lugar das rodas (diretor, 22/12: "troca as rodas pela alavanca de Azalea"):** peça oficial do ginásio de
  Azalea, vermelha com a comporta fechada e azul com ela aberta. Nenhuma fala do ginásio cita a roda; textos iguais.

## 23/12/2026 — A trovoada para depois de "The storm was gone." (epílogo)
- Na volta do epílogo ao cume, a trovoada continua até a fala "Hours later, Doge came back to the summit. / The storm
  was gone." e para na 2ª página dela, com a fala na tela. Depois disso a trilha (MAP_R28, 32) e a crista/cume
  (MAP_T31, 90) ficam com tempo limpo: ao andar, entrar e sair, ao salvar e no CONTINUE. Os cabeçalhos continuam com a
  trovoada (byte +20 = 4) para o resto do jogo até o epílogo; o Flash e o clima dos outros mapas não mudam.
- Como: comando de script novo do hg-engine (`RunNewCommand 100`, `src/ht_clima.c`) que faz o mesmo que o
  `flash_effect` faz com o 12 do Flash, mas com o clima 0; e um gancho em `MapHeader_GetWeatherType` (0x0203B3E4) que
  devolve 0 nos mapas 32 e 90 com `VAR_HT_EPILOGUE` >= 3 (o script 013 do cume liga o 3 antes da fala).
- _Por quê:_ o caminho do guia (escrever 0 no 0x0C do Flash em 0x020436D4 com `AdrsValueSet` e rodar o `flash_effect`)
  muda uma instrução do ARM9 em execução sem limpar o cache de instruções (o comando 7 é um `strb` simples); o DeSmuME
  aceita, o DS real pode executar a instrução velha e escurecer a tela como o Flash. Além disso, sozinho ele não segura a
  volta da trovoada ao recarregar o mapa. O comando novo e o gancho não escrevem em código.

## 23/12/2026 — Mato alto e pedras soltas com as peças oficiais (pedido do diretor)
- "Não gostei desses morrinhos. Estão muito antinaturais. Validar também se os patches de grama estão coesos com os jogos
  originais [...]. Se for constatado que está com problemas, rever todos." Comparado com 12 rotas do HeartGold: o problema
  estava em todos os mapas.
- **Mato alto:** ganhou a borda do HGSS (`egrass_u`, `egrass_v`, `egrass_ro`, `egrass_ri`); antes terminava em corte reto.
  As pontas de 1 tile foram suavizadas: 74 tiles em 14 mapas trocaram entre mato e grama. Nenhum bloqueio mudou.
- **Pedras soltas:** o bloco com textura de paredão virou a pedra redonda do HGSS (`rock01` em terra, `sea_rock` no mar), no
  nível do chão. São 109 tiles, todos ainda bloqueados.
- **Falhas brancas:** margens de lagoa nas Routes 6, 7, 9 e 13, canto de Ferralia visto da Route 3 e mar de Horizon. Faltava
  a textura na área vizinha.
- _Por quê:_ a forma do mato vem do GBA, que tem degraus de 1 tile; no HGSS os canteiros têm degraus maiores e borda de folhas.

## 23/12/2026 — Água listrada, linha na areia, fresta no caminho e mato de Ferralia
- **Causa das listras e linhas:** em 636 peças do chão (água, areia, calçada, flores, grama) a coordenada da textura passava
  do limite do DS e dava a volta. O gerador agora recua cada peça por um múltiplo da repetição da textura. `check_uv.py`
  confere: 0 peças assim, como no HeartGold original.
- **Fresta verde nos caminhos:** a camada de baixo do caminho passa a ser de caminho, não de grama.
- **Ferralia:** os dois canteiros ao sul são mato alto no GBA e aqui saíam como gramado baixo (escolha técnica de 25/11, no
  `land.json`). Agora usam a peça oficial de mato alto. `check_mato.py` confere marca x desenho nos mapas de Lunia.

## 23/12/2026 — A paisagem continua para fora da borda do mapa
- No sul (a pé) aparecia uma faixa preta de até um terço da tela, e no leste uma lasca. O gerador agora desenha uma moldura
  além da borda, só onde a câmera alcança a partir de um tile em que o jogador chega. Ela repete o que está na borda (árvore,
  água, chão) com as mesmas peças oficiais e não é andável: colisão, alturas e objetos não mudam.
- As margens retas de água foram juntadas em faixas de até 8 tiles, com o mesmo desenho: o pior ponto caiu de 2810 para 2222
  polígonos (2x2 blocos).
- Fica de fora: o mar do oeste em z 136-167, cercado de árvores, onde o jogador não chega.

## 23/12/2026 — Selvagens iguais ao GBA em todos os headers de Lunia
- Comparação de todas as tabelas do GBA (`src/data/wild_encounters.json`) com as do DS, mapa a mapa, pelo caminho do
  jogo (célula da matriz → header → byte de tabela em +0 → `data/Encounters.c`). O GBA (23ap) é a fonte.
- **Ferralia:** o header de Goldenrod (`MAP_T25`, 76) não tinha tabela (byte 255), e o mato da cidade não dava
  encontro. A tabela do GBA (grama, taxa 15, Nv. 20-23) vai para a tabela 45 do HGSS (`ENCDATA_UNUSED_045_UNKNOWN_045`),
  vazia e sem header, e o header 76 passa a apontar para ela.
- **Route 10 (faixa nas células de Voltara):** o header de Saffron (`MAP_T11`, 59) não tinha tabela, e o mato e o mar das
  20 linhas de cima da Route 10 não davam encontro. O header 59 passa a usar a tabela da Route 10 (a da Route 19). Voltara
  não tem mato nem água no desenho.
- **Mato da Route 6 nas células das cidades:** 12 tiles caem nas células de Pillarton (header da Route 11) e 29 nas de
  Serenia (header de Cerulean); todos são da Route 6 e as duas cidades não têm mato. Eles passam a dar os Pokémon da
  Route 6, como no GBA: a grama dessas duas tabelas é a da Route 6 (taxa 20, os 12 espaços; campo `grama_de` do
  `map_bindings.json`). Pillarton = grama da Route 6 + surf e pesca de Pillarton do GBA (antes: a tabela de Kanto, com
  Drowzee e Rattata no mato e sem surf nem pesca na água). Serenia = grama da Route 6, surf e pesca zerados.
  - **Substitui** a nota de 01/12 (Serenia) "um pedaço de mato da Route 6 fica sem encontros". _Por quê:_ era uma
    limitação técnica (cada célula tem um header só, e a tabela do header era a da cidade), não uma escolha do diretor;
    a tabela do header pode ter a grama da Route 6 sem conflito, porque a cidade não tem mato.
- **Tabelas do HGSS que vazavam, zeradas** (o GBA não tem selvagens nesses lugares): pesca e surf de New Bark em
  Dawnmere, de Cherrygrove em Harvestvale, de Vermilion em Tradepost (com o Rock Smash) e de Cerulean em Serenia; surf de
  Celadon em Horizon; grama da Route 16 na Passway (header R16R0301). Cada tabela só é usada por esse header. Pescar
  nesses lugares dá "Not even a nibble...".
- Como: `map_bindings.json` (Ferralia, Pillarton e as entradas de mapas sem tabela no GBA, que o `convert_encounters.py`
  agora zera) e o campo novo `encontros` do `headers.json` (`map_headers.py` grava o byte +0 do header).
  `qa_encontros.py` (na regressão, ROM porygon) confere o narc de todas as tabelas, e falha se algum header alcançável
  em Lunia tiver selvagens fora do `map_bindings.json`.
- _Por quê:_ o GBA tem essas tabelas (ou não tem selvagens nesses lugares) e nada no projeto decidiu outra coisa. Ficam
  como estão, por decisão já tomada: a Liga (a água de Ever Grande fica na parte baixa, fora do jogo, 09/12); as Routes
  14 e 15 (ainda não estão no desenho do DS); as bordas de célula que usam a tabela do mapa vizinho de Lunia (faixa sul
  de Pillarton e leste da Route 12 com a da Route 5, coluna Route 7/13).
- **Diferença que fica:** na pesca com a Good Rod e a Super Rod as espécies e os níveis são os do GBA, mas as chances são as
  do DS (vagas fixas de 60/30/5/4/1; no GBA, 60/20/20 e 40/40/15/4/1).

## 23/12/2026 — Riscas no chão e cercas que bloqueavam sem aparecer
- **Riscas:** uma faixa de grama de 1 tile entre dois caminhos virava uma linha cinza (as duas beiradas se cobriam). Agora
  o gerador resolve no desenho (`mapa_grade.py`): a faixa vira caminho; a de Tidemouth fica com 2 tiles de grama.
- **Cercas longas:** em Voltara, na Route 4 (com a ponta leste em Tradepost) e em Ferralia, a cerca bloqueava sem ser
  desenhada. Ela agora é partida por bloco e aparece inteira; cerca sobre calçada fica direto no piso, como em Goldenrod.
- Só o desenho muda: colisão, alturas, objetos e marcas de mato iguais. `check_bordas.py` procura faixas soltas.
  _Limite:_ parte do critério dele também acusa margens de água do HeartGold original; vale como busca, não como régua.

## 23/12/2026 — GitHub, armazenamento e fiscal de terreno (pedidos do diretor)
- Correção aprovada pelo testador vai para o GitHub sem nova pergunta, só no branch do projeto, sem ROM nem save.
- ROM de teste sai quando o teste termina; entrega antiga fica em `.xdelta` conferido.
- Agente novo, `terreno`: compara relevo e chão com os jogos originais e responde pelas colisões ("muitos lugares do mapa
  é vazio, deveria dar para andar, mas tem uma parede invisível"). Ele aponta; o `mapas` corrige.

## 23/12/2026 — Ferralia separada, com casa de portão na Route 3 (diretor: "casa de portao parece interessante")
- Ferralia sai de junto de Harvestvale e da Route 2 no desenho do DS e fica isolada, como a Route 4 e a Liga. A entrada
  pela Route 3 passa a ser uma casa de portão do HeartGold, como já é entre Ferralia e a Route 4.
- _Por quê:_ (1) de Ferralia se via Harvestvale, que no GBA não é vizinha ("isso nao deveria ocorrer"); (2) entrando a
  pé, as construções não carregavam: o HeartGold só troca a lista de modelos da área ao recarregar o mapa.
- **Ginásio do Nevard (23/12):** 3 lutas obrigatórias antes do líder; o Marc deixa de ser opcional e libera a alavanca 1.
  Substitui a regra do GBA de 21/12. Água e plantas com animação oficial.
- **Saídas visíveis (23/12, diretor: "essa saida aqui é um erro crasso"):** toda casa de portão aparece também por fora.
  A saída leste de Ferralia era só uma seta de warp encostada nas árvores; o mesmo na Route 4 oeste, na Passway leste e na
  Route 9 oeste. As quatro recebem o prédio oficial do HeartGold com a estrada chegando à porta. _Regra:_ nenhuma saída
  termina em árvore ou parede sem porta, casa, escada, caverna ou estrada continuando.

## 23/12/2026 — O GBA deixa de ser referência; vale a originalidade dos agentes
- Diretor: "podemos parar de olhar para gba ja que temos os esqueletos e olhar para a originalidade dos nossos agentes."
- O GBA fica como esqueleto (história, personagens, ordem dos lugares). "É assim no GBA" não justifica mais um mapa
  confuso nem um texto errado. A régua é a qualidade do jogo oficial, só com peças oficiais.
- O que está aprovado não se refaz. História, personagem e desenho grande continuam indo ao diretor antes.
- **Primeiros usos:** a placa leste de Ferralia, depois da insígnia, diz só "East Line - Route 4"; o Vessel, ao entregar
  a insígnia, acrescenta "The east road to Route 4 is open now."
- **Limite da originalidade (diretor, no mesmo dia):** "sempre respeitando os elementos do jogo original, sem criar nada do
  zero"; "No caso de criar tiles que não existem, sempre utilizando elementos que existem dentro do jogo." O novo está no
  arranjo (traçado, ruas, relevo, composição), nunca na peça. Do GBA já veio a estrutura e o formato dos mapas; daqui em
  diante eles podem ser diferentes do GBA.

## 23/12/2026 — Pontes de madeira e boca de caverna (diretor: "sim")
- O aterro reto de areia sobre o rio vira a ponte de madeira oficial do HeartGold: Route 1, Route 4, Tradepost e
  Pillarton. Passagem, altura e colisão não mudam. Substitui o tabuado como caminho só nesses lugares.
- A caverna do cume (Storm Summit) troca a fachada de casa de portão pela boca de caverna oficial, com o mesmo warp.
- _Por quê:_ varredura de terreno de 23/12; no HeartGold rio se cruza por ponte e gruta tem a boca aberta na pedra.

## 23/12/2026 — Passway e Storm Trail ligadas por casa de portão (diretor: "pode")
- A passagem entre a Passway e a trilha da Storm Mountain ganha a casa de portão oficial nas duas pontas. Substitui a
  passagem direta com a tela escurecendo (17/12).
- _Por quê:_ dos dois lados a estrada acabava de repente, no mar e nas árvores, sem espaço para continuar. A trava da
  história para subir a trilha não muda.

## 23/12/2026 — Poké Ball à venda nas lojas (defeito do diretor: "o mart nao tem pokeball pra vender!!!")
- **Causa:** a loja por insígnias do HGSS só mostra a Poké Ball com a flag 154 (`FLAG_UNK_09A`), lida pelo `InitMartUI`.
  No HGSS quem liga essa flag é o tutorial de captura da Lyra na Route 29, o único `setflag 154` do jogo. A Route 29
  virou a nossa Route 1 sem as cenas de Johto, e a flag nunca mais ligou: nenhuma loja vendia Poké Ball.
- **Correção:** a flag liga no laboratório, quando o Prof. Alex entrega o inicial e a Pokédex (no mesmo ponto em que o
  GBA liga a `FLAG_ADVENTURE_STARTED`). Antes disso a loja não tem Poké Ball, como no HGSS antes do tutorial. Os saves
  que já passaram do laboratório não precisam fazer nada: o script comum das lojas (`std_pokemart` e
  `std_special_mart`) liga a flag para quem já tem a Pokédex, antes de abrir a lista (`0780-loja-pokeball.patch`).
- **Cliente da loja de Harvestvale:** comparava `VAR_SCENE_ELMS_LAB` com 4, que no nosso jogo só chega a 1, e dizia
  sempre que as Poké Balls tinham acabado. Agora a fala muda quando o jogador recebe a Pokédex ("I'm going to buy
  Poké Balls"), como no GBA. As duas falas já existiam.
- Teste: `qa_loja.py` (na regressão, ROM porygon), sem ligar flag por fora: compra de verdade antes e depois do
  laboratório, captura com a Poké Ball comprada, as lojas de todas as cidades da história e um save antigo (depois do
  Nevard, de uma ROM sem a correção) pelo CONTINUE.
- _Por quê:_ defeito; a flag era um efeito colateral de uma cena do HGSS que saiu do jogo.

## 23/12/2026 — Jared volta ao ginásio de Pillarton (defeito do diretor: treinador Nv. 40+ no ginásio do Tchum)
- O GBA, ao criar a Route 14 opcional (commit 2b727af6), reaproveitou a vaga `TRAINER_JARED` (460 no DS) para o Otto
  (Rockruff 42, Houndoom 44). O montanhista do ginásio de Pillarton usa essa vaga e passou a lutar com o time do Otto.
- A vaga 460 volta ao Jared de antes desse commit: Hiker, Geodude 26 e Diglett 26, IVs 12, IA Check Bad Move, com o
  nome Jared; as falas do ginásio já eram as dele (`REESCRITAS` no `convert_trainers.py`). O índice não muda, então quem
  já lutou com ele continua com o treinador vencido.
- A Route 14 ainda não está no DS: quando entrar, o Otto ganha uma vaga própria.
- Teste: `qa_jared.py` (luta pela visão, time lido na memória da batalha, fala de desafio e de depois).
- _Por quê:_ defeito (o mesmo treinador dividido entre dois lugares).

## 23/12/2026 — Frases que orientam o jogador, vendedores especiais e pontes da Route 5 e 12 (diretor: "pode")
- **Líderes que dizem para onde ir, ao dar a insígnia:** Nevard (Route 2 ao sul), Tchum (Route 6 a leste), Jade (Route 7
  até Horizon) e Chelsia (Route 8 ao norte). O Vessel já ganhou a dele; Jay, Hoc e Nami já orientavam.
- **Falas que acompanham a história:** 2ª placa da Route 2 em Harvestvale, passageiro de Ferralia, guarda do ginásio de
  Serenia, placa da trilha e alpinista em Passway, recepcionista do hotel de Tidemouth.
- **Vendedores especiais de volta:** Harvestvale, Pillarton, Serenia, Passway e Tidemouth, com as listas do HeartGold.
- **Ponte de tábuas** também na Route 5 (4 pontos) e na Route 12 (1), como nas outras.
- _Por quê:_ o jogador ficava sem rumo depois de algumas insígnias; as lojas perdiam as bolas especiais; pontes iguais no
  jogo todo.

## 23/12/2026 — Nova Ferralia aprovada (diretor: "pode", sobre a planta e as amostras)
- A cidade muda para as células 5-7 × 14-15 do desenho, isolada na mata, com casa de portão nas duas entradas (Route 3 e
  Route 4). Avenida reta da entrada ao ginásio do Vessel; Center e loja na primeira esquina; estação e sede no cruzamento; a
  rua leste acompanha o trilho elevado até a Route 4. Rua de pedra escura com meio-fio, separada da calçada.
- Pátio de cargas com trem parado (o de passageiros, porque o HeartGold não tem vagão de carga) e caixas.
- Sede da Ferralia Rail & Steel no prédio escuro da Torre de Rádio, trancada e com guarda.
- Quem salvou nas ruas da Ferralia antiga volta na frente do Pokémon Center novo.
- Só peças do HeartGold; interiores, pessoas, itens e cenas continuam os mesmos, em lugar novo.
- _Por quê:_ de Ferralia se via Harvestvale, os prédios não carregavam ao chegar a pé e a saída leste acabava nas árvores.

## 23/12/2026 — Água animada na estufa do Nevard (diretor: "animação na agua e nas plantas")
- A água dos canais corre com a animação oficial das rotas do HeartGold (área 52, animação 0); o canal seco fica parado.
  Só o ginásio do Nevard usa essa área. Conferência: `check_agua.py`.
- _Por quê:_ pedido do diretor ao aprovar o ginásio.

## 23/12/2026 — Saída leste de Ferralia (o diretor ficou 5 minutos procurando a saída depois do Vessel)
- Placa leste (a da `Palm101_Route4Sign`): com a insígnia do Vessel (`BADGE_PLAIN`) mostra só "East Line - Route 4";
  sem ela continua a fala de estrada fechada. Texto novo no fim do banco 581 (mensagem 48).
- Vessel, ao entregar a insígnia: a explicação termina com "The east road to Route 4 is open now." (nova página
  depois de "keep your ears open on the road ahead.").
- Textos próprios, sem base no GBA (diretor, 23/12: o GBA agora é só esqueleto). Teste: `qa_ferralia_saida.py` (ROM
  visual): placa sem a insígnia, luta com o Vessel e as páginas da entrega, placa com a insígnia; os três textos são
  conferidos também na ROM.
- Junto: `check_treinadores.py` (na regressão, ROM de conteúdo) lê a ROM final e acusa a mesma vaga de treinador em
  dois lugares de Lunia e o treinador comum acima do líder do mapa ou mais de 6 níveis acima dos outros. Na ROM de
  antes do Jared acusa o ginásio de Pillarton (vaga 460, Nv. 44); na corrigida passa.
- _Por quê:_ pedido do diretor (jogador perdido depois de uma insígnia).

## 23/12/2026 — Construções nas divisas a pé (defeito do diretor: "todas as construçoes estao invisiveis")
- **Causa:** o HeartGold só lê a lista de construções da área (e as texturas de chão dela) quando o campo é montado: warp,
  CONTINUE, volta de luta ou da mochila. Cruzando a divisa andando, a lista antiga continua, e o prédio que não está nela
  vira pedaços laranja.
- **Correção, sem tela preta:** as listas de uma região ligada a pé agora são iguais e têm só o que se vê dela.
  Região 1: Dawnmere a Breezeport e Route 3. Região 2: Route 4 a Passway. Região 3: Route 9 a Route 11. Saem os modelos
  do HGSS sem uso em Lunia (nenhum interior usa essas listas). `land.json`: `modelos_area` com `listas` e `modelos`.
  - A Route 4 e a Route 9 dividiam a lista com cidades de outra região. Ganham uma área própria (3 e 4, sem uso em Lunia),
    com o mesmo chão de antes (`areas` no `land.json`, `area` no `headers.json`).
  - As texturas de chão que faltavam para quem vem de longe entram em `texturas_area` (lagoa, rio, onda, calçada).
- **Junção com as pontes (24/12):** as tábuas (`bridge_b`, `bridge_c`) entram também no chão das áreas 7, 10, 13 e 15, que
  as veem de longe; da lista de Ferralia saem quatro modelos sem uso (32 a 35), para caber no teto de texturas.
- **Limite achado (o travamento de Voltara de 03/12):** o HGSS aceita no máximo 3 modelos com luz de dia e noite por
  lista. Com 4, a animação da porta fica sem vaga, e o jogador sai da casa sem poder andar. Por isso os 6 postes de
  Tidemouth passam a ser o mesmo modelo dos de Voltara (`ko_light`, igual na tela; `trocar_modelos` no `land.json`).
- **Pendente, com o diretor:** o canto nordeste de Breezeport (header da Route 11), onde somar as duas regiões estoura a
  memória do campo (medido: 5 KB livres e o jogo quebra), e o mar com Surf, que liga as três regiões.
- **Testes:** `check_construcoes.py` refeito (regiões, chão, memória e luzes), `listas_construcoes.py` (tabela por região) e
  `qa_divisas.py` (cruza cada divisa andando, nos dois sentidos, e compara com o warp; `--vida`: porta, mochila, luta,
  SAVE e CONTINUE depois do cruzamento).
- _Por quê:_ defeito; os testes antigos chegavam às cidades por warp e não viam o problema.

## 24/12/2026 — Flores animadas no Nevard e mar aberto com escurecimento (diretor: "pode sim, animadas")
- **Estufa do Nevard:** os canteiros usam as flores das rotas do HeartGold (`flower01`, `flower02`), com a animação oficial, no
  lugar das flores paradas. Só o conjunto de texturas 52, usado só pelo ginásio.
- **Mar com Surf (depois da Nami):** Breezeport, Passway e Tidemouth continuam ligadas pela água, com um escurecimento curto
  da tela no meio do mar, para o jogo carregar os prédios da região de destino.
- _Por quê:_ movimento nas plantas, pedido ao aprovar o ginásio; as três regiões não cabem juntas na memória do jogo.

## 24/12/2026 — Placas no lugar das caixas de correio (diretor: "pode")
- Dawnmere, Harvestvale, Breezeport, Route 1 e Route 2 usavam a caixa de correio vermelha como placa. Passam a usar as
  placas oficiais do HeartGold (madeira ou metal), como na nova Ferralia. Textos e posições não mudam.
- _Por quê:_ caixa de correio não se lê como placa.

## Ferralia nova: o mapa (24/12, diretor aprovou a proposta: "pode")

- Desenho próprio (o GBA deixou de ser referência de desenho): `tools/hollowtide_ds/ferralia_cidade.py` guarda planta,
  prédios, placas, portas e posições das pessoas; `pecas_goldenrod.py` copia rua, meio-fio, cercas, arco, viaduto, trem e
  caixas dos blocos oficiais de Goldenrod. Nenhuma peça nova.
- Lugar no mundo: origem (160, 448), 96x64, células (5-7, 14-15), header 76. A cidade antiga (x 25-96, z 92-155) virou mata.
- Entradas: casa de portão ao norte da Route 3 (interior R35R0101) e a da Route 4 (R31R0101) na ponta leste da rua.
- Tile que o prédio ou o trem cobre inteiro é bloqueado, como parte da planta. Meio corpo coberto continua andável.
- Portas sem interior ligado têm a fala de porta trancada (sede, floricultura, salão de jogos, casa 4, galpão).
- Placas da Route 3 e da cidade usam modelo de placa, não a caixa de correio.
- Falas do portão da Route 3, placa da estação, destino do trem e saves da cidade antiga: ver "Ferralia nova: pessoas, trens e
  saves".

## Ferralia nova: pessoas, trens e saves (24/12, etapa B)

- **Saves antigos:** quem salvou nas ruas da cidade antiga (mapa 76 com x < 160 ou z < 448, inclui a ponta norte da Route 3)
  abre em (195, 486), na frente do Center novo. `src/ht_ferralia.c` (0791) troca `CheckFlag966`, que só o CONTINUE usa: o jogo
  segue o caminho dele de depois dos créditos (dynamicWarp; jogador, seguidor e NPCs criados do zero). Quem salvou dentro de
  um prédio abre nele e sai pela porta nova. Itens, insígnias e a cena do pátio pela metade continuam.
- **Placa da estação** (217, 470): "Ferralia Station / Lines to Voltara and Tradepost.", no formato da placa de Voltara.
- **Guarda da sede:** "Staff only. The door stays locked.", porque ele fica ao lado da porta trancada.
- **Casa de portão da Route 3** (`R35R0101`): saem o Spearow do porteiro e o Radio Card da moça. Falas próprias, uma antes e outra
  depois da insígnia do Vessel. A casa da Route 4 (`R31R0101`) já servia e não muda.
- **Trens:** o ponto de saída especial (`scrcmd_582`) é a frente de cada estação: Ferralia (214, 470) e Tradepost (79, 488).
- Testes: `qa_ferralia_vida.py` (falas, trens, pátio com derrota) e `qa_ferralia_saves.py` (saves feitos na ROM de 23/12d).
- _Por quê:_ etapa B da cidade aprovada; os textos usam só o que a história já diz.

## Placas da região de Johto (24/12, diretor: "pode")

- Dawnmere, Route 1, Harvestvale, Route 2 e Breezeport usavam a caixa de correio vermelha (`board_b`, 0x1E) em toda placa.
  Agora seguem o uso do HeartGold: madeira (0x1D) na placa da cidade e nos avisos ao ar livre, placa de rota (0x20),
  placa de prédio (0x1F) e a de ginásio (0x21). `PLACA_MODELO` no `gba2grade.py`.
- Continuam caixas de correio, porque estão ao lado de casa e dizem de quem ela é: a do jogador e a dos vizinhos, em Dawnmere.
- Route 4: as duas placas também passam à placa de rota (0x20). Listas: 0 e 6 ganham 29, 31 e 33; na região da Route 4 o 30 dá
  lugar ao 32.
- Placa é sempre tile bloqueado, mesmo quando o GBA deixava pisar (4 em Breezeport) ou dentro da água (fonte de Passway).
- Dois postes andam um tile para não cobrir a placa (`LAMPIAO_MOVIDO`): Breezeport, cartaz da Team Palm; Route 2, placa sul.

## 24/12/2026 — Frases e vendedores aplicados (lista de 23/12, diretor: "pode")
- **Líderes:** a frase é a última página da entrega (depois da TM): Nevard, Tchum, Jade e Chelsia.
- **Falas com condição** (antes dela, a fala de sempre): 2ª placa da Route 2 (Nevard vencido), passageiro de Ferralia (insígnia
  do Vessel), guarda de Serenia (santuário resolvido), alpinista do Centro de Passway (trilha aberta no pós-jogo).
  A placa da trilha em Passway é a mesma sempre; a frase não cabe numa linha e ganha a segunda página.
- **Recepcionista da rua em Tidemouth:** o hotel abre no mesmo momento em que o complexo acaba, então "will reopen soon" seria
  falso. Vale a fala de hotel aberto que já existia na recepção: "Our doors are always open to you."
- **Vendedores especiais:** os cinco aparecem sem depender de flag (também nos saves antigos), no balcão deles, com as listas do
  HeartGold. O de Harvestvale é o `0705-harvestvale-loja-especial.patch`.
- **Placa do mirante de Dawnmere (86,31):** tinha só o modelo. Agora mostra o texto do roteiro original
  (`Palm064_RiverLookout`): "River Lookout / Prof. Alex logs the water level here whenever the fog lifts."
- Testes: `qa_frases.py` (novo: texto na ROM, fala antes e depois, luta com os quatro líderes e a passagem aberta para cada
  lado) e `qa_loja.py` (os cinco vendedores vendem o 1º item da lista oficial; save antigo).
- _Por quê:_ o jogador ficava sem rumo depois de algumas insígnias.

## 24/12/2026 — Paredes invisíveis em volta dos prédios, etapa 1 (defeito do diretor: "block invisivel", "parede inv")
- A colisão passa a seguir o contorno do prédio como a câmera do jogo o mostra (`perfis_construcoes.py`, medido por modelo):
  tile à vista fica livre, tile em que o jogador sumiria fica fechado. Paradas sem parede à vista: 519 -> 54.
- Mudaram de lugar, para o jogador não sumir atrás: farol de Breezeport (4,5 tiles a oeste), duas casas de Breezeport e o Center
  de Pillarton (1 tile ao sul), o observador do mirante de Dawnmere (4 tiles a leste); 3 arbustos novos (Route 4, Tradepost).
- Verificadores: `check_predios.py` e `check_saidas.py`. Falta a etapa 2: beiras de morro.
- _Por quê:_ o jogador esbarrava no nada em volta dos prédios.

## 24/12/2026 — Beiras de morro, lote 1: Dawnmere à Route 3 (defeito do diretor: "parede inv + terreno mal acabado")
- Barranco oficial do HeartGold com quinas, laterais e fundo (`mapa_grade.BEIRA_OFICIAL`), ligado em Dawnmere, Route 1,
  Harvestvale, Route 2, Breezeport e Route 3. O ressalto da Route 2 ("so aparece uma linha") virou a mureta oficial com pontas.
- Beiras com parede e sem desenho nesses mapas: 292 -> 0. 240 tiles liberados, nenhum fechado.
- Liga e laboratório não mudam sem o diretor ver antes.
- _Por quê:_ o jogador esbarrava no nada e o morro acabava num risco.

## 24/12/2026 — Ginásio do Nevard: 3 lutas obrigatórias aplicadas (decisão de 23/12, diretor: "colocaria 3 lutas obrigatorias")
- Marc (471) libera a roda 1, Josh (463) a 2 e Tommy (507) a 3. Times e níveis não mudam.
- O Marc sai de (17,8) para (10,38), no corredor da entrada, olhando para o sul com visão 3, como o Josh e o Tommy: no lugar
  antigo ele ficava atrás das três comportas, e a roda 1 nunca abriria. Só o personagem muda; os blocos do mapa saem iguais.
- Roda 1 sem vencê-lo (texto próprio, 492:14): "The lever is locked tight. / Beat Marc on the center path first."
- **Saves antigos:** comporta já aberta continua aberta, e quem já venceu o Nevard não luta com ninguém de novo. Quem salvou
  dentro do ginásio com a roda 1 fechada volta com o Marc ainda no lugar antigo; ao tocar na roda, o mapa recarrega no mesmo
  ponto e ele aparece no corredor.
- Teste: `qa_nevard_ginasio.py` (prova de que não há caminho sem uma das três lutas, derrota e volta, sair e voltar com 0, 1,
  2 e 3 comportas, SAVE e CONTINUE, e os saves antigos com `NEVARD_SAVES_ANTIGOS`).
- _Por quê:_ pedido do diretor; um dos três treinadores podia ser ignorado.

## 24/12/2026 — Beiras de morro, lote 2: Route 4 a Serenia
- Pillarton recebe o mesmo barranco oficial, inteiro; a volta da praça do ginásio, que bloqueava sem nada à vista, agora se anda.
  Cinco pedras soltas (Pillarton e Route 6) viram a rocha oficial; duas árvores fecham o fim do rio da Route 4.
- Tradepost, Route 5 e Serenia são planos e não mudam. `check_predios` acusa também desembarque novo com Surf.
- _Por quê:_ mesma regra do lote 1.

## 24/12/2026 — Guarda da casa de portão da Route 4 (diretor: "pode")
- **Sem a insígnia do Vessel**, quem passa do guarda (`R31R0101`, coluna x = 7, as três linhas) para leste ouve a fala e volta um
  passo, com o seguidor recuando junto, como nas barreiras do HeartGold (Route 32, portão da Liga). Falando com o guarda, a
  mesma fala. **Com a insígnia**, passa livre e o guarda diz "The cargo inspection is over.
  The road to Route 4 is open." (379/0), no lugar da pergunta do HeartGold sobre o ginásio, errada para quem já venceu.
- Fala nova (banco 379, mensagem 8): "Hold on! The road to Route 4 is closed for a cargo inspection. / You should talk to Vessel, the
  Gym Leader, first." Junta a placa leste (581/12) e a fala do portão antigo (581/14).
- Só barra quem anda para leste: quem está na Route 4 sem a insígnia (save antigo, desmaio) atravessa e volta a Ferralia.
- A insígnia é conferida no próprio gatilho; por isso vale também no CONTINUE dentro da casa e em save antigo.
- Gerador: `guarda_route4` no `eventos_gba.py` (0723). Testes: `qa_route4_guarda.py` (novo, também com `--saves`) e
  `qa_route4.py` (atravessa com a insígnia).
- _Por quê:_ a placa e o porteiro da Route 3 já dizem que a estrada está fechada, e dava para pular o ginásio.

## 24/12/2026 — Paredes em volta dos prédios, correção 1 (reprovada pelo testador: o jogador sumia atrás do prédio)
- O tile atrás do prédio só fica livre se pelo menos 36% do boneco inteiro aparece; antes a conta usava só o boné. 438 tiles
  medidos no emulador (`visto_no_emulador.json`). Dos 43 apontados, 42 fecham; Breezeport (52,33) é um poste na calçada e fica.
- Pillarton: a areia ao lado do prédio, (43,7) e (51,7), fica livre. Ferralia: calçada em volta do trem livre, cerca até a mata.
- **Correção 2 (25/12, diretor):** fecham os três lugares em que o jogador ainda sumia: atrás do trem de Ferralia (68-79,31), com a
  cerca de trás descendo até o trem em (68,31), para o último tile livre mostrar o rosto do jogador; atrás do telhado da casa de portão, (78,39); e ao lado do farol de Breezeport, (63,52). O arco
  da entrada e os postes de Ferralia ficam como estão. Save salvo atrás do trem abre na frente do Centro (`0791`).
- _Por quê:_ nem parede invisível, nem jogador escondido.

## 24/12/2026 — Mar com Surf: escurecimento no meio do mar (diretor: "pode")
- Entre Breezeport, Passway e Tidemouth/Route 11 a tela escurece um instante no meio do mar e volta no mesmo lugar: surfando,
  virado para o mesmo lado, com a mesma música. É o recurso do próprio jogo na volta da mochila (`scrcmd_436`,
  `restore_overworld`), sem warp. O caminho continua livre.
- Os gatilhos ficam em três zonas de mar aberto com uma faixa neutra entre elas: ir e voltar em cima da linha não escurece de
  novo. Quem corta de Breezeport a Tidemouth passando ao largo de Passway vê um só; quem chega perto de Passway vê dois.
- Seis células de mar (e a ponta nordeste de Breezeport) têm o cabeçalho de outra região e montavam a lista de prédios errada
  depois de mochila, luta ou CONTINUE. A lista agora sai pela posição; nome do lugar, música e selvagens não mudam.
- `tools/hollowtide_ds/mar.py` (dados, gera o `0792-mar-escurecimento.patch`), `VAR_HT_SEA_REGION`; `check_construcoes.py` simula o
  mar inteiro; `qa_mar.py` joga as travessias.
- _Por quê:_ as três regiões não cabem juntas na memória do jogo, que só lê a lista de prédios quando monta o mapa.
- A costa norte de Passway fica 4 tiles acima do mar e não tem embarque (morros, lote 3); o mar passa ao largo dela.

## 24/12/2026 — Nome na tela "VS" (defeito: "Bugsy" antes da luta com o Nevard)
- O efeito de entrada do HeartGold escreve o nome de um treinador fixo, gravado na tabela do efeito. Agora escreve o nome do
  treinador da luta: líderes, Elite, campeão, Cynthia, Abelf, Vega e Lela. Vale também para quem divide o retrato (Du e Pkas,
  Doge e Cynthia). O retrato continua o oficial.
- Jay, Vessel e Tavinho não têm retrato no HeartGold: a luta começa com o efeito comum, sem nome, como antes.
- `src/ht_vs.c` (`0793-nome-na-tela-vs.patch`). Teste: `qa_vs.py`. `audit_dialogos.py` procura agora todos os líderes, a Elite e
  os chefes do HeartGold: só restam em NPCs escondidos e em mapas sem acesso.
- _Por quê:_ quem luta é gente de Lunia.

## 24/12/2026 — Pessoas nas divisas (defeito: "o velho aparece do nada na troca de rota")
- O jogo só carrega gente e itens do lugar em que o jogador está; quem estava logo depois da linha surgia ou sumia à vista: 49
  casos em 32 divisas. Como no HeartGold, cada um ganhou uma cópia no lugar vizinho (47 cópias), e ao cruzar o boneco é o
  mesmo: não pisca nem dobra. A regra: entra quem está no alcance da câmera (9 tiles para os lados, 10 acima, 7 abaixo).
- Nenhuma pessoa, fala ou item novo. A cópia segue a flag do original, some com ele, não luta à distância e, onde se chega a
  ela sem cruzar, dá a mesma fala, item ou luta (no HeartGold original, falar com uma cópia trava o jogo).
- Leon na Storm Trail já tinha uma cópia posta à mão no alto da trilha (17/12), mas como outra pessoa: ele piscava na linha.
  Passa a ser cópia de verdade, no mesmo lugar e com a mesma fala.
- `divisas.py --gera` escreve `0794-pessoas-nas-divisas.patch` (cópias e `src/ht_divisas.c`); rodar de novo sempre que alguém de
  fora mudar de lugar. Testes: `divisas.py` (cálculo, todas as divisas) e `qa_npcs_divisa.py` (no jogo, com SAVE e CONTINUE).
- _Por quê:_ a troca de lugar não pode se notar.

## 24/12/2026 — Beiras de morro, lote 3: Route 7 a Route 12
- Horizon, Tidemouth, Route 8 e Route 11 recebem o barranco oficial; o morro da Route 7, que saía plano, volta a ter altura e
  escada, como no desenho original. Voltara, Route 9, Route 10 e Route 12 são planos e não mudam. Pillarton: barranco com a borda
  de terra (`wall01_d`), porque o alto é de areia.
- Costa norte de Passway: a terra fica 4 níveis acima do mar; o jogador embarcava, sumia atrás da beirada e não desembarcava.
  O embarque fecha e o pé do barranco ganha a margem oficial, na altura da água. Quem salvou surfando ali sai (testado).
- Voltara: o vão entre o trem e a estação (25-27,7) fecha; só levava ao pátio vazio e à placa repetida da porta trancada.
- _Por quê:_ mesma regra do lote 1; jogador não some atrás de barranco nem de prédio.

## 25/12/2026 — Montanha: relevo, casa de portão nas duas pontas e boca de caverna (aprovados em 23/12)
- **Relevo:** Passway, Storm Trail, Storm Ridge e Storm Summit passam às beiras oficiais dos outros mapas. As fileiras que
  bloqueavam sem pedra à vista viram chão. A subida longa da crista vira a escada baixa de pedra das outras (antes eram quatro
  riscos de pedra soltos na grama, item T2 da varredura); a linha de 22/12 "continua rampa a subida longa de Storm Ridge" deixa
  de valer. A escada continua a única passagem, com a Cynthia embaixo dela.
- **Lugar:** trilha, crista e cume sobem 7 linhas no desenho (trilha 327-376, crista 281-326, cume 259-280).
  _Por quê:_ a casa de portão precisa de mata entre a trilha e a Route 6, de onde se via a trilha. Sete é o número que deixa a
  porta e a placa da cabana na mesma célula do tile da frente e não encosta o cume no mar de Breezeport.
- **Cabeçalhos:** a trilha inteira fica com `MAP_R28` (as 18 linhas de cima eram do `MAP_T31`), e as 7 últimas linhas da crista
  também. Nome, música e tempo são os mesmos. O mato do alto da trilha passa a usar os selvagens da própria trilha.
- **Casa de portão:** `gate_a` no alto da escada da Passway e no pé da trilha, com o portão do Lake of Rage por dentro
  (`R43R0101`). A trava da história continua no gatilho da escada da Passway, antes da porta.
  Na trilha o prédio fica a 6,5 tiles da porta norte, como na Route 35: quem sai aparece por cima do telhado (78%).
- **Boca de caverna:** a peça `cavehole` das Routes 31 e 42, com o código de colisão dela (0x6E) e o mesmo warp, no lugar da
  fachada do Underground de Kanto. Ela tem quase 2 tiles de altura e o paredão só 1: atrás sobe um morrinho de pedra, como o
  segundo nível das grutas do HeartGold.
- **Fundo do cume:** as três linhas vazias atrás do paredão do topo viram mata.
- **Conferência:** `check_saidas` fica com 0 falhas (eram 4, as setas da Passway e da trilha).

## 25/12/2026 — Montanha: saves antigos, porteiro e vista do mar (depois do lote 4)
- **Saves antigos:** save feito antes desta versão na trilha, na crista ou no cume abre no pé da trilha (122, 372), ao lado da casa
  de portão. Debaixo da casa de portão nova, na Passway, abre na frente dela (239, 210). Quem salvou na cabana da Joy ou na caverna
  abre lá dentro e sai pela porta nova. Fora da montanha nada muda.
- **Versão dos mapas no save** (`VAR_HT_SAVE_VERSION`): um número que o jogo novo e o primeiro CONTINUE gravam. Quando outro mapa
  mudar de lugar, soma-se 1 e entra uma linha na tabela de `src/ht_ferralia.c` (`0791`). A regra de Ferralia não muda.
- **Porteiro da casa de portão** (`R43R0101`): falava do Lake of Rage. Agora, com a tempestade: "The summit trail is open, but the
  storm hasn't let up. / There's a cabin on the ridge. Rest there if you need to."; depois do epílogo: "The sky over the summit is
  clear again. Enjoy the climb!" O nome do lugar na tela de SAVE era Route 43 e passa a Storm Mountain.
- **Mar em frente à Passway:** a casa de portão se vê da água três tiles antes do escurecimento, e faltava. A zona da Passway sobe até
  z 188 só na frente dela (x 228 a 252) e a de Tidemouth recua ali para z 183. `check_construcoes.py` calcula a vista pelos vértices
  do prédio, não mais pela caixa, que punha o cume do telhado no fundo da casa.
- **Operador da estação de Tradepost:** de (14,9), atrás do Center, para (16,9), à vista e fora do caminho da porta.
- Testes: `qa_montanha_saves.py` (saves gravados na ROM de antes; `MONTANHA_SAVES_ANTIGOS`), `qa_porteiro_storm.py`, `qa_mar.py`
  (Passway só se vê da água; sem embarque na costa norte) e `qa_tradepost.py`.
- _Por quê:_ o mapa mudou de lugar e 680 dos 2788 tiles antigos da montanha ficaram bloqueados.

## 25/12/2026 — Nome do lugar dentro dos prédios
- **32 interiores mostravam outro lugar na tela de SAVE** (o Center da Passway dizia Lavender Town; o ginásio de Pillarton, Tradepost).
  Cada um leva agora o nome do lugar onde o prédio fica (`headers.json`, um `_por_que` por linha); andar de cima leva o do prédio.
- **Casas de portão levam o nome da rota**, como no HGSS: Route 3, Route 4 e Route 9 (a da montanha já era Storm Mountain).
- **Casas com a porta na célula do vizinho** (uma em Pillarton, duas na Passway, uma em Horizon) levam o nome da cidade delas. Do lado
  de fora, na porta, o nome continua sendo o da célula (Route 5, 8 e 7), como já estava.
- **Quem lê o nome** é só `MapHeader_GetMapSec`: placa de divisa, SAVE, "encontrado em", telefone, amizade e falas do seguidor. Voar,
  encontros e mapa usam o número do mapa. Os 32 são prédios (o jogo nunca mostra a placa dentro) sem selvagens. O seguidor perde
  ali as falas presas às casas do HGSS e fica com as gerais. Pokémon já encontrado guarda o nome antigo.
- **Breezeport, duas pessoas com id 5:** vem de Olivine e não dá defeito (chegada, divisas, fala, SAVE e CONTINUE). Fica.
- Teste: `check_nomes.py` acusa nome do HGSS ou de outro lugar em todo mapa alcançável (133), na regressão.
- _Por quê:_ os interiores são mapas do HGSS reaproveitados, e cada um trazia o nome da cidade original.

## 28/12/2026 — Pedras do mar atrás da casa de portão da Passway
- Ao norte da casa de portão, quem surfava sumia atrás do telhado, em (238-241,197-199). Pedras do mar oficiais (`sea_rock`,
  Routes 40 e 41), coladas na costa, fecham esses tiles (26 ao todo; `mapa_grade.PEDRAS_DO_MAR`). A casa não muda de lugar.
- A textura entra nos conjuntos de chão 4 e 12, para quem vem de Tidemouth ver as pedras antes do escurecimento.
- Casa de portão leste (28/12): a mata em volta dela, (258-265,216-219), e a da ponta oeste, (214-221,216-219), descem para a altura
  da mata vizinha (`MATA_BAIXA`); atrás do telhado, (258-262,215), entram quatro pedras do mar.
- Save salvo entre as pedras abre em terra, na frente da porta (`0791`, versão 2).
- _Por quê:_ todo tile em que se surfa mostra pelo menos 35% do jogador, contando a montaria.

## 28/12/2026 — Quinas de prédio que bloqueavam sem nada à vista
- Reabrem 8 tiles: terminal de Tidemouth (29,30), (37,30), (29,36) e (37,36); torre de Harvestvale (32,9); galpão da
  Route 4 (3,15) e (10,15); galpão de Ferralia (71,42).
- Ficam fechados a fileira da porta (a parede está nela, como no HeartGold) e o poste ao lado das lojas (peça à vista).
- _Por quê:_ nem parede invisível, nem jogador escondido.

## 28/12/2026 — Pé dos arcos da Liga e fresta na mata da Passway
- **Liga:** 5 arbustos oficiais ao pé dos arcos, (15,13), (21,13), (22,19), (23,21) e (29,21), onde o jogador esbarrava sem ver nada.
  Não abrem: atrás deles ficam os jardins sem acesso (22/12). O alcance do jogador é o mesmo.
- **Passway:** a árvore de 2x2 não atravessa mais o degrau da mata rebaixada em x = 222 (`mapa_grade.QUEBRA_DE_MATA`); some a
  fresta de grama nua ao lado do Center.

## 28/12/2026 — Mata do cume sobre o mar e a segunda fresta da Passway (diretor: "sim para tudo")
- **Cume:** a mata do norte avança sobre o mar de Breezeport até onde a câmera alcança lá de cima (z 244 a 255, `MATA_DO_CUME`),
  na altura da água e com a beira em degraus. _Por quê:_ do alto se via o mar; e quem surfava ali sumia atrás do morro.
- **Saves:** quem salvou surfando nesse trecho abre a pé na praia sul de Breezeport, mundo (118,226) (`HT_SAVE_VERSION` 3).
- **Passway:** a regra de `QUEBRA_DE_MATA` vale também em x = 214, z 220-234.

## 28/12/2026 — Retrato da Cynthia na tela "VS"
- Na luta da Cynthia (e só nela) entra o retrato oficial dela no Platinum: `graphic/field_encounteffect.narc`, arquivos 103 a 106.
  O formato é o mesmo da tela do HeartGold; nada foi recortado, retocado nem recolorido. Fundo, faixa, tempos e som são os do campeão.
- O Doge fica com o retrato do campeão, como estava. A escolha é pelo treinador da luta (`HT_VsCampeao`, `0795`).
- O gráfico não entra no repositório: o build copia da ROM do Platinum (`retrato_vs.py`, `retrato_vs.json`). Sem ela, usa o retrato
  de antes e avisa.
- _Por quê:_ pedido do diretor; o nome já era o dela, mas o rosto era o do Lance.

## 28/12/2026 — Prainha da Passway (diretor: "sim para tudo")
- **Lugar:** ponta oeste da costa, atrás do Center, longe da casa de portão: areia em mundo x 214-220, z 213-217, três lances da escada
  de pedra oficial (um por nível, como em Storm Ridge), barranco oficial e a margem com espuma das outras praias. O caminho sai da rua
  do Center (224-225,206-212). Tabela `PRAINHA` do `gba2grade.py`; a mata ao sul desce (z 216-223) para não a esconder.
- **Embarque:** é o único ponto da vila em que se entra na água e se sai dela. O resto da costa continua fechado.
- **Travas:** não contorna nenhuma. O Surf vem da Nami, em Tidemouth, e até lá o caminho por terra já passou por aqui; a prainha fica no
  nível da rua, e a trilha da montanha continua atrás do gatilho da escada (17-18,8), do outro lado do paredão.
- **Mar:** as zonas do escurecimento não mudam: a prainha já cai na região 2, a da Passway.
- **Saves:** quem salvou surfando onde agora há terra abre na areia, (219,214).
- **Beira de arbustos (testador, 28/12):** na prainha, ao lado dela e na mata do cume, as duas primeiras linhas de mata são arbustos
  de 1 tile e a árvore grande começa atrás (`BEIRA_DE_ARBUSTO` do `mapa_grade.py`). _Por quê:_ a árvore encostada na beira deixava só o
  boné à vista. Em (217,205), a quina do paredão ocupa o tile (29/12: a pedra do mar ficava escondida); os saves dali já caem na regra da prainha.
- _Por quê:_ de Surf se via a vila e não se chegava a ela.

## 28/12/2026 — Teatro dos Ecos: o desafio das três sombras (ginásio do Jay)
- O cartaz dá a ordem do elenco; cada mesa de luz acende uma figura: direita, esquerda, meio. Errou: a fala da sombra tocada, tudo
  apaga e dá para tentar na hora. A mesa da direita não tem erro possível (é a primeira), então a fala de erro dela não entrou.
- Na terceira a cortina abre e a luta começa. **Perdeu:** a cortina continua aberta e o Jay espera no palco; é só falar com ele do
  vão entre as mesas, ou da frente de qualquer mesa, sem refazer as mesas. **Venceu:** ele desce para a plateia, ao lado do jogador, e fica lá.
- Atrás das mesas (fileira 9) não se entra mais: só o boné aparecia. Os vãos continuam livres.
- O progresso fica no save: sair, voltar, salvar e CONTINUE não apagam as luzes.
- Linh agora aparece (uma marca do HeartGold a escondia desde o começo do jogo). Ela e a Yumi só lutam se o jogador falar.
- As falas antes da luta (Jay, Linh, Yumi) esperam o botão: a última página sumia sem dar tempo de ler.
- As falas da Linh e da Yumi vencidas estavam em português: agora "What a rhythm!" e "The show is over!".
- Save antigo gravado dentro do ginásio abre na entrada do teatro (`0791`, versão 4; a 3 é do lote dos mapas).
- `FLAG_HT_THEATRE_1` passa para a flag 1335: a 394 troca a fala do vendedor das lojas especiais.
- _Por quê:_ pedido do diretor, no lugar do LEFT/RIGHT/LEFT dos holofotes.

## 29/12/2026 — Barranco oficial na ilha da Liga (diretor: "sim")
- **O que muda:** as paredes da ilha usam a peça de barranco do HeartGold, a mesma das rotas, inclusive ao lado das escadas e nas
  paredes que descem ao sul da saída do túnel (`BARRANCO_LIGA` do `mapa_grade.py`). Só o desenho: colisão, alturas e saves iguais.
- **Fora de `BEIRA_OFICIAL`:** aquela lista também mexe em tiles, e os patamares da Liga param o gerador.
- **Casa do túnel:** ao lado dela a parede recua uma coluna até o fim, só no desenho (`RECUO_DO_BARRANCO`), para não
  tapar a porta; ao pé dela, pedra baixa e arbustos (`PE_DO_PAREDAO`).
- **Ponta oeste, (57-58,320):** a parede alta ganhou a peça de quina; antes acabava em espinhos.
## 29/12/2026 — Auditório de Aço: o desafio das faixas (ginásio do Vessel)
- Cada console abre o menu VERSE / CHORUS / SOLO / QUIT; a faixa escolhida estica as passarelas da cor dela. Errou: escolhe outra ali mesmo.
- Entrar em Ferralia (a pé, de Voar ou saindo do Centro) volta o ginásio para VERSE. Salvar dentro guarda a faixa.
- O Vessel espera no palco em (6,16) e luta-se cara a cara. **Perdeu:** ele passa a esperar na plateia, ao lado da porta, e ninguém
  refaz as passarelas. **Venceu no palco:** depois da insígnia e da TM91, a tela escurece e os dois descem para a plateia.
- O guia diz a regra (a sala não tem placa). A última fala do Vessel antes da luta espera o botão: sumia sem dar tempo de ler.
- Save antigo gravado dentro do ginásio abre na entrada, em (6,24) (`0791`, versão 5).
- Flags novas: 1337 (CHORUS), 1339 (SOLO) e 1341 (Vessel na plateia).
- _Por quê:_ pedido do diretor; o ginásio de Goldenrod não tinha desafio.
## 29/12/2026 — Varredura de terreno, parte 2A (correções no gerador)
- **Fim do mundo na água:** o mar de Tidemouth (leste) e o do extremo oeste acabam em mata na própria coluna da borda; os rios da Route 4
  e de Tradepost, numa fileira de pedras grandes do mar. Eram tiles já bloqueados: não muda onde se surfa.
- **Costa norte da Route 11:** a mata desceu dos dois patamares para a beira da água, em arbustos, com o barranco atrás. Fechou a falha por
  onde se subia do mar ao patamar vazio acima do túnel. O desembarque em (217,144) continua.
- **Horizon:** entre o tijolo e a areia há 2 tiles de grama, um em cada célula (a franja do caminho sai com a textura do próprio lado).
- **Fechados:** o nicho atrás do Center de Tradepost e os dois tiles encostados na casa do túnel da Route 9. **Abertos:** as pontas de cerca
  que sobravam a leste da estação de Voltara.
- Save antigo num tile que fechou abre ao lado (`0791`, versão 6). Regras em `ACERTOS` (`gba2grade.py`), `PEDRAS_DO_MAR` e `BEIRA_DE_ARBUSTO`.
- **Retoques:** o rio da Route 12 tem 3 tiles nas curvas dos dois lados da ponte (afinava para 1). As pontas de água de 1 tile da Route 5
  viraram grama e as da Route 10, areia; saiu o toco de caminho de Serenia. O tile atrás do arco da estação de Voltara fechou.
  Barranco da Route 2 com a ponta tampada (`BARRANCO_TAMPA`); costa oeste da Route 11 sem a risca solta de espuma (`SEM_MARGEM`).
- `check_predios.py`: aceita tile sem saída se a linha da versão atual do `0791` leva o save a chão alcançável, com mapa e destino conferidos.
- _Por quê:_ a água seguia na tela e parava sozinha, e a mata alta escondia o jogador.

## 29/12/2026 — Interiores: pessoas, estátuas, avisos e o elevador da loja
- **Estação do lago (Horizon):** as cinco estátuas oficiais voltaram a (18,3), (44,3), (44,10), (18,28) e (44,28), sem alarme, luta nem
  fala. _Por quê:_ os tiles já eram bloqueados e a sombra já estava no chão. A flag 284 continua ligada para o resto do jogo.
- **Pessoas:** a moça de Tradepost sai de cima da mesa para a cadeira (8,5); a viajante da estação de Ferralia sai da coluna para (11,15);
  as sentadas da casa da anciã (Passway) e da casa 4 de Horizon ficam viradas para a mesa.
- **Saídas sem destino:** aviso curto na escada da estação do lago (10,29) e na da casa 2 de Voltara (8,3), ao pisar no tapete, com um
  passo de volta; e no elevador do Star Pavilion (3,2), andando contra a porta ou com A.
- **Elevador da loja de Ferralia (diretor: "pode sim"):** sai o "B1F", que levava ao depósito de Goldenrod. Fica 6F a 1F e EXIT. Quem
  salvou no depósito sai pelo próprio elevador para a loja; é o único elevador que o jogador alcança em Lunia.
- **2º andar dos Centros:** nada mudou. A apresentação da primeira visita repete a explicação enquanto se responde "sim", como no
  HeartGold; com "não" ou B ela acaba e a escada desce.

## 30/12/2026 — Retoques: entrada norte de Horizon e estação do lago (diretor: "pode sim, as duas")
- **Entrada norte de Horizon:** a areia da rota segue sem interrupção até a porta do Star Pavilion, no lugar da grama de (236-237,287-288)
  e do tijolo dali até a rua da porta (linha 296). As duas subidas continuam de tijolo até a avenida; na emenda (linha 297) vai o meio-fio
  oficial de Celadon (`tama_br`). _Por quê:_ no HeartGold o tijolo nunca encosta na areia; acaba em grama ou nesse meio-fio. Colisão igual.
  Regras em `CAMINHO_DE_AREIA` e `MEIO_FIO` (`mapa_grade.py`). Os dois pontos do sul, de 29/12, ficam com os 2 tiles de grama.
- **Estação do lago:** saiu a argola amarela do chão em (16,28), o teleporte do esconderijo Rocket (modelo `warp01`), que nada em Lunia
  explica. O tile já era livre. Regra no `land.json` (bloco 498, só desta sala).

## 01/01/2027 — Auditório de Aço comprido (diretor: "acho que é na vertical mesmo; você já entra no ginásio estando apertado")
- **Sala de 13 x 23 casas** (era 13 x 10), na mesma largura, com as mesmas peças e cores. A porta continua em (6,25). A opção larga (17 x 13) foi
  deixada de lado.
- **Entrada:** cinco fileiras livres entre o tapete e o primeiro obstáculo (havia uma). Guia em (9,23), ao lado do caminho; treinadores e
  caixas de som nas laterais; estátuas na beira do fosso. _Por quê:_ nos ginásios do HeartGold são de três a sete.
- **Ilhas em degraus**, no mesmo nível do chão: a esquerda perto da plateia, a do meio adiante, a direita junto do palco. Três fileiras
  livres na frente de cada console. Passarelas de 2 casas de largura.
- **O desafio é o mesmo:** três faixas, três consoles, uma solução mínima de três trocas, sem ficar preso, e as mesmas 2 vagas de troca de bloco.
- **Vessel** espera no palco em (6,4). Depois da primeira luta fica na plateia, em (3,23); quem vence no palco desce para (4,23). Substitui
  as posições de 29/12.
- **Save antigo** gravado dentro do ginásio, em qualquer lugar e faixa, abre em (6,24) com a VERSE (`0791`, versão 7, no lugar da linha da 5).

## 01/01/2027 — Mapa de Lunia na tela de Voar (diretor: opção B)
- A tela de Voar (e o mapa do Pokégear) mostra Lunia com 2 casas do desenho por célula na horizontal, no lugar de Johto. Só peças da
  própria tela do HeartGold, rearranjadas. Gerador `tools/hollowtide_ds/mapa_voo.py`, dados em `patches/content/mapa_voo.json`.
- Pillarton e Passway não têm destino de Voar: aparecem no verde que o HeartGold dá a lugares sem voo (parques e ruínas), sem cinza.
- Estradas: onde a passagem é por portão ou túnel entre pontos distantes, a estrada termina onde o mapa dela termina, sem traço
  inventado (Route 9 para Passway; Route 3 e Route 4 para Ferralia). A Route 11 liga Breezeport direto, pelo mar (Surf).
- Blocos de cidade como no HeartGold: o vermelho enche as casas da cidade, a borda de 2 px dá a volta inteira e a estrada para nela;
  a Poké Ball de cidade visitada soma-se ao bloco, como no oficial. Passway encosta em Tidemouth e leva a mesma borda entre as duas.
- A enseada da Liga abre para a borda oeste do quadro.
- Estradas paralelas não se encostam: Horizon virou um bloco 3x2 (cobre as casas 14 a 16), e as saídas leste e sul têm grama
  entre si. Exceção: Route 12 sobre Route 4, a sudoeste de Tradepost, fica colada, porque as duas linhas são onde o jogador anda
  (afastar poria o rosto dele na grama ou pareceria ligação).
- Na tela de Área da Pokédex o destaque vem sempre da tabela (o HeartGold fixava formas por header; a Route 9 saía vertical).
- Terreno limpo (revisão pedida pelo testador): grama de um tom, mar só com peças que se encaixam como no desenho oficial, serras como
  montanha sobre a grama. Casas montadas (montanha sobre grama, blocos verdes, contorno sobre o terreno) usam só pedaços oficiais.
  `qa_emendas.py` mede as bordas contra o desenho de Johto.
- Nomes e descrições são os das placas do jogo. Route 1, Route 2 e Storm Mountain não têm lema em placa e ficam sem descrição.

## 01/01/2027 — Tela de ÁREA da Pokédex em Lunia (diretor: "pode")
- Fundo de Lunia com o traçado do mapa de Voar e só peças da própria tela; um rótulo só (LUNIA), sem troca de região, também com a Dex
  nacional. Áreas geradas dos encontros do jogo (capim, surf, pedra e varas, por período); "Area Unknown" só para quem não aparece na
  natureza. Gerador `tools/hollowtide_ds/mapa_dex.py`, teste `qa_mapa_dex.py`.

## 02/01/2027 — Selvagens iguais a qualquer hora: sem Pokémon vazio na pesca da noite
- **O defeito:** à noite (20h às 4h) o HeartGold troca a vaga 1 da Super Rod (40%) e a vaga 3 da Good Rod (4%) pelo "peixe da noite"
  da tabela, que em Lunia é vazio: abria uma luta contra um Pokémon sem nome nem desenho. A Old Rod não muda.
- **As outras trocas tinham o mesmo furo**, sem caminho conhecido até elas em Lunia: a música de Hoenn ou de Sinnoh no rádio (capim,
  vagas 2 a 5; o cartão do rádio só é dado na torre de Goldenrod, fora de alcance) e os enxames (capim, surf e as três varas; nenhum
  script do jogo os liga).
- **Correção:** as cinco trocas saem do código do jogo (`0797-selvagens-sem-troca.patch`, 10 bytes no overlay 2). Valem só as vagas
  normais, iguais às do GBA a qualquer hora. Espécies, níveis e taxas não mudam.
- _Por quê:_ preencher o campo não serve: ele é um só para as duas varas, e as vagas trocadas têm espécies diferentes em cinco dos seis
  lugares com pesca; no capim, uma espécie do rádio cobre duas vagas.
- **Testes:** `qa_encontros.py` reprova qualquer vaga que possa dar vazio (tabelas e código) e roda com hora fixa: 13h e, com `--noite`,
  21h, com a pesca das duas varas em três mapas. Hora fixa também em sete testes que usavam o relógio da máquina.
- **Estação de Voltara:** o defeito era do teste (a luta com o recruta do saguão começava depois da espera, e o time das provas,
  preso num golpe pela Choice Band, perdia). O jogo não mudou.

## 02/01/2027 — Rosto do jogador no mapa (retoque aprovado pelo diretor)
- No Voar, no Pokégear e na área da Pokédex, o rosto cai sempre na casa desenhada mais próxima do lugar onde o jogador está, com o nome
  desse lugar. _Por quê:_ nas beiras de Horizon, Breezeport e Voltara ele caía na grama ou na rota ao lado. O desenho não mudou.
- As falas da avaliação da Pokédex dizem "Lunia Pokédex".

## 02/01/2027 — Capa da Pokédex e rostos do Trainer Card (diretor: "Pode sim")
- A capa regional da Pokédex diz "LUNIA POKéDEX" (`capa.py`): letras recortadas das imagens "JOHTO" e "NATIONAL" da própria ROM; o U,
  que essa fonte não tem, é montado com as hastes do H e a curva do O. "NATIONAL POKéDEX" não muda. Essa imagem só existe na capa.
- As oito casas do cartão mostram os líderes de Lunia na ordem das insígnias, que é a do jogo (`cartao.json`, `cartao.py`): Nevard=Bugsy,
  Jay=Fantina, Vessel=Byron, Tchum=Brock, Jade=Sabrina, Chelsia=Whitney, Hoc=Lt. Surge, Nami=Misty. Insígnias, verso e parte de Kanto
  não mudam. Nenhum gráfico no repositório: tudo sai das ROMs no build.
- Rostos do HeartGold: sem retoque, com a paleta deles. Fantina e Byron: ROM do Platinum, mesmo tamanho e moldura, sem redesenho; o fundo e
  a moldura são os do cartão do HeartGold, o contorno fica preto, pele e branco quase iguais viram os tons do cartão, e cabelo, olhos e
  roupa mantêm as cores do Platinum (dois bancos livres da paleta). Sem a ROM do Platinum o build avisa e põe Morty (Jay) e Jasmine
  (Vessel), escolha provisória da implementação.
- **Teste:** `qa_capa_cartao.py` (ROM `visual`): as duas capas e o cartão com 0, 1, 4 e 8 insígnias, virar e fechar.
