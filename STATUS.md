# STATUS — Pokémon Hollowtide DS

Atualizado em 18/12/2026. Detalhes: `docs/hollowtide/ds/CP-DS-03B_PLANO_SETORES.md` e `docs/hollowtide/DECISOES.md`.

## Pronto (no DS, testado e entregue)
- Base: HeartGold + hg-engine, terreno 3D próprio, textos em inglês, SAVE/CONTINUE validado.
- Mapas originais do GBA com eventos, NPCs, placas e interiores, na ordem da história: Dawnmere, Route 1,
  Harvestvale, Route 2, Breezeport, Route 3, Ferralia (ginásio e pátio de cargas), Route 4, Tradepost, Route 5,
  Pillarton (Tchum), Route 6, Serenia (Jade), Route 7, Horizon (Chelsia, estação, Star Pavilion), Route 13, Route 8,
  Passway, Route 9, Voltara (Data Center, Hoc, estação), Route 10, Tidemouth (complexo da Team Palm, Nami, hotel) e
  Route 11 com o túnel, e a ilha da Liga.
- A Liga inteira: guardas do saguão (8ª insígnia), Angelic, Riven, Du, Pkas, o campeão Doge, Hall da Fama, créditos
  e CONTINUE no quarto. O Voar leva à Liga e a 9 cidades de Lunia.
- Pós-créditos: o PC do quarto apita com os dados de Hoc, Riven e Jade e a convocação do Doge.
- Cap. 12 inteiro (regressão 72, 50/50): passagem Passway→trilha com a
  tela escurecendo, Storm Trail (Steven, Leon), crista, cabana com Joy e Chansey, Cynthia (boneco e temas oficiais
  do Platinum), cume com Tavinho e Kyogre Primal, Doge entregando o Mega Ring, epílogo na Marine Cave e tela final;
  hóspede da pousada no pós-jogo. Músicas da montanha, caverna e epílogo convertidas do GBA.
- Route 12 River Bend (rota opcional a oeste da Route 5): mapa do GBA, Artur, Bia, Nico, itens, placa e selvagens em
  terra, surf e pesca (regressão 73, 52/52).
- Última entrega: Route 12 (18/12, regressão 73, 52/52; SHA-1 ad7e216b…). Anterior: pós-créditos + Cap. 12 (18/12).

## Em andamento
- Perguntas ao diretor (sem resposta = manter): mar de Tidemouth no alto da escada da Passway; frase final antes da
  tela escurecer; Doge chegando por trás e cobrindo o Pokémon seguidor; caverna menor que no GBA, boca da caverna com
  cara de estação, cabana por dentro é casa comum, mar visível do cume; instrumentos com qualidade reduzida (luta da
  Cynthia, trompa e cordas de Hoenn) ou trocar pelos do HeartGold; volume do encontro da Cynthia; músicas do Tavinho
  e da cabana mantidas; música da Route 12 (HeartGold ou Route 104 do original); rio da Route 12 continuando ao sul
  até perto da Route 4; placas antigas da Route 5 com caixa de fala comum.
- Pedido ao diretor: licença para apagar ROMs de teste antigas (disco quase cheio).

## Falta (ordem da história)
1. Ferrovia, estalagem e página do Hollowtide nos créditos.
2. Laboratório do Prof. Alex (deixado de lado por ordem do diretor).

## Problemas conhecidos
- Decisão do diretor: Pillarton e Passway não têm destino de Voar (o jogo original não tem um para elas); o mapa do
  Voar ainda é o desenho de Johto.
- Sol depois do epílogo: a trovoada continua depois de "The storm was gone." (precisa de ajuste no motor do jogo).
- A ROM do Platinum do diretor precisa estar no scratchpad para o build ter os temas oficiais da Cynthia; sem ela
  entram os provisórios.
- Laboratório: falta saber qual "equipamento" o diretor marcou como quebrado.
- Sprites de treinadores da Liga e do Cap. 12 ainda são provisórios, exceto a Cynthia e o Steven (decisão do diretor
  17/12: Angelic, Pkas e Doge seguem provisórios). O retrato de batalha da Elite não pode
  usar classe comum (a luta da sala trava); causa não achada.
- Testes do ginásio de Voltara (luta perdida por azar), do ginásio da Nami e do campeão foram corrigidos em 17/12.
- Teste do ginásio de Voltara às vezes perde uma luta no Data Center; agora tenta de novo sozinho (não é defeito do jogo).
- O container de trabalho é temporário: se a ROM base sumir, o diretor precisa reenviar.
