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

PENDENTES: divisas que esperam decisao do diretor. Saem impressas a cada vez e nao reprovam; qualquer outra reprova.
Uso: check_construcoes.py ROM  (sai com codigo 1 se faltar modelo em alguma lista)
"""
import collections, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from listas_construcoes import Mundo, lugar

TETO_MODELOS, TETO_TEXTURAS, TETO_DIA_NOITE = 215116, 93136, 3
FERRALIA, BREEZEPORT, ROUTE11 = 76, 77, 93
# (nome, porque); o codigo abaixo diz onde cada uma vale
PORTAO = "Ferralia | vizinhos: vira casa de portao (DECISOES 23/12); a divisa a pe some do desenho"
CANTO = ("canto nordeste de Breezeport (celula 5,5, header da Route 11): quem monta o campo ali (mochila, luta, CONTINUE) "
         "fica com a lista da Route 11; somar as duas regioes estoura a memoria do campo")
MAR = "mar (Surf, depois da Nami): liga as regioes entre si; as listas somadas nao cabem na memoria"
MAR_VAZIO = "mar vazio com o header de outra regiao (quem abre a mochila ou luta ali volta para a costa com a lista errada)"
REGIOES_LIGADAS_PELO_MAR = {"Brisa", "Horizon", "Tidemouth"}   # um lugar de cada regiao (1, 2 e 3)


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
            pend.append(f"{MAR} ({len(grandes)} regioes)")
        else:
            erros += 1
            print("o mar liga uma regiao nova:", [lugar(regs[i][0]) for i in grandes])
    usadas = set()
    for i, q in enumerate(regs):
        a_pe = collections.Counter(map(m.header, q))
        surf = collections.Counter(map(m.header, agua[i]))
        nome = ", ".join(k for k, _ in collections.Counter(map(lugar, q)).most_common(4))
        vis = m.visiveis(q + agua[i])
        for h, n in (a_pe + surf).most_common():
            k = m.lista(h)
            usadas.add((m.area(h), k))
            falta = sorted(set(vis) - set(m.modelos(k)))
            if not falta:
                continue
            if h == ROUTE11 and BREEZEPORT in a_pe:
                pend.append(f"{CANTO} ({n} tiles, {len(falta)} modelos)")
                continue
            if h not in a_pe:
                cel = sorted({(x // 32, z // 32) for x, z in agua[i] if m.header((x, z)) == h})
                pend.append(f"{MAR_VAZIO}: regiao [{nome}], header {h} (lista {k}), celulas {cel}, {len(falta)} modelos")
                continue
            erros += 1
            print(f"regiao [{nome}]: a lista {k} (header {h}, {n} tiles) nao tem {len(falta)} modelo(s) que se veem dela: "
                  + ", ".join(f"{x:#x} em {vis[x]}" for x in falta[:6]) + (" ..." if len(falta) > 6 else ""))
        chao = m.chao_da_regiao(q + agua[i])
        for a in sorted({m.area(h) for h in a_pe if not (h == ROUTE11 and BREEZEPORT in a_pe)}):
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
