#!/usr/bin/env python3
"""Ferralia nova (24/12, planta e amostras aprovadas pelo diretor): desenho proprio, com pecas e predios do HeartGold.

A cidade nao vem mais do map.bin do GBA (PalmFerralia): fica no canto sudeste do desenho global (ORIGEM, celulas 5-7 x
14-15, longe de Harvestvale e da Route 3) e liga a Route 3 e a Route 4 por casas de portao. O gba2grade.py carimba este
desenho no global; o pecas_goldenrod.py desenha a rua, as cercas e as pecas grandes. Coordenadas locais (tile da cidade);
mundo = ORIGEM + local. O eventos_gba.py usa PORTAS, PESSOAS e PLACAS daqui.
Mostrar a planta em letras: ferralia_cidade.py
"""
ORIGEM, TAM = (160, 448), (96, 64)
ANTIGA = (25, 92, 96, 155)                  # x0 z0 x1 z1 (mundo) da Ferralia convertida do GBA, hoje mata
W, H = TAM
g = [["T"] * W for _ in range(H)]
OBJ, PREDIOS, PECAS = [], [], []            # (modelo, x, z) em pontos; (nome, x0, z0, x1, z1, porta, aberta); (peca, medidas)


def R(x0, y0, x1, y1, c):
    for y in range(y0, min(y1, H - 1) + 1):
        for x in range(x0, x1 + 1):
            g[y][x] = c


def predio(nome, modelo, porta, dtile, planta, tampa=None, aberta=True, tile="D"):
    """porta: tile; dtile: do ponto do objeto a porta (medido no HGSS); planta: x0 z0 x1, as colunas da parede do modelo e a
    primeira linha que ele cobre ou esconde (o jogador nao anda atras do predio); tampa: modelo da porta."""
    (c, r), (dx, dz), (x0, z0, x1) = porta, dtile, planta
    ox, oz = c + .5 - dx, r + .5 - dz
    OBJ.append((modelo, ox, oz)); R(x0, z0, x1, r, "B")
    g[r][c] = tile if aberta else "B"
    if tampa:
        OBJ.append((tampa[0], ox + tampa[1], oz + tampa[2]))
    PREDIOS.append((nome, x0, z0, x1, r, porta, aberta))


def objeto(modelo, x, y):                   # placa ou lampiao: um tile bloqueado com o modelo
    OBJ.append((modelo, x + .5, y + .5)); g[y][x] = "S"


R(16, 8, 79, 50, "=")                       # calcada
R(40, 17, 43, 49, "s")                      # avenida: portao da Route 3 -> praca -> ginasio
R(20, 24, 77, 27, "s")                      # rua do leste, ate o portao da Route 4
R(20, 24, 22, 42, "s")                      # rua oeste
R(20, 40, 56, 42, "s")                      # rua das casas -> patio de cargas
VIDRO, PORTA_CASA = 0x0F, 0x5E
predio("ginasio", 0x50, (42, 13), (0, 1.5), (39, 8, 45), (0x10, 0, 1.312))
predio("avaliador de nomes", 0x57, (20, 21), (0, 1.0), (18, 17, 22), tile="u")   # porta sem folha: 0x6E, como em Goldenrod
predio("sede da Ferralia Rail & Steel", 0x56, (28, 21), (0, 3.19), (25, 14, 31), (VIDRO, 0, 2.84), aberta=False)
predio("estacao", 0x58, (54, 21), (-1.0, 2.69), (52, 14, 59), (VIDRO, -1.005, 2.313))
predio("casa 1", 0x51, (26, 37), (-.5, 1.0), (25, 34, 28), (PORTA_CASA, .176, .624))
predio("casa 2", 0x51, (30, 37), (-.5, 1.0), (29, 34, 32), (PORTA_CASA, .176, .624))
predio("Centro Pokemon", 0x28, (35, 37), (0, 1.5), (33, 32, 37), (VIDRO, 0, 1.608))
predio("loja de departamentos", 0x4C, (48, 37), (0, 2.0), (46, 29, 50), (VIDRO, 0, 2.0))
predio("bicicletaria", 0x4B, (49, 48), (0, 1.5), (47, 44, 51), (VIDRO, 0, 1.349))
predio("casa 3", 0x51, (54, 48), (-.5, 1.0), (53, 45, 56), (PORTA_CASA, .176, .624))
predio("floricultura", 0x4D, (20, 48), (-.5, 1.0), (19, 44, 22), (VIDRO, -.503, .578), aberta=False)
predio("salao de jogos", 0x4F, (28, 48), (0, 1.5), (25, 43, 31), (VIDRO, 0, 1.418), aberta=False)
predio("casa 4", 0x51, (35, 48), (-.5, 1.0), (34, 45, 37), (PORTA_CASA, .176, .624), aberta=False)
predio("galpao", 0xA5, (74, 42), (-.5, 2.0), (71, 38, 77), (0xA6, -1.38, 1.75), aberta=False)
for x in (35, 48):                          # fontes da praca
    OBJ.append((0x4E, x + .5, 19.5)); R(x - 1, 18, x + 1, 20, "B"); PECAS.append(("anel", x + .5, 19.5))
for x in (19, 25, 31, 52, 58, 64, 70, 76):  # predios altos do fundo, sem entrada (parede nas linhas 9-11; a 8 fica atras)
    OBJ.append((0x65, x + .5, 11.0)); R(x - 2, 8, x + 2, 11, "B")
OBJ.append((0x65, 54.5, 35.5)); R(52, 29, 56, 36, "B")   # 29-32: atras do predio alto
# trilho elevado da estacao para o leste, por cima da mata; embaixo dele nao se anda: cerca na frente e atras da estacao
R(60, 12, 79, 20, "#"); R(60, 21, 79, 21, "c"); R(80, 15, 95, 22, "#")
PECAS.append(("viaduto", 60, 16, 5))
for x in (24, 32, 51):                      # atras da sede e da estacao (predios altos: o jogador sumia)
    R(x, 12, x, 13, "c")
# casa de portao da Route 4 (gate_b: paredes 78-83 x 23-28, porta a oeste nas linhas 25-26)
OBJ.append((0x24, 81.0, 26.0)); R(78, 22, 83, 28, "B")   # a linha 22 fica atras do telhado: o jogador sumia
g[25][77] = g[26][77] = ">"
# patio de cargas: dois trilhos, o trem parado e caixas
R(80, 33, 95, 37, "=")
R(60, 33, 95, 37, "k"); R(66, 32, 79, 32, "k")         # a linha 32 fica atras do trem
for y in (30, 49):
    R(58, y, 79, y, "c")
for y in [*range(30, 40), *range(43, 50)]:
    g[y][58] = "c"
R(71, 42, 71, 42, "=")                      # (28/12) quina da frente do galpao, sem nada a vista
R(78, 38, 78, 38, "B")                      # atras da ponta do telhado do galpao
PECAS += [("trilho", 60, 96, 34), ("trilho", 60, 78, 45), ("trem", 56.6, 26.8)]
for x, y in ((61, 39), (65, 39), (61, 48), (65, 48), (69, 48)):
    R(x, y, x + 2, y, "k"); PECAS.append(("caixas", x, y))
# parque e casa de portao da Route 3 (gate_a: paredes 39-44, porta norte em (41-42, 56); o portao tem o teto na linha 57)
R(16, 51, 79, 57, "."); R(40, 51, 43, 56, "=")
R(39, 51, 39, 56, "c"); R(44, 51, 44, 56, "c")
# ao lado das paredes, embaixo das copas e do teto
R(38, 58, 45, 63, "#")
R(38, 57, 39, 57, "c"); R(44, 57, 45, 57, "c")  # a cerca vai ate a mata: era grama limpa com parede invisivel
R(40, 57, 43, 57, "B"); R(39, 58, 44, 63, "B"); OBJ.append((0x23, 42.0, 62.5))
g[56][41] = g[56][42] = "n"
R(26, 53, 34, 56, "e"); R(50, 53, 58, 56, "e")
for x0, x1 in ((18, 23), (62, 67), (72, 77)):
    R(x0, 52, x1, 53, "f")
for x in (36, 47, 60, 69):
    R(x, 52, x + 1, 53, "T"); R(x, 55, x + 1, 56, "T")
R(25, 30, 36, 31, "."); R(25, 32, 32, 32, ".")   # canteiros atras das casas e do Centro
for x in (26, 30, 34):
    R(x, 30, x + 1, 31, "T")
R(28, 30, 29, 30, "f"); R(32, 30, 33, 30, "f")
PECAS += [("cruzamento", 40, 24), ("cruzamento", 40, 40), ("arco", 39, 50)]
R(48, 43, 50, 43, "B")                      # ponta do telhado da bicicletaria
# (24/12, testador) chao limpo que a planta retangular fechava: quinas do ginasio, do avaliador e da loja, e a calcada e a
# ponta do trilho em volta do nariz do trem; e a ponta do telhado do avaliador, onde o jogador
# sumia
for x, y in ((39, 8), (45, 8), (39, 13), (45, 13), (18, 17), (22, 17), (46, 37), (50, 37), (61, 33)):
    R(x, y, x, y, "=")
R(60, 33, 60, 37, "="); R(61, 37, 63, 37, "=")
R(20, 16, 20, 16, "B")
# atras das casas 1 e 2, da casa 3, da casa 4 e da loja: menos de 35% do jogador aparecia (medido no emulador)
R(26, 33, 27, 33, "B"); R(30, 33, 32, 33, "B"); R(35, 44, 36, 44, "B"); R(54, 44, 55, 44, "B"); R(46, 28, 50, 28, "B")
# (25/12, diretor, medido pelo testador) o jogador sumia atras do trem e atras do telhado da casa de portao, (78,39) com 26%.
# A cerca de tras desce ate o trem em (68,31), para nao parar em chao livre. O ultimo tile livre e o (67,31), o primeiro em que
# se ve o rosto e o corpo (69% a vista); em (68,31), (69,31) e (70,31), com 56, 50 e 42%, so aparecia o bone
R(68, 31, 68, 31, "c"); R(69, 31, 79, 31, "B"); R(78, 39, 78, 39, "B")
for x, y in ((38, 22), (45, 22), (38, 29), (45, 29), (38, 38), (45, 38), (38, 44), (45, 44), (62, 22), (69, 22), (76, 22),
             (52, 29), (76, 29), (24, 22), (33, 22)):
    objeto(0x5F, x, y)
# placas: script da zona 073_T25 -> (tile, modelo). A da estacao usa o script 027 (texto proprio)
PLACAS = {"cidade": ((46, 51), 0x1D), "ginasio": ((38, 14), 0x21), "sede": ((25, 22), 0x1F), "patio": ((57, 39), 0x1F),
          "Route 4": ((74, 22), 0x20), "estacao": ((57, 22), 0x1F)}
for (x, y), m in PLACAS.values():
    objeto(m, x, y)
PORTAS = {n: p for n, _, _, _, _, p, a in PREDIOS if a}
TRANCADAS = {n: p for n, _, _, _, _, p, a in PREDIOS if not a}
PORTAO_R3, PORTAO_R4 = [(41, 56), (42, 56)], [(77, 25), (77, 26)]
# pessoas: tile e lado (as posicoes das amostras aprovadas); o numero e o do script da zona 073_T25
PESSOAS = {"000": ((38, 48), "baixo"), "001": ((67, 42), "cima"), "002": ((45, 15), "baixo"), "003": ((37, 22), "baixo"),
           "004": ((52, 23), "baixo"), "005": ((28, 39), "baixo"), "006": ((29, 22), "baixo"), "007": ((24, 51), "baixo"),
           "008": ((59, 41), "esquerda"), "009": ((69, 44), "esquerda"), "010": ((63, 41), "cima")}
FLORESTA_R3 = (32, 140, 96, 155)            # mata no nivel do plato da Route 3, em volta da casa de portao (mundo)


def aplicar(grid, alt, owner, report, objetos):
    """Carimba a cidade no desenho global e a casa de portao no fim da Route 3."""
    ox, oy = ORIGEM
    for y in range(H):
        for x in range(W):
            assert grid[oy + y][ox + x] == "T" and owner[oy + y][ox + x] is None, ("lugar ocupado", ox + x, oy + y)
            grid[oy + y][ox + x], alt[oy + y][ox + x], owner[oy + y][ox + x] = g[y][x], "1", "Ferralia"
    n = lambda v: f"{v:g}"
    objetos += [f"{m} {n(ox + x - .5)} {n(oy + z - .5)} 0" for m, x, z in OBJ]
    pecas = [f"area {ox} {oy} {ox + W} {oy + H}"]
    for nome, *a in PECAS:
        a = [a[0] + ox, a[1] + ox, a[2] + oy] if nome == "trilho" else [a[0] + ox, a[1] + oy, *a[2:]]
        pecas.append(" ".join([nome] + [n(v) for v in a]))
    report["Ferralia"] = {"gba": None, "origem": list(ORIGEM), "tam": list(TAM), "desconhecidos": {},
                          "warps": [[ox + x, oy + y, nome] for nome, (x, y) in PORTAS.items()],
                          "construcoes": [{"modelo": nm, "porta_ds": [ox + p[0], oy + p[1]], "warp": a, "nota": "ferralia_cidade.py"}
                                          for nm, _, _, _, _, p, a in PREDIOS]}
    portao_route3(grid, alt, owner, objetos)
    return pecas


PORTAO_R3_FORA = [(66, 155), (67, 155)]     # porta sul (0x6E), no fim da estrada da Route 3 (mundo)


def portao_route3(grid, alt, owner, objetos):
    """gate_a no fim da estrada da Route 3: paredes 64-69 x 148-155, porta sul em 66-67; grama e lampioes dos lados."""
    x0, z0, x1, z1 = FLORESTA_R3
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            if owner[z][x] is None:
                assert grid[z][x] == "T", (x, z, grid[z][x])
                alt[z][x] = "4"
    for z in range(148, 156):
        for x in range(62, 72):
            grid[z][x] = "B" if 64 <= x <= 69 else "."
    for x in range(65, 69):
        grid[155][x] = "="
    for x in (65, 68):
        grid[155][x] = "B"
    for x, z in PORTAO_R3_FORA:
        grid[z][x] = "u"
    for z in (156, 157):
        for x in (62, 63, 64, 69, 70, 71):
            assert alt[z][x] == "4", (x, z)
            grid[z][x] = "."
    for x in (63, 70):
        grid[156][x] = "S"; objetos.append(f"248 {x} 156 0")
    objetos.append("35 66.5 152 0")


if __name__ == "__main__":
    print("    " + "".join(str(i // 10) for i in range(W))); print("    " + "".join(str(i % 10) for i in range(W)))
    for y, l in enumerate(g):
        print("%3d " % y + "".join(l))
