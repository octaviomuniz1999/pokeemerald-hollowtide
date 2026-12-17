#!/usr/bin/env python3
"""Teste dirigido da Storm Trail (17/12, Cap. 12 etapa 1), na ROM de conteudo + provas/visual + provas/porygon (warp
pelo PC do quarto: a trilha ainda nao liga a pe com nada). 32 = MAP_R28 (a trilha, celulas 3-4,11), 90 = MAP_T31 (as
18 linhas de cima da trilha, celulas 3-4,10, o header da crista), 422 = MAP_R16R0301 (Passway Village).

Casos (coordenadas do GBA, PalmStormTrail 40x50): as tres escadas (encosta de baixo, nivel 1 -> encosta do Steven,
nivel 2 -> largo do desfiladeiro, nivel 3 -> o alto, nivel 4), andando pelo desfiladeiro do Leon ate o alto (troca de
header R28 -> T31 no caminho); os paredoes nao deixam passar (subindo e descendo fora da escada, e as paredes do
desfiladeiro dos dois lados); as bordas do mapa (oeste e leste: o enchimento de arvores segura; ao norte, desde a etapa
1b, a divisa com a crista, qa_storm_mapas.py); as pedras
soltas sao bloco de rocha (nao passa); os 3 itens do GBA (Max Elixir, Full Restore, Max Revive); a saida sul
provisoria (as setas do caminho levam a porta do Centro da Passway).
Uso: qa_storm.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
from qa_route7 import andar
import lunia_mundo as L

TRILHA, ALTO, PASSWAY = 32, 90, 422

CASOS = [
    # nome, (x, y) do GBA na trilha, passos, lado para ler ou None, condicao (mapa, x, y) ou "caixa"
    ("escada_de_baixo", (19, 46), ["UP"] * 4, None, (TRILHA, 19, 42)),
    ("escada_do_meio", (8, 32), ["UP"] * 4, None, (TRILHA, 8, 28)),
    ("desfiladeiro_ate_o_alto", (8, 27), ["UP"] * 15, None, (ALTO, 8, 12)),
    ("paredao_de_baixo_subindo", (25, 45), ["UP"] * 3, None, (TRILHA, 25, 45)),
    ("paredao_do_meio_descendo", (25, 28), ["DOWN"] * 3, None, (TRILHA, 25, 28)),
    ("paredao_de_cima_subindo", (20, 24), ["UP"] * 3, None, (TRILHA, 20, 24)),
    ("paredao_de_cima_descendo", (20, 21), ["DOWN"] * 3, None, (TRILHA, 20, 21)),
    ("desfiladeiro_parede_oeste", (9, 20), ["LEFT"] * 4, None, (TRILHA, 7, 20)),
    ("desfiladeiro_parede_leste", (9, 20), ["RIGHT"] * 4, None, (TRILHA, 11, 20)),
    ("escada_do_alto_sem_atalho", (5, 15), ["RIGHT"] * 3, None, (ALTO, 5, 15)),
    ("borda_oeste", (2, 28), ["LEFT"] * 4, None, (TRILHA, 0, 28)),
    ("borda_leste", (37, 31), ["RIGHT"] * 4, None, (TRILHA, 39, 31)),
    # (17/12, etapa 1b) a crista entrou acima da trilha: a borda norte virou a divisa (deslocamento 0, como no GBA); 3
    # passos para o norte de (20,1) chegam a linha 44 da crista (y -2 na conta da trilha), no mesmo header MAP_T31
    ("divisa_norte_para_a_crista", (20, 1), ["UP"] * 3, None, (ALTO, 20, -2)),
    ("borda_sul_fora_da_seta", (25, 48), ["DOWN"] * 3, None, (TRILHA, 25, 49)),
    ("pedra_solta", (26, 47), ["UP"] * 2, None, (TRILHA, 26, 47)),
    ("item_max_elixir", (30, 48), [], "UP", "caixa"),
    ("item_full_restore", (35, 28), [], "RIGHT", "caixa"),
    ("item_max_revive", (14, 4), [], "UP", "caixa"),
]


def rel(w):
    if w and w[0] in (TRILHA, ALTO):
        o = L.ORIGENS["StormTrail"]
        return (w[0], w[1] - o[0], w[2] - o[1])
    if w and w[0] == PASSWAY:
        o = L.ORIGENS["Passway"]
        return (w[0], w[1] - o[0], w[2] - o[1])
    return w


def caso(v, nome, xy, passos, ler, cond, pasta):
    d = v.d
    v.ir(*L.gba("StormTrail", *xy), espera=40)
    advance(d, 3); d.wait(20)
    houve = andar(d, passos) if passos else False
    d.wait(90)
    caixa = False
    if ler:
        d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(120)
        caixa = d.box_visible()
    v.foto(f"{pasta}/{nome}.png")
    advance(d, 10); d.wait(40)
    w = rel(d.where())
    ok = (w == cond and not houve) if isinstance(cond, tuple) else caixa
    print(f"{nome:28} {w} {'batalha' if houve else ''} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    return ok


def saida_sul(v, pasta):
    """Saida sul provisoria: a seta do caminho (19-20, 49) leva a porta do Centro da Passway (5,16), e o jogador sai
    um passo para baixo."""
    d = v.d
    res = []
    for x in (19, 20):
        v.ir(*L.gba("StormTrail", x, 47), espera=40)
        advance(d, 3); d.wait(20)
        for _ in range(4):
            walk(d, ["DOWN"]); d.wait(30)
            if d.where() and d.where()[0] == PASSWAY:
                break
        d.wait(300)
        w = rel(d.where())
        v.foto(f"{pasta}/saida_sul_{x}.png")
        res.append(w)
    ok = all(w is not None and w[0] == PASSWAY and w[1:] in ((5, 16), (5, 17)) for w in res)
    print(f"{'saida_sul_provisoria':28} {res} {'ok' if ok else 'FALHOU'}")
    return ok


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    v.rom = rom
    ok_total = True
    for c in CASOS:
        ok_total &= caso(v, *c, pasta)
    ok_total &= saida_sul(v, pasta)
    print("RESULTADO Storm Trail:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3]) else 1)
