#!/usr/bin/env python3
"""Flags de historia de Lunia no DS, reaproveitando flags de eventos de Kanto que Lunia nao tem.

As flags do HGSS estao todas em uso ate 2911 (1360-2097 sao as de "treinador vencido"). Como o mundo de HGSS sai,
Lunia reaproveita flags de eventos que so aparecem num unico script de mapa de Kanto (ex.: "ganhou o TM19 da
Erika") e em nenhum codigo C do hg-engine — conferido a cada execucao. Sem MAPTEMP (zera ao trocar de mapa), sem
FLAG_UNK/SYS/HIDE.
Fonte: hollowtide_ds/data/flags.json {"FLAG_HT_NOME": "FLAG_DO_HGSS", ...} — so cresce; nomes novos pedidos na
linha de comando ganham a proxima flag livre.
Saida: hollowtide_ds/patches/content/0070-flags.patch (cria data/scr_seq/include/hollowtide_flags.inc).
Uso: flags.py HG_ENGINE [FLAG_HT_NOVA ...] [FLAG_HT_NOVA=FLAG_DO_HGSS ...] [VAR_HT_NOVA=VAR_DO_HGSS ...]
(NOME=FLAG escolhe a flag da quarta faixa; as variaveis VAR_HT_* so com escolha explicita, da faixa VARS)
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
# 17/12 (Cap. 12 etapa 2a): as tres faixas acabaram, e as 8 bolas da Storm Mountain usavam flags de bolas de outros
# mapas (emprestadas: Mt. Silver de dentro, Diglett's Cave, Mt. Mortar, Bell Tower). Quarta faixa: flags cujos usos estao
# todos em mapas que Lunia NAO alcanca, provado a cada execucao por alcancaveis() (abaixo): busca a partir dos headers do
# desenho (land.json), dos pontos de Voar (voo.json) e do quarto, seguindo os warps das zonas e QUALQUER MAP_ citado num
# script de mapa alcancado ou num script global (std, commonscript) -- conservador: os mapas sem acesso de verdade, como o
# Mt. Silver de dentro (warps da celula antiga do T31), contam como alcancados. Cada flag lista os mapas onde aparece; a
# conferencia exige: todos os usos nesses mapas, nenhum deles alcancavel, nada no codigo C/asm e nenhum arquivo desses
# mapas mexido pelos patches de Lunia. Inclui bolas de item (FLAG_HIDE_ITEMBALL_*: so a zona do mapa as cita). Itens:
# 8 bolas da Bell Tower (D17R01xx); historia: presentes de NPCs de Johto em mapas sem acesso
INALCANCAVEIS = {
    "FLAG_HIDE_ITEMBALL_D17R0104_ESCAPE_ROPE": ("D17R0104",),
    "FLAG_HIDE_ITEMBALL_D17R0104_ULTRA_BALL": ("D17R0104",),
    "FLAG_HIDE_ITEMBALL_D17R0104_PP_UP": ("D17R0104",),
    "FLAG_HIDE_ITEMBALL_D17R0105_RARE_CANDY": ("D17R0105",),
    "FLAG_HIDE_ITEMBALL_D17R0106_MAX_POTION": ("D17R0106",),
    "FLAG_HIDE_ITEMBALL_D17R0106_FULL_HEAL": ("D17R0106",),
    "FLAG_HIDE_ITEMBALL_D17R0107_MAX_REVIVE": ("D17R0107",),
    "FLAG_HIDE_ITEMBALL_D17R0108_MAX_ELIXIR": ("D17R0108",),
    "FLAG_GOT_TM10_FROM_LAKE_OF_RAGE_MAN": ("T29R0101",),         # casa do Lake of Rage
    "FLAG_GOT_TM36_FROM_ROUTE_43_GUARD": ("R43R0201",),           # portao da Route 43
    "FLAG_GOT_BLACKGLASSES_FROM_DARK_CAVE_MAN": ("D42R0101",),    # Dark Cave
    "FLAG_GOT_RAGECANDYBAR": ("T28",),                            # Mahogany
    "FLAG_GOT_MAGNET_FROM_SUNNY": ("R37",),                       # Route 37
    "FLAG_GOT_SHARP_BEAK_FROM_MONICA": ("W40",),                  # Route 40
    # 18/12 (Route 12 etapa 2): as 3 bolas da Route 12 (Mystic Water, Water Stone, Big Pearl) usam as bolas das Seafoam
    # Islands (D11R01xx, sem acesso em Lunia), que ja dao a Water Stone e a Big Pearl; as 2 bolas da Route 12 de Kanto
    # ficam com a Route 10 (Damp Rock e Max Repel)
    "FLAG_HIDE_ITEMBALL_D11R0102_ICE_HEAL": ("D11R0102",),
    "FLAG_HIDE_ITEMBALL_D11R0103_WATER_STONE": ("D11R0103",),
    "FLAG_HIDE_ITEMBALL_D11R0104_BIG_PEARL": ("D11R0104",),
}
# 21/12 (ginasio do Nevard, comportas): as quatro faixas acabaram. Quinta faixa: flags sem nenhum uso no HGSS, no fim do
# bloco das bolas de item (a ultima do HGSS e a 1310, FLAG_HIDE_ITEMBALL_T26_TM57) e antes das de treinador (1360). Ficam
# dentro de NUM_FLAGS (2912), entao vao no save; fora das que zeram (MAPTEMP 1-64, TEMP 0x4000+, diarias 2720-2911) e das
# de sistema (2400-2719, usadas pelo codigo do jogo). Conferido a cada execucao: o nome nao aparece em script/zona/codigo C
# e o numero nao aparece como flag (setflag/checkflag/hidden_flag/#define) nem nos scripts nem no hg-engine. Conferido uma
# vez no binario do HeartGold EUA (arm9 e overlays): o numero nao aparece como constante de 32 bits (literal de ldr) --
# ficam so os sem nenhuma ocorrencia e que nao se montam com mov+lsl de 8 bits
FAIXA5 = ("FLAG_UNK_52D", "FLAG_UNK_52E", "FLAG_UNK_52F", "FLAG_UNK_531", "FLAG_UNK_533", "FLAG_UNK_535", "FLAG_UNK_537",
          "FLAG_UNK_539", "FLAG_UNK_53B", "FLAG_UNK_53D", "FLAG_UNK_53E", "FLAG_UNK_53F", "FLAG_UNK_541", "FLAG_UNK_543")
# variaveis (VAR_HT_*), pela mesma prova: VAR_UNK_4086 so e zerada no script da Route 14 de Kanto
# 24/12 (mar): VAR_UNK_412D so aparece no script da casa da Route 25 de Kanto, e o numero nao aparece no binario
# 25/12 (versao do save, src/ht_ferralia.c): VAR_UNK_411C so aparece na usina da Route 10 de Kanto (R10R0202), nem no binario
VARS = {"VAR_UNK_4086": ("R14",), "VAR_UNK_412D": ("R25R0101",), "VAR_UNK_411C": ("R10R0202",)}


def alcancaveis(hg):
    """Mapas que Lunia alcanca (conservador; ver INALCANCAVEIS). Devolve o conjunto de nomes MAP_*."""
    names = {int(v): k for k, v in re.findall(r"\.equ\s+(MAP_\w+)\s*,\s*(\d+)", open(os.path.join(hg, "asm/include/maps.inc")).read())}
    ids = set(names.values())
    land = json.load(open(os.path.join(REPO, "hollowtide_ds/patches/content/land.json")))[0]
    start = {names[int(v)] for v in list(land["headers"].values()) + list(land["headers_celula"].values())}
    start |= {e["mapa"] for e in json.load(open(os.path.join(REPO, "hollowtide_ds/patches/content/voo.json")))}
    start |= {"MAP_T20R0202"}
    by_map = collections.defaultdict(list)
    for f in glob.glob(os.path.join(hg, "data/scr_seq/*.s")) + glob.glob(os.path.join(hg, "data/eventdata/zone_event/*.json")):
        by_map[mapa_do_arquivo(f, ids)].append(f)
    seen, q = set(), list(start)
    for f in by_map[None]:                               # scripts globais: os mapas que eles citam
        q += re.findall(r"\b(MAP_[A-Z0-9_]+)\b", open(f, errors="ignore").read())
    while q:
        m = q.pop()
        if m in seen or m not in ids:
            continue
        seen.add(m)
        for f in by_map.get(m, []):
            t = open(f, errors="ignore").read()
            if f.endswith(".json"):
                for w in json.load(open(f)).get("warp_events", []):
                    d = w["dest_header_id"]
                    q.append(names.get(d) if isinstance(d, int) else d)
            q += re.findall(r"\b(MAP_[A-Z0-9_]+)\b", t)
    return seen


def mapa_do_arquivo(f, ids):
    """MAP_* de um script (scr_seq_NNNN_NOME[_hdr].s) ou zona (NNN_NOME.json); None = arquivo global."""
    b = os.path.basename(f)
    m = re.match(r"scr_seq_\d{4,5}_(\w+?)(?:_hdr)?\.s$", b) or re.match(r"\d+_(\w+)\.json$", b)
    return "MAP_" + m.group(1) if m and "MAP_" + m.group(1) in ids else None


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
        for m in set(re.findall(r"\b(?:FLAG|VAR)_\w+", open(f, errors="ignore").read())):
            uses[m].add(os.path.basename(f))
    # src/ht_*.c sao nossos (o ht_clima.c cita a VAR_UNK_4086 da VAR_HT_EPILOGUE num comentario)
    ccode = "".join(open(f, errors="ignore").read() for f in glob.glob(os.path.join(hg, "src/**/*.c"), recursive=True)
                    if not os.path.basename(f).startswith("ht_"))
    ccode += "".join(open(f, errors="ignore").read() for f in glob.glob(os.path.join(hg, "include/**/*.h"), recursive=True))
    out = []
    alc = alcancaveis(hg)
    def quarta(k, mapas):
        u = uses.get(k, set())
        arquivos_dos_mapas = {os.path.basename(f) for ms in mapas for f in glob.glob(os.path.join(hg, f"data/scr_seq/scr_seq_*_{ms}.s"))
                              + glob.glob(os.path.join(hg, f"data/scr_seq/scr_seq_*_{ms}_hdr.s"))
                              + glob.glob(os.path.join(hg, f"data/eventdata/zone_event/*_{ms}.json"))}
        return (u and all(any(re.search(rf"_{ms}(_hdr)?\.(s|json)$", f) for ms in mapas) for f in u)
                and not any(f"MAP_{ms}" in alc for ms in mapas) and k not in ccode and not (arquivos_dos_mapas & nossos))
    todos = "".join(open(f, errors="ignore").read() for f in glob.glob(os.path.join(hg, "data/scr_seq/*.s"))
                    + glob.glob(os.path.join(hg, "data/eventdata/zone_event/*.json")))
    def quinta(k, v):
        num = rf"(?:{v}|0x0*{v:x}|0x0*{v:X})\b"
        como_flag = re.compile(rf"(?:setflag|clearflag|checkflag|goto_if_(?:un)?set|call_if_(?:un)?set)\s+{num}|hidden_flag\"\s*:\s*{num}|#define\s+\w*FLAG\w*\s+{num}")
        return (1311 <= v < 1360 and not uses.get(k) and k not in ccode and k not in todos
                and not como_flag.search(todos) and not como_flag.search(ccode))
    for k, v in flags.items():
        if k in FAIXA5:
            if quinta(k, v):
                out.append((50000 + v, k, "sem uso no HGSS (quinta faixa)"))
            continue
        if k in INALCANCAVEIS:
            if quarta(k, INALCANCAVEIS[k]):
                out.append((30000 + v, k, ", ".join(sorted(os.path.basename(f) for f in uses[k]))))
            continue
        if k.startswith(("FLAG_UNK", "FLAG_TEMP", "FLAG_SYS", "FLAG_HIDE", "FLAG_MAPTEMP")) or k in ccode or v >= 1360:
            continue
        u = uses.get(k, set())
        if len(u) == 1 and KANTO.search(next(iter(u))):
            out.append((v, k, next(iter(u))))
        elif k in EXTRA and u and all(KANTO.search(f) for f in u):
            out.append((10000 + v, k, ", ".join(sorted(u))))   # segunda faixa: so depois das de uso unico
        elif k in JOHTO and u and all(any(m in f for m in JOHTO[k]) for f in u):
            out.append((20000 + v, k, ", ".join(sorted(u))))   # terceira faixa: Johto fora de Lunia
    vars_ = {k: int(v, 0) for k, v in re.findall(r"\.equ\s+(VAR_\w+)\s*,\s*(0x[0-9A-Fa-f]+|\d+)\b", open(os.path.join(hg, "asm/include/vars.inc")).read())}
    for k, mapas in VARS.items():
        if quarta(k, mapas):
            out.append((40000 + vars_[k], k, ", ".join(sorted(os.path.basename(f) for f in uses[k]))))
    pool.uses = uses                                     # para a checagem das ja reservadas
    pool.alc = alc
    flags.update(vars_)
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
    free = [k for _, k, _ in cands if k not in used and k.startswith("FLAG_")]
    for n in new_names:
        if "=" in n:                                     # escolha explicita (quarta faixa, variaveis)
            n, h = n.split("=", 1)
            if n not in alloc:
                if h not in ok or h in used:
                    raise SystemExit(f"{n}: {h} nao esta livre (fora das faixas ou ja reservada)")
                alloc[n] = h; used.add(h)
                if h in free:
                    free.remove(h)
            continue
        if n.startswith("VAR_"):
            raise SystemExit(f"{n}: variavel so com escolha explicita (VAR_HT_X=VAR_DO_HGSS)")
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
