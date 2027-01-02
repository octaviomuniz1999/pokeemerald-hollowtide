#!/usr/bin/env python3
"""Confere a tela de Area da Pokedex (mapa_dex.py) numa ROM montada, para todas as especies e os tres periodos:
os nomes de lugar que a tabela da Pokedex aponta == os lugares de Lunia cujo encontro (a/0/3/7, lido de novo aqui)
tem a especie. So quem nao aparece em lugar nenhum fica sem nada ("Area Unknown").
Com ESTADO e PASTA (ROM de conteudo + provas/visual), confere tambem no emulador, area por area (rota, cidade e
caverna), que o que acende e o retangulo esperado: em copias da ROM, cada especie fica so numa area (a/1/3/3) e o
amarelo da tela (somando os quadros do pisca) tem de cobrir esse retangulo, nem mais nem menos.
Uso: qa_mapa_dex.py ROM [ESTADO_DO_QUARTO PASTA]      (HG_ENGINE pela variavel HG)
"""
import json, os, shutil, struct, subprocess, sys
import ndspy.narc, ndspy.rom
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lunia_mundo as L
import mapa_dex as D
import mapa_voo as M

# formato de include/encounter.h: taxas, niveis, 3x12 de capim, 4 do radio, surf/quebrar/3 varas (min, max, especie), 4
FMT = "<6B2x12B36H4H" + "BBH" * (5 + 2 + 15) + "4H"


def na_natureza(d, periodo):
    v = struct.unpack(FMT, d)
    nf, surf, pedra, v1, v2, v3 = v[:6]
    capim = v[18:54]
    pares = v[58:58 + 3 * 22]
    especie = pares[2::3]
    out = set(capim[12 * periodo:12 * periodo + 12]) if nf else set()
    for taxa, ini, n in ((surf, 0, 5), (pedra, 5, 2), (v1, 7, 5), (v2, 12, 5), (v3, 17, 5)):
        if taxa:
            out |= set(especie[ini:ini + n])
    if periodo == 2 and (v2 or v3):
        out.add(v[-2])                                           # nightFish
    return {s & 0x7FF for s in out} - {0}


# especie: (numero, y do toque na lista da Dex); as cinco entregues pela prova
ESPECIES = ((131, 104), (163, 104), (246, 64), (373, 104), (349, 24))
TOL = 2


def configuracao(hg):
    cfg_voo = json.load(open(os.path.join(L.REPO, "hollowtide_ds/patches/content/mapa_voo.json")))
    cfg = json.load(open(os.path.join(L.REPO, "hollowtide_ds/patches/content/mapa_dex.json")))
    return cfg_voo, cfg, M._mapas(hg)


def alvos(rom_path, hg):
    """[(nome, "fora"|"caverna", id na tabela da Pokedex, retangulo esperado na tela (x0, y0, x1, y1))]."""
    cfg_voo, cfg, mapas = configuracao(hg)
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    jogo = D.Jogo(rom, cfg_voo, mapas, hg)
    ov = rom.loadArm9Overlays()[D.OV]
    t_fora = struct.unpack_from("<%dH" % D.N_FORA, ov.data, D.TAB_FORA - D.RAM)
    t_cav = struct.unpack_from("<%dH" % D.N_CAVERNA, ov.data, D.TAB_CAVERNA - D.RAM)
    fora, cavernas = D.areas(jogo, cfg_voo, cfg, mapas)
    nomes = {v: k for k, v in mapas.items() if k.startswith("MAP_")}

    def tela(x, y, l, a):                                   # casa do desenho de Voar -> pixel da tela de Area
        return x * 8 + 64, (y - 2) * 8 + 40, (x + l) * 8 + 64, (y - 2 + a) * 8 + 40
    return ([(nomes[f[1][0]], "fora", t_fora.index(f[1][0]), tela(*f[2])) for f in fora] +
            [(nomes[c[1]], "caverna", t_cav.index(c[1]), tela(*c[2], 1, 1)) for c in cavernas])


def variante(rom_path, destino, grupo):
    """Copia da ROM em que a especie k so aparece na area grupo[k], nos tres periodos."""
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    narc = ndspy.narc.NARC(rom.getFileByName("a/1/3/3"))
    F = narc.files
    passo = (len(F) - 3) // 8
    for (sp, _), (_, tipo, i, _) in zip(ESPECIES, grupo):
        for t in range(3):
            F[2 + (3 + t) * passo + sp] = struct.pack("<2I", i, 0) if tipo == "fora" else bytes(4)
            F[2 + t * passo + sp] = struct.pack("<2I", i, 0) if tipo == "caverna" else bytes(4)
    rom.setFileByName("a/1/3/3", narc.save())
    rom.saveToFile(destino)


def prepara(rom_path, estado, pasta):
    """Entrega a Dex nacional e as cinco especies e para na ficha do primeiro da lista: PASTA/det.dst."""
    import qa_mapa_voo as Q
    t = Q.Teste(rom_path, estado, pasta)
    ops = [291]
    for sp, _ in ESPECIES:
        ops += [137, sp, 30, 0, 0, 0, 0x800C]
    t.ir(*L.D(25, 18), extra=(107,), bruto=struct.pack("<HBH", 477, 1, 0x800C) + struct.pack("<%dH" % len(ops), *ops))
    for _ in range(8):
        t.d.press("B", 4, 30)
    t.d.touch(43, 36, 8, 300)                               # menu: POKEDEX
    t.d.press("A", 6, 200)
    t.d.press("A", 6, 200)
    t.d.save(os.path.join(pasta, "det.dst"))


def acende(rom_path, pasta, grupo):
    """Abre a Area de cada especie e imprime o contorno do que acendeu: "ACESO nome x0 y0 x1 y1" (ou "nada")."""
    from ds_driver import DS
    d = DS(rom_path)
    for (sp, toque), (nome, _, _, _) in zip(ESPECIES, grupo):
        d.load(os.path.join(pasta, "det.dst")); d.wait(30)
        d.press("B", 8, 200)                                # volta a lista (abre no 131)
        for _ in range((sp - 1) // 5 - (131 - 1) // 5):
            d.press("DOWN", 8, 40)
        d.wait(60)
        d.touch(48 + 40 * ((sp - 1) % 5), toque, 8, 120)
        d.press("A", 8, 260)                                # a ficha volta na aba AREA
        pts, foto = set(), None
        for _ in range(16):
            d.wait(7)
            im = d.emu.screenshot().convert("RGB")
            novos = {(x, y) for y in range(22, 184) for x in range(68, 252)
                     for r, g, b in [im.getpixel((x, y))] if r >= 240 and g >= 240 and 100 <= b <= 215}
            if foto is None or len(novos) > foto[0]:
                foto = (len(novos), im)
            pts |= novos
        foto[1].crop((0, 0, 256, 192)).save(os.path.join(pasta, f"area_{nome}.png"))
        if pts:
            print("ACESO", nome, min(p[0] for p in pts), min(p[1] for p in pts),
                  max(p[0] for p in pts) + 1, max(p[1] for p in pts) + 1, flush=True)
        else:
            print("ACESO", nome, "nada", flush=True)


def na_tela(rom_path, estado, pasta, hg):
    os.makedirs(pasta, exist_ok=True)
    esperado = alvos(rom_path, hg)

    def roda(*args):                                        # um emulador por processo
        return subprocess.run([sys.executable, os.path.abspath(__file__)] + list(args), capture_output=True,
                              text=True, check=True, timeout=900).stdout
    roda("--prepara", rom_path, estado, pasta)
    erros, tmp = [], os.path.join(pasta, "_variante.nds")
    for k in range(0, len(esperado), len(ESPECIES)):
        grupo = esperado[k:k + len(ESPECIES)]
        variante(rom_path, tmp, grupo)
        lidos = {l.split()[1]: l.split()[2:] for l in roda("--acende", tmp, pasta, json.dumps(grupo)).splitlines()
                 if l.startswith("ACESO ")}
        for nome, tipo, i, (x0, y0, x1, y1) in grupo:
            v = lidos.get(nome, ["nada"])
            ok = v != ["nada"] and all(abs(int(a) - b) <= TOL for a, b in zip(v, (x0, y0, x1, y1)))
            print(f"tela {nome:14} {tipo:7} id {i:2} esperado {x0},{y0}-{x1},{y1} aceso {' '.join(v)} "
                  f"{'ok' if ok else 'FALHOU'}", flush=True)
            if not ok:
                erros.append(f"na tela: {nome} (id {i}) acende {v}, esperado {(x0, y0, x1, y1)}")
    os.remove(tmp)
    print(f"areas conferidas na tela: {len(esperado)}")
    return erros


def main(rom_path, hg, estado=None, pasta=None):
    cfg_voo = json.load(open(os.path.join(L.REPO, "hollowtide_ds/patches/content/mapa_voo.json")))
    cfg = json.load(open(os.path.join(L.REPO, "hollowtide_ds/patches/content/mapa_dex.json")))
    mapas = M._mapas(hg)
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    jogo = D.Jogo(rom, cfg_voo, mapas, hg)
    assert struct.calcsize(FMT) == len(jogo.enc[0]) == 196
    ignorar = {mapas[m] for m in cfg["ignorar"]}
    ov = rom.loadArm9Overlays()[D.OV]
    tab = lambda end, n, f="H": struct.unpack_from("<%d%s" % (n, f), ov.data, end - D.RAM)
    t_fora, t_cav = tab(D.TAB_FORA, D.N_FORA), tab(D.TAB_CAVERNA, D.N_CAVERNA)
    ordem = tab(D.TAB_ORDEM, D.N_ORDEM, "I")
    F = ndspy.narc.NARC(rom.getFileByName("a/1/3/3")).files
    passo = (len(F) - 3) // 8
    erros, vistas, de_fora = [], set(), {}
    for h in jogo.fora + jogo.dentro:
        e = jogo.hdr(h)[0]
        if e >= len(jogo.enc) or not any(bytes(jogo.enc[e])[:6]):
            continue
        for t in range(3):
            for s in na_natureza(bytes(jogo.enc[e]), t):
                s = jogo.formas.get(s, s)
                if h in ignorar:
                    de_fora.setdefault(s, h)
                else:
                    vistas.add((s, t, jogo.nome(h)))
    tabela = set()
    for sp in range(1, passo):
        for t in range(3):
            for banco, ids in ((t, t_cav), (3 + t, t_fora)):
                d = bytes(F[2 + banco * passo + sp])
                lista = struct.unpack("<%dI" % (len(d) // 4), d)
                assert lista[-1] == 0, (sp, banco)
                for i in lista[:-1]:
                    h = ids[i]
                    if h not in ordem:
                        erros.append(f"header {h} fora da lista de nomes (o jogo para)")
                    if banco >= 3:
                        x, y, l, a = F[1][36 * i:36 * i + 4]
                        if not (0 < x and x + l <= 22 and y + a <= M.H - 2):
                            erros.append(f"area {i} fora da tela: {x},{y} {l}x{a}")
                    tabela.add((sp, t, jogo.nome(h)))
    for sp, t, nome in sorted(vistas - tabela):
        erros.append(f"falta: especie {sp} periodo {t} no lugar {nome}")
    for sp, t, nome in sorted(tabela - vistas):
        erros.append(f"sobra: especie {sp} periodo {t} no lugar {nome}")
    # peixe da noite (nenhum mapa de Lunia usa hoje): um registro inventado tem de entrar so a noite
    falso = bytearray(196)
    falso[3:6] = 30, 30, 30
    struct.pack_into("<H", falso, 192, 170)
    assert [170 in D.especies(bytes(falso))[t] for t in range(3)] == [False, False, True]
    assert [170 in na_natureza(bytes(falso), t) for t in range(3)] == [False, False, True]
    com = {s for s, _, _ in vistas}
    so_noite = sorted({s for s in com if {t for a, t, _ in vistas if a == s} == {2}})
    print(f"especies conferidas: {passo - 1}; na natureza: {len(com)}; Area Unknown: {passo - 1 - len(com)}; "
          f"so de noite: {so_noite or 'nenhuma'}")
    print("so nos mapas ignorados (Area Unknown):", sorted(s for s in de_fora if s not in com))
    if estado:
        erros += na_tela(rom_path, estado, pasta, hg)
    for e in erros[:30]:
        print("ERRO", e)
    print(f"RESULTADO qa_mapa_dex ({len(erros)} erros):", "FALHOU" if erros else "ok")
    return 1 if erros else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--prepara":
        prepara(*a[1:4])
    elif a[0] == "--acende":
        acende(a[1], a[2], json.loads(a[3]))
    else:
        if len(a) > 1 and "FAKETIME" not in os.environ and shutil.which("faketime"):
            os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
        sys.exit(main(a[0], os.environ.get("HG", "/home/user/blurosie/hg-engine"), *a[1:3]))
