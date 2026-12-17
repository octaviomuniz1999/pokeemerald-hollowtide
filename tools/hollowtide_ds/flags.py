#!/usr/bin/env python3
"""Flags de historia de Lunia no DS, reaproveitando flags de eventos de Kanto que Lunia nao tem.

As flags do HGSS estao todas em uso ate 2911 (1360-2097 sao as de "treinador vencido"). Como o mundo de HGSS sai,
Lunia reaproveita flags de eventos que so aparecem num unico script de mapa de Kanto (ex.: "ganhou o TM19 da
Erika") e em nenhum codigo C do hg-engine — conferido a cada execucao. Sem MAPTEMP (zera ao trocar de mapa), sem
FLAG_UNK/SYS/HIDE.
Fonte: hollowtide_ds/data/flags.json {"FLAG_HT_NOME": "FLAG_DO_HGSS", ...} — so cresce; nomes novos pedidos na
linha de comando ganham a proxima flag livre.
Saida: hollowtide_ds/patches/content/0070-flags.patch (cria data/scr_seq/include/hollowtide_flags.inc).
Uso: flags.py HG_ENGINE [FLAG_HT_NOVA ...]
"""
import collections, glob, json, os, re, subprocess, sys, tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(REPO, "hollowtide_ds/data/flags.json")
PATCH = os.path.join(REPO, "hollowtide_ds/patches/content/0070-flags.patch")
INC = "data/scr_seq/include/hollowtide_flags.inc"
KANTO = re.compile(r"_(T0[1-9]|T1[01]|R0[1-9]|R1[0-9]|R2[0-8]|D0[1-9])")
# 03/12 (Voltara etapa 2): as flags de uso unico acabaram. Segunda faixa, conferida a mao: flags usadas em mais de um
# script, todos de mapas de Kanto que nao fazem parte do mundo de Lunia (Pallet T01, Viridian T02, o portao da Route 22,
# a Cerulean Cave D03 e o Indigo Plateau T10 nao tem header reaproveitado nem warp de chegada); continua valendo o
# resto da regra (nada no codigo C, nada fora de Kanto)
EXTRA = ("FLAG_GOT_HM08", "FLAG_UNLOCKED_MT_SILVER", "FLAG_UNLOCKED_WEST_KANTO", "FLAG_CAUGHT_MEWTWO")
# 09/12 (Tidemouth etapa 2): a segunda faixa tambem acabou. Terceira faixa, conferida a mao: flags de mapas de Johto que
# Lunia nao usa (nenhum header reaproveitado, nenhum warp de chegada, nada nos patches de Lunia), cada uma com os mapas
# onde aparece; o resto da regra continua (nada no codigo C). O HM03 do teatro de Ecruteak vira o Surf da Nami
JOHTO = {
    "FLAG_GOT_HM03": ("T27R0501",),                                   # teatro de danca de Ecruteak
    "FLAG_BEAT_RADIO_TOWER_ROCKETS": ("D23R0106", "D36R0101", "T28R0201"),   # Radio Tower, Ilex Forest, Mahogany
    # 17/12 (pos-creditos): o homem da TM05 na Route 32 (R32 nao e header, celula nem destino de warp de Lunia)
    "FLAG_GOT_TM05_FROM_ROUTE_32_MAN": ("R32",),
}


def pool(hg):
    flags = {k: int(v) for k, v in re.findall(r"\.equ\s+(FLAG_\w+)\s*,\s*(\d+)\b", open(os.path.join(hg, "asm/include/flags.inc")).read())}
    uses = collections.defaultdict(set)
    # arquivos que os patches de Lunia mexem (ex.: a zona de Ferralia usa a flag do HGSS por tras da do patio de
    # cargas como hidden_flag) nao contam como uso do HGSS
    nossos = set()
    for pf in glob.glob(os.path.join(REPO, "hollowtide_ds/patches/content/*.patch")):
        nossos |= {os.path.basename(m) for m in re.findall(r"^\+\+\+ b/(\S+)", open(pf, errors="ignore").read(), re.M)}
    nossos |= {os.path.basename(f) for f in glob.glob(os.path.join(REPO, "hollowtide_ds/patches/content/overlay/**/*"), recursive=True)}
    for f in glob.glob(os.path.join(hg, "data/scr_seq/*.s")) + glob.glob(os.path.join(hg, "data/eventdata/zone_event/*.json")):
        if os.path.basename(f) in nossos:
            continue
        for m in set(re.findall(r"\bFLAG_\w+", open(f, errors="ignore").read())):
            uses[m].add(os.path.basename(f))
    ccode = "".join(open(f, errors="ignore").read() for f in glob.glob(os.path.join(hg, "src/**/*.c"), recursive=True)
                    + glob.glob(os.path.join(hg, "include/**/*.h"), recursive=True))
    out = []
    for k, v in flags.items():
        if k.startswith(("FLAG_UNK", "FLAG_TEMP", "FLAG_SYS", "FLAG_HIDE", "FLAG_MAPTEMP")) or k in ccode or v >= 1360:
            continue
        u = uses.get(k, set())
        if len(u) == 1 and KANTO.search(next(iter(u))):
            out.append((v, k, next(iter(u))))
        elif k in EXTRA and u and all(KANTO.search(f) for f in u):
            out.append((10000 + v, k, ", ".join(sorted(u))))   # segunda faixa: so depois das de uso unico
        elif k in JOHTO and u and all(any(m in f for m in JOHTO[k]) for f in u):
            out.append((20000 + v, k, ", ".join(sorted(u))))   # terceira faixa: Johto fora de Lunia
    pool.uses = uses                                     # para a checagem das ja reservadas
    return sorted(out), flags


def main(hg, new_names):
    cands, flags = pool(hg)
    ok = {k for _, k, _ in cands}
    alloc = json.load(open(SRC)) if os.path.exists(SRC) else {}
    for name, hg_flag in alloc.items():
        # uma flag ja reservada pode ter perdido o unico uso do HGSS (o script do mapa foi trocado por um de Lunia,
        # ex.: o de Vermilion por Tradepost): sem uso nenhum ela continua segura
        if hg_flag not in ok and pool.uses.get(hg_flag):
            raise SystemExit(f"{name}: {hg_flag} deixou de ser exclusiva de um script de Kanto — rever")
    used = set(alloc.values())
    free = [k for _, k, _ in cands if k not in used]
    for n in new_names:
        if n not in alloc:
            alloc[n] = free.pop(0)
    json.dump(alloc, open(SRC, "w"), indent=1)
    where = {k: f for _, k, f in cands}
    inc = ["// gerado por tools/hollowtide_ds/flags.py — flags de Lunia em flags de eventos de Kanto que saem do jogo", ""]
    inc += [f".equ {n}, {flags[h]}  // {h} ({where.get(h, 'sem uso no HGSS')})" for n, h in alloc.items()]
    with tempfile.TemporaryDirectory() as tmp:
        c = os.path.join(tmp, "inc")
        open(c, "w").write("\n".join(inc) + "\n")
        p = subprocess.run(["diff", "-u", "--label", "/dev/null", "--label", "b/" + INC, "/dev/null", c], capture_output=True, text=True).stdout
    open(PATCH, "w").write(p)
    print(f"{len(alloc)} flag(s) de Lunia; livres no conjunto: {len(free)}")
    for n, h in alloc.items():
        print(f"  {n} = {h} ({flags[h]})")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
