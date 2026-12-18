#!/usr/bin/env python3
"""Paginas novas nos creditos do HeartGold (o staff roll, overlay 76) — edicao por JSON depois do build.

O hg-engine nao tem fonte para os creditos. No overlay 76 (RAM 0x021E5900), conferido na ROM base:
  - tabela de tempos: 43 paginas de (u16 quadro de inicio, u16 duracao), em 0x021E6FE8; o codigo le os dois campos por
    dois ponteiros (literais em +0xD44 e +0xD48, este = tabela + 2) e compara a pagina com 43 (cmp em +0xC80 e +0x11A6);
  - tabela de linhas: 251 entradas de 8 bytes (u16 pagina, u8 x, u8 y, u32 mensagem do banco 440), em 0x021E7334
    (literal em +0x1224); o indice da linha e um u8 comparado com 251 (cmp em +0x1208);
  - a pagina 0 (o titulo, mensagem 0) e desenhada a parte no inicio, em (0, 70); a 1a linha lida e a entrada 1;
  - os creditos terminam no quadro 4976 (literal em +0x488), com a musica: o total de quadros nao muda.
Uma pagina aparece quando o contador de quadros fica IGUAL ao inicio dela (depois do apagar da anterior); por isso
as folgas entre as paginas (inicio seguinte - inicio - duracao) ficam as do original.

O apply insere as paginas do JSON depois de `depois_da_pagina`, renumera as seguintes, encolhe por igual a duracao
das paginas originais seguintes (o fim da ultima continua no mesmo quadro), poe as duas tabelas novas no fim do
overlay (que cresce; nenhum overlay comeca nessa faixa) e troca os tres ponteiros e as tres comparacoes. O overlay
volta sem compressao. Nada da Nintendo vai para o git: as tabelas originais saem da ROM a cada build.
Formato de `creditos.json` na pasta de patches:
  {"depois_da_pagina": 0, "paginas": [{"duracao": 105, "linhas": [[msg, x, y], ...]}, ...], "_por_que": "..."}
Uso: creditos.py apply ROM.nds creditos.json     (grava na propria ROM)
     creditos.py show ROM.nds                    (mostra as tabelas)
"""
import json, os, struct, sys
import ndspy.rom, ndspy.code

OV, RAM = 76, 0x021E5900
LIT_INICIO, LIT_DURACAO, LIT_LINHAS, LIT_FIM = 0xD44, 0xD48, 0x1224, 0x488
CMP_PAGINAS, CMP_LINHAS = (0xC80, 0x11A6), (0x1208,)
TEMPOS0, LINHAS0 = 0x021E6FE8, 0x021E7334          # enderecos originais (para reconhecer a ROM sem o apply)


def _lit(data, off):
    return struct.unpack_from("<I", data, off)[0]


def _cmp(data, off):
    h = struct.unpack_from("<H", data, off)[0]
    assert h >> 8 == 0x28, f"overlay 76 +{off:#x}: esperava cmp r0, #imm, achei {h:#06x}"
    return h & 0xFF


def _abre(rom_path):
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    ovs = ndspy.code.loadOverlayTable(rom.arm9OverlayTable, lambda o, f: rom.files[f])
    assert ovs[OV].ramAddress == RAM, f"overlay {OV} em {ovs[OV].ramAddress:#x}"
    return rom, ovs


def ler_dados(data):
    """Tabelas do overlay 76 (original ou ja com o apply): (tempos, linhas, fim, enderecos)."""
    npag = _cmp(data, CMP_PAGINAS[0])
    nlin = _cmp(data, CMP_LINHAS[0])
    t, d, ln = _lit(data, LIT_INICIO), _lit(data, LIT_DURACAO), _lit(data, LIT_LINHAS)
    assert d == t + 2, "os ponteiros de inicio e duracao nao sao da mesma tabela"
    tempos = [struct.unpack_from("<HH", data, t - RAM + 4 * i) for i in range(npag)]
    linhas = [struct.unpack_from("<HBBI", data, ln - RAM + 8 * i) for i in range(nlin)]
    return tempos, linhas, _lit(data, LIT_FIM), {"tempos": t, "linhas": ln}


def ler(rom_path):
    _, ovs = _abre(rom_path)
    return ler_dados(ovs[OV].data)


def novas_tabelas(tempos, linhas, cfg):
    """Tabelas com as paginas do JSON inseridas (sem tocar em nada do original alem da renumeracao e dos tempos)."""
    p = cfg["depois_da_pagina"]
    novas = cfg["paginas"]
    n = len(novas)
    assert all(a[0] <= b[0] for a, b in zip(linhas, linhas[1:])), "linhas fora de ordem de pagina"
    # linhas: as novas entram depois da ultima linha da pagina p; as paginas seguintes andam n
    corte = max(i for i, l in enumerate(linhas) if l[0] <= p) + 1
    novas_linhas = [(p + 1 + k, x, y, msg) for k, pg in enumerate(novas) for msg, x, y in pg["linhas"]]
    linhas2 = linhas[:corte] + novas_linhas + [(pg + n, x, y, m) for pg, x, y, m in linhas[corte:]]
    # tempos: ate p como estao; as novas com a folga original depois de p; as seguintes encolhidas por igual
    folga = [tempos[i + 1][0] - tempos[i][0] - tempos[i][1] for i in range(len(tempos) - 1)]
    fim = tempos[-1][0] + tempos[-1][1]
    tempos2 = list(tempos[:p + 1])
    for pg in novas:
        ini = tempos2[-1][0] + tempos2[-1][1] + folga[p]
        tempos2.append((ini, pg["duracao"]))
    resto = tempos[p + 1:]
    ini = tempos2[-1][0] + tempos2[-1][1] + folga[p]
    folgas_resto = folga[p + 1:]
    disponivel = fim - ini - sum(folgas_resto)
    k = disponivel / sum(dur for _, dur in resto)
    acum, prev = 0.0, 0
    for i, (_, dur) in enumerate(resto):
        acum += dur * k
        d2 = round(acum) - prev                       # arredondamento sem acumular erro: o fim fica exato
        prev += d2
        assert 30 <= d2 <= 255, f"duracao fora da faixa: {d2}"
        tempos2.append((ini, d2))
        if i < len(folgas_resto):
            ini += d2 + folgas_resto[i]
    assert tempos2[-1][0] + tempos2[-1][1] == fim
    assert len(tempos2) <= 255 and len(linhas2) <= 255, "pagina e linha sao u8 no overlay"
    return tempos2, linhas2, k


def apply(rom_path, json_path):
    cfg = json.load(open(json_path, encoding="utf-8"))
    rom, ovs = _abre(rom_path)
    ov = ovs[OV]
    data = bytearray(ov.data)
    assert _lit(data, LIT_INICIO) == TEMPOS0 and _lit(data, LIT_LINHAS) == LINHAS0, \
        "overlay 76 ja alterado (creditos.py aplicado duas vezes?)"
    tempos, linhas, fim, _ = ler_dados(data)
    tempos2, linhas2, k = novas_tabelas(tempos, linhas, cfg)
    while len(data) % 4:
        data.append(0)
    end_t = RAM + len(data)
    for ini, dur in tempos2:
        data += struct.pack("<HH", ini, dur)
    end_l = RAM + len(data)
    for linha in linhas2:
        data += struct.pack("<HBBI", *linha)
    struct.pack_into("<I", data, LIT_INICIO, end_t)
    struct.pack_into("<I", data, LIT_DURACAO, end_t + 2)
    struct.pack_into("<I", data, LIT_LINHAS, end_l)
    for off in CMP_PAGINAS:
        data[off] = len(tempos2)
    for off in CMP_LINHAS:
        data[off] = len(linhas2)
    ov.data = bytes(data)
    rom.files[ov.fileID] = ov.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(rom_path)
    print(f"creditos: {len(cfg['paginas'])} pagina(s) depois da {cfg['depois_da_pagina']} "
          f"({len(tempos)}->{len(tempos2)} paginas, {len(linhas)}->{len(linhas2)} linhas, as seguintes x{k:.3f}; "
          f"fim no quadro {tempos2[-1][0] + tempos2[-1][1]}, creditos ate {fim}) em {os.path.basename(rom_path)}")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "apply":
        apply(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 3 and sys.argv[1] == "show":
        tempos, linhas, fim, end = ler(sys.argv[2])
        print(f"tabelas em {end['tempos']:#x} / {end['linhas']:#x}; creditos ate o quadro {fim}")
        for i, (ini, dur) in enumerate(tempos):
            print(i, ini, dur, [(m, x, y) for pg, x, y, m in linhas if pg == i])
    else:
        print(__doc__)
        sys.exit(1)
