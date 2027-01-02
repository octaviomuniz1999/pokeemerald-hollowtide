#!/usr/bin/env python3
"""Encontros selvagens nos mapas de Lunia (23/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC
do quarto, como no qa_storm2). Em cada caso o jogador vai a um tile de mato alto (coordenada de mundo; o header sai
da matriz) e anda de um lado para o outro ate comecar uma luta; a especie e o nivel do adversario (memoria da
batalha) tem de estar na tabela de grama do GBA daquele mapa.
Casos: Ferralia (os dois canteiros, header de Goldenrod com a tabela 45 nova), a faixa da Route 10 nas celulas de
Voltara (header de Saffron com a tabela da Route 19), e a Route 1 (R29, sem mudanca) como controle.
Pillarton (header da Route 11, tabela 121 = a do GBA): surf na represa; o Tyranitar da prova recebe Surf por comando
de script antes do warp (o jogo nao entrega o Surf; aqui e so para chegar na agua); a especie e o nivel tem de estar
nos water_mons do GBA. O mato da Route 6 nas celulas de Pillarton e de Serenia da os Pokemon da Route 6 do GBA.
Pesca de verdade com a Super Rod pelo Y (pesca()): Pillarton da Pokemon da pesca do GBA; Dawnmere (taxa 0) so da
"Not even a nibble" e o jogo segue. confere_headers(): todo header alcancavel em Lunia com selvagens usa uma tabela de
map_bindings.json (nenhuma tabela do HGSS vazando). Antes dos casos, o narc a/0/3/7 da ROM e conferido contra o
GBA em todas as tabelas de map_bindings.json (taxas, niveis, especies de manha/dia/noite, surf e as tres varas).
confere_vazios(): nenhuma vaga com taxa ligada pode dar Pokemon vazio, nem pelas trocas do HeartGold (peixe da noite,
radio, enxames), lidas do codigo da ROM (overlay 2).
Hora fixa por faketime: 13h; com --noite, 21h, com os mesmos casos e mais a pesca de NOITE (Super e Good Rod em tres mapas,
varias fisgadas; nas primeiras a vaga que o HeartGold troca a noite e forcada). Em toda fisgada as cinco vagas da memoria
tem de ser as do GBA.
Uso: qa_encontros.py ROM ESTADO_DO_QUARTO PASTA [--noite [--so-pesca]] | --confere ROM   (HG_ENGINE: variavel HG)
"""
import json, os, re, shutil, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_storm2 import Teste, tabela_gba
from qa_liga2 import REPO, HG
from qa_cap1 import walk, advance

# (nome, (x, z) de mundo, ida, volta, mapa do GBA)
CASOS = [("ferralia_oeste", (189, 502), "RIGHT", "LEFT", "MAP_PALM_FERRALIA"),
         ("ferralia_leste", (213, 502), "RIGHT", "LEFT", "MAP_PALM_FERRALIA"),
         ("route10_faixa_voltara", (265, 84), "RIGHT", "LEFT", "MAP_PALM_ROUTE10"),
         ("route6_celula_pillarton", (125, 407), "RIGHT", "LEFT", "MAP_PALM_ROUTE06"),
         ("route6_celula_serenia", (168, 408), "RIGHT", "LEFT", "MAP_PALM_ROUTE06"),
         ("controle_route1", (102, 69), "RIGHT", "LEFT", "MAP_ROUTE101")]


def caso(s, nome, xz, ida, volta, gba):
    especies, lmin, lmax = tabela_gba(gba)
    wx, wz = xz
    h = s.v.hdr(wx, wz)
    s.ir(h, wx, wz)
    d = s.d
    chegou = d.where()
    d.wait(30)
    s.foto(f"campo_{nome}")

    def alvo(r):
        for sp in especies:
            i = r.find(struct.pack("<H", sp))
            while i >= 0:
                if i + 0x70 < len(r) and lmin <= r[i + 0x34] <= lmax:
                    hp, mx = struct.unpack_from("<iI", r, i + 0x4C)
                    mv = struct.unpack_from("<4H", r, i + 0x0C)
                    if 0 < mx < 1000 and 0 <= hp <= mx and all(m < 1000 for m in mv) and mv[0]:
                        yield i, (sp, r[i + 0x34])
                i = r.find(struct.pack("<H", sp), i + 1)
    houve, passos = False, 0
    for k in range(200):
        walk(d, [ida if k % 2 == 0 else volta]); d.wait(6)
        passos += 1
        if not d.top_is_field():
            houve = True
            break
    d.wait(420)                                     # a transicao escurece a tela; a foto sai com o adversario na tela
    s.foto(f"selvagem_{nome}")
    achado = set()
    if houve:
        _, achado = s.luta(alvo)
        advance(d, 6); d.wait(60)
    s.confere(f"selvagem_{nome}", houve and len(achado) >= 1,
              f"header {h}, chegada {chegou}, {passos} passos, {sorted(achado)} (tabela {gba}: Nv {lmin}-{lmax})")


def agua_gba(mapa):
    sp = {k: int(v) for k, v in re.findall(r"#define\s+(SPECIES_\w+)\s+(\d+)", open(os.path.join(HG, "include/constants/species.h")).read())}
    j = json.load(open(os.path.join(REPO, "src/data/wild_encounters.json")))
    for g in j["wild_encounter_groups"]:
        for e in g["encounters"]:
            if e.get("map") == mapa:
                ms = e["water_mons"]["mons"]
                return {sp[m["species"]] for m in ms}, min(m["min_level"] for m in ms), max(m["max_level"] for m in ms)


def alvo_de(especies, lmin, lmax):
    def alvo(r):
        for sp in especies:
            i = r.find(struct.pack("<H", sp))
            while i >= 0:
                if i + 0x70 < len(r) and lmin <= r[i + 0x34] <= lmax:
                    hp, mx = struct.unpack_from("<iI", r, i + 0x4C)
                    mv = struct.unpack_from("<4H", r, i + 0x0C)
                    if 0 < mx < 1000 and 0 <= hp <= mx and all(m < 1000 for m in mv) and mv[0]:
                        yield i, (sp, r[i + 0x34])
                i = r.find(struct.pack("<H", sp), i + 1)
    return alvo


# Surf no Tyranitar da prova (ultimo do time): get_party_count 8004; subvar 8004, 1; set_mon_move 8004, 1, MOVE_SURF
SURF = struct.pack("<2H", 332, 0x8004) + struct.pack("<3H", 40, 0x8004, 1) + struct.pack("<4H", 139, 0x8004, 1, 57)


def surf_pillarton(s, nome="surf_pillarton", xz=(71, 388)):
    especies, lmin, lmax = agua_gba("MAP_PALM_PILLARTON")
    d = s.d
    wx, wz = xz
    h = s.v.hdr(wx, wz)
    s.ir(h, wx, wz, cod=SURF, lado=3)               # de frente para a agua (leste)
    chegou = d.where()
    d.press("A", 4, 60)
    for _ in range(12):                              # "The water is dyed a deep blue..." / "Want to use Surf?"
        d.wait(40)
        if d.box_visible():
            s.foto(f"{nome}_pergunta")
            d.press("A", 4, 40)
    d.wait(240)
    na_agua = d.where()
    s.foto(f"{nome}_na_agua")
    houve, passos = False, 0
    for k in range(200):
        walk(d, ["RIGHT" if k % 2 == 0 else "LEFT"]); d.wait(6)
        passos += 1
        if not d.top_is_field():
            houve = True
            break
    d.wait(420)
    s.foto(f"selvagem_{nome}")
    achado = set()
    if houve:
        _, achado = s.luta(alvo_de(especies, lmin, lmax))
        advance(d, 6); d.wait(60)
    s.confere(f"selvagem_{nome}", houve and len(achado) >= 1 and na_agua and na_agua[1] > wx,
              f"header {h}, chegada {chegou}, na agua {na_agua}, {passos} passos, {sorted(achado)} "
              f"(water_mons do GBA: Nv {lmin}-{lmax})")


OLD_MAP, GOOD_MAP, SUPER_MAP = [0, 1, 0, 0, 0], [2, 3, 4, 2, 2], [5, 6, 7, 8, 9]   # vagas de pesca do GBA


def especies():
    """SPECIES_* -> numero, com as formas (SPECIES_X_HISUIAN = (SPECIES_HISUIAN_REGIONAL_START + 9)) resolvidas, e os
    nomes do GBA (_HISUI, _ALOLA...) pela regra do convert_encounters.species_c."""
    from convert_encounters import species_c
    defs = dict(re.findall(r"#define\s+(\w+)\s+([^\n]*?)\s*(?://[^\n]*)?$", open(os.path.join(HG, "include/constants/species.h")).read(), re.M))
    val = {}
    def v(n, prof=0):
        if n not in val:
            ex = re.sub(r"[A-Za-z_]\w*", lambda m: str(v(m.group(0), prof + 1)), defs[n])
            val[n] = int(eval(ex))
        return val[n]
    nomes = {k for k in defs if k.startswith("SPECIES_")}
    class Sp(dict):
        def __missing__(self, k):
            return v(species_c(nomes, k))
    return Sp()


def confere_narc(rom):
    """Cada tabela de map_bindings.json no narc da ROM = a conversao do GBA (include/encounter.h)."""
    import ndspy.rom, ndspy.narc
    files = ndspy.narc.NARC(ndspy.rom.NintendoDSRom.fromFile(rom).getFileByName("a/0/3/7")).files
    sp = especies()
    ids = {k: int(v) for k, v in re.findall(r"(ENCDATA_\w+)\s*=\s*(\d+)", open(os.path.join(HG, "include/constants/encounter_tables.h")).read())}
    j = json.load(open(os.path.join(REPO, "src/data/wild_encounters.json")))
    gba = {e["map"]: e for g in j["wild_encounter_groups"] if g.get("label") == "gWildMonHeaders" for e in g["encounters"]}
    bind = json.load(open(os.path.join(REPO, "hollowtide_ds/data/map_bindings.json")))
    ok = True
    for mapa in gba:                                 # toda tabela do GBA de Lunia esta no DS, ou tem um porque
        if (mapa.startswith("MAP_PALM_") or mapa in ("MAP_ROUTE101", "MAP_EVER_GRANDE_CITY")) and mapa not in bind:
            just = GBA_FORA.get(mapa)
            ok &= bool(just)
            print(f"{'gba_fora_' + mapa:40} {'justificado: ' + just if just else 'FALHOU: tabela do GBA fora do DS'}")
    for mapa, bnd in bind.items():
        if not isinstance(bnd, dict) or "encdata" not in bnd:
            continue
        encs = bnd["encdata"] if isinstance(bnd["encdata"], list) else [bnd["encdata"]]
        e = dict(gba.get(mapa, {}))                  # sem tabela no GBA: tudo zerado
        if bnd.get("grama_de"):
            e["land_mons"] = gba[bnd["grama_de"]]["land_mons"]
        for enc in encs:
            ok &= confere_uma(files[ids[enc]], e, sp, mapa, enc)
    return ok


def headers_de_lunia(rom):
    """Headers alcancaveis andando em Lunia: os das celulas do desenho e, pelos warps, os interiores. Nas celulas, um
    warp so conta se estiver dentro do desenho e num tile que nao seja so bloqueio (0x8000: telhado, onde o
    eventos_gba.py poe os warps de HGSS sem par); porta (0x8069), seta e escada contam. Devolve {header: origem}."""
    import ndspy.rom, ndspy.narc
    from matrix import Matrix
    from land_data import Land
    from hgss_catalog import HDR
    import lunia_mundo as L
    r = ndspy.rom.NintendoDSRom.fromFile(rom)
    a9 = r.loadArm9()
    sec = next(x for x in a9.sections if x.ramAddress <= HDR < x.ramAddress + len(x.data))
    b = HDR - sec.ramAddress
    evs = ndspy.narc.NARC(r.getFileByName("a/0/3/2")).files
    m = Matrix(ndspy.narc.NARC(r.getFileByName("a/0/4/1")).files[0])
    lands = ndspy.narc.NARC(r.getFileByName("a/0/6/5")).files
    cells = set(L.CELLS)
    cache = {}

    def perm(x, z):
        c = (x // 32, z // 32)
        if c not in cache:
            cache[c] = Land(lands[m.land[c[1] * m.w + c[0]]]).perms
        return cache[c][(z % 32) * 32 + x % 32]

    def warps(h):
        ev = struct.unpack_from("<H", sec.data, b + 24 * h + 16)[0]
        if ev >= len(evs):
            return []
        e, p = evs[ev], 0
        for size in (0x14, 0x20):
            p += 4 + struct.unpack_from("<I", e, p)[0] * size
        return [struct.unpack_from("<4H", e, p + 4 + 12 * i)[:3] for i in range(struct.unpack_from("<I", e, p)[0])]
    fora = {m.headers[cz * m.w + cx] for cx, cz in cells}
    vistos = {h: "celula" for h in fora}
    fila = list(fora)
    while fila:
        h = fila.pop()
        externo = struct.unpack_from("<H", sec.data, b + 24 * h + 4)[0] == 0      # matriz 0 = o mundo
        for x, z, dest in warps(h):
            if externo and ((x // 32, z // 32) not in cells or perm(x, z) == 0x8000):
                continue
            if dest < N_HEADERS and dest not in vistos:            # 0xFFF/0xFFFF: "voltar ao mapa anterior"
                vistos[dest] = f"{h} ({x},{z})"
                fila.append(dest)
    return vistos, (lambda h: sec.data[b + 24 * h])


N_HEADERS = 540                                              # MAP_* do HeartGold (asm/include/maps.inc)
# headers de Lunia com tabela que nao vem do GBA, mas sem efeito no jogo (com o porque); hoje nenhum
JUSTIFICADOS = {}
# tabelas do GBA que nao estao no DS, com o porque (DECISOES)
GBA_FORA = {"MAP_EVER_GRANDE_CITY": "a agua de Ever Grande fica na parte baixa, fora do jogo; a ilha da Liga nao tem agua (09/12)",
            "MAP_PALM_ROUTE14": "a Route 14 ainda nao esta no desenho do DS",
            "MAP_PALM_ROUTE15": "a Route 15 ainda nao esta no desenho do DS"}


# trocas de vaga do HeartGold: (nome, funcao no overlay 2, taxa, campo copiado, vagas trocadas). Campo e vagas em bytes do registro
# de 196 (include/encounter.h). O jogo troca mesmo com o campo vazio
CAPIM = [20, 44, 68]
TROCAS = [("noite_good_rod", 0x02246AD4, 4, 192, [148 + 4 * 3 + 2]), ("noite_super_rod", 0x02246AD4, 5, 192, [168 + 4 + 2])]
for _nome, _c in (("hoenn", 92), ("sinnoh", 96)):
    TROCAS += [(f"radio_{_nome}_{_k}", 0x02246B00, 0, _c + 2 * _k, [_p + 2 * (2 + 2 * _k + _v) for _p in CAPIM for _v in (0, 1)])
               for _k in (0, 1)]
TROCAS += [("enxame_capim", 0x02246B58, 0, 188, [_p + 2 * _v for _p in CAPIM for _v in (0, 1)]),
           ("enxame_surf", 0x02246B9C, 1, 190, [102]),
           ("enxame_old_rod", 0x02246BD8, 3, 194, [128 + 4 * 2 + 2]),
           ("enxame_good_rod", 0x02246BD8, 4, 194, [148 + 4 * _v + 2 for _v in (0, 2, 3)]),
           ("enxame_super_rod", 0x02246BD8, 5, 194, [168 + 4 * _v + 2 for _v in range(5)])]
BX_LR = 0x4770


def confere_vazios(rom):
    """Nenhum campo que o jogo possa usar numa tabela de Lunia da Pokemon vazio: as vagas normais de toda taxa ligada e, para
    cada troca ainda ativa no codigo (a funcao nao comeca com bx lr), o campo que ela copia. Troca ativa tambem nao pode mudar
    a especie da vaga (selvagens iguais a qualquer hora); troca desligada tem de ter o campo zerado (a Area da Pokedex o le)."""
    import ndspy.rom, ndspy.narc
    r = ndspy.rom.NintendoDSRom.fromFile(rom)
    files = ndspy.narc.NARC(r.getFileByName("a/0/3/7")).files
    ov = r.loadArm9Overlays([2])[2]
    ativa = {f: struct.unpack_from("<H", ov.data, f - ov.ramAddress)[0] != BX_LR for _, f, *_ in TROCAS}
    vistos, tabela = headers_de_lunia(rom)
    usadas = {}
    for h in sorted(vistos):
        t = tabela(h)
        if t != 255 and t < len(files) and any(files[t][:6]):
            usadas.setdefault(t, []).append(h)
    u16 = lambda b, o: struct.unpack_from("<H", b, o)[0]
    erros = 0
    for t, hs in sorted(usadas.items()):
        b, falhas = files[t], []
        vagas = [(0, f"capim_{p}_{v}", o + 2 * v, 8 + v) for p, o in zip(("manha", "dia", "noite"), CAPIM) for v in range(12)]
        for taxa, nome, o, n in ((1, "surf", 100, 5), (2, "pedra", 120, 2), (3, "old_rod", 128, 5), (4, "good_rod", 148, 5), (5, "super_rod", 168, 5)):
            vagas += [(taxa, f"{nome}_{v}", o + 4 * v + 2, o + 4 * v) for v in range(n)]
        falhas += [nome for taxa, nome, o, nv in vagas if b[taxa] and not (u16(b, o) and b[nv])]
        for nome, f, taxa, campo, onde in TROCAS:
            if not b[taxa]:
                continue
            e = u16(b, campo)
            if ativa[f] and not e:
                falhas.append(f"{nome} (vazio)")
            elif ativa[f] and any(u16(b, o) != e for o in onde):
                falhas.append(f"{nome} (especie diferente)")
            elif not ativa[f] and e:
                falhas.append(f"{nome} (campo sem uso preenchido)")
        erros += bool(falhas)
        if falhas:
            print(f"{'vazio_tabela_' + str(t):40} headers {hs} {falhas} FALHOU")
    print(f"{'vazios':40} {len(usadas)} tabelas, trocas ativas: {sorted(hex(f) for f, a in ativa.items() if a) or 'nenhuma'} "
          f"{'ok' if not erros else 'FALHOU'}")
    return not erros


def confere_headers(rom):
    """Todo header alcancavel em Lunia com alguma taxa > 0 tem de usar uma tabela de map_bindings.json (as do GBA, ou
    zeradas / com grama emprestada); senao e Pokemon do HGSS vazando."""
    import ndspy.rom, ndspy.narc
    files = ndspy.narc.NARC(ndspy.rom.NintendoDSRom.fromFile(rom).getFileByName("a/0/3/7")).files
    ids = {k: int(v) for k, v in re.findall(r"(ENCDATA_\w+)\s*=\s*(\d+)", open(os.path.join(HG, "include/constants/encounter_tables.h")).read())}
    nomes = {int(v): k for k, v in re.findall(r"\.equ\s+(MAP_\w+)\s*,\s*(\d+)", open(os.path.join(HG, "asm/include/maps.inc")).read())}
    bind = json.load(open(os.path.join(REPO, "hollowtide_ds/data/map_bindings.json")))
    do_gba = set()
    for v in bind.values():
        if isinstance(v, dict) and v.get("encdata"):
            do_gba |= {ids[x] for x in (v["encdata"] if isinstance(v["encdata"], list) else [v["encdata"]])}
    vistos, tabela = headers_de_lunia(rom)
    ok, n = True, 0
    for h in sorted(vistos):
        t = tabela(h)
        if t == 255 or t >= len(files):
            continue
        taxas = tuple(files[t][:6])
        if not any(taxas):
            continue
        n += 1
        if t in do_gba:
            continue
        just = JUSTIFICADOS.get(h)
        ok &= bool(just)
        print(f"{'header_' + str(h):40} {nomes.get(h, h)} tabela {t} taxas {taxas} (de {vistos[h]}) "
              f"{'justificado: ' + just if just else 'FALHOU: tabela do HGSS'}")
    print(f"{'headers_de_lunia':40} {len(vistos)} alcancaveis, {n} com selvagens {'ok' if ok else 'FALHOU'}")
    return ok


def confere_uma(b, e, sp, mapa, enc):
    if True:
        rate = lambda k: e.get(k, {}).get("encounter_rate", 0)
        land = e.get("land_mons", {}).get("mons", []); water = e.get("water_mons", {}).get("mons", [])
        fish = e.get("fishing_mons", {}).get("mons", [])
        slot = lambda k: struct.unpack_from("<BBH", b, 100 + 4 * k)
        falhas = []
        if tuple(b[:6]) != (rate("land_mons"), rate("water_mons"), 0, rate("fishing_mons"), rate("fishing_mons"), rate("fishing_mons")):
            falhas.append(f"taxas {tuple(b[:6])}")
        if land:
            esp = [sp[m["species"]] for m in land]
            if list(b[8:20]) != [(m["min_level"] + m["max_level"] + 1) // 2 for m in land]:
                falhas.append(f"niveis {list(b[8:20])}")
            if not (list(struct.unpack_from("<12H", b, 20)) == list(struct.unpack_from("<12H", b, 44))
                    == list(struct.unpack_from("<12H", b, 68)) == esp):
                falhas.append("especies de terra")
        if water and [slot(k) for k in range(5)] != [(m["min_level"], m["max_level"], sp[m["species"]]) for m in water]:
            falhas.append("surf")
        for nome, base, idx in (("velha", 7, OLD_MAP), ("boa", 12, GOOD_MAP), ("super", 17, SUPER_MAP)):
            if fish and [slot(base + k) for k in range(5)] != [(fish[i]["min_level"], fish[i]["max_level"], sp[fish[i]["species"]]) for i in idx]:
                falhas.append(f"vara {nome}")
        print(f"{'narc_' + mapa:40} {enc} {tuple(b[:6])} {falhas or ''} {'ok' if not falhas else 'FALHOU'}")
        return not falhas


def vagas_gba(mapa, vagas):
    """As cinco especies da vara, na ordem das vagas do DS."""
    sp = especies()
    j = json.load(open(os.path.join(REPO, "src/data/wild_encounters.json")))
    e = next(e for g in j["wild_encounter_groups"] for e in g["encounters"] if e.get("map") == mapa)
    return [sp[e["fishing_mons"]["mons"][i]["species"]] for i in vagas]


def pesca_gba(mapa, vagas=SUPER_MAP):
    sp = especies()
    j = json.load(open(os.path.join(REPO, "src/data/wild_encounters.json")))
    for g in j["wild_encounter_groups"]:
        for e in g["encounters"]:
            if e.get("map") == mapa:
                ms = [e["fishing_mons"]["mons"][i] for i in vagas]          # a Super Rod usa as vagas 5-9
                return {sp[m["species"]] for m in ms}, min(m["min_level"] for m in ms), max(m["max_level"] for m in ms)


GOOD_ROD, SUPER_ROD, FLAG_GOT_BAG, GET_REG1 = 446, 447, 283, 0x020781C4    # GET_REG1: Bag_GetRegisteredItemSlot1 (gancho do hg-engine)
OFS_REG = 0x988                                             # BAG_DATA.registeredItems (bag.o do hg-engine montado)
# no sorteio da pesca (overlay 2), logo depois de EncounterSlot_WildMonSlotRoll_Fishing: r0 = vaga, r4 = as 5 vagas {u32 especie; u16 max, min}
SORTEIO_PESCA = 0x02247CD0


def cod_vara(item):
    """giveitem ITEM_*_ROD, 1, VAR_SPECIAL_RESULT; setflag FLAG_GOT_BAG (o Y so funciona com a bolsa)"""
    return struct.pack("<4H", 125, item, 1, 0x800C) + struct.pack("<2H", 30, FLAG_GOT_BAG)


def pesca(s, nome, xz, lado, mapa_gba, lances=15, vara=SUPER_ROD, vagas=SUPER_MAP, fisgadas=1, forca=None, forcadas=1):
    """Pesca de verdade: a prova da a Super Rod e a bolsa (comandos de script antes do warp); a vara vai para o Y como
    pelo REGISTER da bolsa (registeredItems[0] do BAG_DATA, cujo endereco sai do gancho em
    Bag_GetRegisteredItemSlot1 ao apertar o Y uma vez sem nada registrado). Cada lance: Y, espera o "!" sobre o
    jogador (mudanca na regiao da cabeca depois da animacao de lancar) e aperta A. mapa_gba None = taxa 0: todos os
    lances tem de acabar em "Not even a nibble" (caixa de texto, sem "!", sem luta) e o jogo segue (anda depois).
    fisgadas: quantas lutas seguidas (lances e o limite de cada uma); nas primeiras `forcadas`, a vaga sorteada e `forca`."""
    d, mem = s.d, s.d.emu.memory
    wx, wz = xz
    h = s.v.hdr(wx, wz)
    s.ir(h, wx, wz, cod=cod_vara(vara), lado=lado)
    chegou = d.where()
    bags = []
    mem.register_exec(GET_REG1, lambda a, n: bags.append(mem.register_arm9.r0))
    d.press("Y", 10, 60)                                     # "A Key Item in the Bag can be assigned..."
    for _ in range(6):
        if d.box_visible():
            d.press("A", 4, 30)
        d.wait(20)
    mem.register_exec(GET_REG1, None)
    if not bags:
        s.confere(f"{nome}", False, "o Y nao leu a bolsa"); return
    mem.write_short(bags[-1] + OFS_REG, vara)
    d.wait(30)
    mordidas = caixas = luta = total = 0
    lutas, sorteios = [], []                                 # [(lances, achado)], [(vaga, especies das 5 vagas)]
    alvo = alvo_de(*pesca_gba(mapa_gba, vagas)) if mapa_gba else None

    def sorteio(a, n):
        r4 = mem.register_arm9.r4
        if not 0x027E0000 <= r4 < 0x027E4000:                # as vagas ficam na pilha (DTCM)
            return
        if forca is not None and len(lutas) < forcadas:
            mem.register_arm9.r0 = forca
        sorteios.append((mem.register_arm9.r0, [mem.unsigned.read_long(r4 + 8 * k) for k in range(5)]))
    for n in range(fisgadas):
        luta, achado = 0, set()
        sufixo = f"_{n + 1}" if fisgadas > 1 else ""
        mem.register_exec(SORTEIO_PESCA, sorteio)
        for lance in range(lances):
            total += 1
            d.press("Y", 10, 2)
            ant, mordeu = None, False
            for k in range(150):
                d.wait(3)
                im = d.emu.screenshot()
                if not d.top_is_field():
                    luta = 1; break
                if d.box_visible(im):
                    caixas += 1
                    if total == 1:
                        d.wait(60)                           # a frase inteira na foto
                        s.foto(f"{nome}_nada")
                    break
                cab = im.crop((112, 56, 144, 84)).tobytes()
                if ant is not None and k > 12 and not mordeu and sum(a != b for a, b in zip(cab, ant)) > 150:
                    mordeu = True; mordidas += 1
                    s.foto(f"{nome}_mordida")
                    d.press("A", 4, 2)
                ant = cab
            if luta:
                break
            for _ in range(4):                               # fecha a caixa
                if d.box_visible():
                    d.press("A", 4, 30)
                d.wait(15)
        mem.register_exec(SORTEIO_PESCA, None)               # na batalha outro overlay usa este endereco
        if not luta:
            break
        d.wait(420)
        s.foto(f"selvagem_{nome}{sufixo}")
        if alvo:
            _, achado = s.luta(alvo)
        advance(d, 6); d.wait(60)
        lutas.append((lance + 1, sorted(achado)))
    anda = False                                             # o jogo segue: o jogador anda depois de pescar
    for lado_livre in ("LEFT", "DOWN", "UP"):
        antes = d.where()
        walk(d, [lado_livre]); d.wait(20)
        depois = d.where()
        if depois and antes and depois[1:] != antes[1:]:
            anda = True; break
    if mapa_gba:
        certo = vagas_gba(mapa_gba, vagas)
        ok = len(lutas) == fisgadas and all(a for _, a in lutas) and anda
        ok &= len(sorteios) == fisgadas and all(v == certo for _, v in sorteios)
        ok &= all(certo[v] in {a[0] for a in ach} for (v, _), (_, ach) in zip(sorteios, lutas))
        extra = (f"{len(lutas)}/{fisgadas} lutas (lances, adversario) {lutas}, vagas sorteadas {[v for v, _ in sorteios]}, "
                 f"na memoria {sorted({tuple(v) for _, v in sorteios})}, no GBA {certo}")
    else:
        ok = not luta and mordidas == 0 and caixas == lances and anda
        extra = f"{lances} lances, {caixas} \"Not even a nibble\", {mordidas} mordidas, luta={bool(luta)}"
    s.confere(nome, ok, f"header {h}, chegada {chegou}, {extra}, anda depois: {anda}")


# pesca de noite: (nome, (x, z) de mundo de frente para a agua a leste, mapa do GBA)
NOITE = [("pillarton", (71, 388), "MAP_PALM_PILLARTON"), ("tidemouth", (279, 138), "MAP_PALM_TIDEMOUTH"),
         ("route7", (199, 337), "MAP_PALM_ROUTE07")]


def main(rom, estado, pasta, noite=False, so_pesca=False):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    s = Teste(v, pasta, rom)
    s.ok &= confere_narc(rom)
    s.ok &= confere_headers(rom)
    s.ok &= confere_vazios(rom)
    if not so_pesca:
        for c in CASOS:
            caso(s, *c)
        surf_pillarton(s)
        pesca(s, "pesca_pillarton", (71, 388), 3, "MAP_PALM_PILLARTON")
        pesca(s, "pesca_pillarton_good", (71, 388), 3, "MAP_PALM_PILLARTON", vara=GOOD_ROD, vagas=GOOD_MAP)
        pesca(s, "pesca_dawnmere", (84, 26), 3, None)
    if noite:                                                # a vaga que o HeartGold troca a noite: 1 na Super Rod, 3 na Good Rod
        for nome, xz, mapa in NOITE:
            pesca(s, f"noite_{nome}_super", xz, 3, mapa, fisgadas=5, forca=1, forcadas=2)
            pesca(s, f"noite_{nome}_good", xz, 3, mapa, vara=GOOD_ROD, vagas=GOOD_MAP, fisgadas=3, forca=3)
    print(f"RESULTADO qa_encontros{' noite' if noite else ''}: {'ok' if s.ok else 'FALHOU'}")
    return s.ok


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if "--confere" in sys.argv:                              # so as tabelas e o codigo da ROM, sem emulador
        ok = all([confere_narc(a[0]), confere_headers(a[0]), confere_vazios(a[0])])
        print(f"RESULTADO qa_encontros confere: {'ok' if ok else 'FALHOU'}")
        sys.exit(0 if ok else 1)
    noite = "--noite" in sys.argv
    if "FAKETIME" not in os.environ:
        if not shutil.which("faketime"):
            sys.exit("falta o faketime: a pesca muda com a hora")
        os.execvp("faketime", ["faketime", "-f", f"@2026-11-25 {21 if noite else 13}:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*a[:3], noite=noite, so_pesca="--so-pesca" in sys.argv) else 1)
