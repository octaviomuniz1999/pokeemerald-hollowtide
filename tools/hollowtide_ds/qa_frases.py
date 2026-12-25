#!/usr/bin/env python3
"""Frases que orientam o jogador (23/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do quarto).

1. Na ROM: cada frase nova esta no banco certo, com as mesmas palavras do diretor (msg_dump).
2. Placas e pessoas: le a fala sem a condicao e com ela (a flag ou a insignia entra por comando de script antes do warp).
   As paginas tem de ser diferentes. A placa da trilha de Passway e a do mirante de Dawnmere sao as mesmas sempre: le nos dois casos e tem de ser igual.
3. Lideres: luta de verdade; a ultima pagina da entrega e a frase nova (captura) e nada mais abre depois dela.
4. A frase e verdadeira: com a insignia, o jogador passa andando pelo portao daquele lado.
Uso: qa_frases.py ROM ESTADO_DO_QUARTO PASTA   (SO=nome,nome para uma parte)
"""
import os, re, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_storm2 import Teste
from qa_cap1 import walk
import lunia_mundo as L

HG = os.environ.get("HG", "")
G = L.gba
setflag = lambda s, f: struct.pack("<2H", 30, s.num[f])
setvar = lambda v, n: struct.pack("<3H", 41, v, n)
insignia = lambda b: struct.pack("<2H", 295, b)
PLAIN, FOG, STORM, MINERAL = 2, 3, 4, 5      # BADGE_* (asm/include/scriptmacros.inc)
VAR_HV = 0x4073                              # VAR_SCENE_CHERRYGROVE_CITY_OW (asm/include/vars.inc)
FRASES = {   # banco: {mensagem: frase}
    492: {4: "The road south to Route 2 is open again."},
    485: {7: "The garden path east to Route 6 is open now."},
    469: {2: "Route 7 will take you on to Horizon."},
    462: {2: "The mountain road north to Route 8 is open now."},
    542: {8: "River Lookout Prof. Alex logs the water level here whenever the fog lifts."},
    550: {19: "Route 2 The road south is open again."},
    581: {49: "The east line is finally open again!"},
    467: {25: "Jade is back from the shrine. The Gym is open!"},
    354: {6: "Summit Trail Open to Trainers with League permission."},
    477: {3: "The summit trail is open at last! Time to climb."},
    519: {20: "Our doors are always open to you."}}


def pessoas(s):
    """nome: (mapa, x, z, lado do jogador, tecla, comando da condicao)"""
    h = s.v.hdr
    w = lambda m, x, y: (h(*G(m, x, y)),) + tuple(G(m, x, y))
    return {
        "placa_mirante": w("Dawnmere", 24, 11) + (0, "UP", b""),
        "placa_route2": w("Harvestvale", 20, 36) + (0, "UP", setflag(s, "FLAG_HT_DEFEATED_NEVARD")),
        "passageiro_ferralia": w("Ferralia", 45, 40) + (0, "UP", insignia(PLAIN)),
        "guarda_serenia": w("Serenia", 36, 20) + (1, "DOWN", setflag(s, "FLAG_HT_SERENIA_DONE")),
        "placa_trilha": w("Passway", 16, 10) + (0, "UP", setflag(s, "FLAG_HT_POSTGAME_DATA")),
        "alpinista_passway": (434, 4, 18, 0, "UP", setflag(s, "FLAG_HT_POSTGAME_DATA")),
        "recepcionista_hotel": w("Tidemouth", 46, 19) + (0, "UP", setflag(s, "FLAG_HT_TIDEMOUTH_COMPLEX_DONE"))}


LIDERES = {"nevard": (395, 10, 3), "tchum": (365, 6, 5), "jade": (427, 10, 2), "chelsia": (473, 7, 5)}


def portoes(s):
    """nome: (mapa do GBA, x, y de partida, tecla, passos, comandos)"""
    return {
        "sul_route2": ("Harvestvale", 18, 33, "DOWN", 7, setflag(s, "FLAG_HT_DEFEATED_NEVARD") + setvar(VAR_HV, 2)),
        "leste_route6": ("Pillarton", 52, 20, "RIGHT", 5, insignia(FOG)),
        "norte_route7": ("Serenia", 38, 3, "UP", 5, insignia(STORM)),
        "norte_route8": ("Route8", 16, 51, "UP", 5, insignia(MINERAL))}


def textos(rom, ok):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "msg_dump.py"), HG, rom, tmp],
                       check=True, capture_output=True)
        for b, ms in FRASES.items():
            linhas = open(os.path.join(tmp, f"{b}.txt"), encoding="utf-8", newline="").read().split("\r\n")
            for m, frase in ms.items():
                limpo = re.sub(r"\\[nrf]", " ", linhas[m])
                c = limpo.endswith(frase) if b in (492, 485, 469, 462) else limpo == frase
                ok[f"rom_{b}_{m}"] = c
                print(f"rom {b}/{m}: {linhas[m][-90:]!r} {'ok' if c else 'FALHOU'}")


def le_tudo(s, nome):
    """Le ate a caixa sumir; devolve os recortes das paginas."""
    d, pags, ultimo, calmo = s.d, [], None, 0
    for _ in range(120):
        im = d.emu.screenshot()
        if d.box_visible(im):
            calmo = 0
            im = s.parada(im); c = im.crop(d.BOX).tobytes()
            if c != ultimo and d.box_visible(im):
                ultimo = c; pags.append(c)
                im.crop((0, 0, 256, 192)).save(f"{s.pasta}/{nome}_p{len(pags):02d}.png")
            d.press("A", 4, 30)
            continue
        calmo += 1
        if calmo >= 12:
            break
        d.wait(20)
    return pags


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    ok = {}
    so = [x for x in os.environ.get("SO", "").split(",") if x]
    quer = lambda n: not so or n in so
    textos(rom, ok)
    s = Teste(Visita(rom, estado, pasta), pasta, rom); d = s.d
    for nome, (mapa, x, z, lado, tecla, cond) in pessoas(s).items():
        if not quer(nome):
            continue
        pags = []
        for quando, cod in (("antes", b""), ("depois", cond)):
            s.ir(mapa, x, z, cod=cod, lado=lado)
            d.press(tecla, 4, 20); d.press("A", 4, 30)
            pags.append(le_tudo(s, f"{nome}_{quando}"))
        a, b = pags
        c = bool(a) and bool(b) and ((a == b) if nome in ("placa_trilha", "placa_mirante") else a != b) and d.where()[1:] == (x, z)
        ok[nome] = c
        print(f"{nome:22} {d.where()} paginas antes/depois {len(a)}/{len(b)}, iguais {a == b} {'ok' if c else 'FALHOU'}", flush=True)
    for nome, (mapa, x, z) in LIDERES.items():
        if not quer(nome):
            continue
        for tentativa in range(3):                         # o robo so aperta A: o sorteio da luta muda com a espera
            s.ir(mapa, x, z, lado=0); d.wait(97 * tentativa)
            d.press("UP", 4, 20); d.press("A", 4, 30)
            for _ in range(60):                            # a fala do desafio, ate a batalha comecar
                if not d.top_is_field():
                    break
                d.press("A", 4, 30)
            houve, _ = s.luta(lambda r: [])
            w = d.where()
            if houve and w and w[0] == mapa:
                break
        pags = le_tudo(s, f"{nome}_entrega")
        d.press("UP", 4, 20); d.press("A", 4, 30)
        depois = le_tudo(s, f"{nome}_de_novo")
        c = houve and len(pags) >= 4 and bool(depois) and depois[0] != pags[0] and d.where()[0] == mapa
        ok[nome] = c
        print(f"{nome:22} luta {houve}, {len(pags)} paginas na entrega (a ultima e a frase), {len(depois)} ao falar de novo "
              f"{'ok' if c else 'FALHOU'}", flush=True)
    for nome, (mapa, x, y, tecla, n, cod) in portoes(s).items():
        if not quer(nome):
            continue
        s.ir_gba(mapa, x, y, cod=cod, lado={"UP": 0, "DOWN": 1, "RIGHT": 3}[tecla])
        a = d.where()
        for _ in range(n):
            walk(d, [tecla]); d.wait(20)
        b = d.where()
        andou = abs(b[1] - a[1]) + abs(b[2] - a[2])
        s.foto(f"portao_{nome}")
        ok[nome] = andou >= n - 1 and not d.box_visible()
        print(f"{nome:22} {a} -> {b}: andou {andou} de {n} {'ok' if ok[nome] else 'FALHOU'}", flush=True)
    falhas = [k for k, c in ok.items() if not c]
    print(f"RESULTADO qa_frases: {'ok' if not falhas else 'FALHOU ' + ' '.join(falhas)}")
    return not falhas


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
