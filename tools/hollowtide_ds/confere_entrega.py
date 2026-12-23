#!/usr/bin/env python3
"""Conferencia da ROM de entrega: nenhum Pokemon das provas de QA (qa_forte Nv. 50, qa_nv100 Nv. 100) dentro dela.

Procura em todos os scripts (a/0/1/2) o comando give_mon (137) com o Tyranitar do QA (SPECIES_TYRANITAR = 248) no
Nv. 50 ou 100. Na ROM de entrega tem que dar zero; na ROM de QA, um. O jogo nao da Tyranitar em script nenhum.
Uso: confere_entrega.py ROM [--qa]   (--qa: espera achar, para conferir a propria conferencia numa ROM de QA)
Sai com codigo 0 e "RESULTADO confere_entrega: ok" quando a ROM esta como esperado.
"""
import struct, sys
import ndspy.narc, ndspy.rom

GIVE_MON, TYRANITAR = 137, 248


def achados(rom_path):
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    out = []
    for i, f in enumerate(ndspy.narc.NARC(rom.getFileByName("a/0/1/2")).files):
        for lv in (50, 100):
            sig = struct.pack("<3H", GIVE_MON, TYRANITAR, lv)
            p = f.find(sig)
            while p >= 0:
                out.append((i, p, lv))
                p = f.find(sig, p + 1)
    return out


def main():
    rom, qa = sys.argv[1], "--qa" in sys.argv[2:]
    a = achados(rom)
    for i, p, lv in a:
        print(f"script {i}: give_mon Tyranitar Nv. {lv} (byte {p})")
    ok = bool(a) if qa else not a
    print(f"{'ROM de QA' if qa else 'ROM de entrega'}: {len(a)} Pokemon de QA")
    print(f"RESULTADO confere_entrega: {'ok' if ok else 'FALHOU'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
