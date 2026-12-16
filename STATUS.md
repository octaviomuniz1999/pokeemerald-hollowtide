# STATUS — Pokémon Hollowtide DS

Atualizado em 16/12/2026. Detalhes: `docs/hollowtide/ds/CP-DS-03B_PLANO_SETORES.md` e `docs/hollowtide/DECISOES.md`.

## Pronto (no DS, testado e entregue)
- Base: HeartGold + hg-engine, terreno 3D próprio, textos em inglês, SAVE/CONTINUE validado.
- Mapas originais do GBA com eventos, NPCs, placas e interiores, na ordem da história: Dawnmere, Route 1,
  Harvestvale, Route 2, Breezeport, Route 3, Ferralia (ginásio e pátio de cargas), Route 4, Tradepost, Route 5,
  Pillarton (Tchum), Route 6, Serenia (Jade), Route 7, Horizon (Chelsia, estação, Star Pavilion), Route 13, Route 8,
  Passway, Route 9, Voltara (Data Center, Hoc, estação), Route 10, Tidemouth (complexo da Team Palm, Nami, hotel) e
  Route 11 com o túnel. Última entrega: Route 11 (regressão 68).
- Times e treinadores da Liga já convertidos (Angelic, Riven, Du, Pkas e o campeão Doge).

## Em andamento
- **Liga, etapa 1 — a ilha da Liga** (commit `ce47aa4f`, guardado sem entrega): mapa, entrada da Liga, saída do túnel,
  placa e nome do local prontos; o teste da ilha passou. Falta a regressão completa (parou em 3/41, sem falhas, a
  pedido do diretor) e a entrega do patch.

## Falta (ordem da história)
1. Liga por dentro: guardas do saguão (8ª insígnia), as quatro salas, o campeão Doge e o Hall da Fama.
2. Pós-créditos: o aviso no PC do quarto que abre a escadaria da Passway.
3. Cap. 12: Storm Mountain (Steven, Leon), posto da Joy, Cynthia, cume com Tavinho e Kyogre Primal, epílogo.
4. Rota opcional 12; ferrovia, estalagem e página do Hollowtide nos créditos.
5. Laboratório do Prof. Alex (deixado de lado por ordem do diretor).

## Problemas conhecidos
- Voar para a Liga ainda leva ao ponto antigo (fora da ilha nova).
- Decisão do diretor pendente: quem entrega a Key Stone/Mega Ring no pós-jogo.
- Laboratório: falta saber qual "equipamento" o diretor marcou como quebrado.
- Sprites de treinadores da Liga e do Cap. 12 ainda são provisórios.
- O container de trabalho é temporário: se a ROM base sumir, o diretor precisa reenviar.
