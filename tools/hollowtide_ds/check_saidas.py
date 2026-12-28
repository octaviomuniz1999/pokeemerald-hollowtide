#!/usr/bin/env python3
"""Conferencia das saidas de mapa (23/12, diretor: "essa saida aqui e um erro crasso ... fiquei 5 min tentando achar
como sai da cidade"). Regra: nenhuma saida pode terminar em arvore, agua ou parede sem porta, casa, escada, caverna ou
estrada continuando.

Saidas conferidas no desenho global (lunia_cap1.txt):
  - setas de warp ('<' '>' '^' '_') e portas de casa de portao ('n' 'u'): o tile seguinte na direcao da seta (onde o passo esbarra) tem de ser parte de uma
    construcao com modelo (casa de portao, entrada de caverna...) listada em [objetos], ou a seta tem de ficar numa
    escada (altura 'r' nela ou no tile de tras). Arvore, agua, rocha ou cerca la = FALHA;
  - portas ('D'): tem de haver um modelo de construcao (MODELOS do gba2grade) a ate 4 tiles, senao e porta no vazio.
Uso: check_saidas.py [GRADE]   (sai com 1 se houver falha)
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import gba2grade
import lunia_mundo
import mapa_grade

PASSO = {">": (1, 0), "<": (-1, 0), "^": (0, -1), "_": (0, 1), "u": (0, -1), "n": (0, 1)}
NOME = {">": "leste", "<": "oeste", "^": "norte", "_": "sul", "u": "norte (porta)", "n": "sul (porta)"}
GRADE = os.path.join(os.path.dirname(__file__), "../../hollowtide_ds/data/mapas/lunia_cap1.txt")


def carrega(p):
    L = open(p).read().split("\n")
    W, H = map(int, L[L.index("[tamanho]") + 1].split())
    t0 = L.index("[tiles]") + 1; a0 = L.index("[alturas]") + 1; o0 = L.index("[objetos]") + 1
    T, A = L[t0:t0 + H], L[a0:a0 + H]
    objs = []
    for l in L[o0:]:
        if not l or l.startswith("["):
            break
        m, x, z, y = l.split()[:4]
        objs.append((int(m), float(x) + 0.5, float(z) + 0.5))    # [objetos] guarda indice de tile; ponto = +0,5
    return T, A, objs


def cobre(objs, x, y, folga=0.0):
    """modelo de construcao cujo retangulo (x0..x1, z0..frente) cobre o centro do tile (x, y)"""
    for m, ox, oz in objs:
        M = gba2grade.MODELOS.get(m)
        if not M:
            continue
        z1 = max(M["dtile"][1] + 0.5, -M["z0"])
        if ox + M["x0"] - folga <= x + 0.5 <= ox + M["x1"] + folga and oz + M["z0"] - folga <= y + 0.5 <= oz + z1 + folga:
            return M["nome"]
    return None


def main(p):
    # (25/12) a boca de caverna desenhada no terreno (mapa_grade.BOCA_CAVERNA), que nao e modelo de construcao
    bocas = {(lunia_mundo.ORIGENS[m][0] + a, lunia_mundo.ORIGENS[m][1] + b) for m, l in mapa_grade.BOCA_CAVERNA.items() for a, b in l}
    T, A, objs = carrega(p)
    H, W = len(T), len(T[0])
    falhas, ok = [], []
    for y in range(H):
        for x in range(W):
            ch = T[y][x]
            if ch in PASSO:
                dx, dy = PASSO[ch]
                nx, ny = x + dx, y + dy
                fora = not (0 <= nx < W and 0 <= ny < H)
                nxt = "fim do desenho" if fora else T[ny][nx]
                esc = A[y][x] == "r" or (0 <= y - dy < H and 0 <= x - dx < W and A[y - dy][x - dx] == "r")
                mod = None if fora else cobre(objs, nx, ny + (ch == "n"), 0.25)   # n: o gate_a fica 2 tiles ao sul da porta norte
                # porta coberta: arvore encostada na porta (nas 2 colunas/linhas junto dela, dos lados da estrada)
                lado = [(x - k * dx + px, y - k * dy + py) for k in (0, 1)
                        for px, py in (((0, 1), (0, -1)) if dx else ((1, 0), (-1, 0)))]
                tapa = [q for q in lado if 0 <= q[0] < W and 0 <= q[1] < H and T[q[1]][q[0]] == "T"]
                if mod and nxt in "BD" and tapa:
                    falhas.append(f"seta {NOME[ch]} ({x},{y}): porta de {mod} coberta por arvore em {tapa}")
                elif mod and nxt in "BD":
                    ok.append(f"seta {NOME[ch]} ({x},{y}): {mod}")
                elif ch == "u" and nxt == "#" and (x, y) in bocas:
                    ok.append(f"seta {NOME[ch]} ({x},{y}): boca de caverna do terreno")
                elif esc:
                    ok.append(f"seta {NOME[ch]} ({x},{y}): escada")
                else:
                    falhas.append(f"seta {NOME[ch]} ({x},{y}): termina em '{nxt}' sem porta, casa, escada nem caverna")
            elif ch == "D":
                if not cobre(objs, x, y, 1.0) and not any(cobre(objs, x + i, y + j, 0.5) for i in range(-4, 5) for j in range(-4, 5)):
                    falhas.append(f"porta ({x},{y}) sem modelo de construcao a ate 4 tiles")
    for f in falhas:
        print("FALHA", f)
    print(f"saidas: {len(ok)} ok, {len(falhas)} falha(s)")
    print("RESULTADO saidas:", "ok" if not falhas else f"{len(falhas)} falha(s)")
    return not falhas


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1] if len(sys.argv) > 1 else GRADE) else 1)
