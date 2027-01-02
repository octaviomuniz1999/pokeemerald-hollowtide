#!/usr/bin/env python3
"""Teste dirigido da ilha da Liga (09/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do quarto).
58 = MAP_T10 (o header do Indigo Plateau, agora na ilha da Liga do desenho), 300 = MAP_T10R0101 (o saguao da Liga),
93 = MAP_W21 (a Route 11).

Casos (coordenadas do GBA, parte alta de Ever Grande): a escada branca (do largo do tunel, nivel 1, para o corredor,
nivel 2); o portal de baixo (pke_gate no plano: o caminho passa entre os pilares); a escada do portal de cima (do
patamar do meio, nivel 2, para o largo da Liga, nivel 3); a placa da Liga; a porta da Liga (leva ao saguao, e a saida
do saguao volta para a frente da porta); a saida do tunel (a porta da kn_chika volta para a Route 11); o Voar para o
Indigo Plateau (chega no caminho de areia abaixo da porta da Liga, 18,6 do GBA; voo.json).
Uso: qa_liga.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita, PADRAO
from qa_cap1 import walk, advance
from qa_route7 import andar
from qa_mapa_voo import escolhe
import lunia_mundo as L

LIGA, SAGUAO, ROUTE11 = 58, 300, 93
SPAWN_NEW_BARK, SPAWN_INDIGO = 1, 22      # asm/include/spawns.inc (Dawnmere = New Bark)
SPAWN_IDX = 0x0203BA5C                    # spawn -> indice da tabela de Voar; todas as leituras da tabela passam por ela

CASOS = [
    # nome, (x, y) do GBA na ilha, passos, lado para ler ou None, condicao
    ("escada_branca", (26, 28), ["UP"] * 3, None, ("pos", (26, 25))),
    ("portal_de_baixo", (26, 24), ["UP"] * 6, None, ("pos", (26, 18))),
    ("escada_do_portal", (18, 16), ["UP"] * 6, None, ("pos", (18, 10))),
    ("placa_da_liga", (23, 16), [], "UP", "caixa"),
]


def placa_visivel(d):
    """A janela de placa do HGSS (cinza, embaixo da tela de cima): o box_visible so ve a caixa de fala."""
    im = d.emu.screenshot().crop((0, 148, 256, 190)).convert("RGB")
    px = list(im.getdata())
    cinza = sum(1 for r, g, b in px if abs(r - g) < 14 and abs(g - b) < 14 and 120 < r < 235)
    return cinza / len(px) > 0.5


def rel(w):
    if w and w[0] == LIGA:
        o = L.ORIGENS["Liga"]
        return (w[0], w[1] - o[0], w[2] - o[1])
    if w and w[0] == ROUTE11:
        o = L.ORIGENS["Route11"]
        return (w[0], w[1] - o[0], w[2] - o[1])
    return w


def caso(v, nome, xy, passos, ler, cond, pasta):
    d = v.d
    v.ir(*L.gba("Liga", *xy), espera=40)
    advance(d, 3); d.wait(20)
    if passos:
        andar(d, passos)
    d.wait(90)
    caixa = False
    if ler:
        d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(120)
        caixa = d.box_visible() or placa_visivel(d)
    v.foto(f"{pasta}/{nome}.png")
    advance(d, 10); d.wait(40)
    w = rel(d.where())
    ok = (w == (LIGA,) + cond[1]) if isinstance(cond, tuple) else caixa
    print(f"{nome:26} {w} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    return ok


def porta_da_liga(v, pasta):
    """A porta do pke_league (18,5) leva ao saguao; a saida do saguao volta para a frente da porta."""
    d = v.d
    v.ir(*L.gba("Liga", 18, 7), espera=40)
    advance(d, 3); d.wait(20)
    walk(d, ["UP", "UP"]); d.wait(300)
    ida = d.where()
    v.foto(f"{pasta}/saguao.png")
    for _ in range(4):
        walk(d, ["DOWN"]); d.wait(150)
        if d.where() and d.where()[0] == LIGA:
            break
    d.wait(240)
    volta = rel(d.where())
    v.foto(f"{pasta}/frente_da_liga.png")
    ok = ida is not None and ida[0] == SAGUAO and volta is not None and volta[0] == LIGA and \
        volta[1:] in ((18, 5), (18, 6))
    print(f"{'porta_da_liga':26} ida {ida} volta {volta} {'ok' if ok else 'FALHOU'}")
    return ok


def saida_do_tunel(v, pasta):
    """A porta da kn_chika (18,27) volta para a boca do tunel na Route 11 (9,7)."""
    d = v.d
    v.ir(*L.gba("Liga", 18, 28), espera=40)
    advance(d, 3); d.wait(20)
    for _ in range(3):
        walk(d, ["UP"]); d.wait(300)
        if d.where() and d.where()[0] == ROUTE11:
            break
        walk(d, ["DOWN"]); d.wait(60)
    d.wait(120)
    w = rel(d.where())
    v.foto(f"{pasta}/tunel_para_a_route11.png")
    ok = w is not None and w[0] == ROUTE11 and w[1:] in ((9, 7), (9, 8))
    print(f"{'saida_do_tunel':26} {w} {'ok' if ok else 'FALHOU'}")
    return ok


def voo_para_a_liga(v, pasta):
    """Voar de verdade (menu POKEMON -> Fly -> mapa -> Fly), de Dawnmere para o Indigo Plateau.
    O PC da prova, na espera antes do warp, recebe na RAM: Fly no 2o golpe do Tyranitar, a insignia do Fly (Storm) e as
    flags do menu (inicial, bolsa, salvar, opcoes), e o warp vai para Dawnmere (no quarto nao se voa). O mapa de voo do
    estado do QA so mostra Johto (Kanto, onde fica o Indigo, nao abre sem a viagem do barco): o robo escolhe Dawnmere e
    o gancho em SPAWN_IDX troca o spawn escolhido pelo do Indigo. O resto do voo (animacao, warp, carga do mapa) e o do
    jogo, com o ponto lido da tabela gravada na ROM."""
    d = v.d
    d.load(v.pc); d.wait(2)
    d.press("A", 4, 4)
    ram = bytes(d.emu.memory.unsigned[0x02000000:0x02400000])
    i = ram.find(PADRAO)
    assert i >= 0, "comando warp da prova nao achado na RAM"
    x, z = L.D(25, 18)
    cod = struct.pack("<16H", 139, 0x8004, 1, 19,          # set_mon_move VAR_SPECIAL_x8004, 1, MOVE_FLY
                      295, 4,                             # give_badge BADGE_STORM
                      30, 106, 30, 283, 30, 285, 30, 286,  # setflag FLAG_GOT_STARTER, _BAG, _SAVE_BUTTON, _OPTIONS_BUTTON
                      176, v.hdr(x, z)) + struct.pack("<5H", 0, x, z, 1, 97) + struct.pack("<H", 2)  # warp; releaseall; end
    for k, b in enumerate(cod):
        d.emu.memory.write_byte(0x02000000 + i + k, b)
    for _ in range(40):
        d.wait(15)
        if d.where() and d.where()[1:] == (x, z):
            break
    d.wait(200)
    d.touch(43, 76, 8, 200)                    # menu: POKEMON
    d.press("A", 6, 60)                        # o Tyranitar
    d.touch(40, 30, 8, 300)                    # Fly (1o botao do submenu)
    v.foto(f"{pasta}/voo_mapa.png")
    escolhe(d, "MAP_T20", x, z)                # Dawnmere no mapa de voo
    mem = d.emu.memory
    trocas = []
    def troca(addr, size):
        if mem.register_arm9.r0 == SPAWN_NEW_BARK:
            mem.register_arm9.r0 = SPAWN_INDIGO
            trocas.append(addr)
    mem.register_exec(SPAWN_IDX, troca)
    d.press("A", 6, 30)                        # Fly
    for _ in range(80):
        d.wait(15)
        w = d.where()
        if w and w[0] == LIGA:
            break
    mem.register_exec(SPAWN_IDX, None)
    d.wait(240)
    w = rel(d.where())
    v.foto(f"{pasta}/voo_chegada.png")
    ok = bool(trocas) and w == (LIGA, 18, 6)
    print(f"{'voo_para_a_liga':26} {w} trocas {len(trocas)} {'ok' if ok else 'FALHOU'}")
    return ok


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    v.rom = rom
    ok_total = True
    for c in CASOS:
        ok_total &= caso(v, *c, pasta)
    ok_total &= porta_da_liga(v, pasta)
    ok_total &= saida_do_tunel(v, pasta)
    ok_total &= voo_para_a_liga(v, pasta)
    print("RESULTADO ilha da Liga:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3]) else 1)
