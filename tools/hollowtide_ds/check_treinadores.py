#!/usr/bin/env python3
"""Conferencia dos treinadores na ROM final (23/12; o Jared do ginasio do Tchum lutava com o time do Otto, Nv. 42/44).

Le da ROM: os headers de Lunia (qa_encontros.headers_de_lunia: celulas do desenho e interiores alcancaveis pelos
warps), os treinadores de cada header (objetos com script de treinador, 3000+, e `trainer_battle` nos scripts locais,
como os lideres), a classe (a/0/5/5) e os niveis (a/0/5/6: um arquivo por treinador, o nivel em +2 de cada Pokemon).
Acusa:
 1. a mesma vaga de treinador em dois lugares de Lunia (o mesmo objeto repetido na mesma posicao de mundo, como nas
    divisas, nao conta; objetos do HGSS escondidos com FLAG_GOT_TRAINER_CARD tambem nao);
 2. num header, um treinador comum com nivel maximo acima do maximo do lider/Elite/campeao do mesmo header, ou mais de
    6 niveis acima do maior nivel dos outros treinadores comuns do header.
Uso: check_treinadores.py ROM   (HG: variavel de ambiente, para os nomes dos mapas e das classes)
Sai com codigo 1 se acusar algo.
"""
import os, re, struct, sys
sys.path.insert(0, os.path.dirname(__file__))

HG = os.environ.get("HG", "")
TRAINER_BATTLE = struct.pack("<H", 213)
STD_NPC_TRAINER = 3000                                   # script de objeto = 3000 + treinador - 1
FLAG_GOT_TRAINER_CARD = 284                              # objeto escondido pelo eventos_gba.py (esconder): nunca aparece


def main(rom):
    import ndspy.rom, ndspy.narc
    from hgss_catalog import HDR
    from qa_encontros import headers_de_lunia
    r = ndspy.rom.NintendoDSRom.fromFile(rom)
    a9 = r.loadArm9()
    sec = next(x for x in a9.sections if x.ramAddress <= HDR < x.ramAddress + len(x.data))
    b = HDR - sec.ramAddress
    evs = ndspy.narc.NARC(r.getFileByName("a/0/3/2")).files
    scr = ndspy.narc.NARC(r.getFileByName("a/0/1/2")).files
    trdata = ndspy.narc.NARC(r.getFileByName("a/0/5/5")).files
    trpoke = ndspy.narc.NARC(r.getFileByName("a/0/5/6")).files
    nomes = {}
    if HG:
        nomes = {int(v): k for k, v in re.findall(r"\.equ\s+(MAP_\w+)\s*,\s*(\d+)", open(f"{HG}/asm/include/maps.inc").read())}
        classes = {int(v): k for k, v in re.findall(r"#define\s+(TRAINERCLASS_\w+)\s+(\d+)", open(f"{HG}/include/constants/trainerclass.h").read())}
    else:
        classes = {}
    chefe = lambda t: any(k in classes.get(struct.unpack_from("<H", trdata[t], 1)[0], "") for k in ("LEADER", "ELITE", "CHAMPION"))

    def niveis(t):
        n = trdata[t][3]
        f = trpoke[t]
        if not n or not f:
            return []
        tam = len(f) // n
        return [struct.unpack_from("<H", f, k * tam + 2)[0] for k in range(n)]

    lunia = headers_de_lunia(rom)[0]
    usos = {}                                            # treinador -> {(header, posicao de mundo ou None)}
    por_header = {}
    for h in sorted(lunia):
        ev = struct.unpack_from("<H", sec.data, b + 24 * h + 16)[0]
        sc = struct.unpack_from("<H", sec.data, b + 24 * h + 8)[0]
        externo = struct.unpack_from("<H", sec.data, b + 24 * h + 4)[0] == 0
        ts = set()
        if ev < len(evs):
            e = evs[ev]
            p = 4 + struct.unpack_from("<I", e, 0)[0] * 0x14
            for i in range(struct.unpack_from("<I", e, p)[0]):
                o = struct.unpack_from("<10H2h2Hi", e, p + 4 + 0x20 * i)
                if STD_NPC_TRAINER <= o[5] < STD_NPC_TRAINER + len(trdata) and o[4] != FLAG_GOT_TRAINER_CARD:
                    t = o[5] - STD_NPC_TRAINER + 1
                    ts.add(t)
                    usos.setdefault(t, set()).add((h, (o[12], o[13]) if externo else None))
        if sc < len(scr):
            s = scr[sc]
            i = s.find(TRAINER_BATTLE)
            while i >= 0:
                if i % 2 == 0 and i + 8 <= len(s):
                    t = struct.unpack_from("<H", s, i + 2)[0]
                    if 400 <= t < len(trdata) and niveis(t):
                        ts.add(t)
                        usos.setdefault(t, set()).add((h, None))
                i = s.find(TRAINER_BATTLE, i + 1)
        if ts:
            por_header[h] = ts
    acusa = []
    for t, us in sorted(usos.items()):
        hs = {h for h, _ in us}
        if len(hs) < 2:
            continue
        pos = {xz for _, xz in us}
        if len(pos) == 1 and None not in pos:            # o mesmo objeto nas duas zonas de uma divisa
            continue
        acusa.append(f"vaga {t} em {len(hs)} headers: " + ", ".join(f"{h} {nomes.get(h, '')}" for h in sorted(hs)))
    for h, ts in sorted(por_header.items()):
        mx = {t: max(niveis(t)) for t in ts if niveis(t)}
        chefes = [t for t in mx if chefe(t)]
        comuns = [t for t in mx if not chefe(t)]
        lim_chefe = max((mx[t] for t in chefes), default=None)
        for t in comuns:
            outros = [mx[u] for u in comuns if u != t]
            if lim_chefe is not None and mx[t] > lim_chefe:
                acusa.append(f"header {h} {nomes.get(h, '')}: treinador {t} Nv. {mx[t]} acima do lider (Nv. {lim_chefe})")
            elif outros and mx[t] > max(outros) + 6:
                acusa.append(f"header {h} {nomes.get(h, '')}: treinador {t} Nv. {mx[t]}, mais de 6 acima dos outros "
                             f"(maximo {max(outros)})")
    print(f"{len(por_header)} headers de Lunia com treinadores, {len(usos)} vagas")
    for a in acusa:
        print("ACUSA", a)
    print(f"RESULTADO check_treinadores: {'ok' if not acusa else 'FALHOU'}")
    return not acusa


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
