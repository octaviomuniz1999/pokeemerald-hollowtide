Só para o QA (não é conteúdo do jogo): partidas de validação da história com um Pokémon Nv. 100 (pedido do diretor,
22/12: ele mesmo testa a dificuldade jogando; as partidas do robô procuram travamento, bloqueio, porta, texto, evento e
save). Igual ao `qa_forte`, mas no Nv. 100: na cena do medalhão a mãe também dá um Tyranitar Nv. 100 com Crunch,
Stone Edge, Dark Pulse e Rock Slide (os quatro acertam qualquer tipo, fantasmas inclusive).

- Entra pelo script (`give_mon`), sem escrita na memória, teleporte nem flag: o dono é o próprio jogador (mesmo ID de
  treinador do inicial), então obedece sem insígnias (a regra de obediência do HGSS só vale para Pokémon de troca).
- Vem antes do laboratório, sem pular nada: a escolha do inicial é a cena real e o inicial fica no 2º espaço.
- Usar no lugar do `qa_forte`, nunca junto (os dois mexem no mesmo trecho).

Build: `tools/hollowtide_ds/build.sh ROM HG hollowtide_ds/patches/content hollowtide_ds/provas/qa_nv100`.
Conferência de entrega: `tools/hollowtide_ds/confere_entrega.py ROM_DE_ENTREGA` (falha se achar o Tyranitar do QA).
