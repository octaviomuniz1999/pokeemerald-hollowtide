#!/usr/bin/env python3
"""Teste dirigido do pos-creditos (17/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do
quarto). Parte do mesmo caminho do qa_liga3.py (a sala do Pkas com as 4 vitorias -> o Doge -> o Hall da Fama -> o
registro, o save e os creditos) e depois fecha e reabre o emulador para o CONTINUE no quarto (64 = MAP_T20R0202),
como no qa_save (sem savestate).

Casos:
- textos no ROM: as falas do GBA (LittlerootTown_BrendansHouse_2F, PalmPost_*) no banco 546, mensagens 3-7;
- o caminho do qa_liga3 ate o Hall da Fama e os creditos (as conferencias dele saem aqui tambem);
- CONTINUE: sem apertar nada, o PC apita sozinho no quarto (a cena do 002 do overlay 0846): o jogador esta em (6,6),
  FLAG_GAME_CLEAR ligada e FLAG_HT_POSTGAME_DATA desligada na 1a pagina;
- as falas: o numero de paginas e o das mensagens 3-7 no ROM (uma captura por pagina: pc_pNN.png);
- depois: FLAG_HT_POSTGAME_DATA ligada (lida na RAM, como no qa_liga3);
- jogo livre: o jogador anda no quarto;
- 2a vez: desce a escada (1o andar, 63) e volta ao quarto: a cena nao se repete (nenhuma caixa de texto) e a flag
  continua ligada; anda de novo.
Capturas em PASTA (as do qa_liga3, pc_pNN.png, quarto_*.png).
Uso: qa_poscreditos.py ROM ESTADO_DO_QUARTO PASTA   (HG_ENGINE: variavel HG, padrao /home/user/blurosie/hg-engine)
"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from ds_driver import DS
from qa_visual import Visita
from qa_liga2 import Sessao, HG
from qa_liga3 import Flags, campeao, hall, time_doge, DOGE, QUARTO, FLAG_GAME_CLEAR
from qa_cap1 import walk
from qa_save import dsv

PRIMEIRO_ANDAR = 63                       # MAP_T20R0201
FLAG_HT_POSTGAME_DATA = 110               # FLAG_GOT_TM05_FROM_ROUTE_32_MAN (flags.json)
BANCO, MSGS = 546, range(3, 8)
INICIOS = {3: "Beep beep! Beep beep!", 4: "Hoc: Hey, Champion!", 5: "Riven: My League server",
           6: "Jade: I saw that mountain", 7: "A fourth message just came in"}


def textos_no_rom(rom):
    """Confere o inicio das mensagens 3-7 do banco 546 e devolve (falhas, paginas esperadas)."""
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "msg_dump.py"), HG, rom, tmp],
                       check=True, capture_output=True)
        msgs = open(os.path.join(tmp, f"{BANCO:03d}.txt"), encoding="utf-8", newline="").read().split("\r\n")
    falhas = [(i, msgs[i][:40] if i < len(msgs) else None) for i in MSGS
              if i >= len(msgs) or not msgs[i].startswith(INICIOS[i])]
    paginas = sum(msgs[i].count("\\r") + 1 for i in MSGS if i < len(msgs))
    return falhas, paginas


def falas(d, pasta, nome, limite=120):
    """Le ate a caixa sumir, com uma captura de cada pagina nova (como Sessao.falas). Devolve o numero de paginas."""
    n, ultimo, calmo = 0, None, 0
    for _ in range(limite):
        im = d.emu.screenshot()
        if d.box_visible(im):
            calmo = 0
            for _ in range(40):
                d.wait(8)
                im2 = d.emu.screenshot()
                if im2.crop(d.BOX).tobytes() == im.crop(d.BOX).tobytes():
                    break
                im = im2
            crop = im.crop(d.BOX).tobytes()
            if crop != ultimo and d.box_visible(im):
                ultimo = crop
                n += 1
                im.crop((0, 0, 256, 192)).save(f"{pasta}/{nome}_p{n:02d}.png")
            d.press("A", 4, 30)
            continue
        calmo += 1
        if calmo >= 6:
            break
        d.wait(20)
    return n


def espera_caixa(d, quadros):
    """Espera ate a caixa de texto do campo aparecer (sem apertar nada); devolve se apareceu."""
    for _ in range(quadros // 10):
        d.wait(10)
        if d.box_visible():
            return True
    return False


def ate(d, x, z):
    """Anda ate (x, z) no mesmo mapa: primeiro na horizontal, depois na vertical."""
    for _ in range(12):
        w = d.where()
        if not w or w[1:] == (x, z):
            break
        walk(d, ["LEFT" if w[1] > x else "RIGHT" if w[1] < x else "UP" if w[2] > z else "DOWN"])
    return d.where()


def sobe_ao_quarto(d, pasta):
    """No 1o andar: le alguma cena da mae (o estado da prova nunca desceu a escada, entao o Medalhao de Atlas do GBA
    ainda nao foi entregue: VAR_SCENE_PLAYERS_HOUSE_1F 0; nao e o que se testa aqui) e sobe: de (3,4), um passo para
    cima e dois para a esquerda. Devolve quantas vezes apertou A nas falas do 1o andar."""
    n, calmo = 0, 0
    for _ in range(200):
        if d.box_visible():
            calmo = 0; n += 1
            d.emu.screenshot().crop((0, 0, 256, 192)).save(f"{pasta}/primeiro_andar_fala_{n:02d}.png")
            d.press("A", 4, 40)
            continue
        calmo += 1
        if calmo >= 12:
            break
        d.wait(20)
    d.press("DOWN", 16, 30)                              # o gancho do avatar so dispara quando o jogador anda
    ate(d, 3, 4)
    walk(d, ["UP"]); walk(d, ["LEFT"] * 3, stop_map=QUARTO); d.wait(60)
    return n


def continuar(rom, pasta):
    """Emulador novo (sem savestate): titulo -> CONTINUE -> o quarto; a cena do PC, a flag e a 2a vez."""
    d = DS(rom)
    fl = Flags(d)
    r = {}
    # titulo e CONTINUE: para de apertar quando o campo aparece ou um script do campo le uma flag (o 002 do quarto),
    # para nenhuma tecla pular as falas do PC
    for i in range(200):
        d.wait(60)
        if d.box_visible() or (d.top_is_field() and (i > 10 or fl.p)):
            break
        d.press("START" if i % 2 else "A", 4, 30)
    r["cena"] = espera_caixa(d, 900)
    r["flags_antes"] = {"GAME_CLEAR": fl(FLAG_GAME_CLEAR), "POSTGAME_DATA": fl(FLAG_HT_POSTGAME_DATA)}
    d.emu.screenshot().crop((0, 0, 256, 192)).save(f"{pasta}/quarto_continue_pc.png")
    r["paginas"] = falas(d, pasta, "pc")
    d.wait(60)
    r["flags_depois"] = {"GAME_CLEAR": fl(FLAG_GAME_CLEAR), "POSTGAME_DATA": fl(FLAG_HT_POSTGAME_DATA)}
    # jogo livre: o gancho do avatar so dispara quando o jogador anda
    d.press("DOWN", 16, 30); d.press("UP", 16, 30)
    r["w0"] = d.where()
    walk(d, ["LEFT", "LEFT", "DOWN"]); d.wait(30)
    r["w1"] = d.where()
    d.emu.screenshot().crop((0, 0, 256, 192)).save(f"{pasta}/quarto_andando.png")
    # 2a vez: a escada fica a esquerda de (3,4) (dois passos para a esquerda levam ao 1o andar, em (3,3)); a volta e
    # um passo para baixo, um para cima e dois para a esquerda (conferido no estado de inicio)
    for _ in range(6):
        w = d.where()
        if not w or w[1] <= 3:
            break
        walk(d, ["LEFT"])
    for _ in range(6):
        w = d.where()
        if not w or w[2] <= 4:
            break
        walk(d, ["UP"])
    walk(d, ["LEFT"] * 3, stop_map=PRIMEIRO_ANDAR); d.wait(120)
    r["desceu"] = d.where()
    d.emu.screenshot().crop((0, 0, 256, 192)).save(f"{pasta}/primeiro_andar.png")
    r["fala_1o_andar"] = sobe_ao_quarto(d, pasta)
    r["voltou"] = d.where()
    r["cena_2a_vez"] = espera_caixa(d, 400)
    d.emu.screenshot().crop((0, 0, 256, 192)).save(f"{pasta}/quarto_2a_vez.png")
    r["flags_2a_vez"] = {"GAME_CLEAR": fl(FLAG_GAME_CLEAR), "POSTGAME_DATA": fl(FLAG_HT_POSTGAME_DATA)}
    walk(d, ["DOWN", "RIGHT"]); d.wait(30)
    r["w2"] = d.where()
    d.emu.screenshot().crop((0, 0, 256, 192)).save(f"{pasta}/quarto_2a_vez_andando.png")
    d.emu.close()
    print("CONTINUAR", json.dumps(r))


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    p = dsv(rom)[0]
    if os.path.exists(p):
        os.replace(p, p + ".qa_poscreditos")            # o save que conta e o do Hall da Fama; o antigo volta no fim
    falhas, esperadas = textos_no_rom(rom)
    ok = not falhas and esperadas >= 5
    print(f"{'textos_no_rom':32} {falhas} paginas={esperadas} {'ok' if ok else 'FALHOU'}")
    v = Visita(rom, estado, pasta)
    s = Sessao(v, pasta)
    s.ok &= ok
    s.times[DOGE] = time_doge()
    fl = Flags(s.d)
    if campeao(s, fl):
        hall(s, fl, rom)
    else:
        s.ok = False
    s.d.emu.close()
    # o console fecha; um processo novo liga o emulador de novo (como no qa_save)
    rr = subprocess.run([sys.executable, os.path.abspath(__file__), "--continuar", rom, pasta], capture_output=True, text=True)
    linha = [l for l in rr.stdout.splitlines() if l.startswith("CONTINUAR ")]
    r = json.loads(linha[-1][10:]) if linha else {}
    if not linha:
        print(rr.stdout[-2000:], rr.stderr[-2000:])
    t = lambda k: tuple(r[k]) if r.get(k) else None

    def confere(nome, cond, extra=""):
        s.ok &= bool(cond)
        print(f"{nome:32} {extra} {'ok' if cond else 'FALHOU'}")

    confere("pc_apita_no_continue", r.get("cena"), "")
    confere("flags_na_1a_pagina", r.get("flags_antes") == {"GAME_CLEAR": True, "POSTGAME_DATA": False},
            str(r.get("flags_antes")))
    confere("falas_do_pc", r.get("paginas") == esperadas, f"paginas={r.get('paginas')} esperadas={esperadas}")
    confere("flag_postgame_ligada", r.get("flags_depois") == {"GAME_CLEAR": True, "POSTGAME_DATA": True},
            str(r.get("flags_depois")))
    w0, w1 = t("w0"), t("w1")
    confere("jogo_livre_no_quarto", w0 and w1 and w0[0] == w1[0] == QUARTO and w0 != w1, f"{w0} -> {w1}")
    desceu, voltou, w2 = t("desceu"), t("voltou"), t("w2")
    confere("escada_e_volta", desceu and desceu[0] == PRIMEIRO_ANDAR and voltou and voltou[0] == QUARTO,
            f"{desceu} -> {voltou}")
    confere("nao_repete_na_2a_vez", voltou and voltou[0] == QUARTO and r.get("cena_2a_vez") is False
            and r.get("flags_2a_vez") == {"GAME_CLEAR": True, "POSTGAME_DATA": True}, str(r.get("flags_2a_vez")))
    confere("anda_depois_da_2a_vez", w2 and voltou and w2[0] == QUARTO and w2 != voltou, f"{voltou} -> {w2}")
    if os.path.exists(p):
        os.remove(p)                                    # o save do teste sai; o que havia antes volta
    if os.path.exists(p + ".qa_poscreditos"):
        os.replace(p + ".qa_poscreditos", p)
    print("RESULTADO pos-creditos:", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if "--continuar" in sys.argv:
        continuar(*a[:2])
        sys.exit(0)
    sys.exit(0 if main(*a[:3]) else 1)
