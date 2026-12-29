#!/usr/bin/env python3
"""Teste dirigido dos interiores de Ferralia (30/11), na ROM de conteudo + provas/visual (warp pelo PC do quarto).

Para cada NPC que recebeu a fala do GBA: warp para a frente dele, vira, aperta A, confere a caixa de texto e salva a
captura com a fala (revisar as capturas). Tambem fotografa as salas de onde sairam NPCs do HGSS (Bill, radio,
Whitney, Abra). O PORYGON so vem depois da insignia do Vessel: aqui o funcionario da a fala de antes.
Uso: qa_ferralia_interiores.py ROM ESTADO_DO_QUARTO PASTA [--porygon]
(--porygon: ROM com provas/porygon; testa tambem o presente do PORYGON)
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import advance

CASOS = [
    # nome, mapa, x, z (onde o jogador fica), lado para falar ou None (so a foto)
    ("centro_homem", 185, 5, 15, "UP"),
    ("centro_garoto", 185, 3, 18, "UP"),
    ("loja_cliente1", 191, 11, 5, "UP"),
    ("loja_cliente2", 191, 22, 7, "UP"),
    ("loja_cliente3", 191, 20, 10, "UP"),
    ("loja_recepcao", 191, 7, 8, "UP"),
    ("bicicletaria_morador", 182, 8, 7, "UP"),
    ("casa2_moradora", 203, 5, 6, "UP"),
    ("casa2_menina", 203, 2, 7, "UP"),
    ("estacao_atendente", 197, 6, 9, "UP"),
    ("estacao_porygon_antes", 197, 10, 10, "UP"),
    ("estacao_viajante", 197, 3, 12, "LEFT"),
    ("estacao_viajante2", 197, 10, 15, "RIGHT"),
    ("casa3_senhor", 205, 8, 7, "UP"),
    ("casa3_senhora", 205, 2, 6, "UP"),
    ("casa1_andarilho", 204, 2, 7, "UP"),
    ("terraco_sem_radio_whitney", 196, 10, 8, None),
    ("loja2_sem_abra", 192, 10, 6, None),
]


def presente_porygon(v, pasta):
    """Com a prova provas/porygon (flag do Vessel ligada): a oferta, o "received" com a fanfarra, a pergunta do apelido
    (B = nao) e, falando de novo, a fala de depois. Confere que a segunda fala e outra (a flag do presente ligou)."""
    from PIL import ImageChops
    d = v.d
    v.ir(10, 10, espera=40, mapa=197); advance(d, 3)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(150)
    oferta = d.box_visible(); v.foto(f"{pasta}/porygon_1_oferta.png")
    # B passa o texto e, na pergunta do apelido, responde "nao" (A abriria o teclado)
    for k in range(18):
        d.press("B", 4, 70)
        if k == 4:
            v.foto(f"{pasta}/porygon_2_recebido.png")
        if k == 9:
            v.foto(f"{pasta}/porygon_3_apelido.png")
    d.wait(60)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(150)
    depois = d.box_visible(); v.foto(f"{pasta}/porygon_4_depois.png")
    advance(d, 6); d.wait(40)
    from PIL import Image
    caixa = lambda p: Image.open(p).convert("L").crop((8, 150, 248, 188))
    outra = ImageChops.difference(caixa(f"{pasta}/porygon_1_oferta.png"), caixa(f"{pasta}/porygon_4_depois.png")).getbbox() is not None
    ok = oferta and depois and outra
    print(f"{'porygon_presente':28} oferta {oferta} depois {depois} fala_diferente {outra} {'ok' if ok else 'FALHOU'}")
    return ok


def main(rom, estado, pasta, porygon=False):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    d = v.d
    ok_total = True
    for nome, mapa, x, z, lado in CASOS:
        caixa = None
        # alguns NPCs andam pela sala (raio de 1 tile): sem fala, espera ele voltar e tenta de novo (ate 12 vezes)
        # casa do NPC = o tile para onde o jogador olha; nas tentativas seguintes fala de cada lado dela
        dx, dz = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}.get(lado, (0, 0))
        nx, nz = x + dx, z + dz
        lados = [(x, z, lado), (nx - 1, nz, "RIGHT"), (nx + 1, nz, "LEFT"), (nx, nz - 1, "DOWN")] * 3
        for tentativa in range(12 if lado else 1):
            px, pz, pl = lados[tentativa] if lado else (x, z, None)
            w = v.ir(px, pz, espera=40, mapa=mapa)
            # 3 rodadas dos 4 lados, cada uma com outra espera: o estado salvo e o mesmo, entao a mesma espera repetiria
            # o mesmo passeio do NPC
            advance(d, 3); d.wait(20 + 90 * (tentativa // 4))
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
    if porygon:
        ok_total &= presente_porygon(v, pasta)
    print("RESULTADO Ferralia interiores:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4], porygon='--porygon' in sys.argv) else 1)
