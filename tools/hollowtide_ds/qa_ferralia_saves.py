#!/usr/bin/env python3
"""Saves da Ferralia antiga na Ferralia nova (24/12, src/ht_ferralia.c), com SAVE/CONTINUE de verdade: um emulador novo por
passo, sem savestate.

1. --gera ROM_ANTIGA SAVE_BASE PASTA_SAVES: abre SAVE_BASE (.dsv com o jogador diante de uma placa ou NPC) na ROM antiga (a
   de entrega, sem provas) e grava um .dsv por caso. O robo aperta A e troca na RAM o comeco do script lido por um warp
   ate perto do lugar; as portas ele atravessa andando, a luta do patio e a do jogo, e o SAVE e o do menu.
   Casos: rua, ponta_norte (norte da Route 3, linhas que eram do mapa 76), patio (depois de vencer um recruta, com o outro
   de pe), centro e ginasio (salvos dentro do predio).
2. ROM_NOVA PASTA, com FERRALIA_SAVES_ANTIGOS=PASTA_SAVES: CONTINUE de cada save. Nas ruas: abre em (195, 486), a frente do
   Centro novo; dentro de predio: abre no mesmo lugar e a saida leva a porta nova. Depois: o jogador anda, o seguidor vai
   atras, os NPCs da cidade estao no lugar (ferralia_cidade.PESSOAS), salva, fecha, e o CONTINUE seguinte abre onde salvou.
   No caso do patio a cena continua na cidade nova: vence o 2o recruta, salva no patio, reabre, o Vessel agradece, os tres
   somem e o ginasio abre.
Os saves sao gerados uma vez e ficam fora do repositorio. Uso: ver acima. (Sem faketime: e teste de save.)
"""
import os, re, shutil, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from ds_driver import DS
from qa_cap1 import walk, advance, goto, fight
from qa_save import save_menu, dsv
import ferralia_cidade as FC
import lunia_mundo as L

LE_SCRIPT = 0x0203FE2C                                     # ScriptReadHalfword (HeartGold EUA)
FERRALIA, ROUTE3, GINASIO = 76, 43, 137
FRENTE_DO_CENTRO = (FERRALIA, 195, 486)
CARGO = 304                                                # FLAG_HT_FERRALIA_CARGO_DONE (hollowtide_flags.inc)
TYRANITAR, CRUNCH = 248, 242
# caso: (warp na cidade antiga, passos, saida esperada na cidade nova quando salvo dentro de um predio)
CASOS = {"rua": ((FERRALIA, 66, 141), ["LEFT", "UP"], None),
         "ponta_norte": ((FERRALIA, 67, 157), ["LEFT"], None),
         "patio": ((FERRALIA, 89, 120), [], None),
         "centro": ((FERRALIA, 45, 118), ["UP"] * 4, (195, 486)),
         "ginasio": ((FERRALIA, 74, 107), ["UP"] * 5, (202, 462))}


def injeta(d, prog):
    """O proximo script que o jogo ler vira `prog` (escrito por cima da copia dele na RAM)."""
    feito = []

    def gancho(addr, size):
        if not feito:
            p = d.u32(d.emu.memory.register_arm9.r0 + 8)
            for k, b in enumerate(prog):
                d.emu.memory.write_byte(p + k, b)
            feito.append(p)
    d.emu.memory.register_exec(LE_SCRIPT, gancho)
    return feito


def h(*v):
    return struct.pack(f"<{len(v)}H", *v)


def abre(rom, foto=None, vira="LEFT"):
    """Liga o console, CONTINUE; devolve (d, where) sem andar (o avatar so aparece quando o jogador anda: um passo virado)."""
    d = DS(rom)
    for i in range(200):
        d.wait(60)
        d.press("START" if i % 2 else "A", 4, 30)
        if i > 10 and d.top_is_field():
            break
    d.wait(240)
    if foto:
        d.shot(foto + "_1_abriu.png")
    d.press("A", 4, 40); advance(d, 4)
    d.press(vira, 2, 30)                                   # toque curto: so vira (se ja nao olhava para esse lado)
    return d, d.where()


def objetos(d):
    """{id: (x, z)} dos objetos vivos do campo (LocalMapObject de 0x12C bytes, a partir do jogador, id 255)."""
    p = d.u32(d.avatar + 0x30)
    out = {}
    for i in range(-64, 64):
        o = p + i * 0x12C
        if not 0x02000000 <= o < 0x023FFE00 or not d.u32(o) & 1:
            continue
        x, z, n = d.u32(o + 0x64), d.u32(o + 0x6C), d.u32(o + 8)
        if x < 1024 and z < 1024 and n < 256:
            out[n] = (x, z)
    return out


def lidera(d):
    """Troca o ultimo Pokemon da equipe com o primeiro (na RAM; o warp seguinte refaz o seguidor)."""
    r = bytes(d.emu.memory.unsigned[0x02000000:0x02400000])
    for m in re.finditer(rb"\x06\0\0\0[\x02-\x06]\0\0\0", r):
        n, a = r[m.start() + 4], m.end()
        if m.start() % 4 == 0 and all(r[a + 236 * k:a + 236 * k + 4] != b"\0\0\0\0" for k in range(n)):
            u = a + 236 * (n - 1)
            for k in range(236):
                d.emu.memory.write_byte(0x02000000 + a + k, r[u + k]); d.emu.memory.write_byte(0x02000000 + u + k, r[a + k])
            return n
    raise RuntimeError("equipe nao achada na RAM")


def gera(rom, caso, pasta):
    alvo, passos, _ = CASOS[caso]
    d, w = abre(rom)
    walk(d, ["RIGHT", "RIGHT"])                            # para diante da placa do ginasio de Harvestvale (104,113)
    print("base:", w, "->", d.where())

    def warp(mapa, x, z, cod=b"", lado="RIGHT"):
        injeta(d, h(96) + cod + h(176, mapa, 0, x, z, 0, 97, 2))
        d.press(lado, 4, 20); d.press("A", 4, 60)
        for _ in range(60):
            d.wait(15)
            w = d.where()
            if w == (mapa, x, z):
                break
        d.wait(200)
        return d.where()
    cod = b""
    if caso == "ginasio":
        cod = h(30, CARGO)                                 # setflag: o ginasio aberto
    if caso == "patio":                                    # um Pokemon forte na frente da equipe, para a luta de verdade
        cod = h(137, TYRANITAR, 100, 0, 0, 0, 0x800C)      # give_mon
        print("warp:", warp(FERRALIA, 66, 140, cod)); print("equipe:", lidera(d))
        cod = h(139, 0, 0, CRUNCH)                         # set_mon_move; o recepcionista (66,139) da o script do 2o warp
    print("warp:", warp(*alvo, cod, "UP" if caso == "patio" else "RIGHT")); d.shot(f"{pasta}/gera_{caso}_1.png")
    walk(d, passos); d.wait(240); advance(d, 3)
    if caso == "patio":
        walk(d, ["RIGHT"])
        for _ in range(60):
            if not d.top_is_field():
                fight(d); break
            d.press("A", 4, 30)
        d.wait(200); advance(d, 6)
    print("lugar:", d.where(), objetos(d)); d.shot(f"{pasta}/gera_{caso}_2.png")
    salva(d, pasta, f"gera_{caso}")


def salva(d, pasta, tag):
    """SAVE do menu, ate o menu do campo voltar ("Saving a lot of data..." demora mais na 1a vez), e fecha o emulador."""
    save_menu(d, pasta, tag)
    for _ in range(120):
        if d.top_is_field() and not d.box_visible():
            break
        d.wait(30); d.press("B", 4, 10)
    print("salvou:", d.top_is_field()); d.wait(120); d.emu.close()


def confere(ok, nome, c, extra=""):
    ok.append(bool(c)); print(f"  {nome:26} {extra} {'ok' if c else 'FALHOU'}")


def no_lugar(o, sem=()):
    """Os NPCs da cidade nos tiles do ferralia_cidade.py (quem anda pode estar ate 2 tiles longe)."""
    falta = [n for n, ((x, y), _) in FC.PESSOAS.items() if n not in sem
             and not any(abs(px - 160 - x) + abs(pz - 448 - y) <= 2 for i, (px, pz) in o.items() if i < 253)]
    return falta


def novo(rom, caso, pasta):
    ok, tag = [], f"{pasta}/{caso}"
    fora = CASOS[caso][2]
    d, w = abre(rom, tag)
    o = objetos(d)
    if fora:
        confere(ok, "abre dentro do predio", w and w[0] not in (FERRALIA, ROUTE3), w)
        for _ in range(8):
            walk(d, ["DOWN"]); d.wait(30)
            if d.where() and d.where()[0] == FERRALIA:
                break
        d.wait(240); w = d.where(); o = objetos(d); d.shot(tag + "_1b_saiu.png")
        confere(ok, "sai pela porta nova", w and w[0] == FERRALIA and (w[1], w[2] - w[2] % 1) == fora, w)
    else:
        confere(ok, "abre na frente do Centro", w == FRENTE_DO_CENTRO, w)
    sem = ("008", "009", "010") if caso == "ginasio" else ()
    falta = no_lugar(o, sem)
    confere(ok, "NPCs no lugar", not falta, f"{len(o)} objetos, faltam {falta}")
    walk(d, ["DOWN", "DOWN", "LEFT", "LEFT", "LEFT"]); d.wait(40)
    w2, o = d.where(), objetos(d)
    confere(ok, "anda", w2 and w2 != w and w2[0] == FERRALIA, w2)
    s = o.get(253)
    confere(ok, "seguidor atras", s and abs(s[0] - w2[1]) + abs(s[1] - w2[2]) <= 2, s)
    d.shot(tag + "_2_andou.png")
    if caso == "patio":
        F = lambda x, y: L.gba("Ferralia", x, y)
        npcs = [F(59, 41), F(69, 44), F(63, 41), F(67, 42)]
        luta, _ = goto(d, rom, F(63, 40), L.CELLS, (FERRALIA,), pasta, "patio", avoid=npcs)
        for _ in range(40):
            if luta or not d.top_is_field() or d.box_visible():
                break
            d.wait(15)
        if not luta:
            for _ in range(40):
                if not d.top_is_field():
                    fight(d); luta = 1; break
                d.press("A", 4, 30)
        d.wait(200); advance(d, 6)
        confere(ok, "2o recruta luta", luta, d.where())
    print("FIM", d.where(), all(ok)); salva(d, pasta, f"{caso}_4")


def reabre(rom, caso, pasta):
    d, w = abre(rom, f"{pasta}/{caso}_5", "UP")
    o = objetos(d)
    walk(d, ["RIGHT"] * 2); w2 = d.where(); d.shot(f"{pasta}/{caso}_6_andou.png")
    if caso == "patio":                                    # salvo no meio da cena, no patio novo: agora o Vessel
        ok, tag = [], f"{pasta}/{caso}"
        F = lambda x, y: L.gba("Ferralia", x, y)
        npcs = [F(59, 41), F(69, 44), F(63, 41), F(67, 42)]
        d.press("A", 4, 40); advance(d, 8)                 # o recruta vencido pode estar ao lado
        goto(d, rom, F(58, 41), L.CELLS, (FERRALIA,), pasta, "vessel", avoid=npcs)
        d.press("RIGHT", 4, 20); d.press("A", 4, 90); d.shot(tag + "_3_vessel.png"); fala = d.box_visible()
        for _ in range(80):                                # as cinco paginas, ate a caixa sumir
            d.press("B", 4, 40)
            if not d.box_visible():
                d.wait(40)
                if not d.box_visible():
                    break
        d.wait(90)
        falta = no_lugar(objetos(d), ())
        confere(ok, "Vessel agradece e somem", fala and set(falta) >= {"008", "009"}, falta)
        goto(d, rom, F(42, 15), L.CELLS, (FERRALIA,), pasta, "porta", fight_ok=False)
        walk(d, ["UP"] * 3); d.wait(240)
        confere(ok, "ginasio aberto", d.where() and d.where()[0] == GINASIO, d.where())
        walk(d, ["DOWN"] * 3); d.wait(240)
        confere(ok, "volta a rua", d.where() and d.where()[0] == FERRALIA, d.where())
        print("PATIO", all(ok))
    print("REABRE", w, 253 in o, w2 != w)


def roda(modo, rom, caso, pasta):
    r = subprocess.run([sys.executable, __file__, modo, rom, caso, pasta], capture_output=True, text=True)
    t = "\n".join(l for l in (r.stdout + r.stderr).splitlines() if not l.startswith(("WIFI", "DeSmuME")))
    print(t, flush=True)
    return t


def main_gera(rom, base, pasta, so=()):
    os.makedirs(pasta, exist_ok=True); p = dsv(rom)[0]
    os.makedirs(os.path.dirname(p), exist_ok=True)
    for caso in so or CASOS:
        shutil.copy(base, p); print("==", caso)
        roda("--um", rom, caso, pasta); shutil.copy(p, f"{pasta}/{caso}.dsv")


def main(rom, pasta, so=()):
    os.makedirs(pasta, exist_ok=True); p = dsv(rom)[0]
    os.makedirs(os.path.dirname(p), exist_ok=True)
    saves = os.environ.get("FERRALIA_SAVES_ANTIGOS")
    if not saves:
        print("RESULTADO qa_ferralia_saves: FALHOU (defina FERRALIA_SAVES_ANTIGOS com os .dsv do --gera)"); return False
    tudo = True
    for caso in so or CASOS:
        print("==", caso); shutil.copy(f"{saves}/{caso}.dsv", p)
        saida = [roda("--novo", rom, caso, pasta), roda("--reabre", rom, caso, pasta)]
        fim = re.search(r"^FIM (\(.*\)) True$", saida[0], re.M)
        volta = re.search(r"^REABRE (\(.*?\)) True True$", saida[1], re.M)
        ok = bool(fim and volta and fim[1] == volta[1]) and (caso != "patio" or saida[1].count("PATIO True") == 1)
        tudo &= ok; print(f"{caso}: {'ok' if ok else 'FALHOU'}")
    print("RESULTADO qa_ferralia_saves:", "ok" if tudo else "FALHOU")
    return tudo


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--gera":
        main_gera(a[1], a[2], a[3], a[4:])
    elif a[0] in ("--um", "--novo", "--reabre"):
        {"--um": gera, "--novo": novo, "--reabre": reabre}[a[0]](*a[1:4])
    else:
        sys.exit(0 if main(a[0], a[1], a[2:]) else 1)
