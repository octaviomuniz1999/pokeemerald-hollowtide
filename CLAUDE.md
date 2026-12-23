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
- Exceção (diretor, 23/12): o coordenador envia ao GitHub, sem perguntar a cada vez, toda correção aprovada pelo testador,
  só no branch `claude/new-session-tnwrgl`. Nunca ROM nem save. Qualquer outro envio continua dependendo de autorização.
- Armazenamento (diretor, 23/12: "vai fazendo management do armazenamento"): ROM de teste sai assim que o teste dela termina;
  versões entregues antigas ficam só em `.xdelta`, reaplicado e conferido antes de apagar o `.nds`.
- Decisões criativas são minhas. Fale comigo de forma curta e sem termos técnicos.

Agentes em `.claude/agents/`: `programador` (eventos, diálogos, treinadores, times, encontros, ROM), `mapas`
(mapas, colisão, entradas, saídas, conexões), `arte` (sprites, cores, acabamento), `testador` (só confere),
`terreno` (só confere: relevo e chão contra os jogos originais, e colisão/parede invisível; quem corrige é o `mapas`),
`pesquisador` (tira dúvidas dos outros no GitHub e em fóruns de ROM hacking; não edita nem baixa nada).
- Agente que travar numa dúvida técnica não adivinha: termina o relatório com `DÚVIDA PARA O PESQUISADOR:` e a pergunta.
  O coordenador leva ao `pesquisador` e devolve a resposta.

## Regras fixas do projeto
- Projeto em produção: não recomeçar, não refazer o que está pronto, não mudar decisões já tomadas
  (`docs/hollowtide/DECISOES.md`).
- O GBA (23ap) é só o esqueleto já aproveitado: história, personagens e ordem dos lugares. Desde 23/12 (diretor: "podemos
  parar de olhar para gba ja que temos os esqueletos e olhar para a originalidade dos nossos agentes") ele não é mais
  referência de desenho nem de texto. Os agentes propõem soluções próprias, com peças oficiais e no nível do HeartGold.
  Original é o arranjo, nunca a peça: nenhum tile, modelo ou textura criado do zero. Peça que falta se monta
  com pedaços oficiais, com a origem registrada; se não der, relatar.
  O que está pronto e aprovado fica. Mudança de história, personagem ou desenho grande: proposta ao diretor antes.
- Texto do jogo em inglês; relatórios em pt-BR.
- Branch `claude/new-session-tnwrgl`; nunca force push; nunca commitar ROM nem save; sem PR sem pedido.
- Commit só depois do testador aprovar; entregas vão em `.xdelta` com LEIA-ME, conferindo o SHA-1.
