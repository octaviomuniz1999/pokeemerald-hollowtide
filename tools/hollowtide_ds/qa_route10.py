#!/usr/bin/env python3
"""Teste dirigido da Route 10 original (03/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do
quarto).
Casos: a divisa com Voltara (as 20 linhas de cima da rota ficam com o header de Saffron: andar da Route 10 para as
celulas de Voltara e voltar troca de header e o jogador segue andando); os quatro treinadores pela visao (Tomas, nas
celulas de Voltara; Rita, Jonas e Luana: vale a batalha comecar); as tres placas (norte, nas celulas de Voltara; sul;
farol); os tres itens (Deep Sea Scale, Damp Rock, Max Repel).
Sessao: vence o Hoc (7a insignia, a da vaga da Glacier), sai do ginasio, anda ate a saida sul de Voltara (30,40) e desce
a pe pela estrada ate as celulas da Route 10 (header da Route 19 de Kanto).
Uso: qa_route10.py ROM ESTADO_DO_QUARTO PASTA [--sessao]
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance, goto
from qa_route7 import andar
from qa_voltara_ginasio import sessao_hoc
import lunia_mundo as L

VOLTARA, ROUTE10, GINASIO = 59, 91, 410     # MAP_T11, MAP_W19, MAP_T11GYM0101

CASOS = [
    # nome, (x, y) do GBA na Route 10, passos, lado para ler ou None, condicao
    ("divisa_para_voltara", (18, 22), ["UP"] * 4, None, ("mapa", VOLTARA)),
    ("divisa_para_a_route10", (18, 18), ["DOWN"] * 4, None, ("mapa", ROUTE10)),
    ("treinador_tomas", (17, 18), ["RIGHT"] * 2, None, "batalha"),
    ("treinadora_rita", (18, 26), ["LEFT"] * 2, None, "batalha"),
    ("treinador_jonas", (16, 36), ["RIGHT"] * 2, None, "batalha"),
    ("treinadora_luana", (18, 48), ["RIGHT"] * 2, None, "batalha"),
    ("placa_norte", (20, 5), [], "UP", "caixa"),
    ("placa_sul", (21, 55), [], "UP", "caixa"),
    ("placa_farol", (8, 24), [], "UP", "caixa"),
    ("item_deep_sea_scale", (6, 22), [], "UP", "caixa"),
    ("item_damp_rock", (7, 43), [], "UP", "caixa"),
    ("item_max_repel", (26, 23), [], "UP", "caixa"),
]


def caso(v, nome, xy, passos, ler, cond, pasta):
    d = v.d
    v.ir(*L.gba("Route10", *xy), espera=40)
    advance(d, 3); d.wait(20)
    houve = andar(d, passos) if passos else False
    d.wait(90)
    caixa = False
    if ler:
        d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(120)
        caixa = d.box_visible()
    v.foto(f"{pasta}/{nome}.png")
    advance(d, 10); d.wait(40)
    w = d.where()
    if isinstance(cond, tuple):
        ok = w is not None and w[0] == cond[1]
    elif cond == "batalha":
        ok = houve                                   # o time do save de teste pode perder (volta para casa)
    else:
        ok = caixa
    o = L.ORIGENS["Route10"]
    gw = (w[0], w[1] - o[0], w[2] - o[1]) if w and w[0] in (VOLTARA, ROUTE10) else w
    print(f"{nome:24} {gw} {'batalha' if houve else ''} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    return ok


def sessao(v, pasta):
    """O Hoc da a 7a insignia; a pe do ginasio ate a saida sul e pela estrada ate a Route 10."""
    d = v.d
    hoc = sessao_hoc(v, pasta)
    # da entrada do ginasio (15,23) ate a porta (15,27) e para fora
    for _ in range(6):
        walk(d, ["DOWN"])
    d.wait(240); advance(d, 6); d.wait(60)
    fora = d.where()
    celulas = [(bx, by) for bx in range(7, 9) for by in range(1, 3)]
    npcs = {L.gba("Voltara", *p) for p in ((27, 18), (12, 20), (40, 20), (20, 26), (32, 40), (50, 37))}
    goto(d, v.rom, L.gba("Voltara", 30, 40), celulas, VOLTARA, pasta, "voltara", avoid=npcs, max_steps=200)
    perto = d.where()
    # a saida sul (30-31,41) com a insignia: o gatilho deixa passar; desce pela estrada (x 18 da Route 10)
    andou = []
    for _ in range(32):
        walk(d, ["DOWN"]); andou.append(d.where())
        if d.box_visible():
            break
    d.wait(120)
    fim = d.where()
    v.foto(f"{pasta}/sessao_route10.png")
    o = L.ORIGENS["Route10"]
    ok = (hoc and fora is not None and fora[0] == VOLTARA and fim is not None and fim[0] == ROUTE10
          and fim[2] - o[1] >= 20)
    print(f"sessao Route 10: hoc {hoc} fora {fora} perto {perto} fim {fim} "
          f"(Route 10 {(fim[1] - o[0], fim[2] - o[1]) if fim else None})")
    print("sessao Route 10:", "ok" if ok else "FALHOU")
    return ok


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    v.rom = rom
    ok_total = True
    for c in ([] if "--sessao" in sys.argv else CASOS):
        ok_total &= caso(v, *c, pasta)
    ok_total &= sessao(v, pasta)
    print("RESULTADO Route 10:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3]) else 1)
