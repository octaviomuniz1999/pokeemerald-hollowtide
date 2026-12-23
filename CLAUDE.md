# CLAUDE.md — Pokémon Hollowtide

## Coordenação (pedido do diretor, 16/12/2026)
- Você é o coordenador. Use um agente por vez e passe a ele só a tarefa e os arquivos necessários.
- Depois de cada entrega, chame o testador antes de me mostrar.
- Se a mesma correção falhar duas vezes, pare e me avise.
- Leia o STATUS.md no começo e atualize no fim.
- Pergunte antes de apagar, instalar ou baixar qualquer coisa.
- Exceção (diretor, 23/12): o coordenador cuida dos diretórios de teste e apaga sem perguntar as ROMs de teste antigas.
  Ficam sempre: as ROMs originais, a última versão aprovada e a última entregue, os saves, os prints e o que estiver em
  uso. A lista do que saiu fica guardada. Os outros agentes continuam sem apagar nada que não seja deles.
- Decisões criativas são minhas. Fale comigo de forma curta e sem termos técnicos.

Agentes em `.claude/agents/`: `programador` (eventos, diálogos, treinadores, times, encontros, ROM), `mapas`
(mapas, colisão, entradas, saídas, conexões), `arte` (sprites, cores, acabamento), `testador` (só confere),
`pesquisador` (tira dúvidas dos outros no GitHub e em fóruns de ROM hacking; não edita nem baixa nada).
- Agente que travar numa dúvida técnica não adivinha: termina o relatório com `DÚVIDA PARA O PESQUISADOR:` e a pergunta.
  O coordenador leva ao `pesquisador` e devolve a resposta.

## Regras fixas do projeto
- Projeto em produção: não recomeçar, não refazer o que está pronto, não mudar decisões já tomadas
  (`docs/hollowtide/DECISOES.md`).
- O GBA está congelado na 23ap (fonte da história). Texto do jogo em inglês; relatórios em pt-BR.
- Branch `claude/new-session-tnwrgl`; nunca force push; nunca commitar ROM nem save; sem PR sem pedido.
- Commit só depois do testador aprovar; entregas vão em `.xdelta` com LEIA-ME, conferindo o SHA-1.
