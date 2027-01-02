#!/usr/bin/env python3
"""Teste dirigido da estacao de Voltara e dos trens de Lunia (03/12, Voltara etapa 4), na ROM de conteudo +
provas/visual + provas/porygon (warp pelo PC do quarto direto para o mapa: 240 = MAP_P01R0101, o terminal do porto de
Olivine, que faz o papel da estacao de Voltara; 197 = MAP_T25R0501, a estacao de Ferralia; 400 = MAP_T11R0601, a de
Tradepost).

Casos (cada um com warp novo, FLAG_HT_VOLTARA_DONE desligada): o atendente de cada estacao diz que os trens estao
suspensos; na estacao de Voltara, o funcionario e os dois viajantes falam.
Depois, uma sessao: no Data Center, vence o Vega e desliga os tres reles (FLAG_HT_VOLTARA_DONE); desce pelo elevador,
sai para Voltara, anda ate a estacao (o Hoc saiu da frente da porta) e entra; o atendente vende a viagem para
Ferralia; em Ferralia, recusa Voltara e vai para Tradepost; em Tradepost, volta para Voltara; sai da estacao e anda.
Uso: qa_voltara_estacao.py ROM ESTADO_DO_QUARTO PASTA [--sessao]
"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance, goto
from qa_voltara_ginasio import espera_luta, matriz
import lunia_mundo as L

VOLTARA, ESTACAO, FERRALIA, TRADEPOST, ANDAR2, SAGUAO = 59, 240, 197, 400, 403, 402
CASOS = [
    # nome, mapa, (x, y) do jogador, lado para ler
    ("atendente_voltara", ESTACAO, (7, 4), "UP"),
    ("funcionario", ESTACAO, (3, 7), "LEFT"),
    ("viajante", ESTACAO, (2, 6), "UP"),
    ("viajante2", ESTACAO, (11, 4), "RIGHT"),
    ("atendente_ferralia", FERRALIA, (6, 9), "UP"),
    ("atendente_tradepost", TRADEPOST, (14, 10), "UP"),
]


def caso(v, nome, mapa, xy, ler, pasta):
    d = v.d
    v.ir(*xy, espera=40, mapa=mapa)
    advance(d, 3); d.wait(20)
    d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(150)
    caixa = d.box_visible()
    v.foto(f"{pasta}/{nome}.png")
    advance(d, 10); d.wait(90)
    w = d.where()
    ok = caixa and w is not None and w[0] == mapa
    print(f"{nome:22} {w} {'caixa' if caixa else ''} {'ok' if ok else 'FALHOU'}")
    return ok


def viagem(d, respostas, foto=None):
    """Fala com o atendente (o jogador ja esta de frente para ele): a fala de boas-vindas, depois uma pergunta por
    resposta ("A" = sim, "B" = nao); com um sim, a fala do embarque e o trem. Devolve where() no fim."""
    # o texto do HGSS aparece letra a letra: cada tecla so depois de a fala (e o menu SIM/NAO) terminar de aparecer
    d.press("A", 4, 60); d.wait(300)                          # fala com o atendente: boas-vindas
    d.press("A", 4, 40); d.wait(300)                          # proxima: a 1a pergunta e o menu SIM/NAO
    for k, r in enumerate(respostas):
        if foto and k == 0:
            foto()
        d.press(r, 4, 40); d.wait(300)                        # responde; um nao mostra a proxima pergunta
    d.press("A", 4, 40); d.wait(60)                           # a fala do embarque (ou a de "volte sempre")
    d.wait(500)                                               # a tela escurece, o sinal e o warp
    advance(d, 6); d.wait(60)
    return d.where()


def sessao(v, pasta):
    d = v.d
    # Data Center: Vega e os tres reles (a mesma rota do qa_voltara_ginasio)
    v.ir(7, 3, espera=40, mapa=ANDAR2)
    advance(d, 3); d.wait(20)
    walk(d, ["DOWN"])
    venceu = espera_luta(d)

    def rele():
        d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
        c = d.box_visible()
        d.press("A", 8, 30); d.wait(60); d.press("A", 8, 30); d.wait(150)
        advance(d, 16); d.wait(60)
        return c
    walk(d, ["LEFT"] * 4); walk(d, ["DOWN"]); walk(d, ["LEFT"])
    r1 = rele()
    walk(d, ["RIGHT"]); walk(d, ["UP"])
    r2 = rele()
    walk(d, ["RIGHT"] * 8); walk(d, ["DOWN"]); walk(d, ["RIGHT"])
    r3 = rele()
    goto(d, v.rom, (7, 3), [(0, 0)], ANDAR2, pasta, "andar2", matrix=matriz(v.rom, ANDAR2), avoid={(7, 5), (4, 6)}, golpe=0)
    walk(d, ["UP"]); d.wait(240)
    # o recruta 2 do saguao ve o jogador na chegada, anda ate ele e so fala uns 390 quadros depois do elevador; com 8 esperas a
    # luta caia no fight() do goto, que trocava de golpe com a Choice Band, e o time perdia
    espera_luta(d, 40)
    advance(d, 6); d.wait(60)
    goto(d, v.rom, (11, 13), [(0, 0)], SAGUAO, pasta, "saguao", matrix=matriz(v.rom, SAGUAO), max_steps=200, golpe=0)
    walk(d, ["DOWN"]); walk(d, ["DOWN"]); d.wait(240)
    advance(d, 8); d.wait(90)
    # a pe ate a frente da estacao (27,18: o Hoc saiu com FLAG_HT_VOLTARA_DONE) e entra
    celulas = [(bx, by) for bx in range(7, 9) for by in range(1, 3)]
    npcs = {L.gba("Voltara", *p) for p in ((12, 20), (40, 20), (20, 26), (32, 40), (50, 37))}
    goto(d, v.rom, L.gba("Voltara", 27, 18), celulas, VOLTARA, pasta, "voltara", avoid=npcs, max_steps=200, golpe=0)
    perto = d.where()
    walk(d, ["UP"]); d.wait(240)
    dentro = d.where()
    v.foto(f"{pasta}/estacao_dentro.png")
    # ate a frente do atendente (7,4)
    goto(d, v.rom, (7, 4), [(0, 0)], ESTACAO, pasta, "estacao", matrix=matriz(v.rom, ESTACAO),
         avoid={(7, 3), (2, 7), (2, 5), (12, 4)}, max_steps=120, golpe=0)
    d.press("UP", 4, 20)
    balcao = d.where()
    ferralia = viagem(d, ["A"], foto=lambda: v.foto(f"{pasta}/pergunta_ferralia.png"))
    v.foto(f"{pasta}/chegada_ferralia.png")
    d.press("UP", 4, 20)
    tradepost = viagem(d, ["B", "A"], foto=lambda: v.foto(f"{pasta}/pergunta_voltara.png"))
    v.foto(f"{pasta}/chegada_tradepost.png")
    d.press("UP", 4, 20)
    voltara = viagem(d, ["A"])
    v.foto(f"{pasta}/chegada_voltara.png")
    # sai da estacao e anda em Voltara
    goto(d, v.rom, (7, 10), [(0, 0)], ESTACAO, pasta, "estacao2", matrix=matriz(v.rom, ESTACAO),
         avoid={(7, 3), (2, 7), (2, 5), (12, 4)}, max_steps=120, golpe=0)
    walk(d, ["DOWN"]); walk(d, ["DOWN"]); d.wait(240)
    advance(d, 4); d.wait(60)
    fora = d.where()
    for p in ("DOWN", "LEFT", "RIGHT", "RIGHT"):
        walk(d, [p]); d.wait(10)
    depois = d.where()
    v.foto(f"{pasta}/estacao_saida.png")
    porta = L.gba("Voltara", 27, 18)
    ok = (venceu and r1 and r2 and r3 and dentro is not None and dentro[0] == ESTACAO
          and balcao is not None and balcao[1:] == (7, 4)
          and ferralia is not None and ferralia == (FERRALIA, 6, 9)
          and tradepost is not None and tradepost == (TRADEPOST, 14, 10)
          and voltara is not None and voltara == (ESTACAO, 7, 4)
          and fora is not None and fora[0] == VOLTARA and (fora[1], fora[2]) == porta and depois != fora)
    print(f"sessao: vega {venceu} reles {r1} {r2} {r3} perto {perto} dentro {dentro} balcao {balcao}")
    print(f"        ferralia {ferralia} tradepost {tradepost} voltara {voltara} fora {fora} -> {depois}")
    print("sessao estacao:", "ok" if ok else "FALHOU")
    return ok


def main(rom, estado, pasta, so_sessao=False):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    v.rom = rom
    ok = True
    if not so_sessao:
        for c in CASOS:
            ok &= caso(v, *c, pasta)
    ok &= sessao(v, pasta)
    print("RESULTADO estacao de Voltara:", "ok" if ok else "FALHOU")
    return ok


if __name__ == "__main__":
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3], so_sessao="--sessao" in sys.argv) else 1)
