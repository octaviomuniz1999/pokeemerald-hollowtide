#!/usr/bin/env python3
"""Teste dirigido do ginasio de Voltara (03/12, etapa 3), na ROM de conteudo + provas/visual + provas/porygon (warp
pelo PC do quarto direto para o mapa: 410 = MAP_T11GYM0101, o ginasio de Saffron; 403 = MAP_T11R0702, o 2o andar do
Data Center).

Casos (cada um com warp novo): a porta do ginasio esta trancada (FLAG_HT_VOLTARA_DONE desligada: fala e o jogador
volta um tile); a saida do ginasio leva a frente da porta em Voltara; as estatuas e o guia falam; o 1o painel leva a
sala de baixo a direita; cada treinador luta pela visao, na sala dele; o painel da sala de cima a esquerda leva ao
centro; depois de sair de cada porta de Voltara (Centro, Mart, as duas casas, o Data Center e o ginasio), o jogador
anda.
Depois, duas sessoes:
- o Hoc: fala, luta, da a insignia, a TM e o recado do Riven; falando de novo, nao luta (a fala de depois); o painel do
  centro volta a entrada, e o guia diz a fala de depois;
- a porta aberta: no Data Center, vence o Vega e desliga os tres reles (FLAG_HT_VOLTARA_DONE); desce pelo elevador, sai
  para Voltara, anda ate a porta do ginasio e entra.
Uso: qa_voltara_ginasio.py ROM ESTADO_DO_QUARTO PASTA [--sessao]
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance, goto
from qa_route3 import batalha
import lunia_mundo as L

VOLTARA, GINASIO, SAGUAO, ANDAR2 = 59, 410, 402, 403
CASOS = [
    # nome, mapa (ou "Voltara" com coordenada do GBA), (x, y), passos, lado para ler ou None, condicao
    ("porta_trancada", "Voltara", (41, 32), ["UP"], None, ("voltara", [(41, 32)], True)),
    ("saida", GINASIO, (15, 27), ["DOWN", "DOWN"], None, ("voltara", [(41, 31), (41, 32)], False)),
    ("estatua", GINASIO, (13, 24), [], "UP", "caixa"),
    ("guia", GINASIO, (16, 24), [], "UP", "caixa"),
    ("painel_entrada", GINASIO, (18, 23), ["UP"], None, ("lugar", GINASIO, (28, 25))),
    ("marcos", GINASIO, (29, 24), ["LEFT"], None, "batalha"),
    ("conor", GINASIO, (29, 14), ["LEFT"], None, "batalha"),
    ("paxton", GINASIO, (1, 15), ["RIGHT"], None, "batalha"),
    ("painel_centro", GINASIO, (2, 8), ["UP"], None, ("lugar", GINASIO, (18, 17))),
]


def matriz(rom, mapa):
    """Matriz do header (tabela de headers do arm9, como hgss_catalog)."""
    import ndspy.rom
    from hgss_catalog import HDR
    a9 = ndspy.rom.NintendoDSRom.fromFile(rom).loadArm9()
    sec = next(s for s in a9.sections if s.ramAddress <= HDR < s.ramAddress + len(s.data))
    return struct.unpack_from("<H", sec.data, HDR - sec.ramAddress + 24 * mapa + 4)[0]


def espera_luta(d, n=20):
    for _ in range(n):
        if d.box_visible() or not d.top_is_field():
            return batalha(d)
        d.wait(15)
    return False


def caso(v, nome, mapa, xy, passos, ler, cond, pasta):
    d = v.d
    if mapa == "Voltara":
        v.ir(*L.gba("Voltara", *xy), espera=40)
    else:
        v.ir(*xy, espera=40, mapa=mapa)
    advance(d, 3); d.wait(20)
    houve, caixa = False, False
    for p in passos:
        walk(d, [p])
        if cond == "batalha":
            houve |= espera_luta(d)
    if isinstance(cond, tuple) and cond[0] == "voltara":
        for _ in range(12):                                   # a fala da porta trancada (ou a troca de mapa)
            if d.box_visible():
                caixa = True
                break
            d.wait(15)
    d.wait(150 if isinstance(cond, tuple) else 60)
    if ler:
        d.press(ler, 4, 20); d.press("A", 4, 60); d.wait(150)
        caixa = d.box_visible()
    v.foto(f"{pasta}/{nome}.png")
    advance(d, 10); d.wait(90)
    w = d.where()
    m = w[0] if w else None
    if isinstance(cond, tuple) and cond[0] == "voltara":
        ox, oy = L.ORIGENS["Voltara"]
        ok = m == VOLTARA and (w[1] - ox, w[2] - oy) in cond[1] and (caixa or not cond[2])
    elif isinstance(cond, tuple) and cond[0] == "lugar":
        ok = w is not None and (w[0], w[1], w[2]) == (cond[1],) + cond[2]
    elif cond == "batalha":
        ok = houve
    else:
        ok = caixa
    print(f"{nome:20} {w} {'caixa' if caixa else ''} {'batalha' if houve else ''} {'ok' if ok else 'FALHOU'}")
    return ok


# saidas de Voltara (mapa interior, tile acima do warp de saida): o jogador tem de andar depois de sair (03/12: com um
# modelo a mais na lista de construcoes 11, o jogo travava na saida de toda porta de Voltara)
SAIDAS = [("centro", 501, (8, 18)), ("mart", 500, (4, 10)), ("casa1", 399, (4, 7)), ("casa2", 404, (8, 10)),
          ("data_center", SAGUAO, (11, 13)), ("ginasio", GINASIO, (15, 27))]


def saidas_andam(v, pasta):
    d = v.d
    ok = True
    for nome, mapa, xy in SAIDAS:
        v.ir(*xy, espera=40, mapa=mapa)
        advance(d, 3); d.wait(20)
        walk(d, ["DOWN"]); walk(d, ["DOWN"]); d.wait(240)
        advance(d, 8); d.wait(90)                      # a fala do recruta (Data Center) ou da porta trancada (ginasio)
        fora = d.where()
        for p in ("DOWN", "LEFT", "LEFT", "RIGHT", "RIGHT", "RIGHT"):
            walk(d, [p]); d.wait(10)
        depois = d.where()
        anda = fora is not None and fora[0] == VOLTARA and depois != fora
        v.foto(f"{pasta}/saida_{nome}.png")
        print(f"saida {nome:12} {fora} -> {depois} {'ok' if anda else 'FALHOU'}")
        ok &= anda
    return ok


def sessao_hoc(v, pasta):
    d = v.d
    v.ir(15, 15, espera=40, mapa=GINASIO)
    advance(d, 3); d.wait(20)
    walk(d, ["UP"])                                           # (15,14), de frente para o Hoc (15,13)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
    fala = d.box_visible()
    v.foto(f"{pasta}/hoc_fala.png")
    # a fala de antes, a luta e, depois dela, a insignia (fanfarra), a TM161 (Volt Switch), a fala da TM e o recado do
    # Riven: aperta A enquanto houver caixa ou batalha; as falas depois da luta sao contadas e fotografadas
    lutou, falas, calmo = False, 0, 0
    for _ in range(900):
        campo = d.top_is_field()
        if not campo:
            lutou = True; calmo = 0
            d.press("A", 4, 20); continue
        if d.box_visible():
            calmo = 0
            if lutou:
                falas += 1
                if falas in (2, 6, 10, 14):
                    v.foto(f"{pasta}/hoc_depois_{falas:02d}.png")
            d.press("A", 4, 40); continue
        calmo += 1
        if calmo >= 8 and (lutou or calmo >= 40):
            break
        d.wait(15)
    advance(d, 6); d.wait(60)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
    de_novo = d.box_visible()
    v.foto(f"{pasta}/hoc_de_novo.png")
    luta_de_novo = False
    for _ in range(12):
        if not d.top_is_field():
            luta_de_novo = True
            break
        d.press("A", 4, 30); d.wait(30)
    advance(d, 6); d.wait(60)
    # o painel do centro (12,17) volta a entrada (15,23); o guia (16,23) fica a direita
    for _ in range(6):                                         # pelo tapete (so anda para cima e para baixo) ate (15,17)
        if d.where() and d.where()[2] >= 17:
            break
        walk(d, ["DOWN"])
    for _ in range(5):                                         # e pela linha 17 ate o painel (12,17)
        w = d.where()
        if not w or w[0] != GINASIO or (w[1], w[2]) == (15, 23):
            break
        walk(d, ["LEFT"]); d.wait(30)
    d.wait(240)
    entrada = d.where()
    d.press("RIGHT", 4, 20); d.press("A", 4, 60); d.wait(120)
    guia = d.box_visible()
    v.foto(f"{pasta}/guia_depois.png")
    advance(d, 8)
    print(f"sessao Hoc: fala {fala} luta {lutou} falas_depois {falas} de_novo {de_novo} lutou_de_novo {luta_de_novo} "
          f"entrada {entrada} guia_depois {guia}")
    return fala and lutou and falas >= 4 and de_novo and not luta_de_novo and entrada == (GINASIO, 15, 23) and guia


def sessao_porta(v, pasta, tentativas_extra=2):
    """Data Center: Vega e os tres reles (a mesma rota do qa_voltara_datacenter); depois a pe ate o ginasio.
    A luta com o recruta 2 do saguao pode ser perdida (fight() do qa_cap1 alterna golpes sem garantia de vitoria): o
    jogador acorda no Centro e a rota ate o saguao nao existe. Nesse caso a sessao inteira e refeita (v.ir recarrega o
    estado do PC), no maximo tentativas_extra vezes; se continuar falhando, imprime o motivo e devolve False."""
    for n in range(tentativas_extra + 1):
        try:
            r = _sessao_porta(v, pasta)
        except Exception as e:                                         # nunca excecao: motivo e False
            print(f"sessao porta: FALHOU ({type(e).__name__}: {e})")
            return False
        if r != "derrota":
            return bool(r)
        if n < tentativas_extra:
            print(f"sessao porta: derrota no saguao, tentativa {n + 2}")
    print(f"sessao porta: FALHOU (derrota no saguao em {tentativas_extra + 1} tentativas)")
    return False


def _sessao_porta(v, pasta):
    d = v.d
    v.ir(7, 3, espera=40, mapa=ANDAR2)
    advance(d, 3); d.wait(20)
    walk(d, ["DOWN"])
    venceu = espera_luta(d)

    def rele(sobe_antes=True):
        d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
        c = d.box_visible()
        d.press("A", 8, 30); d.wait(60); d.press("A", 8, 30); d.wait(150)   # termina o texto; SIM
        advance(d, 16); d.wait(60)
        return c
    walk(d, ["LEFT"] * 4); walk(d, ["DOWN"]); walk(d, ["LEFT"])        # (2,5)
    r1 = rele()
    walk(d, ["RIGHT"]); walk(d, ["UP"])                                # (3,4)
    r2 = rele()
    walk(d, ["RIGHT"] * 8); walk(d, ["DOWN"]); walk(d, ["RIGHT"])     # (12,5)
    r3 = rele()
    v.foto(f"{pasta}/porta_reles.png")
    # ate o elevador (7,3) pela linha 4 (o Vega fica em 7,5) e sobe nele
    goto(d, v.rom, (7, 3), [(0, 0)], ANDAR2, pasta, "andar2", matrix=matriz(v.rom, ANDAR2), avoid={(7, 5), (4, 6)})
    walk(d, ["UP"]); d.wait(240)
    # o recruta 2 do saguao (6,3) ve o jogador na chegada (3,3): "!", anda ate ele e so entao abre a fala, uns 390
    # quadros depois do passo no elevador (18/12, regressao 73: com espera_luta(d, 8) a espera acabava aos 360 quadros,
    # a luta comecava dentro do goto do saguao, com o fight() do qa_cap1, e a derrota nao era vista)
    espera_luta(d)
    advance(d, 6); d.wait(60)
    saguao = d.where()
    if saguao is None or saguao[0] != SAGUAO:                          # perdeu para o recruta 2: acordou fora do saguao
        print(f"sessao porta: depois do recruta 2 o jogador esta em {saguao}, nao no saguao ({SAGUAO})")
        return "derrota"
    goto(d, v.rom, (11, 13), [(0, 0)], SAGUAO, pasta, "saguao", matrix=matriz(v.rom, SAGUAO), max_steps=200)
    walk(d, ["DOWN"]); walk(d, ["DOWN"]); d.wait(240)
    advance(d, 8); d.wait(90)          # a prova nao liga FLAG_HT_VOLTARA_HOC_MET: o recruta da porta fala e devolve
    fora = d.where()
    if fora is None or fora[0] != VOLTARA:                             # nao saiu do saguao: motivo e False, sem goto
        print(f"sessao porta: vega {venceu} reles {r1} {r2} {r3} saguao {saguao} fora {fora}: nao saiu para Voltara")
        return False
    alvo = L.gba("Voltara", 41, 31)
    celulas = [(bx, by) for bx in range(7, 9) for by in range(1, 3)]
    npcs = {L.gba("Voltara", *p) for p in ((27, 18), (12, 20), (40, 20), (20, 26), (32, 40), (50, 37))}
    goto(d, v.rom, alvo, celulas, VOLTARA, pasta, "voltara", avoid=npcs, max_steps=200)
    perto = d.where()
    walk(d, ["UP"]); d.wait(240)
    dentro = d.where()
    v.foto(f"{pasta}/porta_aberta.png")
    print(f"sessao porta: vega {venceu} reles {r1} {r2} {r3} saguao {saguao} fora {fora} perto {perto} dentro {dentro}")
    return venceu and r1 and r2 and r3 and dentro is not None and dentro[0] == GINASIO


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    v.rom = rom
    ok_total = True
    for c in ([] if "--sessao" in sys.argv else CASOS):      # --sessao: so as sessoes (depuracao)
        ok_total &= caso(v, *c, pasta)
    if "--sessao" not in sys.argv:
        ok_total &= saidas_andam(v, pasta)
    ok_total &= sessao_hoc(v, pasta)
    ok_total &= sessao_porta(v, pasta)
    print("RESULTADO ginasio de Voltara:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
