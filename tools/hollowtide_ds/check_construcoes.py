#!/usr/bin/env python3
"""Confere se cada construcao do desenho global aparece de onde o jogador a ve, venha ele de onde vier.

O HGSS le a lista de construcoes (a/0/4/3) da area so quando o campo e montado (warp, CONTINUE, volta de luta ou da
mochila). Quem cruza a divisa andando segue com a lista de antes, e o modelo que nao esta nela vira o da vaga 0 (Ferralia
vista a pe pelo diretor, 23/12). A versao de 25/11 deste teste so olhava a lista da celula em que o jogador esta.
Regra: em cada regiao ligada a pe (sem warp), toda lista que algum tile dela carrega tem de ter todos os modelos que se
veem de qualquer tile da regiao (listas_construcoes.py: colisao, alcance da camera e caixa do modelo). A mesma regra vale
para as texturas de chao (a/0/4/4 da area): a peca que falta fica branca.

Confere tambem o teto de memoria: nenhuma lista de Lunia passa do que ja rodou sem falha (a lista 4) nem da maior soma
de texturas (construcoes + chao) de uma area do HGSS original (area 6). E no maximo 3 modelos com animacao de dia e noite
por lista, como em todo o HGSS: com 4, a animacao da porta fica sem vaga e o jogo trava na saida (Voltara, 03/12).

O mar que liga as tres regioes (24/12, mar.py): de qualquer tile de onde o campo pode ser montado, o jogador anda e surfa
por todo lado; os gatilhos do meio do mar trocam a lista. Em nenhum tile a lista pode ser a errada para o que se ve dali,
e entre um escurecimento e o proximo tem de haver pelo menos FAIXA_NEUTRA passos.
PENDENTES: divisas que esperam decisao do diretor. Saem impressas a cada vez e nao reprovam; qualquer outra reprova.
Uso: check_construcoes.py ROM  (sai com codigo 1 se faltar modelo em alguma lista)
"""
import collections, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from listas_construcoes import Mundo, fundo, lugar, OESTE_LESTE, NORTE, SUL
import mar

TETO_MODELOS, TETO_TEXTURAS, TETO_DIA_NOITE = 215116, 93136, 3
FERRALIA, FAIXA_NEUTRA, NIVEL_DO_MAR = 76, 4, 1
# (nome, porque); o codigo abaixo diz onde cada uma vale
PORTAO = "Ferralia | vizinhos: vira casa de portao (DECISOES 23/12); a divisa a pe some do desenho"
REGIOES_LIGADAS_PELO_MAR = {"Brisa", "Horizon", "Tidemouth"}   # um lugar de cada regiao (1, 2 e 3)


def confere_mar(m, tiles):
    """Simula o jogador: estado = (tile, regiao da lista montada). Devolve (erros, numero de tiles de disparo)."""
    T = set(tiles)
    reg = {a: r for r, ars in mar.REGIOES.items() for a in ars}
    listas = {r: set(m.modelos(m.lista_da_area(ars[0]))) for r, ars in mar.REGIOES.items()}
    chaos = {r: set.intersection(*(m.conjunto_chao(a) for a in ars)) for r, ars in mar.REGIOES.items()}
    ruins = {r: {} for r in listas}                        # tiles de onde se ve algo que a lista (ou o chao) da regiao nao tem
    fundos = {md: fundo(bytes(m.bm[md])) for md in {o[0] for o in m.objs}}
    for (md, x, z, (x0, x1, y1, z0, z1)), y in zip(m.objs, m.alturas):
        sobe = max(0, y - NIVEL_DO_MAR)                    # costa alta (Passway): aparece mais acima na tela, vista de mais longe
        for r in listas:
            if md not in listas[r]:
                for i in range(int(x + x0 - OESTE_LESTE), int(x + x1 + OESTE_LESTE) + 1):
                    for j in range(int(z + fundos[md] - sobe - SUL), int(z + z1 + NORTE) + 1):
                        ruins[r][i, j] = f"modelo {md:#x}"
    for (cx, cz) in m.blocos:
        for r in listas:
            if m._materiais((cx, cz)) - chaos[r]:
                for i in range(cx * 32 - OESTE_LESTE, cx * 32 + 32 + OESTE_LESTE):
                    for j in range(cz * 32 - SUL, cz * 32 + 32 + NORTE):
                        ruins[r].setdefault((i, j), f"chao da celula {(cx, cz)}")
    zona = {}                                              # tile -> regiao que o gatilho pede (so na zona do header certo)
    hdr = {"074_T26": 77, "090_W21": 93, "377_R16R0301": 422, "054_T09": 57}
    for nome, _, r, x0, z0, x1, z1 in mar.ZONAS:
        for i in range(x0, x1 + 1):
            for j in range(z0, z1 + 1):
                if (i, j) in T and m.header((i, j)) == hdr[nome]:
                    zona[i, j] = r
    ini = [(t, reg.get(m.area_em(t))) for t in T]
    if any(r is None for _, r in ini):
        return [f"tile fora das tres regioes: {next(t for t, r in ini if r is None)}"], 0
    vistos, q, erros, disparos = set(ini), list(ini), {}, set()
    for t, r in q:
        if t in ruins[r]:
            erros.setdefault((r, m.header(t), ruins[r][t]), t)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            v = (t[0] + dx, t[1] + dz)
            if v in T:
                w = zona.get(v, r)
                if w != r:
                    disparos.add((v, w))
                    if reg[m.area_em(v)] != w:
                        erros.setdefault((w, m.header(v), "o gatilho monta a lista de outra regiao"), v)
                if (v, w) not in vistos:
                    vistos.add((v, w)); q.append((v, w))
    perto = min((abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, ra in disparos for b, rb in disparos if ra != rb), default=99)
    if perto <= FAIXA_NEUTRA:
        erros[0, 0, f"dois escurecimentos a {perto} passos"] = None
    return [f"regiao {r} no header {h}: {q_} em {t}" for (r, h, q_), t in erros.items()], len(disparos)


def main(rom_path):
    m = Mundo(rom_path)
    corta = lambda a, b: (m.header(a) == FERRALIA) != (m.header(b) == FERRALIA)
    terra = m.terra()
    regs = m.regioes(terra, corta)
    erros, pend = 0, []
    if len(m.regioes(terra)) != len(regs):
        pend.append(PORTAO)
    # agua (Surf): a lagoa ou o mar que toca uma regiao so e parte dela; o mar que liga regioes fica pendente
    dona = {t: i for i, q in enumerate(regs) for t in q}
    agua = collections.defaultdict(list)
    for a in m.regioes(set(m.perm) - terra):
        toca = {dona[v] for x, z in a for v in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)) if v in dona}
        grandes = [i for i in sorted(toca) if len(regs[i]) > 300]
        if len(grandes) < 2:
            for i in toca:
                agua[i] += a
        elif all(REGIOES_LIGADAS_PELO_MAR & set(map(lugar, regs[i])) for i in grandes):
            faltas, n = confere_mar(m, set(a).union(*(regs[i] for i in toca)))
            print(f"mar entre {len(grandes)} regioes: {n} tiles de escurecimento, {len(faltas)} falha(s)")
            erros += len(faltas)
            for f in faltas[:10]:
                print("  mar:", f)
        else:
            erros += 1
            print("o mar liga uma regiao nova:", [lugar(regs[i][0]) for i in grandes])
    usadas = set()
    for i, q in enumerate(regs):
        a_pe = collections.Counter((m.header(t), m.area_em(t)) for t in q)
        surf = collections.Counter((m.header(t), m.area_em(t)) for t in agua[i])
        nome = ", ".join(k for k, _ in collections.Counter(map(lugar, q)).most_common(4))
        vis = m.visiveis(q + agua[i])
        for (h, a), n in (a_pe + surf).most_common():
            k = m.lista_da_area(a)
            usadas.add((a, k))
            falta = sorted(set(vis) - set(m.modelos(k)))
            if not falta:
                continue
            erros += 1
            print(f"regiao [{nome}]: a lista {k} (header {h}, {n} tiles) nao tem {len(falta)} modelo(s) que se veem dela: "
                  + ", ".join(f"{x:#x} em {vis[x]}" for x in falta[:6]) + (" ..." if len(falta) > 6 else ""))
        chao = m.chao_da_regiao(q + agua[i])
        for a in sorted({a for _, a in a_pe}):
            falta = sorted(set(chao) - m.conjunto_chao(a))
            if falta:
                erros += 1
                print(f"regiao [{nome}]: o chao da area {a} nao tem {', '.join(f'{n} (bloco {chao[t, n]})' for t, n in falta if t == 't') or falta}")
    for a, k in sorted(usadas):
        ms = m.modelos(k)
        b, t = m.bytes_modelos(ms), len(m.tex[k]) + len(m.chao[int.from_bytes(m.areas[a][2:4], "little")])
        dn = len(m.dia_e_noite(ms))
        ruim = b > TETO_MODELOS or t > TETO_TEXTURAS or dn > TETO_DIA_NOITE
        erros += ruim
        print(f"area {a:2} lista {k:2}: {len(ms):2} modelos, {b:6} bytes, texturas + chao {t:5}, dia/noite {dn} {'ACIMA DO TETO' if ruim else 'ok'}")
    for p in pend:
        print("pendente:", p)
    print("RESULTADO construcoes:", "ok" if not erros else f"{erros} falta(s)")
    return erros


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1]) else 0)
