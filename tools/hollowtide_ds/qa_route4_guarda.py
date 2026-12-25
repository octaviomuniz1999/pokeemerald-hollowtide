#!/usr/bin/env python3
"""Guarda da casa de portao da Route 4 (24/12): sem a insignia do Vessel, quem vem de Ferralia volta um passo.

1. ROM ESTADO_DO_QUARTO PASTA, na ROM de conteudo + provas/visual (sem a porygon: ela da a insignia do Vessel):
   - sem a insignia, da rua para dentro da casa e contra o guarda nas tres linhas do corredor (6, 7 e 8), andando e correndo,
     duas vezes seguidas: a fala inteira, volta para a coluna 6, o seguidor continua atras; falando com o guarda, a mesma fala;
     a saida oeste continua livre;
   - vindo da Route 4 sem a insignia: atravessa sem fala nenhuma e sai em Ferralia; meia-volta antes do guarda leva de volta a
     Route 4; depois de passar por ele, barra;
   - Vessel: luta de verdade no ginasio, sai andando ate a rua, passa pelo guarda sem fala nenhuma ate a Route 4, e volta; o
     guarda diz que a estrada abriu.
2. --saves ROM PASTA, na ROM de conteudo, com FERRALIA_SAVES_ANTIGOS (rua.dsv, sem insignia): CONTINUE na rua, anda ate o guarda,
   barra, salva dentro da casa, fecha, CONTINUE no mesmo lugar e barra de novo. Se a pasta tiver portao_oeste.dsv, portao_leste.dsv
   e route4.dsv (--gera ROM_ANTIGA PASTA_SAVES: salvos andando na copia de 24/12, com a cidade antiga e sem o guarda): a oeste barra, e os outros dois voltam a
   Ferralia sem fala nenhuma.
Uso: ver acima. (O modo 1 roda com faketime; o 2 e de save, sem faketime.)
"""
import os, re, shutil, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from ds_driver import keymask, Keys
from qa_visual import Visita
from qa_cap1 import walk, advance, goto
from qa_ferralia_saves import abre, objetos, salva
from qa_liga2 import Sessao
from qa_storm2 import Teste
from qa_save import dsv
import lunia_mundo as L

FERRALIA, ROUTE4, CASA, GINASIO = 76, 38, 97, 137
F = lambda x, y: L.gba("Ferralia", x, y)
LADO = {"RIGHT": (1, 0), "LEFT": (-1, 0), "DOWN": (0, 1), "UP": (0, -1)}


def banco379(rom):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "msg_dump.py"), os.environ["HG"], rom, tmp],
                       check=True, capture_output=True)
        return open(os.path.join(tmp, "379.txt"), encoding="utf-8", newline="").read().split("\r\n")


def segue(d, tecla, fim, limite=16):
    """Anda numa direcao ate `fim(where)`, a caixa abrir ou nao andar mais. Devolve (chegou, caixa)."""
    parado = 0
    for _ in range(limite * 2):
        w = d.where()
        if w and fim(w):
            return True, False
        d.press(tecla, 12, 28)
        for _ in range(6):                                 # o "!" do guarda antes da caixa; a troca de mapa
            if d.box_visible():
                return False, True
            if d.where() != w:
                break
            d.wait(15)
        parado = parado + 1 if d.where() == w else 0
        if parado > 4:
            break
    return bool(d.where() and fim(d.where())), d.box_visible()


def linha(d, z):
    """Dentro da casa: vai para a linha z do corredor sem sair da coluna."""
    for _ in range(12):
        w = d.where()
        if w[2] == z:
            return True
        d.press("UP" if w[2] > z else "DOWN", 8, 28)
    return False


def seguidor(d):
    w, s = d.where(), objetos(d).get(253)
    return bool(s and w and abs(s[0] - w[1]) + abs(s[1] - w[2]) == 1), s


def anda_ate(d, rom, alvo, mapa, limite=500):
    """Anda ate o alvo num interior de um bloco. As passagens que nao abrem (paredes de um lado so, vasos, treinadores) sao
    aprendidas batendo nelas."""
    import collections
    import ndspy.narc, ndspy.rom
    from hgss_catalog import HDR
    from hgss_seams import perms
    from matrix import Matrix
    from qa_route3 import batalha
    r = ndspy.rom.NintendoDSRom.fromFile(rom)
    sec = next(x for x in r.loadArm9().sections if x.ramAddress <= HDR < x.ramAddress + len(x.data))
    n = struct.unpack_from("<H", sec.data, HDR - sec.ramAddress + 24 * mapa + 4)[0]
    m = Matrix(ndspy.narc.NARC(r.getFileByName("a/0/4/1")).files[n])
    pm = perms(ndspy.narc.NARC(r.getFileByName("a/0/6/5")).files[m.land[0]])
    fechadas, parado = set(), 0
    for _ in range(limite):
        if d.box_visible() or not d.top_is_field():
            batalha(d); advance(d, 3); continue
        w = d.where(); c = (w[1], w[2])
        if c == alvo:
            return True
        prev, q = {alvo: None}, collections.deque([alvo])  # do alvo para ca: prev[c] e o proximo passo
        while q and c not in prev:
            a = q.popleft()
            for k, (dx, dz) in LADO.items():
                b = (a[0] - dx, a[1] - dz)
                if b not in prev and min(b) >= 0 and max(b) < 32 and not pm[b[1] * 32 + b[0]] & 0x8000 and (b, k) not in fechadas:
                    prev[b] = (a, k); q.append(b)
        if c not in prev:
            print("sem caminho:", c, sorted(fechadas)); return False
        k = prev[c][1]
        d.press(k, 12, 28)
        parado = parado + 1 if d.where() == w else 0
        if parado >= 4 and not d.box_visible() and d.top_is_field():
            fechadas.add((c, k)); parado = 0
    return False


def ate_a_casa(d, rom, pasta, tag, frente=F(75, 25), celulas=L.CELLS):
    npcs = [p for n, p in objetos(d).items() if n < 253]
    goto(d, rom, frente, celulas, (FERRALIA,), pasta, tag, fight_ok=False, avoid=npcs)
    segue(d, "RIGHT", lambda w: w[0] == CASA); d.wait(200)
    return d.where() and d.where()[0] == CASA


def barrado(s, nome, paginas):
    """Vai para leste ate o guarda e confere a fala, a volta e o seguidor."""
    d = s.d
    livre, caixa = segue(d, "RIGHT", lambda w: w[1] >= 8 or w[0] != CASA)
    na_fala = d.where()
    n = s.falas(nome) if caixa else 0
    d.wait(60); w = d.where(); atras, seg = seguidor(d); s.foto(f"{nome}_volta")
    s.confere(nome, not livre and caixa and n == paginas and na_fala[1] == 7 and w[:2] == (CASA, 6) and w[2] == na_fala[2]
              and atras, f"{n}/{paginas} paginas, parou em {na_fala}, seguidor {seg}")


def visual(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    s = Teste(Visita(rom, estado, pasta), pasta, rom)
    d, t = s.d, banco379(rom)
    pag = t[8].count("\\r") + 1
    s.confere("texto novo na ROM", t[8].startswith("Hold on! The road to Route 4") and t[0].endswith("The road to Route 4 is open."), t[8][:40])
    # 1. de Ferralia, sem a insignia
    s.ir(FERRALIA, *F(73, 25))
    segue(d, "RIGHT", lambda w: w[0] == CASA); d.wait(200)
    s.confere("entra na casa", d.where()[0] == CASA)
    for z in (7, 6, 8):
        for _ in range(3):
            segue(d, "LEFT", lambda w: w[1] <= 4)
        linha(d, z)
        barrado(s, f"barra_linha{z}", pag)
    barrado(s, "barra_de_novo", pag)
    segue(d, "LEFT", lambda w: w[1] <= 3)
    d.emu.input.keypad_add_key(keymask(Keys.KEY_B))        # correndo
    barrado(s, "barra_correndo", pag)
    d.emu.input.keypad_rm_key(keymask(Keys.KEY_B)); d.wait(10)
    linha(d, 6)
    n = s.falar("UP", "guarda_antes")
    s.confere("guarda, sem insignia", n == pag, f"{n} paginas")
    linha(d, 7)
    ok, c = segue(d, "LEFT", lambda w: w[0] == FERRALIA); d.wait(200); s.foto("sai_oeste")
    s.confere("sai para Ferralia", d.where()[0] == FERRALIA and not c)
    # 2. da Route 4, sem a insignia
    s.ir(ROUTE4, *L.gba("Route4", 3, 16))
    segue(d, "LEFT", lambda w: w[0] == CASA); d.wait(200)
    s.confere("Route 4: entra na casa", d.where()[0] == CASA)
    ok, c = segue(d, "LEFT", lambda w: w[1] <= 7)
    s.confere("chega ao guarda sem fala", ok and not c)
    ok, c = segue(d, "RIGHT", lambda w: w[0] == ROUTE4); d.wait(200)
    s.confere("meia-volta: Route 4", d.where()[0] == ROUTE4 and not c)
    segue(d, "LEFT", lambda w: w[0] == CASA); d.wait(200)
    ok, c = segue(d, "LEFT", lambda w: w[1] <= 5); s.foto("da_route4_passou")
    s.confere("passa pelo guarda sem fala", ok and not c)
    barrado(s, "da_route4_depois_barra", pag)
    ok, c = segue(d, "LEFT", lambda w: w[0] == FERRALIA); d.wait(200)
    s.confere("Route 4 -> Ferralia", d.where()[0] == FERRALIA and not c)
    # 3. Vessel e a passagem
    s.ir(GINASIO, 13, 5, cod=struct.pack("<2H", 30, s.num["FLAG_HT_FERRALIA_CARGO_DONE"]), lado=0)
    d.press("UP", 4, 20); d.press("A", 4, 30)
    luta = False
    for _ in range(3000):
        if not d.top_is_field():
            luta = True
        elif luta:
            break
        d.press("A", 4, 20)
    d.wait(200)
    for _ in range(4):
        s.falas("vessel", 200); d.wait(60)
    s.confere("vence o Vessel", luta)
    anda_ate(d, rom, (6, 24), GINASIO)                        # a porta e o (6, 25)
    segue(d, "DOWN", lambda w: w[0] == FERRALIA); d.wait(200)
    s.confere("sai do ginasio a pe", d.where()[0] == FERRALIA)
    s.confere("chega a casa", ate_a_casa(d, rom, pasta, "rua"))
    ok, c = segue(d, "RIGHT", lambda w: w[1] >= 8); s.foto("passa_com_insignia")
    s.confere("passa livre", ok and not c)
    ok, c = segue(d, "RIGHT", lambda w: w[0] == ROUTE4); d.wait(200); s.foto("chega_na_route4")
    s.confere("chega a Route 4", d.where()[0] == ROUTE4 and not c)
    segue(d, "LEFT", lambda w: w[0] == CASA); d.wait(200)
    ok, c = segue(d, "LEFT", lambda w: w[1] <= 6)
    s.confere("volta livre", ok and not c)
    linha(d, 6)
    n = s.falar("UP", "guarda_depois")
    s.confere("guarda, com insignia", n == t[0].count("\\r") + 1, f"{n} paginas")
    linha(d, 7)
    ok, c = segue(d, "RIGHT", lambda w: w[0] == ROUTE4)
    s.confere("passa de novo", ok and not c)
    print("RESULTADO qa_route4_guarda:", "ok" if s.ok else "FALHOU")
    return s.ok


# ---- saves
class Solto:
    """O minimo de um Teste para um emulador aberto pelo CONTINUE."""
    def __init__(self, d, pasta):
        self.d, self.pasta, self.ok = d, pasta, True

    confere, falas = Sessao.confere, Sessao.falas

    def foto(self, nome):
        self.d.shot(f"{self.pasta}/{nome}.png")


def um(modo, rom, pasta, caso):
    """Um passo num emulador proprio."""
    d, w = abre(rom, f"{pasta}/{modo[2:]}_{caso}", "LEFT")
    s = Solto(d, pasta)
    pag = 0 if modo == "--grava" else banco379(rom)[8].count("\\r") + 1
    print("abriu:", w)
    if modo == "--grava":                                  # ROM antiga: anda da rua ate o lugar do caso e salva
        # a cidade antiga: canto (25, 92), a seta do portao em (95, 132)
        ate_a_casa(d, rom, pasta, caso, (93, 132), [(x, y) for x in range(4) for y in range(2, 5)])
        quer = {"portao_oeste": lambda w: w[1] == 4, "portao_leste": lambda w: w[0] == CASA and w[1] == 9,
                "route4": lambda w: w[0] == ROUTE4}[caso]
        segue(d, "RIGHT", quer); d.wait(200)
        s.confere("lugar do save", quer(d.where()))
    elif modo == "--rua":
        s.confere("chega a casa", ate_a_casa(d, rom, pasta, caso))
        barrado(s, f"saves_{caso}_barra", pag)
    elif modo in ("--oeste", "--reabre"):
        s.confere("abre dentro da casa", w[0] == CASA and w[1] < 7)
        barrado(s, f"saves_{caso}_{modo[2:]}", pag)
    else:                                                  # --leste: do outro lado, sem a insignia
        s.confere("abre depois do guarda", w[0] == ROUTE4 or (w[0] == CASA and w[1] > 7))
        if w[0] == ROUTE4:
            segue(d, "LEFT", lambda w: w[0] == CASA); d.wait(200)
        ok, c = segue(d, "LEFT", lambda w: w[0] == FERRALIA); d.wait(200); s.foto(f"saves_{caso}_ferralia")
        s.confere("volta a Ferralia sem fala", d.where()[0] == FERRALIA and not c)
    print("FIM", d.where(), s.ok)
    salva(d, pasta, f"{caso}_{modo[2:]}")


def roda(modo, rom, pasta, caso):
    r = subprocess.run([sys.executable, __file__, modo, rom, pasta, caso], capture_output=True, text=True)
    t = "\n".join(l for l in (r.stdout + r.stderr).splitlines() if not l.startswith(("WIFI", "DeSmuME")))
    print(t, flush=True)
    return re.search(r"^abriu: (.*)$", t, re.M), re.search(r"^FIM (\(.*\)) True$", t, re.M)


ANTIGOS = {"portao_oeste": "--oeste", "portao_leste": "--leste", "route4": "--leste"}


def gera(rom, pasta):
    p = dsv(rom)[0]; os.makedirs(os.path.dirname(p), exist_ok=True)
    for caso in ANTIGOS:
        print("==", caso); shutil.copy(f"{os.environ['FERRALIA_SAVES_ANTIGOS']}/rua.dsv", p)
        if roda("--grava", rom, pasta, caso)[1]:
            shutil.copy(p, f"{pasta}/{caso}.dsv")


def saves(rom, pasta):
    os.makedirs(pasta, exist_ok=True); p = dsv(rom)[0]; os.makedirs(os.path.dirname(p), exist_ok=True)
    origem = os.environ.get("FERRALIA_SAVES_ANTIGOS")
    if not origem:
        print("RESULTADO qa_route4_guarda saves: FALHOU (defina FERRALIA_SAVES_ANTIGOS)"); return False
    tudo = True
    for caso, modo in [("rua", "--rua")] + list(ANTIGOS.items()):
        if not os.path.exists(f"{origem}/{caso}.dsv"):
            print(f"{caso}: sem save antigo, pulado"); continue
        print("==", caso); shutil.copy(f"{origem}/{caso}.dsv", p)
        _, fim = roda(modo, rom, pasta, caso); ok = bool(fim)
        if ok and modo != "--leste":                       # salvo dentro da casa: reabre no mesmo tile e barra de novo
            abriu, fim2 = roda("--reabre", rom, pasta, caso)
            ok = bool(fim2 and abriu and abriu[1] == fim[1])
        tudo &= ok; print(f"{caso}: {'ok' if ok else 'FALHOU'}")
    print("RESULTADO qa_route4_guarda saves:", "ok" if tudo else "FALHOU")
    return tudo


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--gera":
        gera(a[1], a[2])
    elif a[0] == "--saves":
        sys.exit(0 if saves(a[1], a[2]) else 1)
    elif a[0].startswith("--"):
        um(*a[:4])
    else:
        if "FAKETIME" not in os.environ and shutil.which("faketime"):
            os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
        sys.exit(0 if visual(*a[:3]) else 1)
