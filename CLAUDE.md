# CLAUDE.md — Pokémon Hollowtide

## Coordenação (pedido do diretor, 16/12/2026)
- Você é o coordenador. Use um agente por vez e passe a ele só a tarefa e os arquivos necessários.
- Depois de cada entrega, chame o testador antes de me mostrar.
- Se a mesma correção falhar duas vezes, pare e me avise.
- Leia o STATUS.md no começo e atualize no fim.
- Pergunte antes de apagar, instalar ou baixar qualquer coisa.
- Decisões criativas são minhas. Fale comigo de forma curta e sem termos técnicos.

Agentes em `.claude/agents/`: `programador` (eventos, diálogos, treinadores, times, encontros, ROM), `mapas`
(mapas, colisão, entradas, saídas, conexões), `arte` (sprites, cores, acabamento), `testador` (só confere).

## Regras fixas do projeto
- Projeto em produção: não recomeçar, não refazer o que está pronto, não mudar decisões já tomadas
  (`docs/hollowtide/DECISOES.md`).
- O GBA está congelado na 23ap (fonte da história). Texto do jogo em inglês; relatórios em pt-BR.
- Branch `claude/new-session-tnwrgl`; nunca force push; nunca commitar ROM nem save; sem PR sem pedido.
- Commit só depois do testador aprovar; entregas vão em `.xdelta` com LEIA-ME, conferindo o SHA-1.
