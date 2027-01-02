#!/usr/bin/env python3
"""Saida leste de Ferralia (23/12; o diretor ficou 5 minutos procurando a saida depois do Vessel), na ROM de conteudo +
provas/visual (sem a porygon: ela marca o Vessel como vencido): warp pelo PC do quarto.

1. Sem a insignia do Vessel: a placa leste (GBA 69,39) mostra a fala de estrada fechada (msg 12 do banco 581).
2. Na mesma sessao: warp para dentro do ginasio, luta com o Vessel; cada pagina da entrega da insignia e capturada
   (a ultima da explicacao: "The east road to Route 4 is open now.").
3. Warp de novo ate a placa com give_badge BADGE_PLAIN antes do warp (o robo nao sai andando do ginasio de
   Goldenrod e o warp volta ao estado salvo): a caixa tem de ser outra ("East Line - Route 4", msg 48).
Os textos sao conferidos tambem na ROM (msg_dump): 581/12, 581/48 e o fim de 582/2.
Uso: qa_ferralia_saida.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, shutil, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import advance
from qa_storm2 import Teste
import lunia_mundo as L

FERRALIA, GINASIO = 76, 137
HG = os.environ.get("HG", "")


def textos(rom):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "msg_dump.py"), HG, rom, tmp],
                       check=True, capture_output=True)
        b = lambda n: open(os.path.join(tmp, f"{n}.txt"), encoding="utf-8", newline="").read().split("\r\n")
        return b(581), b(582)


def le(v, pasta, nome):
    """Le a caixa aberta (A ate fechar), com uma captura por pagina; devolve a lista de recortes das paginas."""
    d = v.d
    paginas, ultimo = [], None
    for _ in range(60):
        d.wait(15)
        im = d.emu.screenshot()
        if not d.box_visible(im):
            if paginas:
                break
            continue
        for _ in range(30):                                # pagina terminando de escrever
            d.wait(8)
            im2 = d.emu.screenshot()
            if im2.crop(d.BOX).tobytes() == im.crop(d.BOX).tobytes():
                break
            im = im2
        c = im.crop(d.BOX).tobytes()
        if c != ultimo:
            paginas.append(c); ultimo = c
            im.save(f"{pasta}/{nome}_{len(paginas)}.png")
        d.press("A", 4, 20)
    return paginas


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    ok = {}
    t581, t582 = textos(rom)
    ok["rom_placa_fechada"] = t581[12].startswith("East Line - Route 4\\nClosed")
    ok["rom_placa_aberta"] = t581[48] == "East Line - Route 4"
    ok["rom_vessel"] = t582[2].endswith("\\rThe east road to Route 4 is open now.")
    print("textos na ROM:", repr(t581[12]), repr(t581[48]), repr(t582[2][-60:]))
    v = Visita(rom, estado, pasta)
    d = v.d
    F = lambda x, y: L.gba("Ferralia", x, y)
    # 1. sem a insignia
    v.ir(*F(74, 23), espera=40); advance(d, 3)
    d.press("UP", 4, 20); d.press("A", 4, 30)
    antes = le(v, pasta, "1_placa_sem_insignia")
    ok["placa_sem_insignia"] = len(antes) >= 1
    # 2. Vessel
    v.ir(6, 5, espera=40, mapa=GINASIO); advance(d, 3)
    d.press("UP", 4, 20); d.press("A", 4, 30)
    luta = False
    for _ in range(3000):
        if not d.top_is_field():
            luta = True
            d.press("A", 4, 20)
            continue
        if luta:
            break
        d.press("A", 4, 20)
    d.wait(200)
    entrega = le(v, pasta, "2_vessel_insignia")
    for _ in range(4):                                     # TM e a fala da TM
        d.wait(60)
        entrega += le(v, pasta, f"2_vessel_depois_{len(entrega)}")
    ok["vessel"] = luta and len(entrega) >= 4
    print(f"vessel: luta {luta}, {len(entrega)} paginas depois da luta")
    # 3. a placa com a insignia. O robo nao consegue sair andando do ginasio de Goldenrod (a colisao lida da ROM nao
    # bate com os vasos), e o warp do PC volta ao estado salvo, sem a insignia: o comando give_badge BADGE_PLAIN
    # (o mesmo do script do Vessel) entra antes do warp. A entrega de verdade e o passo 2.
    s = Teste(v, pasta, rom)
    s.ir(FERRALIA, *F(74, 23), cod=struct.pack("<2H", 295, 2), lado=0)
    w = w2 = d.where()
    d.press("UP", 4, 20); d.press("A", 4, 30)
    depois = le(v, pasta, "3_placa_com_insignia")
    ok["placa_com_insignia"] = bool(depois) and depois != antes and w2[1:] == F(74, 23)
    print(f"placa {w2}; paginas sem/com insignia {len(antes)}/{len(depois)}, "
          f"iguais {depois == antes}")
    for k, c in ok.items():
        print(f"{k}: {'ok' if c else 'FALHOU'}")
    print(f"RESULTADO qa_ferralia_saida: {'ok' if all(ok.values()) else 'FALHOU'}")
    return all(ok.values())


if __name__ == "__main__":
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
