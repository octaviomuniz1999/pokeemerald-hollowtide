#!/usr/bin/env bash
# Monta a ROM DS do Hollowtide: hg-engine (commit fixo) + ROM HeartGold EUA (IPKE) do diretor + os patches do repositorio.
#
# Uso: tools/hollowtide_ds/build.sh ROM_HEARTGOLD PASTA_HG_ENGINE [PASTA_DE_PATCHES ...]
#   PASTA_DE_PATCHES: padrao hollowtide_ds/patches/content (o jogo); hollowtide_ds/provas/fase0 refaz a prova da Fase 0.
# Saida: PASTA_HG_ENGINE/test.nds.
#
# Nada da Nintendo entra no git: os scripts, eventos e textos originais sao extraidos da ROM a cada build
# (`make dump_scripts`) e os nossos arquivos sao patches sobre esse despejo e sobre o hg-engine.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
ROM="$(realpath "$1")"; HG="$2"; shift 2
PATCH_DIRS=()
for d in "$@"; do PATCH_DIRS+=("$(realpath "$d")"); done
[ ${#PATCH_DIRS[@]} -eq 0 ] && PATCH_DIRS=("$REPO/hollowtide_ds/patches/content")
for d in "${PATCH_DIRS[@]}"; do [ -d "$d" ] || { echo "pasta de patches inexistente: $d"; exit 1; }; done
COMMIT="$(cat "$REPO/hollowtide_ds/hg-engine.commit")"

[ "$(dd if="$ROM" bs=1 skip=12 count=4 2>/dev/null)" = "IPKE" ] || { echo "a ROM precisa ser HeartGold EUA (IPKE)"; exit 1; }

if [ ! -d "$HG/.git" ]; then
    git clone https://github.com/BluRosie/hg-engine "$HG"
fi
cd "$HG"
git fetch -q origin "$COMMIT" 2>/dev/null || true
git checkout -q -f "$COMMIT"
git submodule update --init --recursive -q
# limpa edicoes e despejos de builds anteriores (build/ fica, para recompilar so o que mudou)
git checkout -q -- .
git clean -q -fd data/scr_seq data/eventdata data/text armips/asm src include   # armips/asm: arquivos novos dos patches (0750); src: .c dos patches (0779)
cp "$ROM" rom.nds
[ -d .venv ] || { python3 -m venv .venv; .venv/bin/pip install -q -r requirements.txt; }
. .venv/bin/activate

git apply "$REPO/hollowtide_ds/patches/0001-hg-engine-base.patch"

# despejo dos scripts e eventos originais; o texto despejado pelo hg-engine nao volta igual ao ROM, entao sai
# todo e entram so os arquivos que os patches editam, extraidos pelo msg_dump.py (byte a byte)
make -s dump_scripts DUMP_ROM=rom.nds > build_dump.log 2>&1 || { tail -20 build_dump.log; exit 1; }
git checkout -q -- data/text/keys.csv
rm -f data/text/custom/*.txt
TXT="$(mktemp -d)"
python3 "$HERE/msg_dump.py" "$HG" rom.nds "$TXT" > /dev/null
for d in "${PATCH_DIRS[@]}"; do
    # arquivos inteiros nossos (scripts reescritos): copiados por cima do despejo antes dos patches da pasta
    if [ -d "$d/overlay" ]; then cp -r "$d/overlay/." .; echo "overlay: ${d#$REPO/}/overlay"; fi
    for p in "$d"/*.patch; do
        [ -e "$p" ] || continue
        for f in $(grep -oE '^\+\+\+ b/data/text/custom/[0-9]{3}\.txt' "$p" | sed 's|^+++ b/||'); do
            [ -e "$f" ] || cp "$TXT/$(basename "$f")" "$f"
        done
        patch -s -p1 --binary < "$p"
        echo "patch: ${p#$REPO/}"
    done
done
rm -rf "$TXT"

# o header gerado sobrevive a limpezas de build/, mas os .c que ele gera nao: forca a geracao
[ -e build/learnset/MachineMoveLearnsets.c ] || rm -f include/constants/generated/learnsets.h
make -j"$(nproc)" > build_make.log 2>&1 || { grep -nE "error|Error" build_make.log | head -20; exit 1; }

# mapas: o hg-engine nao cobre a matriz; as edicoes (matrix.json) entram direto na ROM pronta
MATRIX=()
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/matrix.json" ] && MATRIX+=("$d/matrix.json"); done
[ ${#MATRIX[@]} -gt 0 ] && python3 "$HERE/matrix.py" test.nds "${MATRIX[@]}"

HEADERS=()   # campos dos map headers (tabela no arm9; hoje o MAPSEC): headers.json de cada pasta
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/headers.json" ] && HEADERS+=("$d/headers.json"); done
[ ${#HEADERS[@]} -gt 0 ] && python3 "$HERE/map_headers.py" test.nds "$HG" "${HEADERS[@]}"

VOO=()       # pontos de Voar (tabela de spawns no arm9): voo.json de cada pasta
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/voo.json" ] && VOO+=("$d/voo.json"); done
[ ${#VOO[@]} -gt 0 ] && python3 "$HERE/voo.py" test.nds "$HG" "${VOO[@]}"

LAND=()      # blocos de mapa (objetos 3D e colisao, a/0/6/5): o hg-engine nao cobre mapas
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/land.json" ] && LAND+=("$d/land.json"); done
[ ${#LAND[@]} -gt 0 ] && python3 "$HERE/land_data.py" test.nds "${LAND[@]}"
# blocos trocados por flag (gancho HT_MapMatrix_Load, src/ht_matrix.c): comportas.json gera os blocos no primeiro indice
# livre de a/0/6/5 (depois dos de land.json) e preenche a tabela do gancho na ROM; uma pasta so
COMPORTAS=()
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/comportas.json" ] && COMPORTAS+=("$d/comportas.json"); done
[ ${#COMPORTAS[@]} -gt 1 ] && { echo "comportas.json em mais de uma pasta"; exit 1; }
[ ${#COMPORTAS[@]} -gt 0 ] && python3 "$HERE/comportas.py" test.nds "$ROM" "$HG" "${COMPORTAS[0]}"
# Teatro dos Ecos (ginasio do Jay): os 4 estados da sala, depois das comportas (mesma tabela do gancho); pecas do
# Platinum (HT_PLATINUM_ROM ou ../platinum/platinum_us.nds); sem ele, as do HeartGold, com aviso
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/teatro.json" ] && python3 "$HERE/teatro.py" test.nds "$ROM" "$HG" "$d/teatro.json"; done
# Auditorio de Aco (ginasio do Vessel): os 3 estados da sala, DEPOIS do teatro (mesma tabela do gancho; o check_agua.py
# conta os blocos do fim da lista); pecas do Platinum como no teatro, com as do HeartGold se ele faltar
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/auditorio.json" ] && python3 "$HERE/auditorio.py" test.nds "$ROM" "$HG" "$d/auditorio.json"; done
# trocas com NPC (NARC a/1/1/2): trades.json de cada pasta
TRADES=()
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/trades.json" ] && TRADES+=("$d/trades.json"); done
[ ${#TRADES[@]} -gt 0 ] && python3 "$HERE/npc_trades.py" apply test.nds "${TRADES[@]}"
# musicas novas no SDAT (sdat_musica.py): musica.json de cada pasta. Os temas da Cynthia vem da ROM do Platinum EUA:
# HT_PLATINUM_ROM, ou ../platinum/platinum_us.nds ao lado da pasta da ROM do HeartGold; sem ela, as provisorias
MUSICA=()
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/musica.json" ] && MUSICA+=("$d/musica.json"); done
[ ${#MUSICA[@]} -gt 0 ] && python3 "$HERE/sdat_musica.py" test.nds "$HG" "${MUSICA[@]}" --rom-hg "$ROM"
# retratos novos da tela "VS" (retrato_vs.py): retrato_vs.json (uma pasta so). O da Cynthia vem da ROM do Platinum, achada
# do mesmo jeito que a das musicas; sem ela, entra o de antes (o do campeao) e sai um aviso
RETRATO=()
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/retrato_vs.json" ] && RETRATO+=("$d/retrato_vs.json"); done
[ ${#RETRATO[@]} -gt 1 ] && { echo "retrato_vs.json em mais de uma pasta"; exit 1; }
[ ${#RETRATO[@]} -gt 0 ] && python3 "$HERE/retrato_vs.py" test.nds "${RETRATO[0]}" --rom-hg "$ROM"
# paginas novas nos creditos (o staff roll, overlay 76): creditos.json (uma pasta so; o apply recusa repetir)
CREDITOS=()
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/creditos.json" ] && CREDITOS+=("$d/creditos.json"); done
[ ${#CREDITOS[@]} -gt 1 ] && { echo "creditos.json em mais de uma pasta"; exit 1; }
[ ${#CREDITOS[@]} -gt 0 ] && python3 "$HERE/creditos.py" apply test.nds "${CREDITOS[0]}"
# mapa de Lunia na tela de Voar e no Pokegear (overlay 101, desenho em a/1/4/4): mapa_voo.json (uma pasta so). Depois de
# tudo: le os eventos ja montados para achar os interiores
MAPA_VOO=()
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/mapa_voo.json" ] && MAPA_VOO+=("$d/mapa_voo.json"); done
[ ${#MAPA_VOO[@]} -gt 1 ] && { echo "mapa_voo.json em mais de uma pasta"; exit 1; }
[ ${#MAPA_VOO[@]} -gt 0 ] && python3 "$HERE/mapa_voo.py" apply test.nds "$HG" "${MAPA_VOO[0]}"
# tela de Area da Pokedex em Lunia (overlay 18, a/0/6/8, a/1/3/3): mapa_dex.json, com o mapa_voo.json. Depois do mapa_voo:
# le os encontros ja montados
MAPA_DEX=()
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/mapa_dex.json" ] && MAPA_DEX+=("$d/mapa_dex.json"); done
[ ${#MAPA_DEX[@]} -gt 1 ] && { echo "mapa_dex.json em mais de uma pasta"; exit 1; }
[ ${#MAPA_DEX[@]} -gt 0 ] && python3 "$HERE/mapa_dex.py" apply test.nds "$HG" "${MAPA_VOO[0]}" "${MAPA_DEX[0]}"
# capa da Pokedex "LUNIA POKeDEX" (a/0/6/8, capa.py), com o mapa_dex; depois dele, que regrava o mesmo NARC
[ ${#MAPA_DEX[@]} -gt 0 ] && python3 "$HERE/capa.py" apply test.nds
# rostos dos lideres de Lunia no Trainer Card (a/0/4/9): cartao.json (uma pasta so). Fantina e Byron vem da ROM do
# Platinum, achada como a das musicas; sem ela, as reservas do HeartGold, com aviso
CARTAO=()
for d in "${PATCH_DIRS[@]}"; do [ -e "$d/cartao.json" ] && CARTAO+=("$d/cartao.json"); done
[ ${#CARTAO[@]} -gt 1 ] && { echo "cartao.json em mais de uma pasta"; exit 1; }
[ ${#CARTAO[@]} -gt 0 ] && python3 "$HERE/cartao.py" apply test.nds "${CARTAO[0]}" --rom-hg "$ROM"
echo "ok: $HG/test.nds"
