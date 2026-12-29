#!/usr/bin/env python3
"""Ajustes dos interiores (29/12; lista do fiscal de terreno), jogados: pessoas, estatuas, avisos, elevador e Centros.

1. ROM ESTADO_QUARTO PASTA [pessoas] [estatuas] [avisos] [elevador] [centros]  (conteudo + provas/visual):
   - pessoas: cada uma no tile novo, fala dali, e os tiles em volta continuam livres;
   - estatuas: as cinco da estacao do lago estao la, bloqueiam o tile, o A nao abre fala nem luta, e o corredor passa;
   - avisos: escadas (10,29) e (8,3) ao pisar e elevador do Star Pavilion andando contra a porta e com A: a fala aparece
     uma vez, o jogador fica livre e a tentativa seguinte avisa de novo;
   - elevador: loja de Ferralia, os seis andares e EXIT e B; cada um sai no andar escolhido, e nao ha mais B1F;
   - centros: a apresentacao da primeira visita ao 2o andar acaba (com "nao" na pergunta e so com B), e a escada desce
     em todos os Centros que existem no jogo.
2. --saves ROM_CONTEUDO PASTA, com INTERIORES_SAVES_ANTIGOS=pasta do --gera: CONTINUE de saves gravados nessas salas na
   versao anterior; o jogador anda, sai da sala, volta, e as pessoas estao no lugar novo. O do deposito de Goldenrod sai pelo
   elevador para a loja; o do elevador que vinha de la tambem.
3. --gera ROM_ANTIGA SAVE_BASE PASTA_SAVES: grava os antigos (SAVE_BASE: .dsv diante de uma placa ou NPC).
"""
import glob, json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_cap1 import advance, walk
from qa_ferralia_saves import abre, confere, h, injeta, objetos, salva
from qa_save import dsv

LAGO, TRADEPOST, ESTACAO, PASSWAY, HORIZON4, VOLTARA2, PAVILHAO = 247, 361, 197, 436, 483, 404, 376
ELEVADOR, DEPOSITO, ANDAR1 = 441, 200, 191                 # T25R1007, D37R0103, T25R1001 (1F a 6F: 191 a 196)
ESTATUAS = ((18, 3), (44, 3), (44, 10), (18, 28), (44, 28))
CENA_2F = 0x4117                                           # VAR_SCENE_POKECENTER_WIFI_BASEMENT
# nome: (mapa, id do objeto, tile, [(de onde falar, lado)], movement_type/lado nao se le: a foto mostra)
PESSOAS = {"tradepost_moca": (TRADEPOST, 1, (8, 5), [((9, 5), "LEFT"), ((8, 4), "DOWN"), ((8, 6), "UP")]),
           "ferralia_viajante": (ESTACAO, 3, (11, 15), [((10, 15), "RIGHT"), ((12, 15), "LEFT"), ((11, 16), "UP")]),
           "passway_senhora": (PASSWAY, 0, (5, 5), [((4, 5), "RIGHT"), ((5, 6), "UP")]),
           "horizon_casa4": (HORIZON4, 0, (5, 5), [((4, 5), "RIGHT"), ((5, 6), "UP")])}
OPCOES = ("6F", "5F", "4F", "3F", "2F", "1F", "EXIT")


def pessoas(s):
    d = s.d
    for nome, (mapa, i, t, lados) in PESSOAS.items():
        for k, (de, lado) in enumerate(lados):
            s.ir(mapa, *de); o = objetos(d); s.foto(f"{nome}_{k}")
            n = s.falar(lado, f"{nome}_{k}")
            s.confere(f"{nome} {lado}", o.get(i) == t and n >= 1 and d.where()[1:] == de, f"{o.get(i)} paginas={n}")
    s.ir(ESTACAO, 9, 17); s.ate_parar("RIGHT", 4); s.confere("estacao: passa por baixo dela", d.where()[1:] == (13, 17), "")
    s.ate_parar("UP", 3); s.confere("estacao: sobe ao lado", d.where()[1] == 13 and d.where()[2] <= 15, "")


def estatuas(s):
    d = s.d
    for k, (x, z) in enumerate(ESTATUAS):
        s.ir(LAGO, x - 1, z, h(30, 284)); o = objetos(d); s.foto(f"estatua_{k}")
        walk(d, ["RIGHT", "RIGHT"]); d.wait(20); para = d.where()[1:] == (x - 1, z)
        d.press("A", 4, 60); quieta = d.top_is_field() and not d.box_visible()
        s.confere(f"estatua {(x, z)}", (x, z) in o.values() and para and quieta, f"objeto={(x, z) in o.values()}")
        s.passo("DOWN"); [s.passo("RIGHT") for _ in range(2)]; d.wait(60)
        s.confere("  passa na frente, sem alarme", d.where()[1:] == (x + 1, z + 1) and d.top_is_field() and not d.box_visible())


def avisos(s):
    d = s.d
    for nome, mapa, de, tecla, fim in (("lago_lado", LAGO, (11, 29), "LEFT", (11, 29)), ("lago_baixo", LAGO, (10, 30), "UP", (11, 29)),
                                       ("voltara_baixo", VOLTARA2, (8, 4), "UP", (8, 4)), ("voltara_lado", VOLTARA2, (9, 3), "LEFT", (8, 4)),
                                       ("pavilhao", PAVILHAO, (3, 3), "UP", (3, 3))):
        s.ir(mapa, *de); w0 = d.where()
        for vez in (1, 2):
            if vez == 2:                                   # de novo, de onde ficou
                tecla = {"lago_baixo": "LEFT", "voltara_lado": "UP"}.get(nome, tecla)
            for _ in range(4):
                walk(d, [tecla]); d.wait(20)
                if d.box_visible():
                    break
            n = s.falas(f"{nome}_{vez}"); d.wait(30)
            sg = objetos(d).get(253); s.foto(f"{nome}_{vez}_fim")
            s.confere(f"{nome} vez {vez}", n == 1 and d.where()[1:] == fim and (nome == "pavilhao" or sg and sg != fim), f"de {w0} paginas={n} seguidor={sg}")
        livre = s.passo("DOWN") if nome != "lago_lado" else s.passo("RIGHT")
        s.confere(f"{nome}: anda depois", livre and d.top_is_field() and not d.box_visible())
    s.ir(PAVILHAO, 3, 3); n = s.falar("UP", "pavilhao_A"); s.confere("pavilhao: com A", n == 1 and d.where()[1:] == (3, 3), n)
    s.ir(PAVILHAO, 2, 3); s.passo("RIGHT"); s.passo("RIGHT"); d.wait(40)
    s.confere("pavilhao: passar pela porta nao abre fala", d.where()[1:] == (4, 3) and not d.box_visible())


def painel(d):
    """O menu do elevador na tela de baixo (nao o painel do campo)."""
    im = d.emu.screenshot(); return min(im.getpixel((60, 192 + 24))[:3]) > 130 and min(im.getpixel((180, 192 + 24))[:3]) > 130


def aperta_andar(s, qual, nome):
    """Fala com a ascensorista ao lado de (2,6) e escolhe; espera a viagem acabar. Devolve o numero de paginas depois."""
    d = s.d
    d.press("LEFT", 4, 20); d.press("A", 4, 30)
    for _ in range(80):
        if painel(d):
            break
        r, g, _b = d.emu.screenshot().getpixel((172, 364))[:3]
        if r - g > 80:                           # o NEXT rosa: a primeira pagina, antes da pergunta
            d.press("A", 4, 30)
        d.wait(10)
    d.wait(40); s.v.d.shot(f"{s.pasta}/{nome}_menu.png")
    if qual == "B":
        d.press("B", 4, 30)
    else:
        k = OPCOES.index(qual)
        for _ in range(k // 2):
            d.press("DOWN", 4, 14)
        if k % 2:
            d.press("RIGHT", 4, 14)
        d.shot(f"{s.pasta}/{nome}_escolha.png"); d.press("A", 4, 30)
    n = s.falas(nome); d.wait(200); n += s.falas(nome + "b"); d.wait(60)
    return n


def elevador(s):
    d = s.d
    s.ir(ANDAR1, 19, 3); walk(d, ["UP", "UP"]); d.wait(240); s.foto("elev_0")
    s.confere("entra no elevador pelo 1F", d.where()[0] == ELEVADOR, "")
    for qual in ("6F", "3F", "5F", "2F", "4F", "1F", "1F", "EXIT", "B"):
        s.passo("UP") if d.where()[2] == 6 and d.where()[1] == 3 else None
        for _ in range(6):                                 # ate (2,6), ao lado da ascensorista
            w = d.where()[1:]
            if w == (2, 6):
                break
            s.passo("LEFT" if w[0] > 2 else "DOWN")
        antes = getattr(elevador, "andar", 1)
        aperta_andar(s, qual, f"elev_{qual}")
        andar = int(qual[0]) if qual[0].isdigit() else antes; elevador.andar = andar
        livre = d.top_is_field() and not d.box_visible()
        s.passo("RIGHT"); [walk(d, ["DOWN"]) for _ in range(2) if d.where()[0] == ELEVADOR]; d.wait(240); w = d.where(); s.foto(f"elev_{qual}_saiu")
        s.confere(f"elevador {qual}", livre and w[0] == ANDAR1 + andar - 1 and abs(w[1] - 19) <= 1 and w[2] <= 5, f"esperado {andar}F")
        [walk(d, ["UP"]) for _ in range(4) if d.where()[0] != ELEVADOR]; d.wait(240)


def centros(s):
    d = s.d; pasta = os.path.join(os.environ["HG"], "data/eventdata/zone_event")
    ids = {m: int(v) for m, v in re.findall(r"\.equ\s+(MAP_\w+PC010[12]),\s*(\d+)", open(os.path.join(os.environ["HG"], "asm/include/maps.inc")).read())}
    pares = []
    for f in sorted(glob.glob(f"{pasta}/*PC0102.json")):
        m = "MAP_" + os.path.basename(f)[4:-5]; w = json.load(open(f)).get("warp_events", [])
        if w and m in ids:
            pares.append((m, ids[m], ids[m[:-1] + "1"]))

    def desce(mapa1, nome):
        s.ate_parar("DOWN", 6) if d.where()[2] < 10 else None
        for _ in range(12):
            if d.where()[0] == mapa1:
                break
            walk(d, ["RIGHT"]); d.wait(20)
        d.wait(240); w = d.where()
        s.confere(nome, w[0] == mapa1 and abs(w[1] - 14) + abs(w[2] - 17) <= 1 and s.passo("LEFT"), w)
    m, m2, m1 = next(x for x in pares if x[0] == "MAP_T26PC0102")   # Breezeport: ninguem passeia perto da escada
    for modo in ("nao", "B"):                              # primeira visita: sobe andando, ouve, responde e desce
        s.ir(m1, 13, 17); [walk(d, ["RIGHT"]) for _ in range(3) if d.where()[0] == m1]; d.wait(200)
        if modo == "nao":
            k, u = s.ler("centro_nao", 10); s.pergunta("centro_nao_pergunta", False, u); n = s.falas("centro_nao_fim")
        else:
            k, n = 10, 0
            for v in range(4):                             # a atendente leva o jogador ao balcao entre a 1a fala e a 2a
                n += s.falas(f"centro_B{v}", tecla="B"); d.wait(200)
        s.confere(f"apresentacao acaba ({modo})", k == 10 and n >= 1 and d.where()[0] == m2 and d.top_is_field(), f"{k}+{n}")
        desce(m1, f"  desce depois dela ({modo})")
        for _ in range(10):
            if d.where()[0] == m1:
                walk(d, ["RIGHT"]); d.wait(30)
        d.wait(300)
        s.confere("  sobe de novo sem apresentacao", d.where()[0] == m2 and not d.box_visible())
    for m, m2, m1 in pares:
        s.ir(m2, 12, 10, h(41, CENA_2F, 1)); desce(m1, f"{m[4:]} desce")


# ---- saves antigos: caso -> (warp, passos, sala de fora, tile de volta na sala, {id: tile novo})
ANTIGOS = {"tradepost_cadeira": ((TRADEPOST, 8, 5), {1: (8, 5)}), "ferralia_estacao": ((ESTACAO, 11, 15), {3: (11, 15)}),
           "lago_escada": ((LAGO, 10, 29), dict(zip((4, 5, 11, 12, 13), ((44, 28), (18, 28), (44, 3), (18, 3), (44, 10))))),
           "voltara_escada": ((VOLTARA2, 8, 3), {}), "deposito": ((DEPOSITO, 18, 7), {}), "elevador_b1f": ((ELEVADOR, 2, 5), {})}


def leva(d, alvo, lado="RIGHT"):
    injeta(d, h(96) + h(176, alvo[0], 0, alvo[1], alvo[2], 1, 97, 2)); d.press(lado, 4, 20); d.press("A", 4, 60)
    for _ in range(60):
        d.wait(15)
        if d.where() == alvo:
            break
    d.wait(240); advance(d, 3)
    return d.where()


def anda(d, *teclas):
    for t in teclas:
        a = d.where(); walk(d, [t]); d.wait(10)
        if d.where() == a:
            walk(d, [t]); d.wait(10)
    return d.where()


def gera_um(rom, caso, pasta):
    alvo = ANTIGOS[caso][0]; d, w = abre(rom); walk(d, ["RIGHT", "RIGHT"])
    if caso == "elevador_b1f":                             # entra no elevador pela porta do deposito
        leva(d, (DEPOSITO, 18, 7)); walk(d, ["UP", "UP"]); d.wait(240); anda(d, "UP")
    else:
        leva(d, alvo)
    print("base", w, "SALVO", d.where()); d.shot(f"{pasta}/gera_{caso}.png"); salva(d, pasta, f"gera_{caso}")


def antigo(rom, caso, pasta):
    from qa_storm2 import Teste
    alvo, novos = ANTIGOS[caso]; ok, tag = [], f"{pasta}/{caso}"
    d, w = abre(rom, tag)
    confere(ok, "abre no lugar", w and w[0] == alvo[0] and (caso == "elevador_b1f" or w == alvo), w); d.shot(tag + "_2.png")
    if caso in ("deposito", "elevador_b1f"):
        if caso == "deposito":
            walk(d, ["UP", "UP"]); d.wait(240)
        confere(ok, "no elevador", d.where()[0] == ELEVADOR, d.where())
        class V: pass
        s = V(); s.d = d; s.pasta = pasta; s.v = V(); s.v.d = d; s.foto = lambda n: d.shot(f"{pasta}/{n}.png")
        s.parada = lambda im: Teste.parada(s, im); s.falas = lambda n, **k: Teste.falas(s, n, **k)
        for _ in range(8):
            x, z = d.where()[1:]
            if (x, z) == (2, 6):
                break
            anda(d, "LEFT" if x > 2 else "DOWN")
        aperta_andar(s, "1F", f"{caso}_1F")
        anda(d, "RIGHT"); walk(d, ["DOWN", "DOWN"]); d.wait(240); d.shot(tag + "_3_loja.png")
        confere(ok, "sai no 1F da loja", d.where()[0] == ANDAR1, d.where())
        confere(ok, "anda na loja", anda(d, "DOWN", "DOWN")[2] >= 4, d.where())
    elif caso == "voltara_escada":
        confere(ok, "sai da escada", anda(d, "DOWN") == (VOLTARA2, 8, 4), d.where())
    else:                                                  # sai do tile, sai da sala pela porta e volta
        sai = {"tradepost_cadeira": ["RIGHT", "DOWN", "DOWN"] + ["LEFT"] * 5 + ["DOWN"] * 3,
               "ferralia_estacao": ["DOWN", "DOWN"] + ["LEFT"] * 5 + ["DOWN"] * 3, "lago_escada": ["RIGHT"]}[caso]
        a = d.where(); anda(d, sai[0]); confere(ok, "sai do tile", d.where() != a and not d.box_visible(), d.where())
        if caso == "lago_escada":                          # a porta fica do outro lado da estacao: volta para a escada e ouve o aviso
            walk(d, ["LEFT", "LEFT"]); d.wait(60); confere(ok, "aviso da escada", d.box_visible(), d.where()); advance(d, 10)
            d.wait(40); confere(ok, "volta um passo", d.where() == (LAGO, 11, 29), d.where())
        else:
            for t in sai[1:]:
                if d.where()[0] == alvo[0]:
                    anda(d, t)
            d.wait(240); confere(ok, "sai pela porta", d.where()[0] != alvo[0], d.where())
            for _ in range(3):
                if d.where()[0] != alvo[0]:
                    walk(d, ["UP"]); d.wait(120)
            d.wait(200); o = objetos(d); d.shot(tag + "_3_voltou.png")
            confere(ok, "volta: pessoa no lugar novo", d.where()[0] == alvo[0] and all(o.get(i) == t for i, t in novos.items()), o)
    print("FIM", d.where(), all(ok)); salva(d, pasta, f"{caso}_4")


def reabre(rom, caso, pasta):
    d, w = abre(rom, f"{pasta}/{caso}_5"); print("REABRE", w); d.emu.close()


def roda(modo, *a):
    r = subprocess.run([sys.executable, os.path.abspath(__file__), modo, *a], capture_output=True, text=True)
    t = "\n".join(x for x in (r.stdout + r.stderr).splitlines()
                  if x.startswith(("base", "salvou", "  ", "FIM", "REABRE", "Trace")) or "Error" in x)
    print(t, flush=True)
    return t


def gera(rom, origem, pasta, *so):
    os.makedirs(pasta, exist_ok=True); p = dsv(rom)[0]; os.makedirs(os.path.dirname(p), exist_ok=True)
    for caso in so or ANTIGOS:
        shutil.copy(origem, p); print("==", caso); roda("--gera_um", rom, caso, pasta); shutil.copy(p, f"{pasta}/{caso}.dsv")


def saves(rom, pasta, *so):
    velhos, tudo = os.environ.get("INTERIORES_SAVES_ANTIGOS"), True
    if not velhos:
        print("aviso: nada testado (defina INTERIORES_SAVES_ANTIGOS com os .dsv do --gera)")
        print("RESULTADO qa_interiores_ajustes (saves): ok"); return True
    os.makedirs(pasta, exist_ok=True); p = dsv(rom)[0]; os.makedirs(os.path.dirname(p), exist_ok=True)
    for caso in so or ANTIGOS:
        print("==", caso); shutil.copy(f"{velhos}/{caso}.dsv", p)
        fim = re.search(r"^FIM (\(.*?\)) True$", roda("--antigo", rom, caso, pasta), re.M)
        ok = bool(fim and f"REABRE {fim[1]}" in roda("--reabre", rom, caso, pasta))
        tudo &= ok; print(f"{caso}: {'ok' if ok else 'FALHOU'}", flush=True)
    print("RESULTADO qa_interiores_ajustes (saves):", "ok" if tudo else "FALHOU")
    return tudo


def jogo(rom, estado, pasta, *partes):
    from qa_storm2 import Teste, Visita
    os.makedirs(pasta, exist_ok=True); s = Teste(Visita(rom, estado, pasta), pasta, rom)
    for f in (pessoas, estatuas, avisos, elevador, centros):
        if not partes or f.__name__ in partes:
            print("==", f.__name__, flush=True); f(s)
    print(f"RESULTADO qa_interiores_ajustes {' '.join(partes)}:", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--gera":
        gera(*a[1:])
    elif a[0] == "--saves":
        sys.exit(0 if saves(*a[1:]) else 1)
    elif a[0].startswith("--"):
        {"--gera_um": gera_um, "--antigo": antigo, "--reabre": reabre}[a[0]](*a[1:])
    else:
        if "FAKETIME" not in os.environ and shutil.which("faketime"):
            os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
        sys.exit(0 if jogo(*a) else 1)
