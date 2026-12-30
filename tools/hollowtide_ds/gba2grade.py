#!/usr/bin/env python3
"""Conversao fiel dos mapas do GBA (23ap) para a grade do gerador do DS (CP-DS-03B; decisao do diretor: "siga a risca
o que fez no GBA").

Para cada tile do map.bin do GBA:
  - comportamento do metatile (metatile_attributes.bin): mato alto -> e; agua (lagoa, mar, canal) -> ~;
  - tabela explicita METATILES (id do metatile -> letra), feita conferindo a imagem de cada metatile usado
    (folhas de contato geradas por este script com --folha);
  - elevacao (bits 12-15): 3 = chao (altura 1 no DS), 4 = chao elevado (altura 2), 1 = agua, 0 = bloqueado
    (fica com a altura dos vizinhos).
Os mapas sao postos num desenho GLOBAL nas posicoes que fazem as ligacoes do GBA virarem divisas naturais
(CP-DS-03B_PLANO_SETORES.md par. 6) e o desenho e salvo no formato do mapa_grade.py (secao [tamanho] W H).
Construcoes (CONSTRUCOES): cada planta do GBA recebe um modelo do HGSS com a porta no tile do warp (ou o mais perto que
o modelo deixa); o tile da porta vira D (bloqueado com comportamento 0x69, como no HGSS).
Uso: gba2grade.py SAIDA.txt   |   gba2grade.py --folha MAPA PNG
"""
import collections, itertools, json, math, os, re, struct, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tools", "hollowtide_qa"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ferralia_cidade
import mapa_grade

# --- tabela metatile -> letra (General = primario, 0x000-0x1FF; secundarios a partir de 0x200) -----------------------
GENERAL = {
    0x001: ".", 0x00F: "e", 0x003: "S", 0x01B: "S", 0x004: "f", 0x288: "f", 0x289: "f",
    0x00E: "T", 0x016: "T", 0x017: "T", 0x01D: "T", 0x01E: "T", 0x01F: "T", 0x026: "T", 0x027: "T", 0x1D6: "T", 0x1D7: "T",
    0x1DE: "T", 0x1DF: "T", 0x23B: "T",
    0x1CE: ".", 0x1CF: ".", 0x1D0: ".", 0x1D1: ".", 0x1D2: ".", 0x1D8: ".", 0x1D9: ".", 0x1DA: ".", 0x1E0: ".",
    0x1E1: ".", 0x1E2: ".", 0x103: ".", 0x105: ".", 0x10B: ".", 0x10D: ".", 0x113: ".", 0x115: ".",
    0x056: "c", 0x055: "#", 0x057: "#", 0x05D: "#", 0x05E: "=", 0x05F: "#", 0x065: "#", 0x067: "#",   # 05E = tabuado da ponte
    0x068: "#", 0x06A: "#", 0x070: "#", 0x072: "#", 0x078: "#", 0x079: "#", 0x07A: "#",
    0x0AF: "=",
    0x100: "=", 0x102: "=", 0x109: "=", 0x10A: "=", 0x110: "=", 0x112: "=",
    0x118: "=", 0x119: "=", 0x11A: "=", 0x120: "=", 0x121: "=", 0x122: "=", 0x128: "=", 0x129: "=", 0x12A: "=",
    0x138: "c", 0x13A: "c", 0x140: "c", 0x142: "c", 0x148: "c", 0x149: "c", 0x14A: "c",
    0x248: "=", 0x249: "=", 0x24A: "=", 0x24B: "=", 0x24C: "=", 0x250: "=", 0x251: "=", 0x252: "=", 0x253: "=",
    0x254: "=", 0x258: "=", 0x259: "=", 0x25A: "=", 0x25B: "=", 0x25C: "=",
    0x260: "#", 0x264: "#", 0x268: "#", 0x26C: "#",
    0x265: "=", 0x266: "=", 0x267: "=", 0x26D: "=", 0x26E: "=", 0x26F: "=",
}
GENERAL.update({0x1DC: "T", 0x1DD: "T",                            # metade de baixo das arvores grandes (Route 2)
                0x070: "#", 0x072: "#", 0x074: "#", 0x078: "#", 0x079: "#", 0x07A: "#", 0x07C: "#",
                0x087: "v", 0x089: "#", 0x091: "#", 0x0D5: "v", 0x0D6: "v"})       # muro do cercado e ressaltos
GENERAL.update({0x071: "#", 0x073: "#", 0x075: "#", 0x07B: "#", 0x0E2: "#",          # montanha e pedra (Breezeport)
                0x175: "#", 0x176: "#", 0x17A: "#", 0x17B: "#", 0x17C: "#", 0x17D: "#", 0x17E: "#",
                0x182: "#", 0x184: "#", 0x194: "#",                        # rochas na agua
                0x1D3: "T", 0x1DB: "T"})                                   # arbustos
GENERAL.update({0x1D4: "T", 0x1D5: "T", 0x1E4: "T", 0x1E5: "T", 0x1E6: "T", 0x1E7: "T",      # arvores grandes (Harvestvale)
                0x10C: "=", 0x104: "=", 0x114: "=", 0x124: "="})   # terra arada da plantacao e areias
GENERAL.update({0x0C6: "T", 0x0C7: "T"})                            # moita escura da borda oeste (Route 3)
# (09/12) a ilha da Liga (parte alta de Ever Grande, tileset secundario gTileset_EverGrande), conferido na folha de
# contato: grama da praca (0x203-0x207, 0x221-0x222, 0x22B-0x22F com a beirada da mureta), calcada da frente da Liga
# (0x223-0x227) e de tijolo (0x23C-0x23E, 0x270-0x272), moitas redondas e arvores (0x220, 0x23F, 0x262, 0x26A), canteiros
# de flores (0x28A-0x2A7, com e sem a beirada da mureta) e a escada branca (0x0CF, rampa pelo RAMPAS). As muretas de
# pedra (0x232-0x237, 0x23A, 0x263, 0x273, 0x244) ficam '#' (sem isso a regra dos secundarios as fazia construcao, 'B',
# e os patamares nao saiam); a montanha rosada e '#' pela regra de fallback
GENERAL.update({k: "." for k in (0x203, 0x204, 0x205, 0x206, 0x207, 0x221, 0x222, 0x22B, 0x22C, 0x22D, 0x22F)})
GENERAL.update({k: "=" for k in (0x223, 0x224, 0x225, 0x226, 0x227, 0x23C, 0x23D, 0x23E, 0x270, 0x271, 0x272, 0x0CF)})
GENERAL.update({k: "T" for k in (0x220, 0x23F, 0x262, 0x26A)})
GENERAL.update({k: "f" for k in range(0x28A, 0x2A8)})
GENERAL.update({k: "#" for k in (0x232, 0x233, 0x234, 0x235, 0x236, 0x237, 0x23A, 0x263, 0x273, 0x244)})   # muretas
GENERAL.update({0x002: ".", 0x0D3: ".", 0x0D4: "."})                # Route 5: grama clara e cantos de margem (quase todo grama)
PRIMARY_BUILDINGS = [range(0x028, 0x064), range(0x1AA, 0x1CE)]   # Mart/PC e ginasio do tileset General
for i in range(0x008, 0x023):
    if i not in (0x00D, 0x00E, 0x00F, 0x016, 0x017, 0x01B, 0x01D, 0x01E, 0x01F):
        GENERAL.setdefault(i, "B")          # casa de telhado vermelho do tileset General
# Metatiles a partir de 0x200 sao do tileset SECUNDARIO, que muda de mapa para mapa: as entradas >= 0x200 da tabela
# acima foram conferidas nos tilesets da Route 1 (EverGrande) e de Dawnmere (Petalburg) e so valem para eles.
SECONDARY_TABLE_TILESETS = {"gTileset_EverGrande", "gTileset_Petalburg"}
SECONDARY_BUILDINGS = range(0x200, 0x400)   # nos secundarios destes mapas, metatiles bloqueados = construcoes

# --- construcoes: modelo do HGSS sobre a planta do GBA -----------------------------------------------------------------
# Modelos com textura propria (NARC a/0/4/0); caixa (x0, x1, z0) em tiles a partir do ponto do objeto; porta = modelo da
# porta e deslocamento (dx, dz, dy) medidos nos mapas do HGSS; dtile = tile D (porta de verdade) a partir do objeto.
MODELOS = {
    0x13A: dict(nome="mst_okl (laboratorio de Pallet)", x0=-3.375, x1=3.875, z0=-2.125, porta=(0x0F, 0.0, 1.219, 0.16), dtile=(0, 1.5)),
    0x139: dict(nome="mst_rdh (casa de Pallet)", x0=-2.875, x1=3.125, z0=-2.375, porta=(0x136, -0.375, 1.219, 0.16), dtile=(-1, 1.5)),
    0x14: dict(nome="wk_hhouse (casa de New Bark)", x0=-2.875, x1=3.125, z0=-2.375, porta=(0x18, -0.375, 1.089, 0.0), dtile=(-1, 1.5)),
    0x16: dict(nome="wk_h01 (casa de New Bark)", x0=-2.25, x1=2.5, z0=-1.625, porta=(0x19, 0.126, 0.739, 0.07), dtile=(-0.5, 0.875)),
    0x25: dict(nome="yo_h01 (casa de Cherrygrove)", x0=-2.188, x1=2.5, z0=-1.625, porta=(0x32, 0.125, 0.731, 0.04), dtile=(-0.5, 1.0)),
    0x26: dict(nome="yo_h02 (casa de Cherrygrove)", x0=-2.188, x1=2.5, z0=-1.625, porta=(0x32, 0.12, 0.719, 0.04), dtile=(-0.5, 1.0)),
    0x29: dict(nome="kn_h01 (casa de Kanto)", x0=-2.188, x1=2.5, z0=-1.625, porta=(0x18, 0.113, 0.763, 0.062), dtile=(-0.5, 1.0)),
    0x27: dict(nome="fs (Poke Mart)", x0=-2.125, x1=3.633, z0=-1.812, porta=(0x0F, -0.558, 0.757, 0.0), dtile=(-0.5, 1.0)),
    0x28: dict(nome="pc (Centro Pokemon)", x0=-2.625, x1=3.0, z0=-2.0, porta=(0x0F, 0.0, 1.608, 0.0), dtile=(0, 1.5)),
    # area 7 (Olivine; lista de construcoes 6), para Breezeport
    0x6D: dict(nome="as_h01 (casa de Olivine)", x0=-2.14, x1=2.56, z0=-1.91, porta=(0x72, 0.197, 0.464, -0.09), dtile=(-0.5, 0.875)),
    0x66: dict(nome="tn_h01 (casa de Cianwood)", x0=-2.12, x1=2.5, z0=-1.62, porta=(0x67, 0.12, 0.719, 0.165), dtile=(-0.5, 1.0)),
    0x69: dict(nome="tn_photo (estudio de Cianwood)", x0=-2.0, x1=3.0, z0=-1.62, porta=(0x74, 0.12, 0.719, 0.165), dtile=(-0.5, 1.0)),
    0x6F: dict(nome="as_gym (ginasio de Olivine)", x0=-3.6, x1=3.76, z0=-2.5, porta=(0x10, 0.0, 1.312, 0.0), dtile=(0, 1.5)),
    0x6E: dict(nome="as_toudai (farol de Olivine)", x0=-3.53, x1=4.57, z0=-3.64, porta=None, dtile=(0, 0)),
    0x76: dict(nome="as_restaurant (restaurante de Olivine)", x0=-2.28, x1=2.52, z0=-2.03, porta=(0x78, 0.137, 0.316, 0.0), dtile=(-0.5, 1.0)),
    0x71: dict(nome="r39_naya (galpao da fazenda da Route 39)", x0=-1.83, x1=2.27, z0=-1.57, porta=None, dtile=(0, 0)),
    0x73: dict(nome="as_bench (banco com toldo do cais de Olivine)", x0=-2.0, x1=2.5, z0=-1.28, porta=None, dtile=(0, 0)),
    0x2D: dict(nome="hw_gym (ginasio de Azalea, de madeira)", x0=-3.6, x1=3.76, z0=-2.5,
               porta=(0x0F, 0.0, 1.312, 0.0), dtile=(0, 1.5)),
    # area 5 (Goldenrod; lista de construcoes 4), para Ferralia: caixa medida nos vertices do modelo; porta e tile do warp
    # medidos no Goldenrod do HGSS (objetos dos blocos 38-43 x warps da zona 073_T25)
    0x4C: dict(nome="ko_depart (loja de departamentos de Goldenrod)", x0=-2.6, x1=3.16, z0=-2.35,
               porta=(0x0F, 0.0, 2.0, 0.0), dtile=(0, 2.0)),
    0x4B: dict(nome="ko_cycle (bicicletaria)", x0=-2.38, x1=2.86, z0=-1.0, porta=(0x0F, 0.0, 1.349, 0.102), dtile=(0, 1.5)),
    0x4D: dict(nome="ko_flower (floricultura)", x0=-2.0, x1=2.5, z0=-1.78, porta=(0x0F, -0.503, 0.578, 0.032), dtile=(-0.5, 1.0)),
    0x4E: dict(nome="ko_funsui (fonte)", x0=-1.67, x1=1.67, z0=-1.67, porta=None, dtile=(0, 0)),
    0x4F: dict(nome="ko_game (cassino)", x0=-3.36, x1=3.81, z0=-2.0, porta=(0x0F, 0.0, 1.418, 0.095), dtile=(0, 1.5)),
    0x50: dict(nome="ko_gym (ginasio de Goldenrod)", x0=-3.6, x1=3.76, z0=-2.5, porta=(0x10, 0.0, 1.312, 0.0), dtile=(0, 1.5)),
    0x51: dict(nome="ko_h01 (casa de Goldenrod)", x0=-1.67, x1=2.08, z0=-1.35, porta=(0x5E, 0.176, 0.624, 0.0), dtile=(-0.5, 1.0)),
    0x57: dict(nome="ko_seimei (casa do avaliador de nomes)", x0=-2.33, x1=2.7, z0=-1.99, porta=None, dtile=(0, 1.0)),
    0x58: dict(nome="ko_station (estacao do Magnet Train)", x0=-3.67, x1=5.5, z0=-2.35,
               porta=(0x0F, -1.005, 2.313, 0.122), dtile=(-1.0, 2.69)),
    0x65: dict(nome="ko_h03x (predio de Goldenrod, sem entrada)", x0=-2.43, x1=2.89, z0=-1.94, porta=None, dtile=(0, 0)),
    # Route 4 (30/11): caixa do modelo (cabecalho do nsbmd, ~92 unidades por tile, calibrado em ko_h01/ko_cycle)
    0xA5: dict(nome="r34_educate (galpao da Route 34)", x0=-3.36, x1=4.03, z0=-2.55, porta=None, dtile=(0, 0)),
    # Tradepost (30/11): caixas do cabecalho do nsbmd; portas e dtile medidos no Vermilion e no Saffron do HGSS (objetos
    # dos blocos 126-129 e 133-136 x warps das zonas 051_T06 e 056_T11)
    0xD7: dict(nome="kbc_h01 (casa de Vermilion)", x0=-1.41, x1=1.77, z0=-1.15, porta=(0xDD, 0.125, 0.781, 0.0), dtile=(-0.5, 1.1875)),
    0x100: dict(nome="ybc_lnr (estacao do Magnet Train de Saffron)", x0=-6.43, x1=3.21, z0=-2.87, porta=(0x104, 0.625, 2.004, 0.0), dtile=(0.0625, 2.25)),
    # Pillarton (01/12): o ginasio de Vermilion como os outros ginasios do HGSS (porta medida: objeto 219 x warp
    # T06GYM0101); o terminal do porto de Vermilion (porta 222 a 2,135 do objeto) como a usina
    0xDB: dict(nome="kbc_gym (ginasio de Vermilion)", x0=-3.6, x1=3.76, z0=-2.5, porta=(0x10, 0.0, 1.405, 0.0), dtile=(0, 1.5)),
    0xDA: dict(nome="kbc_port (terminal do porto de Vermilion)", x0=-3.0, x1=3.2, z0=-2.4, porta=None, dtile=(0, 2.6)),
    # Serenia (01/12): area 13 (Cerulean; lista de construcoes 12). Caixas do cabecalho do nsbmd (a casa pela mesma
    # escala do kbc_h01, que bate; o ginasio tem a caixa do de Vermilion e fica com a dos outros ginasios); portas e
    # dtile medidos no Cerulean do HGSS (objetos dos blocos 141-144 x warps da zona T04)
    0x114: dict(nome="hd_h01 (casa de Cerulean)", x0=-1.37, x1=1.55, z0=-1.24, porta=(0x11E, 0.19, 0.62, 0.0), dtile=(-0.5, 1.0)),
    # (09/12) a Liga: modelos do Indigo Plateau (area 10, lista 9), medidos no bloco 115 (objetos x warps da zona T10):
    # o predio em (16.5, 4.75) com a porta pke_door1 em (17.25, 8.44, y +0.12) e o warp em (16, 8); colisao nas colunas
    # 11-21, linhas 1-8. O pke_gate (16, 16): pilares nas colunas 12-13 e 19-20, linhas 15-18 (usa pos, sem porta)
    0x92: dict(nome="pke_league (Liga Pokemon do Indigo Plateau)", x0=-5.5, x1=5.5, z0=-3.75, porta=(0x95, 0.75, 3.69, 0.12),
               dtile=(0, 3.75)),
    0x93: dict(nome="pke_gate (portal do caminho do Indigo Plateau)", x0=-4.0, x1=5.0, z0=-1.0, porta=None, dtile=(0, 0)),
    0x122: dict(nome="kn_chika (entrada do Underground de Kanto; caixa do nsbmd)", x0=-2.0, x1=2.25, z0=-1.5, porta=None,
                dtile=(-0.5, 1.0)),   # (09/12) dtile medido no HGSS (bloco 153 x warp da R05); a Route 9 usa pos
    0x11C: dict(nome="hd_gym (ginasio de Cerulean)", x0=-3.6, x1=3.76, z0=-2.5, porta=(0x10, 0.0, 1.4, 0.0), dtile=(0, 1.5)),
    # Horizon (01/12): area 15 (Celadon; lista de construcoes 14). Caixas do cabecalho do nsbmd (escala do kbc_h01:
    # ~505 unidades por tile); portas e dtile medidos no Celadon do HGSS (objetos dos blocos 170-173 x warps da zona
    # 052_T07); o ginasio fica com a caixa dos outros ginasios (o cabecalho e o mesmo do de Cerulean)
    0xF5: dict(nome="ta_gym (ginasio de Celadon)", x0=-3.6, x1=3.76, z0=-2.5, porta=(0x10, 0.0, 1.405, 0.0), dtile=(0, 1.5)),
    0xF4: dict(nome="ta_mansion (Celadon Mansion)", x0=-4.55, x1=5.08, z0=-3.77, porta=(0x0F, 1.505, 1.258, 0.12),
               dtile=(1.5, 1.688)),
    0xF2: dict(nome="ta_depart (loja de departamentos de Celadon)", x0=-2.64, x1=3.11, z0=-1.97,
               porta=(0x0F, 0.005, 1.945, 0.12), dtile=(0, 2.0)),
    0x102: dict(nome="ybc_mmc (casa grande de Saffron)", x0=-2.63, x1=3.29, z0=-2.14, porta=(0x103, 0.245, 0.594, 0.0), dtile=(-0.625, 1.0)),
    # Voltara (03/12): area 12 (Saffron; lista de construcoes 11). Portas e dtile medidos no Saffron do HGSS (objetos
    # dos blocos 133-136 x warps da zona 056_T11); as caixas do cabecalho do nsbmd nao seguem uma escala so nesta
    # lista, entao a largura vem do espacamento das fileiras de Saffron (ybc_h01-h03 a cada 4 tiles, ybc_h04 a cada 5)
    0xFA: dict(nome="ya_gym (ginasio de Saffron)", x0=-3.6, x1=3.76, z0=-2.5, porta=(0x10, 0.0, 1.405, 0.0), dtile=(0, 1.5)),
    0xFB: dict(nome="ybc_h01 (casa de Saffron)", x0=-1.6, x1=2.0, z0=-1.3, porta=(0x103, 0.119, 0.719, 0.0), dtile=(-0.438, 1.0)),
    0xFE: dict(nome="ybc_h04 (predio alto de Saffron, sem entrada)", x0=-2.4, x1=2.4, z0=-2.0, porta=None, dtile=(0, 0)),
    0x101: dict(nome="ybc_slf (Silph Co. de Saffron)", x0=-4.2, x1=4.6, z0=-3.16, porta=(0x105, 0.0, 3.187, 0.0),
                dtile=(-0.5, 3.125)),
    # (23/12) casas de portao por fora (diretor: a saida de Ferralia para a Route 4 era uma seta encostada nas arvores,
    # "erro crasso"). Caixas do cabecalho do nsbmd; posicao medida nos blocos do HGSS: gate_b na Route 31 (bloco 9,
    # objeto (3, 14): paredes nas colunas x-3..x+2, linhas z-3..z+2; portas 0x6C/0x6D andaveis nas colunas x-4 e x+3,
    # linhas z-1 e z), kn_gate_b igual na Route 7 (bloco 169); gate_a na saida norte de Goldenrod (bloco 39, objeto
    # (7, 2,5): paredes nas colunas x-3..x+2, porta sul 0x6E nas colunas x-1 e x, linha z+2,5). As tres ja estao nas
    # listas de construcoes que usamos (gate_a/gate_b na 4 e na 6, kn_gate_b na 12 e na 14; texturas ja no conjunto)
    0x23: dict(nome="gate_a (casa de portao norte-sul, saida de Goldenrod para a Route 35)", x0=-3.0, x1=3.25, z0=-4.26,
               porta=None, dtile=(0, 3.0)),
    0x24: dict(nome="gate_b (casa de portao leste-oeste, Route 31 / Violet)", x0=-3.75, x1=3.75, z0=-2.75, porta=None,
               dtile=(0, 3.25)),
    0xF7: dict(nome="kn_gate_b (casa de portao leste-oeste de Kanto, Route 7 / Saffron)", x0=-3.75, x1=3.75, z0=-2.75,
               porta=None, dtile=(0, 3.25)),
}
# Por mapa: retangulo da construcao no GBA (x0, y0, x1, y1, inclusivo, coordenadas do mapa do GBA), modelo, tile da porta
# no DS (= warp do GBA, salvo quando o modelo nao deixa) e se a porta e de verdade (warp) ou decorativa; "ajustes" sao
# tiles trocados para acompanhar a porta (letra, altura). A colisao e a uniao da planta do GBA com a do modelo.
CONSTRUCOES = {
    "Dawnmere": [
        dict(rect=(10, 4, 16, 8), modelo=0x13A, porta=(13, 8), warp=True, altura=2, regra=False,     # regra: o diretor deixou de lado (23/12)
             nota="laboratorio do Prof. Alex: o unico laboratorio do HGSS que cabe na planta do GBA (colunas 10-16) tem a "
                  "porta no centro, 1 tile a oeste do warp do GBA (14,8); a escada vai junto (14,9 -> 13,9)",
             ajustes=[((13, 9), "=", "r"), ((14, 9), "=", "r"), ((15, 9), "S", "2")]),
        # (20/12, V06 do diretor) a escada tem 2 tiles (13 e 14): o caminho de baixo tem 3 de largura e o (14,9) ja era
        # andavel para o (14,10) (o DS nao bloqueia desnivel); no nivel 2 ele saia como um degrau de penhasco cortando o
        # caminho bem diante da porta, que o jogador atravessava descendo
        dict(rect=(19, 12, 23, 16), modelo=0x14, porta=(20, 16), warp=True, altura=1, nota="casa do warp MAYS_HOUSE"),
        dict(rect=(1, 7, 4, 9), modelo=0x16, porta=(2, 9), warp=True, altura=1, nota="casa do warp BRENDANS_HOUSE"),
        dict(rect=(6, 19, 10, 23), modelo=0x25, porta=(8, 23), warp=False, altura=1, nota="casa sem porta no GBA"),
        dict(rect=(18, 19, 22, 23), modelo=0x26, porta=(20, 23), warp=False, altura=1, nota="casa sem porta no GBA"),
    ],
    "Harvestvale": [
        dict(rect=(2, 17, 7, 21), modelo=0x2D, porta=(5, 21), warp=True, altura=1,
             nota="ginasio do Nevard (warp do GBA): o de Azalea; o de Celadon (Kanto) ficava sem textura na area 2"),
        dict(rect=(11, 18, 14, 21), modelo=0x28, porta=(12, 21), warp=True, altura=1, nota="Centro Pokemon"),
        dict(rect=(22, 29, 25, 31), modelo=0x27, porta=(23, 31), warp=True, altura=1, nota="Poke Mart"),
        dict(rect=(15, 9, 20, 11), modelo=0x14, porta=(17, 11), warp=True, altura=1, nota="casa (OLDALE_TOWN_HOUSE1)"),
        dict(rect=(20, 15, 23, 18), modelo=0x29, porta=(21, 18), warp=True, altura=1, nota="casa (OLDALE_TOWN_HOUSE2)"),
        # diretor, 25/11: "bancadas invisiveis a sudoeste da cidade": as barracas, o armazem e o celeiro do GBA tinham
        # so colisao; recebem modelos da area 7 que cabem na lista 0 (VRAM pequena)
        dict(rect=(3, 29, 4, 31), modelo=0x73, pos=(4.5, 30.6), porta=None, warp=False, altura=1, nota="barraca do mercado"),
        dict(rect=(7, 29, 8, 31), modelo=0x73, pos=(8.5, 30.6), porta=None, warp=False, altura=1, nota="barraca do mercado",
             # o balcao das duas (x 99,3 a 107,6 no mundo, linha 31) nao tem parede no modelo oficial: fecha aqui
             ajustes=[((x, 30), "B", "1") for x in range(3, 10)] + [((x, 31), "B", "1") for x in range(2, 11)]),
        dict(rect=(12, 29, 14, 32), modelo=0x71, pos=(13.7, 31.0), porta=None, warp=False, altura=1, nota="armazem"),
        dict(rect=(30, 6, 32, 7), modelo=0x71, pos=(31.3, 7.8), porta=None, warp=False, altura=1, nota="celeiro",
             abertos=[(32, 9)]),                                 # (28/12) quina da frente, sem nada a vista
    ],
    "Route2": [
        dict(rect=(13, 33, 16, 36), modelo=0x25, porta=(14, 36), warp=False, altura=1,
             nota="casa de porta trancada (Palm280_DoorLocked na porta)"),
    ],
    "Brisa": [
        dict(rect=(13, 14, 16, 16), modelo=0x27, porta=(14, 16), warp=True, altura=1, nota="Poke Mart"),
        dict(rect=(22, 14, 25, 16), modelo=0x28, porta=(23, 16), warp=True, altura=1, nota="Centro Pokemon"),
        dict(rect=(3, 21, 6, 24), modelo=0x6D, porta=(4, 24), warp=True, altura=1, nota="casa (LILYCOVE_CITY_HOUSE1)"),
        dict(rect=(14, 21, 17, 24), modelo=0x6D, porta=(15, 24), warp=True, altura=1, nota="casa (LILYCOVE_CITY_HOUSE2)"),
        # (23/12) as duas de baixo 1 tile ao sul (no GBA, portas em y 30): o telhado tapava o jogador na saida das de cima
        dict(rect=(3, 28, 6, 31), mudou=True, modelo=0x6D, porta=(4, 31), warp=True, altura=1, nota="casa (LILYCOVE_CITY_HOUSE3)"),
        dict(rect=(14, 28, 17, 31), mudou=True, modelo=0x6D, porta=(15, 31), warp=False, altura=1, nota="casa (LILYCOVE_CITY_HOUSE4)"),
        dict(rect=(63, 21, 66, 24), modelo=0x66, porta=(64, 24), warp=False, altura=1, nota="casa (DEWFORD_TOWN_HOUSE2)"),
        dict(rect=(63, 27, 66, 30), modelo=0x66, porta=(64, 30), warp=False, altura=1, nota="casa do esquecedor de golpes"),
        dict(rect=(44, 21, 50, 27), modelo=0x6F, porta=(47, 27), warp=True, altura=1,
             nota="teatro (PALM_TEATRO): o predio grande da area 7 com a porta no centro, como no GBA"),
        dict(rect=(52, 25, 57, 33), modelo=0x69, porta=(56, 33), warp=False, altura=1,
             nota="loja de departamentos (decorativa: decisao do diretor 24/11, nao existe no jogo); nenhum modelo da area 7 tem o tamanho dela"),
        dict(rect=(60, 39, 66, 43), modelo=0x76, porta=(63, 43), warp=False, altura=1, nota="casa de praia (sem warp no GBA)"),
        # (23/12) 4,5 tiles a oeste e meio ao sul, na mesma ponta de areia: a torre tapava o faroleiro (64,46), o caminho ate
        # ele e a casa de praia
        dict(rect=(57, 49, 63, 54), mudou=True, abertos=[(58, 42), (61, 42)],   # dos lados da ponta da torre: visto no emulador
             ajustes=[((56, y), "=", "1") for y in range(51, 55)],    # areia sob a parede oeste (era agua): 1 coluna
             modelo=0x6E, pos=(60.0, 51.5), porta=None, warp=False, altura=1,
             nota="farol (decisao do diretor 24/11: o farol de Olivine; o GBA nao tem farol): na ponta de areia abaixo do "
                  "faroleiro (64,46) e da casa dele, decorativo, sem entrada"),
    ],
    # Ferralia (PalmFerralia), header de Goldenrod (T25, area 5): os modelos nativos da area; o warp do GBA vai para o
    # interior de Goldenrod que faz o mesmo papel (eventos_gba.py)
    "Ferralia": [
        # (23/12, fiscal de terreno S7) os trilhos do GBA (70-71, 26 e 32) eram dois buracos andaveis no muro de arvores
        # da borda leste: o jogador entrava na mata e aparecia o nome de Harvestvale. Viram arvore, como o resto do muro
        dict(rect=(70, 26, 71, 32), modelo=None, porta=None, warp=False, altura=4, nota="buracos no muro de arvores -> arvore",
             ajustes=[((x, y), "T", "4") for x in (70, 71) for y in (26, 32)]),
        # (23/12) altura das plantas = a do chao da vila (1 + ALTURA_BASE 3 = 4; a altura aqui e absoluta, como na Passway
        # e no Storm). Com altura=1 cada construcao ficava num buraco 3 niveis abaixo da calcada, cercado de paredao
        # ("barranco" atras e dos lados dos predios); no GBA as plantas ficam no chao da vila
        dict(rect=(24, 4, 33, 12), modelo=0x58, porta=(28, 12), warp=True, altura=4, nota="estacao (PALM_STATION_FERRALIA)",
             # (25,6): warp sem uso guardado no telhado (eventos_gba); fica bloqueado
             ajustes=[((29, 12), "D", "4"), ((25, 6), "B", "4")]),
        dict(rect=(60, 4, 68, 8), modelo=0x4F, porta=(64, 8), warp=False, altura=4, nota="predio de porta trancada"),
        dict(rect=(3, 5, 9, 12), modelo=0x4C, porta=(5, 12), warp=True, altura=4, nota="predio alto (RUSTBORO_CITY_FLAT2_1F)"),
        dict(rect=(10, 8, 14, 11), modelo=0x51, porta=(12, 11), warp=True, altura=4, nota="casa (RUSTBORO_CITY_HOUSE1)"),
        dict(rect=(53, 5, 56, 11), modelo=0x65, pos=(55.0, 8.5), porta=None, warp=False, altura=4, nota="predio alto sem porta"),
        dict(rect=(18, 7, 22, 10), modelo=0x4D, porta=(20, 10), warp=False, altura=4, nota="casa de porta trancada"),
        dict(rect=(35, 8, 39, 11), modelo=0x51, porta=(37, 11), warp=True, altura=4, nota="casa (RUSTBORO_CITY_HOUSE2)"),
        dict(rect=(46, 8, 51, 12), modelo=0x50, porta=(49, 12), warp=True, altura=4,
             nota="ginasio (MAUVILLE_CITY_GYM); fechado por gatilho ate o patio de cargas"),
        dict(rect=(43, 21, 49, 25), modelo=0x57, porta=(46, 25), warp=False, altura=4, nota="predio de porta trancada"),
        dict(rect=(19, 22, 22, 24), modelo=0x28, porta=(20, 24), warp=True, altura=4, nota="Centro Pokemon"),
        dict(rect=(35, 22, 38, 24), modelo=0x27, porta=(36, 24), warp=True, altura=4, nota="Poke Mart"),
        dict(rect=(51, 22, 56, 25), modelo=0x4B, porta=(53, 25), warp=False, altura=4, nota="predio de porta trancada"),
        dict(rect=(4, 23, 12, 27), modelo=0x4F, porta=(8, 27), warp=True, altura=4, nota="predio (RUSTBORO_CITY_FLAT1_1F)"),
        dict(rect=(27, 28, 29, 30), modelo=0x4E, pos=(28.5, 29.5), porta=None, warp=False, altura=4, nota="fonte da praca"),
        dict(rect=(43, 31, 46, 37), modelo=0x65, pos=(45.0, 34.5), porta=None, warp=False, altura=4, nota="predio alto sem porta"),
        dict(rect=(48, 31, 51, 37), modelo=0x65, pos=(50.0, 34.5), porta=None, warp=False, altura=4, nota="predio alto sem porta"),
        dict(rect=(53, 31, 56, 37), modelo=0x65, pos=(55.0, 34.5), porta=None, warp=False, altura=4, nota="predio alto sem porta"),
        dict(rect=(4, 33, 8, 36), modelo=0x51, porta=(6, 36), warp=False, altura=4, nota="casa de porta trancada"),
        dict(rect=(10, 33, 14, 36), modelo=0x51, porta=(12, 36), warp=False, altura=4, nota="casa de porta trancada"),
        dict(rect=(19, 43, 25, 47), modelo=0x4B, porta=(22, 47), warp=False, altura=4, nota="predio de porta trancada"),
        dict(rect=(4, 44, 9, 47), modelo=0x4D, porta=(6, 47), warp=False, altura=4, nota="casa de porta trancada"),
        dict(rect=(30, 44, 34, 47), modelo=0x51, porta=(32, 47), warp=False, altura=4, nota="casa de porta trancada"),
        dict(rect=(46, 44, 50, 47), modelo=0x51, porta=(48, 47), warp=True, altura=4, nota="casa (RUSTBORO_CITY_HOUSE3)"),
        dict(rect=(52, 44, 56, 47), modelo=0x4D, porta=(54, 47), warp=False, altura=4, nota="casa de porta trancada"),
        dict(rect=(61, 44, 66, 47), modelo=0x57, porta=(63, 47), warp=False, altura=4, nota="predio de porta trancada"),
    ],
    "Route3": [
        dict(rect=(18, 58, 21, 61), modelo=0x6D, porta=(19, 61), warp=False, altura=1,
             nota="casa da praia de porta trancada (Palm280_DoorLocked na porta), a mesma casa azul de Breezeport"),
    ],
    "Tradepost": [
        # estacao (PALM_STATION_TRADEPOST): a de Saffron, com a porta um tile a direita da do GBA (14,7) para o predio
        # (porta no terco direito do modelo) caber na planta
        dict(rect=(10, 3, 18, 7), modelo=0x100, porta=(15, 7), warp=True, altura=1, nota="estacao (PALM_STATION_TRADEPOST)"),
        dict(rect=(20, 4, 24, 7), modelo=0xD7, porta=(22, 7), warp=True, altura=1, nota="casa (VERDANTURF_TOWN_HOUSE)"),
        dict(rect=(33, 4, 37, 7), modelo=0xD7, porta=(35, 7), warp=False, altura=1, nota="quiosque de porta trancada"),
        dict(rect=(12, 12, 15, 14), modelo=0x28, porta=(13, 14), warp=True, altura=1, nota="Centro Pokemon"),
        dict(rect=(19, 12, 22, 14), modelo=0x27, porta=(20, 14), warp=True, altura=1, nota="Poke Mart"),
        # sede da Associacao de comercio (porta trancada, Palm111_AssociationSign): a casa grande de Saffron cabe nas 5
        # linhas do GBA; as colunas que sobram da planta viram calcada
        dict(rect=(13, 24, 18, 28), modelo=0x102, porta=(15, 28), warp=False, altura=1, nota="sede da Associacao, porta trancada",
             ajustes=[((x, y), "=", "1") for x in (11, 12, 19) for y in range(24, 29)]),
        dict(rect=(24, 25, 28, 28), modelo=0xD7, porta=(26, 28), warp=True, altura=1, nota="casa do relembrador de golpes"),
        # fonte da praca (3x3 no GBA): o modelo de fonte do HGSS (ko_funsui, 7,5 tiles) nao cabe; vira um espelho d'agua
        dict(rect=(22, 19, 24, 21), modelo=None, porta=None, warp=False, altura=1, nota="fonte -> espelho d'agua",
             ajustes=[((x, y), "~", "1") for x in range(22, 25) for y in range(19, 22)]),
    ],
    "Pillarton": [
        # usina da represa (porta trancada, Palm280_DoorLocked em 47,7): o terminal do porto de Vermilion
        dict(rect=(44, 3, 50, 7), modelo=0xDA, porta=(47, 7), warp=False, altura=2, nota="usina, porta trancada",
             abertos=[(43, 7), (51, 7)],     # (24/12, testador) quinas da frente: chao limpo, a parede recua ali
             limpar=((43, 3, 51, 7), "=")),
        # (23/12) 1 tile ao sul do GBA: o telhado tapava o pe da escada da represa (10-11, 11), passagem obrigatoria
        dict(rect=(9, 15, 12, 17), mudou=True, modelo=0x28, porta=(10, 17), warp=True, altura=1, nota="Centro Pokemon"),
        dict(rect=(16, 14, 19, 16), modelo=0x27, porta=(17, 16), warp=True, altura=1, nota="Poke Mart"),
        # ginasio (FORTREE_CITY_GYM): fechado ate a agua voltar (a porta 43,18 e um gatilho na etapa 2)
        dict(rect=(40, 14, 45, 18), modelo=0xDB, porta=(43, 18), warp=True, altura=1, nota="ginasio do Tchum"),
        # predio alto de apartamentos (porta trancada em 4,28): a loja de departamentos de Goldenrod (5 das 8 linhas)
        dict(rect=(2, 24, 7, 28), modelo=0x4C, porta=(4, 28), warp=False, altura=1, nota="predio alto, porta trancada",
             limpar=((2, 21, 8, 28), "=")),
        dict(rect=(13, 32, 16, 34), modelo=0xD7, porta=(14, 34), warp=True, altura=1, nota="casa (LAVARIDGE_TOWN_HOUSE)",
             limpar=((12, 31, 16, 34), "=")),
        dict(rect=(34, 32, 37, 34), modelo=0xD7, porta=(35, 34), warp=False, altura=1, nota="casa de porta trancada",
             limpar=((33, 31, 37, 34), "=")),
        dict(rect=(45, 32, 48, 34), modelo=0xD7, porta=(46, 34), warp=False, altura=1, nota="casa de porta trancada",
             limpar=((44, 31, 48, 34), "=")),
        # (as valvulas da represa, 16,6; 26,6; 36,6, sao placas no GBA e ganham a placa do HGSS como as outras: o
        # HGSS nao tem modelo de valvula)
    ],
    "Serenia": [
        dict(rect=(5, 14, 8, 17), modelo=0x28, porta=(6, 17), warp=True, altura=1, nota="Centro Pokemon"),
        dict(rect=(11, 14, 14, 17), modelo=0x27, porta=(12, 17), warp=True, altura=1, nota="Poke Mart"),
        # ginasio da Jade (PALM_JADE_GYM): o de Cerulean
        dict(rect=(30, 14, 35, 18), modelo=0x11C, porta=(33, 18), warp=True, altura=1, nota="ginasio da Jade",
             limpar=((30, 14, 35, 18), "=")),
        dict(rect=(6, 27, 9, 30), modelo=0x114, porta=(7, 30), warp=True, altura=1, nota="casa (FORTREE_CITY_HOUSE1)"),
        dict(rect=(14, 27, 17, 30), modelo=0x114, porta=(15, 30), warp=True, altura=1, nota="casa (FORTREE_CITY_HOUSE2)"),
        dict(rect=(30, 27, 33, 30), modelo=0x114, porta=(31, 30), warp=True, altura=1, nota="casa (FORTREE_CITY_HOUSE3)"),
        # tanque de pedra no alto da cidade: a borda fica bloqueada, o meio vira agua
        dict(rect=(19, 3, 22, 5), modelo=None, porta=None, warp=False, altura=1, nota="tanque de pedra -> agua",
             ajustes=[((x, y), "~", "1") for x in range(19, 23) for y in range(3, 6)]),
    ],
    "Horizon": [
        # estacao de controle do lago (PALM_LAKE_STATION): a loja de departamentos de Celadon, o unico predio da lista
        # 14 com a largura da planta do GBA (7 colunas) e porta no meio; a porta leva ao Rocket Hideout B1F (etapa 2);
        # o gatilho na frente dela devolve o jogador ate a Chelsia
        dict(rect=(2, 11, 8, 15), modelo=0xF2, porta=(5, 15), warp=True, altura=1, nota="estacao do lago"),
        dict(rect=(6, 25, 9, 28), modelo=0x28, porta=(7, 28), warp=True, altura=1, nota="Centro Pokemon"),
        dict(rect=(13, 26, 16, 28), modelo=0x27, porta=(14, 28), warp=True, altura=1, nota="Poke Mart"),
        dict(rect=(36, 24, 42, 29), modelo=0xF5, porta=(39, 29), warp=True, altura=1, nota="ginasio da Chelsia"),
        dict(rect=(5, 33, 8, 36), modelo=0x29, porta=(6, 36), warp=True, altura=1, nota="casa (MOSSDEEP_CITY_HOUSE1)"),
        dict(rect=(12, 33, 15, 36), modelo=0x29, porta=(13, 36), warp=True, altura=1, nota="casa (MOSSDEEP_CITY_HOUSE3)"),
        dict(rect=(46, 25, 49, 28), modelo=0x29, porta=(47, 28), warp=True, altura=1, nota="casa (MOSSDEEP_CITY_HOUSE4)"),
        # Star Pavilion: a Celadon Mansion (a porta fica atras de um patamar, como no GBA, onde a escada desce da porta
        # ate a linha 12); o GBA tem dois tiles de porta (46 e 47, 9): a do modelo e a 47. O gatilho na frente
        # devolve o jogador ate o lago (etapa 3: a porta leva a Celadon Mansion 1F)
        dict(rect=(42, 4, 51, 9), modelo=0xF4, porta=(47, 9), warp=True, altura=1, nota="Star Pavilion",
             ajustes=[((49, 9), ".", "1")]),        # ao lado da porta: sem uma tira de 1 tile entre dois caminhos
    ],
    "Passway": [
        # (24/12) a casa de portao R43R0101 por fora, no alto da escada (gate_a: 6 linhas de fundo). Planta fixa: atras dela e
        # a costa alta, e a regra dos predios fecharia a linha 202, por onde sai quem salvou surfando
        dict(rect=(15, 0, 20, 4), modelo=0x23, pos=(18, 2.5), porta=None, warp=False, altura=5, regra=False,
             ajustes=[((x, 5), "B", "5") for x in (15, 16, 19, 20)],
             nota="casa de portao (gate_a, R43R0101) para a Storm Trail"),
        # (23/12) plantas na altura do chao da vila (4), como em Ferralia: com altura=1 ficavam em buracos com paredao
        # (02/12) os modelos da lista 14 (Celadon, area 15), como em Horizon: Centro, Mart e a casa de Kanto
        dict(rect=(4, 13, 7, 16), modelo=0x28, porta=(5, 16), warp=True, altura=4, nota="Centro Pokemon"),
        dict(rect=(10, 13, 13, 16), modelo=0x27, porta=(11, 16), warp=True, altura=4, nota="Poke Mart"),
        dict(rect=(22, 12, 25, 15), modelo=0x29, porta=(23, 15), warp=True, altura=4, nota="casa (PACIFIDLOG_TOWN_HOUSE1)"),
        dict(rect=(22, 21, 25, 24), modelo=0x29, porta=(23, 24), warp=True, altura=4, nota="casa (SOOTOPOLIS_CITY_HOUSE7)"),
        dict(rect=(4, 20, 7, 23), modelo=0x29, porta=(5, 23), warp=True, altura=4, nota="casa (PACIFIDLOG_TOWN_HOUSE4)"),
        # (23/12) a casa de portao R07R0101 por fora (kn_gate_b), a leste, porta oeste no fim da estrada (setas '>' de
        # (35,18) e (35,19)); colunas 258-263 do desenho, linhas 220-225, na altura da vila
        # as arvores das 2 colunas junto da porta (acima e abaixo da estrada) tapavam a porta: viram grama
        dict(rect=(36, 16, 41, 21), modelo=0xF7, pos=(39, 19), porta=None, warp=False, altura=4,
             nota="casa de portao (kn_gate_b, R07R0101) para a Route 9",
             ajustes=[((x, y), ".", "4") for x in (34, 35) for y in (16, 17, 20, 21)]),
        # a fonte termal (tanque de pedra do tileset de Lavaridge): o HGSS nao tem modelo de fonte; vira agua, como o
        # tanque de Serenia. As placas da fonte (27,8; 28,8) ficam na borda de baixo. Os ajustes sao alturas absolutas:
        # 4, a do chao da vila (ALTURA_BASE)
        dict(rect=(25, 4, 30, 8), modelo=None, porta=None, warp=False, altura=4, nota="fonte termal -> agua",
             ajustes=[((x, y), "~", "4") for x in range(25, 31) for y in range(4, 9)]),
    ],
    "Route9": [
        # (23/12) a casa de portao R07R0101 por fora (kn_gate_b, o modelo da Route 7 de Kanto), a oeste, porta leste no
        # fim da estrada (setas '<' de (0,18) e (0,19)); colunas 170-175 do desenho, linhas 48-53
        # as arvores das 2 colunas junto da porta (acima e abaixo da estrada) tapavam a porta: viram grama, como na Route 4
        dict(rect=(-6, 16, -1, 21), modelo=0xF7, pos=(-3, 19), porta=None, warp=False, altura=1,
             nota="casa de portao (kn_gate_b, R07R0101) para a Passway",
             ajustes=[((x, y), ".", "1") for x in (0, 1) for y in (16, 17, 20, 21)]),
        # (02/12) a subestacao (Palm190_SubstationDoor: porta trancada, so a placa da porta). A planta do GBA tem 5x5 e
        # o HGSS nao tem subestacao: entra a entrada do Underground de Kanto (kn_chika, lista 12 da area 13), 4,25x2,9,
        # encostada na linha de baixo da planta; as duas linhas de cima (as maquinas do telhado no GBA) viram grama
        dict(rect=(34, 22, 38, 24), modelo=0x122, pos=(36.4, 23.6), porta=None, warp=False, altura=1,
             nota="subestacao de porta trancada (Palm190_SubstationDoor)", limpar=((34, 20, 38, 21), ".")),
    ],
    "Voltara": [
        # (03/12) dois escritorios no alto (portas trancadas, Palm280_DoorLocked em 25,6 e 36,6): o predio alto de
        # Saffron (5 tiles) em cada um; o resto da planta do GBA vira calcada
        dict(rect=(23, 3, 27, 6), modelo=0xFE, pos=(25.5, 5.0), porta=None, warp=False, altura=1,
             nota="escritorio de porta trancada", limpar=((22, 2, 28, 6), "=")),
        dict(rect=(35, 3, 39, 6), modelo=0xFE, pos=(37.0, 5.0), porta=None, warp=False, altura=1,
             nota="escritorio de porta trancada", limpar=((34, 3, 39, 6), "=")),
        # estacao (PALM_STATION_VOLTARA): a de Saffron, com a porta um tile a direita da do GBA (26,17), como em
        # Tradepost; o Hoc (27,18) fica na frente da porta ate FLAG_HT_VOLTARA_DONE. (03/12, etapa 4) a porta vira warp:
        # leva ao terminal do porto de Olivine (P01R0101), que faz o papel do saguao da estacao
        dict(rect=(22, 13, 30, 17), modelo=0x100, porta=(27, 17), warp=True, altura=1, nota="estacao (PALM_STATION_VOLTARA)"),
        # Data Center (PALM_DATA_CENTER, porta dupla 48-49,16): a Silph Co. de Saffron, a unica torre de porta dupla do
        # HGSS, com a porta nos mesmos tiles do GBA; as duas linhas de cima da planta viram calcada. Aberta na etapa 2
        # (03/12): os dois tiles da porta levam ao saguao da Silph (T11R0701)
        dict(rect=(44, 10, 53, 15), modelo=0x101, porta=(48, 16), warp=True, altura=1,
             nota="Data Center (porta dupla)", limpar=((44, 8, 53, 9), "="),
             ajustes=[((49, 16), "D", "1")]),
        dict(rect=(8, 23, 11, 25), modelo=0x28, porta=(9, 25), warp=True, altura=1, nota="Centro Pokemon"),
        dict(rect=(14, 23, 17, 25), modelo=0x27, porta=(15, 25), warp=True, altura=1, nota="Poke Mart"),
        # ginasio do Hoc: aberto na etapa 3 (03/12), leva ao ginasio de Saffron (T11GYM0101); ate FLAG_HT_VOLTARA_DONE
        # o gatilho do tile da frente (41,31) devolve o jogador (no GBA, a porta fica fechada pelo metatile)
        dict(rect=(38, 26, 43, 30), modelo=0xFA, porta=(41, 30), warp=True, altura=1, nota="ginasio do Hoc"),
        dict(rect=(53, 23, 56, 29), modelo=0xFE, pos=(55.0, 27.5), porta=None, warp=False, altura=1,
             nota="predio alto de apartamentos, sem porta"),
        # predio grande de apartamentos (porta trancada em 4,38): a casa grande de Saffron na frente (com a porta) e o
        # predio alto atras, nas 8 linhas da planta do GBA
        dict(rect=(2, 31, 8, 34), modelo=0xFE, pos=(5.5, 33.0), porta=None, warp=False, altura=1,
             nota="predio grande de apartamentos (fundos)"),
        dict(rect=(2, 35, 8, 38), modelo=0x102, porta=(4, 38), warp=False, altura=1,
             nota="predio grande de apartamentos, porta trancada"),
        dict(rect=(14, 32, 18, 35), modelo=0xFB, porta=(16, 35), warp=True, altura=1, nota="casa (PALM_VOLTARA_HOUSE1)"),
        dict(rect=(21, 32, 25, 35), modelo=0x102, porta=(23, 35), warp=True, altura=1, nota="casa (PALM_VOLTARA_HOUSE2)"),
    ],
    "Tidemouth": [
        # (03/12) header de Cinnabar (area 18, lista de construcoes 17, a mesma da Route 10): o Centro e o Mart sao da
        # lista; os outros modelos entram nela pelo land.json (modelos_area)
        # motel (PALM_TIDEMOUTH_MOTEL = LilycoveCity_CoveLilyMotel_1F, porta 7,13): a casa grande de Saffron, da largura
        # da planta do GBA (colunas 6-11), com a porta no mesmo tile
        dict(rect=(6, 9, 11, 13), modelo=0x102, porta=(7, 13), warp=True, altura=1, nota="motel"),
        dict(rect=(20, 11, 23, 14), modelo=0x28, porta=(21, 14), warp=True, altura=1, nota="Centro Pokemon"),
        dict(rect=(26, 12, 29, 14), modelo=0x27, porta=(27, 14), warp=True, altura=1, nota="Poke Mart"),
        # Grand Hotel (PALM_GRAND_HOTEL, porta 44,16): a loja de departamentos de Celadon (predio alto de porta no meio),
        # com a porta no tile do GBA; as colunas 40-41 da planta viram grama. Fechado ate FLAG_HT_TIDEMOUTH_COMPLEX_DONE
        # (o gatilho Palm270_HotelClosed em 44,17 devolve o jogador)
        dict(rect=(42, 8, 45, 15), modelo=0xF2, porta=(44, 16), warp=True, altura=1, nota="Grand Hotel",
             limpar=((40, 8, 41, 16), ".")),
        # ginasio da Nami (PALM_NAMI_GYM, porta dupla 18-19,24): o ginasio de Vermilion, com a porta no tile da esquerda;
        # o da direita fica parede. Trancado na etapa 1 (Palm201_GymLock em 18,25)
        dict(rect=(14, 19, 23, 24), modelo=0xDB, porta=(18, 24), warp=True, altura=1, nota="ginasio da Nami"),
        dict(rect=(4, 24, 7, 27), modelo=0xD7, porta=(5, 27), warp=True, altura=1, nota="casa (SOOTOPOLIS_CITY_HOUSE2)"),
        dict(rect=(44, 22, 47, 25), modelo=0xD7, porta=(45, 25), warp=True, altura=1, nota="casa (SOOTOPOLIS_CITY_HOUSE4)"),
        # terminal do porto: sem warp no GBA (Palm201_PortLock em 33,37 e a placa Palm280_Terminal em 33,36): o terminal
        # do porto de Vermilion, com a porta decorativa no tile do GBA
        dict(rect=(30, 31, 36, 36), modelo=0xDA, porta=(33, 36), warp=False, altura=1, nota="terminal do porto, sem warp",
             abertos=[(29, 30), (37, 30), (29, 36), (37, 36)]),  # (28/12) quinas: so 3 ou 4 pixels do beiral caem no tile
    ],
    "Route11": [
        # (09/12) o tunel da Liga (warp 9,7 -> League Island; placa Palm210_SignCave em 11,8): o HGSS nao tem modelo de
        # boca de caverna (as cavernas sao parte do terreno dos blocos originais); entra a entrada do Underground de
        # Kanto (kn_chika, a escada coberta que desce para o tunel), encostada no paredao, com a porta no tile do GBA.
        # Porta medida no HGSS: objeto 0x122 do bloco 153 (1307; 184,5) x warp da zona R05 (1306, 185)
        dict(rect=(8, 5, 11, 6), modelo=0x122, porta=(9, 7), warp=True, altura=2, nota="tunel da Liga (kn_chika)"),
    ],
    # (09/12) a ilha da Liga: o predio da Liga do Indigo Plateau (pke_league, area 10, lista 9) no lugar do do GBA, com a
    # porta no tile do warp (18,5); a saida do tunel da Route 11 (boca de caverna 0x0A7 em 18,27) com o kn_chika, como na
    # Route 11; os arcos laranja com o portal do caminho do Plateau (pke_gate, que no HGSS tambem fica nos degraus do
    # caminho): o de cima sobre a escada (x 15-21, y 11-14), o de baixo no plano (x 24-28, y 19-22). Os pilares do
    # pke_gate tem 2 tiles (colunas x-4..x-3 e x+3..x+4 do ponto do objeto, linhas z-1..z+2, medidos no bloco 115)
    "Liga": [
        dict(rect=(13, 0, 23, 5), modelo=0x92, porta=(18, 5), warp=True, altura=3, nota="Liga Pokemon (pke_league)"),
        dict(rect=(17, 25, 20, 26), modelo=0x122, porta=(18, 27), warp=True, altura=1, nota="saida do tunel (kn_chika)"),
        dict(rect=(14, 11, 15, 14), modelo=0x93, pos=(18.0, 12.0), porta=None, warp=False, altura=2, regra=False,   # pilares como no HeartGold
             ajustes=[((x, y), "B", "3" if y < 14 else "2") for x in (14, 15, 21, 22) for y in range(11, 15)]
             + [((15, 13), "T", "3"), ((21, 13), "T", "3")],     # (28/12) ao pe dos pilares: arbusto onde nao havia nada a vista
             nota="portal de cima (pke_gate; pilares no nivel do lado de cada linha)"),
        dict(rect=(22, 19, 23, 22), modelo=0x93, pos=(26.0, 20.0), porta=None, warp=False, altura=2, regra=False,   # pilares como no HeartGold
             ajustes=[((x, y), "B", "2") for x in (29, 30) for y in range(19, 23)]
             + [((22, 19), "T", "2"), ((23, 21), "T", "2"), ((29, 21), "T", "2")], nota="portal de baixo (pke_gate)"),
    ],
    # (17/12, Cap. 12 etapa 1b) Storm Ridge: a cabana da Joy (PALM_STORM_CABIN, o posto medico da Liga, porta 13,37) e
    # a casa de telhado vermelho do tileset General no GBA: a casa de Kanto (kn_h01, a das casas da Passway e de
    # Horizon), acrescentada a lista 9 com a porta (land.json). Altura: a do chao da encosta de baixo (nivel 1 + 3)
    "StormRidge": [
        dict(rect=(12, 34, 15, 37), modelo=0x29, porta=(13, 37), warp=True, altura=4, nota="cabana da Joy (kn_h01)"),
    ],
    # (24/12) a mesma casa vista da trilha: porta norte (19-20,45); o predio fica na mata ao sul. As 4 linhas atras da parede do
    # fundo ficam bloqueadas (o telhado esconde o jogador), como no parque da Ferralia nova
    "StormTrail": [
        # (25/12) meio tile mais ao sul: a porta fica a 6,5 tiles do modelo, como na Route 35 do HeartGold (la os portoes tem de
        # 5 a 6,5), e quem sai aparece 78% em vez de 47% por cima do telhado
        dict(rect=(17, 46, 22, 54), modelo=0x23, pos=(20, 52), porta=None, warp=False, altura=1,
             nota="casa de portao (gate_a, R43R0101) para a Passway"),
    ],
    # Storm Summit: a boca da caverna do Steven (warp 7,13, metatile 0x0A7 no paredao de baixo do topo). (24/12, aprovado em
    # 23/12: "Pontes de madeira e boca de caverna") no lugar da fachada do Underground de Kanto (kn_chika, com cara de estacao),
    # a boca oficial, que no HeartGold faz parte do terreno (mapa_grade.BOCA), com o mesmo warp e o codigo de colisao dela (0x6E,
    # 'u'). A boca tem quase 2 tiles de altura e o paredao so 1: atras dela sobe um morrinho de pedra de mais um nivel
    # (x 5-9, linhas 10-12), como o segundo nivel das grutas originais. A entrada do modelo antigo ja bloqueava 8 desses tiles
    "StormSummit": [
        dict(modelo=None, nota="boca da caverna (peca de terreno cavehole)",
             ajustes=[((x, y), "#", "9" if y == 11 and 6 <= x <= 8 else "8") for y in (10, 11, 12) for x in range(5, 10)] +
                     [((x, 13), "#", "7") for x in (6, 8, 9)] + [((7, 13), "u", "7")]),
    ],
    "Route4": [
        # (23/12) a casa de portao R31R0101 por fora, a oeste, com a porta leste no fim da estrada (as setas '<' de
        # (0,16) e (0,17) ficam na porta; o portao fica no enchimento, colunas 6-11 do desenho, linhas 494-499)
        dict(rect=(-6, 14, -1, 19), modelo=0x24, pos=(-3, 17), porta=None, warp=False, altura=1,
             nota="casa de portao (gate_b, R31R0101) para Ferralia"),
        # o galpao do comerciante (Palm110_Trader: "this old shed"), porta trancada no GBA (Palm280_DoorLocked em 7,15)
        dict(rect=(3, 11, 11, 15), modelo=0xA5, pos=(7.2, 13.4), porta=None, warp=False, altura=1,
             abertos=[(3, 15), (10, 15)],                        # (28/12) as duas quinas da frente, sem nada a vista
             nota="galpao de porta trancada (Palm280_DoorLocked)"),
    ],
    "Route1": [
        dict(rect=(4, 17, 10, 20), modelo=0x14, porta=(5, 20), warp=False, altura=1,
             nota="casa da horta (porta decorativa no GBA, sem warp); a casa de Pallet (mst_rdh), de telhado vermelho, "
                  "ficou sem textura: a lista de construcoes da area so tem VRAM para mais dois modelos"),
    ],
}
# lista de construcoes 0 (area 2: os headers de Dawnmere, Route 1 e Harvestvale), pelo land.json: entram o laboratorio
# de Pallet, o ginasio de Celadon e as portas deles; sai o wk_labo de New Bark (sem uso com Dawnmere original). A VRAM
# das texturas da lista tem limite: 53 248 bytes funcionaram, ~55 600 nao (o ultimo modelo ficou sem textura).
# As portas dos modelos de fora (0x137 de Pallet, 0x10 de ginasio) ficavam sem textura na area 2: os dois usam a
# porta p_door (0x0F), nativa da area (a do Centro e do Mart), da mesma largura.
MODELOS_NOVOS_NA_AREA = [0x13A, 0x2D, 0x71, 0x73]

# Redesenhos pedidos pelo diretor sobre a conversao fiel (retangulo no mapa do GBA, regra)
REDESENHO = {
    # (24/12) cume: as tres linhas do fundo, sem nada, viram mata (atras do paredao do topo); sem isso o mar de Breezeport aparecia no alto da tela
    "StormSummit": [((0, 0, 23, 2), "mata")],
    # (24/12) alto da escada: as pontas da mata que a casa de portao cortava, e as duas pedras soltas, sem degrau, viram chao
    "Passway": [((14, 0, 15, 1), "chao"), ((20, 0, 21, 1), "chao"), ((10, 0, 10, 1), "chao"), ((23, 0, 23, 1), "chao")],
    # 25/11: "Remocao desse lago no final da rota 1... substituir por outro layout, com flores, matinhos": a lagoa do
    # sudoeste e os canais da saida sul viram campo; a agua que encosta em terra vira flor, o miolo vira mato alto
    # 23/12 (pontes de madeira e estrada continua ate Harvestvale): ver PONTES e ESTRADAS
    "Route1": [((0, 38, 23, 52), "lago_para_campo"), ((19, 33, 23, 36), "ponte")],
    # (24/12) margens do rio na ultima linha do mundo: chao que bloqueava sem nada a vista vira arvore
    "Route4": [((29, 16, 34, 17), "ponte"), ((28, 31, 28, 31), "arvore"), ((35, 31, 35, 31), "arvore")],
    "Tradepost": [((28, 20, 31, 21), "ponte")],
    # (24/12) com Surf dava para subir do mar direto no alto dos barrancos por falhas da mata de borda.
    # A (3,0) fica: so da no planalto fechado (3-21, 0-4), vazio, e fechada prenderia quem salvou la
    "Route11": [((23, 0, 23, 0), "arvore"), ((0, 14, 0, 14), "arvore")],
    "Pillarton": [((26, 21, 29, 22), "ponte"), ((26, 33, 29, 34), "ponte")],
    # 23/12, segunda leva (diretor: "pode"): as quatro travessias da Route 5 e a do rio da Route 12
    "Route5": [((16, 10, 17, 13), "ponte"), ((22, 26, 25, 27), "ponte"), ((8, 29, 11, 30), "ponte"),
               ((18, 35, 19, 38), "ponte")],
    "Route12": [((15, 14, 18, 15), "ponte")],
}
# Estrada redesenhada (linha: primeira e ultima coluna), so sobre grama e flor: a colisao e o mato alto nao mudam.
# Route 1: ao sul da ponte a estrada do GBA sumia no campo e so voltava em (8-10,48), na porta de Harvestvale; agora
# contorna o canteiro grande de mato pelo lado de cima, em 3 tiles de largura (2 na faixa de cima), e emenda la.
ESTRADAS = {"Route1": {38: (19, 23), 39: (12, 22), 40: (11, 19), 41: (11, 13), 42: (8, 13), 43: (8, 12),
                       **{y: (8, 10) for y in range(44, 48)}}}


def redesenhar(key, tiles, w, h):
    for (x0, y0, x1, y1), regra in REDESENHO.get(key, []):
        if regra == "lago_para_campo":
            agua = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if tiles[y * w + x] == "~"}
            for x, y in agua:
                borda = any((x + dx, y + dy) not in agua for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                            if 0 <= x + dx < w and 0 <= y + dy < h)
                tiles[y * w + x] = "f" if borda else "e"
        elif regra == "arvore":                             # chao na ultima linha do mundo: bloqueava sem nada a vista
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    assert tiles[y * w + x] == ".", (key, x, y); tiles[y * w + x] = "T"
        elif regra in ("mata", "chao"):
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    tiles[y * w + x] = "T" if regra == "mata" else "."
        elif regra == "ponte":
            # tabuado do GBA sobre o rio -> ponte de tabuas do HGSS (mapa_grade.pontes): '=' vira 'p'; os cantos
            # bloqueados ('#', o guarda-corpo do GBA) viram 'P' e a cerca da margem entra 1 tile na ponte ('c')
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    c = tiles[y * w + x]
                    assert c in "=#", (key, x, y, c)
                    tiles[y * w + x] = "p" if c == "=" else "P"
            for y in (y0 - 1, y1 + 1):
                for x in range(x0, x1 + 1):
                    if tiles[y * w + x] == "#":
                        tiles[y * w + x] = "c"
MODELOS_FORA_DA_AREA = [0x15]


PORTOES = {0x23, 0x24, 0xF7}      # casas de portao (podem ficar no enchimento, fora do retangulo do mapa)
PORTAO_FORA = set()


PLANTAS = []                     # construcoes carimbadas (para bloqueio_pelo_modelo)
BLOQUEIO_MUDOU = []              # (x, y, antes, depois, motivo, construcao) - relatorio da regra do modelo
COBERTURA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cobertura_construcoes.json")
COBERTURA_LIDA = {}
ANDA = set(".=f")                # chao que a regra pode bloquear atras do predio (mato alto e outros: so relatorio)
LIVRE = set(".=fevp<>^_")        # andavel para a busca de caminho
RECANTO = 40                     # maior recanto vazio atras de predio que pode ficar fechado (tiles)
RECANTOS_FECHADOS = set()
# (24/12) passagem escondida que fecha mesmo com mais de RECANTO tiles do outro lado: nao leva a lugar nenhum. Voltara: o vao
# entre o trem e a estacao (17 a 34% do jogador a vista) so ia ao patio vazio do trem e a outra placa da mesma porta
# trancada, que se le em (36,6)
FECHA_MESMO = {("Voltara", 26, 7), ("Voltara", 27, 7)}
EVENTO_MUDOU = [("Dawnmere", (23, 10), (27, 10))]      # como no eventos_gba.py
PLANTA_MUDOU = set()             # tiles de construcao que saiu do lugar numa versao ja entregue (mudou=True): saida de save
ABERTOS = set()                  # tiles que a regra acha tapados e no emulador o jogador aparece ("abertos")
PLACA_BLOQUEADA = set()          # placas em tile andavel do GBA, bloqueadas em build_global
FIXOS = set()                    # tiles bloqueados postos a mao nos "ajustes" (pilares, fundo de caverna)


def _cobertura():
    if not COBERTURA_LIDA:
        for k, v in json.load(open(COBERTURA)).items():
            COBERTURA_LIDA[k] = {q if q == "base" else int(q): {(t[0], t[1]): t[2] if len(t) > 2 else 0 for t in l} for q, l in v.items()}
    return COBERTURA_LIDA


def ponto_do_objeto(c):
    """ponto do modelo, em coordenadas de borda de tile do mapa do GBA"""
    if c.get("pos"):
        return c["pos"]
    dt = MODELOS[c["modelo"]]["dtile"]
    return c["porta"][0] + 0.5 - dt[0], c["porta"][1] + 0.5 - dt[1]


def _livres(grid):
    return {(x, y) for y, l in enumerate(grid) for x, c in enumerate(l) if c in LIVRE}


VIZ4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _corta(livres, t):
    """tirar o tile t do chao livre separa o que? Devolve as partes que ficam separadas da maior (listas de tiles); []
    se nada se separa. A busca cresce por todos os lados ao mesmo tempo e para quando eles se encontram."""
    ini = [(t[0] + dx, t[1] + dy) for dx, dy in VIZ4 if (t[0] + dx, t[1] + dy) in livres]
    if len(ini) < 2:
        return []
    dono = {q: i for i, q in enumerate(ini)}; pai = list(range(len(ini)))
    def raiz(i):
        while pai[i] != i:
            i = pai[i]
        return i
    filas = [collections.deque([q]) for q in ini]
    while len({raiz(i) for i in range(len(ini))}) > 1:
        vivos = {raiz(i) for i in range(len(ini)) if filas[i]}
        if len(vivos) <= 1:                              # os outros lados acabaram: estao separados
            r = vivos.pop() if vivos else raiz(0)
            partes = collections.defaultdict(list)
            for q, i in dono.items():
                if raiz(i) != r:
                    partes[raiz(i)].append(q)
            return list(partes.values())
        for i in range(len(ini)):
            for _ in range(min(len(filas[i]), 64)):
                x, y = filas[i].popleft()
                for dx, dy in VIZ4:
                    q = (x + dx, y + dy)
                    if q == t or q not in livres:
                        continue
                    if q in dono:
                        pai[raiz(dono[q])] = raiz(i)
                    else:
                        dono[q] = i; filas[i].append(q)
    return []


def bloqueio_pelo_modelo(report, grid, alt, owner, pessoas, gatilhos, eventos):
    """(23/12, diretor: "block invisivel"; testador: jogador todo tapado atras dos predios) O bloqueio de cada
    construcao segue o modelo do HeartGold (cobertura_construcoes.json, de perfis_construcoes.py; construcao com
    regra=False fica como esta):
      - da planta do GBA, fica bloqueado o tile debaixo das paredes do modelo ou onde o jogador sumiria atras dele; o
        resto vira o chao em volta (caminho ou grama, pela maioria dos vizinhos fora da planta), andavel;
      - fora da planta: tile andavel debaixo das paredes do modelo, ou onde o jogador sumiria, fica bloqueado (do mais
        tapado para o mais visivel), salvo se separar o chao de um lado do outro ou tirar o acesso a um evento. Um
        recanto sem saida, sem evento, porta nem mato, de ate RECANTO tiles, pode ficar fechado.
    Nenhuma passagem nova: a fileira que ligaria duas areas separadas (personagens e gatilhos do GBA contam como parede)
    continua bloqueada, com um arbusto a vista. A porta, o 'limpar' e os 'ajustes' de cada construcao nao mudam. Roda sobre o desenho
    inteiro pronto, para as passagens contarem tambem pelos mapas vizinhos."""
    perf = _cobertura()
    obs = [p for p in PLANTAS if p["regra"]]
    for p in obs:
        k = f"{p['modelo']}:{round(p['X'] % 1, 3):g}:{round(p['Z'] % 1, 3):g}"
        assert k in perf, (p["mapa"], p["nota"], k, "sem cobertura: rode perfis_construcoes.py ROM_HEARTGOLD")
        p["cob"], p["cx"], p["cz"] = perf[k], math.floor(p["X"]), math.floor(p["Z"])
    por_mapa = collections.defaultdict(list)
    for p in obs:
        por_mapa[p["mapa"]].append(p)
    com_borda = {(report[k]["origem"][0] + x, report[k]["origem"][1] + y) for k, l in BORDAS.items() for x, y, _ in l}
    portas = {p["porta"] for p in obs if p["porta"]}
    plantas = {t: p for p in obs for t in p["planta"]}
    fixos = FIXOS | {t for p in PLANTAS if not p["regra"] for t in p["planta"]}

    def bloqueia(x, y, donos):
        """(motivo, construcao, % do corpo que aparece)"""
        if (x, y) in ABERTOS:
            return None, None, 100
        pior = (None, None, 100)
        for p in donos:
            d = (x - p["cx"], y - p["cz"]); a = alt[y][x]
            dy = (int(a) - p["h"]) if a != "r" else 0
            if dy == 0 and d in p["cob"]["base"]:
                return "base", p, 0
            v = p["cob"].get(dy, {}).get(d)
            if v is not None and v < pior[2]:
                pior = ("escondido", p, v)
        return pior

    # 1) libera a planta que o modelo nao cobre e os bloqueios soltos de tileset secundario sem modelo (degraus, parapeitos
    # e pontas que o GBA desenhava e o DS nao desenha)
    dono_de = lambda t: plantas[t]["nota"] if t in plantas else "bloqueio sem modelo"
    soltar = set()
    for y, l in enumerate(grid):
        for x, c in enumerate(l):
            t = (x, y); p = plantas.get(t); k = owner[y][x]
            if c != "B" or k in (None, "Ferralia") or t in portas or (p and p["mapa"] != k) or t in fixos \
                    or (not p and t in eventos - pessoas):
                continue
            if bloqueia(x, y, por_mapa[k])[0] is None:
                soltar.add(t)
    area, tam = {}, collections.Counter()
    chao = _livres(grid) - pessoas - gatilhos            # personagem e gatilho contam como parede: nada de rodear a cena
    for n, t in enumerate(sorted(chao)):
        if t in area:
            continue
        area[t] = n; pilha = [t]
        while pilha:
            x, y = pilha.pop(); tam[n] += 1
            for dx, dy in VIZ4:
                q = (x + dx, y + dy)
                if q in chao and q not in area:
                    area[q] = n; pilha.append(q)
    # canto fechado minusculo e sem evento nao e "outra area"
    com_evento = {area.get((x + dx, y + dy)) for x, y in eventos for dx, dy in VIZ4 + ((0, 0),)}
    miudas = {n for n, k in tam.items() if k <= 6 and n not in com_evento}
    area = {t: n for t, n in area.items() if n not in miudas}
    # a partir da maior area em volta, tile a tile: so fica a fileira que separa uma area da outra
    ordem = sorted({area[q] for t in soltar for q in ((t[0] + dx, t[1] + dy) for dx, dy in VIZ4) if q in area},
                   key=lambda n: -tam[n])
    falta = set(soltar)
    for n in ordem + [None]:
        fila = collections.deque(sorted(t for t in falta if n is None or any(area.get((t[0] + dx, t[1] + dy)) == n for dx, dy in VIZ4)))
        while fila:
            t = fila.popleft(); x, y = t
            if t not in falta:
                continue
            falta.discard(t)
            viz = [q for q in ((x + dx, y + dy) for dx, dy in VIZ4) if q in area]
            h = alt[y][x]
            if any("r" not in (alt[b][a], h) and alt[b][a] != h for a, b in viz):
                BLOQUEIO_MUDOU.append((x, y, "B", "B", "mantido: degrau para o chao em volta", dono_de(t)))
                continue
            if len({area[q] for q in viz}) > 1:
                grid[y][x] = "T"                         # aparece como arbusto, em vez de parede invisivel
                BLOQUEIO_MUDOU.append((x, y, "B", "T", "arbusto: ligaria areas separadas", dono_de(t)))
                continue
            viz4 = [(x + dx, y + dy) for dx, dy in VIZ4]
            if PLACA_BLOQUEADA & set(viz4) and not any(grid[b][a] in LIVRE or (a, b) in soltar for a, b in viz4):
                BLOQUEIO_MUDOU.append((x, y, "B", "B", "mantido: um tile so, que a placa fechou", dono_de(t)))
                continue
            area[t] = area[viz[0]] if viz else -len(area) - 1
            cont = collections.Counter(grid[y + dy][x + dx] for dx, dy in VIZ4 if (x + dx, y + dy) not in plantas)
            ch = "=" if cont["="] > cont["."] + cont["f"] else "."
            grid[y][x] = ch
            BLOQUEIO_MUDOU.append((x, y, "B", ch, "liberado: fora do modelo", dono_de(t)))
            fila.extend(q for q in ((x + dx, y + dy) for dx, dy in VIZ4) if q in falta)
    # 2) fora da planta: debaixo das paredes ou onde o jogador sumiria atras do predio
    cand = {}
    for p in obs:
        for dy, l in p["cob"].items():
            for dx, dz in l:
                x, y = p["cx"] + dx, p["cz"] + dz
                if (x, y) in cand or (x, y) in plantas or (x, y) in eventos or not (0 <= x < len(grid[0]) and 0 <= y < len(grid)) \
                        or grid[y][x] not in LIVRE:
                    continue
                m, dono, v = bloqueia(x, y, por_mapa[p["mapa"]])
                if m:
                    cand[(x, y)] = (v, m, dono)
    livres = _livres(grid) - pessoas; ORIG = {k: r["origem"] for k, r in report.items()}
    for (x, y), (v, m, dono) in sorted(cand.items(), key=lambda t: (t[1][0], -t[0][1], t[0][0])):
        c = grid[y][x]; por = None; partes = []
        if (x, y) in com_borda:                          # beirada com bloqueio de lado (BORDAS): precisa ficar andavel
            por = "beirada"
        elif c not in ANDA:
            por = f"tile '{c}'"
        else:
            partes = _corta(livres, (x, y))
            for q in partes:
                qs = set(q)
                perto = {(a + dx, b + dz) for a, b in q for dx, dz in VIZ4} & eventos
                perde = [e for e in perto if e in qs or not any(
                    n in livres and n not in qs and n != (x, y) for n in ((e[0] + dx, e[1] + dz) for dx, dz in VIZ4))]
                if len(q) > RECANTO or perde or any(grid[b][a] not in ".=f" for a, b in q):
                    por = None if (dono["mapa"], x - ORIG[dono["mapa"]][0], y - ORIG[dono["mapa"]][1]) in FECHA_MESMO else "passagem"
            if not por and any((x + dx, y + dz) in eventos and not any(
                    (x + dx + ex, y + dz + ez) in livres and (x + dx + ex, y + dz + ez) != (x, y)
                    for ex, ez in VIZ4) for dx, dz in VIZ4):
                por = "unico tile ao lado de um evento"
        if por:
            BLOQUEIO_MUDOU.append((x, y, c, c, f"{m} ({v}% a vista): mantido livre, {por}", dono["nota"]))
            continue
        novas = {t for q in partes for t in q if t in soltar}
        for a, b in novas:                               # sobra da planta que ficaria ilhada: continua bloqueada
            grid[b][a] = "B"; livres.discard((a, b))
        partes = [q for q in ([t for t in q if t not in novas] for q in partes) if q]
        for q in partes:                                 # recanto atras do predio: fica fechado (ninguem mais entra)
            RECANTOS_FECHADOS.update(q)
            BLOQUEIO_MUDOU.append((x, y, c, c, f"fecha um recanto vazio de {len(q)} tile(s)", dono["nota"]))
            if any(grid[b + dz][a + dx] == "~" for a, b in q for dx, dz in VIZ4):
                # na beira da agua o Surf ainda chegaria, e o ressalto de quem salvou ali o levaria para tras do predio
                for a, b in q:
                    BLOQUEIO_MUDOU.append((a, b, grid[b][a], "B", "bloqueado: recanto na beira da agua", dono["nota"]))
                    grid[b][a] = "B"; livres.discard((a, b))
        livres.discard((x, y))
        BLOQUEIO_MUDOU.append((x, y, c, "B", f"bloqueado: {m}", dono["nota"]))
        grid[y][x] = "B"; alt[y][x] = str(dono["h"])


def saidas_de_save(grid):
    """Quem salvou num tile que a regra dos predios passou a bloquear sai andando se o tile tiver um vizinho livre (o jogo
    so olha o tile de destino). No meio de uma area bloqueada maior, ou num recanto que ficou fechado, os tiles do caminho
    de saida ganham o comportamento de ressalto para fora (mapa_grade.SAIDA_SAVE): o jogador pula de dois em dois tiles
    ate o chao livre. So recebe o ressalto um tile cujo lado de dentro tambem e fechado, para ninguem entrar por ele.
    Devolve [(x, z, "PN")...] e os tiles que ficaram sem saida (tem de ser zero)."""
    W, H = len(grid[0]), len(grid)
    novos = {(r[0], r[1]) for r in BLOQUEIO_MUDOU if r[2] in LIVRE and r[3] == "B"} | PLANTA_MUDOU
    bolso = RECANTOS_FECHADOS - novos
    livre = lambda x, y: 0 <= x < W and 0 <= y < H and (x, y) not in bolso and grid[y][x] in LIVRE
    DIR = {"PN": (0, -1), "PL": (1, 0), "PO": (-1, 0), "PS": (0, 1)}
    parede = lambda t: 0 <= t[0] < W and 0 <= t[1] < H and grid[t[1]][t[0]] == "B"
    def resolve(grupo, todos, ordem):
        """todos = o grupo e a parede do predio encostada nele (serve de apoio para o pulo)"""
        marca, vai, falta = {}, {}, set(todos)
        while falta & grupo:
            achou = {}
            for t in falta:
                for d in ordem:
                    q = (t[0] + DIR[d][0], t[1] + DIR[d][1])
                    if livre(*q) or (q in bolso and q in vai):
                        achou[t] = (None, None if livre(*q) else q); break
            if not achou:
                for t in sorted(falta & grupo) + sorted(falta - grupo):
                    for d in ordem:
                        dx, dy = DIR[d]; n, l = (t[0] + dx, t[1] + dy), (t[0] + 2 * dx, t[1] + 2 * dy)
                        if n not in bolso and parede(n) and marca.get(n, d) == d and (livre(*l) or l in vai):
                            marca[n] = d; achou[t] = (n, None if livre(*l) else l); break
            if not achou:
                break
            vai.update(achou); falta -= set(achou)
        usa = {}
        for t in grupo & set(vai):                       # so as marcas dos caminhos de quem precisa sair
            while t:
                n, t = vai[t]
                if n:
                    usa[n] = marca[n]
        return usa, falta & grupo
    marca, presos, falta = {}, [], novos | bolso
    while falta:                                         # cada area fechada: a ordem de direcoes que solta todos os tiles
        grupo, pilha = set(), [min(falta)]
        while pilha:
            t = pilha.pop()
            if t in falta:
                falta.discard(t); grupo.add(t); pilha += [(t[0] + dx, t[1] + dy) for dx, dy in VIZ4]
        perto = {(x + dx, y + dy) for x, y in grupo for dx in range(-3, 4) for dy in range(-3, 4)}
        todos = grupo | {t for t in perto if parede(t)}
        m, f = min((resolve(grupo, todos, o) for o in itertools.permutations(DIR)), key=lambda r: (len(r[1]), len(r[0])))
        marca.update(m); presos += sorted(f)
    return [(x, y, d) for (x, y), d in sorted(marca.items(), key=lambda t: (t[0][1], t[0][0]))], presos


def construcoes(key, gx, gy, grid, alt):
    """Carimba as construcoes do mapa no desenho global; devolve as linhas de [objetos] e o relatorio."""
    objs, rel = [], []
    for c in CONSTRUCOES.get(key, []):
        if c["modelo"] is None:                          # so ajustes de tile (ex.: fonte do GBA que vira agua)
            for (x, y), ch, a in c.get("ajustes", []):
                grid[gy + y][gx + x] = ch; alt[gy + y][gx + x] = a
            rel.append({"modelo": None, "porta_ds": None, "warp": False, "nota": c["nota"]})
            continue
        M = MODELOS[c["modelo"]]
        ox, oz = ponto_do_objeto(c)
        px, pz = (None, None) if c.get("pos") else c["porta"]     # pos: construcao sem porta
        x0, y0, x1, y1 = c["rect"]
        cells = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
        if pz is not None:
            cells |= {(x, y) for x in range(int(ox + M["x0"]) - 1, int(ox + M["x1"]) + 2)
                      for y in range(int(oz + M["z0"]) - 1, pz + 1)
                      if ox + M["x0"] + 0.25 <= x + 0.5 <= ox + M["x1"] - 0.25 and y + 0.5 >= oz + M["z0"] - 0.25}
        h = str(c["altura"])
        for x, y in cells:
            if c.get("mudou"):
                PLANTA_MUDOU.add((gx + x, gy + y))
            grid[gy + y][gx + x] = "B"; alt[gy + y][gx + x] = h
            if c["modelo"] in PORTOES:
                PORTAO_FORA.add((gx + x, gy + y))
        if pz is not None:
            grid[gy + pz][gx + px] = "D" if c["warp"] else "B"
        if c.get("limpar"):                              # planta do GBA maior que o modelo: o resto vira chao
            (lx0, ly0, lx1, ly1), ch = c["limpar"]
            for y in range(ly0, ly1 + 1):
                for x in range(lx0, lx1 + 1):
                    if (x, y) not in cells and grid[gy + y][gx + x] == "B":
                        grid[gy + y][gx + x] = ch; alt[gy + y][gx + x] = h
        for (x, y), ch, a in c.get("ajustes", []):
            grid[gy + y][gx + x] = ch; alt[gy + y][gx + x] = a
            if ch == "B":
                FIXOS.add((gx + x, gy + y))
        ABERTOS.update((gx + x, gy + y) for x, y in c.get("abertos", ()))
        X, Z = gx + ox - 0.5, gy + oz - 0.5             # [objetos] usa indice de tile (o Land.obj soma 0,5)
        objs.append(f"{c['modelo']} {X:g} {Z:g} 0")
        PLANTAS.append(dict(mapa=key, modelo=c["modelo"], X=gx + ox, Z=gy + oz, h=int(c["altura"]), nota=c["nota"], regra=c.get("regra", True),
                            planta={(gx + x, gy + y) for x, y in cells},
                            porta=(gx + px, gy + pz) if pz is not None else None))
        if M["porta"]:
            dm, ddx, ddz, ddy = M["porta"]
            objs.append(f"{dm} {X + ddx:g} {Z + ddz:g} {ddy:g}")
        rel.append({"modelo": M["nome"], "porta_ds": (gx + px, gy + pz) if pz is not None else None, "warp": c["warp"],
                    "nota": c["nota"]})
    return objs, rel


MAPS = {"Dawnmere": ("LittlerootTown", 0, 0), "Route1": ("Route101", 34, 17), "Harvestvale": ("OldaleTown", 35, 70),
        "Route2": ("PalmRoute02", 35, 107),        # ligacoes do GBA: Route 2 abaixo de Harvestvale (deslocamento 0)
        "Brisa": ("PalmBrisa", 35, 155),           # e Breezeport abaixo da Route 2 (deslocamento 0)
        "Route3": ("PalmRoute03", -21, 135),       # Route 3 a oeste de Breezeport (ligacao "left", deslocamento -20)
        # (24/12) Ferralia saiu daqui: desenho proprio em ferralia_cidade.py, no canto sudeste do desenho (a versao do
        # GBA ficava em -37, 71, colada na Route 3 e em Harvestvale)
        # Route 4 e Tradepost (30/11): no GBA a Route 4 sai do lado leste de Ferralia, onde no desenho estao
        # Harvestvale e a Route 2 (as ligacoes do GBA nao formam um plano). Ficam no fundo do desenho, na coluna 0
        # (x 12 no desenho: a divisa Route 4 | Tradepost cai numa divisa de celula), com espaco ao norte para a
        # Route 5, Pillarton, Route 6, Serenia, Route 7 e Horizon nas posicoes das ligacoes do GBA. Ferralia liga a
        # Route 4 por uma casa de portao (warp), como os portoes do HGSS.
        "Route4": ("PalmRoute04", -50, 459),
        "Tradepost": ("PalmTradepost", 2, 459),    # a direita da Route 4 (ligacao "right", deslocamento 0)
        "Route5": ("PalmRoute05", 8, 407),         # acima de Tradepost (ligacao "up", deslocamento 6)
        "Pillarton": ("PalmPillarton", 4, 363),    # acima da Route 5 (ligacao "up", deslocamento -4)
        "Route6": ("PalmRoute06", 60, 363),        # a direita de Pillarton (ligacao "right", deslocamento 0)
        "Serenia": ("PalmSerenia", 114, 363),      # a direita da Route 6 (ligacao "right", deslocamento 0)
        "Route7": ("PalmRoute07", 132, 307),       # acima de Serenia (ligacao "up", deslocamento 18)
        "Horizon": ("PalmHorizon", 122, 263),      # acima da Route 7 (ligacao "up", deslocamento -10)
        "Route13": ("PalmRoute13", 168, 315),      # a direita da Route 7 (ligacao "right", deslocamento 8)
        "Route8": ("PalmRoute08", 158, 215),       # acima de Horizon (ligacao "up", deslocamento 36)
        "Passway": ("PalmPassway", 160, 183),      # acima da Route 8 (ligacao "up", deslocamento 2)
        # Route 9 (02/12): no GBA a direita da Passway (ligacao "right"), mas ali o desenho acaba (coluna 287) e a Route
        # 9 tem 48 colunas. Fica no alto do desenho, na area vazia acima de Brisa (colunas 176-223, linhas 32-67 do
        # desenho), com Voltara a direita dela (colunas 224-283, ligacao "right" do GBA). A Passway liga a Route 9 por
        # uma casa de portao (R07R0101), como Ferralia e a Route 4
        "Route9": ("PalmRoute09", 114, 11),
        # Voltara (03/12): a direita da Route 9 (ligacao "right", deslocamento 0): colunas 224-283, linhas 32-75
        "Voltara": ("PalmVoltara", 162, 11),
        # Route 10 (03/12): abaixo de Voltara (ligacao "down", deslocamento 12): colunas 236-273, linhas 76-135
        "Route10": ("PalmRoute10", 174, 55),
        # Tidemouth (03/12): abaixo da Route 10 (ligacao "down", deslocamento -12): colunas 224-287, linhas 136-183
        "Tidemouth": ("PalmTidemouth", 162, 115),
        # Route 11 (09/12): a esquerda de Tidemouth (ligacao "left", deslocamento 8): colunas 176-223, linhas 144-179
        "Route11": ("PalmRoute11", 114, 123),
        # Liga (09/12): a ilha da Liga (parte alta de Ever Grande, CORTE) nao liga a pe com nada (no GBA o tunel da
        # Route 11 sai nela por warp). Fica isolada na area vazia a oeste de Horizon: colunas 44-83, linhas 300-332, nas
        # celulas (1-2, 9-10), todas so dela (header MAP_T10). O predio da Liga sobe 2 linhas acima do mapa (298-299)
        "Liga": ("EverGrandeCity", -18, 279),
        # (24/12, aprovado em 23/12) trilha, crista e cume subiram 7 linhas, para a casa de portao caber na mata entre a trilha
        # e a Route 6, de onde se via a trilha: trilha 327-376, crista 281-326, cume 259-280. Sete e o que serve: a porta e a placa
        # da cabana (linha 37) e o tile da frente (38) ficam na mesma celula, e o cume nao encosta no mar de Breezeport. A
        # trilha inteira fica com o header dela (land.json, headers_celula). As linhas dos comentarios abaixo sao as de 17/12
        # Storm Trail (17/12, Cap. 12 etapa 1; CP-DS-12_PLANO.md): acima da Passway nao ha lugar (Tidemouth ocupa as
        # linhas de cima), entao a montanha vai para o bloco livre das celulas (3-4, 8-11), so enchimento. A trilha fica
        # nas colunas 104-143, linhas 334-383 (18 linhas na linha de celulas 10, o resto na 11; acaba na 383, sem
        # entrar na linha 12 de Pillarton/Route 6). A crista e o cume entram acima dela nas proximas etapas
        "StormTrail": ("PalmStormTrail", 42, 306),
        # (17/12, Cap. 12 etapa 1b) a crista acima da trilha (ligacao "up", deslocamento 0): colunas 104-139, linhas
        # 288-333 (celulas 3-4, 9 e 14 linhas da 10); o cume acima da crista (ligacao "up", deslocamento 6): colunas
        # 110-133, linhas 266-287 (so a linha de celulas 8)
        "StormRidge": ("PalmStormRidge", 42, 260),
        "StormSummit": ("PalmStormSummit", 48, 238),
        # Route 12 River Bend (18/12, rota opcional, etapa 1): a esquerda da Route 5 (ligacao "left" da Route 5,
        # deslocamento 15): colunas 30-69, linhas 443-472 (celulas 0-1 x 13-14, so enchimento ate aqui; as 6 colunas
        # do leste, 64-69, com a placa, caem nas celulas 2,13-2,14 da Route 5). A estrada das linhas 14-15 continua o
        # tabuado do braco oeste da Route 5 (linhas 29-30 dela, que o map.bin da Route 5 ja traz)
        "Route12": ("PalmRoute12", -32, 422)}
# Setas de warp (> leste, < oeste) no fim das estradas que levam a uma casa de portao (tile do mapa do GBA):
# Ferralia -> portao (R31R0101) -> Route 4, onde o GBA liga os dois mapas direto. Em Ferralia a seta fica na coluna 70:
# a 71 (x 96 do desenho) cai na celula da Route 2, e o warp do header de Ferralia nao vale la
# Bordas de penhasco fechadas como no GBA (21/12, autorizado pelo diretor): no GBA o passo entre o patamar (elevacao 4)
# e o chao (3) e bloqueado pela elevacao; no DS o jogador descia o penhasco desenhado. Cada tile andavel ganha o bloqueio
# so na direcao do degrau (mapa_grade.BORDA; o desenho nao muda). Dawnmere: patio do laboratorio, (9,9)<->(9,10) e
# (17,9)<->(18,9); dos dois lados, para nao descer nem subir. Depois (21/12) a beirada inteira do patio, so as arestas
# que o GBA fecha (andavel dos dois lados, elevacoes 4 e 3): linha 2 e 3, colunas 8-9 e 17-18, e (9-10, 9-10). Fica
# aberto o acesso normal: a escada (13,9)-(14,9) (o (13,9) e beirada no GBA, mas no DS a escada passou para ele)
_LAB = ([(x, 2, "S") for x in range(9, 18)] + [(9, 3, "NO")] + [(x, 3, "N") for x in range(10, 17)] + [(17, 3, "NL")] +
        [(8, y, "L") for y in range(3, 10)] + [(9, y, "O") for y in range(4, 9)] + [(9, 9, "SO"), (10, 9, "S")] +
        [(17, y, "L") for y in range(4, 10)] + [(18, y, "O") for y in range(3, 10)] + [(9, 10, "N"), (10, 10, "N")])
BORDAS = {"Dawnmere": _LAB}
SETAS = {"Route4": [(0, 16, "<"), (0, 17, "<")],
         # (02/12) Passway -> portao (R07R0101) -> Route 9: a estrada leste da vila e o comeco da Route 9
         "Passway": [(35, 18, ">"), (35, 19, ">"), (17, 5, "u"), (18, 5, "u")], "Route9": [(0, 18, "<"), (0, 19, "<")],
         # (17/12) Storm Trail <-> Passway: no GBA a trilha continua a Passway para o norte (ligacao "up", trilha x =
         # Passway x + 2), mas no desenho a trilha fica longe (acima da Passway esta o mar de Tidemouth). O diretor
         # escolheu passagem direta com a tela escurecendo, sem casa de portao: seta para o sul ('_', 0x65) no caminho
         # da trilha (19-20, 49) e seta para o norte ('^', 0x64) no alto da escada da Passway (17-18, 0), o mesmo
         # caminho do GBA; cada uma leva a outra (029_R28 e 377_R16R0301 em eventos_gba.py). O gatilho da escada da
         # Passway (17-18, 9) continua barrando a subida sem FLAG_HT_POSTGAME_DATA
         # (24/12, aprovado em 23/12) no lugar das setas, a casa de portao do HGSS (gate_a) nas duas pontas, com o portao do
         # Lake of Rage por dentro (R43R0101): porta sul na Passway ('u'), porta norte na trilha ('n'), logo abaixo da escada
         "StormTrail": [(19, 45, "n"), (20, 45, "n")]}
# direcao de cada seta (o tile seguinte nessa direcao vira arvore, para o passo esbarrar e disparar o warp)
SETA_PASSO = {">": (1, 0), "<": (-1, 0), "^": (0, -1), "_": (0, 1), "u": (0, -1), "n": (0, 1)}
# Bases de lampiao do GBA (auditoria de 25/11): viravam tile bloqueado sem modelo (um quadrado de grama no meio da
# calcada e uma parede invisivel). Recebem o poste de Olivine (as_light, 0xF8, acrescentado a lista 6 no land.json).
LAMPIOES = {"gTileset_Lilycove": {0x361, 0x364},          # 0x362 e topo de lampiao (andavel)
            "gTileset_Rustboro": {0x21A}}                  # Ferralia: base do poste (o topo 0x212 e andavel)
# Metatiles de tileset secundario com letra propria (a tabela GENERAL acima so vale para EverGrande/Petalburg):
# a cerca de ferro e os trilhos de madeira de Ferralia viravam construcao ('B', parede invisivel sem modelo)
SECUNDARIOS = {"gTileset_Rustboro": {0x2A7: "c", 0x2BE: "c", 0x319: "c", 0x352: "c", 0x35E: "c", 0x35F: "c", 0x360: "c"}}
# Modelo de placa por mapa (padrao board_b, 0x1E, a placa das areas de Johto). Nas areas de Kanto (headers de
# Vermilion, Saffron, Cerulean/Routes 9-10 e Celadon/Route 7) o board_b sai como uma caixa de correio vermelha (03/12:
# visto em Voltara, depois conferido nas placas ja entregues da Route 7, da Route 9 e da Passway): os blocos de Kanto
# usam o board_c (0x1F) como placa (4 em Vermilion, 3 em Saffron, 3 em Cerulean, 4 em Celadon). Voltara fica com as
# placas do proprio Saffron (objetos dos blocos 133-136): board_a na placa da cidade, board_c na da estacao e na do
# predio da empresa (a da Silph Co.), board_e na do ginasio
_KANTO = {"_": 0x1F}
PLACA_MODELO = {k: _KANTO for k in ("Tradepost", "Route5", "Pillarton", "Route6", "Serenia", "Route7", "Horizon",
                                    "Route13", "Route8", "Passway", "Route9",
                                    # (09/12, Route 11) a area 18 (Cinnabar, Routes 19 e 21) tambem: as placas da Route 10 e
                                    # de Tidemouth tinham ficado com o board_b (caixa de correio); a lista 17 tem o board_c
                                    "Route10", "Tidemouth", "Route11",
                                    # (09/12) a Liga: o Indigo Plateau usa o board_c (bloco 115, objeto 4)
                                    "Liga",
                                    # (17/12) Storm Mountain: headers da area 10 (lista 9), a mesma da Liga
                                    "StormRidge",
                                    # (18/12) Route 12: header da Route 12 de Kanto (area 14, lista 13, que tem o
                                    # board_c); a placa cai nas celulas da Route 5 (lista 10), tambem Kanto
                                    "Route12")}
# (24/12) Route 3: o board_b tambem sai como caixa de correio nessa area; placa de rota das Routes 38/39 (0x20, blocos 55, 56 e 62)
PLACA_MODELO["Route3"] = {"_": 0x20}
PLACA_MODELO["Voltara"] = {"_": 0x1D, "Palm191_StationSign": 0x1F, "Palm191_DataSign": 0x1F, "Palm191_GymSign": 0x21}
# (24/12, diretor: "pode") Regiao de Johto: a caixa de correio (board_b, 0x1E) fica so na casa do jogador e na dos vizinhos, como em
# New Bark. O resto segue o uso do HeartGold: 0x1D madeira (cidade e avisos ao ar livre), 0x20 placa de rota, 0x1F predio, 0x21 ginasio
PLACA_MODELO["Dawnmere"] = {"_": 0x1D, "Palm040_LabSign": 0x1F, "Palm040_HomeSign": 0x1E, "Palm040_NeighborSign": 0x1E}
PLACA_MODELO["Route1"] = PLACA_MODELO["Route2"] = {"_": 0x20}
PLACA_MODELO["Harvestvale"] = {"_": 0x1D, "Palm060_ClosedRoad": 0x20, "Palm060_KioskSign": 0x1F, "Palm060_GymSign": 0x21}
PLACA_MODELO["Route4"] = {"_": 0x20}        # rota da area de Goldenrod: tambem saia como caixa de correio
PLACA_MODELO["Brisa"] = {"_": 0x1D, "Palm090_TheaterSign": 0x1F, "Palm090_PalmPoster": 0x1F, "Palm090_EastSign": 0x20}
MODELO_LAMPIAO = {"gTileset_Lilycove": 0xF8,                  # as_light, o poste de Olivine
                  "gTileset_Rustboro": 0x5F}                  # ko_light, o poste de Goldenrod (Ferralia)
# (24/12, coordenador) Poste do GBA que no DS cobria a placa atras dele (o as_light tem 3 tiles de altura): (de, para, letra do
# tile de onde ele sai), locais. Breezeport: o cartaz da Team Palm (27,21). Route 2: a placa sul (17,40)
LAMPIAO_MOVIDO = {"Brisa": [((27, 23), (28, 23), "=")], "Route2": [((17, 43), (16, 43), "=")]}
ESCADAS = {0x0AF}                           # escada do GBA: rampa no DS (entre os vizinhos norte e sul)
# Recorte de um mapa do GBA (largura, altura a partir do canto de cima a esquerda). Ever Grande (09/12, a Liga): so a
# parte alta, a ilha da Liga do Hollowtide (o tunel da Route 11 sai nela; a parte baixa, Victory Road e Centro, nao
# tem acesso no GBA desde o Cap. 11). Linhas 0-32: a linha 32 e o paredao de baixo do largo do tunel
CORTE = {"EverGrandeCity": (40, 33)}
# Rampas por retangulo (tiles sem colisao), quando o mesmo metatile e escada num lugar e chao plano em outro. Liga: o
# arco laranja de cima (x 15-21, y 11-13) e a escada entre o largo da Liga e o patamar do meio (o paredao da linha 14
# so abre embaixo dele); o de baixo (x 24-28, y 19-21) fica no plano (as faixas das colunas 23 e 29 ligam os dois
# lados sem degrau). A escada branca (0x0CF, ao lado da 0x0AF) desce para o largo do tunel
# (23/12, terracos da Liga) a escada do arco de cima vai para a linha 14, a do paredao (como as escadas de pedra do HGSS:
# o degrau fica na fileira do penhasco, entre as bases dos pilares); embaixo do arco (linhas 11-13) o caminho e plano
RAMPAS = {"Liga": [(16, 14, 20, 14), (25, 26, 27, 26)],
          "StormRidge": [(17, 12, 18, 12)]}      # (24/12) a 2a fileira da escada curta (ESCADA_CURTA), como nas outras
# Deslocamento do desenho dentro da area de blocos. Cada celula de 32x32 tem UM header (zona de eventos, encontros,
# musica): com (30, 21), quase toda celula fica com um mapa so: Dawnmere na coluna de blocos 1, a Route 1 nas colunas
# 2-3 (linhas 1-2), Harvestvale na linha 3, a Route 2 nas linhas 4-5. Sobram as 5 primeiras linhas de Harvestvale
# (arvores e caminho) numa celula da Route 1: a chegada e o fazendeiro descem 3 linhas (eventos_gba.py).
# 25/11: +32 em x (uma celula inteira, a particao das celulas entre os mapas nao muda): Ferralia fica a oeste da
# Route 3 (ligacao "up" com deslocamento -16) e passava da borda esquerda do desenho.
MARGIN = (62, 21)


def behaviors(tileset_name):
    """Comportamento (byte baixo do atributo) de cada metatile do tileset."""
    import render_map as rm
    raw = open(rm.TILESETS[tileset_name]["attrs"], "rb").read()
    return [struct.unpack_from("<H", raw, 2 * i)[0] & 0xFF for i in range(len(raw) // 2)]


def mb_values():
    names = re.findall(r"^\s*(MB_\w+)", open(os.path.join(REPO, "include/constants/metatile_behaviors.h")).read(), re.M)
    return {n: i for i, n in enumerate(names)}


def load_map(name):
    import render_map as rm
    j = json.load(open(os.path.join(REPO, f"data/maps/{name}/map.json")))
    L = rm._maps()[j["layout"]]
    w, h = L["width"], L["height"]
    data = open(os.path.join(REPO, L["blockdata_filepath"]), "rb").read()
    vals = [struct.unpack_from("<H", data, 2 * i)[0] for i in range(w * h)]
    if name in CORTE:                                    # so o canto de cima a esquerda do mapa (largura, altura)
        cw, ch = CORTE[name]
        vals = [vals[y * w + x] for y in range(ch) for x in range(cw)]
        j = dict(j)
        for k in ("bg_events", "warp_events", "object_events", "coord_events"):
            j[k] = [e for e in j.get(k, []) if e["x"] < cw and e["y"] < ch]
        w, h = cw, ch
    return j, L, w, h, vals


def convert(name):
    j, L, w, h, vals = load_map(name)
    mb = mb_values()
    prim, sec = behaviors(L["primary_tileset"]), behaviors(L["secondary_tileset"])
    tall = {mb[k] for k in mb if "TALL_GRASS" in k or "LONG_GRASS" in k}
    jump_s = mb["MB_JUMP_SOUTH"]
    shallow = {mb[k] for k in mb if k in ("MB_SHALLOW_WATER",)}
    water = {mb[k] for k in mb if any(t in k for t in ("POND_WATER", "DEEP_WATER", "OCEAN_WATER", "SEMI_DEEP", "INTERIOR_DEEP", "PUDDLE"))}
    tiles, elev, unknown = [], [], collections.Counter()
    for i, v in enumerate(vals):
        mt, col, el = v & 0x3FF, (v >> 10) & 3, v >> 12
        b = prim[mt] if mt < 0x200 else sec[mt - 0x200]
        if b in tall:
            c = "e"
        elif b == jump_s:
            c = "v"                                      # ressalto: pulo para o sul
        elif b in shallow:
            c = "="                                      # poca rasa (andavel): chao de terra no DS
        elif b in water:
            c = "~"
        elif mt in SECUNDARIOS.get(L["secondary_tileset"], {}) and col:
            c = SECUNDARIOS[L["secondary_tileset"]][mt]
        elif mt in GENERAL and (mt < 0x200 or L["secondary_tileset"] in SECONDARY_TABLE_TILESETS):
            c = GENERAL[mt]
        elif any(mt in r for r in PRIMARY_BUILDINGS):
            c = "B" if col else "="                      # parede/telhado de construcao; calcada na frente
        elif mt in SECONDARY_BUILDINGS and col:
            c = "B"
        elif mt in SECONDARY_BUILDINGS:
            c = "="                                      # chao de construcao andavel (calcada, degrau)
        else:
            c = "#" if col else "."
            unknown[mt] += 1
        if mt in LAMPIOES.get(L["secondary_tileset"], ()):
            c = "S"                                      # base do lampiao: modelo as_light (build_global)
        elif c in "#c" and not col:
            c = "="                                      # fidelidade: sem colisao no GBA, o tile e andavel no DS
        tiles.append(c); elev.append(el)
    return j, w, h, tiles, elev, unknown


def rocha_no_alto(tiles, H, w, h):
    """Rocha do penhasco ('#'): no GBA a faixa de pedra e a face e a beirada do patamar; no DS ela fica na altura do
    lado de CIMA (o mais alto dos vizinhos que nao sao rocha, a 1 tile; depois a 2), e a face do penhasco sai na borda
    de fora da faixa, continua. Antes cada tile de pedra herdava a altura da maioria dos vizinhos e as faces saiam em
    pedacos soltos (montanha de Breezeport, cercado da Route 2; auditoria de 25/11)."""
    rock = [t == "#" for t in tiles]
    novo = list(H)
    for i in range(w * h):
        if not rock[i]:
            continue
        x, y = i % w, i // w
        for r in (1, 2):
            nb = [H[(y + dy) * w + x + dx] for dx in range(-r, r + 1) for dy in range(-r, r + 1)
                  if 0 <= x + dx < w and 0 <= y + dy < h and not rock[(y + dy) * w + x + dx] and H[(y + dy) * w + x + dx] != "r"]
            if nb:
                novo[i] = max(int(v) for v in nb)
                break
    return novo


def terracos(tiles, hh, w, h):
    """Patamares de mapas que o GBA desenha planos (mesma elevacao dos dois lados), com paredoes de pedra e escadas so
    no desenho (Route 3): cada escada sobe um nivel para o norte. Grupos ligados de tiles andaveis (sem pedra, arvore,
    agua e escada) viram patamares; o grupo ao sul de uma escada fica um nivel abaixo do grupo ao norte; o grupo que
    toca a borda sul (praia) e o nivel 1. Arvores pegam o nivel do patamar mais perto; a pedra vai para o lado de cima.
    Sem isso os paredoes saiam como faixas de grama bloqueada, sem face de penhasco."""
    import collections
    livre = lambda i: tiles[i] not in "#T~RBSD" and hh[i] != "r"
    comp = [-1] * (w * h)
    n = 0
    for i in range(w * h):
        if comp[i] >= 0 or not livre(i):
            continue
        fila = [i]; comp[i] = n
        while fila:
            k = fila.pop(); x, y = k % w, k // w
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < w and 0 <= y + dy < h:
                    j = (y + dy) * w + x + dx
                    if comp[j] < 0 and livre(j):
                        comp[j] = n; fila.append(j)
        n += 1
    sobe = collections.defaultdict(set)                  # grupo ao sul -> grupos ao norte (por escada)
    for x in range(w):
        y = 0
        while y < h:
            if hh[y * w + x] == "r":
                y0 = y
                while y < h and hh[y * w + x] == "r":
                    y += 1
                if y0 > 0 and y < h and comp[(y0 - 1) * w + x] >= 0 and comp[y * w + x] >= 0:
                    sobe[comp[y * w + x]].add(comp[(y0 - 1) * w + x])
            else:
                y += 1
    base = next((comp[i] for i in range(w * h - 1, -1, -1) if comp[i] >= 0 and tiles[i] != "~"), None)
    nivel = {base: 1} if base is not None else {}
    fila = collections.deque([base] if base is not None else [])
    while fila:
        c = fila.popleft()
        for d in sobe[c]:
            if d not in nivel:
                nivel[d] = nivel[c] + 1; fila.append(d)
    for c in range(n):                                   # escada vista do outro lado: desce
        for d in sobe[c]:
            if d in nivel and c not in nivel:
                nivel[c] = nivel[d] - 1
    # bolsoes sem escada (separados do patamar por arvores): o nivel do patamar alcancado mais perto, andando por
    # arvores e grama, sem atravessar pedra
    dist = {}
    fila = collections.deque()
    for i in range(w * h):
        if comp[i] in nivel:
            dist[i] = nivel[comp[i]]; fila.append(i)
    while fila:
        k = fila.popleft(); x, y = k % w, k // w
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + dx < w and 0 <= y + dy < h:
                j = (y + dy) * w + x + dx
                if j not in dist and tiles[j] not in "#~" and hh[j] != "r":
                    dist[j] = dist[k]; fila.append(j)
                    if comp[j] >= 0 and comp[j] not in nivel:
                        nivel[comp[j]] = dist[k]
    H = [hh[i] if hh[i] == "r" else (nivel.get(comp[i], 1) if comp[i] >= 0 else None) for i in range(w * h)]
    for y in range(h):                                   # os patamares correm de leste a oeste: arvore pega o nivel do
        fontes = [x for x in range(w) if comp[y * w + x] >= 0]   # tile andavel mais perto NA MESMA LINHA
        if not fontes:
            continue
        for x in range(w):
            i = y * w + x
            if H[i] is None and tiles[i] != "#":
                H[i] = H[y * w + min(fontes, key=lambda f: abs(f - x))]
    fila = collections.deque(i for i in range(w * h) if H[i] is not None and H[i] != "r")
    while fila:                                          # arvores, agua e construcoes: o nivel mais perto
        k = fila.popleft(); x, y = k % w, k // w
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + dx < w and 0 <= y + dy < h:
                j = (y + dy) * w + x + dx
                if H[j] is None and tiles[j] != "#":
                    H[j] = H[k]; fila.append(j)
    H = [1 if v is None else v for v in H]               # pedra: provisorio, a regra da rocha decide
    for _ in range(3):                                   # grupo de arvores afundado entre tiles mais altos sobe (poco)
        visto = set()
        for i in range(w * h):
            if tiles[i] != "T" or H[i] == "r" or i in visto:
                continue
            grupo, pilha, borda = [], [i], []
            visto.add(i)
            while pilha:
                k = pilha.pop(); grupo.append(k); x, y = k % w, k // w
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if not (0 <= x + dx < w and 0 <= y + dy < h):
                        continue
                    j = (y + dy) * w + x + dx
                    if tiles[j] == "#" or H[j] == "r":
                        continue
                    if tiles[j] == "T" and H[j] == H[i]:
                        if j not in visto:
                            visto.add(j); pilha.append(j)
                    else:
                        borda.append(H[j])
            if borda and min(borda) > H[i]:
                for k in grupo:
                    H[k] = min(borda)
    H = rocha_no_alto(tiles, H, w, h)
    for i in range(w * h):
        if hh[i] != "r":
            hh[i] = H[i]


TERRACOS = {"Route3", "Pillarton", "Route8", "Passway", "Route11", "Liga", "StormTrail", "StormRidge", "StormSummit"}   # Route 8 (02/12): tres paredoes de montanha, cada um com escada
# Passway (02/12): o largo de cima (a trilha da Storm Trail) atras do paredao com a escada do guardiao
# Storm Trail (17/12): o GBA desenha plano (elevacao 3) com 3 paredoes e escadas 0x0AF: a encosta de baixo (linhas
# 45-49, nivel 1), a do Steven (31-42, nivel 2), o largo e o desfiladeiro do Leon (24-28 e o corredor x 7-11 ate a
# linha 15, nivel 3) e o alto (nivel 4, que tambem cerca o desfiladeiro pelos dois lados, atras dos paredoes x 6 e 12)
# Altura somada ao mapa inteiro, para casar com o vizinho na divisa: Ferralia fica no plato da Route 3 (a placa do GBA:
# "up the SERRA trail to the plateau and FERRALIA"), no nivel 4 do alto da Route 3; no nivel 1 a divisa virava um degrau
# de 3 tiles que o jogador nao descia (teste dirigido de 25/11)
# Storm Mountain (17/12, etapa 1b): a crista comeca no nivel do alto da trilha (4 = 1 + 3) e sobe tres paredoes ate 7;
# o pe do cume continua o alto da crista (7 = 1 + 6) e o topo do cume (o largo cercado de pedra) fica em 8
ALTURA_BASE = {"Ferralia": 3, "Passway": 3, "StormRidge": 3, "StormSummit": 6}
# Nivel fixo de um retangulo do mapa do GBA depois dos patamares (os tiles de pedra em volta sobem para o lado de cima
# pela regra da rocha). Route 11 (09/12): o planalto de cima a esquerda (x 3-21, y 0-4), cercado pelos paredoes das
# colunas 2 e 22 e pelo da linha 5-6, nao tem escada nem passagem: os patamares o deixavam no nivel 1, um buraco abaixo
# da estrada (nivel 2). No GBA ele e o alto do paredao: nivel 3
NIVEL_FIXO = {"Route11": [((3, 0, 21, 4), 3)],
              # Route 7 (24/12): o morro cercado (x 22-33, linhas 5-17), com escada ao sul, saia plano: 53 pedras que
              # bloqueavam sem nada a vista. O alto fica um nivel acima
              "Route7": [((25, 6, 30, 7), 2), ((23, 8, 32, 15), 2)],
              # Dawnmere (20/12, V04 do diretor): a cerca do fundo da lagoa cercada (x 22-29, linha 1) tem elevacao 0 no
              # GBA e herdava o nivel 1 da grama de fora; atras da beirada do patamar (nivel 2) so apareciam as pontas
              # das estacas. Ela fecha o patamar: nivel 2, como as quinas de pedra (21,1) e (30,1)
              "Dawnmere": [((22, 1, 29, 1), 2)],
              # Liga (09/12): no GBA a ilha e toda plana (elevacao 7) e as muretas separam tres patamares: o largo da Liga
              # com os jardins (alto, 3), o patamar do meio com o corredor ate a escada branca (2) e o largo do tunel (1).
              # Os patamares sozinhos nao achavam os niveis: a faixa de flores da direita (coluna 31, linhas 11-32) e os
              # pilares dos arcos ligavam tudo sem degrau. Ordem: o alto inteiro, depois o meio e o largo por cima
              "Liga": [((0, 0, 39, 32), 3), ((15, 15, 29, 25), 2), ((17, 26, 29, 31), 1)],
              # Storm Ridge (17/12): a escada das linhas 0-11 (x 17-18, entre os paredoes x 16 e 19) comeca na borda de
              # cima do mapa (continua no caminho do cume), entao os patamares nao a enxergam: o alto da crista (linhas
              # 0-10, dos dois lados da escada, a mesma altura do pe do cume) ficava no nivel 1. E o 4o nivel (+3 = 7)
              "StormRidge": [((0, 0, 15, 10), 4), ((20, 0, 35, 10), 4)]}
# Nivel fixo de pedra ('#') num retangulo do mapa do GBA, depois da regra da rocha (que poe a pedra no nivel do lado de
# cima). Storm Ridge (17/12, etapa 1b): os paredoes que ladeiam a escada longa (x 16 e 19, linhas 0-10) ficavam no
# nivel do alto da crista, e a escada desce so um nivel em 12 tiles: no alto eles saiam como grama bloqueada, sem face
# (parede invisivel). Sobem um nivel acima do alto (5 + 3 = 8): uma mureta de pedra dos dois lados da escada, como no GBA
ROCHA_FIXA = {}
# (24/12) subida longa que vira a escada curta de pedra das outras 23: no retangulo a subida fica plana no nivel do alto e as
# muretas viram chao; so a fileira do paredao, logo abaixo dele, desce. Storm Ridge: eram quatro riscos de pedra soltos na
# grama ao lado de uma rampa que descia um nivel em 12 linhas (ROCHA_FIXA ate 24/12)
ESCADA_CURTA = {"StormRidge": [((16, 0, 19, 10), 4)]}
# Montanha acima dos patamares: pedra sem nenhum tile andavel a 1 tile (o miolo da montanha, nao as muretas nem as
# beiradas) sobe para este nivel. Liga: a montanha rosada que cerca a ilha (sem isso ficava no nivel 1, abaixo das pracas)
ROCHA_ALTA = {"Liga": 5}
# Pedra solta por metatile (mapa a mapa, para nao mexer nos mapas prontos): vira 'R' (bloco de rocha 1 tile acima do
# chao em volta) mesmo encostada num paredao ou numa arvore. Storm Trail (17/12): as pedras 0x0E2 da encosta encostam
# na beirada dos paredoes (6,31; 13,31; 21,31; 15,42; 30,45) e nas arvores (19,12); a regra de rochas_soltas so pega
# pedra cercada de chao, e elas ficavam '#' no nivel do chao: parede invisivel, sem modelo
# (17/12, etapa 1b) crista e cume: as pedras encostadas nos paredoes (14,13; 16,13; 21,33 na crista; 5,5 e 18,4 no
# topo do cume)
# (24/12) Pillarton (9,25) e Route 6 (10-11,18; 43-44,18): a mesma pedra, encostada em outra ou numa placa
PEDRA_SOLTA = {"Pillarton": {0x0E2}, "Route6": {0x0E2}, "Route7": {0x0E2}, "Route8": {0x0E2}, "StormTrail": {0x0E2}, "StormRidge": {0x0E2}, "StormSummit": {0x0E2}}   # Passway (02/12): no nivel 4, o do patamar de cima da Route 8
PEDRA_NA_QUINA = {("Route8", 8, 24)}                     # pedra na quina do paredao: fica sendo o barranco

# Retangulos do desenho (x0, y0, x1, y1, inclusivo) onde o mar de um mapa nao continua alem dele (o enchimento fica
# floresta). Storm Summit (17/12, etapa 1b): o mar de Breezeport descia ate a linha 267 e encostava no topo do cume
# (aberto no GBA, linha 266): com Surf o jogador sairia do cume para Breezeport. As celulas do cume (3-4, 8) ficam
# so com arvores; o mar acaba na linha 255 (o resto dele, a leste da coluna 159, fica como estava)
# (24/12) o lugar da Ferralia antiga (hoje mata) tambem: o mar a oeste da Route 3 entrava nele ate a casa de portao
# (24/12) mata ao lado do mar que fica na altura da agua: a do fundo do cume, no nivel 7, escondia quem surfa logo acima dela
# (28/12) e as duas pontas da mata ao sul do mar da Passway, no nivel 4 entre matas no 1: sumia quem surfava em (214-221,215) e
# (258-265,213-215)
# (28/12, diretor: do cume ainda se via o mar) a mata do norte do cume avanca sobre o mar de Breezeport ate a linha que a camera
# alcanca la de cima (z 246). Fica na altura da agua, com a beira em degraus: atras da mata alta quem surfava ali sumia
MATA_DO_CUME = [(108, 244, 135, 245), (98, 246, 147, 247), (98, 248, 151, 251), (96, 252, 153, 255)]
MATA_BAIXA = [(96, 256, 159, 257), (214, 216, 221, 223), (258, 216, 265, 219)] + MATA_DO_CUME
SEM_MAR = [(96, 256, 159, 287), ferralia_cidade.ANTIGA] + MATA_DO_CUME
# (29/12, varredura de terreno) Acertos no desenho pronto: (x0, z0, x1, z1), letras de hoje, letra nova (None = a mesma), nivel novo
# (None = o mesmo). Quem salvou num tile que passou a bloquear: patch 0791, versao 6
ACERTOS = [
    # o mar seguia na tela e parava sozinho na borda do mundo: a mata das duas pontas fecha a coluna da borda, que ja bloqueava
    ((287, 136, 287, 215), "~", "T", None), ((0, 180, 0, 215), "~", "T", None),
    # Tradepost: nicho entre o Centro e a estacao, em que o jogador sumia
    ((78, 489, 78, 489), "=", "B", None),
    # costa norte da Route 11: a mata estava em cima dos dois patamares e escondia quem surfa logo ao norte. Desce para a altura da agua, em
    # arbustos (mapa_grade.BEIRA_DE_ARBUSTO), com o barranco atras. Fecha a falha por onde se subia do mar direto no patamar vazio
    ((176, 144, 216, 145), "T#.", "T", "1"),
    # mata ao sul do braco de mar a leste de Breezeport: no nivel 3 e 2, escondia quem surfa em (144-150,174-175)
    ((140, 177, 142, 178), "T", None, "1"), ((143, 177, 151, 179), "T", None, "1"),
    # Route 9: a casa do tunel ocupa a coluna 210 em toda a altura dela; so duas das quatro linhas bloqueavam
    ((210, 53, 210, 53), ".", "B", None), ((210, 55, 210, 55), ".", "B", None),
    # Horizon: o tijolo virava areia num corte reto na divisa das celulas; uma faixa de grama entre os dois, como o HeartGold faz
    # (30/12, diretor) menos na entrada norte: la a areia vai ate a porta do predio (mapa_grade.CAMINHO_DE_AREIA)
    # (2 tiles, um em cada celula: a franja do caminho cai no tile de grama e tem de sair com a textura do proprio lado)
    ((210, 319, 211, 320), "=", ".", None), ((191, 322, 192, 323), "=", ".", None),
    # Voltara: pontas das cercas do trilho que sobravam a leste da estacao
    ((253, 40, 253, 40), "c", "B", None), ((253, 42, 253, 42), "c", "B", None),
    ((254, 40, 254, 40), "c", "=", None), ((254, 42, 254, 42), "c", "=", None),
    # e o tile atras do arco da estacao, em que so o bone do jogador aparecia
    ((252, 39, 252, 39), "=", "B", None),
    # Route 12: o rio de 4 tiles afinava para 1 nas curvas dos dois lados da ponte
    ((46, 455, 47, 455), ".", "~", None), ((49, 460, 49, 460), ".", "~", None), ((47, 461, 47, 461), ".", "~", None),
    # pontas de agua de 1 tile (lagoas da Route 5, margem da Route 10) e o toco de caminho ao norte da lagoa de Serenia
    ((99, 459, 99, 459), "~", ".", None), ((103, 459, 103, 459), "~", ".", None),
    ((104, 469, 104, 469), "~", ".", None), ((107, 469, 107, 469), "~", ".", None),
    ((245, 97, 245, 97), "~", "=", None), ((241, 101, 241, 101), "~", "=", None),
    ((241, 105, 241, 105), "~", "=", None), ((246, 111, 246, 111), "~", "=", None),
    ((198, 386, 198, 386), "=", ".", None),
]
# (28/12, diretor: "sim para tudo") Prainha da Passway, na ponta oeste da costa: o unico lugar da vila em que se embarca e se
# desembarca. A vila fica 3 niveis acima do mar: tres lances da escada de pedra (como em Storm Ridge), virados para a camera, e a
# areia embaixo, com arbustos do lado do mar; a mata ao sul desce (MATA_BAIXA, ate z 223) para nao a esconder. Ao norte, mata na altura da agua (sem ela o alto esconderia quem surfa). (x, z) do canto e as linhas, letra e nivel
# de cada tile; "  " = fica como esta. Os lados sao fechados com pedra ou mata: so da areia se chega a agua
PRAINHA = (214, 202, """
        T1T1T1T1
        T1T1T1T1
        T1T1T1T1
      #1T1T1T1T1
      #1.4=4=4=4=4=4=4=4
      #1.4=4=4=4=4=4=4=4
      #1T3=r=r#3    =4=4
      #1T3=3=3#3    =4=4
      #1T2=r=r#2    =4=4
      #1T2=2=2#2    =4=4
      #1T1=r=r#1    =4=4
      =1=1=1=1#1
    =1=1=1=1=1#1
  =1=1=1=1=1=1#1
=1=1=1=1=1=1=1#1
=1=1=1=1=1=1=1#1
""".strip("\n").split("\n"))

# (29/12) ao pe do paredao oeste do tunel da Liga, que recuou no desenho (mapa_grade.RECUO_DO_BARRANCO): pedra baixa, que nao cobre a
# porta, e a fileira de arbustos do sul continua ate ele. Os tiles ja eram bloqueados
PE_DO_PAREDAO = {(61, 328): "R", (61, 329): "R", (61, 330): "T", (61, 331): "T", (61, 332): "T"}


# (24/12, diretor: "block invisivel", "parede inv + terreno mal acabado") Beiras de morro. No GBA a pedra do barranco e o
# tile bloqueado; no DS rocha_no_alto deixa a faixa inteira no nivel de cima e a pedra saia UM TILE PARA FORA, sobre o
# chao em que se anda, com a faixa bloqueada lisa atras dela (853 tiles no jogo). Nestes mapas:
#  - faixa simples (encosta no alto e no baixo): desce para o nivel de baixo, e a peca oficial do HeartGold ocupa o
#    proprio tile bloqueado (mapa_grade.beiras_oficiais);
#  - faixa dupla: a fileira de baixo ja leva a pedra; a de cima, que bloqueava em chao liso, vira chao.
BEIRAS = mapa_grade.BEIRA_OFICIAL
# Horizon e Tidemouth (24/12): os frisos 0x79/0x7C/0x89 ao lado da porta, a frente do predio
PEDRA_PLANA = {"Brisa", "Pillarton", "Horizon", "Tidemouth"}                                  # mapas em que ela vira chao (olhado um a um)
PRACA_ALTA = {"Pillarton"}                              # o alto e calcado: a pedra liberada vira o chao da praca
MARGEM_MAR = {("Route3", 0), ("Route11", 0)}                             # colunas de borda do mapa que encostam no mar do desenho
BEIRA_LIVRE = {}                                         # {mapa: [(x, y)]} que beiras() liberou, para conferencia


BEIRA_FECHA = {}                                         # {mapa: [(x, y)]} que beiras() fechou (quina da pedra)


def beiras(key, tiles, hh, w, h, eventos):
    V4 = ((1, 0), (-1, 0), (0, 1), (0, -1)); V8 = V4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))
    dentro = lambda x, y: 0 <= x < w and 0 <= y < h
    alt = lambda x, y: hh[y * w + x]
    desce = {}
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if tiles[i] != "#" or hh[i] == "r":
                continue
            nb = [int(alt(x + dx, y + dy)) for dx, dy in V4 if dentro(x + dx, y + dy) and tiles[(y + dy) * w + x + dx] not in "#~"
                  and alt(x + dx, y + dy) != "r"]
            if nb and min(nb) < int(hh[i]):
                desce[i] = min(nb)
    for i, v in desce.items():
        hh[i] = v
    # quina: onde a faixa anda em degraus, o tile baixo que so toca o alto na diagonal e chao livre e as duas pontas da
    # pedra ficavam soltas. O tile de pedra da diagonal (ja bloqueado) desce tambem: a faixa vira a quina dentro dela e
    # nenhum tile livre fecha. So quando a diagonal nao e pedra o tile baixo vira pedra
    sobe = lambda x, y, a: dentro(x, y) and alt(x, y) != "r" and tiles[y * w + x] != "~" and int(alt(x, y)) > a
    fecha, mudou = [], True
    while mudou:
        mudou = False
        for y in range(h):
            for x in range(w):
                i = y * w + x
                if tiles[i] not in ".fe=" or hh[i] == "r":
                    continue
                a = int(hh[i])
                for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    if not sobe(x + dx, y + dy, a) or sobe(x + dx, y, a) or sobe(x, y + dy, a):
                        continue
                    if any(tiles[t] != "#" or hh[t] == "r" for t in (y * w + x + dx, (y + dy) * w + x)):
                        continue
                    d = (y + dy) * w + x + dx
                    if tiles[d] == "#":
                        hh[d] = a; mudou = True
                    elif tiles[i] in ".f" and (x, y) not in eventos:
                        tiles[i] = "#"; fecha.append((x, y)); mudou = True
                        break
    BEIRA_FECHA[key] = fecha
    # reentrancia de 1 tile (alto do mesmo nivel em tres lados): a borda dava a volta no tile e virava um retalho solto
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if tiles[i] == "#" and hh[i] != "r":
                v = [alt(x + dx, y + dy) for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)) if sobe(x + dx, y + dy, int(hh[i]))]
                if len(v) >= 3 and len(set(v)) == 1:
                    hh[i] = v[0]; tiles[i] = "."
    livres = []
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if tiles[i] != "#" or hh[i] == "r":
                continue
            a = int(hh[i])
            viz = [(x + dx, y + dy) for dx, dy in V8 if dentro(x + dx, y + dy)]
            if any(alt(*t) != "r" and int(alt(*t)) > a for t in viz):
                continue                                 # leva pedra
            if any(alt(*t) != "r" and int(alt(*t)) < a for t in viz) and \
                    all(tiles[t[1] * w + t[0]] in "#TcBS" for t in viz if alt(*t) != "r" and int(alt(*t)) < a):
                livres.append((x, y))
    # pedra do GBA no meio de um chao de um nivel so: nao ha desnivel nem peca, vira chao
    for y in range(h if key in PEDRA_PLANA else 0):
        for x in range(w):
            i = y * w + x
            if tiles[i] == "#" and hh[i] != "r" and (x, y) not in livres and \
                    all(alt(x + dx, y + dy) == hh[i] for dx, dy in V8 if dentro(x + dx, y + dy)):
                livres.append((x, y))
    # na margem (coluna 0 da Route 3, junto do mar) a pedra segurava quem vem com Surf: vira arvore, como o resto da coluna
    agua = lambda x, y: any(tiles[(y + dy) * w + x + dx] == "~" if dentro(x + dx, y + dy) else (key, x) in MARGEM_MAR
                            for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)))
    for x, y in livres:
        # na praca de Pillarton a lagoa ja encosta em chao livre: ali nao ha desembarque novo para fechar
        meio = any(all(dentro(x + s * dx, y + s * dy) and tiles[(y + s * dy) * w + x + s * dx] == "=" for s in (-1, 1))
                   for dx, dy in ((0, 1), (1, 0))) and key in ("Horizon", "Tidemouth")     # entre dois tiles de caminho
        tiles[y * w + x] = "=" if key in PRACA_ALTA or meio else "T" if agua(x, y) else "."
    BEIRA_LIVRE[key] = livres


def heights(w, h, elev, tiles=None):
    H = [{4: 2, 5: 2, 6: 3, 7: 3}.get(e, 1) for e in elev]  # 3 = chao (1); 4-5 = elevado (2); 6-7 = cume (3)
    for _ in range(2):                                   # tiles de elevacao 0 (bloqueados) herdam dos vizinhos
        for i, e in enumerate(elev):
            if e == 0:
                x, y = i % w, i // w
                nb = [H[(y + dy) * w + x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                      if 0 <= x + dx < w and 0 <= y + dy < h and elev[(y + dy) * w + x + dx] != 0]
                if nb:
                    H[i] = max(set(nb), key=nb.count)
    if tiles:
        # (20/12, V04 do diretor) agua de elevacao diferente no meio de uma lagoa (ate 4 tiles, cercados so por agua
        # de uma altura so): no GBA nao aparece, mas no DS saia um buraco escuro com faces de penhasco no meio da agua
        # (lagoa cercada de Dawnmere, tile 26,5 com elevacao 3 numa lagoa de elevacao 4). A colisao continua agua
        vistos = set()
        for i in range(w * h):
            if i in vistos or tiles[i] != "~":
                continue
            comp, pilha, fora = [], [i], []
            vistos.add(i)
            while pilha:
                k = pilha.pop(); comp.append(k)
                x, y = k % w, k // w
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if not (0 <= xx < w and 0 <= yy < h):
                        fora.append(None); continue
                    j = yy * w + xx
                    if tiles[j] == "~" and H[j] == H[i]:
                        if j not in vistos:
                            vistos.add(j); pilha.append(j)
                    else:
                        fora.append(H[j] if tiles[j] == "~" else None)
            if len(comp) <= 4 and fora and None not in fora and len(set(fora)) == 1:
                for k in comp:
                    H[k] = fora[0]
        # "poco": grupo de tiles de grama/flor/arvore/mato numa altura so, cercado (fora rocha, cerca e construcao)
        # so por tiles mais altos, sobe para a menor altura em volta. Os elevados do GBA tem arvores e flores com
        # elevacao 3 no meio do patamar 4 (lagoa cercada de Dawnmere): no DS saia uma face de penhasco solta em volta
        # de cada arvore (auditoria de 25/11)
        soft = set(".fghTe")
        borda = set("#cSBD")
        for _ in range(4):
            vistos, mudou = set(), False
            for i in range(w * h):
                if i in vistos or tiles[i] not in soft:
                    continue
                comp, pilha, alto, fora = [], [i], [], False
                vistos.add(i)
                while pilha:
                    k = pilha.pop(); comp.append(k)
                    x, y = k % w, k // w
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        xx, yy = x + dx, y + dy
                        if not (0 <= xx < w and 0 <= yy < h):
                            fora = True; continue
                        j = yy * w + xx
                        if tiles[j] in borda:
                            continue
                        if tiles[j] in soft and H[j] == H[i]:
                            if j not in vistos:
                                vistos.add(j); pilha.append(j)
                        else:
                            alto.append(H[j])
                if not fora and alto and min(alto) > H[i] and len(comp) <= 12:
                    for k in comp:
                        H[k] = min(alto)
                    mudou = True
            if not mudou:
                break
        H = rocha_no_alto(tiles, H, w, h)
        # arvores logo ao norte de um patamar mais alto (atras dele, para a camera) sobem para a altura do patamar,
        # ate 3 tiles para o norte: embaixo, a beirada do patamar cortava o pe das arvores numa linha reta (anel da
        # montanha de Breezeport; auditoria de 25/11)
        for i in range(w * h):
            x, y = i % w, i // w
            if tiles[i] == "T" and y + 1 < h and tiles[i + w] != "T" and H[i + w] > H[i] and tiles[i + w] != "~":
                for k in range(3):
                    j = i - k * w
                    if j < 0 or tiles[j] != "T" or H[j] >= H[i + w]:
                        break
                    H[j] = H[i + w]
    return H


def rochas_soltas(tiles, hh, w, h):
    """Pedra solta do GBA (rocha bloqueada no meio da areia ou do mar, ate 12 tiles): vira 'R', um bloco de rocha 1
    tile acima do chao em volta. Como '#', ela tinha chao de grama e saia como ilhas de grama no mar e quadrados
    verdes na praia de Breezeport (auditoria de 25/11). Tambem a pedra de um tile so no meio da grama (02/12)."""
    vistos = set()
    for i in range(w * h):
        if tiles[i] != "#" or i in vistos:
            continue
        comp, pilha, viz = [], [i], []
        vistos.add(i)
        while pilha:
            k = pilha.pop(); comp.append(k)
            x, y = k % w, k // w
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if not (0 <= x + dx < w and 0 <= y + dy < h):
                    continue
                j = (y + dy) * w + x + dx
                if tiles[j] == "#":
                    if j not in vistos:
                        vistos.add(j); pilha.append(j)
                else:
                    viz.append(j)
        # (02/12) a pedra solta de um tile no meio da grama (metatile 0x0E2: o anel do Moon Circle da Route 7, as
        # pedras da Route 13, de Serenia e de Pillarton) era uma parede invisivel: vira rocha tambem
        if len(comp) <= 12 and viz and (all(tiles[j] in "~=" for j in viz) or
                                        (len(comp) == 1 and all(tiles[j] in ".=ef~" for j in viz))):
            # (23/12, diretor: "morrinhos antinaturais") a pedra fica no nivel do chao em volta: o desenho e a pedra
            # redonda do HGSS (mapa_grade.pedras), sem o bloco de rocha 1 tile acima do chao
            base = max(int(hh[j]) for j in viz if hh[j] != "r")
            for k in comp:
                tiles[k], hh[k] = "R", base


# (23/12, pedido do diretor) Liga: um penhasco continuo por patamar, os arcos encaixados na rocha, canteiros de flores
# que param um passo antes da beira e arbustos aos pares longe da rocha. No GBA a ilha e plana e as muretas (1 tile)
# separam os patamares; viradas em penhasco no nivel de cima, saiam pedacos curtos, laminas soltas e a face caia nos
# tiles andaveis de baixo (andar "em cima" do penhasco ao lado da escada, 67-68,327). Regra (so alturas e o desenho; a
# colisao e a mesma, salvo onde a lista diz):
#  - pedra ('#') encostada (8 vizinhos) em chao, arvore, placa ou rampa fica no nivel MAIS BAIXO desse chao: a face do
#    penhasco cai dentro do tile bloqueado, nunca no tile em que se anda; o resto da pedra e a montanha (nivel 5);
#  - "fixos": pedras com nivel dado (o fundo do vale a oeste do corredor, as beiras do corredor), e arbustos no lugar de
#    muretas que ficariam no mesmo nivel do chao andavel (parede invisivel): a colisao continua bloqueada;
#  - "baixar"/"montanha": chao sem acesso a pe (o bolsao de flores vira o vale do nivel 1; o jardim do alto a leste, a
#    faixa da coluna 31 e as sobras de chao dentro da montanha sobem para o topo dela: um paredao so, do canto do
#    jardim (linha 6) ate a floresta, em vez de tres pedacos soltos);
#  - flores com um vizinho em outro nivel viram grama (o canteiro para um passo antes da beira).
# Construcoes ('B') nao contam como chao: a pedra ao lado do predio da Liga e dos pilares segue o patamar.
PATAMARES = {"Liga": {
    "fixos": ([((x, y), "1") for x in range(15, 22) for y in range(20, 25) if (x, y) not in ((21, 21), (21, 22), (21, 23), (21, 24), (19, 21), (20, 21))] +
              [((22, y), "2") for y in range(23, 26)] + [((14, 19), "2")] +
              [((31, y), "5") for y in range(6, 12)] +   # a coluna 31 sobe com a montanha: um paredao so a leste
              # a beira sul do campo de flores (a escadinha de pedra do GBA) sobe com a montanha: cada degrau era uma
              # lasca de penhasco solta; o campo acaba numa linha reta, coberta pela mata
              [((x, y), "5") for x, y in ((7, 21), (7, 22), (7, 23), (8, 23), (9, 23), (9, 22), (10, 22), (10, 21), (11, 21), (13, 21),
                                          (12, 21))] +
              # (24/12) a parede oeste do largo do tunel desce reta na coluna 17, da lateral da kn_chika ate a mata:
              # antes ela andava para a 18 (linha 31) e a 19 (linha 32 em diante) em degraus virados para o norte, que
              # nao aparecem, e a parede de baixo comecava solta no gramado, sem topo
              [((17, 31), "1"), ((17, 32), "1"), ((18, 32), "1")] + [((16, y), "5") for y in range(28, 33)]),
    "arbustos": [(15, 15), (21, 15), (24, 22), (24, 23), (28, 22), (28, 23)],
    # (fica de fora o (21,26), ao lado da kn_chika: o arbusto ali cobria a cabeca do jogador em (21,27))
    "chao_falso": (17, 28, 30, 31),
    "baixar": [((19, 21, 21, 25), 1)],
    "montanha": [(32, 7, 39, 32), (31, 12, 31, 32), (36, 0, 39, 6), (8, 21, 9, 22)],
    # (23/12, aprovado pelo diretor) floresta no alto da montanha (nivel 5, sem acesso), a oeste (x <= 16), a leste
    # (x >= 31) e atras do predio (linhas 0-5): o gramado vazio some, a ilha fica cercada pela mata (ligada a floresta
    # de fora do mapa) e as copas escondem as beiras que acabavam no gramado (penhasco virado para o norte nao aparece)
    "floresta": {"regioes": [(0, 0, 16, 32), (31, 0, 39, 32), (0, 0, 39, 5)], "k": 0.33, "porta": (18, 6)},
}}


def patamares(cfg, grid, alt, gx, gy, w, h):
    T = lambda x, y: grid[gy + y][gx + x]
    nivel = {}
    for (x0, y0, x1, y1), nv in cfg.get("baixar", ()):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if T(x, y) not in "#TBSDR":
                    nivel[(x, y)] = nv
    for x0, y0, x1, y1 in cfg.get("montanha", ()):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if T(x, y) not in "#BSDR":               # chao e arvores sobem para o topo da montanha
                    nivel[(x, y)] = 5
    for (x, y), nv in cfg.get("fixos", ()):
        assert T(x, y) == "#", ("fixo fora da pedra", x, y, T(x, y))
        nivel[(x, y)] = int(nv)
    def nv_de(x, y):
        if (x, y) in nivel:
            return nivel[(x, y)]
        a = alt[gy + y][gx + x]
        if a == "r":                                     # rampa: o nivel de baixo dela
            return min(int(alt[gy + y + d][gx + x]) for d in (-1, 1) if alt[gy + y + d][gx + x] != "r")
        return int(a)
    chao = lambda x, y: T(x, y) not in "#B" or (x, y) in nivel
    novo = {}
    for y in range(h):
        for x in range(w):
            if T(x, y) != "#" or (x, y) in nivel:
                continue
            viz = [nv_de(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy) and
                   0 <= x + dx < w and 0 <= y + dy < h and chao(x + dx, y + dy)]
            novo[(x, y)] = min(viz) if viz else 5
    nivel.update(novo)
    for (x, y), nv in nivel.items():
        alt[gy + y][gx + x] = str(nv)
    for x, y in cfg.get("arbustos", ()):                 # pedra -> arbusto, no nivel da pedra (a colisao nao muda)
        assert T(x, y) == "#", ("arvore fora da pedra", x, y, T(x, y))
        grid[gy + y][gx + x] = "T"
    # (24/12) "chao_falso": pedra no retangulo dado (o largo do tunel) sem penhasco no proprio tile (nenhum vizinho mais
    # alto ao norte, oeste ou leste) aparecia como grama aberta e o jogador batia numa parede invisivel: vira arbusto
    # de 1 tile, no nivel da pedra (a colisao nao muda)
    x0, y0, x1, y1 = cfg.get("chao_falso", (0, 0, -1, -1))
    falso = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if T(x, y) == "#" and not any(
        0 <= x + dx < w and 0 <= y + dy < h and nv_de(x + dx, y + dy) > nv_de(x, y) for dx, dy in ((0, -1), (-1, 0), (1, 0)))]
    for x, y in falso:
        grid[gy + y][gx + x] = "T"
    for y in range(h):                                    # canteiros: param um passo antes da beira
        for x in range(w):
            if T(x, y) != "f":
                continue
            me = nv_de(x, y)
            if any(nv_de(x + dx, y + dy) != me for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                   if 0 <= x + dx < w and 0 <= y + dy < h and (dx or dy)):
                grid[gy + y][gx + x] = "."
    if cfg.get("floresta"):
        floresta(cfg["floresta"], grid, alt, gx, gy, w, h)


def floresta(cfg, grid, alt, gx, gy, w, h):
    """Mata no alto da montanha. Regras (as copas tem ~3,5 tiles na tela e se inclinam para o norte):
    - so tiles do nivel 5 (pedra, grama, flores e arvores do alto), dentro das regioes;
    - margem de grama irregular na beira: nada a 1 tile de um tile mais baixo; a 2 tiles, um sim outro nao (a linha das
      copas nao fica reta, e a copa nao pende sobre a face do penhasco nem encosta nos arcos);
    - a copa nao cobre na tela nenhum tile protegido ao norte dela (chao andavel abaixo do alto, construcoes, arcos, placa,
      porta, escadas, flores dos jardins): projecao da camera, 1 nivel = k tile para cima, jogador 1 tile de altura."""
    T = lambda x, y: grid[gy + y][gx + x]
    A = lambda x, y: alt[gy + y][gx + x]
    nv = lambda x, y: 0 if A(x, y) == "r" else int(A(x, y))
    k = cfg["k"]
    import collections
    andavel = lambda x, y: 0 <= x < w and 0 <= y < h and T(x, y) not in "#TBScR"
    alc, fila = {cfg["porta"]}, collections.deque([cfg["porta"]])
    while fila:                                           # chao alcancavel a pe a partir da frente da Liga
        x, y = fila.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if andavel(x + dx, y + dy) and (x + dx, y + dy) not in alc:
                alc.add((x + dx, y + dy)); fila.append((x + dx, y + dy))
    # protegidos: o chao alcancavel (e o jogador em cima), construcoes, arcos, placa, porta, escadas; as flores dos
    # jardins (sem acesso) podem ficar sob a copa: viram grama (o canteiro para antes da mata)
    prot = [(x, y, nv(x, y)) for y in range(h) for x in range(w)
            if T(x, y) in "BDS" or A(x, y) == "r" or (x, y) in alc]
    baixo = {(x, y) for y in range(h) for x in range(w) if nv(x, y) < 5}
    ok = set()
    for y in range(h):
        for x in range(w):
            if nv(x, y) != 5 or T(x, y) not in "#.fT" or not any(
                    x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in cfg["regioes"]):
                continue
            d = min([max(abs(bx - x), abs(by - y)) for bx, by in baixo] or [99])
            # a 2 tiles da beira: por quadrados de 2x2 do desenho global, um em tres fica de fora (linha irregular)
            bx, by = (gx + x) // 2, (gy + y) // 2
            if d < 2 or (d == 2 and (bx * 5 + by * 7 + bx * by) % 3 == 0):
                continue
            ok.add((x, y))
    # so arvores inteiras, em quadrados 2x2 alinhados com as coordenadas pares do desenho global: o gerador cobre os
    # tiles T com arvores de 2x2 a partir do canto de cada bloco de 32 (sempre par); quadrado fora do alinhamento
    # deixava uma coluna de 1 tile, que vira uma fileira de arbustos em meia escala no meio da mata
    # (24/12, testador) quadrado so dentro do mapa: um quadrado na ultima linha (33 linhas, impar) emendava com a mata de
    # fora e trocava o pareamento 2x2 dela ate Pillarton e a Route 12 (a varredura segue a mata inteira)
    arv = lambda x, y: 0 <= x < w and 0 <= y < h and ((x, y) in ok or T(x, y) == "T")
    novo = set()
    for y in range((gy % 2), h, 2):
        for x in range((gx % 2), w, 2):
            q = [(x + i, y + j) for i in (0, 1) for j in (0, 1)]
            if not all(arv(*c) for c in q):
                continue
            # a copa (quad do tree01: base 0,62 a frente do quadrado, 3,08 de altura, recua 2,54) na tela: x de x-0,5 a
            # x+2,5, y de y-2,59 a y+0,97 (no nivel 5); nao pode encostar em tile protegido ao norte da base
            cb, ct = y + 2.62 - 5 * k, y + 2.62 - 2.54 - 8.08 * k
            if any(px + 1 > x - 0.5 and px < x + 2.5 and py <= y + 1 and py - k * ph - 1.0 < cb and
                   py + 1 - k * ph > ct for px, py, ph in prot):
                continue
            novo |= {c for c in q if 0 <= c[0] < w and 0 <= c[1] < h}
    ok = novo
    viraram = []
    for x, y in sorted(ok, key=lambda c: (c[1], c[0])):
        if T(x, y) != "T":
            viraram.append((x, y, T(x, y)))
            grid[gy + y][gx + x] = "T"
    cobertas = []
    for y in range(h):
        for x in range(w):
            if T(x, y) != "f":
                continue
            ph = nv(x, y)
            for x0, y0 in {(c[0] - c[0] % 2 + gx % 2, c[1] - (c[1] - gy % 2) % 2) for c in ok}:
                cb, ct = y0 + 2.62 - 5 * k, y0 + 2.62 - 2.54 - 8.08 * k
                if x + 1 > x0 - 0.5 and x < x0 + 2.5 and y <= y0 + 1 and y - k * ph < cb and y + 1 - k * ph > ct:
                    grid[gy + y][gx + x] = "."; cobertas.append((x, y)); break
    cfg["_viraram"], cfg["_flores_cobertas"] = viraram, cobertas


# (23/12, diretor: "patches de grama antinaturais"; regra do coordenador: so grama <-> mato alto) Tiles de mato que os
# testes usam para achar selvagens (qa_storm2, qa_cp03d, qa_exp_share/qa_cap1): ficam como estao
MATO_TESTES = {"StormTrail": [(14, 38), (15, 38)], "StormRidge": [(27, 9), (28, 9)],
               "Brisa": [(x, y) for x in range(2, 12) for y in (12, 13)], "Route1": [(30, 9), (31, 9), (29, 9), (30, 8), (30, 10)]}
MATO_MUDADO = {}


def suavizar_mato(key, j, tiles, hh, w, h):
    """Forma dos canteiros de mato alto como nos do HGSS, numa passada so (nao corroi o canteiro):
    - ponta de 1 tile (mato com um vizinho de mato so, nos 4 lados, no mesmo nivel) vira grama: no GBA os canteiros
      tem muitas pontas de 1 tile (62% dos canteiros, contra 36% nos 145 canteiros do HGSS) e, com a borda do HGSS,
      cada ponta vira um dedo de mato espetado;
    - grama com mato em 3 ou 4 lados (dente de 1 tile no canteiro) vira mato.
    So troca '.' <-> 'e' (colisao: grama <-> mato alto); nao mexe nas beiras do mapa (o canteiro pode seguir no mapa
    vizinho), em tile com evento do GBA (pessoa, item, placa, gatilho, warp) nem nos tiles de mato dos testes.
    Devolve a lista de (x, y, antes, depois) locais."""
    ev = {(e["x"], e["y"]) for k in ("object_events", "bg_events", "coord_events", "warp_events") for e in j.get(k, [])}
    prot = set(MATO_TESTES.get(key, ())) | ev
    mud = []
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            i = y * w + x
            if tiles[i] not in ".e" or (x, y) in prot or hh[i] == "r":
                continue
            viz = [(y + dy) * w + x + dx for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            n = sum(tiles[k] == "e" and hh[k] == hh[i] for k in viz)
            if tiles[i] == "e" and n == 1:
                mud.append((x, y, "e", "."))
            elif tiles[i] == "." and n >= 3:
                mud.append((x, y, ".", "e"))
    for x, y, _, b in mud:
        tiles[y * w + x] = b
    return mud


def build_global():
    W, H = 288, 512                                   # 9x16 celulas (Ferralia na coluna 0; Route 4 no fundo)
    grid = [["T"] * W for _ in range(H)]
    alt = [["1"] * W for _ in range(H)]
    owner = [[None] * W for _ in range(H)]
    report, objetos = {}, []
    pessoas, gatilhos, eventos = set(), set(), set()                   # tiles dos eventos do GBA, para a regra dos predios
    for key, (name, ox, oy) in MAPS.items():
        j, w, h, tiles, elev, unknown = convert(name)
        redesenhar(key, tiles, w, h)
        hh = heights(w, h, elev, tiles)
        _, _, _, _, vals = load_map(name)
        for i, v in enumerate(vals):                     # escadas: rampa (so as que nao foram ajustadas a mao)
            if v & 0x3FF in ESCADAS and key != "Dawnmere":
                hh[i] = "r"
        for x0_, y0_, x1_, y1_ in RAMPAS.get(key, ()):
            for y_ in range(y0_, y1_ + 1):
                for x_ in range(x0_, x1_ + 1):
                    if not (vals[y_ * w + x_] >> 10) & 3:
                        hh[y_ * w + x_] = "r"
        if key in TERRACOS:
            terracos(tiles, hh, w, h)
        if NIVEL_FIXO.get(key):
            for (x0_, y0_, x1_, y1_), nv in NIVEL_FIXO[key]:
                for y_ in range(y0_, y1_ + 1):
                    for x_ in range(x0_, x1_ + 1):
                        if tiles[y_ * w + x_] != "#" and hh[y_ * w + x_] != "r":
                            hh[y_ * w + x_] = nv
            novo_ = rocha_no_alto(tiles, [v if v == "r" else int(v) for v in hh], w, h)
            for i_ in range(w * h):
                if tiles[i_] == "#" and hh[i_] != "r":
                    hh[i_] = novo_[i_]
        for (x0_, y0_, x1_, y1_), nv in ROCHA_FIXA.get(key, ()):
            for y_ in range(y0_, y1_ + 1):
                for x_ in range(x0_, x1_ + 1):
                    if tiles[y_ * w + x_] == "#" and hh[y_ * w + x_] != "r":
                        hh[y_ * w + x_] = nv
        for (x0_, y0_, x1_, y1_), nv in ESCADA_CURTA.get(key, ()):
            for y_ in range(y0_, y1_ + 1):
                for x_ in range(x0_, x1_ + 1):
                    hh[y_ * w + x_] = nv
                    if tiles[y_ * w + x_] == "#":
                        tiles[y_ * w + x_] = "."
        rochas_soltas(tiles, hh, w, h)
        for i_, v_ in enumerate(vals):
            if v_ & 0x3FF in PEDRA_SOLTA.get(key, ()) and tiles[i_] == "#" and (key, i_ % w, i_ // w) not in PEDRA_NA_QUINA:
                x_, y_ = i_ % w, i_ // w
                nb_ = [int(hh[(y_ + dy) * w + x_ + dx]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                       if 0 <= x_ + dx < w and 0 <= y_ + dy < h and tiles[(y_ + dy) * w + x_ + dx] not in "#R"
                       and hh[(y_ + dy) * w + x_ + dx] != "r"]
                tiles[i_], hh[i_] = "R", (max(nb_) if nb_ else int(hh[i_]))
        if ROCHA_ALTA.get(key):
            nv_ = ROCHA_ALTA[key]
            for i_ in [i for i in range(w * h) if tiles[i] == "#" and hh[i] != "r"]:
                x_, y_ = i_ % w, i_ // w
                if all(tiles[(y_ + dy) * w + x_ + dx] == "#" for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                       if 0 <= x_ + dx < w and 0 <= y_ + dy < h):
                    hh[i_] = max(int(hh[i_]), nv_)
        if ALTURA_BASE.get(key):
            hh[:] = [v if v == "r" else int(v) + ALTURA_BASE[key] for v in hh]
        for i, v in enumerate(vals):
            # passagem de elevacao 0 andavel entre alturas diferentes (norte x sul): rampa. Era a entrada da lagoa
            # cercada de Dawnmere, que virava um degrau sem subida depois que o patamar ficou inteiro (25/11)
            x, y = i % w, i // w
            if v >> 12 == 0 and not (v >> 10) & 3 and tiles[i] in "=." and 0 < y < h - 1 and hh[i] != "r":
                n_, s_ = hh[i - w], hh[i + w]
                if "r" not in (n_, s_) and n_ != s_:
                    hh[i] = "r"
        MATO_MUDADO[key] = suavizar_mato(key, j, tiles, hh, w, h)
        for y, (xa, xb) in ESTRADAS.get(key, {}).items():      # depois do mato: a forma dos canteiros nao muda
            for x in range(xa, xb + 1):
                assert tiles[y * w + x] in ".f=" and hh[y * w + x] == hh[y * w + xa], (key, x, y, tiles[y * w + x])
                tiles[y * w + x] = "="
        if key in BEIRAS:
            beiras(key, tiles, hh, w, h, {(e["x"], e["y"]) for k_ in ("object_events", "bg_events", "coord_events", "warp_events")
                                          for e in j.get(k_, [])})
        gx, gy = ox + MARGIN[0], oy + MARGIN[1]
        for y in range(h):
            for x in range(w):
                grid[gy + y][gx + x] = tiles[y * w + x]
                alt[gy + y][gx + x] = str(hh[y * w + x])
                owner[gy + y][gx + x] = key
        for sx_, sy_, seta in SETAS.get(key, ()):
            assert grid[gy + sy_][gx + sx_] == "=", (key, sx_, sy_, grid[gy + sy_][gx + sx_])
            grid[gy + sy_][gx + sx_] = seta
            # a seta so dispara quando o passo na direcao dela esbarra: o tile seguinte vira arvore (no portao de
            # Ferralia a estrada seguia um tile para leste, ate a coluna 71)
            nx_, ny_ = sx_ + SETA_PASSO[seta][0], sy_ + SETA_PASSO[seta][1]
            if 0 <= nx_ < w and 0 <= ny_ < h and grid[gy + ny_][gx + nx_] not in "T#BcR~":
                grid[gy + ny_][gx + nx_] = "T"            # (fora do mapa: o enchimento ja e arvore)
        objs, rel = construcoes(key, gx, gy, grid, alt)
        for k_ in ("object_events", "bg_events", "coord_events", "warp_events"):
            ts_ = {(gx + e["x"], gy + e["y"]) for e in j.get(k_, []) if 0 <= e["x"] < w and 0 <= e["y"] < h}
            eventos |= ts_
            if k_ == "object_events":
                pessoas |= ts_
            elif k_ == "coord_events":
                gatilhos |= ts_
        if key in PATAMARES:
            patamares(PATAMARES[key], grid, alt, gx, gy, w, h)
        objetos += objs
        sec = load_map(name)[1]["secondary_tileset"]
        lamps = LAMPIOES.get(sec, ())
        movidos = {de: para for de, para, _ in LAMPIAO_MOVIDO.get(key, ())}
        for i, v in enumerate(vals):
            if v & 0x3FF in lamps:
                x, y = movidos.pop((i % w, i // w), (i % w, i // w))
                objetos.append(f"{MODELO_LAMPIAO[sec]} {gx + x} {gy + y} 0")
        assert not movidos, (key, movidos)
        for (x, y), (x2, y2), c in LAMPIAO_MOVIDO.get(key, ()):
            assert grid[gy + y][gx + x] == "S" and grid[gy + y2][gx + x2] in "=.f" and \
                alt[gy + y][gx + x] == alt[gy + y2][gx + x2], (key, x, y)
            grid[gy + y][gx + x], grid[gy + y2][gx + x2] = c, "S"
        for b in j.get("bg_events", []):                 # placas do GBA: modelo de placa do HGSS (board_b) no tile
            if b.get("type") == "sign" and not re.search(r"Lamp|Keeper|DoorLocked|SubstationDoor|ShowPokemonCenterSign|ShowPokemartSign", b.get("script", "")):
                # placa de verdade (board_b, nas listas 0 e 6); lampioes e portas ficam sem modelo
                pm = PLACA_MODELO.get(key, {})
                objetos.append(f"{pm.get(b['script'], pm.get('_', 30))} {gx + b['x']} {gy + b['y']} 0")
                if grid[gy + b["y"]][gx + b["x"]] in "=.f":   # placa em tile andavel do GBA (Breezeport): bloqueia
                    grid[gy + b["y"]][gx + b["x"]] = "S"; PLACA_BLOQUEADA.add((gx + b["x"], gy + b["y"]))
        report[key] = {"gba": name, "origem": (gx, gy), "tam": (w, h), "desconhecidos": dict(unknown),
                       "warps": [(wv["x"] + gx, wv["y"] + gy, wv["dest_map"]) for wv in j.get("warp_events", [])],
                       "construcoes": rel}
    pecas = ferralia_cidade.aplicar(grid, alt, owner, report, objetos)
    # divisa entre mapas: tile de grama na primeira ou ultima coluna/linha de um mapa, entre caminho dos dois lados
    # (atravessando a divisa), vira caminho. No GBA a Route 101 comeca com uma coluna de grama e o caminho de
    # Dawnmere parava nela: no DS ficava um corte de grama no meio da saida leste (auditoria de 25/11).
    for key, r in report.items():
        gx, gy = r["origem"]; w, h = r["tam"]
        bordas = [(gx, y) for y in range(gy, gy + h)] + [(gx + w - 1, y) for y in range(gy, gy + h)] + \
                 [(x, gy) for x in range(gx, gx + w)] + [(x, gy + h - 1) for x in range(gx, gx + w)]
        for x, y in bordas:
            if grid[y][x] != ".":
                continue
            for dx, dy in ((1, 0), (0, 1)):
                a_, b_ = (x - dx, y - dy), (x + dx, y + dy)
                if all(0 <= p[0] < W and 0 <= p[1] < H for p in (a_, b_)) and grid[a_[1]][a_[0]] == "=" and \
                        grid[b_[1]][b_[0]] == "=" and owner[a_[1]][a_[0]] != owner[b_[1]][b_[0]]:
                    grid[y][x] = "="
    # mar alem dos mapas: tile sem mapa ao lado (ou abaixo) de agua do GBA continua agua, para o mar nao acabar numa
    # floresta (a borda externa do desenho recebe colisao no mapa_global, "barreira")
    for key, (name, ox, oy) in MAPS.items():
        gx, gy = ox + MARGIN[0], oy + MARGIN[1]
        w, h = report[key]["tam"]
        for y in range(gy, H):
            for x in range(W):
                if owner[y][x] is not None or any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in SEM_MAR):
                    continue
                if not (y >= gy + h or (gy <= y < gy + h and (x < gx or x >= gx + w))):
                    continue
                sx, sy = min(max(x, gx), gx + w - 1), min(max(y, gy), gy + h - 1)
                # ate uma celula alem do mapa: com o desenho maior (30/11, Route 4 no fundo), o mar de Breezeport
                # descia ate o fim do desenho e cobria a Route 4
                # (02/12) a leste, ate uma celula tambem abaixo do mapa: o mar de Breezeport descia pela quina sudeste
                # ate a coluna 287 e saia nas laterais da Route 8 (a oeste fica como estava, abaixo da Route 3)
                if owner[sy][sx] == key and grid[sy][sx] == "~" and (abs(x - sx) <= 32 or (y >= gy + h and x < gx)) \
                        and y - sy <= 32:
                    grid[y][x], alt[y][x] = "~", alt[sy][sx]
    # (02/12) arvores fora dos mapas com a altura do mapa mais perto (ate 8 tiles): ficavam no nivel 1 e, ao lado de um
    # mapa alto (o patamar de cima da Route 8, nivel 4), saiam como uma faixa vazia la embaixo, com as copas soltas
    import collections
    fila = collections.deque()
    dist = {}
    for y in range(H):
        for x in range(W):
            if owner[y][x] is not None and alt[y][x] != "r":
                dist[(x, y)] = 0; fila.append((x, y))
    # (23/12) as casas de portao ficam no enchimento, fora dos mapas, e cortavam a altura que vinha do mapa: as arvores
    # atras do portao leste da Passway caiam do patamar (4) para o nivel 1. A altura passa por elas como por arvore
    # (a do portao fica a da construcao)
    while fila:
        x, y = fila.popleft()
        if dist[(x, y)] >= 8:
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in dist and owner[ny][nx] is None and \
                    (grid[ny][nx] == "T" or (nx, ny) in PORTAO_FORA):
                dist[(nx, ny)] = dist[(x, y)] + 1; fila.append((nx, ny))
                if (nx, ny) not in PORTAO_FORA:
                    alt[ny][nx] = alt[y][x]
    for x0_, y0_, x1_, y1_ in MATA_BAIXA:
        for y in range(y0_, y1_ + 1):
            for x in range(x0_, x1_ + 1):
                assert grid[y][x] == "T" and owner[y][x] is None, (x, y)
                alt[y][x] = "1"
    for dz_, l_ in enumerate(PRAINHA[2]):
        for dx_ in range(len(l_) // 2):
            if l_[2 * dx_] != " ":
                x, y = PRAINHA[0] + dx_, PRAINHA[1] + dz_
                assert grid[y][x] in "~T.", (x, y, grid[y][x])
                grid[y][x], alt[y][x] = l_[2 * dx_:2 * dx_ + 2]
    for (x, y), c_ in PE_DO_PAREDAO.items():
        assert grid[y][x] + alt[y][x] == "#1", (x, y)
        grid[y][x] = c_
    for q_ in mapa_grade.PEDRAS_DO_MAR:
        for x, y in mapa_grade.tiles_da_pedra(*q_):
            if y >= H:                                   # metade na moldura da borda do mundo
                continue
            assert grid[y][x] in "~R", (x, y, grid[y][x])
            grid[y][x] = "R"
    for k_, a_, b_ in EVENTO_MUDOU:                      # pessoa do GBA que no DS fica em outro tile
        (ox_, oy_) = report[k_]["origem"]
        for s_ in (pessoas, eventos):
            s_.discard((ox_ + a_[0], oy_ + a_[1])); s_.add((ox_ + b_[0], oy_ + b_[1]))
    for key, cfg in MATA_FORA.items():
        mata_fora(cfg, grid, alt, *report[key]["origem"])
    for key, (x0, y0, x1, y1) in mapa_grade.COSTA_ALTA.items():
        costa_alta(grid, alt, *report[key]["origem"], x0, y0, x1, y1)
    bloqueio_pelo_modelo(report, grid, alt, owner, pessoas, gatilhos, eventos)
    for (x0_, y0_, x1_, y1_), de_, para_, nivel_ in ACERTOS:
        for y in range(y0_, y1_ + 1):
            for x in range(x0_, x1_ + 1):
                assert grid[y][x] in de_, ("ACERTOS", x, y, grid[y][x])
                grid[y][x], alt[y][x] = para_ or grid[y][x], nivel_ or alt[y][x]
    return grid, alt, owner, report, objetos, pecas


SAIDA_FIXA = []                                          # (x, y do desenho, direcao): ressaltos de saida postos a mao


def costa_alta(grid, alt, gx, gy, x0, y0, x1, y1):
    """mar na frente de uma costa alta: a linha encostada na terra leva o barranco (mapa_grade), as outras, que ele esconde da
    camera, sao terra na altura da agua, com a margem oficial na ponta. Ninguem chega ali. Quem salvou surfando na faixa sai: o
    ressalto nao pula com Surf, entao a segunda linha e chao livre (o jogador desmonta), dali o ressalto leva a margem, e
    na margem usa Surf de novo (testado no emulador)"""
    for y in range(y0, y1):
        for x in range(x0, x1):
            t = (gx + x, gy + y)
            assert grid[t[1]][t[0]] == "~", ("costa sem mar", t)
            grid[t[1]][t[0]] = "." if y == y1 - 2 and x0 < x < x1 - 1 else "#"
            if y == y1 - 3:
                SAIDA_FIXA.append((*t, "PN"))


# (24/12, testador) mata de fora ao sul do largo do tunel da Liga, em coordenadas da Liga (linha 33 em diante = fora do
# mapa). As copas da mata (2 linhas logo abaixo do muro) escondiam o jogador em (19,30) e cobriam (18..21, 29..31); e
# nos dois degraus da mata (o paredao leste e o oeste continuam mata abaixo, nivel 1 no meio, 5 dos lados) o par de
# arvores ficava metade em cada nivel, e a arvore de baixo saia fatiada pela face do penhasco, com furos de grama.
#  - "faixa": as 2 primeiras linhas da mata de fora viram pedra (bloqueada como a arvore; fica sob as copas da linha
#    seguinte). Duas linhas: a varredura de pares 2x2 continua na mesma paridade e nada muda mais abaixo;
#  - "muro": o muro do largo (linha 32, bloqueado, antes coberto pelas copas) ganha arbustos de 1 tile (menos junto
#    aos dois degraus, onde a copa entraria na face);
#  - "degraus": o par de arvores que fica metade em cada nivel (x e x+1) vira pedra, cada tile no seu nivel: o degrau
#    fica no lugar (alinhado com o paredao do mapa, sem quina solta), a mata de baixo fica com pares inteiros e a copa
#    dela so encosta no pe da face; do lado alto fica a faixa de grama da beira, como no alto do paredao.
MATA_FORA = {"Liga": {"faixa": (16, 33, 31, 34), "muro": (18, 32, 29, 32), "degraus": [(30, 33, 40)],
                      # degrau oeste na coluna 17, a mesma da parede do mapa (as tres colunas descem para o nivel de
                      # baixo e o par 16-17, que ficaria metade em cada nivel, vira pedra; o par 18-19 fica inteiro embaixo)
                      "descer": [(17, 18, 33, 40)], "pedra": [(16, 17, 35, 40)]}}


def mata_fora(cfg, grid, alt, gx, gy):
    x0, y0, x1, y1 = cfg["faixa"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            assert grid[gy + y][gx + x] == "T", (x, y, grid[gy + y][gx + x])
            grid[gy + y][gx + x] = "#"
    x0, y0, x1, y1 = cfg["muro"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            assert grid[gy + y][gx + x] == "#", (x, y, grid[gy + y][gx + x])
            grid[gy + y][gx + x] = "T"
    for xa, xb, ya, yb in cfg.get("descer", ()):
        for y in range(ya, yb + 1):
            baixo = min(int(alt[gy + y][gx + x]) for x in range(xa, xb + 2))
            for x in range(xa, xb + 1):
                alt[gy + y][gx + x] = str(baixo)
    for xa, xb, ya, yb in cfg.get("pedra", ()):
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                assert grid[gy + y][gx + x] == "T", (x, y)
                grid[gy + y][gx + x] = "#"
    for x, ya, yb in cfg["degraus"]:
        for y in range(ya, yb + 1):
            assert alt[gy + y][gx + x] != alt[gy + y][gx + x + 1], ("sem degrau", x, y)
            for d in (0, 1):
                grid[gy + y][gx + x + d] = "#"


def folha(name, out):
    import render_map as rm
    from PIL import Image, ImageDraw
    j, L, w, h, vals = load_map(name)
    ts = rm.TilesetPair(L["primary_tileset"], L["secondary_tileset"])
    ids = sorted({v & 0x3FF for v in vals})
    cols, cell = 12, 40
    im = Image.new("RGB", (cols * cell, ((len(ids) + cols - 1) // cols) * (cell + 10)), (40, 40, 40)); d = ImageDraw.Draw(im)
    for k, mt in enumerate(ids):
        x, y = (k % cols) * cell, (k // cols) * (cell + 10)
        im.paste(ts.metatile(mt).resize((32, 32), Image.NEAREST), (x + 4, y + 2))
        d.text((x + 2, y + 34), f"{mt:03x}", fill=(255, 255, 0))
    im.save(out)


if __name__ == "__main__":
    if sys.argv[1] == "--folha":
        folha(sys.argv[2], sys.argv[3]); sys.exit()
    grid, alt, owner, report, objetos, pecas = build_global()
    for k, r in report.items():
        print(k, r["gba"], "origem", r["origem"], "tam", r["tam"], "metatiles sem tabela:", r["desconhecidos"])
    # doadores da area 2 (New Bark/Route 29); o 6 (Route 30, mesma area) da o material slope das escadas (22/12) e o
    # 14 (o pier da celula (25,12)) as tabuas da ponte, bridge_b e bridge_c (23/12)
    out = ["; desenho global de Dawnmere + Route 1 + Harvestvale, convertido do GBA por gba2grade.py (nao editar a mao)",
           "[doadores]", "2 0 5 4 6 14", "[tamanho]", f"{len(grid[0])} {len(grid)}", "[tiles]"] + ["".join(r) for r in grid] + ["[alturas]"] + ["".join(r) for r in alt] + ["[objetos]"] + objetos
    out += ["[pecas]"] + pecas
    out += ["[bordas]"] + [f"{report[k]['origem'][0] + x} {report[k]['origem'][1] + y} {d}"
                           for k, lst in BORDAS.items() for x, y, d in lst]
    pulos, presos = saidas_de_save(grid)
    pulos = [p for p in pulos if p[:2] not in {t[:2] for t in SAIDA_FIXA}] + SAIDA_FIXA
    out += [f"{x} {y} {d}" for x, y, d in pulos]
    print(f"saidas de save: {len(pulos)} tile(s) com ressalto para fora; sem saida: {presos}")
    open(sys.argv[1], "w").write("\n".join(out) + "\n")
    json.dump(report, open(sys.argv[1] + ".json", "w"), indent=1)
    print(f"bloqueio pelo modelo: {sum(1 for r in BLOQUEIO_MUDOU if r[2] != r[3])} tile(s) mudam")
    for r in BLOQUEIO_MUDOU:                             # relatorio por tile (x, y do desenho)
        print("bloqueio", *r[:5], "|", r[5])
    for k, lst in MATO_MUDADO.items():                   # forma do mato (suavizar_mato): mapas e tiles trocados
        if lst:
            print(f"mato alto {k}: {sum(b == '.' for *_, b in lst)} tile(s) de mato -> grama, "
                  f"{sum(b == 'e' for *_, b in lst)} de grama -> mato: {[(x, y, b) for x, y, _, b in lst]}")
