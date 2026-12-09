#!/usr/bin/env python3
"""Teste dirigido da Route 11 original (09/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do
quarto). 93 = MAP_W21 (a Route 21 de Kanto), 57 = MAP_T09 (Tidemouth), 58 = MAP_T10 (Indigo Plateau = League Island),
496 = MAP_T02GYM0101 (o ginasio da Nami).

Casos: a divisa com Tidemouth (andar da Route 11 para Tidemouth e voltar troca de header e o jogador segue andando); o
portao das insignias sem a 8a insignia (vindo de Tidemouth: a fala do guarda e o passo de volta para leste); a escada
do meio (da praia, nivel 1, para a estrada de cima, nivel 2); os tres treinadores pela visao (Vincent, Felix e Leroy:
vale a batalha comecar); as duas placas (leste e do tunel); os tres itens (Full Restore, Max Revive, PP Max); o tunel
da Liga (a porta da kn_chika leva ao Indigo Plateau, e a saida do Plateau volta ao tunel).
Com a insignia: vence a Nami (a insignia de verdade, no ginasio), acha o byte das insignias na RAM (o bit 7, da Rising
Badge, liga na luta; o perfil do jogador tem o sexo e o idioma logo antes) e, na Route 11, liga o bit: o portao deixa
passar para oeste.
Uso: qa_route11.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
from qa_route7 import andar
from qa_tidemouth_ginasio import Sessao, luta_e_falas, ram, RAM0
import lunia_mundo as L

ROUTE11, TIDEMOUTH, PLATEAU, GINASIO = 93, 57, 58, 496
BIT_RISING = 0x80                                   # BADGE_RISING = 7: bit 7 das insignias de Johto

CASOS = [
    # nome, (x, y) do GBA na Route 11, passos, lado para ler ou None, condicao
    ("divisa_para_tidemouth", (47, 20), ["RIGHT"] * 3, None, ("mapa", TIDEMOUTH)),
    ("divisa_para_a_route11", (49, 21), ["LEFT"] * 2, None, ("mapa", ROUTE11)),
    ("escada_do_meio", (30, 19), ["UP"] * 5, None, ("pos", (30, 14))),
    ("treinador_vincent", (35, 20), ["RIGHT"], None, "batalha"),
    ("treinadora_felix", (23, 11), ["RIGHT"], None, "batalha"),
    ("treinador_leroy", (13, 10), ["RIGHT"], None, "batalha"),
    ("placa_leste", (44, 20), [], "UP", "caixa"),
    ("placa_do_tunel", (11, 9), [], "UP", "caixa"),
    ("item_full_restore", (4, 23), [], "UP", "caixa"),
    ("item_max_revive", (38, 5), [], "UP", "caixa"),
    ("item_pp_max", (21, 28), [], "UP", "caixa"),
]


def rel(w):
    if w and w[0] in (ROUTE11, TIDEMOUTH):
        o = L.ORIGENS["Route11"]
        return (w[0], w[1] - o[0], w[2] - o[1])
    return w


def caso(v, nome, xy, passos, ler, cond, pasta):
    d = v.d
    v.ir(*L.gba("Route11", *xy), espera=40)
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
    if isinstance(cond, tuple) and cond[0] == "mapa":
        ok = w is not None and w[0] == cond[1]
    elif isinstance(cond, tuple):
        ok = rel(w) == (ROUTE11,) + cond[1]
    elif cond == "batalha":
        ok = houve                                   # o time do save de teste pode perder (volta para casa)
    else:
        ok = caixa
    print(f"{nome:26} {rel(w)} {'batalha' if houve else ''} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    return ok


def caixa_ao_andar(d, tecla):
    walk(d, [tecla])
    for _ in range(20):
        if d.box_visible():
            return True
        d.wait(10)
    return False


def portao_sem_insignia(v, pasta):
    """Vindo de Tidemouth (47,20) para oeste: o gatilho (46,20-21) mostra a fala do guarda e devolve para leste."""
    d = v.d
    v.ir(*L.gba("Route11", 47, 20), espera=40)
    advance(d, 3); d.wait(20)
    c = caixa_ao_andar(d, "LEFT")
    v.foto(f"{pasta}/portao_sem_insignia.png")
    advance(d, 10); d.wait(90)
    w = rel(d.where())
    ok = c and w == (ROUTE11, 47, 20)
    print(f"{'portao_sem_insignia':26} {w} {'caixa' if c else ''} {'ok' if ok else 'FALHOU'}")
    return ok


def tunel(v, pasta):
    """A porta da kn_chika (9,7) leva a ilha da Liga (header do Indigo Plateau); a porta da kn_chika da ilha (warp 0)
    volta para a porta do tunel. (09/12, Liga) a saida da ilha e uma porta: desce do tile da porta e entra de novo."""
    d = v.d
    v.ir(*L.gba("Route11", 9, 8), espera=40)
    advance(d, 3); d.wait(20)
    walk(d, ["UP"]); d.wait(300)
    ida = d.where()
    v.foto(f"{pasta}/tunel_plateau.png")
    for _ in range(3):
        walk(d, ["UP"]); d.wait(240)
        if d.where() and d.where()[0] == ROUTE11:
            break
        walk(d, ["DOWN"]); d.wait(60)
    d.wait(240)
    volta = rel(d.where())
    v.foto(f"{pasta}/tunel_volta.png")
    ok = ida is not None and ida[0] == PLATEAU and volta is not None and volta[0] == ROUTE11 and \
        volta[1:] in ((9, 7), (9, 8))
    print(f"{'tunel_da_liga':26} ida {ida} volta {volta} {'ok' if ok else 'FALHOU'}")
    return ok


def com_insignia(v, pasta):
    """Vence a Nami, acha o byte das insignias e, na Route 11, o portao deixa passar."""
    s = Sessao(v, pasta)
    d = s.d
    s.ir((5, 5), GINASIO)
    antes = ram(d)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
    lutou, falas = luta_e_falas(s, "nami")
    depois = ram(d)
    d.wait(60)
    depois2 = ram(d)
    cand = [i for i in range(2, len(antes)) if not antes[i] & BIT_RISING and depois[i] == antes[i] | BIT_RISING
            and depois2[i] == depois[i]]
    # perfil do jogador (PlayerProfile): nome (8 u16, termina em 0xFFFF) em -0x1A, id em -0x0A, dinheiro em -0x06,
    # sexo em -0x02, idioma (2, ingles) em -0x01, insignias de Johto no byte
    def perfil_ok(i):
        nome = [antes[i - 0x1A + 2 * k] | antes[i - 0x19 + 2 * k] << 8 for k in range(8)]
        dinheiro = int.from_bytes(antes[i - 6:i - 2], "little")
        return antes[i - 1] == 2 and antes[i - 2] in (0, 1) and 0xFFFF in nome[1:] and dinheiro <= 999999
    perfil = [i for i in cand if perfil_ok(i)]
    alvo = perfil[:1] if perfil else []                 # o perfil do save vem antes das copias (menor endereco)
    print(f"{'nami_insignia':26} lutou {lutou} falas {falas} candidatos {len(cand)} perfil "
          f"{[hex(RAM0 + i) for i in perfil]}")
    if not (lutou and alvo):
        print(f"{'portao_com_insignia':26} sem o byte das insignias FALHOU")
        return False
    a = RAM0 + alvo[0]
    v.ir(*L.gba("Route11", 47, 20), espera=40)
    d.emu.memory.write_byte(a, d.emu.memory.unsigned[a] | BIT_RISING)
    advance(d, 3); d.wait(20)
    c = False
    for _ in range(2):
        c |= caixa_ao_andar(d, "LEFT")
    d.wait(60)
    v.foto(f"{pasta}/portao_com_insignia.png")
    w = rel(d.where())
    ok = not c and w == (ROUTE11, 45, 20)
    print(f"{'portao_com_insignia':26} {w} {'caixa' if c else ''} {'ok' if ok else 'FALHOU'}")
    return ok


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    v.rom = rom
    ok_total = True
    if "--insignia" not in sys.argv:                    # depuracao: so o caso com a insignia
        for c in CASOS:
            ok_total &= caso(v, *c, pasta)
        ok_total &= portao_sem_insignia(v, pasta)
        ok_total &= tunel(v, pasta)
    ok_total &= com_insignia(v, pasta)
    print("RESULTADO Route 11:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3]) else 1)
