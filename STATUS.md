# STATUS — Pokémon Hollowtide DS

Atualizado em 02/01/2027. Detalhes: `docs/hollowtide/ds/CP-DS-03B_PLANO_SETORES.md` e `docs/hollowtide/DECISOES.md`.

## Situação em 02/01/2027
- Última cópia entregue: 31 (SHA-1 919e7a7a…, commit 6e642e82). Novidades: Auditório de Aço comprido (13x23), mapa de Lunia no Voar e
  no Pokégear, área da Pokédex com Lunia, pesca à noite sem luta vazia.
- Testes: regressão dos 89 em 42fa786b (Auditório + Voar): os dois que falharam foram a pesca à noite (defeito do jogo, corrigido) e a
  estação de Voltara (erro do teste, corrigido); qa_liga e qa_mar, com o toque do mapa antigo, corrigidos e ok na versão com a Pokédex.
  Na versão final, 19/19 dos afetados.
- Diretor sobre a cópia 30 (01/01): ginásio de Ferralia bom, só apertado (feito); cidade boa. Níveis das lutas: conversar só depois
  de tudo pronto. Inconsistências que sobrarem: retoques finais.
- Retoques anotados: no mapa, a beira leste e um trecho ao sul de Horizon deixam o rosto fora da cidade e sem nome; capa da Pokédex diz
  "JOHTO"; quatro casas salvam com o nome da rota vizinha; árvores cobrem o jogador em trechos do mar.
- Testes ainda no relógio real: loja, npcs_divisa, nevard_ginasio, breezeport_portas, cp03d e farol. Leitura de fala sem esperar o
  texto acabar, sem falha vista: qa_liga2, qa_liga3, qa_poscreditos, qa_ferralia_saida e ds_driver.capture_fala.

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
- Cópia 24 PROVISÓRIA (SHA-1 cd7981b4…): água e flores do Nevard, portões, 10 pontes, prédios que aparecem ao entrar a pé.
- Cópia 25 PROVISÓRIA (SHA-1 c3d5d129…), aprovada pelo testador: nova Ferralia, placas no lugar das caixas de correio, frases
  dos líderes e placas que seguem a história, cinco vendedores, placa do mirante, 3 lutas obrigatórias do Nevard, morros de
  Dawnmere a Pillarton com o barranco oficial, guarda da Route 4 até a insígnia do Vessel e paredes invisíveis em volta dos
  prédios (519 -> cerca de 50). O diretor decidiu em 25/12 que o arco da entrada e os postes de Ferralia ficam como estão.
  Testes por partes; regressão completa ainda por fazer.
- Cópia 28 (SHA-1 190345e2…), aprovada pelo testador e entregue em 28/12: escurecimento no mar com Surf entre Breezeport, Passway e Tidemouth; morros da
  Route 7 à Route 12; Passway, trilha e cume com casa de portão nas duas pontas e boca de caverna; pessoas à vista antes da
  divisa (47 casos); nomes certos na tela "VS" e na tela de SAVE (32 interiores); pedras do mar atrás das casas de portão da
  Passway; 8 quinas de prédio reabertas; saves antigos da montanha e do mar abrem em lugar livre (versão no save).
- Regressão: completa na j32 (75 testes); na cópia 28, que só difere na Passway, nas quinas, nos nomes e na rota de um teste, as
  partes tocadas (21 testes), 21/21 ok em 28/12, e as falas nas divisas de novo, ok. Na j32, 3 falhas de teste, não do jogo: rota velha no porto de Tidemouth
  (corrigida), arquivos de apoio que faltavam no teste dos saves da montanha e uma fala em Horizon lida a mais (3 repetições ok).
- Cópia 29 (SHA-1 ef780dda…, commit 04f5bb8e), aprovada pelo testador e entregue em 29/12: Teatro dos Ecos (ginásio do Jay, com Linh
  de volta), prainha com escada na Passway, cume sem mar à vista, 5 arbustos ao pé dos arcos da Liga, frestas da mata da Passway e
  retrato da Cynthia do Platinum na tela "VS". Saves antigos na versão 4 dos mapas.
- Regressão da cópia 29, por partes tocadas: 26 testes na versão anterior ao último acabamento do Teatro (que só mexe no ginásio do
  Jay) e 9 repetidos na final, todos ok. A completa (79 testes) ainda não rodou nela.
- Cópia 29b (SHA-1 6d8e66c3…, commit 6c629406), aprovada pelo testador e entregue em 29/12: Auditório de Aço (ginásio de Vessel),
  barranco oficial na ilha da Liga inteira, casa do túnel livre e quina da prainha da Passway à vista. Saves antigos na versão 5.
- Regressão da 29b: 78 testes na versão sem o Auditório (commit e369944b), 78/78 ok, e os 25 que o ginásio pode afetar na final,
  25/25 ok. Conferidos depois pelo testador: voltar a Ferralia de Voar, perder para treinadores do auditório e falar com o Vessel de lado.
- Varredura de terreno, parte 2, corrigida (29/12), aprovada pelo testador e pelo `terreno`; entregue na cópia 30:
  fins de rio e de mar, costa da Route 11, rio da Route 12, emendas de Horizon, pontos escondidos; estátuas da estação do lago,
  pessoas mal posicionadas, avisos em escadas e elevador sem destino, e o elevador da loja de Ferralia sem o subsolo.
- Retoques aprovados pelo diretor em 30/12 e pelo testador: areia até a porta na entrada norte de Horizon e estação do lago sem a
  argola amarela. Também na cópia 30. Saves antigos na versão 6.
- Regressão da cópia 30: 85 de 86 ok na versão antes desses retoques (commit 6c4c21ca) e 16 de 16 na final (Horizon, estação, rotas
  vizinhas). O outro, `qa_npcs_divisa_falas`, acusou em cada versão uma fala diferente (Chelsia fechada; morador de Pillarton):
  vistas página por página, as falas estão completas e a falha é da leitura do teste.
- Trocas de bloco por flag: 8 vagas, todas usadas (Nevard 3, Jay 3, Vessel 2). Outra sala assim pede aumentar o limite.
- Conhecido, não impede: margem de mata da Passway (z=215) mostra 32-40% de quem surfa; quatro casas cuja porta cai na área
  vizinha mostram, na rua, o nome da rota no SAVE.
- Varredura do `terreno`: partes 1 e 2 prontas (mapas externos e interiores).
- Save da 1ª cópia de 23/12 continua na 23b (testado por CONTINUE em 6 saves). Save de 18/12: não testado.
- Defeito da 23b já corrigido (vale a partir da 23c): cercas longas bloqueavam sem aparecer.
- Dificuldade: o diretor testa jogando e traz os ajustes.

## Falta (ordem da história)
A história inteira está no DS, com os ginásios de Jay e Vessel, a ferrovia e a estalagem (estas desde 18/12).
1. Laboratório do Prof. Alex (deixado de lado por ordem do diretor).

## Problemas conhecidos
- Decisão do diretor: Pillarton e Passway não têm destino de Voar (o jogo original não tem um para elas);
  no mapa aparecem em verde, como os lugares sem voo do HeartGold.
- A ROM do Platinum do diretor precisa estar no scratchpad para o build ter os temas oficiais da Cynthia; sem ela
  entram os provisórios.
- Laboratório: falta saber qual "equipamento" o diretor marcou como quebrado.
- Sprites de treinadores da Liga e do Cap. 12 ainda são provisórios, exceto a Cynthia e o Steven (decisão do diretor
  17/12: Angelic, Pkas e Doge seguem provisórios). O retrato de batalha da Elite não pode
  usar classe comum (a luta da sala trava); causa não achada.
- Testes do ginásio de Voltara (luta perdida por azar), do ginásio da Nami e do campeão foram corrigidos em 17/12.
- Teste do ginásio de Voltara às vezes perde uma luta no Data Center; agora tenta de novo sozinho (não é defeito do jogo).
- O container de trabalho é temporário: se a ROM base sumir, o diretor precisa reenviar.
