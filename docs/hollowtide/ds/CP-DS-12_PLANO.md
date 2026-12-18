# CP-DS-12 — Plano do Cap. 12 no DS (17/12/2026)

Fontes: `AUDITORIA_GBA_2026-11-18.md` seções 29, 30 e 33; `data/maps/PalmStorm*`, `PalmMarineEpilogue`; Passway em
`CP-DS-03B_PLANO_SETORES.md`. Só planejamento: nada foi gerado, compilado ou testado.

## 1. Mapas do GBA (23ap)
| Mapa | Tamanho / tileset | Ligações e eventos |
|---|---|---|
| `PalmStormTrail` | 40×50, General + Lavaridge, tempestade | sul: Passway (trilha x = Passway x + 2); norte: Ridge (0). Steven+Metagross (22,38), Leon+Charizard (10,18), 7 gatilhos, 3 itens; selvagens Nv. 70–76 |
| `PalmStormRidge` | 36×46, idem | sul: Trail; norte: Summit (+6). Porta da cabana (13,37), Cynthia (18,13) e gatilhos (17–18,14), 2 itens, placa; selvagens Nv. 74–80 |
| `PalmStormCabin` | 10×8 (`LAYOUT_HOUSE3`) | Joy (cura) e Chansey; saída para (13,37) da Ridge |
| `PalmStormSummit` | 24×22, idem | sul: Ridge (−6). Tavinho (11,6), Doge (12,15), gatilhos (11–12,9) e do vento (7,14); boca da caverna (7,13) |
| `PalmStormHollow` | 30×32 (caverna do Steven, Meteor Falls) | 1 entrada; montanhista, 3 itens; selvagens Nv. 80–86 (seção 33) |
| `PalmMarineEpilogue` | 27×30 (Marine Cave End) | cena do Kyogre; entra e sai por `warpsilent` do cume |

As três externas são desenhadas planas (elevação 3) com paredões e escadas `0x0AF` (já em `ESCADAS`): trilha 3
paredões, crista 3, cume 1. Metatiles sem entrada no gerador: `0x088` e `0x00B` (Lavaridge).

## 2. Lugar no desenho e headers (livres, conferidos em `land.json`, patches e `hgss_maps.json`)
- **Acima da Passway não há lugar:** Tidemouth ocupa (224–287, 136–183) e sobram 20 linhas; a trilha tem 50. A ligação
  vira warp, como Passway → Route 9. O único bloco livre com uma célula por mapa é o das células (3–4, 8–11), colunas
  96–159 e linhas 256–383, só enchimento (árvores e o mar ao sul de Breezeport, até a linha 267).
- **Origens propostas** (desenho; `MAPS` = origem − `MARGIN` (62,21)): cume (110,266) → `("PalmStormSummit", 48, 245)`;
  crista (104,288) → `(42, 267)`; trilha (104,334) → `(42, 313)`. Cume só na linha de células 8; crista na 9 e em 14
  linhas da 10; trilha em 18 linhas da 10 e na 11 (acaba em 383, sem tocar Pillarton/Route 6 na linha 12).
- **Headers (área 10, a do Mt. Silver, lista de construções 9, a mesma da Liga):** cume e crista = `MAP_T31` (90, Mt.
  Silver por fora); trilha = `MAP_R28` (32, Route 28). Nenhum dos dois é usado em Lunia; as células originais (25–27,8)
  ficam sem acesso, como o Plateau. Duas tabelas de selvagens, como no GBA (trilha e crista). A linha 10 fica com a
  crista (`headers_celula` "3,10"/"4,10" → 90): a cabana e a Protein estão nela; o Revive (14,3) da trilha vai para a
  zona da crista, e as 18 linhas de cima da trilha ficam com os selvagens da crista.
- Doadores: blocos 123–124 (Route 28) e 125 (Mt. Silver), mais 115–122 da área 10 (grama, árvores, flores).
  Lista 9: entram a casa de Kanto (0x29) e a porta (0x18) para a cabana, e o bloco de rocha das pedras soltas.
  `check_construcoes.py`: `32: 9`, `90: 9`.
- Nome do lugar: `MAPSEC_MT_SILVER` → "Storm Mountain"; o header 32 passa a esse mapsec (`headers.json`).
- **Interiores:** cabana = `R26R0101` (296, casa pequena da matriz 66, sem uso; o `R28R0101` não serve: a flag dele é
  a `FLAG_HT_TRADEPOST_DONE`); caverna = `D41R0104` ou `D41R0105` (Mt. Silver, 32×32, uma entrada, com selvagens;
  escolher pela captura), mapsec trocado para o do Mt. Silver; epílogo = `D52R0103` (câmara da Embedded Tower, onde o
  HGSS mostra o Kyogre; há `SPRITE_FOLLOWER_MON_STATIC_KYOGRE`). Nenhum deles aparece nos patches.

## 3. O que muda na Passway (só gerador e eventos; o resto do mapa fica igual)
- `SETAS` ganha `^`/`v`: setas em (16–19,0) da Passway e (18–21,49) da trilha, ida e volta sem tela de portão.
- Gatilho (17,9): sai o "sempre fechada"; passa com `FLAG_HT_POSTGAME_DATA` (110), como `Palm181_StairGate`.
- Diff esperado em `lunia_cap1.txt`: a linha 204 da Passway (as setas) e as células (3–4, 8–11); o resto idêntico.

## 4. Riscos
- **Mar e Surf:** o mar de enchimento (linhas 256–265) encosta no topo do cume, que é aberto no GBA; com Surf o jogador
  sairia para Breezeport. O enchimento dessas células vira árvores/rocha no gerador.
- **Alturas:** 7 paredões em sequência (trilha 1–4, crista 4–7, cume 8) e `ROCHA_ALTA` 9 batem no limite do desenho
  (um dígito, 0–9). `ALTURA_BASE` da crista e do cume casa com o topo do mapa de baixo; se passar de 9,
  `NIVEL_FIXO`/rampas de um nível.
- **Chuva/trovão:** conferir no emulador se o HGSS desenha chuva e trovão no campo 3D e se o clima passa para as lutas
  (como no Emerald). O sol depois do epílogo (`VAR_HT_EPILOGUE` ≥ 2) não tem comando de script no HGSS: precisa de um
  gancho no hg-engine (`Fsys_GetWeather…`).
- **Caverna:** a boca (7,13) fica na face de pedra do cume; procurar modelo de entrada de caverna da lista 9; senão
  `kn_chika`, como na Route 11. Vento fecha até `FLAG_HT_SUMMIT_DONE`.
- **Linha 10 dividida:** selvagens da crista no alto da trilha; eventos mudam de zona. Bonecos: Metagross e Charizard
  só têm sprite de seguidor (sem parado, como o Skitty); Cynthia e Leon não existem no HGSS.

## 5. Etapas (uma entrega e uma regressão por etapa)
1. **Mapas:** `MAPS`, `TERRACOS`, `ALTURA_BASE`, `CONSTRUCOES` (cabana, boca), `land.json`, setas; QA: diff,
   `check_construcoes`, `check_colisao --antes` (só células novas e setas), `qa_visual` (TAM: trilha 40×50, crista
   36×46, cume 24×22) e `qa_storm.py` (setas, escadas, divisas trilha↔crista↔cume, porta da cabana, boca).
2. **Eventos do programador:** flags (Steven, Leon, Cynthia, cume, Doge escondido, Mega Ring, 3 itens da caverna,
   `VAR_HT_EPILOGUE`), cenas do Steven e do Leon, Joy e Chansey, Cynthia (SIM recua; NÃO duas vezes → luta; depois a
   Joy cura e ela sai), Tavinho (Primal Kyogre, Medalhão, Doge), epílogo e volta, tela final, Mega Ring, caverna e
   montanhista, 5 itens, placa, selvagens (`map_bindings`), músicas; variante pós-jogo da hóspede da pousada (seção 30).
3. **Teste:** `qa_storm2.py` (crista, Joy, Cynthia, cume, epílogo) e `qa_storm_caverna.py`; regressão completa.

## 6. Perguntas ao diretor
1. Passway → trilha: seta direta (tela escura) ou casa de portão, como na Route 9?
2. Música da montanha, da caverna e do epílogo (o GBA usa Route 120, Cave of Origin, Abnormal Weather).
3. Bonecos de Cynthia e Leon, e se Metagross/Charizard entram com sprite de seguidor ou ficam de fora.
4. Temas da Cynthia: os MIDIs do GBA viram música do DS ou fica uma música do HGSS?

## 7. Estado (18/12) — Cap. 12 pronto
- **Etapa 1 (mapas):** trilha, crista, cume, cabana, caverna do Steven e câmara do epílogo (Marine Cave); passagem
  direta Passway→trilha com a tela escurecendo, aberta por `FLAG_HT_POSTGAME_DATA`; copas no degrau corrigidas no
  gerador. Testes `qa_storm` e `qa_storm_mapas`.
- **Etapa 2 (eventos):** Steven e Leon só em cena, como no GBA; Joy e Chansey na cabana; Cynthia (SIM recua, NÃO duas
  vezes → luta → Joy cura → ela sai); Tavinho, Primal Kyogre, Medalhão, Doge com o Mega Ring
  (`FLAG_MEGA_EVOLUTION_ENABLED`), epílogo na Marine Cave, volta ao cume e tela final; hóspede da pousada no pós-jogo;
  itens, placa, montanhista e selvagens. Flags livres de mapas sem acesso (prova em `flags.py`). Testes `qa_storm2` e
  `qa_storm3`.
- **Músicas (18/12):** temas da Cynthia (encontro e luta) tirados da ROM do Platinum do diretor durante o build, sem
  guardar nada do Platinum no repositório (sem a ROM, voltam as provisórias); Route 120, Cave of Origin e Abnormal
  Weather convertidas dos MIDIs do GBA. Teste `qa_musica`.
- **Regressão 72:** 50/50.
- **Pendente:** sol depois do epílogo (gancho no hg-engine). Perguntas ao diretor sem resposta (manter como está): mar
  de Tidemouth no alto da escada da Passway; frase final antes da tela escurecer; Doge chegando por trás e cobrindo o
  Pokémon seguidor; qualidade reduzida de alguns instrumentos; volume do tema de encontro da Cynthia; músicas do
  Tavinho e da cabana mantidas.
