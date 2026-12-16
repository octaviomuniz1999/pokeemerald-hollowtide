#!/usr/bin/env python3
"""Pontos de Voar (Fly) do HeartGold (tabela de spawns no arm9) — edicao por JSON depois do build.

O hg-engine nao tem fonte para a tabela. Ela fica em 0x020F9E80, 30 entradas de 18 bytes, na ordem de SPAWN_* menos 1
(asm/include/spawns.inc; SPAWN_INDIGO = 22 -> entrada 21):
  u16 flag?, u16 mapa do Centro (volta ao desmaiar), u8 x, u8 y no Centro,
  u16 mapa, u16 x, u16 z (chegada do Voar), u16 mapa, u16 x, u16 z (o mesmo lugar nas entradas de cidade).
Conferido na ROM base: Indigo = (777, MAP_T10R0101, 6, 21, MAP_T10 912 201, MAP_T10 912 201), um tile abaixo da porta
da Liga do HGSS (912,200). As coordenadas sao de mundo (matriz 0), como as dos eventos.
Atencao (16/12): no spawns.inc do hg-engine os nomes 5-8 nao batem com a tabela (entrada 5 = Cianwood/T24,
6 = Goldenrod/T25, 7 = Olivine/T26, 8 = Ecruteak/T27); por isso o apply confere o mapa de cada entrada.
Formato de `voo.json` na pasta de patches (o mapa do Centro nao muda; o 2o trio vai junto com o 1o):
  [{"spawn": "SPAWN_INDIGO", "mapa": "MAP_T10", "x": 62, "z": 306, "_por_que": "..."}, ...]
Uso: voo.py ROM.nds HG_ENGINE voo.json [voo.json ...]  (grava na propria ROM)
     voo.py ROM.nds HG_ENGINE --show                  (mostra a tabela)
"""
import json, os, re, struct, sys
import ndspy.rom

TAB, N, TAM = 0x020F9E80, 30, 18
FMT = "<HHBBHHHHHH"


def _consts(hg):
    sp = {k: int(v) for k, v in re.findall(r"\.equ\s+(SPAWN_\w+)\s*,\s*(\d+)",
                                           open(os.path.join(hg, "asm/include/spawns.inc")).read())}
    mp = {k: int(v) for k, v in re.findall(r"#define\s+(MAP_\w+)\s+(\d+)",
                                           open(os.path.join(hg, "include/constants/maps.h")).read())}
    return sp, mp


def _secao(rom):
    a9 = rom.loadArm9()
    sec = next(s for s in a9.sections if s.ramAddress <= TAB < s.ramAddress + len(s.data))
    return a9, sec


def ler(rom_path):
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    _, sec = _secao(rom)
    return [struct.unpack_from(FMT, sec.data, TAB - sec.ramAddress + TAM * i) for i in range(N)]


def apply(rom_path, hg, json_paths):
    sp, mp = _consts(hg)
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    a9, sec = _secao(rom)
    data = bytearray(sec.data)
    n = 0
    for jp in json_paths:
        for e in json.load(open(jp)):
            i = sp[e["spawn"]] - 1
            off = TAB - sec.ramAddress + TAM * i
            ent = list(struct.unpack_from(FMT, data, off))
            mapa = mp[e["mapa"]]
            assert ent[4] == mapa, f"{e['spawn']}: a entrada {i} e do mapa {ent[4]}, nao {e['mapa']}"
            ent[4:10] = [mapa, e["x"], e["z"], mapa, e["x"], e["z"]]
            struct.pack_into(FMT, data, off, *ent)
            n += 1
    sec.data = bytes(data)
    rom.arm9 = a9.save()
    rom.saveToFile(rom_path)
    print(f"voo: {n} ponto(s) de Voar em {os.path.basename(rom_path)}")


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[3] == "--show":
        for i, e in enumerate(ler(sys.argv[1])):
            print(i + 1, e)
    else:
        apply(sys.argv[1], sys.argv[2], sys.argv[3:])
