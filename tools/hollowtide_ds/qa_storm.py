#!/usr/bin/env python3
"""Teste dirigido da Storm Trail (17/12, Cap. 12 etapa 1), na ROM de conteudo + provas/visual + provas/porygon (warp
pelo PC do quarto; no jogo a trilha liga com a Passway pela casa de portao, e a escada da Passway pede o pos-jogo). 32 = MAP_R28 (a trilha, celulas 3-4,10-11; desde 24/12 a
trilha inteira), 90 = MAP_T31 (a crista, da linha 38 para cima), 142 = MAP_R43R0101 (a casa de portao, 24/12), 422 = MAP_R16R0301 (Passway Village).

Casos (coordenadas do GBA, PalmStormTrail 40x50): as tres escadas (encosta de baixo, nivel 1 -> encosta do Steven,
nivel 2 -> largo do desfiladeiro, nivel 3 -> o alto, nivel 4), andando pelo desfiladeiro do Leon ate o alto; os paredoes nao deixam passar (subindo e descendo fora da escada, e as paredes do
desfiladeiro dos dois lados); as bordas do mapa (oeste e leste: o enchimento de arvores segura; ao norte, desde a etapa
1b, a divisa com a crista, qa_storm_mapas.py); as pedras
soltas sao bloco de rocha (nao passa); os 3 itens do GBA (Max Elixir, Full Restore, Max Revive); a saida sul (24/12: a
porta norte da casa de portao, 19-20,45, e a porta sul dela no alto da escada da Passway, 17-18,5); da Passway a trilha e de
volta: sem FLAG_HT_POSTGAME_DATA o gatilho da escada (17,9) devolve o jogador; com ela (escrita na RAM), ele sobe a
escada, o portao leva ao pe da trilha e traz de volta e ele desce a escada sem o gatilho.
Uso: qa_storm.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
from qa_route7 import andar
from qa_liga3 import Flags, FLAGS_OFS
import lunia_mundo as L

TRILHA, ALTO, PASSWAY, PORTAO = 32, 90, 422, 142
FLAG_HT_POSTGAME_DATA = 110               # FLAG_GOT_TM05_FROM_ROUTE_32_MAN (flags.json)

CASOS = [
    # nome, (x, y) do GBA na trilha, passos, lado para ler ou None, condicao (mapa, x, y) ou "caixa"
    ("escada_de_baixo", (18, 45), ["RIGHT"] + ["UP"] * 3, None, (TRILHA, 19, 42)),
    ("escada_do_meio", (8, 32), ["UP"] * 4, None, (TRILHA, 8, 28)),
    ("desfiladeiro_ate_o_alto", (8, 27), ["UP"] * 15, None, (TRILHA, 8, 12)),
    ("paredao_de_baixo_subindo", (25, 45), ["UP"] * 3, None, (TRILHA, 25, 45)),
    ("paredao_do_meio_descendo", (25, 28), ["DOWN"] * 3, None, (TRILHA, 25, 29)),
    ("paredao_de_cima_subindo", (20, 24), ["UP"] * 3, None, (TRILHA, 20, 24)),
    ("paredao_de_cima_descendo", (20, 21), ["DOWN"] * 3, None, (TRILHA, 20, 22)),
    ("desfiladeiro_parede_oeste", (9, 20), ["LEFT"] * 4, None, (TRILHA, 7, 20)),
    ("desfiladeiro_parede_leste", (9, 20), ["RIGHT"] * 4, None, (TRILHA, 11, 20)),
    ("escada_do_alto_sem_atalho", (5, 15), ["RIGHT"] * 3, None, (TRILHA, 5, 15)),
    ("borda_oeste", (2, 28), ["LEFT"] * 4, None, (TRILHA, 0, 28)),
    ("borda_leste", (37, 31), ["RIGHT"] * 4, None, (TRILHA, 39, 31)),
    # (17/12, etapa 1b) a crista entrou acima da trilha: a borda norte virou a divisa (deslocamento 0, como no GBA); 3
    # passos para o norte de (20,1) chegam a linha 44 da crista (y -2 na conta da trilha), no header da trilha (24/12)
    ("divisa_norte_para_a_crista", (20, 1), ["UP"] * 3, None, (TRILHA, 20, -2)),
    ("borda_sul_fora_do_portao", (25, 48), ["DOWN"] * 3, None, (TRILHA, 25, 49)),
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
    """Saida sul (24/12): a porta norte da casa de portao (19-20, 45) leva para dentro dela (R43R0101), e a porta sul de la ao
    alto da escada da Passway (17-18, 5). Na chegada a uma porta para o norte o HGSS anda sozinho um passo para o sul:
    o jogador para em (17, 6)."""
    d = v.d
    res = []
    for x in (19, 20):
        v.ir(*L.gba("StormTrail", x, 44), espera=40)
        advance(d, 3); d.wait(20)
        dentro = passos_ate(d, "DOWN", PORTAO, 4)
        v.foto(f"{pasta}/portao_dentro_{x}.png")
        w = passos_ate(d, "DOWN", PASSWAY, 14)
        v.foto(f"{pasta}/saida_sul_{x}.png")
        res.append((dentro[0] if dentro else None, w))
    ok = res == [(PORTAO, (PASSWAY, 17, 6))] * 2
    print(f"{'saida_sul_para_a_passway':28} {res} {'ok' if ok else 'FALHOU'}")
    return ok


def passos_ate(d, lado, mapa, n):
    """Anda para `lado` ate o jogador estar no `mapa` (no maximo n passos); espera o fade do warp."""
    for _ in range(n):
        if d.where() and d.where()[0] == mapa:          # confere antes do passo: a chegada e numa seta, e um passo a
            break                                       # mais tiraria o jogador dela
        walk(d, [lado]); d.wait(60)
    d.wait(300)
    return rel(d.where())


def passway_e_volta(v, fl, pasta):
    """Da Passway a trilha e de volta (17/12). Sem FLAG_HT_POSTGAME_DATA o gatilho da escada (17,9) mostra a fala e
    devolve o jogador para (17,10). Com a flag (escrita na RAM, no endereco que o gatilho acabou de ler): sobe a escada
    de (17,11) ate a porta do portao (17,5), atravessa e sai na porta norte, ao pe da trilha (19,45); volta e para em (17,6);
    e desce a escada ate (17,15) sem fala nenhuma."""
    d = v.d
    v.ir(*L.gba("Passway", 17, 11), espera=40)
    advance(d, 3); d.wait(20)
    walk(d, ["UP"]); d.wait(30); walk(d, ["UP"]); d.wait(90)
    fala = d.box_visible()
    v.foto(f"{pasta}/passway_escada_sem_flag.png")
    advance(d, 10); d.wait(90)
    barrado = rel(d.where())
    ok_b = fala and barrado == (PASSWAY, 17, 10) and fl(FLAG_HT_POSTGAME_DATA) is False
    print(f"{'passway_escada_sem_flag':28} {barrado} {'fala' if fala else ''} {'ok' if ok_b else 'FALHOU'}")
    v.ir(*L.gba("Passway", 17, 11), espera=40)
    advance(d, 3); d.wait(20)
    a_ = fl.p + FLAGS_OFS + FLAG_HT_POSTGAME_DATA // 8
    d.emu.memory.write_byte(a_, d.emu.memory.unsigned[a_] | 1 << FLAG_HT_POSTGAME_DATA % 8)
    passos_ate(d, "UP", PORTAO, 12)
    v.foto(f"{pasta}/passway_para_o_portao.png")
    subiu = passos_ate(d, "UP", TRILHA, 14)
    v.foto(f"{pasta}/passway_para_trilha.png")
    passos_ate(d, "DOWN", PORTAO, 4)
    desceu = passos_ate(d, "DOWN", PASSWAY, 14)
    v.foto(f"{pasta}/trilha_para_passway.png")
    falas = 0
    for _ in range(9):
        walk(d, ["DOWN"]); d.wait(30)
        falas += d.box_visible()
    fim = rel(d.where())
    v.foto(f"{pasta}/passway_desce_a_escada.png")
    ok_f = (subiu == (TRILHA, 19, 45) and desceu == (PASSWAY, 17, 6) and fim == (PASSWAY, 17, 15) and not falas
            and fl(FLAG_HT_POSTGAME_DATA) is True)
    print(f"{'passway_trilha_e_volta':28} subiu {subiu} desceu {desceu} escada {fim} falas {falas} "
          f"{'ok' if ok_f else 'FALHOU'}")
    return ok_b and ok_f


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    v.rom = rom
    fl = Flags(v.d)
    ok_total = True
    for c in CASOS:
        ok_total &= caso(v, *c, pasta)
    ok_total &= saida_sul(v, pasta)
    ok_total &= passway_e_volta(v, fl, pasta)
    print("RESULTADO Storm Trail:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3]) else 1)
