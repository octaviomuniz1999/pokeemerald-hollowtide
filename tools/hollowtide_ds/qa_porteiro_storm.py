#!/usr/bin/env python3
"""Casa de portao Passway | Storm Trail (MAP_R43R0101, header 142; 25/12), na ROM de conteudo + provas/visual: o porteiro fala da
tempestade antes do epilogo (2 paginas) e do ceu limpo depois (1), sem nada do Lake of Rage, e a tela de SAVE diz Storm Mountain.
Uso: HG=PASTA_HG_ENGINE qa_porteiro_storm.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, shutil, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_visual import Visita
from qa_liga2 import Sessao
from qa_mar import COD, SALVAR
from divisas import Mundo

CASA, BANCO, MT_SILVER = 142, 402, 137
VAR_EPILOGO = 0x4086
FALAS = {0: "The summit trail is open, but the storm", 1: "The sky over the summit is clear again."}


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    s = Sessao(Visita(rom, estado, pasta), pasta)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "msg_dump.py"), os.environ["HG"], rom, tmp],
                       check=True, capture_output=True)
        ms = open(f"{tmp}/{BANCO}.txt", encoding="utf-8", newline="").read().split("\r\n")
    s.confere("textos", all(ms[i].startswith(f) for i, f in FALAS.items()) and not any("Red Scale" in m for m in ms), ms[:2])
    w = Mundo(rom)
    s.confere("nome_do_lugar", w.hd[w.b + 24 * CASA + 18] == MT_SILVER, f"mapsec {w.hd[w.b + 24 * CASA + 18]}")
    for nome, valor, pag in (("tempestade", 0, 2), ("ceu_limpo", 3, 1)):
        s.ir(CASA, 3, 8, cod=COD + struct.pack("<3H", 41, VAR_EPILOGO, valor), lado=2)      # setvar; do outro lado do balcao
        n = s.falar("LEFT", nome)
        s.confere(nome, n == pag, f"{n} paginas")
    s.d.touch(*SALVAR, 8, 150); s.d.press("A", 4, 60); s.d.emu.screenshot().save(f"{pasta}/save.png")
    print("RESULTADO porteiro da montanha:", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
