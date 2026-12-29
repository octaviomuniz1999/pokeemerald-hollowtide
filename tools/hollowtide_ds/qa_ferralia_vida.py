#!/usr/bin/env python3
"""Vida da Ferralia nova (24/12, etapa B), na ROM de conteudo + provas/visual (warp pelo PC do quarto).

1. Falas novas, uma captura por pagina e o numero de paginas igual ao do texto lido da ROM: a placa da estacao (57,22), o
   guarda da sede (29,22) e, na casa de portao da Route 3 (101 = MAP_R35R0101), o porteiro e a viajante, sem e com a
   insignia do Vessel. A equipe continua com um Pokemon so (o porteiro do HGSS dava um Spearow).
2. Trens, com FLAG_HT_VOLTARA_DONE ligada na RAM: Ferralia -> Tradepost, sai para a rua, entra, Tradepost -> Ferralia, sai.
   O ponto de saida especial do save (scrcmd_582) tem de ser a frente de cada estacao.
3. Patio com derrota: um recruta vence (HP 1 e ataque 1 na memoria da batalha), o jogador volta ao Centro, o ginasio continua
   trancado e o Vessel e os recrutas continuam la; depois vence os dois, o Vessel agradece e o ginasio abre.
Uso: qa_ferralia_vida.py ROM ESTADO_DO_QUARTO PASTA [falas|trens|derrota ...]   (HG_ENGINE: variavel HG)
"""
import os, re, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance, goto
from qa_ferralia_ginasio import encontro
from qa_ferralia_saves import objetos, no_lugar
from qa_storm2 import Teste
from qa_voltara_estacao import viagem
import ferralia_cidade as FC
import lunia_mundo as L

FERRALIA, PORTAO, GINASIO, EST_FERR, EST_TRAD, TRADEPOST = 76, 101, 137, 197, 400, 54
F = lambda x, y: L.gba("Ferralia", x, y)
INSIGNIA = struct.pack("<2H", 295, 2)                      # give_badge BADGE_PLAIN
FALAS = [  # nome, mapa, (x, z), lado, comandos antes do warp, (banco, mensagem)
    ("placa_estacao", FERRALIA, F(57, 23), "UP", b"", (581, 50)),
    ("guarda_da_sede", FERRALIA, F(29, 23), "UP", b"", (581, 6)),
    ("porteiro_antes", PORTAO, (3, 8), "LEFT", b"", (388, 0)),
    ("porteiro_depois", PORTAO, (3, 8), "LEFT", INSIGNIA, (388, 1)),
    ("viajante_antes", PORTAO, (6, 8), "UP", b"", (388, 2)),
    ("viajante_depois", PORTAO, (6, 8), "UP", INSIGNIA, (388, 3))]


def bancos(rom):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "msg_dump.py"), os.environ["HG"], rom, tmp],
                       check=True, capture_output=True)
        return {b: open(os.path.join(tmp, f"{b}.txt"), encoding="utf-8", newline="").read().split("\r\n") for b in (581, 388)}


def equipe(d):
    """Pokemon na equipe do save (maximo 6, contador, dados; dentro do SaveData, FieldSystem +0x0C)."""
    a = d.u32(d.fsys + 0x0C) - 0x02000000
    r = bytes(d.emu.memory.unsigned[0x02000000:0x02400000])[a:a + 0x20000]
    return next(r[m.start() + 4] for m in re.finditer(rb"\x06\0\0\0[\x01-\x06]\0\0\0", r) if m.start() % 4 == 0
                and all(r[m.end() + 236 * k:m.end() + 236 * k + 4] != b"\0\0\0\0" for k in range(r[m.start() + 4])))


def especial(d):
    """specialSpawn do save: Location em +0x50 do LocalFieldData, que comeca na posicao atual (FieldSystem +0x20)."""
    p = d.u32(d.fsys + 0x20) + 0x50
    return tuple(d.u32(p + 4 * k) for k in (0, 2, 3))


def falas(s, rom):
    t = bancos(rom)
    for nome, mapa, (x, z), lado, cod, (b, i) in FALAS:
        s.ir(mapa, x, z, cod=cod)
        n = s.falar(lado, nome)
        quer = t[b][i].count("\\r") + 1
        s.confere(nome, n == quer and equipe(s.d) == 1, f"{n}/{quer} paginas, equipe {equipe(s.d)}, {t[b][i][:34]!r}")


def trens(s, rom):
    d = s.d
    s.ir(EST_FERR, 6, 9, cod=struct.pack("<2H", 30, s.num["FLAG_HT_VOLTARA_DONE"]), lado=0)
    s.confere("saida especial, Ferralia", especial(d) == (FERRALIA, 214, 470), especial(d))
    d.press("UP", 4, 20)
    w = viagem(d, ["B", "A"])
    s.confere("trem para Tradepost", w == (EST_TRAD, 14, 10), w)
    s.confere("saida especial, Tradepost", especial(d) == (TRADEPOST, 79, 488), especial(d))
    w = s.ate_parar("DOWN", 14, TRADEPOST); d.wait(240); s.foto("trem_rua_tradepost"); w = d.where()
    s.confere("sai em Tradepost", w == (TRADEPOST, 79, 488), w)
    walk(d, ["UP", "UP"]); d.wait(240)
    s.ate_y(10)
    s.confere("volta ao atendente", d.where() == (EST_TRAD, 14, 10), d.where())
    d.press("UP", 4, 20)
    w = viagem(d, ["B", "A"]); s.foto("trem_chegada_ferralia")
    s.confere("trem para Ferralia", w == (EST_FERR, 6, 9), w)
    s.confere("saida especial, de volta", especial(d) == (FERRALIA, 214, 470), especial(d))
    s.ate_parar("DOWN", 14, FERRALIA); d.wait(240); s.foto("trem_rua_ferralia"); w = d.where()
    s.confere("sai em Ferralia", w == (FERRALIA, 214, 470), w)


def fecha_fala(d):
    """B ate a caixa de fala sumir (as falas da enfermeira e do Vessel tem varias paginas)."""
    calmo = 0
    for _ in range(80):
        calmo = 0 if d.box_visible() else calmo + 1
        if calmo >= 4:
            break
        d.press("B", 4, 40)
    d.wait(60)


def perde(s, mapa=FERRALIA):
    """A luta que comecou no mapa dado, com o Tyranitar da prova (Nv. 100) enfraquecido na memoria ate desmaiar; espera o campo voltar."""
    d, mem, houve = s.d, s.d.emu.memory, False
    for it in range(1500):
        if not d.top_is_field():
            houve = True
            if it % 3 == 0:
                r = bytes(mem.unsigned[0x02000000:0x02400000])
                for m in re.finditer(rb"\xf8\x00.{10}\xf2\x00", r, re.S):
                    b = m.start()
                    hp, mx = struct.unpack_from("<iI", r, b + 0x4C)
                    if r[b + 0x34] == 100 and 0 < mx < 1000 and 0 < hp <= mx:
                        for o in (2, 4, 6, 10):            # ataque, defesa, velocidade, defesa especial
                            mem.write_short(0x02000000 + b + o, 1)
                        mem.write_long(0x02000000 + b + 0x4C, 1)
        elif houve and d.where() and d.where()[0] != mapa:
            break
        d.press("A", 4, 20)
    d.wait(200); fecha_fala(d)
    return houve


def derrota(s, rom):
    d = s.d
    npcs = [F(*p) for p, _ in FC.PESSOAS.values()]
    vai = lambda alvo, tag: goto(d, rom, alvo, L.CELLS, (FERRALIA,), s.pasta, tag, fight_ok=False, avoid=npcs)
    # passa pelo Centro de Ferralia antes (como quem chega andando): e para la que o jogo leva quem perde
    s.ir(FERRALIA, *F(61, 40), cod=struct.pack("<2H", 30, 106) + struct.pack("<6H", 176, 185, 0, 8, 12, 0))
    walk(d, ["RIGHT", "RIGHT", "RIGHT"])                   # (63,40): a frente do recruta 2, que olha para cima
    for _ in range(30):
        if d.box_visible() or not d.top_is_field():
            break
        d.wait(15)
    s.foto("derrota_1_recruta")
    houve = perde(s); w = d.where(); s.foto("derrota_2_centro")
    s.confere("perdeu a luta", houve and w and w[0] != FERRALIA, w)
    s.ate_parar("DOWN", 14, FERRALIA); d.wait(240); w = d.where(); s.foto("derrota_3_rua")
    s.confere("sai do Centro", w and w[0] == FERRALIA and w[1:] == F(35, 38), w)
    s.confere("todos no patio", not no_lugar(objetos(d)), no_lugar(objetos(d)))
    vai(F(42, 15), "porta1"); walk(d, ["UP"] * 2); d.wait(60)
    c = d.box_visible(); s.foto("derrota_4_porta"); advance(d, 8); d.wait(60); w = d.where()
    s.confere("ginasio ainda trancado", c and w and w[0] == FERRALIA, w)
    vai(F(58, 41), "vessel1"); n = s.falar("RIGHT", "derrota_5_vessel_pede")
    s.confere("Vessel pede de novo", n == 4, f"{n} paginas")
    for k, alvo in enumerate((F(63, 40), F(67, 44))):
        vai(alvo, f"recruta{k}"); b = encontro(d)
        s.confere(f"vence o recruta {2 - k}", b, d.where())
        advance(d, 4)
        walk(d, ["UP", "UP"] if k == 0 else ["DOWN", "DOWN"])
    vai(F(58, 41), "vessel2"); n = s.falar("RIGHT", "derrota_6_vessel_agradece"); d.wait(90)
    o = objetos(d)
    s.confere("Vessel agradece e os 3 somem", n == 5 and {"008", "009", "010"} <= set(no_lugar(o)), f"{n} paginas, {no_lugar(o)}")
    vai(F(42, 15), "porta2"); walk(d, ["UP"] * 3); d.wait(240); s.foto("derrota_7_ginasio")
    s.confere("ginasio aberto", d.where() and d.where()[0] == GINASIO, d.where())


def main(rom, estado, pasta, *so):
    os.makedirs(pasta, exist_ok=True)
    s = Teste(Visita(rom, estado, pasta), pasta, rom)
    for f in (falas, trens, derrota):
        if not so or f.__name__ in so:
            f(s, rom)
    print("RESULTADO qa_ferralia_vida:", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:]) else 1)
