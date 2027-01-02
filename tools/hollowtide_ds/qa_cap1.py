#!/usr/bin/env python3
"""QA do Cap. 1 no DS: do quarto ate a Route 1, com a ROM do conteudo (build.sh sem pastas de prova).

Passos (cada um imprime mapa/posicao e salva uma captura em PASTA):
1. quarto -> escada -> a mae e o Medalhao de Atlas (avanca com B);
2. sai de casa (Dawnmere): sem a cena da Lyra; tenta a saida oeste sem Pokemon -> fala do GBA e um passo de volta;
3. laboratorio: Prof. Alex -> escolha (bola da frente) -> Pokedex, Poke Balls, Potions, missao;
4. volta e sai pelo oeste -> Route 1 (mapa 33);
5. atravessa a Route 1 pelo caminho mais curto, lutando (Kai, Min, selvagens), ate Harvestvale.
Uso: qa_cap1.py ROM ESTADO_BASE PASTA  (ESTADO_BASE de ds_intro.py na mesma ROM)
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from ds_driver import DS


def walk(d, keys, stop_map=None):
    for k in keys:
        d.press(k, 16, 24)
        w = d.where()
        if stop_map is not None and w and w[0] == stop_map:
            break
    return d.where()


def starter_screen(d):
    """Tela das Poke Balls (choose_starter): fundo cinza em cima e no meio."""
    im = d.emu.screenshot()
    return im.getpixel((5, 5))[:3] == (64, 64, 72) and im.getpixel((128, 250))[:3] == (88, 88, 96)


def route_path(rom_path, start, goal, cells, avoid=(), matrix=0):
    """Caminho mais curto a pe entre dois tiles pela colisao dos blocos (matriz 0, celulas dadas)."""
    import collections
    import ndspy.narc, ndspy.rom
    from matrix import Matrix
    from hgss_seams import perms
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    lds = ndspy.narc.NARC(rom.getFileByName("a/0/6/5")).files
    mt = Matrix(ndspy.narc.NARC(rom.getFileByName("a/0/4/1")).files[matrix])
    free = set()
    for bx, by in cells:
        pm = perms(lds[mt.land[by * mt.w + bx]])
        for ty in range(32):
            for tx in range(32):
                v = pm[ty * 32 + tx]
                if not v & 0x8000 and (v & 0xFF) not in range(0x10, 0x1A):
                    free.add((bx * 32 + tx, by * 32 + ty))
    prev = {start: None}; q = collections.deque([start])
    while q:
        c = q.popleft()
        if c == goal:
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + dx, c[1] + dy)
            if n in free and n not in prev and n not in avoid:
                prev[n] = c; q.append(n)
    path, c = [], goal
    while c:
        path.append(c); c = prev[c]
    return path[::-1]


MOVES = [(64, 48), (192, 48), (64, 120), (192, 120)]      # os 4 botoes de golpe na tela de baixo


def pergunta(d):
    """Pergunta de dois botoes da batalha (vermelho em cima, azul embaixo): "Will you switch your Pokemon?",
    "Make it forget another move?" e "Should this Pokemon give up on learning this new move?"."""
    im = d.emu.screenshot()
    return im.getpixel((60, 250))[:3] == (232, 56, 56) and \
        all(im.getpixel(p)[:3] == (40, 144, 200) for p in [(60, 322), (200, 322)])


def responde_pergunta(d):
    """Botao de baixo ("Keep battling" / "Keep old moves"); se logo depois vier outra pergunta, e a de desistir do
    golpe novo: botao de cima ("Give up on ..."). So com B a reserva que sobe de nivel com 4 golpes fica presa no
    vai e volta "Keep old moves" / "Don't give up" (B e o botao de baixo nas duas)."""
    d.touch(128, 140, 6, 30)
    for _ in range(40):                                  # sem apertar nada: um B aqui responderia a 2a pergunta
        d.wait(10)
        if pergunta(d):
            d.touch(128, 68, 6, 60)
            return


def fight(d, max_turns=25, golpe=None):
    """Luta alternando os 4 golpes (um deles pode nao causar dano) ate voltar ao campo. golpe (0 a 3): sempre esse, para o
    Pokemon das provas com Choice Band, que fica preso no primeiro golpe usado (os outros tres so dao aviso)."""
    def b(n, after):
        for _ in range(n):
            if pergunta(d):
                responde_pergunta(d)
                continue
            d.press("B", 4, after)
    for t in range(max_turns):
        b(6, 30)
        if d.top_is_field():
            return True
        if pergunta(d):
            responde_pergunta(d)
            continue
        d.touch(128, 90, 6, 60); d.touch(*MOVES[t % 4 if golpe is None else golpe], 6, 60)
        b(10, 40)
        if d.top_is_field():
            return True
    return False


GYM = 395                                                # MAP_T07GYM0101 (interior do ginasio do Nevard), asm/include/maps.inc
HARVESTVALE = 67                                         # MAP_T21 (Cherrygrove), asm/include/maps.inc


def goto(d, rom, goal, cells, map_id, out, tag, fight_ok=True, max_steps=400, avoid=(), matrix=0, golpe=None):
    """Anda ate goal pelo caminho mais curto (colisao dos blocos), lutando se uma batalha comecar (golpe: ver fight).
    Devolve (batalhas, posicao final)."""
    battles = 0
    w = d.where()
    path = route_path(rom, (w[1], w[2]), goal, cells, avoid, matrix)
    i, steps, last, still = 1, 0, None, 0
    while steps < max_steps:
        steps += 1
        w = d.where()
        if not d.top_is_field():
            if not fight_ok:
                break
            d.shot(f"{out}/{tag}_batalha_{battles}.png"); battles += 1
            fight(d, golpe=golpe); advance(d, 6); continue
        if not w or w[0] not in (map_id if isinstance(map_id, (set, tuple, list)) else {map_id}):
            break
        cur = (w[1], w[2])
        if cur == goal:
            break
        still = still + 1 if cur == last else 0
        last = cur
        if still in (8, 30):
            d.shot(f"{out}/{tag}_parado_{cur[0]}_{cur[1]}.png"); advance(d, 6)
        if still > 40:
            break
        if cur in path:
            i = path.index(cur) + 1
        if i >= len(path):
            break
        nx = path[i]
        key = {(1, 0): "RIGHT", (-1, 0): "LEFT", (0, 1): "DOWN", (0, -1): "UP"}.get((nx[0] - cur[0], nx[1] - cur[1]))
        if key is None:
            path = route_path(rom, cur, goal, cells, avoid, matrix); i = 1; continue
        d.press(key, 16, 24)
    return battles, d.where()


def face(d, key):
    """Vira para um lado sem andar (toque curto)."""
    d.press(key, 3, 20)


HV_CELLS = [(16, 12), (17, 12)]
HV_NPCS = {(538, 403), (566, 396)}                      # recruta e fazendeiro (objetos nao entram na colisao)


def harvestvale(d, rom, out, ok):
    """Harvestvale: chegada, porta do ginasio fechada, recruta, valvula, ginasio aberto, saida norte fechada."""
    d.shot(f"{out}/8_chegada.png"); advance(d, 20)
    ok["hv_chegada"] = d.where()
    # porta do ginasio (558,401) ainda fechada: tenta entrar e deve voltar
    goto(d, rom, (558, 403), HV_CELLS, HARVESTVALE, out, "hv", avoid=HV_NPCS)
    d.press("UP", 16, 24); d.wait(30); d.shot(f"{out}/9_ginasio_fechado.png"); advance(d, 10)
    ok["hv_ginasio_fechado"] = d.where()
    # recruta no quiosque (538,403), virado para a direita: fala de (539,403)
    goto(d, rom, (539, 403), HV_CELLS, HARVESTVALE, out, "hv", avoid=HV_NPCS)
    face(d, "LEFT"); d.press("A", 4, 60); advance(d, 8, "A")
    d.wait(200); d.shot(f"{out}/10_recruta.png")
    if not d.top_is_field():
        fight(d)
    advance(d, 12)
    ok["hv_recruta"] = d.where()
    # valvula (537,396): fala de (538,396) olhando para a esquerda
    goto(d, rom, (538, 396), HV_CELLS, HARVESTVALE, out, "hv", avoid=HV_NPCS)
    face(d, "LEFT"); d.press("A", 4, 60); d.shot(f"{out}/11_valvula.png"); advance(d, 12)
    # saida norte (547,385) fechada ate o Nevard
    goto(d, rom, (547, 387), HV_CELLS, HARVESTVALE, out, "hv", avoid=HV_NPCS)
    d.press("UP", 16, 24); d.press("UP", 16, 24); d.wait(30); d.shot(f"{out}/12_saida_norte.png"); advance(d, 10)
    ok["hv_saida_norte"] = d.where()
    # ginasio aberto
    goto(d, rom, (558, 402), HV_CELLS, HARVESTVALE, out, "hv", avoid=HV_NPCS)
    d.press("UP", 16, 24); d.wait(200); d.shot(f"{out}/13_ginasio.png")
    ok["hv_ginasio"] = d.where()


GYM_MATRIX, GYM_CELLS = 258, [(0, 0), (0, 1)]           # interior do ginasio: matriz propria, 2 blocos
GYM_NPCS = {(10, 26), (10, 16), (10, 38)}                 # Josh, Tommy, Marc (estufa nova de 21/12; ver qa_nevard_ginasio)
ROUTE2 = 34                                               # MAP_R30 (Route 2 de Lunia, ainda sem conteudo), asm/include/maps.inc


def nevard_gym(d, rom, out, ok):
    """Dentro do ginasio: ate o Nevard (os treinadores com visao chamam no caminho), batalha, insignia e TM;
    depois sai e confere a saida norte de Harvestvale liberada."""
    b, w = goto(d, rom, (7, 4), GYM_CELLS, GYM, out, "gym", avoid=GYM_NPCS, matrix=GYM_MATRIX, max_steps=600)
    ok["gym_batalhas_caminho"] = b
    ok["gym_diante_nevard"] = d.where()
    face(d, "UP"); d.press("A", 4, 60)
    for _ in range(12):
        d.press("A", 4, 45)
        if not d.top_is_field():
            break
    d.wait(200); d.shot(f"{out}/14_nevard.png")
    if not d.top_is_field():
        fight(d, 40)
    for i in range(16):
        d.press("B", 4, 45)
        if i in (3, 8, 13):
            d.shot(f"{out}/15_insignia_{i:02d}.png")
    advance(d, 20)
    ok["gym_depois"] = d.where()
    # sai do ginasio e tenta a saida norte
    goto(d, rom, (7, 46), GYM_CELLS, GYM, out, "gym", avoid=GYM_NPCS, matrix=GYM_MATRIX, max_steps=600)
    d.press("DOWN", 16, 24); d.wait(200)
    goto(d, rom, (547, 386), HV_CELLS, HARVESTVALE, out, "hv2", avoid=HV_NPCS)
    for _ in range(4):
        d.press("UP", 16, 24)
    d.wait(200); d.shot(f"{out}/16_route2.png")
    ok["route2"] = d.where()


ROUTE2_MAPS = {34, 35}                                   # MAP_R30, MAP_R31
ROUTE2_CELLS = [(17, 9), (17, 10), (17, 11), (16, 8), (17, 8)]
ROUTE2_NPCS = {(561, 350), (551, 316), (550, 279)}         # Liang, Mei Lan, Qin
GATE, BREEZEPORT = 97, 77                                  # MAP_R31R0101, MAP_T26 (Olivine)


def route2(d, rom, out, ok):
    """Route 2 (Route 30+31) ate a guarita e a passagem para Breezeport."""
    b, w = goto(d, rom, (519, 269), ROUTE2_CELLS, ROUTE2_MAPS, out, "r2", avoid=ROUTE2_NPCS, max_steps=900)
    ok["r2_batalhas"] = b
    ok["r2_fim"] = d.where(); d.shot(f"{out}/17_route2_fim.png")
    d.press("LEFT", 16, 24); d.wait(200)
    ok["guarita"] = d.where()
    d.wait(120); d.save(f"{out}/guarita.dst")             # para testar a passagem sozinha
    for _ in range(24):                                    # um passo por vez, esperando: nada de apertar durante a transicao
        w = d.where()
        if w and w[0] == BREEZEPORT:
            break
        d.press("LEFT", 16, 24); d.wait(60)
    d.wait(200)
    ok["breezeport"] = d.where(); d.shot(f"{out}/18_breezeport.png")
    if ok["breezeport"] and ok["breezeport"][0] == BREEZEPORT:
        d.wait(60); d.save(f"{out}/breezeport.dst")           # ponto de partida do qa_cap2.py


def cross_route1(d, rom, out, n0):
    """Atravessa a Route 1 (mapa 33) para o oeste pelo caminho mais curto; devolve (batalhas, posicao final)."""
    battles = 0
    start = d.where()[1:]
    path = route_path(rom, start, (576, 399), [(18, 12), (19, 12), (20, 12)])
    i, steps, last, still = 1, 0, None, 0
    while i < len(path) and steps < 600:
        steps += 1
        w = d.where()
        if not d.top_is_field():
            d.shot(f"{out}/6_batalha_{n0 + battles}.png"); battles += 1
            fight(d); advance(d, 6); continue
        if w and w[0] != 33:
            return battles, w
        cur = (w[1], w[2])
        still = still + 1 if cur == last else 0
        last = cur
        if still in (8, 30):                             # parado: algo na frente (mensagem, NPC) -> registra e tenta B
            d.shot(f"{out}/6_parado_{cur[0]}_{cur[1]}.png"); advance(d, 6)
        if still > 40:
            break
        if cur in path:
            i = path.index(cur) + 1
            if i >= len(path):
                break
        nx = path[i]
        key = {(1, 0): "RIGHT", (-1, 0): "LEFT", (0, 1): "DOWN", (0, -1): "UP"}.get((nx[0] - cur[0], nx[1] - cur[1]))
        if key is None:
            break
        d.press(key, 16, 24)
    walk(d, ["LEFT"] * 4, stop_map=None); d.wait(200)
    return battles, d.where()


def advance(d, n=40, key="B"):
    for _ in range(n):
        d.press(key, 4, 40)


def ate_route1(d, out, ok):
    """Passos 1-4: do quarto (estado base carregado) ate a Route 1, com o inicial."""
    walk(d, ["UP", "UP", "LEFT", "LEFT", "LEFT", "UP", "LEFT", "LEFT"]); d.wait(200)
    d.shot(f"{out}/1_mae.png"); advance(d, 45); d.wait(60)
    ok["casa"] = d.where()
    walk(d, ["DOWN"] * 8); d.wait(200)
    advance(d, 10)
    ok["dawnmere"] = d.where(); d.shot(f"{out}/2_dawnmere.png")
    # saida oeste sem Pokemon: linha y=398 ate x=676
    w = walk(d, ["DOWN"] + ["LEFT"] * 20, stop_map=33)
    d.wait(60); d.shot(f"{out}/3_saida_sem_pokemon.png")
    advance(d, 8); d.wait(60)
    ok["barrado"] = d.where()
    # laboratorio: porta em (684,393)
    x = d.where()[1]
    walk(d, ["RIGHT"] * (684 - x) + ["UP"] * 6, stop_map=61); d.wait(200)
    ok["lab"] = d.where()
    walk(d, ["UP"] * 8 + ["RIGHT"] * 2 + ["UP"])
    d.press("A", 4, 60)
    for _ in range(60):                                  # falas ate a tela das bolas
        if starter_screen(d):
            break
        d.press("A", 4, 50)
    for _ in range(6):                                   # sequencia conferida: espera, A (mostra a bola da frente),
        if not starter_screen(d):                        # toque na bola da frente (pergunta) e de novo (escolhe)
            break
        d.wait(300); d.press("A", 4, 120)
        d.touch(128, 110, 8, 150); d.touch(128, 110, 8, 150)
        for _ in range(10):
            d.wait(30)
    for _ in range(40):
        d.wait(30)
    advance(d, 60); d.shot(f"{out}/4_lab.png")   # so B: o A fala de novo com o professor
    advance(d, 10)
    ok["inicial"] = d.where()
    walk(d, ["LEFT", "LEFT"] + ["DOWN"] * 9, stop_map=60); d.wait(200)
    walk(d, ["DOWN"] * 4 + ["LEFT"] * 30, stop_map=33); d.wait(200)   # linha y=398 (a vizinha fica em 683,399)
    ok["route1"] = d.where(); d.shot(f"{out}/5_route1.png")
    return ok


def main(rom, base, out):
    os.makedirs(out, exist_ok=True)
    ok = {}
    d = DS(rom)
    d.load(base); d.wait(30)
    ate_route1(d, out, ok)
    # Route 1 a pe ate Harvestvale, lutando o que aparecer (Kai e Min veem o jogador; mato alto tem selvagens).
    # Se perder, o jogo leva para casa (a mae cura): sai de novo e tenta outra vez, como um jogador faria.
    battles, tries = 0, 0
    while tries < 4:
        tries += 1
        w = d.where()
        if w and w[0] == 63:                              # derrota: de volta ao terreo de casa
            advance(d, 70)                               # a fala da mae depois da derrota e longa
            x, y = d.where()[1:]
            walk(d, ["LEFT"] * max(0, x - 3) + ["DOWN"] * 6, stop_map=60); d.wait(200)
            walk(d, ["DOWN"] + ["LEFT"] * 30, stop_map=33); d.wait(200)
        w = d.where()
        if not w or w[0] != 33:
            break
        b, w = cross_route1(d, rom, out, battles)
        battles += b
        if w and w[0] == HARVESTVALE:
            break
    ok["tentativas"] = tries
    ok["batalhas"] = battles
    ok["harvestvale"] = d.where(); d.shot(f"{out}/7_harvestvale.png")
    if ok["harvestvale"] and ok["harvestvale"][0] == HARVESTVALE:
        harvestvale(d, rom, out, ok)
        if ok.get("hv_ginasio", (0,))[0] == GYM:
            nevard_gym(d, rom, out, ok)
            if ok.get("route2", (0,))[0] in ROUTE2_MAPS:
                route2(d, rom, out, ok)
    for k, v in ok.items():
        print(f"{k:10} {v}")
    good = ok["barrado"] and ok["barrado"][0] == 60 and ok["route1"] and ok["route1"][0] == 33 and ok["harvestvale"] and ok["harvestvale"][0] == HARVESTVALE
    hv = good and ok.get("hv_ginasio_fechado", (0,))[0] == HARVESTVALE and ok.get("hv_saida_norte", (0,))[0] == HARVESTVALE \
        and ok.get("hv_ginasio", (0,))[0] == GYM
    gym = ok.get("route2", (0,))[0] == ROUTE2
    r2 = ok.get("breezeport", (0,))[0] == BREEZEPORT
    print("RESULTADO:", "ok" if good else "FALHOU", "| Harvestvale:", "ok" if hv else "FALHOU",
          "| Nevard e saida norte:", "ok" if gym else "FALHOU", "| Route 2 e Breezeport:", "ok" if r2 else "FALHOU")


if __name__ == "__main__":
    main(*sys.argv[1:4])
