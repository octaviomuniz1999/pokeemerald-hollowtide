#!/usr/bin/env python3
"""Confere a agua animada da estufa do Nevard (23/12) numa ROM pronta, sem emulador.

O HGSS desliza o material pela POSICAO na lista de materiais (area00_ani, a/1/4/0 arquivo 0: posicoes 0 a 7), e so quando o
3o campo da area 52 (a/0/4/2) aponta para a animacao 0. Regras conferidas:
  1. a/0/4/2[52] = (lista 50, conjunto 52, animacao 0, flags);
  2. em todos os blocos da estufa (matriz 258) nenhum material DESENHADO fica nas posicoes 1 a 7, e o da posicao 0 so e
     desenhado nos blocos com agua e se chama pond_on, com a flag 0x1fcf (usa matriz de textura) e tamanho original 32x32;
  3. os blocos secos (sem agua) nao desenham nada nas posicoes 0 a 7 (canal seco nao anima).
Uso: check_agua.py ROM  (codigo 1 se algo falhar)"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ndspy.rom, ndspy.narc
import nsbmd
from land_data import Land
from matrix import Matrix


def main(rom_path):
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    erros = []
    bm, ts, anim, fl = struct.unpack("<4H", ndspy.narc.NARC(rom.getFileByName("a/0/4/2")).files[52])
    if (bm, ts, anim) != (50, 52, 0): erros.append(f"area 52 = {bm},{ts},{anim:#x}: esperado 50,52,0")
    m = Matrix(ndspy.narc.NARC(rom.getFileByName("a/0/4/1")).files[258])
    lands = ndspy.narc.NARC(rom.getFileByName("a/0/6/5")).files
    n = 0
    # o teatro.py e o auditorio.py poem os blocos deles depois dos da estufa
    cont = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../hollowtide_ds/patches/content")
    n_l = len(lands)
    for nome, chave in (("teatro.json", "estados"), ("auditorio.json", "flags")):
        arq = os.path.join(cont, nome)
        n_l -= len(json.load(open(arq))[chave]) if os.path.exists(arq) else 0
    for b in sorted(set(m.land) | {n_l - 3, n_l - 2, n_l - 1}):     # os 3 anteriores ao teatro sao os blocos com comporta aberta (comportas.py)
        try: ld = Land(bytes(lands[b]))
        except AssertionError:
            continue                                  # bloco de prova com enchimento
        p = nsbmd.model_parts(ld.rest[:ld.sizes[2]])
        mats = p["materials"][0]
        desenhados = sorted({mi for mi, _ in p["sbc"][1]})
        ruins = [k for k in desenhados if k < 8 and k != 0]
        if ruins: erros.append(f"bloco {b}: material(is) {ruins} desenhado(s) nas posicoes 1-7 (deslizariam)")
        agua = 0 in desenhados
        if agua:
            nome, dados = mats[0]
            flag = struct.unpack_from("<H", dados, 30)[0]; w, h = struct.unpack_from("<2H", dados, 32)
            if nome != "pond_on" or flag != 0x1FCF or (w, h) != (32, 32): erros.append(f"bloco {b}: material 0 = {nome}, flag {flag:#x}, {w}x{h}")
        n += 1
        print(f"bloco {b}: {'agua na posicao 0' if agua else 'seco (nada anima)'}; desenhados {desenhados}")
    print("agua animada:", "ok" if not erros and n else "FALHOU")
    for e in erros: print("  erro:", e)
    sys.exit(1 if erros or not n else 0)


if __name__ == "__main__":
    main(sys.argv[1])
