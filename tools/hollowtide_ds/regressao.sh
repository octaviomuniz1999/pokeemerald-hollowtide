#!/usr/bin/env bash
# Regressao completa do Hollowtide DS (92 testes desde 02/01/2027; 53 na regressao 75). Retomavel: cada teste aprovado deixa
# PASTA_SAIDA/NOME.ok e e pulado na proxima execucao; ROMs e estados ja montados na pasta sao reaproveitados.
#
# Uso: [PY=.../dsqa/bin/python] [SO="qa_x qa_y"] [TEMPO=5400] [FORCAR=1] \
#        tools/hollowtide_ds/regressao.sh ROM_BASE HG_ENGINE PASTA_SAIDA
#   PY     Python do QA (com py-desmume e ndspy); padrao python3.
#   SO     so estes testes (nomes da tabela abaixo, separados por espaco ou virgula); monta so as ROMs deles.
#   TEMPO  limite de cada teste em segundos (padrao 5400); o teste cortado conta como falha e roda de novo na retomada.
#   FORCAR=1 retoma mesmo que o repositorio tenha mudado desde o inicio da regressao (sem isso, para).
# Uma regressao nova = uma PASTA_SAIDA nova. Roda por horas: use nohup. A Platinum EUA em ../platinum/platinum_us.nds
# (ao lado da pasta da ROM base) e achada pelo build.sh (temas da Cynthia).
#
# ROMs (montadas uma vez cada, nesta ordem; a ultima e a de conteudo, para o hg-engine ficar so com o conteudo):
#   forte    = patches/content + provas/qa_forte                 (Cap. 1)
#   visual   = patches/content + provas/visual
#   porygon  = patches/content + provas/visual + provas/porygon  (ROM de QA gp2)
#   conteudo = patches/content                                   (a ROM de entrega; SHA-1 em PASTA_SAIDA/conteudo.sha1)
# Estado do quarto de cada ROM: PASTA_SAIDA/quarto_ROM.dst (ds_intro.py com faketime 2026-11-25 13:00).
# Saida: PASTA_SAIDA/logs/NOME.log, capturas em PASTA_SAIDA/NOME/, marcadores PASTA_SAIDA/NOME.ok.
set -uo pipefail
[ $# -eq 3 ] || { sed -n '2,10p' "$0"; exit 2; }
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
BASE="$(realpath "$1")"; HG="$(realpath "$2")"; OUT="$3"
PY="${PY:-python3}"; TEMPO="${TEMPO:-5400}"; SO="${SO:-}"
mkdir -p "$OUT/logs" "$OUT/saves/.config"; OUT="$(realpath "$OUT")"
[ -f "$BASE" ] || { echo "ROM base nao encontrada: $BASE"; exit 1; }
"$PY" -c "import desmume, ndspy" 2>/dev/null || { echo "PY=$PY sem py-desmume/ndspy (defina PY)"; exit 1; }
command -v faketime > /dev/null || { echo "falta o faketime"; exit 1; }
export SDL_VIDEODRIVER=dummy HG ROM_BASE="$BASE"      # ROM_BASE: qa_creditos compara com a ROM original
# LOJA_SAVE_ANTIGO (opcional): .dsv salvo depois do Nevard numa ROM de antes da correcao da Poke Ball (qa_loja: CONTINUE)
[ -n "${LOJA_SAVE_ANTIGO:-}" ] && export LOJA_SAVE_ANTIGO="$(realpath "$LOJA_SAVE_ANTIGO")"
# FERRALIA_SAVES_ANTIGOS (opcional): pasta com os .dsv da Ferralia antiga (qa_ferralia_saves.py --gera ROM_ANTIGA SAVE PASTA);
# sem ela o qa_ferralia_saves e o qa_route4_guarda_saves saem da lista, com aviso (os do portao da Route 4, na mesma pasta, sao
# do qa_route4_guarda.py --gera; sem eles esse teste usa so o rua.dsv)
# MONTANHA_SAVES_ANTIGOS (opcional): o mesmo para o qa_montanha_saves (qa_montanha_saves.py --gera, na ROM de antes de 25/12)
[ -n "${MONTANHA_SAVES_ANTIGOS:-}" ] && export MONTANHA_SAVES_ANTIGOS="$(realpath "$MONTANHA_SAVES_ANTIGOS")"
# AUDITORIO_SAVES_ANTIGOS (opcional): o mesmo para o qa_auditorio_saves (qa_auditorio.py --gera: os curto_* na copia 30, os outros na ROM de antes de 29/12)
[ -n "${AUDITORIO_SAVES_ANTIGOS:-}" ] && export AUDITORIO_SAVES_ANTIGOS="$(realpath "$AUDITORIO_SAVES_ANTIGOS")"
# INTERIORES_SAVES_ANTIGOS (opcional): o mesmo para o qa_interiores_saves (qa_interiores_ajustes.py --gera, na ROM da 29b)
[ -n "${INTERIORES_SAVES_ANTIGOS:-}" ] && export INTERIORES_SAVES_ANTIGOS="$(realpath "$INTERIORES_SAVES_ANTIGOS")"
# TEATRO_SAVES_ANTIGOS (opcional): o mesmo para o qa_teatro_saves (qa_teatro.py --gera, na ROM de antes de 28/12); sem ela o teste
# roda so com os saves feitos na propria ROM, com aviso
[ -n "${TEATRO_SAVES_ANTIGOS:-}" ] && export TEATRO_SAVES_ANTIGOS="$(realpath "$TEATRO_SAVES_ANTIGOS")"
[ -n "${FERRALIA_SAVES_ANTIGOS:-}" ] && export FERRALIA_SAVES_ANTIGOS="$(realpath "$FERRALIA_SAVES_ANTIGOS")"
# O DeSmuME guarda o save pelo NOME da ROM em ~/.config/desmume e o reaproveita: um forte.dsv velho fez o "jogo novo" abrir em
# CONTINUE dentro do ginasio (23/12). Os testes rodam com uma pasta de saves propria desta regressao.
SAVES=(env HOME="$OUT/saves" XDG_CONFIG_HOME="$OUT/saves/.config")

# Tabela: NOME ROM SCRIPT ARGUMENTOS (@R = ROM, @E = estado do quarto da ROM, @P = pasta do teste, @O = PASTA_SAIDA)
TESTES=(
  "qa_cp03d_cap1 forte qa_cp03d.py @R @E @P --cap1"
  "qa_farol forte qa_farol.py @R @O/qa_cp03d_cap1/depois_do_nevard.dst @P"
  "qa_save conteudo qa_save.py @R @P"
  "qa_acabamento visual qa_acabamento.py @R @E @P"
  "qa_route3 visual qa_route3.py @R @E @P"
  "qa_ferralia visual qa_ferralia.py @R @E @P"
  "qa_ferralia_ginasio visual qa_ferralia_ginasio.py @R @E @P"
  "qa_ferralia_interiores visual qa_ferralia_interiores.py @R @E @P"
  "qa_route4 visual qa_route4.py @R @E @P"
  "qa_route4_guarda visual qa_route4_guarda.py @R @E @P"
  "qa_tradepost visual qa_tradepost.py @R @E @P"
  "qa_tradepost_interiores visual qa_tradepost_interiores.py @R @E @P"
  "qa_pillarton visual qa_pillarton.py @R @E @P"
  "qa_route5 porygon qa_route5.py @R @E @P"
  "qa_pillarton_ginasio porygon qa_pillarton_ginasio.py @R @E @P"
  "qa_pillarton_interiores porygon qa_pillarton_interiores.py @R @E @P"
  "qa_route6 porygon qa_route6.py @R @E @P"
  "qa_serenia porygon qa_serenia.py @R @E @P"
  "qa_serenia_ginasio porygon qa_serenia_ginasio.py @R @E @P"
  "qa_serenia_interiores porygon qa_serenia_interiores.py @R @E @P"
  "qa_route7 porygon qa_route7.py @R @E @P"
  "qa_horizon porygon qa_horizon.py @R @E @P"
  "qa_horizon_estacao porygon qa_horizon_estacao.py @R @E @P"
  "qa_horizon_ginasio porygon qa_horizon_ginasio.py @R @E @P"
  "qa_horizon_interiores porygon qa_horizon_interiores.py @R @E @P"
  "qa_route13 porygon qa_route13.py @R @E @P"
  "qa_route8 porygon qa_route8.py @R @E @P"
  "qa_passway porygon qa_passway.py @R @E @P"
  "qa_passway_interiores porygon qa_passway_interiores.py @R @E @P"
  "qa_route9 porygon qa_route9.py @R @E @P"
  "qa_voltara porygon qa_voltara.py @R @E @P"
  "qa_voltara_datacenter porygon qa_voltara_datacenter.py @R @E @P"
  "qa_voltara_ginasio porygon qa_voltara_ginasio.py @R @E @P"
  "qa_voltara_estacao porygon qa_voltara_estacao.py @R @E @P"
  "qa_voltara_interiores porygon qa_voltara_interiores.py @R @E @P"
  "qa_route10 porygon qa_route10.py @R @E @P"
  "qa_tidemouth porygon qa_tidemouth.py @R @E @P"
  "qa_tidemouth_interiores porygon qa_tidemouth_interiores.py @R @E @P"
  "qa_tidemouth_complexo porygon qa_tidemouth_complexo.py @R @E @P"
  "qa_tidemouth_ginasio porygon qa_tidemouth_ginasio.py @R @E @P"
  "qa_route11 porygon qa_route11.py @R @E @P"
  "qa_liga porygon qa_liga.py @R @E @P"
  "qa_liga2 porygon qa_liga2.py @R @E @P"
  "qa_liga3 porygon qa_liga3.py @R @E @P"
  "qa_voo porygon qa_voo.py @R @E @P"
  "qa_mapa_voo porygon qa_mapa_voo.py @R @E @P"
  "qa_emendas conteudo qa_emendas.py @R"
  "qa_mapa_dex porygon qa_mapa_dex.py @R @E @P"
  "qa_poscreditos porygon qa_poscreditos.py @R @E @P"
  "qa_storm porygon qa_storm.py @R @E @P"
  "qa_storm_mapas porygon qa_storm_mapas.py @R @E @P"
  "qa_storm2 porygon qa_storm2.py @R @E @P"
  "qa_storm3 porygon qa_storm3.py @R @E @P"
  "qa_trovoada porygon qa_trovoada.py @R @E @P"
  "qa_musica porygon qa_musica.py @R @E @P"
  "qa_route12 porygon qa_route12.py @R @E @P"
  "qa_route12_eventos porygon qa_route12_eventos.py @R @E @P"
  "qa_encontros porygon qa_encontros.py @R @E @P"
  "qa_encontros_noite porygon qa_encontros.py @R @E @P --noite"
  "qa_loja porygon qa_loja.py @R @E @P"
  "qa_jared porygon qa_jared.py @R @E @P"
  "qa_frases porygon qa_frases.py @R @E @P"
  "qa_ferralia_saida visual qa_ferralia_saida.py @R @E @P"
  "qa_ferralia_vida visual qa_ferralia_vida.py @R @E @P"
  "qa_ferralia_saves conteudo qa_ferralia_saves.py @R @P"
  "qa_route4_guarda_saves conteudo qa_route4_guarda.py --saves @R @P"
  "qa_montanha_saves conteudo qa_montanha_saves.py @R @P"
  "qa_porteiro_storm visual qa_porteiro_storm.py @R @E @P"
  "check_treinadores conteudo check_treinadores.py @R"
  "check_construcoes conteudo check_construcoes.py @R"
  "check_nomes conteudo check_nomes.py @R"
  "qa_divisas visual qa_divisas.py @R @E @P"
  "qa_divisas_vida visual qa_divisas.py @R @E @P --vida"
  "qa_teatro porygon qa_teatro.py @R @E @P desafio"
  "qa_teatro_jay porygon qa_teatro.py @R @E @P jay"
  "qa_teatro_saves conteudo qa_teatro.py --saves @R @P"
  "qa_auditorio visual qa_auditorio.py @R @E @P sala"
  "qa_auditorio_treinadores visual qa_auditorio.py @R @E @P treinadores"
  "qa_auditorio_vessel visual qa_auditorio.py @R @E @P vessel"
  "qa_auditorio_derrota visual qa_auditorio.py @R @E @P derrota lados voo"
  "qa_auditorio_saves conteudo qa_auditorio.py --saves @R @P"
  "qa_interiores_ajustes visual qa_interiores_ajustes.py @R @E @P pessoas estatuas avisos elevador"
  "qa_interiores_centros visual qa_interiores_ajustes.py @R @E @P centros"
  "qa_interiores_saves conteudo qa_interiores_ajustes.py --saves @R @P"
  "qa_vs visual qa_vs.py @R @E @P"
  "divisas conteudo divisas.py @R"
  "qa_npcs_divisa visual qa_npcs_divisa.py @R @E @P cruza flag item salva"
  "qa_npcs_divisa_falas visual qa_npcs_divisa.py @R @E @P fala copia treinador"
  "qa_mar visual qa_mar.py @R @E @P"
  "qa_mar_saves visual qa_mar.py @R @E @P --saves"
  "qa_creditos porygon qa_creditos.py @R @E @P"
  "qa_capa_cartao visual qa_capa_cartao.py @R @E @P"
)
declare -A PASTAS=(
  [forte]="hollowtide_ds/patches/content hollowtide_ds/provas/qa_forte"
  [visual]="hollowtide_ds/patches/content hollowtide_ds/provas/visual"
  [porygon]="hollowtide_ds/patches/content hollowtide_ds/provas/visual hollowtide_ds/provas/porygon"
  [conteudo]="hollowtide_ds/patches/content"
)
ORDEM_ROMS=(forte visual porygon conteudo)

# selecao (SO) e o que cada ROM precisa
SEL=(); declare -A PRECISA_ROM PRECISA_ESTADO
SO_LISTA=" ${SO//,/ } "
for t in "${TESTES[@]}"; do
  read -r nome rom _ <<< "$t"
  if [[ "$nome" == qa_ferralia_saves || "$nome" == qa_route4_guarda_saves ]] && [ -z "${FERRALIA_SAVES_ANTIGOS:-}" ]; then
    echo "aviso: $nome nao testado (defina FERRALIA_SAVES_ANTIGOS)"; continue
  elif [[ "$nome" == qa_montanha_saves ]] && [ -z "${MONTANHA_SAVES_ANTIGOS:-}" ]; then
    echo "aviso: $nome nao testado (defina MONTANHA_SAVES_ANTIGOS)"; continue
  fi
  [ -n "$SO" ] && [[ "$SO_LISTA" != *" $nome "* ]] && continue
  SEL+=("$t"); PRECISA_ROM[$rom]=1
  [[ "$t" == *"@E"* ]] && PRECISA_ESTADO[$rom]=1
done
[ ${#SEL[@]} -gt 0 ] || { echo "nenhum teste com SO='$SO'"; exit 1; }

# versao do repositorio: a retomada so vale para o mesmo conteudo
VERSAO="$(git -C "$REPO" rev-parse HEAD) $( (git -C "$REPO" diff HEAD; git -C "$REPO" status --porcelain) | sha1sum | cut -c1-12)"
if [ -f "$OUT/versao.txt" ] && [ "$(cat "$OUT/versao.txt")" != "$VERSAO" ] && [ "${FORCAR:-}" != 1 ]; then
  echo "o repositorio mudou desde o inicio desta regressao ($(cat "$OUT/versao.txt") -> $VERSAO)."
  echo "use uma PASTA_SAIDA nova, ou FORCAR=1 para retomar mesmo assim."; exit 1
fi
echo "$VERSAO" > "$OUT/versao.txt"

# 1. ROMs (uma vez cada) e estados do quarto
ULTIMA=""
for rom in "${ORDEM_ROMS[@]}"; do
  [ -n "${PRECISA_ROM[$rom]:-}" ] || continue
  if [ ! -f "$OUT/$rom.nds" ]; then
    echo "== build $rom: ${PASTAS[$rom]}"
    rm -f "$HG/test.nds"
    dirs=(); for p in ${PASTAS[$rom]}; do dirs+=("$REPO/$p"); done
    if ! (cd "$REPO" && bash tools/hollowtide_ds/build.sh "$BASE" "$HG" "${dirs[@]}") > "$OUT/logs/build_$rom.log" 2>&1 \
       || [ ! -f "$HG/test.nds" ]; then
      tail -20 "$OUT/logs/build_$rom.log"; echo "build $rom FALHOU (log: $OUT/logs/build_$rom.log)"; exit 1
    fi
    cp "$HG/test.nds" "$OUT/$rom.nds.tmp" && mv "$OUT/$rom.nds.tmp" "$OUT/$rom.nds"; ULTIMA=$rom
  fi
  [ "$rom" = conteudo ] && (cd "$OUT" && sha1sum conteudo.nds > conteudo.sha1) && echo "SHA-1 $(cat "$OUT/conteudo.sha1")"
  if [ -n "${PRECISA_ESTADO[$rom]:-}" ] && [ ! -f "$OUT/quarto_$rom.dst" ]; then
    echo "== estado do quarto: $rom"
    rm -f "$OUT/quarto_$rom.tmp.dst" "$OUT/quarto_$rom.tmp.dst.ptr" "$OUT/saves/.config/desmume/$rom.dsv"   # jogo novo de verdade
    if ! "${SAVES[@]}" faketime -f '@2026-11-25 13:00:00' "$PY" "$HERE/ds_intro.py" "$OUT/$rom.nds" "$OUT/quarto_$rom.tmp.dst" \
         > "$OUT/logs/intro_$rom.log" 2>&1 || [ ! -f "$OUT/quarto_$rom.tmp.dst" ]; then
      tail -20 "$OUT/logs/intro_$rom.log"; echo "ds_intro $rom FALHOU"; exit 1
    fi
    [ -f "$OUT/quarto_$rom.tmp.dst.ptr" ] && mv "$OUT/quarto_$rom.tmp.dst.ptr" "$OUT/quarto_$rom.dst.ptr"
    mv "$OUT/quarto_$rom.tmp.dst" "$OUT/quarto_$rom.dst"
  fi
done
[ -n "$ULTIMA" ] && [ "$ULTIMA" != conteudo ] && \
  echo "aviso: o hg-engine ficou com a build '$ULTIMA' (com provas), nao so com o conteudo"

# 2. testes, um por vez
n=0; ok=0; FALHAS=()
for t in "${SEL[@]}"; do
  read -r nome rom script args <<< "$t"
  n=$((n + 1))
  if [ -f "$OUT/$nome.ok" ]; then echo "[$n/${#SEL[@]}] $nome: ja ok"; ok=$((ok + 1)); continue; fi
  args="${args//@R/$OUT/$rom.nds}"; args="${args//@E/$OUT/quarto_$rom.dst}"
  args="${args//@P/$OUT/$nome}"; args="${args//@O/$OUT}"
  echo "[$n/${#SEL[@]}] $nome ($rom) $(date +%H:%M:%S)"
  rm -rf "$OUT/$nome"
  # shellcheck disable=SC2086
  "${SAVES[@]}" timeout "$TEMPO" "$PY" "$HERE/$script" $args > "$OUT/logs/$nome.log" 2>&1
  cod=$?
  if grep -qE '^RESULTADO.*: ok$' "$OUT/logs/$nome.log" && ! grep -qE 'FALHOU|FALT' "$OUT/logs/$nome.log"; then
    date '+%F %T' > "$OUT/$nome.ok"; ok=$((ok + 1)); echo "    ok"
  else
    r="$(grep -E '^RESULTADO' "$OUT/logs/$nome.log" | tail -1)"
    [ $cod -eq 124 ] && r="cortado pelo limite de ${TEMPO}s"
    FALHAS+=("$nome: ${r:-sem RESULTADO (codigo $cod)}"); echo "    FALHOU: ${r:-sem RESULTADO (codigo $cod)}"
  fi
done

echo "$ok/${#SEL[@]} ok"
for f in "${FALHAS[@]}"; do echo "  falhou: $f"; done
[ -f "$OUT/conteudo.sha1" ] && echo "ROM de conteudo: $(cat "$OUT/conteudo.sha1")"
[ ${#FALHAS[@]} -eq 0 ]
