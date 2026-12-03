#!/usr/bin/env python3
"""Teste dirigido do Data Center de Voltara (03/12, etapa 2), na ROM de conteudo + provas/visual + provas/porygon (warp
pelo PC do quarto direto para o mapa: 402 = MAP_T11R0701, o saguao da Silph; 403 = MAP_T11R0702, o 2o andar).

Casos (cada um com warp novo): a porta de Voltara leva ao saguao e a saida volta para a frente dela (o tile da direita
da porta dupla fica atras do recruta ate falar com o Hoc, e o warp novo volta ao estado salvo: ele e conferido no JSON
da zona e na grade); o elevador sobe ao 2o andar e desce; as duas telas; cada recruta luta pela visao; o Vega luta pela visao; com o
Vega de pe, o rele fica de guarda; o log; o ROTOM preso.
Depois, numa sessao so (2o andar): vence o Vega, desliga os tres reles (a fala da energia de volta no terceiro), pega o
ROTOM e o aparelho some; o primeiro rele ja esta desligado.
Uso: qa_voltara_datacenter.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
from qa_route3 import batalha
import lunia_mundo as L

VOLTARA, SAGUAO, ANDAR2 = 59, 402, 403
CASOS = [
    # nome, mapa (ou "Voltara" com coordenada do GBA), (x, y), passos, lado para ler ou None, condicao
    ("porta_esquerda", "Voltara", (48, 17), ["UP"], None, ("mapa", SAGUAO)),
    ("saida", SAGUAO, (11, 13), ["DOWN", "DOWN"], None, ("voltara", [(48, 17), (49, 17), (48, 18), (49, 18)])),
    ("elevador_sobe", SAGUAO, (3, 3), ["UP"], None, ("mapa", ANDAR2)),
    ("elevador_desce", ANDAR2, (7, 3), ["UP"], None, ("mapa", SAGUAO)),
    ("tela_esquerda", SAGUAO, (5, 3), [], "UP", "caixa"),
    ("tela_direita", SAGUAO, (17, 3), [], "UP", "caixa"),
    ("recruta_1", SAGUAO, (18, 9), ["UP", "UP"], None, "batalha"),
    ("recruta_2", SAGUAO, (3, 5), ["UP", "UP"], None, "batalha"),
    ("vega", ANDAR2, (7, 3), ["DOWN"], None, "batalha"),
    ("rele_de_guarda", ANDAR2, (1, 5), [], "UP", "caixa"),
    ("log", ANDAR2, (10, 4), [], "UP", "caixa"),
    ("rotom_preso", ANDAR2, (4, 7), [], "UP", "caixa"),
]


def caso(v, nome, mapa, xy, passos, ler, cond, pasta):
    d = v.d
    if mapa == "Voltara":
        v.ir(*L.gba("Voltara", *xy), espera=40)
    else:
        v.ir(*xy, espera=40, mapa=mapa)
    advance(d, 3); d.wait(20)
    houve = False
    for p in passos:
        antes = d.where()
        walk(d, [p])
        if cond == "batalha" or p == "UP":
            for _ in range(20 if d.where() == antes else 13):
                if d.box_visible() or not d.top_is_field():
                    houve |= batalha(d)
                    break
                d.wait(15)
    if isinstance(cond, tuple) and cond[0] == "mapa" and d.where() and d.where()[0] != cond[1]:
        for p in passos:                                     # uma luta na chegada come o passo: de novo
            walk(d, [p])
    d.wait(150 if isinstance(cond, tuple) else 60)
    caixa = False
    if ler:
        d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(150)
        caixa = d.box_visible()
    v.foto(f"{pasta}/{nome}.png")
    advance(d, 10); d.wait(40)
    w = d.where()
    m = w[0] if w else None
    if isinstance(cond, tuple) and cond[0] == "mapa":
        ok = m == cond[1]
    elif isinstance(cond, tuple) and cond[0] == "voltara":
        ox, oy = L.ORIGENS["Voltara"]
        ok = m == VOLTARA and (w[1] - ox, w[2] - oy) in cond[1]
    elif cond == "batalha":
        ok = houve
    else:
        ok = caixa
    print(f"{nome:20} {w} {'caixa' if caixa else ''} {'batalha' if houve else ''} {'ok' if ok else 'FALHOU'}")
    return ok


def ler(d, lado, sim=False):
    """Vira para o lado, aperta A e devolve se abriu caixa; com sim=True responde SIM (A) ao sim/nao do rele e fecha as
    falas com B (B no sim/nao seria NAO)."""
    d.press(lado, 4, 20); d.press("A", 4, 60); d.wait(120)
    caixa = d.box_visible()
    if sim:                                                  # o 1o A termina o texto (o sim/nao so aparece depois)
        d.press("A", 8, 30); d.wait(60); d.press("A", 8, 30); d.wait(90)
    advance(d, 10); d.wait(60)
    return caixa


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    for c in ([] if "--sessao" in sys.argv else CASOS):      # --sessao: so a sessao (depuracao)
        ok_total &= caso(v, *c, pasta)
    # sessao: Vega, os tres reles, o ROTOM
    v.ir(7, 3, espera=40, mapa=ANDAR2)
    advance(d, 3); d.wait(20)
    walk(d, ["DOWN"])
    venceu = False
    for _ in range(20):
        if d.box_visible() or not d.top_is_field():
            venceu = batalha(d); break
        d.wait(15)
    # depois da luta o Vega fica colado no jogador, em (7,5): pela linha 4 ate (3,4), desce e vai a (2,5)
    walk(d, ["LEFT"] * 4); walk(d, ["DOWN"]); walk(d, ["LEFT"])
    pos = [d.where()]
    r1 = ler(d, "UP", sim=True)                                # maquina hexagonal da esquerda
    walk(d, ["RIGHT"]); walk(d, ["UP"])                        # (3,4), de frente para o console da esquerda
    pos.append(d.where())
    r2 = ler(d, "UP", sim=True)
    walk(d, ["RIGHT"] * 8); walk(d, ["DOWN"]); walk(d, ["RIGHT"])   # (12,5), embaixo da maquina da direita (de lado
    pos.append(d.where())                                      # ela nao responde, como as outras da parede)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
    d.press("A", 8, 30); d.wait(60); d.press("A", 8, 30); d.wait(150)   # SIM; "went dark" e a energia de volta
    r3 = d.box_visible()
    v.foto(f"{pasta}/sessao_rele3.png")
    advance(d, 16); d.wait(60)
    walk(d, ["LEFT"]); walk(d, ["UP"]); walk(d, ["LEFT"] * 7); walk(d, ["DOWN"])   # pela linha 4 (o Vega esta em
                                                               # 7,5) ate (4,5), em cima do ROTOM
    d.press("DOWN", 4, 20); d.press("A", 4, 60); d.wait(120)
    rot = d.box_visible()
    v.foto(f"{pasta}/sessao_rotom.png")
    for _ in range(40):                                        # a fala, o fanfarra, o apelido (NAO: B) e o fim
        if not d.box_visible():
            break
        d.press("B", 4, 30); d.wait(30)
    d.wait(90)
    lugar = d.where()
    d.press("A", 4, 60); d.wait(90)                            # ainda virado para baixo (DOWN andaria: o tile vagou)
    # o aparelho saiu (nada para ler na frente dele): o presente so roda inteiro com FLAG_HT_VOLTARA_DONE, que so liga
    # com os tres reles apagados, e os reles so apagam com o Vega vencido
    sumiu = lugar == (ANDAR2, 4, 5) and not d.box_visible()
    v.foto(f"{pasta}/sessao_depois.png")
    advance(d, 6); d.wait(30)
    for _ in range(4):                                         # de volta ao rele 1: (2,5) (o 1o toque pode so virar)
        if d.where() == (ANDAR2, 2, 5):
            break
        walk(d, ["LEFT"])
    pos.append(d.where())
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(90)
    desligado = d.box_visible()
    v.foto(f"{pasta}/sessao_rele1_desligado.png")
    advance(d, 6)
    print("posicoes:", pos, "rotom:", lugar)
    print(f"sessao: vega {venceu} reles {r1} {r2} {r3} rotom {rot} aparelho_sumiu {sumiu} rele1_de_novo {desligado}")
    ok_total &= venceu and r1 and r2 and r3 and rot and sumiu and desligado
    print("RESULTADO Data Center:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
