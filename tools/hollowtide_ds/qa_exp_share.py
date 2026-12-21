#!/usr/bin/env python3
"""QA do Exp. Share coletivo (patch 0080-exp-share-coletivo, regra do diretor de 20/12/2026).

Mede a experiencia da equipe antes e depois de cada batalha (lida da RAM: a equipe do save, decifrada como no jogo)
e compara com a conta independente da regra:
  R = formula do hg-engine (EXPERIENCE_FORMULA_GEN 5+, com raiz inteira) para o nivel de quem recebe;
  participante: floor(R / participantes de pe), minimo 1; reserva apta: floor(isso * 50 / 100), minimo 1;
  ovo, desmaiado e nivel 100: nada; depois o x1,5 de batalha de treinador (floor).
Os KOs (especie, nivel, batalha de treinador) sao lidos por um gancho na tarefa de experiencia do jogo
(Task_DistributeExp, overlay 12), que tambem confere a mascara de quem recebe.

Modos:
  qa_exp_share.py ROM ESTADO_QUARTO PASTA            casos da prova (build conteudo + provas/exp_share): equipe de 1,
                                                    equipe de 6, troca no meio da luta, desmaiado, treinador (Kai),
                                                    SAVE/CONTINUE (emulador fechado e reaberto)
  qa_exp_share.py ROM ESTADO_QUARTO PASTA --jogo     do comeco com a equipe de verdade (ROM de conteudo puro): inicial,
                                                    Route 1, captura de um selvagem (experiencia de captura) e
                                                    batalhas com o capturado na reserva
Imprime a tabela de XP e "RESULTADO exp_share: ok".
"""
import collections, json, math, os, re, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from ds_driver import DS
from qa_cap1 import pergunta, responde_pergunta

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
PCT = 50                                     # HT_EXP_SHARE_RESERVA_PCT (include/config.h, patch 0080)
TASK_EXP = 0x02245898                        # Task_DistributeExp (rom.ld do hg-engine), chamada a cada quadro
RAM0, RAM1 = 0x02000000, 0x02400000
DSV_DIR = os.path.expanduser("~/.config/desmume")

# ---------------------------------------------------------------- equipe na RAM (formato do Pokemon de Gen 4)
ORDERS = ["ABCD", "ABDC", "ACBD", "ACDB", "ADBC", "ADCB", "BACD", "BADC", "BCAD", "BCDA", "BDAC", "BDCA",
          "CABD", "CADB", "CBAD", "CBDA", "CDAB", "CDBA", "DABC", "DACB", "DBAC", "DBCA", "DCAB", "DCBA"]


def prng_xor(data, seed):
    out = bytearray(data)
    x = seed
    for i in range(0, len(out), 2):
        x = (x * 0x41C64E6D + 0x6073) & 0xFFFFFFFF
        k = x >> 16
        v = struct.unpack_from("<H", out, i)[0] ^ k
        struct.pack_into("<H", out, i, v)
    return bytes(out)


def decode_mon(raw):
    """236 bytes do PartyPokemon -> dict (ou None se o checksum nao bate)."""
    pid, flags, chk = struct.unpack_from("<IHH", raw, 0)
    blocks = prng_xor(raw[8:136], chk)
    if sum(struct.unpack("<64H", blocks)) & 0xFFFF != chk:
        return None
    order = ORDERS[((pid & 0x3E000) >> 13) % 24]
    blk = {c: blocks[i * 32:(i + 1) * 32] for i, c in enumerate(order)}
    a, b = blk["A"], blk["B"]
    species, item = struct.unpack_from("<HH", a, 0)
    exp = struct.unpack_from("<I", a, 8)[0]
    moves = struct.unpack_from("<4H", b, 0)
    ivs = struct.unpack_from("<I", b, 0x10)[0]
    party = prng_xor(raw[136:236], pid)
    level = party[4]
    hp, maxhp = struct.unpack_from("<HH", party, 6)
    return {"pid": pid, "species": species, "item": item, "exp": exp, "moves": moves, "egg": bool(ivs >> 30 & 1),
            "level": level, "hp": hp, "maxhp": maxhp}


def find_party(d):
    """Endereco do struct Party do save ({6, count, 6 x PartyPokemon}): o primeiro com checksum valido."""
    ram = bytes(d.emu.memory.unsigned[RAM0:RAM1])
    for m in re.finditer(re.escape(struct.pack("<I", 6)), ram):
        i = m.start()
        if i % 4:
            continue
        cnt = struct.unpack_from("<i", ram, i + 4)[0]
        if not 1 <= cnt <= 6:
            continue
        mons = [decode_mon(ram[i + 8 + k * 236:i + 8 + (k + 1) * 236]) for k in range(cnt)]
        if all(mons) and all(0 < x["species"] < 1500 and 1 <= x["level"] <= 100 for x in mons):
            return RAM0 + i
    return None


def read_party(d, addr=None):
    addr = addr or find_party(d)
    assert addr, "equipe nao achada na RAM"
    raw = bytes(d.emu.memory.unsigned[addr:addr + 8 + 6 * 236])
    cnt = struct.unpack_from("<i", raw, 4)[0]
    return [decode_mon(raw[8 + k * 236:8 + (k + 1) * 236]) for k in range(cnt)]


def set_hp(d, slot, hp, addr=None):
    """Muda o HP atual de um Pokemon da equipe na RAM (parte de batalha, cifrada com o PID)."""
    addr = addr or find_party(d)
    base = addr + 8 + slot * 236
    raw = bytes(d.emu.memory.unsigned[base:base + 236])
    pid = struct.unpack_from("<I", raw, 0)[0]
    party = bytearray(prng_xor(raw[136:236], pid))
    struct.pack_into("<H", party, 6, hp)
    enc = prng_xor(bytes(party), pid)
    for i in range(0, 100, 2):
        d.emu.memory.write_short(base + 136 + i, struct.unpack_from("<H", enc, i)[0])


# ---------------------------------------------------------------- dados para a conta independente
class Dados:
    def __init__(self, rom):
        import ndspy.rom, ndspy.narc
        hg = os.environ.get("HG_ENGINE", "/home/user/blurosie/hg-engine")
        sp = {}
        for line in open(os.path.join(hg, "include/constants/species.h")):
            m = re.match(r"#define\s+(SPECIES_\w+)\s+(\d+)\b", line)
            if m:
                sp[m.group(1)] = int(m.group(2))
        self.species_id = sp
        self.base_exp = {}
        for line in open(os.path.join(hg, "data/BaseExperienceTable.c")):
            m = re.match(r"\s*\[(SPECIES_\w+)\s*\]\s*=\s*(\d+)", line)
            if m and m.group(1) in sp:
                self.base_exp[sp[m.group(1)]] = int(m.group(2))
        r = ndspy.rom.NintendoDSRom.fromFile(rom)
        self.personal = ndspy.narc.NARC(r.getFileByName("a/0/0/2")).files

    def growth(self, species):
        return self.personal[species][0x13]


def exp_for_level(g, n):
    if n <= 1:
        return 0
    if g == 0:
        return n ** 3
    if g == 1:                                   # erratic
        if n <= 50:
            return n ** 3 * (100 - n) // 50
        if n <= 68:
            return n ** 3 * (150 - n) // 100
        if n <= 98:
            return n ** 3 * ((1911 - 10 * n) // 3) // 500
        return n ** 3 * (160 - n) // 100
    if g == 2:                                   # fluctuating
        if n <= 15:
            return n ** 3 * ((n + 1) // 3 + 24) // 50
        if n <= 36:
            return n ** 3 * (n + 14) // 50
        return n ** 3 * (n // 2 + 32) // 50
    if g == 3:
        return 6 * n ** 3 // 5 - 15 * n ** 2 + 100 * n - 140
    if g == 4:
        return 4 * n ** 3 // 5
    return 5 * n ** 3 // 4


def level_for_exp(g, exp):
    n = 1
    while n < 100 and exp >= exp_for_level(g, n + 1):
        n += 1
    return n


def formula(base, L, Lp):
    """Task_DistributeExp_Extend (EXPERIENCE_FORMULA_GEN 5+), em u32 e com a raiz inteira do hardware."""
    M = 0xFFFFFFFF
    t = (base * L) // 5
    top = ((2 * L + 10) ** 2 * math.isqrt(2 * L + 10)) & M
    bottom = ((L + Lp + 10) ** 2 * math.isqrt(L + Lp + 10)) & M
    res = (top * t) & M
    if res // top != t:
        t = res + 1
        return (t // bottom) + (M // bottom) + 1
    return (t * top) // bottom


def esperado(dados, antes, kos, part_por_ko):
    """Experiencia final de cada Pokemon pela regra; kos = [(especie, nivel, treinador)], part_por_ko = [set de slots]."""
    mons = [dict(m) for m in antes]
    detalhes = []
    for (spc, L, trainer), part in zip(kos, part_por_ko):
        base = dados.base_exp[spc]
        k = sum(1 for s in part if mons[s]["hp"] > 0)
        linha = []
        for s, m in enumerate(mons):
            g = dados.growth(m["species"])
            if m["egg"] or m["hp"] == 0 or m["level"] >= 100:
                linha.append(0); continue
            share = max(1, formula(base, L, m["level"]) // max(k, 1))
            if s not in part:
                share = max(1, share * PCT // 100)
            if trainer:
                share = share * 150 // 100
            m["exp"] += share
            m["level"] = level_for_exp(g, m["exp"])
            linha.append(share)
        detalhes.append(linha)
    return mons, detalhes


# ---------------------------------------------------------------- emulador
class Teste:
    def __init__(self, rom, pasta):
        self.rom, self.pasta = rom, pasta
        self.d = None
        self.kos = []

    def abrir(self):
        self.d = DS(self.rom)
        self.kos = []
        mem = self.d.emu.memory
        u32 = lambda a: mem.unsigned.read_long(a)

        def on_task(addr, size):
            w = mem.register_arm9.r1
            if not (RAM0 <= w < RAM1):
                return
            if u32(w + 0x28) != 0 or u32(w + 0x48) != 0:
                return
            sp = u32(w + 4)
            fc = u32(sp + 0x74)
            bm = sp + 0x2D40 + fc * 0xC0
            spc = mem.unsigned.read_short(bm)
            lvl = mem.unsigned[bm + 0x34]
            trainer = u32(u32(w) + 0x2C) & 1
            mask = u32(sp + 0xA4 + ((fc >> 1) & 1) * 4)
            key = (sp, fc, spc, lvl, len(self.kos))
            if self.kos and self.kos[-1]["_k"][:4] == key[:4] and self.kos[-1]["_frame"] >= self.frame - 2:
                self.kos[-1]["_frame"] = self.frame
                return
            self.kos.append({"_k": key, "_frame": self.frame, "especie": spc, "nivel": lvl, "treinador": trainer,
                             "mascara": mask})
        self.frame = 0
        mem.register_exec(TASK_EXP, on_task)
        orig_wait = self.d.wait

        def wait(n):
            for _ in range(n):
                self.d.emu.cycle(with_joystick=False)
                self.frame += 1
        self.d.wait = wait
        return self.d

    def pc(self, modo=None, especie=None, nivel=None, treinador=None):
        """Aperta A no PC do quarto e, durante a espera de 20 quadros, troca na RAM o modo e a batalha."""
        d = self.d
        d.press("A", 4, 2)
        if modo is None:
            return
        # o script do PC so entra na RAM depois do A: procura o setvar do modo com o wild_battle e o trainer_battle
        # da prova logo depois. Os comandos ficam em enderecos impares (ha parametros de 1 byte): grava byte a byte
        # (write_short num endereco impar escreve no par de baixo e corrompe o script)
        pv = struct.pack("<3H", 41, 0x8004, 3333)
        pw = struct.pack("<3H", 589, 1111, 77)
        pt = struct.pack("<2H", 213, 2222)
        achou = None
        for _ in range(16):
            ram = bytes(d.emu.memory.unsigned[RAM0:RAM1])
            for m in re.finditer(re.escape(pv), ram):
                i = m.start()
                j, k = ram.find(pw, i, i + 400), ram.find(pt, i, i + 400)
                if j >= 0 and k >= 0:
                    achou = (i, j, k)
                    break
            if achou:
                break
            d.wait(1)
        assert achou, "script da prova exp_share nao achado na RAM"
        i, j, k = achou
        w16 = lambda a, v: (d.emu.memory.write_byte(RAM0 + a, v & 0xFF), d.emu.memory.write_byte(RAM0 + a + 1, v >> 8))
        w16(i + 4, modo)
        if especie is not None:
            w16(j + 2, especie)
            w16(j + 4, nivel)
        if treinador is not None:
            w16(k + 2, treinador)

    def em_batalha(self, n=600):
        for _ in range(n // 10):
            self.d.wait(10)
            if not self.d.top_is_field():
                return True
        return False

    def menu(self):
        """Menu de comandos da batalha: FIGHT vermelho nos dois lados e BAG laranja (conferido em 20/12)."""
        im = self.d.emu.screenshot()
        return all(im.getpixel(p)[:3] == (232, 56, 56) for p in [(60, 250), (200, 250)]) \
            and im.getpixel((40, 365))[:3] == (168, 120, 48)

    def lutar(self, trocar_para=None, kos=1, max_turnos=30, max_parado=1500):
        """Golpe 1 em todo turno (toque em FIGHT e no 1o golpe); com trocar_para, no 1o turno troca para esse slot.
        Nas perguntas de dois botoes (troca do treinador, golpe novo), recusa (qa_cap1.responde_pergunta). Espera o menu de comandos e, se ele demora, avanca as
        falas: com B ate o ultimo KO (o A escolheria "Switch Pokemon" na pergunta) e com A depois dele (o B cancelaria
        a evolucao depois da luta); para assim que o campo volta (A no campo falaria de novo com o PC)."""
        d = self.d
        for t in range(max_turnos):
            parado = 0
            while True:
                if d.top_is_field():
                    return True
                if self.menu():
                    break
                if pergunta(d):                       # troca do treinador / golpe novo com 4 golpes: recusa
                    responde_pergunta(d)
                    continue
                d.wait(10)
                parado += 1
                if parado % 4 == 0 and not (t == 0 and trocar_para is not None):
                    d.press("A" if len(self.kos) >= kos else "B", 4, 20)
                if parado > max_parado:
                    return False
            if t == 0 and trocar_para is not None:
                self.trocar(trocar_para)
            else:
                d.touch(128, 90, 6, 60); d.touch(64, 48, 6, 60)
        return d.top_is_field()

    def trocar(self, slot):
        """Menu de batalha -> POKEMON -> slot -> SHIFT (posicoes conferidas nas capturas de 20/12)."""
        d = self.d
        d.touch(216, 170, 6, 90)                              # POKEMON (canto de baixo a direita)
        d.shot(f"{self.pasta}/troca_1_equipe.png")
        xy = [(64, 25), (190, 25), (64, 72), (190, 72), (64, 120), (190, 120)][slot]
        d.touch(*xy, 6, 90)
        d.shot(f"{self.pasta}/troca_2_shift.png")
        d.touch(128, 105, 6, 90)                              # SHIFT


# ---------------------------------------------------------------- casos
NOMES = {248: "Tyranitar", 445: "Garchomp", 10: "Caterpie", 11: "Metapod", 175: "Togepi", 25: "Pikachu",
         129: "Magikarp", 130: "Gyarados", 113: "Chansey"}
CHANSEY, KAI = 113, 485


def nome(spc, dados=None):
    if spc in NOMES:
        return NOMES[spc]
    if dados:
        for k, v in dados.species_id.items():
            if v == spc:
                return k[8:].title()
    return str(spc)


def papel(m, s, part):
    if m["egg"]:
        return "ovo"
    if m["hp"] == 0:
        return "desmaiado"
    if m["level"] >= 100:
        return "nivel 100"
    return "participante" if s in part else "reserva"


def conferir(nome_caso, dados, antes, depois, kos, part_por_ko, linhas):
    """Compara a XP medida com a esperada; confere a mascara de quem recebe em cada KO. Devolve True se bate."""
    ok = len(kos) > 0 and len(antes) == len(depois)
    exp_final, det = esperado(dados, antes, [(k["especie"], k["nivel"], k["treinador"]) for k in kos], part_por_ko)
    for n, (k, part) in enumerate(zip(kos, part_por_ko)):
        aptos = {s for s, m in enumerate(antes) if not m["egg"] and m["hp"] > 0}
        mascara = {s for s in range(6) if k["mascara"] >> s & 1}
        if mascara != (part | aptos):
            ok = False
            print(f"  [{nome_caso}] KO {n + 1}: mascara {sorted(mascara)} != esperada {sorted(part | aptos)}")
    kos_txt = ", ".join(f"{nome(k['especie'], dados)} Lv{k['nivel']}{' (treinador)' if k['treinador'] else ''}" for k in kos)
    linhas.append(f"\n### {nome_caso}: {kos_txt}")
    linhas.append("| slot | Pokemon | papel | Lv antes -> depois | XP antes | XP depois | ganho | esperado | confere |")
    linhas.append("|---|---|---|---|---|---|---|---|---|")
    for s, (a, b, e) in enumerate(zip(antes, depois, exp_final)):
        bate = b["exp"] == e["exp"] and (a["egg"] or b["level"] == e["level"])
        ok &= bate
        evo = f" ({nome(b['species'], dados)})" if b["species"] != a["species"] else ""
        linhas.append(f"| {s} | {nome(a['species'], dados)}{evo} | {papel(a, s, part_por_ko[0] if part_por_ko else set())} | "
                      f"{a['level']} -> {b['level']} | {a['exp']} | {b['exp']} | {b['exp'] - a['exp']} | "
                      f"{e['exp'] - a['exp']} | {'sim' if bate else 'NAO'} |")
    return ok


def batalha(t, estado, nome_caso, dados, linhas, modo, especie=None, nivel=None, treinador=None, trocar_para=None,
            participantes=frozenset({0}), preparar=None, extra=None):
    d = t.d
    d.load(estado); d.wait(10)
    if preparar:
        preparar(d)
    antes = read_party(d)
    t.kos = []
    t.pc(modo=modo, especie=especie, nivel=nivel, treinador=treinador)
    if not t.em_batalha():
        print(f"  [{nome_caso}] a batalha nao comecou"); return False
    fim = t.lutar(trocar_para=trocar_para, kos=2 if modo == 2 else 1)
    d.wait(60); d.shot(f"{t.pasta}/{nome_caso.split(':')[0].replace(' ', '_')}_fim.png")
    depois = read_party(d)
    ok = fim and conferir(nome_caso, dados, antes, depois, t.kos, [set(participantes)] * len(t.kos), linhas)
    if extra:
        ok &= extra(antes, depois, linhas)
    print(f"caso {nome_caso}: {'ok' if ok else 'FALHOU'} (KOs {len(t.kos)})")
    return ok


def evolucao_e_golpe(antes, depois, linhas):
    """Caterpie (slot 2): passa do 9 (Bug Bite) no meio da distribuicao e evolui para Metapod depois da luta."""
    cat_a, cat_b = antes[2], depois[2]
    ok = cat_a["species"] == 10 and cat_b["species"] == 11 and 450 in cat_b["moves"]
    linhas.append(f"- Caterpie: Lv{cat_a['level']} -> Lv{cat_b['level']}, especie {cat_a['species']} -> {cat_b['species']} "
                  f"(Metapod = 11), golpes {cat_b['moves']} (Bug Bite = 450): {'ok' if ok else 'FALHOU'}")
    return ok


def montar(rom, base, pasta):
    """Do quarto (estado de ds_intro.py): PC 1x = equipe de 1 (S1); PC de novo = equipe de 6 (S2)."""
    t = Teste(rom, pasta)
    d = t.abrir()
    d.load(base); d.wait(30)
    d.press("UP", 16, 24); d.press("UP", 4, 20)            # diante do PC, olhando para ele
    assert find_party(d) is None, "estado base ja tem equipe (ds_intro caiu no CONTINUE de um save velho desta ROM?)"
    t.pc(); d.wait(200)
    assert len(read_party(d)) == 1, "o 1o uso do PC devia dar so o Tyranitar"
    s1 = os.path.join(pasta, "equipe1.dst"); d.save(s1)
    t.pc(modo=0); d.wait(400)
    s2 = os.path.join(pasta, "equipe6.dst"); d.save(s2)
    print("equipe de 6:", [(nome(m["species"]), m["level"], "ovo" if m["egg"] else m["hp"]) for m in read_party(d)])
    return t, s1, s2


def dsv(rom):
    return os.path.join(DSV_DIR, os.path.splitext(os.path.basename(rom))[0] + ".dsv")


def save_continue_fase1(rom, s2, pasta):
    """Processo 1: com a equipe de 6, desce (a cena da mae libera o menu do jogo), volta ao quarto, para um passo
    abaixo do PC (um A perdido na tela de titulo nao fala com ele), salva pelo menu do jogo e fecha o emulador."""
    from qa_save import save_menu
    from qa_cap1 import walk, advance
    t = Teste(rom, pasta); d = t.abrir()
    d.load(s2); d.wait(10)
    walk(d, ["LEFT", "LEFT", "LEFT", "UP", "LEFT", "LEFT"]); d.wait(200)     # escada -> terreo (63)
    advance(d, 45); d.wait(60)
    d.press("LEFT", 16, 24); d.wait(200)                                    # escada -> quarto (64), em (3,4)
    walk(d, ["DOWN", "RIGHT", "RIGHT", "RIGHT", "DOWN"])
    w = d.where()
    save_menu(d, pasta, "sc1")
    print("FASE1", json.dumps({"onde": w, "exp": [m["exp"] for m in read_party(d)]}))
    d.emu.close()


def save_continue_fase2(rom, pasta):
    """Processo 2 (emulador novo, sem savestate): CONTINUE, sobe ate o PC e luta com o Chansey."""
    dados = Dados(rom)
    t = Teste(rom, pasta); d = t.abrir()
    for i in range(200):
        d.wait(60)
        d.press("START" if i % 2 else "A", 4, 30)
        if i > 10 and d.top_is_field():
            break
    d.wait(200)
    for _ in range(3):
        d.press("B", 4, 40)
    d.press("UP", 16, 24); d.press("UP", 16, 24)                           # (6,6) -> (6,5), olhando o PC
    w = d.where()
    d.shot(f"{pasta}/sc2_continue.png")
    antes = read_party(d)
    t.kos = []
    t.pc(modo=1, especie=CHANSEY, nivel=40)
    ok = t.em_batalha() and t.lutar()
    d.wait(60)
    depois = read_party(d)
    linhas = []
    ok = ok and w == (64, 6, 5) and conferir("SAVE/CONTINUE (emulador fechado e reaberto), equipe de 6", dados,
                                             antes, depois, t.kos, [{0}] * len(t.kos), linhas)
    print("FASE2", "ok" if ok else "FALHOU", json.dumps({"onde": w, "exp": [m["exp"] for m in antes]}))
    print("\n".join(linhas))


def save_continue(rom, s2, pasta, linhas):
    p = dsv(rom)
    if os.path.exists(p):
        os.remove(p)                                                       # comeca sem save
    env = dict(os.environ)
    r1 = subprocess.run([sys.executable, __file__, "--sc1", rom, s2, pasta], capture_output=True, text=True, env=env)
    r2 = subprocess.run([sys.executable, __file__, "--sc2", rom, pasta], capture_output=True, text=True, env=env)
    f1 = [l for l in r1.stdout.splitlines() if l.startswith("FASE1")]
    f2 = [l for l in r2.stdout.splitlines() if l.startswith("FASE2")]
    if "\n###" in r2.stdout:
        linhas.extend(r2.stdout[r2.stdout.index("\n###") + 1:].rstrip("\n").splitlines())
    ok = bool(f1 and f2) and f2[-1].split()[1] == "ok"
    if ok:                                     # a XP lida depois do CONTINUE e a do save do processo 1
        salvo = json.loads(f1[-1].split(" ", 1)[1])
        lido = json.loads(f2[-1].split(" ", 2)[2])["exp"]
        ok = salvo["exp"] == lido
        linhas.append(f"- processo 1 salvou em {salvo['onde']} com XP {salvo['exp']}; processo 2 leu {lido} depois do CONTINUE")
    if not ok:
        print((r1.stdout + r1.stderr)[-2000:]); print((r2.stdout + r2.stderr)[-2000:])
    if os.path.exists(p):
        os.remove(p)                           # sem isso o proximo ds_intro.py nesta ROM cai no CONTINUE deste save
    print(f"caso SAVE/CONTINUE: {'ok' if ok else 'FALHOU'}")
    return ok


def main_prova(rom, base, pasta):
    os.makedirs(pasta, exist_ok=True)
    dados = Dados(rom)
    t, s1, s2 = montar(rom, base, pasta)
    linhas, res = [], {}
    res["1"] = batalha(t, s1, "equipe de 1 (selvagem)", dados, linhas, 1, CHANSEY, 40)
    res["6"] = batalha(t, s2, "equipe de 6 (selvagem): ovo, nivel 100, Exp. Share na reserva, evolucao e golpe",
                       dados, linhas, 1, CHANSEY, 40, extra=evolucao_e_golpe)
    res["troca"] = batalha(t, s2, "troca no meio da luta (Tyranitar -> Garchomp com Exp. Share)", dados, linhas,
                           1, CHANSEY, 40, trocar_para=1, participantes={0, 1})
    res["desmaiado"] = batalha(t, s2, "desmaiado na reserva (Magikarp com HP 0)", dados, linhas, 1, CHANSEY, 40,
                               preparar=lambda d: set_hp(d, 5, 0))
    res["treinador"] = batalha(t, s2, "treinador (Kai, 2 KOs, x1,5)", dados, linhas, 2, treinador=KAI)
    t.d.emu.close()
    res["save"] = save_continue(rom, s2, pasta, linhas)
    print("\n".join(linhas))
    return all(res.values())


def ate_route1(t, rom, base, pasta):
    """Do quarto pelo fluxo do jogo (como o qa_cp03d.py): mae, laboratorio, inicial, saida leste, Route 1."""
    from qa_cap1 import walk, goto, face, advance, starter_screen
    from lunia_mundo import CELLS, D
    import qa_cp03d
    d = t.d
    d.load(base); d.wait(30)
    go = lambda goal: goto(d, rom, goal, CELLS, (60, 33, 67), pasta, "c", avoid=qa_cp03d.NPCS)
    walk(d, ["UP", "UP", "LEFT", "LEFT", "LEFT", "UP", "LEFT", "LEFT"]); d.wait(200)
    advance(d, 45); d.wait(60)
    walk(d, ["DOWN"] * 8, stop_map=60); d.wait(200); advance(d, 6)
    go(D(13, 10))
    walk(d, ["UP"] * 4, stop_map=61); d.wait(200)
    walk(d, ["UP"] * 8 + ["RIGHT"] * 2 + ["UP"])
    d.press("A", 4, 60)
    for _ in range(60):
        if starter_screen(d):
            break
        d.press("A", 4, 50)
    for _ in range(6):
        if not starter_screen(d):
            break
        d.wait(300); d.press("A", 4, 120)
        d.touch(128, 110, 8, 150); d.touch(128, 110, 8, 150)
        for _ in range(10):
            d.wait(30)
    for _ in range(40):
        d.wait(30)
    advance(d, 70)
    walk(d, ["LEFT", "LEFT"] + ["DOWN"] * 9, stop_map=60); d.wait(200); advance(d, 4)
    go(D(23, 19)); face(d, "UP"); d.press("A", 4, 60); d.wait(40); advance(d, 8); d.wait(30)   # guia
    go(D(32, 21))
    for _ in range(5):
        d.press("RIGHT", 16, 24)
    d.wait(60)
    return d.where()


def capturar(t, max_bolas=5):
    """Menu de batalha -> BAG -> POKE BALLS -> 1a bola -> USE, ate capturar; avanca com A ate o campo."""
    d = t.d
    for _ in range(max_bolas):
        for _ in range(300):
            if d.top_is_field() or t.menu():
                break
            d.wait(10)
            if len(t.kos):
                d.press("A", 4, 20)
        if d.top_is_field():
            return True
        d.touch(40, 170, 6, 90); d.touch(190, 53, 6, 90); d.touch(64, 30, 6, 90); d.touch(110, 170, 6, 90)
    for _ in range(300):                       # B: recusa o apelido (o A escrevia "AAAA" no teclado do nome)
        if d.top_is_field():
            return True
        d.wait(10)
        d.press("B", 4, 20)
    return d.top_is_field()


def no_mato(t, rom, pasta, alvo):
    """Vai ate o mato alto da Route 1 e anda para os lados ate um selvagem aparecer."""
    from qa_cap1 import goto
    from lunia_mundo import CELLS
    import qa_cp03d
    d = t.d
    goto(d, rom, alvo, CELLS, (60, 33, 67), pasta, "g", fight_ok=False, avoid=qa_cp03d.NPCS)
    for k in range(200):
        d.press("LEFT" if (k // 3) % 2 else "RIGHT", 16, 24)
        if not d.top_is_field():
            return t.em_batalha()
    return False


def main_jogo(rom, base, pasta):
    """ROM de conteudo, do comeco: inicial sozinho; captura no mato da Route 1 (experiencia de captura, uma vez
    so); depois uma luta selvagem com o capturado na reserva."""
    from lunia_mundo import R1
    os.makedirs(pasta, exist_ok=True)
    dados = Dados(rom)
    t = Teste(rom, pasta); d = t.abrir()
    print("Route 1:", ate_route1(t, rom, base, pasta))
    linhas, ok = [], True
    antes = read_party(d)
    t.kos = []
    ok &= no_mato(t, rom, pasta, R1(30, 9)) and capturar(t)
    d.wait(60); depois = read_party(d)
    ok &= len(depois) == 2
    ok &= conferir("captura (equipe de 1: o inicial)", dados, antes, depois[:1], t.kos, [{0}] * len(t.kos), linhas)
    ok &= len(t.kos) == 1                                       # uma distribuicao so na captura
    print("captura:", "ok" if ok else "FALHOU", f"(distribuicoes {len(t.kos)})")
    d.shot(f"{pasta}/captura_fim.png"); d.save(f"{pasta}/capturado.dst")
    # sem cura nem edicao de memoria: se o inicial perder (sorte da luta), tenta de novo do estado depois da captura,
    # esperando outro numero de quadros antes de entrar no mato (outro sorteio), como um jogador que tenta de novo
    ok2 = False
    for tentativa in range(4):
        d.load(f"{pasta}/capturado.dst"); d.wait(30 + 97 * tentativa)
        antes = read_party(d)
        t.kos = []
        venceu = no_mato(t, rom, pasta, R1(30, 9))
        d.shot(f"{pasta}/selvagem_inicio_{tentativa}.png")
        venceu = venceu and t.lutar(max_parado=300)      # inicial desmaiado: o jogo pede outro, desiste
        d.wait(60); d.shot(f"{pasta}/selvagem_fim_{tentativa}.png")
        depois = read_party(d) if venceu else None
        if venceu and depois[0]["hp"] > 0 and len(t.kos) == 1:
            ok2 = conferir(f"selvagem com o capturado na reserva (tentativa {tentativa + 1})", dados, antes, depois,
                           t.kos, [{0}] * len(t.kos), linhas)
            break
    print("selvagem:", "ok" if ok2 else "FALHOU")
    print("\n".join(linhas))
    return ok and ok2


def main(argv):
    if argv[0] == "--sc1":
        return save_continue_fase1(*argv[1:4])
    if argv[0] == "--sc2":
        return save_continue_fase2(*argv[1:3])
    rom, base, pasta = argv[:3]
    if "--jogo" in argv:
        ok = main_jogo(rom, base, pasta)
    else:
        ok = main_prova(rom, base, pasta)
    print("RESULTADO exp_share:", "ok" if ok else "FALHOU")


if __name__ == "__main__":
    main(sys.argv[1:])
