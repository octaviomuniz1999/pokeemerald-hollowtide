#!/usr/bin/env python3
"""Campos dos map headers do HeartGold (tabela no arm9, 24 bytes por mapa) — edicao por JSON depois do build.

O hg-engine nao tem fonte para a tabela de headers. Campos: o MAPSEC (byte baixo do u16 em +18: o nome do lugar ao
entrar, no menu e no Pokegear; o byte alto e o estilo da placa e fica como esta) e, desde 18/12, a musica do mapa
(u16 em +12 de dia e +14 de noite; "musica" vale para as duas) e, desde 23/12, a tabela de selvagens ("encontros":
o byte em +0, indice ENCDATA_* de data/Encounters.c; 255 = sem tabela) e a camera ("camera": bits 12-17 do u32 em +20), a area ("area": o byte em +1, indice de a/0/4/2: lista de construcoes, chao e luz).
Formato de `headers.json` na pasta de patches:
  [{"header": 247, "mapsec": "MAPSEC_CELADON_CITY", "musica": "SEQ_HT_ROUTE120", "_por_que": "..."}, ...]
Uso: map_headers.py ROM.nds HG_ENGINE headers.json [headers.json ...]  (grava na propria ROM)
"""
import json, os, re, struct, sys
import ndspy.rom

sys.path.insert(0, os.path.dirname(__file__))
from hgss_catalog import HDR


def apply(rom_path, hg, json_paths):
    sec_ids = {k: int(v) for k, v in re.findall(r"\.equ\s+(MAPSEC_\w+)\s*,\s*(\d+)",
                                                 open(os.path.join(hg, "asm/include/map_sections.inc")).read())}
    seqs = {k: int(v) for k, v in re.findall(r"#define\s+(SEQ_\w+)\s+(\d+)",
                                             open(os.path.join(hg, "include/constants/sndseq.h")).read())}
    encs = {k: int(v) for k, v in re.findall(r"(ENCDATA_\w+)\s*=\s*(\d+)",
                                             open(os.path.join(hg, "include/constants/encounter_tables.h")).read())}
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    a9 = rom.loadArm9()
    sec = next(s for s in a9.sections if s.ramAddress <= HDR < s.ramAddress + len(s.data))
    data = bytearray(sec.data)
    n = 0
    for jp in json_paths:
        for e in json.load(open(jp)):
            base = HDR - sec.ramAddress + 24 * e["header"]
            if "mapsec" in e:
                data[base + 18] = sec_ids[e["mapsec"]]
            if "encontros" in e:
                data[base] = encs[e["encontros"]]
            if "area" in e:
                data[base + 1] = e["area"]
            if "camera" in e:                              # bits 12-17 do u32 em +20 (tabela de cameras do overlay 1)
                v = struct.unpack_from("<I", data, base + 20)[0]
                struct.pack_into("<I", data, base + 20, (v & ~(0x3F << 12)) | e["camera"] << 12)
            for campo, off in (("musica", (12, 14)), ("musica_dia", (12,)), ("musica_noite", (14,))):
                if campo in e:
                    for o in off:
                        struct.pack_into("<H", data, base + o, seqs[e[campo]])
            n += 1
    sec.data = bytes(data)
    rom.arm9 = a9.save()
    rom.saveToFile(rom_path)
    print(f"map_headers: {n} header(s) editado(s) em {os.path.basename(rom_path)}")


if __name__ == "__main__":
    apply(sys.argv[1], sys.argv[2], sys.argv[3:])
