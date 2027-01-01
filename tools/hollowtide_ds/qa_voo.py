#!/usr/bin/env python3
"""Teste do Voar (Fly) para as cidades de Lunia (16/12), na ROM de conteudo + provas/visual + provas/porygon.

1. Dados (todas as cidades com entrada na tabela de spawns do arm9, e a Liga): a entrada gravada na ROM (os dois trios
   mapa, x, z) e um tile abaixo da porta do Centro (em Dawnmere, da casa do jogador), tirada dos warps de
   eventos_gba.py; a celula de chegada tem o header da cidade; o tile e andavel; o mapa do Centro da entrada (volta ao
   desmaiar) e o interior para onde a porta leva. Pillarton e Passway nao tem entrada (headers de rota): so listadas.
2. Voar de verdade (o metodo do voo_para_a_liga do qa_liga): o PC da prova recebe na RAM Fly no Tyranitar, a insignia
   Storm e as flags do menu, e o warp vai para Dawnmere (25,18); o robo abre
   POKEMON -> Fly, escolhe Dawnmere no mapa de voo (o estado so mostra Johto) e o gancho em SPAWN_IDX troca o spawn
   escolhido pelo da cidade testada. Confere mapa e posicao da chegada, com captura.
Uso: qa_voo.py ROM ESTADO_DO_QUARTO PASTA [--todas]  (--todas: voa para as 9 cidades, nao so Dawnmere/Ferralia/Tidemouth)
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
import lunia_mundo as L
import voo as V
import eventos_gba as E
import qa_mapa_voo as Q

HG = os.environ.get("HG", "/home/user/blurosie/hg-engine")
SPAWN_IDX = 0x0203BA5C                    # spawn -> indice da tabela de Voar (qa_liga)
SPAWN_DAWNMERE = 1

# cidade -> (entrada da tabela = spawn, zona de eventos, interior do Centro)
CIDADES = {
    "Dawnmere": (1, "057_T20", "MAP_T20R0201"),
    "Harvestvale": (2, "064_T21", "MAP_T21PC0101"),
    "Brisa": (7, "074_T26", "MAP_T26PC0101"),
    "Ferralia": (6, "073_T25", "MAP_T25PC0101"),
    "Tradepost": (18, "051_T06", "MAP_T06PC0101"),
    "Serenia": (16, "049_T04", "MAP_T04PC0101"),
    "Horizon": (19, "052_T07", "MAP_T07PC0101"),
    "Voltara": (23, "056_T11", "MAP_T11PC0101"),
    "Tidemouth": (21, "054_T09", "MAP_T09PC0101"),
    "Liga": (22, "055_T10", "MAP_T10R0101"),
}
SEM_ENTRADA = {"Pillarton": ("016_R11", "MAP_R11R0101"), "Passway": ("377_R16R0301", "MAP_T05PC0101")}
# voos de verdade, todos partindo de Dawnmere (25,18 do GBA, a partida do voo_para_a_liga), onde o icone de Dawnmere
# (a New Bark do mapa de voo) esta liberado: partindo de outra cidade o estado do QA nao tem o voo de Dawnmere aberto.
# O voo para Dawnmere usa o icone sem troca e tem de chegar na frente da casa (2,10), nao ficar em 25,18.
VOOS = ["Dawnmere", "Ferralia", "Tidemouth"]
PARTIDA = (25, 18)


def porta(nome, zona, pc):
    d = E.ZONAS[zona]
    p = d.get("warps", {}).get(pc)
    if p is None:
        p = next(w[0] for w in d.get("novos_warp", []) if w[1] == pc)
    return p[0] if isinstance(p, list) else p


def chegada(nome):
    """(x, z) de mundo e (x, y) local do Voar: um tile abaixo da porta do Centro."""
    _, zona, pc = CIDADES[nome]
    px, py = porta(nome, zona, pc)
    return L.gba(nome, px, py + 1), (px, py + 1)


def dados(rom_path):
    import ndspy.rom, ndspy.narc
    from matrix import Matrix
    from land_data import Land
    _, mp = V._consts(HG)
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    m = Matrix(ndspy.narc.NARC(rom.getFileByName("a/0/4/1")).files[0])
    lands = ndspy.narc.NARC(rom.getFileByName("a/0/6/5")).files
    tab = V.ler(rom_path)
    hdr = next(e for e in __import__("json").load(open(os.path.join(L.REPO, "hollowtide_ds/patches/content/land.json")))
               if "global" in e)["headers"]
    ok_total = True
    for nome, (sp, zona, pc) in CIDADES.items():
        e = tab[sp - 1]
        (x, z), loc = chegada(nome)
        c = (x // 32, z // 32)
        i = c[1] * m.w + c[0]
        perm = Land(lands[m.land[i]]).perms[(z % 32) * 32 + x % 32]
        ok = (e[4:7] == (hdr[nome], x, z) and e[7:10] == e[4:7] and m.headers[i] == hdr[nome]
              and not perm & 0x8000 and e[1] == mp[pc])
        ok_total &= ok
        print(f"dados {nome:12} entrada {sp:2} gravado {e[4:7]} {e[7:10]} esperado ({hdr[nome]}, {x}, {z}) local {loc} "
              f"celula {c} header {m.headers[i]} perm {perm:#06x} centro {e[1]}={pc} {'ok' if ok else 'FALHOU'}")
    for nome, (zona, pc) in SEM_ENTRADA.items():
        usa = [k + 1 for k, e in enumerate(tab) if e[4] == hdr[nome]]
        print(f"dados {nome:12} header {hdr[nome]} sem entrada de Voar (entradas com o header: {usa or 'nenhuma'}); "
              f"Centro {pc} = mapa {mp[pc]}, entradas com esse Centro: {[k + 1 for k, e in enumerate(tab) if e[1] == mp[pc]]}")
    return ok_total


def voar(v, nome, pasta, antes=b""):                     # antes: comandos de script a mais, antes do warp para a partida
    from qa_visual import PADRAO
    d = v.d
    alvo = CIDADES[nome][0]
    x0, z0 = L.D(*PARTIDA)
    (xe, ze), loc = chegada(nome)
    d.load(v.pc); d.wait(2)
    d.press("A", 4, 4)
    ram = bytes(d.emu.memory.unsigned[0x02000000:0x02400000])
    i = ram.find(PADRAO)
    assert i >= 0, "comando warp da prova nao achado na RAM"
    cod = antes + struct.pack("<16H", 139, 0x8004, 1, 19,          # set_mon_move VAR_SPECIAL_x8004, 1, MOVE_FLY
                      295, 4,                             # give_badge BADGE_STORM
                      30, 106, 30, 283, 30, 285, 30, 286,  # setflag FLAG_GOT_STARTER, _BAG, _SAVE_BUTTON, _OPTIONS_BUTTON
                      176, v.hdr(x0, z0)) + struct.pack("<5H", 0, x0, z0, 1, 97) + struct.pack("<H", 2)
    for k, b in enumerate(cod):
        d.emu.memory.write_byte(0x02000000 + i + k, b)
    for _ in range(40):
        d.wait(15)
        if d.where() and d.where()[1:] == (x0, z0):
            break
    d.wait(200)
    d.touch(43, 76, 8, 200)                    # menu: POKEMON
    d.press("A", 6, 60)                        # o Tyranitar
    d.touch(40, 30, 8, 300)                    # Fly (1o botao do submenu)
    d.emu.screenshot().save(f"{pasta}/{nome}_mapa.png")       # as duas telas: o mapa de voo fica na de baixo
    # Dawnmere no mapa de voo (mapa_voo.json): o cursor abre na casa do jogador e vai ate o bloco da cidade
    dawn = next(c for c in Q.CFG["cidades"] if c["mapa"] == "MAP_T20")
    de = Q.casa(x0, z0)
    para = (min(max(de[0], dawn["x"]), dawn["x"] + dawn["l"] - 1), min(max(de[1], dawn["y"]), dawn["y"] + dawn["a"] - 1))
    for tecla, n in (("RIGHT", para[0] - de[0]), ("LEFT", de[0] - para[0]), ("DOWN", para[1] - de[1]), ("UP", de[1] - para[1])):
        for _ in range(n):
            d.press(tecla, 4, 12)
    d.wait(30)
    d.press("A", 6, 60)                        # escolhe: o jogo pergunta se e para voar
    mem = d.emu.memory
    trocas = []

    def troca(addr, size):
        if mem.register_arm9.r0 == SPAWN_DAWNMERE and alvo != SPAWN_DAWNMERE:
            mem.register_arm9.r0 = alvo
            trocas.append(addr)
    mem.register_exec(SPAWN_IDX, troca)
    d.press("A", 6, 30)                        # Fly
    for _ in range(80):
        d.wait(15)
        w = d.where()
        if w and w[1:] == (xe, ze):
            break
    mem.register_exec(SPAWN_IDX, None)
    d.wait(240)
    w = d.where()
    v.foto(f"{pasta}/{nome}_chegada.png")
    hdr = v.hdr(xe, ze)
    ok = w == (hdr, xe, ze) and (bool(trocas) or alvo == SPAWN_DAWNMERE)
    o = L.ORIGENS[nome]
    rel = (w[0], w[1] - o[0], w[2] - o[1]) if w else None
    print(f"voo para {nome:12} partida ({x0},{z0}) chegada {w} local {rel} esperado ({hdr}, {xe}, {ze}) local {loc} "
          f"trocas {len(trocas)} {'ok' if ok else 'FALHOU'}")
    return ok


def main(rom, estado, pasta, todas=False):
    os.makedirs(pasta, exist_ok=True)
    ok_total = dados(rom)
    from qa_visual import Visita
    v = Visita(rom, estado, pasta)
    for nome in ([k for k in CIDADES if k != "Liga"] if todas else VOOS):
        ok_total &= voar(v, nome, pasta)
    print("RESULTADO voo:", "ok" if ok_total else "FALHOU")
    return ok_total


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3], todas="--todas" in sys.argv) else 1)
