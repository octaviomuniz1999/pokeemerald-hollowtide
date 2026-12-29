# Ferramentas da versão DS (Hollowtide em HeartGold / hg-engine)

## Build

- `build.sh ROM_HEARTGOLD PASTA_HG_ENGINE [PASTAS_DE_PATCHES...]`: hg-engine no commit de
  `hollowtide_ds/hg-engine.commit` + ROM HeartGold EUA (IPKE) + `hollowtide_ds/patches/0001-hg-engine-base.patch` +
  os patches de conteúdo (padrão `hollowtide_ds/patches/content`). Extrai da ROM, a cada build, os scripts, eventos e
  textos originais (`make dump_scripts`), aplica os patches e compila → `PASTA_HG_ENGINE/test.nds`. ~1–3 min.
- `matrix.py ROM matrix.json…` / `matrix.py ROM --show N X0 Y0 X1 Y1`: matrizes de mapa (a/0/4/1); o `build.sh`
  aplica o `matrix.json` de cada pasta de patches depois do `make`.
- `land_data.py ROM land.json…` / `land_data.py ROM --show BLOCO`: blocos de mapa (a/0/6/5): objetos 3D (construções)
  e colisão/comportamento de tile; ida e volta byte a byte nos 676 blocos. O `build.sh` aplica o `land.json` de cada
  pasta de patches depois da matriz. Coordenadas: tile (tx, ty) do bloco ↔ objeto em x = tx−16+0,5, z = ty−16+0,5;
  mundo = célula da matriz × 32 + tile.
- `voo.py ROM HG_ENGINE voo.json…` / `voo.py ROM HG_ENGINE --show`: pontos de Voar (Fly) da tabela de spawns do arm9
  (0x020F9E80, 30 entradas na ordem de `SPAWN_*`); o `build.sh` aplica o `voo.json` de cada pasta de patches.
  `qa_voo.py ROM ESTADO PASTA [--todas]`: confere os dados do Voar de todas as cidades e voa de verdade para
  Dawnmere, Ferralia e Tidemouth (ROM de conteudo + provas/visual + provas/porygon).
- `retrato_vs.py ROM retrato_vs.json`: retratos novos da tela "VS" (a/1/0/9), copiados da ROM do Platinum; o `build.sh`
  aplica o `retrato_vs.json`. **ROM do Platinum EUA no build** (opcional; retrato e temas da Cynthia): `HT_PLATINUM_ROM=ARQ`,
  ou `platinum/platinum_us.nds` ao lado da pasta da ROM do HeartGold. Sem ela o build termina, avisa e usa o retrato do
  campeao do HGSS e as musicas provisorias. Os graficos nunca entram no repositorio
- `creditos.py apply ROM creditos.json` / `creditos.py show ROM`: paginas novas nos creditos (overlay 76: tabelas de
  tempos e de linhas do banco 440, lidas da ROM e postas no fim do overlay); o `build.sh` aplica o `creditos.json` da
  pasta de patches. `qa_creditos.py ROM ESTADO PASTA`: textos, tabelas, as 45 paginas na hora e o CONTINUE depois
  (ROM de conteudo + provas/visual + provas/porygon; o `hof_credits` entra pelo PC da prova).
- `nsbmd.py`, `bdhc.py`, `g3d_dict.py`: modelo 3D, alturas e dicionários G3D (ida e volta byte a byte nos 676
  blocos); `nsbmd.compose` monta um modelo com materiais de vários blocos doadores da mesma área.
- `mapa_grade.py`: **gerador de setor a partir de uma grade de texto** (ver abaixo); `land.json` com
  `{"land": N, "grade": "arquivo.txt"}`.
- `text_patch.py HG_ENGINE`: `hollowtide_ds/data/texts.json` → `0500-texts.patch`. **Rodar depois de editar o
  `texts.json`**: a build usa o patch, não o JSON.
- `msg_dump.py HG_ENGINE ROM SAIDA [--check]`: textos (a/0/2/7) em `.txt` que voltam ao ROM byte a byte (829/829); o
  despejo de texto do próprio hg-engine perde as quebras de linha e não serve para recompilar.

## QA

- `regressao.sh ROM_BASE HG_ENGINE PASTA_SAIDA` (`PY=` Python do QA; `SO="qa_x qa_y"` só alguns testes): regressão
  completa (53 testes em 4 ROMs: conteúdo, + visual, + visual + porygon, + qa_forte), retomável pelos marcadores
  `PASTA_SAIDA/NOME.ok`; logs em `PASTA_SAIDA/logs`, SHA-1 da ROM de conteúdo em `conteudo.sha1`. Leva horas: nohup.
- `ds_driver.py`: DeSmuME sem tela (`py-desmume`, `SDL_VIDEODRIVER=dummy`): botões, toque, capturas das duas telas,
  savestates (com os ponteiros do jogo ao lado, em `.ptr`) e leitura de mapa/posição do jogador pelos ganchos
  `FieldSystem_FlagCheck` e `PlayerAvatar_GetXCoord` (endereços do `rom.ld` do hg-engine).
- `ds_intro.py ROM SAIDA.dst`: jogo novo até o quarto do jogador (estado base dos testes; ~1m45).
- `prova_fase0.py ROM ESTADO_BASE CAPTURAS`: a prova de edição da Fase 0 (texto, script, presente, batalha vencida pelo
  toque, warp para a Route 29, encontro selvagem).

- `qa_cap1.py`, `qa_cap2.py`: Cap. 1 (quarto → Nevard → Breezeport) e Cap. 2 (Breezeport → Jay → saída norte).
- `qa_exp_share.py ROM ESTADO_QUARTO PASTA [--jogo]`: Exp. Share coletivo (0080): XP lida da RAM antes e depois de
  cada luta contra a conta da regra (equipe de 1 e de 6, troca, ovo, desmaiado, nível 100, evolução e golpe no meio,
  treinador, SAVE/CONTINUE) com `provas/exp_share`; `--jogo` na ROM de conteúdo: inicial, captura e reserva.
- `qa_breezeport_portas.py ROM (ESTADO|--continue) PASTA [--de-nevard] [--festival] [--salvar]`: todas as portas de
  Breezeport (exterior → interior → exterior, passos, entra de novo), antes e depois da Jay; `--salvar` grava pelo menu
  e fecha o emulador; `--continue` reabre pelo CONTINUE (20/12, saída das casas para o vazio).
- `qa_teatro.py ROM ESTADO_QUARTO PASTA [desafio] [jay]` (ROM porygon): Teatro dos Ecos pelas mesas de verdade (cartaz, erros,
  acertos, sair e voltar, Linh e Yumi; cortina, derrota, luta de novo, vitória, TM65); `--saves ROM PASTA` (ROM de entrega):
  SAVE/CONTINUE no meio e saves antigos de `TEATRO_SAVES_ANTIGOS`, feitos com `--gera ROM_ANTIGA SAVE_BASE PASTA`.
- `qa_auditorio.py ROM ESTADO_QUARTO PASTA [sala] [treinadores] [vessel]` (ROM visual): Auditório de Aço pelos consoles (todas as
  opções, passarelas de cada faixa, vitória, derrota); `--saves ROM PASTA` (ROM de entrega) e `--gera ROM_ANTIGA SAVE_BASE PASTA`
  para os saves antigos de `AUDITORIO_SAVES_ANTIGOS`.
- `qa_cp01.py ROM ESTADO_BASE PASTA`: prova de edição de mapa do CP-DS-01 (placa nova em Dawnmere: modelo, colisão
  dos dois lados, leitura, divisa com a Route 1 nos dois sentidos, salvar pelo menu, reiniciar, CONTINUE).
- `audit_dialogos.py HG_ENGINE ROM SAIDA.md`: auditoria das mensagens chamadas pelos scripts dos mapas jogáveis
  (referência, largura em pixels pela fonte do DS, linhas por caixa, nomes de Johto/Kanto, português, falas iguais às
  do HGSS), separando o que é alcançável do código morto.

**Estados salvos valem só para a ROM em que foram feitos.** O savestate guarda o mapa já carregado (e a tabela de
arquivos do cartucho); para testar uma edição, gere o estado base com `ds_intro.py` na ROM nova.

Ambiente: `python3 -m venv dsqa && dsqa/bin/pip install py-desmume ndspy`. A ROM nunca entra no repositório.

## Como desenhar um setor (mapa_grade.py)

Um setor é um bloco de 32×32 tiles. O arquivo de texto tem quatro seções:

```
[doadores]      blocos do HGSS de onde vêm as texturas, todos da mesma área do mapa onde o setor vai ficar
2 0 5 4         (área 2 = Dawnmere/Route 29: 0 New Bark, 2 e 5 Route 29/Cherrygrove, 4 Cherrygrove)
[tiles]         32 linhas de 32 letras
[alturas]       32 linhas de 32 caracteres: altura em tiles (0-9) ou r (rampa entre o vizinho norte e o sul)
[objetos] (linhas "modelo x z [dy]", x/z em tiles com fracao)       "modelo x z" (construções da lista da área; a casa só com interior funcional)
```

| Letra | Tile | Colisão |
|---|---|---|
| `.` | grama | livre |
| `=` | caminho de terra (bordas e cantos do HGSS automáticos) | livre |
| `e` | mato alto | encontros |
| `f` `g` `h` | flores (três tipos) | livre |
| `~` | água (margem e cantos automáticos) | água |
| `T` | árvore: blocos 2×2 (pares viram um quad de 4 tiles) | bloqueado |
| `c` | cerca (trechos horizontais e verticais) | bloqueado |
| `#` | bloqueado invisível (beira de penhasco, lados de rampa) | bloqueado |
| `S` | tile de objeto (o modelo vem de `[objetos]`) | bloqueado |

O gerador cria sozinho:
- faces de penhasco em todo desnível entre tiles que não são rampa;
- as superfícies das rampas;
- as alturas BDHC;
- a colisão;
- quads de no máximo 4×4 tiles (polígonos maiores somem no DS).

Boas práticas, aprendidas no emulador:
- caminhos em trechos retos com curvas em L, de 2 a 3 tiles de largura (degraus de 1 tile geram cantos demais);
- as divisas têm de bater com o setor vizinho: mesmas colunas abertas e mesma altura nos dois lados;
- teste: build de prova com `land.json`, atalho de QA no PC do quarto (`provas/cp03b/0911`) e um `qa_*.py` com as
  colisões esperadas.

Limites conhecidos: penhascos retos, sem as curvas do HGSS; não há casas (precisam de interior e warp).
