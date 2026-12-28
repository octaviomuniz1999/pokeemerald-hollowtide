#!/usr/bin/env python3
"""Mar com Surf entre Breezeport, Passway e Tidemouth/Route 11: um escurecimento curto no meio do mar troca o mapa montado
(24/12, diretor: "pode").

O HeartGold so le a lista de construcoes quando o campo e montado (listas_construcoes.py), e as listas das tres regioes nao
cabem juntas na memoria. Aqui o campo e montado de novo no mar, sem warp, como o jogo faz na volta da mochila ou de uma
luta: o jogador fica no mesmo tile, surfando, virado para o mesmo lado, com a mesma musica e o mesmo seguidor.

- REGIOES: areas (a/0/4/2) de cada regiao. O gancho em C (src/ht_mar.c) roda a cada montagem do campo e guarda em
  VAR_HT_SEA_REGION a regiao da lista que entrou.
- AGUAS: agua (e a ponta nordeste de Breezeport) numa celula cujo header e de outra regiao. O header continua dando nome, musica e
  selvagens; so a area da montagem muda, pela posicao. Trocar o header da celula nao serve: as celulas (4,4), (4,5) e (5,5)
  tem tambem terra da Route 2, de Breezeport e da Route 11.
- ZONAS: retangulos de mar aberto, por header (o jogo so olha os gatilhos da zona do header em que o jogador esta). O gatilho
  dispara quando a regiao guardada e outra. Entre as zonas ha uma faixa neutra (4 tiles ou mais): cruzar uma linha e voltar
  nao escurece de novo, so chegando a outra zona.
Tiles do mundo (matriz 0), limites inclusos. Usado por eventos_gba.py (gatilhos) e listas_construcoes.py (conferencia).
Uso: mar.py HG_ENGINE   (montado pelo build.sh; gera 0792-mar-escurecimento.patch: gancho, src/ht_mar.c e o script comum)
"""
import difflib, os, re, sys

VAR = "VAR_UNK_412D"                                        # VAR_HT_SEA_REGION (flags.json)
SCRIPT = 2074                                              # scr_seq_0003_074, no fim do script comum (2000 = o primeiro)
REGIOES = {1: (2, 7), 2: (3, 11, 13, 14, 15), 3: (4, 12, 18)}   # Dawnmere-Breezeport; Route 4-Passway; Route 9-Route 11
AGUAS = [  # (header, x0, z0, x1, z1, area usada)
    (34, 137, 128, 159, 159, 18),                           # baia da Route 11, celula com o leste da Route 2
    (77, 137, 160, 159, 175, 18),                           # a mesma baia e o braco de mar z 174-175, celula do norte de Breezeport
    (60, 192, 96, 223, 127, 18),                            # agua a oeste da Route 10
    (93, 160, 176, 168, 191, 7),                            # ponta nordeste de Breezeport, celula da Route 11
    (93, 169, 186, 185, 191, 7),                            # o mar em frente a ela (a zona 1 abaixo)
    (55, 160, 256, 191, 267, 7),                            # mar do sul de Breezeport, celulas de Horizon e da Route 8
    (15, 192, 224, 209, 287, 7),
    (57, 228, 188, 252, 191, 15),                           # em frente a casa de portao da Passway, celula de Tidemouth
]
# (25/12) a casa de portao da Passway, mais alta que o morro, se ve do mar desde z 191 (medido): ali a zona 2 sobe ate z 188, dentro
# do header de Tidemouth, e a zona 3 recua para z 183 em frente dela.
ZONAS = [  # (zona de eventos, mapa da origem, regiao, x0, z0, x1, z1)
    ("074_T26", "Brisa", 1, 169, 192, 185, 215),            # Breezeport
    ("090_W21", "Route11", 1, 169, 186, 185, 191),
    ("377_R16R0301", "Passway", 2, 222, 194, 286, 205),     # Passway: em L, para quem corta de Breezeport a Tidemouth
    ("377_R16R0301", "Passway", 2, 210, 206, 286, 215),     # pelo meio do mar passar ao largo, com um escurecimento so
    ("377_R16R0301", "Passway", 2, 228, 192, 252, 193),     # em frente a casa de portao
    ("054_T09", "Tidemouth", 2, 228, 188, 252, 191),
    ("090_W21", "Route11", 3, 169, 174, 191, 181),          # Route 11
    ("090_W21", "Route11", 3, 192, 174, 223, 187),
    ("054_T09", "Tidemouth", 3, 224, 178, 256, 183),        # Tidemouth
    ("054_T09", "Tidemouth", 3, 257, 178, 286, 187),
]
PATCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../hollowtide_ds/patches/content/0792-mar-escurecimento.patch")


def gatilhos(origens):
    """{zona: [coord_event]} para o eventos_gba.py (coordenadas relativas ao mapa): um por regiao que pode vir de fora."""
    out = {}
    for zona, mapa, r, x0, z0, x1, z1 in ZONAS:
        ox, oz = origens[mapa]
        for v in REGIOES:
            if v != r:
                out.setdefault(zona, []).append({"script": str(SCRIPT), "gba": (x0 - ox, z0 - oz), "width": x1 - x0 + 1,
                                                 "length": z1 - z0 + 1, "value": v, "var": VAR})
    return out


def area_do_tile(header, x, z, area):
    """Area que o jogo monta com o jogador em (x, z)."""
    for h, x0, z0, x1, z1, a in AGUAS:
        if h == header and x0 <= x <= x1 and z0 <= z <= z1:
            return a
    return area


def fonte_c(var):
    linhas = "\n".join(f"    {{ {h}, {x0}, {z0}, {x1}, {z1}, {a} }}," for h, x0, z0, x1, z1, a in AGUAS)
    casos = "\n".join("".join(f"    case {a}:\n" for a in ars) + f"        return {r};" for r, ars in REGIOES.items())
    return f"""#include "config.h"
#include "types.h"
#include "save.h"

// Hollowtide (24/12, mar entre Breezeport, Passway e Tidemouth). GERADO por tools/hollowtide_ds/mar.py (dados e motivo la).
// Substitui MapHeader_GetAreaDataBank (0x0203B27C), que so a montagem do campo chama (overlay 1, 0x021E63D2): warp,
// CONTINUE, volta de luta, da mochila e o escurecimento no mar (script comum 2074). Faz o mesmo que a original, troca a
// area na agua cuja celula tem o header de outra regiao, e guarda a regiao da lista que entrou para os gatilhos do mar.
// A base da tabela de headers vem do literal da propria original (0x0203B28C), que o gancho nao sobrescreve.

#define HT_VAR_SEA_REGION {var}   // VAR_HT_SEA_REGION

void HT_MarkSaveVersion(void);

struct HT_SeaWater {{
    u16 header, x0, z0, x1, z1, area;
}};

static const struct HT_SeaWater sHTSeaWater[] = {{
{linhas}
}};

static u32 HT_SeaRegion(u32 area)
{{
    switch (area) {{
{casos}
    default:
        return 0;
    }}
}}

u32 LONG_CALL HT_MapHeader_GetAreaDataBank(u32 mapId)
{{
    u32 idx = ((u32 (*)(u32))0x0203B269)(mapId);                              // MapHeader: numero valido
    u32 area = (*(u8 **)0x0203B28C)[idx * 24];
    s32 *loc = ((s32 *(*)(void *))0x0203B9C5)(SaveBlock2_get());              // LocalFieldData: mapa, warp, x, z

    for (u32 i = 0; i < NELEMS(sHTSeaWater); i++) {{
        const struct HT_SeaWater *w = &sHTSeaWater[i];
        if (mapId == w->header && loc[2] >= w->x0 && loc[2] <= w->x1 && loc[3] >= w->z0 && loc[3] <= w->z1)
            area = w->area;
    }}
    SetScriptVar(HT_VAR_SEA_REGION, HT_SeaRegion(area));
    HT_MarkSaveVersion();                                                     // src/ht_ferralia.c: o save e desta versao dos mapas
    return area;
}}
"""


GANCHO = """
# Hollowtide (mar com Surf): area por posicao e regiao montada (src/ht_mar.c)
arm9 HT_MapHeader_GetAreaDataBank 0203B27C 1
"""
SCR = f"""
// Hollowtide (24/12, mar entre Breezeport, Passway e Tidemouth): escurece, monta o campo de novo e clareia (tools/hollowtide_ds/mar.py)
scr_seq_0003_{SCRIPT - 2000:03d}:
    scrcmd_609
    lockall
    fade_screen 6, 1, 0, RGB_BLACK
    wait_fade
    scrcmd_436
    restore_overworld
    fade_screen 6, 1, 1, RGB_BLACK
    wait_fade
    releaseall
    end
"""


def main(hg):
    def diff(rel, old, new):
        d = difflib.unified_diff(old.splitlines(True), new.splitlines(True), "a/" + rel if old else "/dev/null", "b/" + rel)
        return "".join(l if l.endswith("\n") else l + "\n\\ No newline at end of file\n" for l in d)
    le = lambda rel: open(os.path.join(hg, rel)).read()
    var = re.search(rf"\.equ\s+{VAR}\s*,\s*(\w+)", le("asm/include/vars.inc"))[1]
    old = le("hooks").split(GANCHO)[0]                        # os ganchos dos patches seguintes (0793, 0794) vem depois
    assert "HT_CheckFlag966" in old, "HG_ENGINE sem os patches de conteudo"
    out = diff("hooks", old, old + GANCHO) + diff("src/ht_mar.c", "", fonte_c(int(var, 0)))
    rel = "data/scr_seq/scr_seq_00003_commonscript.s"
    decl = f"scrdef scr_seq_0003_{SCRIPT - 2000:03d}\n"
    old = le(rel).replace(SCR, "").replace(decl, "")
    assert old.count("scrdef ") == SCRIPT - 2000 and old.endswith("\n"), "o script comum mudou de tamanho"
    out += diff(rel, old, old.replace("scrdef_end\n", decl + "scrdef_end\n", 1) + SCR)
    open(PATCH, "w").write(out)
    print(os.path.normpath(PATCH))


if __name__ == "__main__":
    main(sys.argv[1])
