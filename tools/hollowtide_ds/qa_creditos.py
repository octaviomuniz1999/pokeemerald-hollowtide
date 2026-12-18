#!/usr/bin/env python3
"""Teste dirigido das paginas do Hollowtide nos creditos (18/12), na ROM de conteudo + provas/visual + provas/porygon
(PC do quarto; o comando hof_credits escrito na RAM antes do warp da prova, como no qa_liga2).

Os creditos sao o overlay 76 (tools/hollowtide_ds/creditos.py): tabela de tempos (inicio e duracao de cada pagina) e
tabela de linhas (pagina, x, y, mensagem do banco 440). A pagina 0 e o titulo (mensagem 0).
Casos:
- textos no ROM (banco 440): o titulo do GBA na mensagem 0 (POKeMON HOLLOWTIDE / Created by respectlol1) e as
  mensagens 253-256 (Built on, BluRosie / hg-engine, A fan project, POKeMON belongs to ... GAME FREAK);
- tabelas na ROM pronta: 45 paginas e 255 linhas; as paginas 1 e 2 sao as do creditos.json; todas as linhas da ROM
  base continuam, na mesma ordem, com a pagina + 2 (menos o titulo); o fim da ultima pagina e o quadro final dos
  creditos nao mudam; as folgas entre as paginas sao as da ROM base;
- na RAM, com os creditos rodando: os tres ponteiros do overlay 76 apontam para as tabelas novas e as tres
  comparacoes valem 45/45/255;
- as paginas aparecem todas, em ordem (0..44), cada uma no seu quadro de inicio (lido da estrutura dos creditos:
  contador de quadros em +8; em +0x254 o contador da pagina, o estado, a pagina e a proxima linha); a ultima linha
  lida e a 255; uma captura de cada pagina (pagina_NN.png);
- os creditos terminam e o jogo volta ao quarto pelo CONTINUE (mesmo console, como no qa_liga3).
O save do teste (Hall da Fama) sai no fim; o que havia antes volta.
Uso: qa_creditos.py ROM ESTADO_DO_QUARTO PASTA   (HG_ENGINE: variavel HG; ROM base: variavel ROM_BASE, padrao a do
scratchpad)
"""
import array, json, os, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita, PADRAO
from qa_liga2 import HG, REPO, ram, RAM0
from qa_save import dsv
import creditos

QUARTO = 64
OV = creditos.RAM
HOF_CREDITS = 163
ROM_BASE = os.environ.get("ROM_BASE", "/tmp/claude-0/-home-user-pokeemerald-hollowtide/"
                          "a4f0bc66-a035-529d-b981-8c9a533e302f/scratchpad/baserom/heartgold_us.nds")
TEXTOS = {0: "{COLOR 1}{ALN_CENTER} POKéMON HOLLOWTIDE\\n{COLOR 0}\\n{ALN_CENTER} Created by respectlol1\\n\\n",
          253: "{COLOR 2}Built on{COLOR 0}", 254: "BluRosie / hg-engine", 255: "{COLOR 2}A fan project{COLOR 0}",
          256: "POKéMON belongs to\\nNintendo, Creatures\\nand GAME FREAK"}


def confere(estado, nome, ok, extra=""):
    estado["ok"] &= bool(ok)
    print(f"{nome:32} {extra} {'ok' if ok else 'FALHOU'}")


def textos_no_rom(rom):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "msg_dump.py"), HG, rom, tmp],
                       check=True, capture_output=True)
        msgs = open(os.path.join(tmp, "440.txt"), encoding="utf-8", newline="").read().split("\r\n")
    return [(i, msgs[i] if i < len(msgs) else None) for i, t in TEXTOS.items() if i >= len(msgs) or msgs[i] != t]


def tabelas(e, rom):
    cfg = json.load(open(os.path.join(REPO, "hollowtide_ds/patches/content/creditos.json"), encoding="utf-8"))
    t, ln, fim, end = creditos.ler(rom)
    t0, ln0, fim0, _ = creditos.ler(ROM_BASE)
    confere(e, "tabelas_45_paginas_255_linhas", len(t) == 45 and len(ln) == 255, f"{len(t)} paginas, {len(ln)} linhas")
    novas = [[[m, x, y] for pg, x, y, m in ln if pg == p] for p in (1, 2)]
    confere(e, "paginas_novas_1_e_2", novas == [pg["linhas"] for pg in cfg["paginas"]]
            and [t[1][1], t[2][1]] == [pg["duracao"] for pg in cfg["paginas"]], str(novas))
    orig = [(pg + 2 if pg else 0, x, y, m) for pg, x, y, m in ln0]
    resto = [l for l in ln if l[0] not in (1, 2)]
    confere(e, "linhas_originais_mantidas", resto == orig, f"{len(resto)}/{len(orig)}")
    folgas = lambda tt: [tt[i + 1][0] - tt[i][0] - tt[i][1] for i in range(len(tt) - 1)]
    f0, f1 = folgas(t0), folgas(t)
    confere(e, "fim_e_folgas_como_no_original", fim == fim0 and t[-1][0] + t[-1][1] == t0[-1][0] + t0[-1][1]
            and f1[:1] + f1[3:] == f0 and f1[1:3] == [f0[0]] * 2 and t[0] == t0[0],
            f"fim {t[-1][0] + t[-1][1]} (creditos ate {fim})")
    return t, ln, end


def acha_estrutura(d, n_paginas):
    """A estrutura dos creditos (heap): contador de quadros em +8 subindo; estado/pagina/linha em +0x255..+0x257;
    o MsgData em +0x228."""
    def snap():
        a = array.array("I"); a.frombytes(ram(d)); return a
    a = snap(); d.wait(30); b = snap()
    cand = []
    for i in range(0, len(a) - 0x260 // 4):
        c = a[i + 2]
        if not (1 <= c <= 6000 and 5 <= b[i + 2] - c <= 40):
            continue
        w = a[i + 0x254 // 4]
        st, pg, ln = (w >> 8) & 0xFF, (w >> 16) & 0xFF, w >> 24
        if st <= 3 and pg < n_paginas and 1 <= ln <= 255 and 0x02000000 <= a[i + 0x228 // 4] < 0x02400000:
            cand.append(RAM0 + 4 * i)
    return cand


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    e = {"ok": True}
    falhas = textos_no_rom(rom)
    confere(e, "textos_no_rom_banco_440", not falhas, str(falhas))
    t, ln, end = tabelas(e, rom)
    inicio_linha = {}
    for k, l in enumerate(ln):
        inicio_linha.setdefault(l[0], k)
    p = dsv(rom)[0]
    if os.path.exists(p):
        os.replace(p, p + ".qa_creditos")
    v = Visita(rom, estado, pasta)
    d = v.d
    m = d.emu.memory
    # o PC da prova: hof_credits 0 antes do warp (o warp nao chega a rodar: os creditos acabam no titulo)
    d.load(v.pc); d.wait(2)
    d.press("A", 4, 4)
    i = ram(d).find(PADRAO)
    assert i >= 0, "comando warp da prova nao achado na RAM"
    prog = struct.pack("<2H", HOF_CREDITS, 0) + struct.pack("<6H", 176, QUARTO, 0, 6, 6, 0) + struct.pack("<2H", 97, 2)
    for k, b in enumerate(prog):
        m.write_byte(RAM0 + i + k, b)
    lit = lambda off: m.unsigned.read_long(OV + off)
    carregado = lambda: lit(creditos.LIT_INICIO) == end["tempos"]
    # registro e save do Hall da Fama: o robo aperta A ate o overlay dos creditos carregar
    for k in range(600):
        if carregado():
            break
        d.press("A", 4, 26)
    confere(e, "overlay_dos_creditos_carregou", carregado(), f"{k * 30} quadros")
    if not carregado():
        return fim(e, p)
    ram_ok = (lit(creditos.LIT_DURACAO) == end["tempos"] + 2 and lit(creditos.LIT_LINHAS) == end["linhas"]
              and [m.unsigned[OV + o] for o in creditos.CMP_PAGINAS + creditos.CMP_LINHAS] == [45, 45, 255])
    confere(e, "ponteiros_e_limites_na_ram", ram_ok, f"tempos {end['tempos']:#x} linhas {end['linhas']:#x}")
    for _ in range(5):                                  # o contador so anda depois do fade de entrada
        cand = acha_estrutura(d, len(t))
        if len(cand) == 1:
            break
    confere(e, "estrutura_dos_creditos", len(cand) == 1, " ".join(f"{c:#x}" for c in cand))
    if len(cand) != 1:
        return fim(e, p)
    s = cand[0]
    vistas, quadro, linha_max, atraso, imgs = [], {}, 0, {}, {}
    for _ in range(3000):
        if not carregado():
            break
        w = m.unsigned.read_long(s + 0x254)
        st, pg, lin = (w >> 8) & 0xFF, (w >> 16) & 0xFF, w >> 24
        linha_max = max(linha_max, lin)
        cont = m.unsigned.read_long(s + 8)
        if st == 0 and pg not in quadro:              # pagina inteira na tela, contando a duracao
            d.wait(4)
            im = d.emu.screenshot()                     # as duas telas: o texto troca de tela com a cena
            im.save(f"{pasta}/pagina_{pg:02d}.png")
            imgs[pg] = im.crop((24, 0, 232, 192)).tobytes()   # tela de cima sem as bordas (as 4 primeiras estao nela)
            vistas.append(pg)
            quadro[pg] = cont
            atraso[pg] = cont - t[pg][0]
        d.wait(10)
    confere(e, "paginas_todas_em_ordem", vistas == list(range(len(t))), f"{len(vistas)} paginas: {vistas[:5]}...{vistas[-3:]}")
    fora = {pg: a for pg, a in atraso.items() if pg and not 0 <= a <= 40}    # a 0 (titulo) ja esta na tela ao achar
    confere(e, "cada_pagina_no_seu_quadro", not fora and len(atraso) == len(t), f"fora da hora: {fora}")
    confere(e, "todas_as_linhas_lidas", linha_max == len(ln), f"ultima linha {linha_max}/{len(ln)}")
    telas = {pg: imgs[pg] for pg in (0, 1, 2, 3) if pg in imgs}
    confere(e, "paginas_novas_com_texto_proprio", len(telas) == 4 and len(set(telas.values())) == 4,
            f"pagina 1 no quadro {quadro.get(1)}, pagina 2 no {quadro.get(2)} (capturas pagina_00..03.png)")
    # fim dos creditos: o jogo volta sozinho ao titulo e o CONTINUE leva ao quarto (o robo aperta A)
    w = None
    for k in range(900):
        d.press("A", 4, 30)
        w = d.where()
        if w and w[0] == QUARTO and d.top_is_field():
            break
    d.wait(120)
    w = d.where()
    v.foto(f"{pasta}/quarto_depois.png")
    confere(e, "creditos_terminam_e_continue", w is not None and w[0] == QUARTO, f"-> {w}")
    return fim(e, p)


def fim(e, p):
    if os.path.exists(p):
        os.remove(p)                                    # o save do teste sai; o que havia antes volta
    if os.path.exists(p + ".qa_creditos"):
        os.replace(p + ".qa_creditos", p)
    print("RESULTADO creditos:", "ok" if e["ok"] else "FALHOU")
    return e["ok"]


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
