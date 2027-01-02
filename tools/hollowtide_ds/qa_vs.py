#!/usr/bin/env python3
"""Nome na tela "VS" (24/12), na ROM de conteudo + provas/visual (o PC do quarto).

O efeito de entrada do HeartGold escrevia o nome do lider original (Bugsy no Nevard, Lance na Cynthia). Para cada
adversario com essa tela, o warp do script da prova visual e trocado na RAM por `trainer_battle N` e:
 1. le o nome que o jogo escreve na String devolvida por HT_VsTrainerName (src/ht_vs.c), decodificado pelo charmap;
 2. tira a captura do quadro com o nome e o retrato; as capturas saem numa folha so.
Quem nao tem retrato no HeartGold (Jay, Vessel e o Tavinho) entra com o efeito comum, sem nome: o teste confere isso.
Uso: HG=PASTA_HG_ENGINE qa_vs.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita, PADRAO

COM_VS = [("Nevard", 497), ("Tchum", 515), ("Jade", 481), ("Chelsia", 464), ("Hoc", 437), ("Nami", 505),
          ("Angelic", 440), ("Riven", 494), ("Du", 501), ("Pkas", 429), ("Doge", 511), ("Cynthia", 503),
          ("Abelf", 406), ("Vega", 475), ("Lela", 500)]
LIDERES = {"Nevard", "Tchum", "Jade", "Chelsia", "Hoc", "Nami"}      # nos outros o nome e o retrato aparecem mais cedo
SEM_VS = [("Jay", 484), ("Vessel", 513), ("Tavinho", 476), ("Grunt", 441)]
BUFFER, EXPAND, DELETE = 0x0200C37C, 0x0200CBBC, 0x02026380  # BufferTrainerName, StringExpandPlaceholders, String_Delete


def charmap(hg):
    cm = {}
    for l in open(os.path.join(hg, "charmap.txt"), encoding="utf-8"):
        c, s, ch = l.rstrip("\n").lstrip().partition("=")
        if s and len(ch) == 1:
            try:
                cm.setdefault(int(c, 16), ch)
            except ValueError:
                pass
    return cm


def main(rom, estado, pasta):
    from PIL import Image, ImageDraw
    os.makedirs(pasta, exist_ok=True)
    cm = charmap(os.environ["HG"])
    v = Visita(rom, estado, pasta); d = v.d; mem = d.emu.memory
    pedido, destino, lido = [], [], []

    def le(a, s):                                             # o String_Delete da String temporaria: o nome ja esta escrito
        if pedido and destino and not lido:
            p = destino[-1]
            n = min(mem.unsigned.read_short(p + 2), 16)
            lido.append("".join(cm.get(mem.unsigned.read_short(p + 8 + 2 * j), "?") for j in range(n)))
    mem.register_exec(BUFFER, lambda a, s: pedido.append(mem.register_arm9.r2))
    mem.register_exec(EXPAND, lambda a, s: destino.append(mem.register_arm9.r1))
    mem.register_exec(DELETE, le)
    falhas, fotos = 0, []
    for nome, t in COM_VS + SEM_VS:
        d.load(v.pc); d.wait(2); d.press("A", 4, 4)
        a = 0x02000000 + bytes(mem.unsigned[0x02000000:0x02400000]).find(PADRAO)
        for k, x in enumerate((213, t, 0, 0, 97, 2)):        # trainer_battle t, 0, 0, 0; releaseall; end
            mem.write_short(a + 2 * k, x)
        pedido.clear(); destino.clear(); lido.clear(); melhor = quando = None
        for i in range(70):
            d.wait(5)
            if pedido and quando is None:
                quando = i
            if quando is not None and i - quando == (36 if nome in LIDERES else 21):   # retrato aceso com o nome
                melhor = d.emu.screenshot().convert("RGB").crop((0, 0, 256, 192))
        if (nome, t) in SEM_VS:
            ok = not lido
        else:
            ok = lido == [nome] and pedido == [t]
            fotos.append((nome, melhor))
        falhas += not ok
        print(f"{nome:8} treinador {t}: tela VS com o nome {lido} {'ok' if ok else 'FALHOU'}")
    c = 5; W = Image.new("RGB", (c * 256, (len(fotos) + c - 1) // c * 192)); dr = ImageDraw.Draw(W)
    for k, (nome, im) in enumerate(fotos):
        x, y = k % c * 256, k // c * 192
        if im:
            W.paste(im, (x, y))
        dr.text((x + 3, y + 178), nome, fill=(255, 255, 0))
    W.save(f"{pasta}/vs_nomes.png")
    print("RESULTADO tela VS:", "ok" if not falhas else f"FALHOU ({falhas})")
    return falhas


if __name__ == "__main__":
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(1 if main(*sys.argv[1:4]) else 0)
