#!/usr/bin/env python3
"""Teste dirigido dos eventos da Route 12 River Bend (18/12, etapa 2), na ROM de conteudo + provas/visual +
provas/porygon (warp pelo PC do quarto; o Tyranitar Nv 100 da prova). 20 = MAP_R12 (a Route 12 de Kanto), 14 = MAP_R06
(a Route 5, onde cai a placa leste). Coordenadas do GBA (lunia_mundo.gba).

Casos:
- arquivos: a placa (banco 334, mensagem 6) com o texto do GBA; os times e as falas dos tres treinadores no 0100; as
  bolas (scr_seq_0141 222/224/226 = Mystic Water, Water Stone, Big Pearl) no hg-engine montado; a tabela 92 do
  encounters.narc (a/0/3/7) da ROM igual a do GBA (terra: especies e nivel do meio da faixa; surf: as 5 vagas; varas
  velha/boa/super nas vagas do convert_encounters; taxas 20/4/30);
- treinadores (Artur, Bia, Nico), numa sessao cada: antes (flag de treinador vencido desligada; o jogador entra na
  visao, o treinador vem e fala as paginas da fala de abertura), luta (o time do slot no 0100: especie e nivel de cada
  Pokemon na memoria da batalha; modo de QA do qa_storm2: o adversario com 1 HP) e depois (flag ligada; falar com ele
  da as paginas da fala de depois, sem nova luta);
- itens: as 3 bolas dao o item (caixa) e ligam a flag nova (FLAG_HT_R12_ITEM_1-3); as flags das 2 bolas da Route 12 de
  Kanto (usadas pela Route 10) continuam desligadas;
- placa leste: abre a janela de placa do HGSS (placa_visivel do qa_liga), nao a caixa de fala, e o tile e da Route 5;
- selvagens: a tabela 92 inteira na RAM depois do warp para a Route 12 (o jogo carrega a tabela do header); no mato
  alto (29-30, 9) comeca uma luta com especie e nivel da tabela de terra do GBA.
Capturas em PASTA. Uso: qa_route12_eventos.py ROM ESTADO_DO_QUARTO PASTA   (HG_ENGINE: variavel HG)
"""
import json, os, re, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_liga2 import REPO, HG, ram
from qa_liga import placa_visivel
from qa_storm2 import Teste, caixa_depois, numeros
from qa_cap1 import walk, advance
import lunia_mundo as L

ROUTE12, ROUTE5 = 20, 14
ENCDATA = 92                                   # ENCDATA_R12_ROUTE_12
TRAINER_FLAG_BASE = 1360
# nome, slot (0100), posicao do treinador no GBA, inicio, passos ate a visao, lado para falar depois
TREINADORES = [("artur", 409, (20, 12), (18, 10), ["DOWN", "DOWN"], "RIGHT"),
               ("bia", 454, (4, 18), (5, 16), ["DOWN", "DOWN"], "LEFT"),
               ("nico", 417, (29, 20), (30, 22), ["UP", "UP"], "LEFT")]
# nome, de onde falar (GBA), lado, flag nova, script 0141, item
ITENS = [("mystic_water", (14, 7), "UP", "FLAG_HT_R12_ITEM_1", 222, 243),
         ("water_stone", (19, 24), "UP", "FLAG_HT_R12_ITEM_2", 224, 84),
         ("big_pearl", (33, 24), "DOWN", "FLAG_HT_R12_ITEM_3", 226, 89)]
VELHAS = ("FLAG_HIDE_ITEMBALL_R12_CALCIUM", "FLAG_HIDE_ITEMBALL_R12_YELLOW_FLUTE")
OLD_MAP, GOOD_MAP, SUPER_MAP = [0, 1, 0, 0, 0], [2, 3, 4, 2, 2], [5, 6, 7, 8, 9]


def especies():
    return {k: int(v) for k, v in re.findall(r"#define\s+(SPECIES_\w+)\s+(\d+)", open(os.path.join(HG, "include/constants/species.h")).read())}


def slot_0100(slot):
    """(nome, [(especie, nivel)], {tipo: texto}) da entrada nova do slot no 0100-trainers.patch."""
    patch = open(os.path.join(REPO, "hollowtide_ds/patches/content/0100-trainers.patch"), encoding="utf-8").read()
    a = patch.index(f"\n+    [{slot}] = {{")
    linhas = []
    for l in patch[a + 1:].split("\n")[1:]:
        if l.startswith("-"):
            continue
        if l[1:].startswith("    [") or l.startswith("@@"):
            break
        linhas.append(l[1:])
    bloco = "\n".join(linhas)
    sp = especies()
    nome = re.search(r'\.name = "([^"]*)"', bloco).group(1)
    time = list(zip([sp[s] for s in re.findall(r"\.species = (SPECIES_\w+)", bloco)],
                    [int(x) for x in re.findall(r"\.level = (\d+)", bloco)]))
    txt = dict(re.findall(r'\.type = (TRMSG_\w+),\s*\n\s*\.text = "((?:[^"\\]|\\.)*)"', bloco))
    return nome, time, txt


def paginas(t):
    """Paginas de uma fala do Trainers.c (\\r e \\f abrem pagina nova; o \\r ou \\n do fim nao)."""
    t = re.sub(r"(\\\\[rnf])+$", "", t)
    return 1 + t.count("\\\\r") + t.count("\\\\f")


def gba_tabela():
    j = json.load(open(os.path.join(REPO, "src/data/wild_encounters.json")))
    for g in j["wild_encounter_groups"]:
        for e in g["encounters"]:
            if e.get("map") == "MAP_PALM_ROUTE12":
                return e


def tabela_rom(rom):
    import ndspy.rom, ndspy.narc
    r = ndspy.rom.NintendoDSRom.fromFile(rom)
    return ndspy.narc.NARC(r.getFileByName("a/0/3/7")).files[ENCDATA]


def confere_tabela(b):
    """Decodifica a EncounterData (include/encounter.h) e compara com a tabela do GBA."""
    sp = especies()
    e = gba_tabela()
    rates = tuple(b[:6])
    land = e["land_mons"]["mons"]; water = e["water_mons"]["mons"]; fish = e["fishing_mons"]["mons"]
    lv = list(b[8:20])
    manha = list(struct.unpack_from("<12H", b, 20)); dia = list(struct.unpack_from("<12H", b, 44))
    noite = list(struct.unpack_from("<12H", b, 68))
    o = 92 + 8                                     # depois dos sons de Hoenn e Sinnoh
    slot = lambda k: struct.unpack_from("<BBH", b, o + 4 * k)
    surf = [slot(k) for k in range(5)]
    old = [slot(7 + k) for k in range(5)]; good = [slot(12 + k) for k in range(5)]; sup = [slot(17 + k) for k in range(5)]
    esp = [sp[m["species"]] for m in land]
    falhas = []
    if rates != (e["land_mons"]["encounter_rate"], e["water_mons"]["encounter_rate"], 0,
                 e["fishing_mons"]["encounter_rate"], e["fishing_mons"]["encounter_rate"], e["fishing_mons"]["encounter_rate"]):
        falhas.append(f"taxas {rates}")
    if lv != [(m["min_level"] + m["max_level"] + 1) // 2 for m in land]:
        falhas.append(f"niveis {lv}")
    if not (manha == dia == noite == esp):
        falhas.append("especies de terra")
    if surf != [(m["min_level"], m["max_level"], sp[m["species"]]) for m in water]:
        falhas.append(f"surf {surf}")
    for nome, got, idx in (("velha", old, OLD_MAP), ("boa", good, GOOD_MAP), ("super", sup, SUPER_MAP)):
        if got != [(fish[i]["min_level"], fish[i]["max_level"], sp[fish[i]["species"]]) for i in idx]:
            falhas.append(f"vara {nome} {got}")
    return falhas, set(esp), min(m["min_level"] for m in land), max(m["max_level"] for m in land)


def arquivos(s, rom):
    # placa no banco 334
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "msg_dump.py"), HG, rom, tmp],
                       check=True, capture_output=True)
        b334 = open(os.path.join(tmp, "334.txt"), encoding="utf-8", newline="").read().split("\r\n")
    s.confere("texto_da_placa_banco_334", len(b334) > 6 and b334[6] == "Route 12 - River Bend\\nEast: Route 5",
              repr(b334[6] if len(b334) > 6 else None))
    # times e falas dos treinadores (fala do GBA)
    esperado = {409: ("Artur", "Shh! The Basculin gather"), 454: ("Bia", "I came for a quiet picnic"),
                417: ("Nico", "Hear that? The Tympole are singing.")}
    for slot, (nome, ini) in esperado.items():
        n, time, txt = slot_0100(slot)
        s.confere(f"treinador_{slot}_no_0100", n == nome and txt.get("TRMSG_INTRO", "").startswith(ini) and len(time) >= 2
                  and all(k in txt for k in ("TRMSG_INTRO", "TRMSG_LOSE", "TRMSG_AFTER")), f"{n} {time}")
    # itens das bolas no hg-engine montado
    s0141 = open(os.path.join(HG, "data/scr_seq/scr_seq_0141.s")).read()
    for nome, _, _, _, scr, item in ITENS:
        m = re.search(rf"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, (\d+)", s0141)
        s.confere(f"bola_{nome}_scr_seq_0141_{scr}", m and int(m.group(1)) == item, m.group(1) if m else None)
    b = tabela_rom(rom)
    falhas, esp, lmin, lmax = confere_tabela(b)
    s.confere("tabela_92_igual_ao_gba", not falhas, f"{falhas or ''}")
    return b, esp, lmin, lmax


def treinador(s, nome, slot, pos, ini, passos, lado):
    d = s.d
    _, time, txt = slot_0100(slot)
    flag = TRAINER_FLAG_BASE + slot
    s.ir_gba("Route12", *ini)
    antes = s.fl(flag)
    for p in passos:
        s.passo(p)
    for _ in range(60):                              # o treinador ve, anda e fala
        if d.box_visible() or not d.top_is_field():
            break
        d.wait(10)
    n = s.falas(f"{nome}_abertura")
    s.confere(f"{nome}_antes_abertura", antes is False and n == paginas(txt["TRMSG_INTRO"]),
              f"flag={antes} paginas={n}/{paginas(txt['TRMSG_INTRO'])} em {s.rel('Route12')}")
    pares = set(time)
    def alvo(r):
        for sp, lv in pares:
            i = r.find(struct.pack("<H", sp))
            while i >= 0:
                if i + 0x70 < len(r) and r[i + 0x34] == lv:
                    hp, mx = struct.unpack_from("<iI", r, i + 0x4C)
                    mv = struct.unpack_from("<4H", r, i + 0x0C)
                    if 0 < mx < 1000 and 0 <= hp <= mx and all(m < 1000 for m in mv) and mv[0]:
                        yield i, (sp, lv)
                i = r.find(struct.pack("<H", sp), i + 1)
    s.foto(f"{nome}_luta")
    houve, achados = s.luta(alvo)
    advance(d, 4); d.wait(60)
    s.confere(f"{nome}_luta_slot_{slot}", houve and achados == pares, f"time={sorted(pares)} achados={sorted(achados)}")
    depois = s.fl(flag)
    w = s.rel("Route12")
    d.press(lado, 4, 20); d.press("A", 4, 40)
    for _ in range(20):
        if d.box_visible():
            break
        d.wait(10)
    s.foto(f"{nome}_depois")
    n = s.falas(f"{nome}_depois")
    s.confere(f"{nome}_depois", depois is True and n == paginas(txt["TRMSG_AFTER"]) and d.top_is_field(),
              f"flag={depois} paginas={n}/{paginas(txt['TRMSG_AFTER'])} em {w}")


def itens(s):
    for nome, (x, y), lado, nova, _, _ in ITENS:
        s.ir_gba("Route12", x, y)
        antes = s.flag(nova)
        caixa, _ = caixa_depois(s, lado)
        s.foto(f"item_{nome}")
        s.falas(f"item_{nome}")
        velhas = [s.flag(f) for f in VELHAS]
        s.confere(f"item_{nome}", caixa and antes is False and s.flag(nova) is True and velhas == [False, False],
                  f"{nova}: {antes}->{s.flag(nova)}; Route 10 {velhas}")


def placa(s):
    s.ir_gba("Route12", 37, 14)
    w = s.d.where()
    caixa, placa_ = caixa_depois(s, "UP")
    s.d.wait(90)                                     # o texto termina de escrever (so para a captura)
    s.foto("placa_leste")
    advance(s.d, 6)
    s.confere("placa_leste_janela_de_placa", placa_ and not caixa and w is not None and w[0] == ROUTE5,
              f"placa={placa_} caixa_de_fala={caixa}")


def selvagens(s, tabela, esp, lmin, lmax):
    d = s.d
    s.ir_gba("Route12", 29, 9)
    w = d.where()
    r = ram(d)
    na_ram = r.find(tabela)
    s.confere("tabela_92_na_ram", w is not None and w[0] == ROUTE12 and na_ram >= 0, f"offset={na_ram:#x}" if na_ram >= 0 else "")
    def alvo(r):
        for sp in esp:
            i = r.find(struct.pack("<H", sp))
            while i >= 0:
                if i + 0x70 < len(r) and lmin <= r[i + 0x34] <= lmax:
                    hp, mx = struct.unpack_from("<iI", r, i + 0x4C)
                    mv = struct.unpack_from("<4H", r, i + 0x0C)
                    if 0 < mx < 1000 and 0 <= hp <= mx and all(m < 1000 for m in mv) and mv[0]:
                        yield i, (sp, r[i + 0x34])
                i = r.find(struct.pack("<H", sp), i + 1)
    houve = False
    for k in range(160):
        walk(d, ["RIGHT" if k % 2 == 0 else "LEFT"]); d.wait(6)
        if not d.top_is_field():
            houve = True
            break
    d.wait(120)
    s.foto("selvagem_mato")
    achado = set()
    if houve:
        _, achado = s.luta(alvo)
        advance(d, 6); d.wait(60)
    s.confere("selvagem_mato_alto", houve and len(achado) >= 1, f"{sorted(achado)} (GBA: Nv {lmin}-{lmax})")


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    s = Teste(v, pasta, rom)
    tabela, esp, lmin, lmax = arquivos(s, rom)
    for t in TREINADORES:
        treinador(s, *t)
    itens(s)
    placa(s)
    selvagens(s, tabela, esp, lmin, lmax)
    print("RESULTADO Route 12 (eventos):", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3]) else 1)
