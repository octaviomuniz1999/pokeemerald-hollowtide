# STATUS — Pokémon Hollowtide DS

Atualizado em 17/12/2026. Detalhes: `docs/hollowtide/ds/CP-DS-03B_PLANO_SETORES.md` e `docs/hollowtide/DECISOES.md`.

## Pronto (no DS, testado e entregue)
- Base: HeartGold + hg-engine, terreno 3D próprio, textos em inglês, SAVE/CONTINUE validado.
- Mapas originais do GBA com eventos, NPCs, placas e interiores, na ordem da história: Dawnmere, Route 1,
  Harvestvale, Route 2, Breezeport, Route 3, Ferralia (ginásio e pátio de cargas), Route 4, Tradepost, Route 5,
  Pillarton (Tchum), Route 6, Serenia (Jade), Route 7, Horizon (Chelsia, estação, Star Pavilion), Route 13, Route 8,
  Passway, Route 9, Voltara (Data Center, Hoc, estação), Route 10, Tidemouth (complexo da Team Palm, Nami, hotel) e
  Route 11 com o túnel, e a ilha da Liga.
- A Liga inteira: guardas do saguão (8ª insígnia), Angelic, Riven, Du, Pkas, o campeão Doge, Hall da Fama, créditos
  e CONTINUE no quarto. O Voar leva à Liga e a 9 cidades de Lunia.
- Pós-créditos: o PC do quarto apita com os dados de Hoc, Riven e Jade e a convocação do Doge (regressão 71, 45/45;
  ainda sem entrega, vai junto com o Cap. 12).
- Última entrega: Liga inteira + Voar (17/12, regressão 70, 44/44).

## Em andamento
- Cap. 12 (`docs/hollowtide/ds/CP-DS-12_PLANO.md`): mapas prontos e testados (17/12) — trilha, crista, cume, cabana,
  caverna do Steven e câmara do epílogo. Agora: passagem direta Passway→trilha, correção das copas nos degraus e
  nome "Marine Cave". Depois: cenas (Steven, Leon, Joy, Cynthia, Tavinho/Kyogre, epílogo) e músicas.
- Respostas do diretor (17/12, em DECISOES.md): passagem com tela escurecendo; músicas do jogo original; Cynthia com
  boneco oficial e temas do Platinum (ROM fornecida pelo diretor, só no scratchpad); Steven/Leon provisórios e sem
  Pokémon andando junto; conversor de música autorizado.
- Pontos levados ao diretor (sem resposta = manter): caverna menor que no GBA, boca da caverna com cara de estação,
  cabana por dentro é casa comum, um pedaço de mar visível do cume.

## Falta (ordem da história)
1. Cap. 12: Storm Mountain (Steven, Leon), posto da Joy, Cynthia, cume com Tavinho e Kyogre Primal, epílogo.
2. Rota opcional 12; ferrovia, estalagem e página do Hollowtide nos créditos.
3. Laboratório do Prof. Alex (deixado de lado por ordem do diretor).

## Problemas conhecidos
- Decisão do diretor: Pillarton e Passway não têm destino de Voar (o jogo original não tem um para elas); o mapa do
  Voar ainda é o desenho de Johto.
- Decisão do diretor pendente: quem entrega a Key Stone/Mega Ring no pós-jogo.
- Laboratório: falta saber qual "equipamento" o diretor marcou como quebrado.
- Sprites de treinadores da Liga e do Cap. 12 ainda são provisórios. Decisão do diretor pendente: bonecos de Angelic
  (Pryce/esquiador/manter), Pkas (Clair/domador/manter) e Doge (Lance/Blue). O retrato de batalha da Elite não pode
  usar classe comum (a luta da sala trava); causa não achada.
- Testes do ginásio de Voltara (luta perdida por azar), do ginásio da Nami e do campeão foram corrigidos em 17/12.
- Teste do ginásio de Voltara às vezes perde uma luta no Data Center; agora tenta de novo sozinho (não é defeito do jogo).
- Itens da trilha, crista e caverna usam flags emprestadas de bolas de mapas sem acesso: trocar por flags livres.
- Gerador: fileira de árvores que cruza degrau sai na altura da 1ª árvore (212 fileiras) — correção em andamento.
- O container de trabalho é temporário: se a ROM base sumir, o diretor precisa reenviar.
