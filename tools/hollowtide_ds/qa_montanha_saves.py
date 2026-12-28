#!/usr/bin/env python3
"""Saves de antes de 25/12 (montanha 7 linhas ao norte e casa de portao na Passway; src/ht_ferralia.c, VAR_HT_SAVE_VERSION), com
SAVE e CONTINUE de verdade: ROM de conteudo, um emulador novo por passo, sem savestate.

1. --gera ROM_ANTIGA SAVE_BASE PASTA_SAVES: a partir de um save diante de uma placa ou NPC, grava um .dsv por caso na ROM de antes.
   O robo aperta A e troca na RAM o comeco do script lido por um warp; na cabana e na caverna ele entra andando pela porta.
2. ROM_NOVA PASTA, com MONTANHA_SAVES_ANTIGOS=PASTA_SAVES. Cada save:
   - abre onde deve: trilha, crista e cume no pe da trilha; debaixo da casa de portao, na frente dela; cabana, caverna e fora da
     montanha no mesmo lugar;
   - cabana e caverna: a saida cai na porta de agora, e nenhum lugar guardado no save (entrada, volta da corda) fica no mapa antigo;
   - da para sair dali andando, com o seguidor;
   - salva ali (na montanha, um lugar que nao e o pe da trilha) e fecha: o CONTINUE seguinte abre onde salvou, porque a versao
     ficou no save.
   JOGO NOVO na ROM nova, sem nenhum CONTINUE antes: salva na montanha e abre onde salvou.
Os saves sao gerados uma vez e ficam fora do repositorio. (Sem faketime: e teste de save.)
"""
import os, re, shutil, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_ferralia_saves import abre, confere, h, injeta, objetos, salva
from qa_cap1 import advance, walk
from qa_save import dsv

TRILHA, CRISTA, PASSWAY, CABANA, CAVERNA = 32, 90, 422, 296, 462
PE, PORTAO = (TRILHA, 122, 372), (PASSWAY, 239, 210)
NOVO = (TRILHA, 124, 366)                                      # o SAVE do jogo novo
# caso: (warp na ROM antiga, passos ate o lugar do SAVE, onde abre (None = onde salvou), porta de saida na ROM nova, passos para sair)
CASOS = {"trilha": ((TRILHA, 121, 376), [], PE, None, ["RIGHT"] + ["UP"] * 5),
         "alto_da_trilha": ((CRISTA, 118, 345), [], PE, None, ["RIGHT"] + ["UP"] * 5),
         "crista": ((CRISTA, 128, 301), [], PE, None, ["RIGHT"] + ["UP"] * 5),
         "cume": ((CRISTA, 121, 274), [], PE, None, ["RIGHT"] + ["UP"] * 5),
         "passway_portao": ((PASSWAY, 239, 206), [], PORTAO, None, ["DOWN", "DOWN"]),
         "passway_fora": ((PASSWAY, 239, 214), [], None, None, ["DOWN", "DOWN"]),
         "cabana": ((CRISTA, 117, 326), ["UP"] * 2, None, (CRISTA, 117, 319), ["DOWN"] * 8),
         "caverna": ((CRISTA, 117, 280), ["UP"] * 2, None, (CRISTA, 117, 273), ["DOWN"] * 8),
         "longe": ((67, 104, 115), [], None, None, ["LEFT", "LEFT", "UP"])}


def warp(d, mapa, x, z, lado="RIGHT"):
    injeta(d, h(96) + h(176, mapa, 0, x, z, 0, 97, 2))
    d.press(lado, 4, 20); d.press("A", 4, 60)
    for _ in range(60):
        d.wait(15)
        if d.where() == (mapa, x, z):
            break
    d.wait(240); advance(d, 3)
    return d.where()


def lugares(d):
    """Os cinco Location do LocalFieldData: atual, entrada, anterior, dynamicWarp, specialSpawn: [(mapa, warp, x, z)]."""
    p = d.u32(d.fsys + 0x20)
    return [struct.unpack("<4i", bytes(d.emu.memory.unsigned[p + 20 * i:p + 20 * i + 16])) for i in range(5)]


def velho(l):
    """Lugar que so existe no desenho antigo: a fileira das portas antigas da cabana, da caverna e do pe da trilha."""
    return l[0] in (TRILHA, CRISTA) and l[3] in (279, 280, 325, 326, 383, 384)


def um(rom, caso, pasta):
    alvo, passos, *_ = CASOS[caso]
    d, w = abre(rom)
    walk(d, ["RIGHT", "RIGHT"])
    print("base", w, "warp", warp(d, *alvo))
    walk(d, passos); d.wait(240); advance(d, 3)
    d.shot(f"{pasta}/gera_{caso}.png"); print("SALVO", d.where(), lugares(d)); salva(d, pasta, f"gera_{caso}")


def novo(rom, caso, pasta, salvo):
    ok, tag = [], f"{pasta}/{caso}"
    _, _, abre_em, porta, sai = CASOS[caso]
    d, w = abre(rom, tag)
    confere(ok, "abre no lugar", w == (abre_em or eval(salvo)), w)
    l = lugares(d); confere(ok, "lugares guardados", not any(map(velho, l[1:])), l)
    walk(d, sai); d.wait(200); w2, o = d.where(), objetos(d); d.shot(tag + "_2_saiu.png")
    if porta:
        confere(ok, "a saida cai na porta nova", w2[0] in (TRILHA, CRISTA) and w2[1] == porta[1] and 0 <= w2[2] - porta[2] <= 7, w2)
    else:
        confere(ok, "anda", w2 and w2 != w and abs(w2[1] - w[1]) + abs(w2[2] - w[2]) >= min(len(sai) - 1, 1), w2)
    s = o.get(253)
    confere(ok, "seguidor", s and abs(s[0] - w2[1]) + abs(s[1] - w2[2]) <= 2, s)
    print("FIM", d.where(), all(ok)); salva(d, pasta, f"{caso}_3")


def jogo_novo(rom, caso, pasta, _):
    from ds_driver import DS
    from ds_intro import new_game
    d = DS(rom); new_game(d)
    walk(d, ["UP", "UP", "LEFT", "LEFT", "LEFT", "UP", "LEFT", "LEFT"]); d.wait(200); advance(d, 45); d.wait(60)
    walk(d, ["DOWN"] * 8); d.wait(200); advance(d, 10)
    walk(d, ["DOWN"] * 14 + ["RIGHT"] * 8)                      # ate o morador ao lado da placa de Dawnmere
    warp(d, *NOVO)
    d.shot(f"{pasta}/{caso}_1.png"); print("FIM", d.where(), d.where() and d.where()[0] == TRILHA); salva(d, pasta, f"{caso}_3")


def reabre(rom, caso, pasta, _):
    d, w = abre(rom, f"{pasta}/{caso}_4")
    print("REABRE", w); d.emu.close()


def roda(modo, rom, caso, pasta, *mais):
    r = subprocess.run([sys.executable, os.path.abspath(__file__), modo, rom, caso, pasta, *mais], capture_output=True, text=True)
    t = "\n".join(x for x in (r.stdout + r.stderr).splitlines()
                  if x.startswith(("base", "SALVO", "salvou", "  ", "FIM", "abriu", "REABRE", "Trace", "ALTO")) or "Error" in x)
    print(t, flush=True)
    return t


def main_gera(rom, base, pasta, so=()):
    os.makedirs(pasta, exist_ok=True); p = dsv(rom)[0]
    os.makedirs(os.path.dirname(p), exist_ok=True)
    for caso in so or CASOS:
        shutil.copy(base, p); print("==", caso)
        s = re.search(r"^SALVO (\(.*?\))", roda("--um", rom, caso, pasta), re.M)
        shutil.copy(p, f"{pasta}/{caso}.dsv"); open(f"{pasta}/{caso}.txt", "w").write(s[1] if s else "")


def main(rom, pasta, so=()):
    os.makedirs(pasta, exist_ok=True); p = dsv(rom)[0]
    os.makedirs(os.path.dirname(p), exist_ok=True)
    saves, tudo = os.environ.get("MONTANHA_SAVES_ANTIGOS"), True
    if not saves:
        print("RESULTADO qa_montanha_saves: FALHOU (defina MONTANHA_SAVES_ANTIGOS com os .dsv do --gera)"); return False
    for caso in so or [*CASOS, "jogo_novo"]:
        print("==", caso)
        if caso == "jogo_novo":
            if os.path.exists(p):
                os.remove(p)
            a = roda("--jogo_novo", rom, caso, pasta, "")
        else:
            shutil.copy(f"{saves}/{caso}.dsv", p)
            a = roda("--novo", rom, caso, pasta, open(f"{saves}/{caso}.txt").read())
        b = roda("--reabre", rom, caso, pasta, "")
        fim, volta = re.search(r"^FIM (\(.*\)) True$", a, re.M), re.search(r"^REABRE (\(.*\))$", b, re.M)
        ok = bool(fim and volta and fim[1] == volta[1])
        tudo &= ok; print(f"{caso}: {'ok' if ok else 'FALHOU'}", flush=True)
    print("RESULTADO qa_montanha_saves:", "ok" if tudo else "FALHOU")
    return tudo


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--gera":
        main_gera(a[1], a[2], a[3], a[4:])
    elif a[0].startswith("--"):
        {"--um": um, "--novo": novo, "--jogo_novo": jogo_novo, "--reabre": reabre}[a[0]](*a[1:])
    else:
        sys.exit(0 if main(a[0], a[1], a[2:]) else 1)
