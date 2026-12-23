#!/usr/bin/env python3
"""Teste da trovoada do epilogo (23/12): a tempestade da Storm Mountain para depois de "The storm was gone." e nao volta.
ROM de conteudo + provas/visual + provas/porygon (warp pelo PC do quarto; comandos de script escritos na RAM antes do
warp, como no qa_storm3). 32 = MAP_R28 (a trilha), 90 = MAP_T31 (crista e cume), 462 = a caverna do cume.

Medida do clima: a chuva e os relampagos mexem a tela de cima mesmo com o jogador parado; o tempo limpo, quase nada.
`mexe` = fracao media de pixels que mudam entre amostras seguidas (24 amostras, de 3 em 3 quadros), so a parte de cima
da tela (sem a caixa de texto). Capturas de cada medida em PASTA.

Casos (nesta ordem: o SAVE fica por ultimo, porque cada warp da prova recarrega um estado com a memoria de save antiga):
- antes do epilogo (VAR_HT_EPILOGUE = 0): cume e trilha com trovoada (referencia);
- warp da prova com VAR_HT_EPILOGUE = 3 (o mapa carrega do zero): trilha (32) e cume (90) limpos;
- outros mapas iguais: um mapa com neve (clima 5) continua mexendo com VAR_HT_EPILOGUE = 3; o Flash (comando 181) numa
  caverna escura (clima 11) ainda clareia a tela;
- o fim (script 013 do cume, VAR_HT_EPILOGUE = 2 ao chegar, como na volta do epilogo): na 1a pagina da fala 19
  ("Hours later...") a trovoada continua; na 2a ("The storm was gone.") ela para; o resto da cena e o Mega Ring;
- depois, sem warp da prova: andar ate a caverna e voltar (o cume recarrega) -> limpo; SAVE pelo menu no cume;
- SAVE/CONTINUE (--continuar, processo novo e emulador novo, como o qa_save): o cume volta limpo.
Uso: qa_trovoada.py ROM ESTADO_DO_QUARTO PASTA        (HG: variavel HG; a ROM deve ter nome proprio: .dsv novo)
     qa_trovoada.py --continuar ROM PASTA            (chamado sozinho pelo primeiro)
"""
import os, re, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))

T31, TRILHA, CAVERNA = 90, 32, 462
SETFLAG, SETVAR, FLASH = 30, 41, 181
LIMPO, TEMPESTADE = 0.006, 0.012       # limites de `mexe` (medidos 23/12: limpo 0,000-0,002; trovoada ~0,027)
MENU = (283, 284, 285, 286)             # FLAG_GOT_BAG, _TRAINER_CARD, _SAVE_BUTTON, _OPTIONS_BUTTON (o estado do quarto
                                        # e de antes da mae: sem eles o menu so tem o cartao, sem SAVE)


def mexe(d, pasta, nome, y1=130):
    """Fracao media de pixels da tela de cima (linhas 0..y1) que mudam entre amostras seguidas."""
    import numpy as np
    ams = []
    for _ in range(24):
        ams.append(np.asarray(d.emu.screenshot().convert("RGB").crop((0, 0, 256, y1)), dtype=np.int16))
        d.wait(3)
    d.emu.screenshot().crop((0, 0, 256, 192)).save(f"{pasta}/{nome}.png")
    dif = [float((abs(a - b).sum(axis=2) > 24).mean()) for a, b in zip(ams, ams[1:])]
    return sum(dif) / len(dif)


def brilho(d):
    im = d.emu.screenshot().crop((0, 0, 256, 192)).convert("L").resize((32, 24))
    return sum(im.getdata()) / 768


def celula_do_header(rom, h):
    """Centro (x, z) de mundo de uma celula da matriz 0 com o header h, ou None (interior)."""
    import ndspy.rom, ndspy.narc
    from matrix import Matrix
    m = Matrix(ndspy.narc.NARC(ndspy.rom.NintendoDSRom.fromFile(rom).getFileByName("a/0/4/1")).files[0])
    for i, x in enumerate(m.headers):
        if x == h:
            return (i % m.w) * 32 + 16, (i // m.w) * 32 + 16
    return None


def perto_de_warp(rom, h):
    """(x, z) locais um tile acima do 1o warp do header h (interiores: chao livre perto da porta), ou None."""
    import ndspy.rom, ndspy.narc
    from hgss_catalog import HDR
    r = ndspy.rom.NintendoDSRom.fromFile(rom)
    a9 = r.loadArm9()
    sec = next(x for x in a9.sections if x.ramAddress <= HDR < x.ramAddress + len(x.data))
    ev = struct.unpack_from("<H", sec.data, HDR - sec.ramAddress + 24 * h + 18 - 2)[0]
    evs = ndspy.narc.NARC(r.getFileByName("a/0/3/2")).files
    if ev >= len(evs):
        return None
    e, p = evs[ev], 0
    for size in (0x14, 0x20):
        p += 4 + struct.unpack_from("<I", e, p)[0] * size
    if struct.unpack_from("<I", e, p)[0] == 0:
        return None
    x, z = struct.unpack_from("<2H", e, p + 4)
    return x, max(z - 1, 0)


def headers_com_clima(rom, clima):
    import ndspy.rom
    from hgss_catalog import HDR
    a9 = ndspy.rom.NintendoDSRom.fromFile(rom).loadArm9()
    sec = next(s for s in a9.sections if s.ramAddress <= HDR < s.ramAddress + len(s.data))
    base = HDR - sec.ramAddress
    return [h for h in range(540) if base + 24 * h + 20 < len(sec.data) and sec.data[base + 24 * h + 20] >> 1 == clima]


def ir_e_depois(s, mapa, x, z, depois, lado=0):
    """Como Sessao.ir, mas com comandos de script DEPOIS do warp (ja no mapa novo), antes do releaseall."""
    from qa_liga2 import ram, RAM0, PADRAO
    from qa_cap1 import advance
    d = s.d
    d.load(s.v.pc); d.wait(2)
    d.press("A", 4, 4)
    i = ram(d).find(PADRAO)
    assert i >= 0, "comando warp da prova nao achado na RAM"
    prog = struct.pack("<6H", 176, mapa, 0, x, z, lado) + depois + struct.pack("<2H", 97, 2)
    for k, b in enumerate(prog):
        d.emu.memory.write_byte(RAM0 + i + k, b)
    for _ in range(60):
        d.wait(15)
        w = d.where()
        if w and w[0] == mapa and w[1:] == (x, z):
            break
    d.wait(150)
    advance(d, 2); d.wait(30)


def fase1(rom, estado, pasta):
    from qa_visual import Visita
    from qa_cap1 import walk, advance
    from qa_storm3 import Cume, continua
    from qa_save import save_menu, dsv
    v = Visita(rom, estado, pasta)
    s = Cume(v, pasta, rom)
    from qa_liga2 import HG
    s.num.update({k: int(x) for k, x in re.findall(r"\.equ\s+(VAR_\w+),\s*(\d+)",
                                                   open(os.path.join(HG, "data/scr_seq/include/hollowtide_flags.inc")).read())})
    d = s.d
    VAR = s.num["VAR_HT_EPILOGUE"]
    done = b"".join(struct.pack("<2H", SETFLAG, f) for f in (s.num["FLAG_HT_SUMMIT_DONE"],) + MENU)

    # referencia: antes do epilogo
    s.ir_gba("StormSummit", 12, 17, lado=0)
    m1 = mexe(d, pasta, "a1_cume_antes")
    s.ir_gba("StormTrail", 20, 40, lado=0)
    m2 = mexe(d, pasta, "a2_trilha_antes")
    s.confere("antes_trovoada_cume_e_trilha", m1 > TEMPESTADE and m2 > TEMPESTADE, f"mexe cume={m1:.3f} trilha={m2:.3f}")

    # warp da prova com VAR 3 (o mapa carrega do zero): trilha e cume
    v3 = done + struct.pack("<3H", SETVAR, VAR, 3)
    s.ir_gba("StormTrail", 20, 40, cod=v3, lado=0)
    m5 = mexe(d, pasta, "d1_trilha_var3")
    s.ir_gba("StormSummit", 12, 17, cod=v3, lado=0)
    m6 = mexe(d, pasta, "d2_cume_var3")
    s.confere("depois_trilha_e_cume_limpos", m5 < LIMPO and m6 < LIMPO, f"mexe trilha={m5:.3f} cume={m6:.3f}")

    # outros mapas: neve (5) continua; o Flash numa caverna escura (11) clareia
    neve = [(h, celula_do_header(rom, h) or perto_de_warp(rom, h)) for h in headers_com_clima(rom, 5)]
    neve = [(h, c) for h, c in neve if c]
    if neve:
        h, (x, z) = neve[0]
        s.ir(h, x, z, cod=v3, lado=0)
        m7 = mexe(d, pasta, f"e1_neve_header{h}")
        s.confere("outro_clima_igual_neve", m7 > LIMPO, f"header {h} mexe={m7:.3f}")
    else:
        print("outro_clima_igual_neve            sem celula externa com neve (so interiores): nao testado")
    escuro = [(h, celula_do_header(rom, h) or perto_de_warp(rom, h)) for h in headers_com_clima(rom, 11)]
    escuro = [(h, c) for h, c in escuro if c]
    if escuro:
        h, (x, z) = escuro[0]
        s.ir(h, x, z, cod=v3, lado=0)
        b0 = brilho(d); d.emu.screenshot().crop((0, 0, 256, 192)).save(f"{pasta}/e2_escuro_antes.png")
        ir_e_depois(s, h, x, z, struct.pack("<H", FLASH))
        d.wait(240)
        b1 = brilho(d); d.emu.screenshot().crop((0, 0, 256, 192)).save(f"{pasta}/e3_escuro_flash.png")
        s.confere("flash_igual_clareia", b1 > b0 + 5, f"header {h} brilho {b0:.0f} -> {b1:.0f}")
    else:
        print("flash_igual                       sem caverna escura na matriz: nao testado aqui")
    # o fim: chega ao cume como na volta do epilogo (VAR 2); o 013 comeca sozinho
    s.ir_gba("StormSummit", 11, 8, cod=done + struct.pack("<3H", SETVAR, VAR, 2), lado=0)
    pag, ultimo = 0, None
    med = {}
    for _ in range(600):
        c = s.pagina(ultimo, limite=1)
        if c is not None:
            if not continua(ultimo, c):
                pag += 1
                if pag in (1, 2):
                    # 1a pagina da fala 19: trovoada ainda; 2a ("The storm was gone."): o comando 100 ja rodou
                    if pag == 2:
                        d.wait(150)
                    med[pag] = mexe(d, pasta, f"b{pag}_fala19_pagina{pag}", y1=120)
            ultimo = c
            s.foto(f"b_fim_p{pag:02d}")
            d.press("A", 4, 30)
            continue
        if d.box_visible():
            d.press("A", 4, 30); continue
        if s.flag("FLAG_HT_RECEIVED_KEY_STONE") and not d.box_visible():
            break
        d.wait(20)
    d.wait(60)
    m3 = mexe(d, pasta, "b3_depois_da_cena")
    s.confere("fala19_trovoada_ate_a_fala", med.get(1, 0) > TEMPESTADE, f"pagina 1 mexe={med.get(1, 0):.3f}")
    s.confere("fala19_para_na_fala", med.get(2, 1) < LIMPO and m3 < LIMPO and s.epi() == 3,
              f"pagina 2 mexe={med.get(2, 1):.3f} depois={m3:.3f} VAR={s.epi()} key_stone={s.flag('FLAG_HT_RECEIVED_KEY_STONE')}")

    # sem warp da prova: ate a caverna e de volta (o cume recarrega); o jogador esta em (11,8)
    for t in ["DOWN"] * 7 + ["LEFT"] * 4:
        s.passo(t)
    walk(d, ["UP"])
    for _ in range(40):
        if s.mapa() == CAVERNA:
            break
        d.wait(10)
    d.wait(120)
    for _ in range(6):
        if s.mapa() == T31:
            break
        walk(d, ["DOWN"]); d.wait(30)
    d.wait(150); advance(d, 2)
    s.passo("DOWN"); s.passo("RIGHT")
    m4 = mexe(d, pasta, "c1_cume_depois_da_caverna")
    s.confere("recarrega_cume_limpo", s.mapa() == T31 and m4 < LIMPO, f"mexe={m4:.3f} mapa={s.mapa()}")
    # (o SAVE fica por ultimo: cada warp da prova recarrega um estado, e o estado traz junto a memoria de save antiga)
    print("dsv antes do save:", dsv(rom)[1])
    save_menu(d, pasta, "c2_save")
    print("dsv depois do save:", dsv(rom)[1])
    w_save = d.where()

    return s.ok, w_save


def fase2(rom, pasta):
    from ds_driver import DS
    from qa_cap1 import advance
    from qa_save import dsv
    d = DS(rom)
    print("dsv ao abrir:", dsv(rom)[1])
    for i in range(200):
        d.wait(60)
        d.press("START" if i % 2 else "A", 4, 30)
        if i > 10 and d.top_is_field():
            break
    d.wait(200); advance(d, 3)
    w = d.where()
    m = mexe(d, pasta, "f1_continue_cume")
    ok = w is not None and w[0] == T31 and m < LIMPO
    print(f"{'continue_cume_limpo':32} {w} mexe={m:.3f} {'ok' if ok else 'FALHOU'}")
    print("FASE2", "ok" if ok else "FALHOU")


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    ok, w = fase1(rom, estado, pasta)
    print("FASE1 salvo em", w)
    r = subprocess.run([sys.executable, __file__, "--continuar", rom, pasta], capture_output=True, text=True)
    print("\n".join(l for l in r.stdout.splitlines() if not l.startswith("Autodetect")))
    if r.returncode:
        print(r.stderr[-2000:])
    ok &= "FASE2 ok" in r.stdout
    print("RESULTADO trovoada do epilogo:", "ok" if ok else "FALHOU")
    return ok


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.environ["FAKETIME"] = "1"
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    if sys.argv[1] == "--continuar":
        fase2(sys.argv[2], sys.argv[3])
        sys.exit(0)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
