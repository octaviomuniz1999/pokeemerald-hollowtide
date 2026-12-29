#!/usr/bin/env python3
"""Confere na ROM pronta o que a regra dos predios (gba2grade.bloqueio_pelo_modelo) mudou na colisao de Lunia.

  A) passagem nova: duas areas separadas antes (personagens, itens e gatilhos contam como parede) nao podem virar uma;
  B) passagem fechada: chao que o jogador alcancava antes e continua livre tem de continuar alcancavel (os recantos vazios
     atras de predio que a regra fecha sao listados); placa, porta, personagem, item e gatilho que ele alcancava tambem;
  C) nenhum evento guardado em tile bloqueado (portas sem uso, por ex.) ficou em tile liberado;
  D) save: de cada tile que era andavel e passou a bloquear, da para sair andando (ou pelo ressalto de mao unica),
     ou a linha da versao atual do 0791 leva o save para chao alcancado.
  E) desembarque: ponto novo em que o Surf encosta em terra, so aceito se ja dava para chegar ali por um caminho parecido
     (24/12: dois tiles de pedra liberados na margem da Route 3 davam entrada pelo mar no alto do morro).
Uso: check_predios.py ROM --antes ROM_ANTERIOR   (sai com 1 se houver falha)
"""
import collections, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ndspy.narc, ndspy.rom
from hgss_catalog import HDR
from land_data import Land
from matrix import Matrix
import lunia_mundo as L

V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
SALTO = {0x38: (1, 0), 0x39: (-1, 0), 0x3A: (0, -1), 0x3B: (0, 1)}
NAO = {0x30: ((1, 0),), 0x31: ((-1, 0),), 0x32: ((0, -1),), 0x33: ((0, 1),), 0x34: ((0, -1), (1, 0)),
       0x35: ((0, -1), (-1, 0)), 0x36: ((0, 1), (1, 0)), 0x37: ((0, 1), (-1, 0))}


def le(path):
    r = ndspy.rom.NintendoDSRom.fromFile(path)
    N = lambda n: ndspy.narc.NARC(r.getFileByName(n)).files
    m = Matrix(N("a/0/4/1")[0]); lands = N("a/0/6/5"); P = {}
    for cx, cz in L.CELLS:
        p = Land(lands[m.land[cz * m.w + cx]]).perms
        for k in range(1024):
            P[(cx * 32 + k % 32, cz * 32 + k // 32)] = p[k]
    sec = next(s for s in r.loadArm9().sections if s.ramAddress <= HDR < s.ramAddress + len(s.data))
    ev, E = N("a/0/3/2"), collections.defaultdict(list)
    for h in sorted({m.headers[cz * m.w + cx] for cx, cz in L.CELLS}):
        i = struct.unpack_from("<H", bytes(sec.data), HDR - sec.ramAddress + 24 * h + 16)[0]
        b = ev[i]; o = 0
        for k, sz in (("placa", 0x14), ("pessoa", 0x20), ("porta", 0x0C), ("gatilho", 0x10)):
            n = struct.unpack_from("<I", b, o)[0]; o += 4
            for e in (bytes(b[o + sz * j:o + sz * j + sz]) for j in range(n)):
                u = struct.unpack_from("<%dH" % (sz // 2), e)
                if k == "placa":
                    ts = [struct.unpack_from("<ii", e, 4)]
                elif k == "pessoa":
                    ts = [(u[12], u[13])]
                elif k == "porta":
                    ts = [(u[0], u[1])]
                else:
                    ts = [(x, z) for x in range(u[1], u[1] + u[3]) for z in range(u[2], u[2] + u[4])]
                for t in ts:
                    if t in P:
                        E[t].append((h, k, u[5] if k == "pessoa" else u[0] if k != "porta" else f"mapa {u[2]}"))
            o += sz * n
    return P, E


def passo(P, t, d):
    """tile onde o jogador para se andar de t na direcao d (None = nao anda)"""
    if d in NAO.get(P[t] & 0xFF if not P[t] & 0x8000 else 0, ()):
        return None
    q = (t[0] + d[0], t[1] + d[1]); p = P.get(q, 0x8000)
    if SALTO.get(p & 0xFF) == d:
        q = (q[0] + d[0], q[1] + d[1])
        return q if q in P else None
    if p & 0x8000 or (-d[0], -d[1]) in NAO.get(p & 0xFF, ()):
        return None
    return q


def alcance(P, ini, muros=()):
    vis, fila = set(ini), collections.deque(ini)
    while fila:
        t = fila.popleft()
        for d in V4:
            q = passo(P, t, d)
            if q and q not in vis and q not in muros:
                vis.add(q); fila.append(q)
    return vis


def distancia(P, ini, alvos, lim=10**9):
    """passos (a pe ou com Surf) de ini ate o alvo mais perto; None se nao chega em lim passos"""
    vis, fila = {ini: 0}, collections.deque([ini])
    while fila:
        t = fila.popleft()
        if t in alvos:
            return vis[t]
        if vis[t] < lim:
            for d in V4:
                q = passo(P, t, d)
                if q and q not in vis:
                    vis[q] = vis[t] + 1; fila.append(q)
    return None


# placa que ficou de proposito sem acesso: a do escritorio trancado de Voltara (25,6), igual a de (36,6), atras da estacao
PLACA_FECHADA = {(249, 38)}
DESVIO = 12                                                  # passos a mais que o caminho antigo podia ter


def desembarques(A, B):
    """[(agua, terra, passos agora, passos antes)] das passagens agua -> terra que encurtam caminho"""
    livre, agua = (lambda P, t: t in P and not P[t] & 0x8000), (lambda P, t: P[t] & 0xFF == 0x15)
    out = []
    for w in B:
        if not (livre(B, w) and agua(B, w)):
            continue
        for d in V4:
            t = passo(B, w, d)
            if not t or agua(B, t) or livre(A, w) and passo(A, w, d) == t:
                continue
            # chao antigo mais perto do desembarque, so por terra
            so_terra = {q: v if not agua(B, q) else 0x8000 for q, v in B.items() if abs(q[0] - t[0]) + abs(q[1] - t[1]) < 60}
            antigo = {q for q in so_terra if livre(A, q) and not agua(A, q) and not so_terra[q] & 0x8000}
            n = distancia(so_terra, t, antigo)
            if n is None:
                continue                                     # so da em tiles novos sem saida
            perto = [q for q in antigo if abs(q[0] - t[0]) + abs(q[1] - t[1]) <= n and distancia(so_terra, t, {q}, n) == n]
            antes = max((distancia(A, w, {q}, n + 1 + DESVIO) or 10**6) for q in perto) if livre(A, w) else 10**6
            if antes > n + 1 + DESVIO:
                out.append((w, t, n + 1, antes))
    return out


def areas(P, muros):
    a, n = {}, 0
    for t in P:
        if P[t] & 0x8000 or t in muros or t in a or P[t] & 0xFF == 0x15:      # agua (Surf) nao conta
            continue
        n += 1; a[t] = n; pilha = [t]
        while pilha:
            x, z = pilha.pop()
            for d in V4:
                q = (x + d[0], z + d[1])
                if q in P and not P[q] & 0x8000 and P[q] & 0xFF != 0x15 and q not in muros and q not in a and passo(P, (x, z), d) == q:
                    a[q] = n; pilha.append(q)
    return a


def onde(t):
    for k, (ox, oy) in L.ORIGENS.items():
        r = L_TAM[k]
        if ox <= t[0] < ox + r[0] and oy <= t[1] < oy + r[1]:
            return f"{k} ({t[0] - ox},{t[1] - oy})"
    return f"fora dos mapas {t}"


from qa_visual import TAM as L_TAM


def movidos():
    """(29/12) linhas do patch 0791 da versao atual do save: [(mapa, x0, z0, x1, z1, mapa do destino, destino)]. O CONTINUE tira dali quem
    salvou antes"""
    import re
    t = open(os.path.join(L.REPO, "hollowtide_ds/patches/content/0791-ferralia-saves-antigos.patch")).read()
    v = re.search(r"#define HT_SAVE_VERSION +(\d+)", t).group(1)
    nome = {k: int(n) for k, n in re.findall(r"^\+#define (HT_MAP_\w+) +(\d+)", t, re.M)}
    n = r"(\d+), "
    return [(nome[m[0]], *map(int, m[1:5]), nome[m[5]], (int(m[6]), int(m[7]))) for m in
            re.findall(r"^\+ +\{ " + v + r", (\w+), " + n * 4 + r"-?\d+, (\w+), (\d+), (\d+) \}", t, re.M)]


def cabecalhos(path):
    """tile -> header da celula na matriz de Lunia"""
    r = ndspy.rom.NintendoDSRom.fromFile(path)
    m = Matrix(ndspy.narc.NARC(r.getFileByName("a/0/4/1")).files[0])
    return lambda t: m.headers[t[1] // 32 * m.w + t[0] // 32]


def main(rom, antes):
    (A, EA), (B, EB) = le(antes), le(rom); falha = 0
    solto = [t for t in B if A[t] & 0x8000 and not B[t] & 0x8000]
    preso = [t for t in B if not A[t] & 0x8000 and B[t] & 0x8000]
    print(f"liberados {len(solto)}, bloqueados {len(preso)}")
    # A
    mur = lambda E: {t for t, l in E.items() if any(k in ("pessoa", "gatilho") for _, k, _ in l)}
    aa, ab = areas(A, mur(EA)), areas(B, mur(EB)); tam = collections.Counter(aa.values()); junta = collections.defaultdict(set)
    for t, n in ab.items():
        if t in aa:
            junta[n].add(aa[t])
    for n, v in junta.items():
        v = {k for k in v if tam[k] > 6}
        if len(v) > 1:
            falha += 1; ex = {k: next(t for t in aa if aa[t] == k) for k in v}
            print("A) areas que se juntaram:", [(onde(ex[k]), tam[k]) for k in v])
    # B
    ini = lambda P, E: [q for t, l in E.items() if any(k == "porta" for _, k, _ in l) for d in V4 + ((0, 0),)
                        for q in [(t[0] + d[0], t[1] + d[1])] if q in P and not P[q] & 0x8000]
    ra, rb = alcance(A, ini(A, EA)), alcance(B, ini(B, EB))
    perdeu = [t for t in ra if not B[t] & 0x8000 and t not in rb]
    print(f"B) chao livre que deixou de ser alcancado: {len(perdeu)}", sorted(map(onde, perdeu))[:40])
    perto = lambda r, t: t in r or any((t[0] + d[0], t[1] + d[1]) in r for d in V4)
    # evento identificado por (header, tipo, script/destino): vale a posicao nova quando ele mudou de lugar
    onde_b = collections.defaultdict(list)
    for t, l in EB.items():
        for e in l:
            onde_b[e].append(t)
    for t, l in EA.items():
        for e in l:
            if e[1] == "porta" and A[t] & 0x8000 and A[t] & 0xFF != 0x69:
                continue                                 # warp sem uso, guardado em tile bloqueado
            if t in PLACA_FECHADA and e[1] == "placa":
                continue
            if perto(ra, t) and not any(perto(rb, q) for q in ([t] if t in onde_b[e] else onde_b[e])):
                falha += 1; print("B) evento sem acesso:", onde(t), e)
    # C
    for t in solto:
        for e in EB.get(t, ()):
            if e[1] in ("porta", "gatilho", "placa"):
                falha += 1; print("C) evento guardado em tile liberado:", onde(t), e)
    # D
    sem = [t for t in preso + perdeu if t in ra and t not in rb and not alcance(B, [t]) & rb]
    mv, ha, hb = movidos(), cabecalhos(antes), cabecalhos(rom)
    fora = [l for l in mv if l[5] != hb(l[6]) or B.get(l[6], 0x8000) & 0x8000 or
            any(ha((x, z)) != l[0] for x in range(l[1], l[3] + 1) for z in range(l[2], l[4] + 1))]
    if fora:                                             # o mapa da linha tem de ser o da celula, nas duas pontas, e o destino, livre
        falha += len(fora); print("D) linha do 0791 com mapa ou destino errado:", fora)
    leva = [t for t in sem if any(h == ha(t) and x0 <= t[0] <= x1 and z0 <= t[1] <= z1 and hd == hb(d) and d in rb
                                  for h, x0, z0, x1, z1, hd, d in mv)]
    if leva:
        print(f"D) sem saida andando, mas o 0791 leva o save para chao alcancado: {len(leva)}", sorted(map(onde, leva))[:5], "...")
        sem = [t for t in sem if t not in set(leva)]
    andam = sum(any(passo(B, t, d) in rb for d in V4) for t in preso)
    print(f"D) saves: {len(preso)} tiles bloqueados; {andam} saem no 1o passo, os outros em mais passos/pulos; sem saida: {len(sem)}", sorted(map(onde, sem))[:20])
    entra = [t for t in preso if t in rb]
    print(f"D) tiles bloqueados em que se entra de fora: {len(entra)}", sorted(map(onde, entra))[:10])
    falha += len(sem) + len(entra)
    # E
    des = desembarques(A, B); falha += len(des)
    print(f"E) desembarque novo com Surf: {len(des)}", [f"{onde(t)} vindo de {onde(w)}" for w, t, _, _ in des][:10])
    print("RESULTADO predios:", "ok" if not falha else f"{falha} FALHA(S)")
    return falha


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1], sys.argv[sys.argv.index("--antes") + 1]) else 0)
