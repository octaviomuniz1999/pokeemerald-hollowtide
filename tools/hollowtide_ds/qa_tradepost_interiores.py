#!/usr/bin/env python3
"""Teste dirigido dos interiores de Tradepost (30/11), na ROM de conteudo + provas/visual (warp pelo PC do quarto).

Para cada NPC que recebeu a fala do GBA: warp para a frente dele, vira, aperta A, confere a caixa de texto e salva a
captura com a fala (revisar as capturas). Tambem fotografa as salas de onde sairam NPCs do HGSS (garoto das insignias
de Johto, Lt. Surge). O FURFROU so vem depois da licenca de carga: aqui a dona do salao da a fala de antes.
Uso: qa_tradepost_interiores.py ROM ESTADO_DO_QUARTO PASTA [--presente]
(--presente: ROM com provas/porygon, que liga a licenca de carga; testa tambem o presente do FURFROU)
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import advance

CASOS = [
    # nome, mapa, x, z (onde o jogador fica), lado para falar ou None (so a foto)
    ("centro_senhor", 358, 4, 18, "UP"),
    ("centro_comerciante", 358, 5, 14, "UP"),
    ("centro_sem_garoto_de_johto", 358, 15, 14, None),
    ("mart_artesa", 360, 9, 5, "UP"),
    ("mart_garoto", 360, 6, 10, "UP"),
    ("casa_dona_do_salao_antes", 361, 5, 6, "UP"),
    ("casa_moradora", 361, 7, 6, "UP"),
    ("estacao_atendente", 400, 14, 10, "UP"),
    ("estacao_viajante", 400, 16, 16, "UP"),
    ("estacao_viajante2", 400, 8, 19, "UP"),
    ("estacao_funcionario", 400, 12, 14, "UP"),
    ("estacao_sem_surge", 400, 19, 12, None),
    ("relembrador", 291, 3, 5, "UP"),
]


def presente_furfrou(v, pasta):
    """Com a prova provas/porygon (flag do Vessel ligada): a oferta, o "received" com a fanfarra, a pergunta do apelido
    (B = nao) e, falando de novo, a fala de depois. Confere que a segunda fala e outra (a flag do presente ligou)."""
    from PIL import ImageChops
    d = v.d
    v.ir(5, 6, espera=40, mapa=361); advance(d, 3)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(150)
    oferta = d.box_visible(); v.foto(f"{pasta}/furfrou_1_oferta.png")
    # B passa o texto e, na pergunta do apelido, responde "nao" (A abriria o teclado)
    for k in range(18):
        d.press("B", 4, 70)
        if k == 4:
            v.foto(f"{pasta}/furfrou_2_recebido.png")
        if k == 9:
            v.foto(f"{pasta}/furfrou_3_apelido.png")
    d.wait(60)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(150)
    depois = d.box_visible(); v.foto(f"{pasta}/furfrou_4_depois.png")
    advance(d, 6); d.wait(40)
    from PIL import Image
    caixa = lambda p: Image.open(p).convert("L").crop((8, 150, 248, 188))
    outra = ImageChops.difference(caixa(f"{pasta}/furfrou_1_oferta.png"), caixa(f"{pasta}/furfrou_4_depois.png")).getbbox() is not None
    ok = oferta and depois and outra
    print(f"{'furfrou_presente':28} oferta {oferta} depois {depois} fala_diferente {outra} {'ok' if ok else 'FALHOU'}")
    return ok


def main(rom, estado, pasta, presente=False, casos=None, rotulo="Tradepost interiores"):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    for nome, mapa, x, z, lado in (casos or CASOS):
        caixa = None
        # alguns NPCs andam pela sala (raio de 1 tile): sem fala, espera ele voltar e tenta de novo (ate 12 vezes)
        # casa do NPC = o tile para onde o jogador olha; nas tentativas seguintes fala de cada lado dela
        dx, dz = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}.get(lado, (0, 0))
        nx, nz = x + dx, z + dz
        lados = [(x, z, lado), (nx - 1, nz, "RIGHT"), (nx + 1, nz, "LEFT"), (nx, nz - 1, "DOWN")] * 3
        for tentativa in range(12 if lado else 1):
            px, pz, pl = lados[tentativa] if lado else (x, z, None)
            w = v.ir(px, pz, espera=40, mapa=mapa)
            # cada tentativa espera outro tanto: o estado salvo e o mesmo, entao a mesma espera repetiria o mesmo
            # passeio do NPC (com outra ROM o tempo de carga muda e ele pode estar fora da casa naquele quadro)
            advance(d, 3); d.wait(20 + 90 * (tentativa // 4))            # 3 rodadas dos 4 lados, cada uma com outra espera
            if not lado:
                break
            d.press(pl, 4, 20); d.press("A", 4, 60); d.wait(50)
            caixa = d.box_visible()
            if caixa:
                d.wait(150)                               # a fala termina de aparecer antes da foto
                break
            d.wait(90)
        v.foto(f"{pasta}/{nome}.png")
        advance(d, 10); d.wait(30)
        ok = w is not None and w[0] == mapa and (caixa is None or caixa)
        ok_total &= ok
        print(f"{nome:28} {w} {'caixa' if caixa else ('' if caixa is None else 'SEM caixa')} {'ok' if ok else 'FALHOU'}")
    if presente:
        ok_total &= presente_furfrou(v, pasta)
    print(f"RESULTADO {rotulo}:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4], presente='--presente' in sys.argv) else 1)
