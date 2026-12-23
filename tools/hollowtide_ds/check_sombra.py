#!/usr/bin/env python3
"""Confere que a sombra do jogador aparece no piso da estufa do Nevard (21-23/12).

A sombra de personagem do HGSS so e desenhada de dia: com o relogio do computador fora do horario (ex. madrugada), todas as
capturas saem SEM sombra, em qualquer ROM, sem que o modelo do bloco tenha mudado (23/12: parecia regressao dos canteiros,
mas os blocos 316/374 saem byte a byte iguais e a mesma ROM antiga tambem perdia a sombra). Este script refaz a captura
com o relogio fixado em 13h (faketime, como qa_visual.py) e falha se o oval da sombra nao estiver la.
Uso: check_sombra.py ROM ESTADO_DO_QUARTO PASTA  (ESTADO = o do ds_intro.py da mesma ROM; sai com codigo 1 se faltar sombra)
"""
import os, shutil, struct, sys
if "FAKETIME" not in os.environ and shutil.which("faketime"):
    os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_visual import Visita, PADRAO

SOMBRA = {(112, 96, 80), (104, 88, 72), (104, 96, 72)}     # cores do oval escuro sobre a passarela de madeira
GYM = 395
PONTOS = [(11, 43), (10, 30)]                                # passarela de madeira, estado 0 (tudo seco)


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta); d = v.d
    erros = 0
    for x, z in PONTOS:
        d.load(v.pc); d.wait(2); d.press("A", 4, 4)
        ram = bytes(d.emu.memory.unsigned[0x02000000:0x02400000]); i = ram.find(PADRAO); assert i >= 0
        for k, b in enumerate(struct.pack("<7H", 176, GYM, 0, x, z, 1, 97) + struct.pack("<H", 2)):
            d.emu.memory.write_byte(0x02000000 + i + k, b)
        for _ in range(40):
            d.wait(15); w = d.where()
            if w and (w[1], w[2]) == (x, z): break
        for _ in range(40):                                        # espera o fade: tela nao preta
            im = d.emu.screenshot().crop((0, 0, 256, 192)).convert("L")
            if sum(im.resize((32, 24)).getdata()) / 768 > 20: break
            d.wait(15)
        d.wait(30)
        im = d.emu.screenshot().crop((0, 0, 256, 192)).convert("RGB")
        im.save(os.path.join(pasta, f"sombra_{x}_{z}.png"))
        n = sum(c for c, rgb in im.crop((112, 92, 144, 106)).getcolors(5000) if rgb in SOMBRA)
        print(f"({x},{z}): {n} px de sombra", "ok" if n >= 15 else "SEM SOMBRA")
        erros += n < 15
    print("sombra: ok" if not erros else f"sombra: FALHOU em {erros} ponto(s) (confira o relogio: faketime instalado?)")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main(*sys.argv[1:4])
