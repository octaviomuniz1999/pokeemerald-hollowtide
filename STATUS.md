# STATUS — Pokémon Hollowtide DS

Atualizado em 23/12/2026. Detalhes: `docs/hollowtide/ds/CP-DS-03B_PLANO_SETORES.md` e `docs/hollowtide/DECISOES.md`.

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
- Ginásio do Nevard novo (estufa com 3 comportas e alavancas de Azalea, só com peças dos jogos oficiais), Exp. Share
  do time todo (100% / 50%), ajustes do Kai (sem Sand Attack) e do Nevard (Shroomish Nv. 11).
- Cenários refeitos: quinas dos morros, escadas de pedra, pontas das árvores e ilha da Liga.
- Três partidas com time Nv. 100 (Snivy, Fennekin e Mudkip) do começo à insígnia do Nevard, sem travamento.
- Mato alto e pedras soltas com as peças oficiais, paisagem além da borda do mapa, água, areia e calçada sem listras nem
  linhas, e selvagens iguais aos do GBA em todos os mapas (23/12).
- Trovoada do epílogo para na fala "The storm was gone." (23/12). Falta rodar num DS de verdade.
- Última cópia com regressão completa: 23b, de 23/12 (SHA-1 a68a3e56…, commit 3ba93705, regressão 77, 55/55). Última
  entrega: 23d PROVISÓRIA (SHA-1 00e67578…): 23c + Poké Ball nas lojas + Jared; sem regressão completa.
- Poké Ball à venda (também em save antigo) e Jared de volta ao ginásio do Tchum (23/12), aprovados pelo testador.

## Em andamento
- Perguntas ao diretor (sem resposta = manter): mar de Tidemouth no alto da escada da Passway; frase final antes da
  tela escurecer; Doge chegando por trás e cobrindo o Pokémon seguidor; caverna menor que no GBA, boca da caverna com
  cara de estação, cabana por dentro é casa comum, mar visível do cume; instrumentos com qualidade reduzida (luta da
  Cynthia, trompa e cordas de Hoenn) ou trocar pelos do HeartGold; volume do encontro da Cynthia; músicas do Tavinho
  e da cabana mantidas; música da Route 12 (HeartGold ou Route 104 do original); rio da Route 12 continuando ao sul
  até perto da Route 4; placas antigas da Route 5 com caixa de fala comum.
- O diretor está jogando (23c, agora 23d; save com 8 insígnias, na ilha da Liga) e mandando prints.
- Aprovado pelo testador em 24/12, entra na próxima cópia: casas de portão visíveis (Route 4 e Route 9 a oeste, Passway a
  leste), estrada da Route 1 até Harvestvale, 10 pontes de tábuas e fundos dos morros e prédios no nível da rua. Fica
  para a nova Ferralia a casa do lado leste da cidade, e para a montanha as saídas norte da Passway e sul da Storm Trail.
- Aprovado em 24/12: placa leste de Ferralia, fala do Vessel e verificador de treinadores repetidos ou fortes demais.
- `mapas` (1): nova Ferralia aprovada pelo diretor, em construção (etapa A mapa; etapa B pessoas, cena, trens e saves).
- `mapas` (2): paredes invisíveis (prédios, depois beiras de morro) e jogador que some atrás dos prédios.
- `mapas`, depois: montanha afastada, casa de portão Passway | Storm Trail, boca de caverna no cume, morros sem fundo, pedras
  e costa.
- `programador`: prédios que não carregam ao entrar a pé; depois frases dos líderes, placas e cinco vendedores (aprovados),
  NPCs que surgem do nada e 3 lutas obrigatórias no Nevard.
- Água animada da estufa do Nevard: aprovada pelo testador (23/12), entra na próxima cópia. Flores animadas: prontas e
  corretas, o diretor escolhe.
- Varredura do `terreno`: parte 1 pronta (mapas externos). Faltam a conferência na tela da Route 4 em diante e os interiores.
- Save da 1ª cópia de 23/12 continua na 23b (testado por CONTINUE em 6 saves). Save de 18/12: não testado.
- Defeito da 23b já corrigido (vale a partir da 23c): cercas longas bloqueavam sem aparecer.
- Dificuldade: o diretor testa jogando e traz os ajustes.

## Falta (ordem da história)
1. Ginásio do Jay (Teatro dos Ecos) e da Vessel (Auditório de Aço), depois ferrovia e estalagem.
2. Laboratório do Prof. Alex (deixado de lado por ordem do diretor).

## Problemas conhecidos
- Decisão do diretor: Pillarton e Passway não têm destino de Voar (o jogo original não tem um para elas); o mapa do
  Voar ainda é o desenho de Johto.
- A ROM do Platinum do diretor precisa estar no scratchpad para o build ter os temas oficiais da Cynthia; sem ela
  entram os provisórios.
- Laboratório: falta saber qual "equipamento" o diretor marcou como quebrado.
- Sprites de treinadores da Liga e do Cap. 12 ainda são provisórios, exceto a Cynthia e o Steven (decisão do diretor
  17/12: Angelic, Pkas e Doge seguem provisórios). O retrato de batalha da Elite não pode
  usar classe comum (a luta da sala trava); causa não achada.
- Testes do ginásio de Voltara (luta perdida por azar), do ginásio da Nami e do campeão foram corrigidos em 17/12.
- Teste do ginásio de Voltara às vezes perde uma luta no Data Center; agora tenta de novo sozinho (não é defeito do jogo).
- O container de trabalho é temporário: se a ROM base sumir, o diretor precisa reenviar.
