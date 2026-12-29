#!/usr/bin/env python3
"""Eventos de Dawnmere e da Route 1 nas posicoes do GBA (CP-DS-03B, etapas 3 e 4).

Os eventos ja portados no CP-DS-01/02 (zonas 057_T20 = Dawnmere e 030_R29 = Route 1) ficam com os mesmos scripts e
textos; so mudam de lugar, para os tiles do mapa do GBA no desenho global (gba2grade.py):
  mundo = (X0 + x_global, Z0 + z_global) (lunia_mundo.py); global = tile do GBA + origem do mapa no desenho
  (Dawnmere/LittlerootTown (2, 2); Route 1/Route101 (36, 19)).
Os NPCs ficam parados olhando para o lado do GBA (tipos de movimento do HGSS: 14 cima, 15 baixo, 16 esquerda,
17 direita, conferidos nos eventos originais).
Gera os patches da pasta de conteudo (07xx), sobre o estado da pasta de conteudo ja aplicado no hg-engine pelo build.sh (sem
estes patches: reverta-os com patch -R antes de regenerar):
  0700-dawnmere-eventos-gba.patch   (zone_event/057_T20.json)
  0701-dawnmere-trava-leste.patch   (scr_seq_0842_T20.s: a saida volta a ser a leste; o passo de volta e para oeste)
  0702-route1-eventos-gba.patch     (zone_event/030_R29.json)
  0703-harvestvale-eventos-gba.patch (zone_event/064_T21.json)
  0704-harvestvale-saida-sul.patch  (scr_seq_0850_T21.s: a saida para a Route 2 e a do sul, como no GBA)
  0705-harvestvale-loja-especial.patch (zone_event/065_T21FS0101.json: o vendedor especial aparece, 23/12)
  0706-route2-r30-eventos-gba.patch (zone_event/031_R30.json: Route 2, linhas 0-31 do GBA)
  0710-breezeport-eventos-gba.patch (zone_event/074_T26.json: Breezeport, mais o fim da Route 2 na linha dividida;
                                    20/12: as saidas das casas R0301, R0501 e R0601 nos ids certos)
  0711-breezeport-scripts.patch     (scr_seq_0911_T26.s: placa e porta da Route 2, saida oeste para a Route 3, a pe)
  0714-route3-eventos-gba.patch     (zone_event/040_R39.json: Route 3 original, header da Route 39)
  0715-route3-placas.patch          (scr_seq_0249_R39.s: as 3 placas da Route 3)
  0716-route3-itens.patch           (scr_seq_0141.s: Big Pearl, Great Ball e Revive)
  0717-ferralia-eventos-gba.patch   (zone_event/073_T25.json: Ferralia original, header de Goldenrod)
  0718-ferralia-scripts.patch       (scr_seq_0885_T25.s: NPCs, placas, patio de cargas, porta do ginasio e portao leste)
  0719-ferralia-ginasio-eventos.patch (zone_event/133_T25GYM0101.json: Vessel e os treinadores do ginasio)
  0721-route4-eventos-gba.patch     (zone_event/035_R34.json: Route 4 original, header da Route 34)
  0722-route4-scripts.patch         (scr_seq_0237_R34.s e scr_seq_0141.s: comerciante, placas, porta e itens)
  0723-portao-ferralia-route4.patch (zone_event/094_R31R0101.json, event_R31R0101.inc e scr_seq_0231_R31R0101.s: a casa de
                                    portao entre Ferralia e a Route 4 e o guarda, que so deixa passar com a insignia)
  0781-portao-ferralia-route3.patch (zone_event/098_R35R0101.json: a casa de portao entre a Route 3 e Ferralia)
  0782-portao-passway-storm.patch (zone_event/138_R43R0101.json: a casa de portao entre a Passway e a Storm Trail)
  0724-tradepost-eventos-gba.patch  (zone_event/051_T06.json: Tradepost original, header de Vermilion)
  0725-tradepost-scripts.patch      (event_T06.inc: scripts 014-017 do overlay; scr_seq_0141.s: a Great Ball)
  0726-tradepost-interiores-portas.patch (saidas da estacao de Saffron e da casa do relembrador de Blackthorn; NPCs
                                    do HGSS que saem delas)
  0727-tradepost-interiores.patch   (Centro, Mart e casa de Tradepost: NPCs do GBA)
  0728-route5-eventos-gba.patch     (zone_event/011_R06.json: Route 5 original, header da Route 6)
  0729-route5-scripts.patch         (event_R06.inc: scripts 002-004 do overlay da Route 6; scr_seq_0141.s: os itens)
  0730-pillarton-eventos-gba.patch  (zone_event/016_R11.json: Pillarton original, header da Route 11)
  0731-pillarton-scripts.patch      (event_R11.inc: scripts 004-013 do overlay; o script de carga da Route 11 sai)
  0732-pillarton-interiores-portas.patch (saidas do Centro e do Mart de Saffron, do ginasio e da casa de Vermilion;
                                         o ginasio do Tchum no de Vermilion, etapa 2; os NPCs do
                                         GBA nos interiores, etapa 3)
  0733-route6-eventos-gba.patch     (zone_event/026_R25.json: Route 6 original, header da Route 25)
  0734-route6-scripts.patch         (script de nivel da Route 25 vazio; scr_seq_0141.s: os itens)
  0735-serenia-eventos-gba.patch    (zone_event/049_T04.json: Serenia original, header de Cerulean)
  0736-serenia-scripts.patch        (event_T04.inc: scripts 014-016 do overlay; o script de nivel de Cerulean sai)
  0737-serenia-ginasio.patch        (zone_event/382_T04GYM0101.json e o script de nivel vazio: o ginasio da Jade)
  0738-serenia-interiores.patch     (Centro, Mart e casas de Serenia: NPCs do GBA)
  0739-route7-eventos-gba.patch     (zone_event/014_R09.json: Route 7 original, header da Route 9)
  0740-route7-scripts.patch         (event_R09.inc: scripts 001-004 do overlay; scr_seq_0141.s: os itens)
  0741-horizon-eventos-gba.patch    (zone_event/052_T07.json: Horizon original, header de Celadon; saidas do Mart e
                                    das casas de Fuchsia que Horizon usa)
  0742-horizon-scripts.patch        (script de nivel de Celadon vazio)
  0743-horizon-estacao.patch        (zone_event/233_D35R0102.json e o script de nivel vazio: a estacao do lago)
  0744-horizon-ginasio.patch        (zone_event/426_T03GYM0101.json e o script de nivel vazio: o ginasio da Chelsia)
  0745-horizon-pavilhao-interiores.patch (o Star Pavilion na Celadon Mansion 1F, o Centro e a casa 1 de Horizon;
                                    event_T07R0201.inc e event_T08FS0101.inc: os scripts novos dos overlays)
  0746-route13-eventos-gba.patch    (zone_event/025_R24.json: Route 13 original, header da Route 24)
  0747-route13-scripts.patch        (script de nivel da Route 24 vazio; scr_seq_0141.s: os itens)
  0748-route8-eventos-gba.patch     (zone_event/012_R07.json: Route 8 original, header da Route 7 de Kanto)
  0749-route8-scripts.patch         (event_R07.inc: scripts 002-005 do overlay; scr_seq_0141.s: os itens)
  0751-passway-eventos-gba.patch    (zone_event/377_R16R0301.json: Passway Village)
  0752-passway-scripts.patch        (event_R16R0301.inc: scripts 001-008 do overlay; script de nivel vazio)
  0754-passway-interiores.patch     (Centro, Mart e casa 1 de Lavender, casa 2 de Lavender e casa simples de Pewter:
                                     saidas e NPCs do GBA; scripts novos das casas 2 e 3 no include)
  0755-route9-eventos-gba.patch     (zone_event/015_R10.json: Route 9 original, header da Route 10 de Kanto;
                                     zone_event/445_R07R0101.json: a casa de portao entre a Passway e a Route 9)
  0756-route9-scripts.patch         (script de nivel da Route 10 vazio; scr_seq_0141.s: os itens)
  0757-voltara-eventos-gba.patch    (Voltara etapa 1: zona de Saffron e as saidas dos interiores)
  0759-voltara-data-center.patch    (Voltara etapa 2: o Data Center nos dois andares da Silph Co., zonas 359/360 e os
                                     scripts de nivel vazios)
  0760-voltara-ginasio.patch        (Voltara etapa 3: o ginasio do Hoc no de Saffron, zona 366 e o script de nivel
                                     vazio)
  0761-voltara-estacao.patch        (Voltara etapa 4: a estacao no terminal do porto de Olivine, zona 226 e o script de
                                     nivel vazio)
  0758-voltara-scripts.patch        (script de nivel de Saffron vazio)
  0762-route10-eventos-gba.patch    (zone_event/088_W19.json: Route 10 original, header da Route 19 de Kanto)
  0763-route10-itens.patch          (scr_seq_0141.s: Deep Sea Scale, Damp Rock e Max Repel)
  0777-route12-eventos-gba.patch    (18/12: zone_event/017_R12.json: Route 12 River Bend, header da Route 12 de Kanto)
  0778-route12-scripts.patch        (18/12: script de nivel da Route 12 de Kanto vazio; scr_seq_0141.s: a Mystic Water)
  0764-tidemouth-eventos-gba.patch (zone_event/054_T09.json: Tidemouth original, header de Cinnabar; saidas dos
                                   interiores)
  0765-tidemouth-scripts.patch     (event_T09.inc: scripts 005-016 do overlay; script de nivel de Cinnabar vazio;
                                   event_T09PC0101.inc: script 003 do overlay 0816)
  0766-tidemouth-complexo.patch    (Tidemouth etapa 2: o complexo da Team Palm no B2F e no B3F do Rocket Hideout,
                                   zonas 234 e 235 e os scripts de nivel vazios)
  0767-route11-eventos-gba.patch   (zone_event/090_W21.json: Route 11 original, header da Route 21 de Kanto;
                                   zone_event/055_T10.json: a saida do Indigo Plateau para o tunel da Liga)
  0768-route11-scripts.patch       (event_W21.inc: scripts 002-004 do overlay 0961; script de nivel da Route 21 vazio;
                                   scr_seq_0141.s: Full Restore, Max Revive e PP Max)
  0769-liga-saguao.patch           (zone_event/271_T10R0101.json: o saguao da Liga; o 2o guarda da passagem para as
                                   salas, o rival e os NPCs do HGSS que o GBA nao tem)
  0770-liga-campeao.patch          (zone_event/276_T10R0601.json: a sala do campeao; a Mary e o Prof. Oak escondidos)
  0771-liga-bonecos.patch          (zone_event/273_T10R0301.json e 274_T10R0401.json: bonecos provisorios do Riven
                                   (Psychic M) e do Du (Black Belt))
  0772-poscreditos-quarto.patch    (scr_seq_0619_T20R0202_hdr.s: tabela de quadros do quarto do jogador, que roda o
                                   script 002 do overlay 0846, o PC que apita no pos-creditos)
  0773-storm-trilha-eventos.patch  (Cap. 12 etapa 1: zone_event/029_R28.json e 087_T31.json, a Storm Trail com os 3
                                   itens e a saida sul (17/12: setas para o alto da escada da Passway); scripts de nivel da Route 28 e do Mt. Silver vazios.
                                   Etapa 1b (17/12): na zona 087_T31 tambem a crista e o cume: 2 itens, a placa da
                                   cabana, a porta da cabana e a boca da caverna.
                                   So 0773 e 0774: eventos_gba.py --storm-trilha HG_ENGINE PASTA, com os dois revertidos)
  0774-storm-interiores.patch      (Cap. 12 etapa 1b: zone_event/267_R26R0101.json (cabana da Joy), 416_D41R0105.json
                                   (caverna do Steven: montanhista e 3 itens) e 478_D52R0103.json (epilogo); scripts de
                                   nivel da caverna e do epilogo vazios; .equ dos scripts novos (placa da crista,
                                   montanhista) nos includes; itens da caverna (scr_seq_0141); banco de textos 636 no
                                   header da caverna (armips/asm/hollowtide_cabecalhos.s, criado pelo 0750)
                                   (17/12, etapa 2a: as 8 bolas com flags proprias (flags.json); Steven e Leon, os
                                   gatilhos das cenas e a Cynthia com os gatilhos dela (0773); o header do T31 roda o
                                   script 006 do overlay 0949 (Cynthia de lado); a Joy e a Chansey na cabana (0774);
                                   .equ dos scripts novos do R28 e do T31. Os scripts: overlays 0223 (trilha), 0949
                                   (crista), 0219 (cabana). A musica da luta da Cynthia: 0775, feito a mao)
                                   (17/12, etapa 2b: Tavinho, Doge, a cena e o vento no cume (0773); o header do T31
                                   ganha o tipo 2 (Doge escondido) e a tabela de quadros do fim; o epilogo com o Kyogre,
                                   o Doge e a tabela de quadros da cena (0774); trovoada nos headers 32 e 90. Scripts:
                                   overlays 0949 (cume) e 0135 (epilogo))
Uso: eventos_gba.py HG_ENGINE PASTA_SAIDA   |   eventos_gba.py --ferralia HG_ENGINE PASTA_SAIDA
"""
import difflib, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
import ferralia_cidade as FC
import mar
from lunia_mundo import X0, Z0, ORIGENS, gba   # canto do desenho na matriz 0 e de cada mapa do GBA no desenho
HG = None
_FLAGS = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "hollowtide_ds/data/flags.json")))
_TRANCADAS = list(FC.TRANCADAS.values())                # portas sem interior de Ferralia (placa "trancada")
CARGO = _FLAGS["FLAG_HT_FERRALIA_CARGO_DONE"]           # flag do HGSS por tras da do Hollowtide (para o JSON de zona)
TRADEPOST = _FLAGS["FLAG_HT_TRADEPOST_DONE"]
AGUA = _FLAGS["FLAG_HT_PILLARTON_WATER"]
OLHA = {"cima": (14, 0), "baixo": (15, 1), "esquerda": (16, 2), "direita": (17, 3)}

ZONAS = {
    "057_T20": dict(
        origem=ORIGENS["Dawnmere"],
        # script do evento do DS -> (tile do GBA, lado para onde olha) no LittlerootTown
        objetos={"_EV_scr_seq_T20_015 + 1": ((23, 18), "baixo"),     # guia (Palm040_Guide)
                 "_EV_scr_seq_T20_001 + 1": ((11, 24), "baixo"),     # vizinho (Palm040_Neighbor)
                 "_EV_scr_seq_T20_017 + 1": ((27, 10), "baixo")},    # mirante (Palm051_OverlookNpc; GBA 23,10, tapado pelo telhado da casa)
        placas={"_EV_scr_seq_T20_013 + 1": (15, 9),                  # Palm040_LabSign
                "_EV_scr_seq_T20_007 + 1": (11, 19),                 # Palm040_HomeSign
                "_EV_scr_seq_T20_016 + 1": (18, 16),                 # Palm040_NeighborSign
                "_EV_scr_seq_T20_014 + 1": (17, 19)},                # Palm040_TownSign
        # placa da Route 1 do CP-DS-01 (script 19): sai; no GBA a Route 1 tem as placas norte e sul (0702)
        tirar_placas={"19"},
        # placa do mirante do rio (Palm064_RiverLookout), 24/12: tinha so o modelo. Usa o script 018 do overlay 0842 (19,
        # contado de 1), que sobrou da placa da Route 1
        novos_bg=[{"script": "19", "type": 1, "gba": (24, 10), "player_facing_dir": 4}],
        # warps por destino; o GBA tem 3 portas. Os dois warps do HGSS sem par ficam nas portas decorativas (tiles
        # bloqueados, inalcancaveis), para os interiores continuarem com a volta valida.
        warps={"MAP_T20R0201": (2, 9),     # casa do jogador (T20R0201/0202) = BRENDANS_HOUSE (o jogo novo comeca nela)
               "MAP_T20R0101": (13, 8),    # laboratorio (T20R0101): porta do modelo, 1 tile a oeste do warp do GBA (14,8)
               "MAP_T20R0301": (20, 16),   # casa vizinha = MAYS_HOUSE
               "MAP_T20R0401": (8, 23),    # sem par no GBA: porta decorativa (bloqueada)
               "MAP_T20R0102": (20, 23)},  # sem par no GBA: porta decorativa (bloqueada)
        # trava da saida (Palm040_ExitEast): os tiles do GBA (33, 21-22); Dawnmere inteira fica numa celula so
        coord={"_EV_scr_seq_T20_002 + 1": ("gba", 33, 21, 1, 2)},
    ),
    "030_R29": dict(
        origem=ORIGENS["Route1"],
        objetos={"_EV_scr_seq_R29_002 + 1": ((12, 6), "esquerda"),   # andarilho (Palm050_Walker)
                 "485 - 1 + _std_npc_trainer": ((22, 25), "esquerda"),   # Kai (TRAINER_PALM_KAI)
                 "487 - 1 + _std_npc_trainer": ((17, 39), "direita"),    # Min (TRAINER_PALM_MIN)
                 "std_itemball_r29_potion": ((13, 24), None)},           # Potion
        placas={"_EV_scr_seq_R29_005 + 1": (7, 21),                  # Palm050_NorthSign
                "_EV_scr_seq_R29_004 + 1": (6, 48)},                 # Palm050_SouthSign
        tirar_placas=set(), warps={}, coord={},
        # arvore de frutas do GBA (Oran, 37,46): o HGSS nao tem arvore de frutas no campo; vira arvore de Apricorn
        # (diretor, 25/11). Numero 5: livre (era de uma das arvores das Routes 29-31, que o conteudo tirou)
        novos_obj=[{"de": "040_R39", "script": "std_apricorn_tree", "mapa": "Route1", "gba": (37, 46),
                    "campos": {"param0": 5}}],
        
    ),
    "064_T21": dict(
        origem=ORIGENS["Harvestvale"],
        # as linhas 0-4 de Harvestvale caem numa celula da Route 1 (um header por celula): o fazendeiro e a chegada
        # descem 3 linhas (GBA (11,3) e linha 2), para ficarem na zona de Harvestvale
        objetos={"_EV_scr_seq_T21_000 + 1": ((11, 6), "esquerda"),   # fazendeiro (Palm060_Farmer / Palm071)
                 "_EV_scr_seq_T21_004 + 1": ((7, 32), "baixo")},     # recruta da Team Palm no quiosque (Palm060_Kiosk)
        placas={"_EV_scr_seq_T21_006 + 1": (12, 11),                 # Palm060_Welcome
                "_EV_scr_seq_T21_005 + 1": (7, 22),                  # Palm060_GymSign
                "_EV_scr_seq_T21_007 + 1": (20, 35),                 # Palm060_ClosedRoad
                "_EV_scr_seq_T21_008 + 1": (10, 32),                 # Palm060_KioskSign
                "_EV_scr_seq_T21_009 + 1": (27, 23),                 # valvula = Palm062_WaterSign
                "12": (26, 19),                                      # Palm062_CoffeeSign
                "13": (16, 34),                                      # Palm064_DryingYard
                "14": (24, 18)},                                     # Palm064_WaterBoard
        tirar_placas=set(),
        warps={"MAP_T21PC0101": (12, 21),     # Centro Pokemon
               "MAP_T21FS0101": (23, 31),     # Poke Mart
               "MAP_T21R0301": (17, 11),      # OLDALE_TOWN_HOUSE1
               "MAP_T07GYM0101": (5, 21),     # ginasio do Nevard
               "MAP_T21R0501": (21, 18)},     # OLDALE_TOWN_HOUSE2
        coord={"_EV_scr_seq_T21_001 + 1": ("gba", 8, 5, 4, 1),       # chegada pelo norte (Palm072_Arrival, GBA linha 2)
               "_EV_scr_seq_T21_002 + 1": ("gba", 17, 35, 3, 1),     # saida sul para a Route 2 (Palm080_LeaveColheita)
               "_EV_scr_seq_T21_003 + 1": ("gba", 5, 22, 1, 1)},     # porta do ginasio fechada: o tile abaixo da porta
    ),
    # loja de Harvestvale (0705): (23/12, diretor: "pode") o vendedor especial do HeartGold volta, com a lista oficial
    # (std_special_mart 0). O HGSS o esconde pela FLAG_HIDE_CHERRYGROVE_MART_SPECIAL_CLERK, ligada no jogo novo (0149) e que nada
    # em Lunia desliga; sem flag no objeto, ele aparece tambem nos saves antigos
    "065_T21FS0101": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                          objetos={"_EV_scr_seq_T21FS0101_003 + 1": ((2, 4), None, {"hidden_flag": "FLAG_NOTHING"})}),
    # Route 2 (PalmRoute02): as linhas 0-31 caem nas celulas de header R30, as 32-47 nas de header R31 (as duas zonas
    # que ja eram a Route 2 do prototipo)
    "031_R30": dict(
        origem=ORIGENS["Route2"],
        objetos={"488 - 1 + _std_npc_trainer": ((26, 13), "esquerda"),   # Liang (Palm080_RouteLIANG)
                 "489 - 1 + _std_npc_trainer": ((16, 27), "direita"),    # Mei Lan (Palm080_RouteMEI_LAN)
                 "std_itemball_r30_potion": ((7, 26), None)},            # Super Potion
        placas={"_EV_scr_seq_R30_005 + 1": (16, 3)},                     # Palm080_RouteSignNorth
        tirar_placas={"_EV_scr_seq_R30_006 + 1"},   # porta trancada: a casa fica nas linhas do R31 (scr_seq_R31_003)
        warps={}, coord={},
    ),
    # Breezeport (PalmBrisa), header de Olivine (T26). A linha de blocos 5 e dividida com o fim da Route 2 e fica com
    # o header de Breezeport: Qin, a placa sul e a porta trancada da Route 2 entram nesta zona (novos_*)
    "074_T26": dict(
        origem=ORIGENS["Brisa"],
        objetos={"1": ((45, 29), "baixo"),        # artista, anfitria do festival (Palm080_BrisaHost)
                 "2": ((21, 8), "esquerda"),      # Palm093_Greeter
                 "5": ((30, 25), None),           # Palm093_PlazaGirl
                 "6": ((47, 7), "esquerda"),      # Palm093_LookoutHiker
                 "7": ((20, 41), None),           # Palm093_BeachWoman
                 "8": ((36, 44), "baixo"),        # Palm093_Fisherman
                 "9": ((50, 36), None),           # Palm093_JayFan
                 "10": ((64, 46), "baixo"),       # Palm093_KeeperOldMan
                 "11": ((12, 31), None),          # Palm093_PumpWife
                 "12": ((36, 19), None),          # Palm093_StoreKid (fala do Poke Mart)
                 "14": ((49, 30), "baixo")},      # Palm093_FestivalBeauty
        placas={"15": (22, 3),                    # Palm080_BrisaSign
                "16": (50, 28),                   # Palm090_TheaterSign
                "17": (27, 21),                   # Palm090_PalmPoster
                "18": (2, 37),                    # Palm090_EastSign (Route 3)
                "19": [(62, 43), (63, 43)],       # Palm092/Palm280_KeeperHouse
                "20": (12, 21), "21": (33, 22), "22": (60, 35)},   # lampioes do festival (Palm090_CityLamp1-3)
        tirar_placas=set(),
        warps={"MAP_T26GYM0101": (47, 27),        # Teatro (ginasio da Jay)
               "MAP_T26PC0101": (23, 16), "MAP_T26FS0101": (14, 16),
               "MAP_T26R0301": (4, 24), "MAP_T26R0501": (15, 24), "MAP_T26R0601": (4, 31),
               "MAP_R31R0101": (56, 33)},         # guarita do prototipo: sem uso (porta decorativa da loja, bloqueada)
        coord={"23": ("gba", 47, 28, 1, 1),       # porta do Teatro fechada ate as luzes: o tile abaixo da porta
               "24": ("gba", 0, 32, 1, 28)},      # saida para a Route 3: a borda oeste do GBA (Palm090_ToRoute03)
        novos_bg=[{"script": "3", "type": 1, "mapa": "Route2", "gba": (17, 40), "player_facing_dir": 4},   # placa sul
                  {"script": "4", "type": 1, "mapa": "Route2", "gba": (14, 36), "player_facing_dir": 4}],  # porta trancada
        novos_obj=[{"de": "032_R31", "script": "490 - 1 + _std_npc_trainer", "mapa": "Route2", "gba": (21, 35),
                    "lado": "esquerda"}],   # Qin
    ),
    # saidas das casas de Breezeport (20/12, saida para o "limbo"): o 0690 tirou os warps do farol (3) e do porto (8) de
    # Olivine e os ids dos outros mudaram (casas 6, 7, 4 -> 5, 6, 3), mas as casas continuavam saindo nos ids antigos: a
    # R0501 saia no warp 7, que nao existe mais (o jogador caia no vazio), a R0301 saia na porta da R0501 e a R0601 na
    # porta decorativa da loja (warp 4, tile bloqueado). Agora cada casa sai na propria porta (main confere os ids)
    "214_T26R0301": dict(origem=(0, 0), objetos={}, placas={}, tirar_placas=set(), warps={}, coord={},
                         destinos={0: ("MAP_T26", 5)}),
    "215_T26R0501": dict(origem=(0, 0), objetos={}, placas={}, tirar_placas=set(), warps={}, coord={},
                         destinos={0: ("MAP_T26", 6)}),
    "216_T26R0601": dict(origem=(0, 0), objetos={}, placas={}, tirar_placas=set(), warps={}, coord={},
                         destinos={0: ("MAP_T26", 3)}),
    # Route 3 (PalmRoute03), header da Route 39 (a Route 3 do prototipo, area de Olivine). Os eventos do HGSS que nao
    # existem em Lunia (Miltanks, fazendeiro, Cameron, Jasmine, a arvore de Apricorn) ficam escondidos; os 4
    # treinadores da Route 39 viram 4 dos 5 da Route 3 (ids ja convertidos no 0100) e o 5o e um objeto novo
    "040_R39": dict(
        origem=ORIGENS["Route3"],
        objetos={"TRAINER_SAILOR_EUGENE - 1 + _std_npc_trainer": ((36, 62), "esquerda", {     # Rui (Palm100_RouteRUI)
                     "script": "472 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_FISHING_2", "param0": 4}),
                 "TRAINER_POKEFAN_M_DEREK - 1 + _std_npc_trainer": ((43, 44), "esquerda", {  # Tomas
                     "script": "401 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSBOY3", "param0": 3}),
                 "TRAINER_POKEFAN_RUTH - 1 + _std_npc_trainer": ((12, 26), "direita", {      # Bento
                     "script": "432 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_MOUNT_2", "param0": 3}),
                 "TRAINER_PSYCHIC_M_NELSON - 1 + _std_npc_trainer": ((33, 30), "esquerda", { # Iara
                     "script": "426 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_PICNICGIRL_2", "param0": 2}),
                 "std_itemball_r39_tm60": ((3, 74), None)},          # Big Pearl (0716: o script de item troca o TM60)
        esconder={"_EV_scr_seq_R39_000 + 1", 0, "std_apricorn_tree", "_EV_scr_seq_R39_006 + 1", "_EV_scr_seq_R39_007 + 1"},
        placas={"_EV_scr_seq_R39_003 + 1": (28, 3),                  # Palm100_SignPlateau (0715)
                "_EV_scr_seq_R39_004 + 1": (42, 54),                 # Palm100_SignBeach
                "_EV_scr_seq_R39_005 + 1": (19, 61)},                # porta trancada da casa da praia (Palm280_DoorLocked)
        tirar_placas={"std_hiddenitem_r39_nugget", "std_hiddenitem_r39_pp_up", "std_hiddenitem_r39_x_attack",
                      "std_hiddenitem_r39_t26_full_heal"},            # itens escondidos do HGSS: o GBA nao tem
        # os warps da fazenda (casa e celeiro da Route 39) ficam no telhado da casa da praia (tiles bloqueados)
        warps={"MAP_R39R0101": (19, 58), "MAP_R39R0201": (20, 58)},
        # (24/12) casa de portao no fim da estrada (R35R0101, a da saida norte de Goldenrod): warps 2 e 3, porta sul dela
        novos_warp=[((x - ORIGENS["Route3"][0], z_ - ORIGENS["Route3"][1]), "MAP_R35R0101", 0) for x, z_ in FC.PORTAO_R3_FORA],
        coord={}, tirar_coord={"_EV_scr_seq_R39_002 + 1"},
        novos_obj=[{"de": "040_R39", "script": "TRAINER_SAILOR_EUGENE - 1 + _std_npc_trainer", "mapa": "Route3",
                    "gba": (30, 8), "lado": "baixo",                  # Davi (Palm100_RouteDAVI)
                    "campos": {"script": "439 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_CAMPBOY_2", "param0": 2}},
                   {"de": "039_R38", "script": "std_itemball_r38_max_potion", "mapa": "Route3", "gba": (18, 29)},   # Great Ball
                   {"de": "039_R38", "script": "std_itemball_r38_lax_incense", "mapa": "Route3", "gba": (8, 9)}],   # Revive
    ),
    # Ferralia (PalmFerralia), header de Goldenrod (T25). Os NPCs e placas de Goldenrod ganham scripts simples com as
    # falas do GBA (0718); os da invasao da Equipe Rocket que sobram ficam escondidos. O evento do patio de cargas
    # (dono do patio e os dois recrutas, que destrava o ginasio) e o interior do ginasio ficam para a proxima etapa:
    # ate la a porta do ginasio fica trancada.
    # (24/12) Ferralia nova: posicoes das portas, placas e pessoas em ferralia_cidade.py (desenho proprio, casas de portao
    # da Route 3 e da Route 4)
    "073_T25": dict(
        origem=ORIGENS["Ferralia"],
        objetos={"_EV_scr_seq_T25_000 + 1": (*FC.PESSOAS["000"], {"graphics_id": "SPRITE_MAN1", "hidden_flag": "FLAG_NOTHING"}),
                 "_EV_scr_seq_T25_001 + 1": (*FC.PESSOAS["001"], {"graphics_id": "SPRITE_WORKMAN", "hidden_flag": "FLAG_NOTHING"}),
                 "_EV_scr_seq_T25_002 + 1": (*FC.PESSOAS["002"], {"graphics_id": "SPRITE_GENTLEMAN", "hidden_flag": "FLAG_NOTHING"}),
                 "_EV_scr_seq_T25_003 + 1": (*FC.PESSOAS["003"], {"graphics_id": "SPRITE_BOY1", "hidden_flag": "FLAG_NOTHING"}),
                 "_EV_scr_seq_T25_004 + 1": (*FC.PESSOAS["004"], {"graphics_id": "SPRITE_MAN2", "hidden_flag": "FLAG_NOTHING"}),
                 "_EV_scr_seq_T25_005 + 1": (*FC.PESSOAS["005"], {"graphics_id": "SPRITE_WOMAN2", "hidden_flag": "FLAG_NOTHING"}),
                 "_EV_scr_seq_T25_006 + 1": (*FC.PESSOAS["006"], {"graphics_id": "SPRITE_ASSISTANTM", "hidden_flag": "FLAG_NOTHING"}),
                 "_EV_scr_seq_T25_007 + 1": (*FC.PESSOAS["007"], {"graphics_id": "SPRITE_OLDWOMAN1", "hidden_flag": "FLAG_NOTHING"}),
                 # patio de cargas: Vessel e os dois recrutas da Team Palm; somem com FLAG_HT_FERRALIA_CARGO_DONE (a flag
                 # do HGSS por tras dela: o JSON de zona nao inclui hollowtide_flags.inc)
                 "_EV_scr_seq_T25_008 + 1": (*FC.PESSOAS["008"], {"graphics_id": "SPRITE_BIGMAN", "hidden_flag": CARGO}),
                 "_EV_scr_seq_T25_009 + 1": (*FC.PESSOAS["009"], {"script": "448 - 1 + _std_npc_trainer", "trainer_type": 1,
                                                                   "param0": 2, "hidden_flag": CARGO}),
                 "_EV_scr_seq_T25_010 + 1": (*FC.PESSOAS["010"], {"script": "447 - 1 + _std_npc_trainer", "trainer_type": 1,
                                                               "param0": 2, "hidden_flag": CARGO})},
        esconder={"_EV_scr_seq_T25_011 + 1",
                  "_EV_scr_seq_T25_012 + 1", "_EV_scr_seq_T25_013 + 1", "_EV_scr_seq_T25_014 + 1", "_EV_scr_seq_T25_015 + 1",
                  "_EV_scr_seq_T25_016 + 1", "_EV_scr_seq_T25_030 + 1", "_EV_scr_seq_T25_031 + 1", "_EV_scr_seq_T25_032 + 1", 0},
        placas={"_EV_scr_seq_T25_019 + 1": FC.PLACAS["cidade"][0],   # Palm101_CitySign
                "_EV_scr_seq_T25_020 + 1": FC.PLACAS["ginasio"][0],  # Palm101_GymSign
                "_EV_scr_seq_T25_021 + 1": FC.PLACAS["sede"][0],     # Palm101_HQSign
                "_EV_scr_seq_T25_022 + 1": FC.PLACAS["patio"][0],    # Palm101_YardSign
                "_EV_scr_seq_T25_023 + 1": FC.PLACAS["Route 4"][0],  # Palm101_Route4Sign
                "_EV_scr_seq_T25_027 + 1": FC.PLACAS["estacao"][0],  # placa da estacao (24/12, texto proprio)
                "_EV_scr_seq_T25_024 + 1": _TRANCADAS[0]},           # Palm280_DoorLocked (as outras em novos_bg)
        tirar_placas={"_EV_scr_seq_T25_026 + 1", "_EV_scr_seq_T25_028 + 1",
                      "_EV_scr_seq_T25_029 + 1", "_EV_scr_seq_T25_025 + 1",      # 025: placa do plato da Route 3 (040_R39)
                      "std_hiddenitem_r34_t25_super_potion"},
        novos_bg=[{"script": "_EV_scr_seq_T25_024 + 1", "type": 1, "gba": p, "player_facing_dir": 4}
                  for p in _TRANCADAS[1:]],
        # o ginasio abre depois do patio de cargas: gatilho no tile da frente da porta (script 026, sem placa agora)
        novos_coord=[{"script": "_EV_scr_seq_T25_026 + 1", "gba": (FC.PORTAS["ginasio"][0], FC.PORTAS["ginasio"][1] + 1), "width": 1, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4003"}],
        # portas do GBA -> interiores de Goldenrod no mesmo papel; os warps de Goldenrod sem par vao para o telhado da
        # estacao (tiles bloqueados)
        warps={"MAP_T25R0501": FC.PORTAS["estacao"], "MAP_T25PC0101": FC.PORTAS["Centro Pokemon"],
               "MAP_T25R1001": FC.PORTAS["loja de departamentos"], "MAP_T25R0301": FC.PORTAS["casa 1"],
               "MAP_T25R0401": FC.PORTAS["casa 2"], "MAP_T25R0801": FC.PORTAS["casa 3"],
               "MAP_T25R0901": FC.PORTAS["avaliador de nomes"], "MAP_T25R0201": FC.PORTAS["bicicletaria"],
               "MAP_T25GYM0101": FC.PORTAS["ginasio"], "MAP_R35R0101": FC.PORTAO_R3, "MAP_T25R0601": (53, 15),
               "MAP_T25SP0101": (54, 15), "MAP_D23R0101": (55, 15), "MAP_D37R0101": (56, 15), "MAP_T25R1201": (57, 15)},
        # portao da Route 3 (24/12): os warps 0 e 1 (a saida norte de Goldenrod) levam a porta norte do R35R0101
        destinos={0: ("MAP_R35R0101", 1), 1: ("MAP_R35R0101", 1)},
        # portao da Route 4: a rua termina em setas de warp que levam a casa de portao R31R0101 (warps 17 e 18; a porta
        # oeste do portao volta para o 17). O gatilho do portao fechado (script 017) sai
        coord={}, tirar_coord={"_EV_scr_seq_T25_017 + 1"},
        novos_warp=[(p, "MAP_R31R0101", 0) for p in FC.PORTAO_R4],
    ),
    # Route 4 (PalmRoute04), header da Route 34 (area 5, a de Goldenrod). Tres dos treinadores da Route 34 viram Yue,
    # Qiao e Mara (ids ja convertidos no 0100); a moca da creche vira o comerciante; as duas bolas de item da Route 34 e
    # a da Route 35 (fora de Lunia) viram a Super Potion e as duas Oran Berries do GBA (0722). Os do HGSS que sobram
    # (creche, policial, as gemeas, Brandon) ficam escondidos; os warps da creche vao para o telhado do galpao.
    "035_R34": dict(
        origem=ORIGENS["Route4"],
        objetos={"TRAINER_YOUNGSTER_SAMUEL - 1 + _std_npc_trainer": ((16, 18), "cima", {            # Yue (Palm110_RouteYUE)
                     "script": "509 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSGIRL1", "param0": 2}),
                 "TRAINER_PICNICKER_GINA - 1 + _std_npc_trainer": ((38, 15), "baixo", {              # Qiao
                     "script": "416 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_FIGHTER", "param0": 1}),
                 "TRAINER_YOUNGSTER_IAN - 1 + _std_npc_trainer": ((48, 13), "esquerda", {            # Mara
                     "script": "412 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_MIDDLEWOMAN1", "param0": 3}),
                 "_EV_scr_seq_R34_006 + 1": ((8, 18), "cima", {"graphics_id": "SPRITE_MAN2"}),      # Palm110_Trader
                 "std_itemball_r34_nugget": ((19, 12), None),        # Super Potion (0722)
                 "std_itemball_r34_tm63": ((17, 22), None)},          # Oran Berry (0722)
        esconder={"TRAINER_POLICEMAN_KEITH - 1 + _std_npc_trainer", "TRAINER_CAMPER_TODD - 1 + _std_npc_trainer",
                  "TRAINER_POKEFAN_M_BRANDON - 1 + _std_npc_trainer", "_EV_scr_seq_R34_002 + 1", "_EV_scr_seq_R34_007 + 1",
                  "_EV_scr_seq_R34_008 + 1", "_EV_scr_seq_R34_012 + 1", "std_daycare_man", 0},
        placas={"_EV_scr_seq_R34_009 + 1": (13, 15),                 # Palm110_SignWest
                "_EV_scr_seq_R34_010 + 1": (49, 15),                 # Palm110_SignEast
                "_EV_scr_seq_R34_011 + 1": (7, 15)},                 # porta trancada do galpao (Palm280_DoorLocked)
        tirar_placas={"std_hiddenitem_r34_rare_candy", "std_hiddenitem_r34_super_potion",
                      "std_hiddenitem_r34_t25_super_potion"},         # itens escondidos do HGSS: o GBA nao tem
        warps={"MAP_R34R0201": (5, 12), "MAP_R34R0101": (9, 12)},
        coord={}, tirar_coord={"_EV_scr_seq_R34_003 + 1", "_EV_scr_seq_R34_004 + 1", "_EV_scr_seq_R34_005 + 1"},
        novos_obj=[{"de": "036_R35", "script": "std_itemball_r35_parlyz_heal", "mapa": "Route4", "gba": (17, 23)}],
        # seta de warp no comeco da estrada (0,16 e 0,17): volta para a casa de portao (porta leste, warp 1)
        novos_warp=[((0, 16), "MAP_R31R0101", 1), ((0, 17), "MAP_R31R0101", 1)],
    ),
    # Casa de portao entre Ferralia e a Route 4 (30/11): a do HGSS entre a Route 31 e Violet (portas oeste e leste). A
    # porta oeste leva a Ferralia (warp 17 de Goldenrod, a seta 70,40), a leste a Route 4 (warp 3 da Route 34, a seta
    # 0,16). O porteiro fica. Desde 24/12 ele barra quem vem de Ferralia sem a insignia do
    # Vessel: gatilho na coluna logo depois dele (x = 7, as tres linhas do corredor), script 003 (guarda_route4)
    "094_R31R0101": dict(
        origem=(0, 0), objetos={}, placas={}, tirar_placas=set(), warps={}, coord={},
        destinos={0: ("MAP_T25", 17), 1: ("MAP_R34", 3)},
        novos_coord=[{"script": "_EV_scr_seq_R31R0101_003 + 1", "gba": (7, 6), "width": 1, "length": 3, "value": 0,
                      "var": "VAR_TEMP_x4003",
                      "_por_que": "24/12 (diretor: pode): a placa e o porteiro da Route 3 ja dizem que a estrada leste esta "
                                  "fechada, e dava para pular o ginasio de Ferralia"}],
    ),
    # Casa de portao entre a Route 3 e Ferralia (24/12): a do HGSS na saida norte de Goldenrod. Porta sul: Route 3 (warp 2 da
    # Route 39); porta norte: Ferralia (warp 0). As falas (sem o Spearow Kenya e sem o Radio Card) no overlay: scr_seq_0241_R35R0101.s
    "098_R35R0101": dict(
        origem=(0, 0), objetos={}, placas={}, tirar_placas=set(), warps={}, coord={},
        destinos={0: ("MAP_R39", 2), 1: ("MAP_T25", 0)},
    ),
    # Tradepost (PalmTradepost), header de Vermilion (T06). Script novo inteiro no overlay (scr_seq_0776_T06.s, 18
    # scripts; os 014-017 entram no event_T06.inc pelo 0725). Os NPCs de Vermilion viram os do GBA; as seis pedras
    # quebraveis viram o operario do norte e os quatro trocadores; os de script 0 (Suicune, Eusine, Steven), a arvore e
    # a segunda bola ficam escondidos. Portas: casa, Centro e Mart nos interiores de Vermilion; a estacao no interior da
    # estacao do Magnet Train de Saffron (warp 7, era o do porto) e a casa do relembrador no de Blackthorn (warp 6, era o
    # do ginasio), com as saidas trocadas no 0726
    "051_T06": dict(
        origem=ORIGENS["Tradepost"],
        # (os objetos de Vermilion ficam com o script do NPC do GBA no script novo: 000 Wen, 001 operador, 002
        # fruteira, 003 mensageira, 004 carregador, 010 marinheiro, 012 operario, 014-017 trocas)
        objetos={"_EV_scr_seq_T06_003 + 1": ((21, 25), "baixo", {"script": "_EV_scr_seq_T06_000 + 1"}),          # Wen
                 # operador (25/12: era (14,9), atras do telhado do Center; 2 tiles a direita fica a vista, fora do caminho da estacao)
                 "_EV_scr_seq_T06_000 + 1": ((16, 9), "baixo", {"script": "_EV_scr_seq_T06_001 + 1",
                                                                "graphics_id": "SPRITE_MAN2"}),
                 "_EV_scr_seq_T06_001 + 1": ((19, 17), "direita", {"script": "_EV_scr_seq_T06_002 + 1"}),       # fruteira
                 "_EV_scr_seq_T06_002 + 1": ((8, 22), "baixo", {"script": "_EV_scr_seq_T06_004 + 1"}),          # carregador
                 "_EV_scr_seq_T06_004 + 1": ((26, 17), "esquerda", {"script": "_EV_scr_seq_T06_003 + 1",        # mensageira
                                                                     "graphics_id": "SPRITE_ROCKETW", "hidden_flag": TRADEPOST}),
                 "_EV_scr_seq_T06_010 + 1": ((36, 12), "esquerda", {"graphics_id": "SPRITE_SEAMAN",    # marinheiro
                                                                     "hidden_flag": "FLAG_NOTHING"}),
                 "std_field_rock_smash": [
                     ((27, 5), "baixo", {"script": "_EV_scr_seq_T06_012 + 1", "graphics_id": "SPRITE_WORKMAN",
                                         "hidden_flag": TRADEPOST}),                                   # operario do norte
                     ((14, 18), "baixo", {"script": "_EV_scr_seq_T06_014 + 1", "graphics_id": "SPRITE_MAN3",
                                          "hidden_flag": "FLAG_NOTHING"}),                             # troca do Kadabra
                     ((16, 22), "baixo", {"script": "_EV_scr_seq_T06_015 + 1", "graphics_id": "SPRITE_FIGHTER",
                                          "hidden_flag": "FLAG_NOTHING"}),                             # troca do Machoke
                     ((17, 19), "baixo", {"script": "_EV_scr_seq_T06_016 + 1", "graphics_id": "SPRITE_MOUNT",
                                          "hidden_flag": "FLAG_NOTHING"}),                             # troca do Graveler
                     ((11, 18), "baixo", {"script": "_EV_scr_seq_T06_017 + 1", "graphics_id": "SPRITE_WOMAN3",
                                          "hidden_flag": "FLAG_NOTHING"}),                             # troca do Haunter
                     None],
                 "std_itemball_t06_luck_incense": ((37, 24), None)},  # Great Ball (0725)
        esconder={0, "std_field_cut", "std_itemball_t06_sticky_barb"},
        placas={"_EV_scr_seq_T06_005 + 1": (3, 15),                  # Palm111_TownSign
                "_EV_scr_seq_T06_006 + 1": (18, 29),                 # Palm111_AssociationSign
                "_EV_scr_seq_T06_007 + 1": (19, 8),                  # Palm111_StationSign
                "_EV_scr_seq_T06_008 + 1": (25, 8)},                 # Palm111_NorthSign
        novos_bg=[{"script": "_EV_scr_seq_T06_009 + 1", "type": 1, "gba": (34, 8), "player_facing_dir": 4},   # quiosque
                  {"script": "_EV_scr_seq_T06_013 + 1", "type": 1, "gba": (35, 7), "player_facing_dir": 4},   # portas
                  {"script": "_EV_scr_seq_T06_013 + 1", "type": 1, "gba": (15, 28), "player_facing_dir": 4}], # trancadas
        tirar_placas={"std_hiddenitem_t06_full_heal", "std_hiddenitem_t06_heart_scale", "std_hiddenitem_t06_pearl",
                      "std_hiddenitem_t06_pearl_2", "std_hiddenitem_t06_big_pearl"},
        warps={"MAP_T06R0101": (22, 7), "MAP_T06PC0101": (13, 14), "MAP_T06FS0101": (20, 14),
               "MAP_P01R0103": (15, 7), "MAP_T06GYM0101": (26, 28),
               "MAP_T06R0301": (11, 4), "MAP_T06R0401": (12, 4), "MAP_T06R0601": (13, 4)},   # sem par: telhado da estacao
        destinos={7: ("MAP_T11R0601", 0), 6: ("MAP_T30R0601", 0)},
        # portao norte (Palm121_NorthGate): o gatilho do HGSS so dispara com a variavel do HGSS; com a temporaria em 0
        # dispara sempre (o script deixa passar depois da licenca)
        coord={"_EV_scr_seq_T06_011 + 1": ("gba", 26, 1, 2, 1, {"var": "VAR_TEMP_x4004", "value": 0})},
        tirar_coord={"_EV_scr_seq_T06_012 + 1"},
    ),
    # estacao de Tradepost: o interior da estacao do Magnet Train de Saffron (a saida volta ao warp 7 de Vermilion)
    # (etapa 2, 30/11: o Lt. Surge sai; a menina do passe vira o funcionario do GBA, Palm250_Staff)
    # (01/12: a viajante 2 fica parada olhando para a esquerda, como no GBA (Palm250_TradTraveler2, FACE_LEFT); andando
    # pela sala, como no HGSS, ela nao atendia de baixo e o teste dependia do passeio dela)
    "357_T11R0601": dict(origem=(0, 0), objetos={"_EV_scr_seq_T11R0601_003 + 1": ((12, 13), None, {"graphics_id": "SPRITE_ASSISTANTM"}),
                                                 "_EV_scr_seq_T11R0601_002 + 1": ((8, 18), "esquerda")},
                         esconder={"_EV_scr_seq_T11R0601_007 + 1"}, placas={}, tirar_placas=set(), warps={}, coord={},
                         destinos={0: ("MAP_T06", 7)}),
    # casa do relembrador de golpes de Tradepost: a de Blackthorn (a saida volta ao warp 6 de Vermilion)
    # (etapa 2: fica so o relembrador, como na casa do GBA; saem o esquecedor de golpes, o tutor dos golpes finais, a
    # Wilma e o cartaz deles)
    "262_T30R0601": dict(origem=(0, 0), objetos={}, placas={}, tirar_placas=set(), warps={}, coord={},
                         esconder={"_EV_scr_seq_T30R0601_000 + 1", "_EV_scr_seq_T30R0601_002 + 1",
                                   "_EV_scr_seq_T30R0601_003 + 1", "_EV_scr_seq_T30R0601_004 + 1"},
                         destinos={0: ("MAP_T06", 6)}),
    # (02/12) NPCs que andam pela sala no HGSS e ficam parados no GBA ficam parados nos interiores (o garoto do Mart de
    # Tradepost, os do Centro e do Mart de Pillarton, os dois do Centro de Serenia, LOOK_AROUND no GBA): o passeio deles
    # mudava a cada ROM e os testes nao os achavam. Regra: um NPC que fica parado no GBA fica parado no DS
    # interiores de Tradepost (etapa 2): Centro (sai o garoto das insignias de Johto), Mart (o garoto do X Special) e a
    # casa do FURFROU (overlay 0781; a dona do salao e a moradora do GBA)
    "315_T06PC0101": dict(origem=(0, 0), objetos={}, esconder={"_EV_scr_seq_T06PC0101_003 + 1"}, placas={},
                          tirar_placas=set(), warps={}, coord={}),
    # (01/12: a artesa fica parada olhando para a esquerda, como no GBA: VerdanturfTown_Mart ExpertF, FACE_LEFT)
    "317_T06FS0101": dict(origem=(0, 0), objetos={"_EV_scr_seq_T06FS0101_003 + 1": ((6, 9), "direita", {"graphics_id": "SPRITE_BOY1"}),
                                                  "_EV_scr_seq_T06FS0101_002 + 1": ((9, 4), "esquerda")},
                          placas={}, tirar_placas=set(), warps={}, coord={}),
    "318_T06R0101": dict(origem=(0, 0), objetos={"_EV_scr_seq_T06R0101_000 + 1": ((5, 5), "baixo", {"graphics_id": "SPRITE_WOMAN3"}),
                                                 # (29/12) a moca saiu de cima da mesa (7,5): cadeira amarela (8,5), virada para a mesa
                                                 "_EV_scr_seq_T06R0101_001 + 1": ((8, 5), "esquerda", {"graphics_id": "SPRITE_WOMAN2"})},
                         placas={}, tirar_placas=set(), warps={}, coord={}),
    # Route 5 (PalmRoute05), header da Route 6 (area 11, a de Vermilion). Os dois treinadores e as gemeas da Route 6
    # viram Tiago, Odair, Lia e Dudu (ids ja convertidos no 0100); o guarda da estrada fechada sai e o script dele vira a
    # placa norte (0729); as bolas de item da Route 6, da Route 11 e da Route 35 (fora de Lunia) viram a Super Potion, a
    # Soft Sand e o Ether do GBA. Os warps do HGSS (portao subterraneo) vao para as arvores da borda
    "011_R06": dict(
        origem=ORIGENS["Route5"],
        objetos={"TRAINER_CAMPER_VIRGIL - 1 + _std_npc_trainer": ((19, 45), "direita", {                  # Tiago
                     "script": "512 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_FISHING_2", "param0": 2}),
                 "TRAINER_PICNICKER_SELINA - 1 + _std_npc_trainer": ((13, 27), "direita", {               # Odair
                     "script": "514 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_MOUNT", "param0": 1}),
                 "TRAINER_TWINS_DAY_AND_DANI - 1 + _std_npc_trainer": ((19, 5), "esquerda", {             # Lia
                     "script": "461 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_PICNICGIRL_2", "param0": 2}),
                 "TRAINER_TWINS_DAY_AND_DANI - 1 + _std_npc_trainer_2": ((35, 26), "cima", {              # Dudu
                     "script": "466 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_MOUNT", "param0": 3}),
                 "std_itemball_r06_tm62": ((13, 32), None, {"hidden_flag": "FLAG_HIDE_ITEMBALL_R06_TM62"})},  # Super Potion
        esconder={"_EV_scr_seq_R06_000 + 1"},
        placas={"_EV_scr_seq_R06_001 + 1": (19, 48)},                # Palm120_SignSouth
        novos_bg=[{"script": "_EV_scr_seq_R06_000 + 1", "type": 1, "gba": (18, 8), "player_facing_dir": 4}],  # SignNorth
        tirar_placas=set(),
        warps={"MAP_R06R0201": (2, 2), "MAP_R06R0101": (3, 2)},
        coord={},
        novos_obj=[{"de": "016_R11", "script": "std_itemball_r11_tm86", "mapa": "Route5", "gba": (37, 22)},  # Soft Sand
                   {"de": "036_R35", "script": "std_itemball_r35_tm66", "mapa": "Route5", "gba": (6, 11)},   # Ether
                   # Pillarton, faixa sul (y 32-43 do GBA, nas celulas da Route 5): o Tchum na rua antes da agua
                   {"de": "011_R06", "script": "_EV_scr_seq_R06_000 + 1", "mapa": "Pillarton", "gba": (23, 36),
                    "lado": "baixo", "campos": {"script": "_EV_scr_seq_R06_002 + 1", "graphics_id": "SPRITE_GSMIDDLEMAN1",
                                                "hidden_flag": AGUA, "trainer_type": 0}}],
        # (01/12) Pillarton, faixa sul: placa da cidade, duas portas trancadas e a porta da casa (LAVARIDGE_TOWN_HOUSE no
        # GBA; o interior e a casa de Vermilion T06R0401, com a saida trocada no 0732)
        novos_bg_extra=[{"script": "_EV_scr_seq_R06_003 + 1", "type": 1, "mapa": "Pillarton", "gba": (18, 37), "player_facing_dir": 4},
                        {"script": "_EV_scr_seq_R06_004 + 1", "type": 1, "mapa": "Pillarton", "gba": (35, 34), "player_facing_dir": 4},
                        {"script": "_EV_scr_seq_R06_004 + 1", "type": 1, "mapa": "Pillarton", "gba": (46, 34), "player_facing_dir": 4},
                        # (18/12, Route 12 etapa 2) a placa leste da Route 12 (37,13; Palm250_SignEast): as colunas 64-69 do
                        # desenho caem nas celulas (2,13)-(2,14), que ficam com a Route 5 (script 005 do overlay 0184)
                        {"script": "_EV_scr_seq_R06_005 + 1", "type": 1, "mapa": "Route12", "gba": (37, 13), "player_facing_dir": 4}],
        novos_warp=[((14, 34), "MAP_T06R0401", 0, "Pillarton")],
    ),
    # Pillarton (PalmPillarton), header da Route 11 (area 11), linhas 0-31 do GBA (a faixa sul esta na zona da Route 6).
    # Script novo inteiro no overlay (scr_seq_0197_R11.s, 14 scripts). Os treinadores da Route 11 viram os dois recrutas
    # da represa e a admin Lela (por script); o Snorlax e os meninos dele viram a moca do jardim, a menina e o fa do
    # ginasio; o senhor do canal num treinador; a arvore de Apricorn e a bola de item saem. Portas: Centro e Mart de
    # Saffron, ginasio de Vermilion (saidas trocadas no 0732)
    "016_R11": dict(
        origem=ORIGENS["Pillarton"],
        objetos={"TRAINER_YOUNGSTER_OWEN - 1 + _std_npc_trainer": ((22, 7), "esquerda", {                    # recruta 1
                     "script": "451 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ROCKETM", "param0": 3}),
                 "TRAINER_YOUNGSTER_JASON - 1 + _std_npc_trainer": ((33, 8), "esquerda", {                    # recruta 2
                     "script": "452 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ROCKETW", "param0": 3}),
                 "TRAINER_PSYCHIC_M_FIDEL - 1 + _std_npc_trainer": ((48, 8), "esquerda", {                    # Lela
                     "script": "_EV_scr_seq_R11_000 + 1", "graphics_id": "SPRITE_ROCKETW", "trainer_type": 0,
                     "param0": 0, "hidden_flag": AGUA}),
                 "TRAINER_PSYCHIC_M_HERMAN - 1 + _std_npc_trainer": ((18, 21), "direita", {                   # canal
                     "script": "_EV_scr_seq_R11_001 + 1", "graphics_id": "SPRITE_GSOLDMAN1", "trainer_type": 0, "param0": 0}),
                 "_EV_scr_seq_R11_000 + 1": [
                     ((34, 26), "cima", {"script": "_EV_scr_seq_R11_002 + 1", "graphics_id": "SPRITE_WOMAN2",
                                         "hidden_flag": "FLAG_NOTHING"}),                                   # jardim
                     ((13, 19), "baixo", {"script": "_EV_scr_seq_R11_003 + 1", "graphics_id": "SPRITE_GSGIRL1",
                                          "hidden_flag": "FLAG_NOTHING"}),                                  # menina
                     ((48, 21), "baixo", {"script": "_EV_scr_seq_R11_004 + 1", "graphics_id": "SPRITE_MAN1",
                                          "hidden_flag": "FLAG_NOTHING"}),                                  # fa do ginasio
                     None]},
        esconder={"std_apricorn_tree", "std_itemball_r11_tm86"},
        placas={"_EV_scr_seq_R11_003 + 1": (39, 17),                 # Palm130_GymSign
                "_EV_scr_seq_R11_002 + 1": (41, 6)},                 # Palm130_PlantSign
        tirar_placas={"std_hiddenitem_r11_revive"},
        novos_bg=[{"script": "_EV_scr_seq_R11_007 + 1", "type": 1, "gba": (12, 11), "player_facing_dir": 4},   # represa
                  {"script": "_EV_scr_seq_R11_008 + 1", "type": 1, "gba": (16, 6), "player_facing_dir": 4},    # valvulas
                  {"script": "_EV_scr_seq_R11_009 + 1", "type": 1, "gba": (26, 6), "player_facing_dir": 4},
                  {"script": "_EV_scr_seq_R11_010 + 1", "type": 1, "gba": (36, 6), "player_facing_dir": 4},
                  {"script": "_EV_scr_seq_R11_011 + 1", "type": 1, "gba": (47, 7), "player_facing_dir": 4}],   # usina
        # placa oeste da Route 6 (script 014): a coluna 3 da Route 6 cai na celula (3,12), com o header de Pillarton
        novos_bg_extra=[{"script": "_EV_scr_seq_R11_014 + 1", "type": 1, "mapa": "Route6", "gba": (3, 19),
                         "player_facing_dir": 4}],
        novos_coord=[{"script": "_EV_scr_seq_R11_012 + 1", "gba": (43, 19), "width": 1, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4005"},                                                             # ginasio
                     {"script": "_EV_scr_seq_R11_013 + 1", "gba": (54, 20), "width": 1, "length": 2, "value": 0,
                      "var": "VAR_TEMP_x4006"}],                                                            # portao leste
        warps={"MAP_R11R0101": [(10, 17), (17, 16)], "MAP_D01R0101": (43, 18)},
        destinos={0: ("MAP_T11PC0101", 0), 1: ("MAP_T11FS0101", 0), 2: ("MAP_T06GYM0101", 0)},
        coord={},
    ),
    # Route 6 (PalmRoute06, 01/12), header da Route 25 (area 13, a de Cerulean). Os quatro primeiros treinadores da
    # Route 25 viram Ren, Mika, Sayo e Hana (ids ja convertidos no 0100); o resto da Route 25 sai (treinadores, Misty,
    # Suicune, Eusine, a arvore de corte, o gatilho e a porta da casa do Bill). A bola da Route 25 e duas da Route 9
    # (fora de Lunia) viram o Twisted Spoon, o PP Up e o Revive (0734). Placas: a da Route 25 e duas novas nos
    # scripts 005/006 do overlay (scr_seq_0216_R25.s), que eram do Eusine
    "026_R25": dict(
        origem=ORIGENS["Route6"],
        objetos={"TRAINER_SCHOOL_KID_M_DUDLEY - 1 + _std_npc_trainer": ((24, 13), "baixo", {                # Ren
                     "script": "504 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSBOY2", "param0": 1}),
                 "TRAINER_LASS_ELLEN - 1 + _std_npc_trainer": ((8, 19), "baixo", {                          # Mika
                     "script": "478 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSGIRL1", "param0": 1}),
                 "TRAINER_SCHOOL_KID_M_JOE - 1 + _std_npc_trainer": ((32, 18), "esquerda", {                # Sayo
                     "script": "502 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ITAKO", "param0": 1}),
                 "std_itemball_r25_protein": ((22, 7), None)},                                              # Twisted Spoon
        esconder={"TRAINER_LASS_SHANNON - 1 + _std_npc_trainer", "TRAINER_CAMPER_LLOYD - 1 + _std_npc_trainer",
                  "TRAINER_SUPER_NERD_PAT - 1 + _std_npc_trainer", "_EV_scr_seq_R25_001 + 1", 0, "std_field_cut",
                  "TRAINER_LASS_LAURA - 1 + _std_npc_trainer",                  # Hana: na zona de Serenia (celula 5,12)
                  "_EV_scr_seq_R25_005 + 1", "_EV_scr_seq_R25_006 + 1", "_EV_scr_seq_R25_007 + 1",
                  "_EV_scr_seq_R25_009 + 1"},
        placas={},
        # a placa oeste (3,19) cai na celula com o header de Pillarton: fica na zona dela (script 014 do overlay 0197)
        tirar_placas={"std_hiddenitem_r25_revive", "_EV_scr_seq_R25_002 + 1"},
        # a ponta leste da Route 6 (x 38-53, y 0-31) cai na celula (5,12), que fica com o header de Serenia: a placa
        # leste, a Hana e o PP Up estao na zona de Serenia (049_T04)
        novos_bg=[{"script": "_EV_scr_seq_R25_006 + 1", "type": 1, "gba": (12, 18), "player_facing_dir": 4}],  # santuario
        novos_obj=[{"de": "014_R09", "script": "std_itemball_r09_light_clay", "mapa": "Route6", "gba": (6, 31)}],  # Revive
        tirar_warps={"MAP_R25R0101"}, tirar_coord={"_EV_scr_seq_R25_000 + 1", "_EV_scr_seq_R25_004 + 1"},
        warps={}, coord={},
    ),
    # Serenia (PalmSerenia, 01/12), header de Cerulean (T04, area 13). Os 6 primeiros NPCs de Cerulean viram a Jade, o
    # fragmento (bola), a senhora, a menina, o guarda do ginasio e o jardineiro do EEVEE; os dois de evento saem. As 6
    # pedras de ilusao entram como objetos novos (ids 8-13, os do hide_person do overlay scr_seq_0758_T04.s). As placas
    # de Cerulean saem e entram as do GBA (cidade, ginasio, fonte e o altar em dois tiles); gatilhos novos: portao norte
    # (Route 7, 5a insignia) e a porta do ginasio (fechada ate o santuario). Sem a casa R0401 e a caverna de Cerulean
    # (os dois ultimos warps: os ids dos outros nao mudam). A LAU (ESPEON da Jade) fica de fora: sem sprite parado
    "049_T04": dict(
        origem=ORIGENS["Serenia"],
        objetos={"_EV_scr_seq_T04_000 + 1": ((24, 19), "esquerda", {"graphics_id": "SPRITE_IDOL",
                                                                   "hidden_flag": _FLAGS["FLAG_HT_SERENIA_DONE"]}),   # Jade
                 "_EV_scr_seq_T04_002 + 1": ((21, 8), "baixo", {"graphics_id": "SPRITE_MONSTARBALL",
                                                               "hidden_flag": _FLAGS["FLAG_HT_SERENIA_FRAGMENT"]}),  # fragmento
                 "_EV_scr_seq_T04_003 + 1": ((10, 24), "baixo", {"graphics_id": "SPRITE_OLDWOMAN1"}),             # senhora
                 "_EV_scr_seq_T04_004 + 1": ((28, 22), "baixo", {"graphics_id": "SPRITE_GSGIRL1"}),               # menina
                 "_EV_scr_seq_T04_001 + 1": ((36, 21), "cima", {"script": "_EV_scr_seq_T04_005 + 1",
                                                               "graphics_id": "SPRITE_GSMAN2"}),                 # guarda
                 "_EV_scr_seq_T04_005 + 1": ((13, 33), "cima", {"script": "_EV_scr_seq_T04_006 + 1",
                                                               "graphics_id": "SPRITE_GENTLEMAN"})},             # jardineiro
        esconder={"_EV_scr_seq_T04_011 + 1", "_EV_scr_seq_T04_013 + 1"},
        placas={},
        tirar_placas={"_EV_scr_seq_T04_006 + 1", "_EV_scr_seq_T04_007 + 1", "_EV_scr_seq_T04_008 + 1",
                      "_EV_scr_seq_T04_009 + 1", "_EV_scr_seq_T04_010 + 1", "std_hiddenitem_t04_nugget"},
        novos_bg=[{"script": "_EV_scr_seq_T04_010 + 1", "type": 1, "gba": (3, 19), "player_facing_dir": 4},     # cidade
                  {"script": "_EV_scr_seq_T04_011 + 1", "type": 1, "gba": (32, 19), "player_facing_dir": 4},    # ginasio
                  {"script": "_EV_scr_seq_T04_012 + 1", "type": 1, "gba": (24, 9), "player_facing_dir": 4},     # fonte
                  {"script": "_EV_scr_seq_T04_013 + 1", "type": 1, "gba": (20, 6), "player_facing_dir": 4},     # altar
                  {"script": "_EV_scr_seq_T04_013 + 1", "type": 1, "gba": (21, 6), "player_facing_dir": 4},
                  # placa leste da Route 6 (script 016): a celula (5,12) fica com o header de Serenia
                  {"script": "_EV_scr_seq_T04_016 + 1", "type": 1, "mapa": "Route6", "gba": (50, 19), "player_facing_dir": 4}],
        novos_obj=[{"de": "049_T04", "script": "_EV_scr_seq_T04_000 + 1", "mapa": "Serenia", "gba": pos,
                    "lado": "baixo", "campos": {"script": f"_EV_scr_seq_T04_{scr:03d} + 1", "graphics_id": "SPRITE_ROCK",
                                                "hidden_flag": _FLAGS[f"FLAG_HT_SERENIA_ILLUSION_{n}"]}}
                   for n, scr, pos in ((1, 7, (20, 16)), (1, 7, (21, 16)), (2, 8, (20, 13)), (2, 8, (21, 13)),
                                       (3, 9, (20, 10)), (3, 9, (21, 10)))] + [
                   # da Route 6, na celula (5,12): a Hana (id 14) e o PP Up (bola da Route 9)
                   {"de": "026_R25", "script": "TRAINER_LASS_LAURA - 1 + _std_npc_trainer", "mapa": "Route6",
                    "gba": (45, 19), "lado": "baixo", "campos": {"script": "496 - 1 + _std_npc_trainer",
                                                                  "graphics_id": "SPRITE_WOMAN5", "param0": 1}},
                   {"de": "014_R09", "script": "std_itemball_r09_max_potion", "mapa": "Route6", "gba": (50, 4)}],
        novos_coord=[{"script": "_EV_scr_seq_T04_014 + 1", "gba": (38, 1), "width": 2, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4005"},                                                             # portao norte
                     {"script": "_EV_scr_seq_T04_015 + 1", "gba": (33, 19), "width": 1, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4006"}],                                                            # ginasio
        warps={"MAP_T04PC0101": (6, 17), "MAP_T04FS0101": (12, 17), "MAP_T04GYM0101": (33, 18),
               "MAP_T04R0101": (7, 30), "MAP_T04R0201": (15, 30), "MAP_T04R0301": (31, 30)},
        tirar_warps={"MAP_T04R0401", "MAP_D03R0101"},
        coord={},
    ),
    # Ginasio de Serenia (01/12, etapa 2: GBA PalmJadeGym do Hollowtide, Jade e tres treinadores) no interior do ginasio
    # de Cerulean; a Jade no lugar da Misty, os tres treinadores no corredor da direita (o caminho a pe: a piscina do
    # meio so se atravessa nadando), nos objetos dos dois marinheiros e de uma nadadora. Saem as outras nadadoras, o
    # Rocket, a maquina e as estatuas (o GBA nao tem estatua). Scripts no overlay scr_seq_0760_T04GYM0101.s
    "382_T04GYM0101": dict(
        origem=(0, 0),
        objetos={"_EV_scr_seq_T04GYM0101_000 + 1": ((10, 1), "baixo", {"graphics_id": "SPRITE_IDOL",
                                                                       "hidden_flag": "FLAG_NOTHING"}),   # Jade
                 "_EV_scr_seq_T04GYM0101_001 + 1": ((13, 21), "baixo", {"hidden_flag": "FLAG_NOTHING"}),  # guia
                 "TRAINER_SAILOR_PARKER - 1 + _std_npc_trainer": ((17, 18), "direita", {                  # A (Randall)
                     "script": "495 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSBOY2", "param0": 2,
                     "hidden_flag": "FLAG_NOTHING"}),
                 "TRAINER_SAILOR_EDDIE - 1 + _std_npc_trainer": ((17, 12), "direita", {                   # B (Mary)
                     "script": "474 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ITAKO", "param0": 2,
                     "hidden_flag": "FLAG_NOTHING"}),
                 "TRAINER_SWIMMER_F_DIANA - 1 + _std_npc_trainer": ((19, 5), "baixo", {                   # C (Alexia)
                     "script": "402 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSBOY2", "param0": 3,
                     "hidden_flag": "FLAG_NOTHING"})},
        esconder={"TRAINER_SWIMMER_F_JOY - 1 + _std_npc_trainer", "TRAINER_SWIMMER_F_BRIANA - 1 + _std_npc_trainer",
                  0, "_EV_scr_seq_T04GYM0101_005 + 1"},
        placas={}, tirar_placas={"_EV_scr_seq_T04GYM0101_002 + 1", "_EV_scr_seq_T04GYM0101_003 + 1"},
        warps={}, coord={},
    ),
    # interiores de Serenia (01/12, etapa 3): os de Cerulean, com as falas dos interiores de Fortree que o GBA liga as
    # portas (bancos 470, 468, 471, 473); posicoes do HGSS. Ficam de fora o garoto do PokeNav (Centro), o da Rare Candy
    # e a troca do PLUSLE e o ZIGZAGOON (casa 1) e a casa 2 inteira (o jogo da moeda da TM Hidden
    # Power e o tutor do Sleep Talk)
    "383_T04PC0101": dict(origem=(0, 0),
                          objetos={"_EV_scr_seq_T04PC0101_001 + 1": ((11, 16), "baixo", {"graphics_id": "SPRITE_GENTLEMAN"}),
                                   "_EV_scr_seq_T04PC0101_002 + 1": ((4, 17), "baixo", {"graphics_id": "SPRITE_MAN1"})},
                          placas={}, tirar_placas=set(), warps={}, coord={}),
    "381_T04FS0101": dict(origem=(0, 0),
                          objetos={"_EV_scr_seq_T04FS0101_002 + 1": ((10, 9), None, {"graphics_id": "SPRITE_WOMAN2"}),
                                   "_EV_scr_seq_T04FS0101_003 + 1": ((10, 4), None, {"graphics_id": "SPRITE_GSGIRL1"})},
                          placas={}, tirar_placas=set(), warps={}, coord={}),
    "384_T04R0101": dict(origem=(0, 0),
                         objetos={"_EV_scr_seq_T04R0101_000 + 1": ((5, 5), None, {"graphics_id": "SPRITE_GSOLDWOMAN1"})},
                         placas={}, tirar_placas=set(), warps={}, coord={}),
    "385_T04R0201": dict(origem=(0, 0), objetos={},
                         esconder={"_EV_scr_seq_T04R0201_000 + 1", "_EV_scr_seq_T04R0201_001 + 1",
                                   "_EV_scr_seq_T04R0201_002 + 1"},
                         placas={}, tirar_placas=set(), warps={}, coord={}),
    "386_T04R0301": dict(origem=(0, 0),
                         objetos={"_EV_scr_seq_T04R0301_000 + 1": ((5, 6), None, {"graphics_id": "SPRITE_GSMAN2"}),
                                  "_EV_scr_seq_T04R0301_001 + 1": ((8, 6), None, {"graphics_id": "SPRITE_GSBOY1"})},
                         esconder={"_EV_scr_seq_T04R0301_002 + 1", "_EV_scr_seq_T04R0301_003 + 1"},
                         placas={}, tirar_placas=set(), warps={}, coord={}),
    # Route 7 (PalmRoute07, 01/12), header da Route 9 (area 13). Quatro treinadores da Route 9 viram Henry, Connie,
    # Celia e Colin (ids ja convertidos no 0100); os outros dois e as arvores de corte saem. As bolas da Route 9 da Max
    # Potion e da Light Clay ja sao o PP Up e o Revive da Route 6 e de Serenia (o mesmo script e a mesma flag): aqui
    # ficam escondidas. A TM91 e o Full Restore da Route 9 e o HP Up da Route 4 do HGSS viram a Moon Stone, a Pixie
    # Plate e a Mystic Water (0740). Placas: a da Route 9 e duas novas (scripts 001/002 do overlay scr_seq_0190_R09.s)
    "014_R09": dict(
        origem=ORIGENS["Route7"],
        objetos={"TRAINER_CAMPER_SID - 1 + _std_npc_trainer": ((15, 22), "direita", {                   # Henry
                     "script": "456 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_FISHING_2", "param0": 1}),
                 "TRAINER_PICNICKER_EDNA - 1 + _std_npc_trainer": ((19, 30), "esquerda", {              # Connie
                     "script": "419 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSWOMAN2", "param0": 2}),
                 "TRAINER_CAMPER_DEAN - 1 + _std_npc_trainer": ((26, 45), "esquerda", {                 # Celia
                     "script": "415 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_PICNICGIRL_2", "param0": 5}),
                 "TRAINER_HIKER_CLARKE - 1 + _std_npc_trainer": ((31, 14), "esquerda", {                # Colin
                     "script": "418 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_MAN5", "param0": 4}),
                 "std_itemball_r09_tm91": ((29, 11), None)},                                            # Moon Stone
        # (02/12) a bola da Pixie Plate (32,30) cai na celula (7,11), que e da Route 13: vai para a zona da Route 24
        esconder={"TRAINER_HIKER_EOIN - 1 + _std_npc_trainer", "TRAINER_PICNICKER_HEIDI - 1 + _std_npc_trainer",
                  "std_field_cut", "std_itemball_r09_max_potion", "std_itemball_r09_light_clay",
                  "std_itemball_r09_full_restore"},
        placas={"_EV_scr_seq_R09_000 + 1": (22, 52)},                # Palm160_SignSouth
        tirar_placas={"std_hiddenitem_r09_ether"},
        novos_bg=[{"script": "_EV_scr_seq_R09_001 + 1", "type": 1, "gba": (18, 3), "player_facing_dir": 4},    # norte
                  {"script": "_EV_scr_seq_R09_002 + 1", "type": 1, "gba": (25, 15), "player_facing_dir": 4}],  # circulo
        novos_obj=[{"de": "009_R04", "script": "std_itemball_r04_hp_up", "mapa": "Route7", "gba": (4, 47)},  # Mystic Water
                   # Horizon (a faixa de baixo cai nas celulas da Route 7): a mulher do jardim (Palm170_Woman)
                   {"de": "052_T07", "script": "_EV_scr_seq_T07_003 + 1", "mapa": "Horizon", "gba": (20, 38),
                    "lado": "esquerda", "campos": {"script": "_EV_scr_seq_R09_003 + 1", "graphics_id": "SPRITE_GSWOMAN1",
                                                   "hidden_flag": "FLAG_NOTHING"}},
                   # Route 13 (02/12): a faixa de cima-esquerda cai na celula (7,10), com o header da Route 7: a Spell Tag
                   {"de": "043_R44", "script": "std_itemball_r44_max_repel", "mapa": "Route13", "gba": (19, 14)}],
        novos_bg_extra=[{"script": "_EV_scr_seq_R09_004 + 1", "type": 1, "mapa": "Horizon", "gba": (24, 41),
                         "player_facing_dir": 4},                                                        # placa da cidade
                        {"script": "_EV_scr_seq_R09_005 + 1", "type": 1, "mapa": "Route13", "gba": (2, 15),
                         "player_facing_dir": 4}],                                                       # placa oeste R13
        novos_warp=[((13, 36), "MAP_T08R0401", 0, "Horizon")],                                         # casa 3
        warps={}, coord={},
    ),
    # interiores de Pillarton: saidas trocadas (Centro e Mart de Saffron, ginasio de Vermilion, casa de Vermilion)
    # etapa 3 (01/12): os NPCs de Saffron que tem par no interior do GBA (Lavaridge) falam a do GBA (bancos 532, 530 e
    # 489); posicoes do HGSS
    "363_T11PC0101": dict(origem=(0, 0),
                          objetos={"_EV_scr_seq_T11PC0101_002 + 1": ((5, 14), None, {"graphics_id": "SPRITE_GENTLEMAN"}),
                                   # (02/12) parados como no GBA (Lavaridge: Youngster FACE_UP, Woman FACE_LEFT)
                                   "_EV_scr_seq_T11PC0101_003 + 1": ((3, 18), "cima"),
                                   "_EV_scr_seq_T11PC0101_001 + 1": ((14, 13), "esquerda")},
                          placas={}, tirar_placas=set(), warps={}, coord={},
                          destinos={0: ("MAP_R11", 0)}),
    # Mart: (23/12, diretor: "pode") o vendedor especial do HeartGold volta, com a lista oficial (std_special_mart 15)
    "365_T11FS0101": dict(origem=(0, 0),
                          objetos={"_EV_scr_seq_T11FS0101_002 + 1": ((10, 4), "baixo", {"graphics_id": "SPRITE_GSOLDMAN1"}),
                                   "_EV_scr_seq_T11FS0101_003 + 1": ((7, 9), None, {"graphics_id": "SPRITE_OLDWOMAN1"})},
                          placas={}, tirar_placas=set(), warps={}, coord={},
                          destinos={0: ("MAP_R11", 1)}),
    # Ginasio de Pillarton (01/12, etapa 2: GBA FortreeCity_Gym do Hollowtide, Tchum e seis treinadores) no interior do
    # ginasio de Vermilion; posicoes do HGSS, nos tiles livres que nao fecham o caminho (o GBA e outra planta). Os 3
    # treinadores de Vermilion viram Jared, Darius e Flint; Humberto, Ashley e Edwardo entram como objetos novos. Saem a
    # barreira eletrica (objetos) e as latas de lixo (placas): o quebra-cabeca dos portoes giratorios do GBA nao foi
    # portado (scripts no overlay: scr_seq_0778_T06GYM0101.s)
    "322_T06GYM0101": dict(
        origem=(0, 0),
        objetos={"TRAINER_GUITARIST_VINCENT - 1 + _std_npc_trainer": ((5, 13), "baixo", {           # Jared
                     "script": "460 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_MOUNT_2", "param0": 3}),
                 "TRAINER_JUGGLER_HORTON - 1 + _std_npc_trainer": ((3, 16), "direita", {           # Darius
                     "script": "424 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_MOUNT_2", "param0": 3}),
                 "TRAINER_GENTLEMAN_GREGORY - 1 + _std_npc_trainer": ((10, 14), "esquerda", {      # Flint
                     "script": "438 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_CAMPBOY_2", "param0": 2}),
                 "_EV_scr_seq_T06GYM0101_023 + 1": ((6, 4), "baixo", {"graphics_id": "SPRITE_GSMIDDLEMAN1",
                                                                     "hidden_flag": "FLAG_NOTHING"}),   # Tchum
                 "_EV_scr_seq_T06GYM0101_024 + 1": ((9, 20), "baixo")},                       # guia
        esconder={f"_EV_scr_seq_T06GYM0101_{n:03} + 1" for n in range(15, 21)},              # barreira eletrica
        placas={}, tirar_placas={f"_EV_scr_seq_T06GYM0101_{n:03} + 1" for n in range(15)},   # latas de lixo
        warps={}, coord={},
        novos_obj=[{"de": "322_T06GYM0101", "script": "TRAINER_GUITARIST_VINCENT - 1 + _std_npc_trainer", "pos": p,
                    "lado": lado, "campos": {"script": f"{t} - 1 + _std_npc_trainer", "graphics_id": spr, "param0": vis}}
                   for p, lado, t, spr, vis in (((2, 21), "direita", 457, "SPRITE_MOUNT_2", 3),         # Humberto
                                                ((11, 19), "esquerda", 407, "SPRITE_PICNICGIRL_2", 2),  # Ashley
                                                ((8, 9), "esquerda", 433, "SPRITE_MOUNT_2", 2))],       # Edwardo
        destinos={0: ("MAP_R11", 2)}),
    # casa: o senhor do GBA. O ZIGZAGOON fica de fora: o HGSS nao tem sprite parado dele, e o de Pokemon que segue
    # (SPRITE_FOLLOWER_MON_ZIGZAGOON) como objeto do mapa deixa a tela preta ao entrar; sai o garoto do HGSS. O tutor
    # do Mimic tambem fica de fora
    "320_T06R0401": dict(origem=(0, 0),
                         objetos={"_EV_scr_seq_T06R0401_000 + 1": ((2, 4), None, {"graphics_id": "SPRITE_GSOLDMAN1"})},
                         esconder={"_EV_scr_seq_T06R0401_001 + 1"},
                         placas={}, tirar_placas=set(), warps={}, coord={},
                         destinos={0: ("MAP_R06", 3)}),
    # Ginasio de Ferralia (GBA MauvilleCity_Gym do Hollowtide: Vessel e treinadores) no interior do ginasio de Goldenrod;
    # posicoes do HGSS (origem 0,0: interior). Os 4 treinadores de Goldenrod viram Kirk, Shawn, Ben e Vivian; o 5o do
    # GBA (Angelo) fica de fora: o ginasio de Goldenrod nao tem um tile livre que nao feche o caminho. O quebra-cabeca de
    # chaves e portoes do GBA tambem fica de fora (scripts no overlay: scr_seq_0886_T25GYM0101.s)
    "133_T25GYM0101": dict(
        origem=(0, 0),
        objetos={"_EV_scr_seq_T25GYM0101_000 + 1": ((13, 4), None, {"graphics_id": "SPRITE_BIGMAN", "hidden_flag": "FLAG_NOTHING"}),
                 "TRAINER_LASS_CATHY - 1 + _std_npc_trainer": ((14, 15), None, {"script": "467 - 1 + _std_npc_trainer",
                                                                               "graphics_id": "SPRITE_MAN3", "param0": 2}),
                 "TRAINER_LASS_CARRIE - 1 + _std_npc_trainer": ((9, 18), None, {"script": "499 - 1 + _std_npc_trainer",
                                                                               "graphics_id": "SPRITE_MAN3", "param0": 1}),
                 "TRAINER_BEAUTY_VICTORIA - 1 + _std_npc_trainer": ((6, 11), None, {"script": "410 - 1 + _std_npc_trainer",
                                                                                   "graphics_id": "SPRITE_GSBOY1", "param0": 2}),
                 "TRAINER_BEAUTY_SAMANTHA - 1 + _std_npc_trainer": ((24, 18), None, {"script": "510 - 1 + _std_npc_trainer",
                                                                                    "graphics_id": "SPRITE_GIRL3", "param0": 2})},
        placas={}, tirar_placas=set(), warps={}, coord={}, tirar_coord={"_EV_scr_seq_T25GYM0101_001 + 1"},
    ),
    # Horizon (PalmHorizon, 01/12, etapa 1), header de Celadon (T07, area 15). Sete NPCs de Celadon viram a Chelsia e
    # os NPCs do GBA; os outros saem (o PIPLUP da Chelsia fica de fora: sem sprite parado no HGSS). Saem as placas de
    # Celadon e entram as do GBA (estacao, Star Pavilion, ginasio); gatilhos novos: estacao trancada ate a Chelsia,
    # portao norte (Route 8, 6a insignia), Star Pavilion fechado e porta do ginasio fechada ate o lago. Os 7 warps de
    # Celadon ficam (os ids dos interiores nao mudam): o Centro e o de Celadon; o Mart e o de Fuchsia (Celadon nao tem
    # Mart, so a loja de departamentos); as casas 1 e 4 sao a casa R0501 de Celadon e a R0601 de Fuchsia; o warp do
    # cassino e a porta da estacao (etapa 2: o Rocket Hideout B1F); o da loja de departamentos fica na porta do Star
    # Pavilion (tile bloqueado);
    # o do ginasio leva ao interior do de Pewter (etapa 2: o ginasio da Chelsia). A faixa de baixo (y 36-43) cai nas celulas da Route 7: a casa 3, a mulher do
    # jardim e a placa da cidade estao na zona da Route 7 (014_R09)
    "052_T07": dict(
        origem=ORIGENS["Horizon"],
        objetos={"_EV_scr_seq_T07_000 + 1": ((24, 20), "cima", {"graphics_id": "SPRITE_LADY",
                                                               "hidden_flag": _FLAGS["FLAG_HT_HORIZON_CHELSIA_MET"]}),  # Chelsia
                 "_EV_scr_seq_T07_005 + 1": ((8, 21), "cima", {"script": "_EV_scr_seq_T07_002 + 1",
                                                              "graphics_id": "SPRITE_GSOLDMAN1"}),        # senhor
                 "_EV_scr_seq_T07_007 + 1": ((40, 21), "cima", {"script": "_EV_scr_seq_T07_003 + 1",
                                                               "graphics_id": "SPRITE_FISHING"}),         # pescador
                 "_EV_scr_seq_T07_008 + 1": ((47, 15), "baixo", {"script": "_EV_scr_seq_T07_004 + 1",
                                                                "graphics_id": "SPRITE_GSMAN3"}),         # astronomo
                 "_EV_scr_seq_T07_002 + 1": ((17, 31), "baixo", {"script": "_EV_scr_seq_T07_005 + 1",
                                                                "graphics_id": "SPRITE_GSGIRL1"}),        # menina
                 "_EV_scr_seq_T07_006 + 1": ((6, 19), "baixo", {"script": "_EV_scr_seq_T07_006 + 1",
                                                               "graphics_id": "SPRITE_WORKMAN"}),         # operario
                 "_EV_scr_seq_T07_004 + 1": ((40, 31), "cima", {"script": "_EV_scr_seq_T07_007 + 1",
                                                               "graphics_id": "SPRITE_GSMAN2"})},         # guarda
        esconder={"_EV_scr_seq_T07_001 + 1", "_EV_scr_seq_T07_003 + 1", "_EV_scr_seq_T07_016 + 1",
                  "_EV_scr_seq_T07_017 + 1", "std_field_cut", "std_itemball_t07_tm67", "_EV_scr_seq_T07_018 + 1"},
        placas={},
        tirar_placas={f"_EV_scr_seq_T07_{n:03d} + 1" for n in range(9, 15)} | {"std_hiddenitem_t07_pp_up"},
        novos_bg=[{"script": "_EV_scr_seq_T07_008 + 1", "type": 1, "gba": (7, 19), "player_facing_dir": 4},     # estacao
                  {"script": "_EV_scr_seq_T07_009 + 1", "type": 1, "gba": (45, 13), "player_facing_dir": 4},    # pavilhao
                  {"script": "_EV_scr_seq_T07_010 + 1", "type": 1, "gba": (38, 31), "player_facing_dir": 4}],   # ginasio
        novos_coord=[{"script": "_EV_scr_seq_T07_011 + 1", "gba": (5, 16), "width": 1, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4005"},                                                             # estacao
                     # (02/12) o portao norte (52,1) caiu nas celulas da Route 8 (header R07): foi para a zona 012_R07
                     {"script": "_EV_scr_seq_T07_013 + 1", "gba": (46, 10), "width": 2, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4005"},                                                             # pavilhao
                     {"script": "_EV_scr_seq_T07_014 + 1", "gba": (39, 30), "width": 1, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4005"}],                                                            # ginasio
        warps={"MAP_T07R0101": (14, 28), "MAP_T07R0201": (47, 9), "MAP_T07PC0101": (7, 28), "MAP_T07SP0101": (5, 15),
               "MAP_T07R0501": (6, 36), "MAP_T07GYM0101": (39, 29), "MAP_T07R0701": (47, 28)},
        destinos={0: ("MAP_T08FS0101", 0), 3: ("MAP_D35R0102", 0), 5: ("MAP_T03GYM0101", 0), 6: ("MAP_T08R0601", 0)},
        coord={},
    ),
    # estacao de controle do lago de Horizon (01/12, etapa 2: GBA PalmLakeStation) no Rocket Hideout B1F de Mahogany.
    # A Chelsia perto da entrada, os tres recrutas da Team Palm (441-443), o MARILL e o PSYDUCK presos em redes; os
    # tres amplificadores sao placas novas nos armarios e na maquina da sala do meio; o terminal e o computador do
    # HGSS (script 004). Saem as estatuas de Persian, o alarme e o piso eletrico (gatilhos), os itens e a escada para
    # o B2F (o ultimo warp); a escada de entrada leva a porta da estacao em Horizon. Overlay scr_seq_0089_D35R0102.s
    "233_D35R0102": dict(
        origem=(0, 0),
        objetos={"_EV_scr_seq_D35R0102_001 + 1": ((48, 3), "baixo", {"script": "_EV_scr_seq_D35R0102_000 + 1",
                     "graphics_id": "SPRITE_LADY", "hidden_flag": _FLAGS["FLAG_HT_HORIZON_DONE"]}),          # Chelsia
                 "_EV_scr_seq_D35R0102_009 + 1": ((24, 23), "baixo", {"script": "_EV_scr_seq_D35R0102_001 + 1",
                     "graphics_id": "SPRITE_FOLLOWER_MON_STATIC_MARILL",
                     "hidden_flag": _FLAGS["FLAG_HT_HORIZON_PKMN_1"]}),                                      # MARILL
                 "_EV_scr_seq_D35R0102_010 + 1": ((26, 22), "baixo", {"script": "_EV_scr_seq_D35R0102_002 + 1",
                     "graphics_id": "SPRITE_FOLLOWER_MON_STATIC_PSYDUCK",
                     "hidden_flag": _FLAGS["FLAG_HT_HORIZON_PKMN_2"]}),                                      # PSYDUCK
                 "TRAINER_TEAM_ROCKET_GRUNT_15 - 1 + _std_npc_trainer": ((32, 3), "baixo", {                  # recruta 1
                     "script": "441 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ROCKETM", "param0": 2,
                     "hidden_flag": "FLAG_NOTHING"}),
                 "TRAINER_SCIENTIST_GS_GREGG - 1 + _std_npc_trainer": ((39, 16), "cima", {                    # recruta 2
                     "script": "442 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ROCKETW", "param0": 3,
                     "hidden_flag": "FLAG_NOTHING"}),
                 "_EV_scr_seq_D35R0102_002 + 1": ((22, 22), "direita", {                                      # recruta 3
                     "script": "443 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ROCKETM", "param0": 3,
                     "trainer_type": 1, "hidden_flag": "FLAG_NOTHING"})},
        # (29/12) as cinco estatuas oficiais de volta: os tiles delas sempre foram bloqueados e a sombra esta desenhada no
        # chao. Duas (011 e 012, em (44,28) e (18,28)) estavam em esconder; as outras tres emprestaram o objeto a Chelsia,
        # ao MARILL e ao PSYDUCK e voltam como objetos novos. Sem alarme, luta nem fala: os scripts sao so "end" no overlay
        novos_obj=[{"de": "233_D35R0102", "script": "_EV_scr_seq_D35R0102_011 + 1", "pos": p_}
                   for p_ in ((44, 3), (18, 3), (44, 10))],
        # a escada (10,29) nao tem destino em Lunia: aviso ao pisar no tapete e um passo de volta
        novos_coord=[{"script": "_EV_scr_seq_D35R0102_007 + 1", "gba": (10, 29), "width": 1, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4003"}],
        esconder={"std_itemball_d35r0102_hyper_potion",
                  "std_itemball_d35r0102_guard_spec_", "std_itemball_d35r0102_nugget"},
        placas={}, tirar_placas={"std_hiddenitem_d35r0102_revive"},
        novos_bg=[{"script": "_EV_scr_seq_D35R0102_003 + 1", "type": 0, "gba": (19, 9), "player_facing_dir": 4},   # amp 1
                  {"script": "_EV_scr_seq_D35R0102_005 + 1", "type": 0, "gba": (50, 20), "player_facing_dir": 4},  # amp 2
                  {"script": "_EV_scr_seq_D35R0102_006 + 1", "type": 0, "gba": (41, 21), "player_facing_dir": 4}], # amp 3
        tirar_coord={f"_EV_scr_seq_D35R0102_{n:03d} + 1" for n in [0, 5, 6, 7, 8] + list(range(13, 30))},
        warps={}, coord={}, tirar_warps={"MAP_D35R0103"},
        destinos={0: ("MAP_T07", 3)}),
    # ginasio de Horizon (01/12, etapa 2: GBA SootopolisCity_Gym do Hollowtide, Chelsia e tres treinadores) no interior
    # do ginasio de Pewter (o de Celadon ja e o do Nevard): a Chelsia no lugar do Brock, o guia, os dois treinadores
    # de Pewter viram A e B; o C entra como objeto novo, na linha 10 (o corredor da Chelsia). Overlay
    # scr_seq_0752_T03GYM0101.s; o script de nivel sai (0744)
    "426_T03GYM0101": dict(
        origem=(0, 0),
        objetos={"_EV_scr_seq_T03GYM0101_000 + 1": ((7, 4), "baixo", {"graphics_id": "SPRITE_LADY",
                                                                      "hidden_flag": "FLAG_NOTHING"}),   # Chelsia
                 "_EV_scr_seq_T03GYM0101_001 + 1": ((11, 25), "baixo"),                                    # guia
                 "TRAINER_CAMPER_JERRY - 1 + _std_npc_trainer": ((6, 20), "direita", {                   # A (Andrea)
                     "script": "403 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GIRL1", "param0": 2}),
                 "TRAINER_HIKER_EDWIN - 1 + _std_npc_trainer": ((8, 14), "esquerda", {                   # B (Daphne)
                     "script": "423 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSWOMAN2", "param0": 2})},
        placas={}, tirar_placas=set(), warps={}, coord={},
        novos_obj=[{"de": "426_T03GYM0101", "script": "TRAINER_HIKER_EDWIN - 1 + _std_npc_trainer", "pos": (10, 10),
                    "lado": "esquerda", "campos": {"script": "414 - 1 + _std_npc_trainer",              # C (Bridget)
                                                   "graphics_id": "SPRITE_LADY", "param0": 3}}],
        destinos={0: ("MAP_T07", 5)}),
    # interiores de Horizon (etapa 1): so as saidas; os NPCs do GBA ficam para a etapa 3
    "431_T08FS0101": dict(origem=(0, 0),                                  # Mart (o de Fuchsia) = MossdeepCity_Mart
                          objetos={"_EV_scr_seq_T08FS0101_002 + 1": ((8, 6), "cima", {"graphics_id": "SPRITE_WOMAN5"}),
                                   "_EV_scr_seq_T08FS0101_003 + 1": ((7, 9), "baixo", {"graphics_id": "SPRITE_GSBOY2"}),
                                   # o balcao especial (um clerk so no GBA) vira o marinheiro (script novo 004)
                                   "_EV_scr_seq_T08FS0101_000 + 1": ((11, 9), "esquerda", {
                                       "script": "_EV_scr_seq_T08FS0101_004 + 1", "graphics_id": "SPRITE_SEAMAN"})},
                          placas={}, tirar_placas=set(), warps={}, coord={},
                          destinos={0: ("MAP_T07", 0)}),
    "436_T08R0601": dict(origem=(0, 0),                                   # casa 4 (MOSSDEEP_CITY_HOUSE4)
                         # (29/12) sentada na cadeira (5,5), virada para a mesa, que fica a direita
                         objetos={"_EV_scr_seq_T08R0601_000 + 1": ((5, 5), "direita", {"graphics_id": "SPRITE_WOMAN2"}),
                                  "_EV_scr_seq_T08R0601_001 + 1": ((2, 5), "baixo", {"graphics_id": "SPRITE_GSBOY1"})},
                         esconder={"_EV_scr_seq_T08R0601_002 + 1", "_EV_scr_seq_T08R0601_003 + 1"},
                         placas={}, tirar_placas=set(), warps={}, coord={},
                         destinos={0: ("MAP_T07", 6)}),
    "434_T08R0401": dict(origem=(0, 0),                                   # casa 3, porta na zona da Route 7
                         objetos={"_EV_scr_seq_T08R0401_000 + 1": ((5, 5), "direita", {"graphics_id": "SPRITE_FISHING"})},
                         esconder={"_EV_scr_seq_T08R0401_001 + 1"},
                         placas={}, tirar_placas=set(), warps={}, coord={},
                         destinos={0: ("MAP_R09", 0)}),
    # (02/12, etapa 3) Centro de Horizon (o de Celadon) = MossdeepCity_PokemonCenter_1F: a mulher e a menina do GBA
    "350_T07PC0101": dict(origem=(0, 0),
                          objetos={"_EV_scr_seq_T07PC0101_001 + 1": ((5, 17), "cima", {"graphics_id": "SPRITE_WOMAN2"}),
                                   "_EV_scr_seq_T07PC0101_002 + 1": ((12, 15), "baixo", {"graphics_id": "SPRITE_GSGIRL1"})},
                          esconder={"_EV_scr_seq_T07PC0101_003 + 1"},
                          placas={}, tirar_placas=set(), warps={}, coord={}),
    # casa 1 de Horizon (R0501 de Celadon) = MossdeepCity_House1: o homem e a mulher do GBA; sai o terceiro
    "339_T07R0501": dict(origem=(0, 0),
                         objetos={"_EV_scr_seq_T07R0501_000 + 1": ((1, 4), "direita", {"graphics_id": "SPRITE_GSFIGHTER"}),
                                  "_EV_scr_seq_T07R0501_001 + 1": ((6, 6), "esquerda", {"graphics_id": "SPRITE_WOMAN2"})},
                         esconder={"_EV_scr_seq_T07R0501_002 + 1"},
                         placas={}, tirar_placas=set(), warps={}, coord={}),
    # Star Pavilion de Horizon (02/12, etapa 3: GBA PalmStarPavilion) na Celadon Mansion 1F: os 4 objetos de Celadon
    # viram o atendente, a guia, o astronomo e o garoto; a visitante entra como objeto novo; as exposicoes sao placas
    # novas (os quadros da parede de cima e tres pecas na lateral do bloco da escada); saem a placa de Celadon, a
    # escada para o 2o andar e a porta dos fundos (o GBA nao tem andar de cima). Overlay scr_seq_0796_T07R0201.s.
    # Os NPCs que andam no GBA (o garoto daqui, o rapaz e o marinheiro do Mart, o homem da casa 1, o garoto da casa 4)
    # ficam parados: o objeto do HGSS no lugar dele nao anda, e o teste fica deterministico
    "333_T07R0201": dict(
        origem=(0, 0),
        objetos={"_EV_scr_seq_T07R0201_000 + 1": ((14, 10), "esquerda", {"graphics_id": "SPRITE_GENTLEMAN"}),   # atendente
                 "_EV_scr_seq_T07R0201_001 + 1": ((5, 12), "direita", {"graphics_id": "SPRITE_LADY"}),         # guia
                 "_EV_scr_seq_T07R0201_002 + 1": ((6, 4), "cima", {"graphics_id": "SPRITE_GSMAN1"}),           # astronomo
                 "_EV_scr_seq_T07R0201_003 + 1": ((12, 4), "cima", {"graphics_id": "SPRITE_GSBOY1"})},         # garoto
        placas={}, tirar_placas={"_EV_scr_seq_T07R0201_004 + 1"},
        novos_obj=[{"de": "333_T07R0201", "script": "_EV_scr_seq_T07R0201_000 + 1", "pos": (3, 8), "lado": "cima",
                    "campos": {"script": "_EV_scr_seq_T07R0201_004 + 1", "graphics_id": "SPRITE_GSWOMAN2"}}],  # visitante
        novos_bg=[{"script": f"_EV_scr_seq_T07R0201_{n:03d} + 1", "type": 0, "gba": pos, "player_facing_dir": 4}
                  for n, pos in ((6, (2, 2)), (7, (4, 2)), (8, (6, 2)), (9, (8, 2)), (10, (12, 2)), (11, (14, 2)),
                                 (12, (9, 7)), (13, (9, 8)), (14, (9, 9)))]
                 # (29/12) elevador sem destino: tipo 1, como as portas trancadas de Ferralia (andando contra ou com A)
                 + [{"script": "_EV_scr_seq_T07R0201_015 + 1", "type": 1, "gba": (3, 2), "player_facing_dir": 4}],
        # lanterna, coroa, PIPLUP, gemeas, espelho do lago, andarilho; luneta, tabua, Moon Stone
        warps={}, coord={}, tirar_warps={"MAP_T07R0202", "MAP_T07R0206"}),
    # Route 13 (PalmRoute13, 02/12), header da Route 24 (R24, area 13). Os tres NPCs da Route 24 (os dois do Rocket da
    # ponte e o Rocket) viram a Luna, o Kaio e o Raul (TRAINER_PALM_ROUTE13_*: os ids do HGSS 479, 425 e 434). Sprites
    # do HGSS das classes mais proximas: Medium (SPRITE_ITAKO) para a Hex Maniac, Psychic (SPRITE_MYSTERY_2) e Hiker
    # (SPRITE_MOUNT_2). Sai o gatilho do Rocket (VAR_SCENE_ROUTE_24_ROCKET). Os itens usam os scripts de bola da Route 44
    # (fora de Lunia; 0747 troca os itens): Dusk Stone e Big Mushroom; a Spell Tag (19,14) e a placa oeste (2,15) caem na
    # celula (7,10), da Route 7, e ficam na zona dela. A bola da Pixie Plate da Route 7 (32,30) cai na celula (7,11), da
    # Route 13, e vem para ca
    "025_R24": dict(
        origem=ORIGENS["Route13"],
        objetos={"_EV_scr_seq_R24_000 + 1": ((26, 9), "cima", {                                       # Luna
                     "script": "479 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ITAKO", "trainer_type": 1, "param0": 1}),
                 "_EV_scr_seq_R24_001 + 1": ((10, 18), "esquerda", {                                  # Kaio
                     "script": "425 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_MYSTERY_2", "trainer_type": 1,
                     "param0": 1}),
                 "_EV_scr_seq_R24_002 + 1": ((25, 22), "baixo", {                                     # Raul
                     "script": "434 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_MOUNT_2", "trainer_type": 1,
                     "param0": 1, "hidden_flag": "FLAG_NOTHING"})},
        placas={}, tirar_placas=set(), warps={}, coord={}, tirar_coord={"_EV_scr_seq_R24_003 + 1"},
        # a placa oeste (2,15) e da zona da Route 7, mas e lida de baixo, da celula (7,11): entra tambem aqui (overlay
        # scr_seq_0215_R24.s, script 000)
        novos_bg=[{"script": "_EV_scr_seq_R24_000 + 1", "type": 1, "gba": (2, 15), "player_facing_dir": 4}],
        novos_obj=[{"de": "043_R44", "script": "std_itemball_r44_max_revive", "mapa": "Route13", "gba": (36, 15)},   # Dusk Stone
                   {"de": "043_R44", "script": "std_itemball_r44_ultra_ball", "mapa": "Route13", "gba": (7, 23)},    # Big Mushroom
                   {"de": "014_R09", "script": "std_itemball_r09_full_restore", "mapa": "Route7", "gba": (32, 30)}]),  # Pixie Plate
    # Route 8 (PalmRoute08, 02/12), header da Route 7 de Kanto (R07, area 15, a mesma de Horizon). Os quatro treinadores
    # do GBA entram como objetos novos (copias de um treinador da Route 9): Alan, Kiyo, Cora e Auron (ids do HGSS 400,
    # 468, 421 e 408 do 0100). Sprites das classes do HGSS: Hiker (SPRITE_MOUNT_2), Black Belt (SPRITE_GSFIGHTER) e,
    # para os Expert, os Ace Trainer (SPRITE_GSWOMAN3, SPRITE_GSMAN3). Itens: a bola da Route 7 de Kanto e duas da
    # Route 44 (0749 troca os itens). Placas: a da Route 7 de Kanto (sul) e duas novas (overlay scr_seq_0186_R07.s). Os
    # warps para a casa de portao de Saffron saem. As 4 linhas de cima de Horizon caem nas celulas da Route 8: o gatilho
    # do portao norte de Horizon vem para ca (script 003)
    "012_R07": dict(
        origem=ORIGENS["Route8"],
        objetos={"std_itemball_r07_mental_herb": ((14, 9), None)},                                       # Ice Stone
        placas={"_EV_scr_seq_R07_000 + 1": (18, 44)},                                                    # placa sul
        tirar_placas={"_EV_scr_seq_R07_001 + 1"},
        novos_bg=[{"script": "_EV_scr_seq_R07_001 + 1", "type": 1, "gba": (8, 21), "player_facing_dir": 4},   # mirante
                  {"script": "_EV_scr_seq_R07_002 + 1", "type": 1, "gba": (20, 2), "player_facing_dir": 4}],  # norte
        novos_obj=[{"de": "014_R09", "script": "TRAINER_HIKER_EOIN - 1 + _std_npc_trainer", "gba": p, "mapa": "Route8",
                    "lado": lado, "campos": {"script": f"{t} - 1 + _std_npc_trainer", "graphics_id": spr, "param0": 2,
                                             "trainer_type": 1, "hidden_flag": "FLAG_NOTHING"}}
                   for p, lado, t, spr in (((25, 41), "esquerda", 400, "SPRITE_MOUNT_2"),      # Alan
                                           ((16, 29), "baixo", 468, "SPRITE_GSFIGHTER"),       # Kiyo
                                           ((18, 17), "baixo", 421, "SPRITE_GSWOMAN3"),        # Cora
                                           ((22, 5), "baixo", 408, "SPRITE_GSMAN3"))] +        # Auron
                  [{"de": "044_R45", "script": "std_itemball_r45_elixir", "mapa": "Route8", "gba": (3, 20)},       # Never-Melt Ice
                   {"de": "044_R45", "script": "std_itemball_r45_max_potion", "mapa": "Route8", "gba": (29, 15)},   # Hyper Potion
                   # (02/12) Passway Village: o menino (copia de um NPC de Celadon)
                   {"de": "052_T07", "script": "_EV_scr_seq_T07_005 + 1", "mapa": "Passway", "gba": (14, 21),
                    "lado": "baixo", "campos": {"script": "_EV_scr_seq_R07_005 + 1", "graphics_id": "SPRITE_GSBOY1",
                                                "hidden_flag": "FLAG_NOTHING"}}],
        novos_coord=[{"script": "_EV_scr_seq_R07_003 + 1", "gba": (16, 49), "width": 2, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4005"}],                       # portao norte de Horizon (Horizon 52,1)
        warps={}, coord={}, tirar_warps={"MAP_R07R0101"},
        # (02/12) Passway Village: as linhas de baixo da vila (y 20-31 do GBA) caem nas celulas da Route 8. Aqui ficam
        # a placa da cidade (script 004), o menino (005; copia de um NPC de Celadon) e as portas das
        # casas 2 e 3 (warps 0 e 1 desta zona: os interiores voltam para ca)
        novos_bg_extra=[{"script": "_EV_scr_seq_R07_004 + 1", "type": 1, "mapa": "Passway", "gba": (15, 20),
                         "player_facing_dir": 4}],
        novos_warp=[((23, 24), "MAP_T05R0301", 0, "Passway"), ((5, 23), "MAP_T03R0601", 0, "Passway")]),
    # Passway Village (PalmPassway, 02/12, etapa 1), header MAP_R16R0301 (area 15; banco de textos e musica ajustados
    # no arm9, 0750). A arvore de Cut do HGSS vira o guardiao; os outros quatro NPCs sao copias dela. Os tres warps da
    # Route 16 saem; entram as portas do Centro, do Mart e da casa 1 (interiores de Lavender: Centro, Mart e a casa
    # R0201). Placas: o mural, a da trilha e as duas da fonte termal; o gatilho da escada do guardiao (fechada)
    "377_R16R0301": dict(
        origem=ORIGENS["Passway"],
        objetos={"std_field_cut": ((19, 9), "esquerda", {"script": "_EV_scr_seq_R16R0301_000 + 1",
                                                          "graphics_id": "SPRITE_GSMAN2", "hidden_flag": "FLAG_NOTHING"})},
        placas={}, tirar_placas=set(),
        novos_obj=[{"de": "377_R16R0301", "script": "std_field_cut", "mapa": "Passway", "gba": p_, "lado": lado,
                    "campos": {"script": f"_EV_scr_seq_R16R0301_{n:03d} + 1", "graphics_id": spr,
                               "hidden_flag": "FLAG_NOTHING"}}
                   for p_, lado, n, spr in (((3, 9), "cima", 1, "SPRITE_GSOLDMAN1"),       # o velho que olha o cume
                                            ((21, 19), "baixo", 2, "SPRITE_CAMPBOY"),      # viajante
                                            ((30, 19), "direita", 3, "SPRITE_MOUNT_2"),    # operario
                                            ((29, 10), "cima", 4, "SPRITE_WOMAN2"))],      # banhista
        novos_bg=[{"script": "_EV_scr_seq_R16R0301_005 + 1", "type": 1, "gba": (14, 8), "player_facing_dir": 4},   # mural
                  {"script": "_EV_scr_seq_R16R0301_006 + 1", "type": 1, "gba": (16, 9), "player_facing_dir": 4},   # trilha
                  {"script": "_EV_scr_seq_R16R0301_007 + 1", "type": 0, "gba": (27, 8), "player_facing_dir": 4},   # fonte
                  {"script": "_EV_scr_seq_R16R0301_007 + 1", "type": 0, "gba": (28, 8), "player_facing_dir": 4}],
        novos_coord=[{"script": "_EV_scr_seq_R16R0301_008 + 1", "gba": (17, 9), "width": 2, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4005"}],                                                   # escada do guardiao
        warps={}, coord={}, tirar_warps={"MAP_R16R0201", "MAP_R16R0101"},
        # (02/12) as setas da borda leste (35,18 e 35,19; warps 3 e 4) levam a porta oeste da casa de portao da Route 9
        # (17/12, Cap. 12) as setas do alto da escada (17,0 e 18,0; warps 5 e 6) levam as setas do pe da Storm Trail
        # (warps 3 e 4 do MAP_R28): passagem direta, como a ligacao "up" do GBA (trilha x = Passway x + 2)
        novos_warp=[((5, 16), "MAP_T05PC0101", 0), ((11, 16), "MAP_T05FS0101", 0), ((23, 15), "MAP_T05R0201", 0),
                    ((35, 18), "MAP_R07R0101", 1), ((35, 19), "MAP_R07R0101", 1),
                    # (24/12, aprovado em 23/12) a passagem direta virou casa de portao: a porta sul do R43R0101, no alto da escada
                    ((17, 5), "MAP_R43R0101", 0), ((18, 5), "MAP_R43R0101", 0)]),
    # Casa de portao entre a Passway e a Storm Trail (24/12): a do HGSS na saida norte de Mahogany (Lake of Rage), sem uso em
    # Lunia. Porta sul: Passway (warp 5 do R16R0301); porta norte: Storm Trail (warp 3 do R28). A trava da subida segue no
    # gatilho da escada da Passway (17-18, 9), antes da porta
    "138_R43R0101": dict(
        origem=(0, 0), objetos={}, placas={}, tirar_placas=set(), warps={}, coord={},
        destinos={0: ("MAP_R16R0301", 5), 1: ("MAP_R28", 3)}),
    # interiores de Passway: as saidas (etapa 1) e os NPCs do GBA (etapa 2, 02/12). Os NPCs ficam nos lugares dos do
    # HGSS (as salas sao outras) olhando para o lado do GBA; os que andam no GBA ficam parados
    # Centro (o de Lavender) = FallarborTown_PokemonCenter_1F: a menina, a mulher e o alpinista
    "389_T05PC0101": dict(origem=(0, 0),
                          objetos={"_EV_scr_seq_T05PC0101_001 + 1": ((11, 16), "direita", {"graphics_id": "SPRITE_GSGIRL1"}),
                                   "_EV_scr_seq_T05PC0101_002 + 1": ((12, 11), "cima", {"graphics_id": "SPRITE_WOMAN2"}),
                                   "_EV_scr_seq_T05PC0101_003 + 1": ((4, 17), "baixo", {"graphics_id": "SPRITE_GSOLDMAN1"})},
                          placas={}, tirar_placas=set(), warps={}, coord={},
                          destinos={0: ("MAP_R16R0301", 0)}),
    # Mart = FallarborTown_Mart: o homem e a mulher; o balcao especial voltou em 23/12; saem o SKITTY (o HGSS nao
    # tem o sprite parado dele) e a tutora do Metronome (tutores do Emerald ficam de fora, como o do Mimic e o do Sleep Talk)
    "388_T05FS0101": dict(origem=(0, 0),
                          objetos={"_EV_scr_seq_T05FS0101_002 + 1": ((8, 7), "baixo", {"graphics_id": "SPRITE_GSMIDDLEMAN1"}),
                                   "_EV_scr_seq_T05FS0101_003 + 1": ((10, 3), None, {"graphics_id": "SPRITE_WOMAN2"})},
                          placas={}, tirar_placas=set(), warps={}, coord={},
                          destinos={0: ("MAP_R16R0301", 1)}),
    # casa 1 = a pousada (PacifidlogTown_House1): o estalajadeiro (descanso que cura o time, overlay 0771) e a hospede;
    # saem o PSYDUCK, o NIDORINO e o PIDGEY da casa de Lavender
    "390_T05R0201": dict(origem=(0, 0),
                         objetos={"_EV_scr_seq_T05R0201_000 + 1": ((7, 7), "baixo", {"graphics_id": "SPRITE_GSMAN1"}),
                                  "_EV_scr_seq_T05R0201_001 + 1": ((5, 5), "esquerda", {"graphics_id": "SPRITE_WOMAN3"})},
                         esconder={"_EV_scr_seq_T05R0201_002 + 1", "_EV_scr_seq_T05R0201_003 + 1",
                                   "_EV_scr_seq_T05R0201_004 + 1"},
                         placas={}, tirar_placas=set(), warps={}, coord={},
                         destinos={0: ("MAP_R16R0301", 2)}),
    # casa 2 = a casa da anciã (SootopolisCity_House7): a anciã no lugar da senhora; a neta entra (script novo 001)
    "391_T05R0301": dict(origem=(0, 0),
                         # (29/12) sentada na cadeira (5,5), virada para a mesa, que fica a direita
                         objetos={"_EV_scr_seq_T05R0301_000 + 1": ((5, 5), "direita", {"graphics_id": "SPRITE_GSOLDWOMAN1"})},
                         novos_obj=[{"de": "391_T05R0301", "script": "_EV_scr_seq_T05R0301_000 + 1", "pos": (2, 5),
                                     "lado": "direita", "campos": {"script": "_EV_scr_seq_T05R0301_001 + 1",
                                                                   "graphics_id": "SPRITE_GSWOMAN1",
                                                                   "hidden_flag": "FLAG_NOTHING"}}],
                         placas={}, tirar_placas=set(), warps={}, coord={},
                         destinos={0: ("MAP_R07", 0)}),
    # casa 3 = a casa da familia (PacifidlogTown_House4) numa casa simples de Pewter (T03R0601; o teatro do Name Rater
    # de Lavender, usado na etapa 1, nao combina): a menina no lugar do velho; o menino e a mae entram (scripts 001/002)
    "430_T03R0601": dict(origem=(0, 0),
                         objetos={"_EV_scr_seq_T03R0601_000 + 1": ((8, 5), "esquerda", {"graphics_id": "SPRITE_GSGIRL1"})},
                         novos_obj=[{"de": "430_T03R0601", "script": "_EV_scr_seq_T03R0601_000 + 1", "pos": p_,
                                     "lado": lado, "campos": {"script": f"_EV_scr_seq_T03R0601_{n:03d} + 1",
                                                              "graphics_id": spr, "hidden_flag": "FLAG_NOTHING"}}
                                    for p_, lado, n, spr in (((5, 5), "direita", 1, "SPRITE_GSBOY1"),
                                                             ((3, 5), "baixo", 2, "SPRITE_WOMAN2"))],
                         placas={}, tirar_placas=set(), warps={}, coord={},
                         destinos={0: ("MAP_R07", 1)}),
    # Route 9 (PalmRoute09, o Iron Corridor, 02/12), header da Route 10 de Kanto (R10, area 13). Os quatro treinadores
    # do GBA entram como objetos novos (copias de um treinador da Route 9 de Kanto): Joseph, Drew, Heidi e Fabian (ids
    # do HGSS 462, 430, 455 e 435 do 0100), com os sprites das classes do HGSS (Guitarist = SPRITE_GSMAN2, como o
    # guitarrista do Rock Tunnel do HGSS; Camper, Picnicker). Itens: tres bolas de outras rotas (0756 troca os itens
    # para o Magnet, a Thunder Stone e a Electric Seed do GBA). Placas: as quatro do GBA (overlay scr_seq_0191_R10.s,
    # scripts 000-003); a placa e o item escondido da Route 10 saem. O Lt. Surge e o Zapdos ficam escondidos; os tres
    # warps da Route 10 (Rock Tunnel, usina, Centro) e o gatilho da usina saem. Na borda oeste, as setas levam a
    # porta leste da casa de portao entre a Passway e a rota (MAP_R07R0101, warp 0). No GBA os portoes da rota
    # (Palm181_EastGate e Palm190_EastGate) nao tem gatilho no mapa: a estrada fica aberta, como aqui
    "015_R10": dict(
        origem=ORIGENS["Route9"],
        objetos={}, placas={},
        esconder={"_EV_scr_seq_R10_002 + 1", "_EV_scr_seq_R10_003 + 1"},
        tirar_placas={"std_hiddenitem_r10_carbos", "_EV_scr_seq_R10_005 + 1", "_EV_scr_seq_R10_006 + 1"},
        novos_obj=[{"de": "014_R09", "script": "TRAINER_HIKER_EOIN - 1 + _std_npc_trainer", "gba": p, "mapa": "Route9",
                    "lado": lado, "campos": {"script": f"{t} - 1 + _std_npc_trainer", "graphics_id": spr, "param0": vis,
                                             "trainer_type": 1, "hidden_flag": "FLAG_NOTHING"}}
                   for p, lado, t, spr, vis in (((8, 17), "baixo", 462, "SPRITE_GSMAN2", 2),         # Joseph
                                                ((16, 15), "esquerda", 430, "SPRITE_CAMPBOY_2", 1),  # Drew
                                                ((30, 14), "cima", 455, "SPRITE_PICNICGIRL_2", 1),   # Heidi
                                                ((42, 16), "esquerda", 435, "SPRITE_GSMAN2", 1))] +  # Fabian
                  [{"de": "037_R36", "script": "std_itemball_r36_hyper_potion", "mapa": "Route9", "gba": (5, 22)},  # Magnet
                   {"de": "044_R45", "script": "std_itemball_r45_revive", "mapa": "Route9", "gba": (33, 16)},  # Thunder Stone
                   {"de": "045_R46", "script": "std_itemball_r46_x_speed", "mapa": "Route9", "gba": (36, 26)}],  # Electric Seed
        novos_bg=[{"script": "_EV_scr_seq_R10_000 + 1", "type": 1, "gba": (3, 17), "player_facing_dir": 4},   # oeste
                  {"script": "_EV_scr_seq_R10_001 + 1", "type": 1, "gba": (44, 17), "player_facing_dir": 4},  # leste
                  {"script": "_EV_scr_seq_R10_002 + 1", "type": 1, "gba": (35, 26), "player_facing_dir": 4},  # subestacao
                  {"script": "_EV_scr_seq_R10_003 + 1", "type": 0, "gba": (36, 24), "player_facing_dir": 4}],  # porta
        warps={}, coord={}, tirar_coord={"_EV_scr_seq_R10_000 + 1"},
        tirar_warps={"MAP_D05R0101", "MAP_R10R0201", "MAP_R10PC0101"},
        novos_warp=[((0, 18), "MAP_R07R0101", 0), ((0, 19), "MAP_R07R0101", 0)]),
    # Casa de portao entre a Passway e a Route 9 (02/12): a do HGSS entre a Route 7 de Kanto e Saffron (porta leste =
    # warp 0, porta oeste = warp 1). A oeste leva a Passway (a seta 35,18, warp 3 da zona da Passway), a leste a
    # Route 9 (a seta 0,18, warp 0 da Route 10). O guarda sai: as falas dele sao da usina de Kanto e de Lavender, e o
    # GBA nao tem casa de portao aqui (a casa so emenda os dois pedacos do desenho)
    "445_R07R0101": dict(
        origem=(0, 0), objetos={}, placas={}, tirar_placas=set(), warps={}, coord={},
        esconder={"_EV_scr_seq_R07R0101_000 + 1"},
        destinos={0: ("MAP_R10", 0), 1: ("MAP_R16R0301", 3)},
    ),
    # Voltara (PalmVoltara, 03/12, etapa 1), header de Saffron (T11, area 12). Os 7 primeiros NPCs de Saffron viram os
    # 7 do GBA (Hoc, operario, cientista, menina, recruta da Team Palm, guarda da saida sul e o velho; o 8o e os dois de
    # dia da semana saem). Sprites do HGSS: o recruta como os da Team Palm (SPRITE_ROCKETM), o guarda como policial. As
    # placas de Saffron saem e entram as do GBA (cidade, estacao, Data Center, ginasio e as tres portas trancadas);
    # gatilhos: a porta do Data Center (48,17, ate falar com o Hoc) e a saida sul (30-31,41, 7a insignia). Portas: o
    # Centro e o Mart de Viridian (os de Saffron sao os de Pillarton), as casas de Saffron que tem os mesmos modelos
    # (T11R0501 = ybc_h01, T11R0801 = ybc_mmc); a Silph Co. e o ginasio ficam nos tiles das portas do GBA, ainda
    # bloqueados (etapas do Data Center e do ginasio). Saem os portoes, a estacao (o interior e o de Tradepost), o dojo
    # e a casa de portao da Route 7 de Kanto (a de Passway/Route 9). Os scripts no overlay scr_seq_0827_T11.s
    "056_T11": dict(
        origem=ORIGENS["Voltara"],
        objetos={"_EV_scr_seq_T11_001 + 1": ((27, 18), "baixo", {"script": "_EV_scr_seq_T11_000 + 1", "graphics_id": "SPRITE_GSMAN1",
                                                                "hidden_flag": _FLAGS["FLAG_HT_VOLTARA_DONE"]}),        # Hoc
                 "_EV_scr_seq_T11_000 + 1": ((12, 20), "cima", {"script": "_EV_scr_seq_T11_001 + 1",
                                                               "graphics_id": "SPRITE_WORKMAN"}),                       # operario
                 "_EV_scr_seq_T11_002 + 1": ((40, 20), "cima", {"graphics_id": "SPRITE_GSASSISTANTM"}),                 # cientista
                 "_EV_scr_seq_T11_004 + 1": ((20, 26), "baixo", {"script": "_EV_scr_seq_T11_003 + 1",
                                                                "graphics_id": "SPRITE_GSGIRL1"}),                      # menina
                 "_EV_scr_seq_T11_006 + 1": ((49, 17), "baixo", {"script": "_EV_scr_seq_T11_004 + 1", "graphics_id": "SPRITE_ROCKETM",
                                                                "hidden_flag": _FLAGS["FLAG_HT_VOLTARA_HOC_MET"]}),     # recruta
                 "_EV_scr_seq_T11_003 + 1": ((32, 40), "cima", {"script": "_EV_scr_seq_T11_005 + 1",
                                                               "graphics_id": "SPRITE_POLICEMAN"}),                     # guarda
                 "_EV_scr_seq_T11_005 + 1": ((50, 37), "baixo", {"script": "_EV_scr_seq_T11_006 + 1",
                                                                "graphics_id": "SPRITE_GSOLDMAN1"})},                   # velho
        esconder={"_EV_scr_seq_T11_007 + 1", "_EV_scr_seq_T11_014 + 1", "_EV_scr_seq_T11_015 + 1"},
        placas={},
        tirar_placas={f"_EV_scr_seq_T11_{n:03d} + 1" for n in range(8, 14)},
        novos_bg=[{"script": "_EV_scr_seq_T11_007 + 1", "type": 1, "gba": (3, 17), "player_facing_dir": 4},    # cidade
                  {"script": "_EV_scr_seq_T11_008 + 1", "type": 1, "gba": (31, 17), "player_facing_dir": 4},   # estacao
                  {"script": "_EV_scr_seq_T11_009 + 1", "type": 1, "gba": (52, 17), "player_facing_dir": 4},   # Data Center
                  {"script": "_EV_scr_seq_T11_010 + 1", "type": 1, "gba": (36, 30), "player_facing_dir": 4}] + [  # ginasio
                 {"script": "_EV_scr_seq_T11_011 + 1", "type": 0, "gba": p_, "player_facing_dir": 4}
                 for p_ in ((25, 6), (36, 6), (4, 38))],                                                       # portas trancadas
        novos_coord=[{"script": "_EV_scr_seq_T11_012 + 1", "gba": (48, 17), "width": 1, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4005"},                                                             # Data Center
                     {"script": "_EV_scr_seq_T11_013 + 1", "gba": (30, 41), "width": 2, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4006"},                                                             # saida sul
                     {"script": "_EV_scr_seq_T11_014 + 1", "gba": (41, 31), "width": 1, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4007"}],                                                            # ginasio (etapa 3)
        tirar_warps={"MAP_R06R0201", "MAP_R08R0201", "MAP_R05R0301", "MAP_T11R0601", "MAP_T11R0101", "MAP_R07R0101"},
        # sobram, nesta ordem: 0 T11R0801 (casa 2), 1-2 T11R0701 (Data Center), 3 T11GYM0101, 4 Mart, 5 Centro, 6 T11R0501
        warps={"MAP_T11R0801": (23, 35), "MAP_T11R0701": [(48, 16), (49, 16)], "MAP_T11GYM0101": (41, 30),
               "MAP_T11FS0101": (15, 25), "MAP_T11PC0101": (9, 25), "MAP_T11R0501": (16, 35)},
        destinos={4: ("MAP_T02FS0101", 0), 5: ("MAP_T02PC0101", 0)},
        # (etapa 4) warp 7: a estacao (porta 27,17, um tile a direita da do GBA) leva ao terminal do porto de Olivine
        novos_warp=[((27, 17), "MAP_P01R0101", 0)],
        coord={},
        # (03/12, Route 10) as 20 linhas de cima da Route 10 caem nas celulas (7,2) e (8,2), que ficam com Voltara: o
        # Tomas (marinheiro, 21,18 da Route 10, copia de um nadador da Route 19 de Kanto) e a placa norte (20,4, script
        # 015 do overlay 0827) entram nesta zona
        novos_obj=[{"de": "088_W19", "script": "TRAINER_SWIMMER_M_JEROME - 1 + _std_npc_trainer", "mapa": "Route10",
                    "gba": (21, 18), "lado": "esquerda",
                    "campos": {"script": "431 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_SEAMAN_2", "param0": 2,
                               "trainer_type": 1, "hidden_flag": "FLAG_NOTHING"}}],
        novos_bg_extra=[{"script": "_EV_scr_seq_T11_015 + 1", "type": 1, "mapa": "Route10", "gba": (20, 4),
                         "player_facing_dir": 4}],
    ),
    # Route 10 (PalmRoute10, 03/12), header da Route 19 de Kanto (MAP_W19, area 18: praia e mar). Tres dos nadadores da
    # Route 19 viram a Rita (Tuber F: menina, o HGSS nao tem a classe), o Jonas (pescador) e a Luana (nadadora); o 4o
    # nadador, as placas de PARE, as pedras quebraveis e os operarios da obra da Route 19 saem. O Tomas e a placa norte
    # estao nas celulas de Voltara (zona 056_T11). Itens: a TM55 da Route 19 vira a Deep Sea Scale; a Damp Rock e o Max
    # Repel sao as bolas da Route 12 de Kanto (fora de Lunia) com o item trocado no scr_seq_0141 (0763). Placas: sul e
    # farol (scripts 004-005 do overlay 0958). Os itens escondidos e o portao de Fuchsia (W19R0101) saem
    "088_W19": dict(
        origem=ORIGENS["Route10"],
        objetos={"TRAINER_SWIMMER_M_JEROME - 1 + _std_npc_trainer": ((13, 26), "direita", {                 # Rita
                     "script": "453 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSGIRL1", "param0": 3}),
                 "TRAINER_SWIMMER_M_HAROLD - 1 + _std_npc_trainer": ((20, 36), "esquerda", {                # Jonas
                     "script": "459 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_FISHING_2", "param0": 2}),
                 "TRAINER_SWIMMER_M_TUCKER - 1 + _std_npc_trainer": ((22, 48), "esquerda", {                # Luana
                     "script": "427 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSSWIMMERW", "param0": 2}),
                 "std_itemball_w19_tm55": ((6, 21), None)},                                                  # Deep Sea Scale
        esconder={"TRAINER_SWIMMER_F_DEBBIE - 1 + _std_npc_trainer", 0, "std_field_rock_smash"} |
                 {f"_EV_scr_seq_W19_{n:03d} + 1" for n in range(4)},
        placas={"_EV_scr_seq_W19_005 + 1": (8, 23)},       # Palm200_SignBeacon
        # (03/12, Tidemouth) a placa sul (21,54) cai na celula (8,4), que fica com Tidemouth: vai para a zona 054_T09
        tirar_placas={"_EV_scr_seq_W19_004 + 1", "std_hiddenitem_w19_big_pearl", "std_hiddenitem_w19_pearl_2", "std_hiddenitem_w19_pearl",
                      "std_hiddenitem_w19_revive", "std_hiddenitem_w19_max_elixir"},
        warps={}, coord={}, tirar_warps={"MAP_W19R0101"},
        novos_obj=[{"de": "017_R12", "script": "std_itemball_r12_calcium", "mapa": "Route10", "gba": (7, 42)},      # Damp Rock
                   {"de": "017_R12", "script": "std_itemball_r12_yellow_flute", "mapa": "Route10", "gba": (26, 22)}],  # Max Repel
    ),
    # Route 12 River Bend (PalmRoute12, 18/12, etapa 2), header da Route 12 de Kanto (MAP_R12, area 14). Tres pescadores da
    # Route 12 viram o Artur (pescador), a Bia (piquenique) e o Nico (campista), parados e com a visao do GBA (2, 1, 1). Os
    # outros treinadores, o Cameron, o Snorlax e os meninos, a mulher, as arvores de corte e as 2 bolas da Route 12 (as
    # flags delas sao da Damp Rock e do Max Repel da Route 10) ficam escondidos; as placas, o item escondido e os warps
    # (portao da Route 11 e casa do pescador) de Kanto saem. Itens: as bolas das Seafoam Islands (fora de Lunia), com as
    # flags proprias (FLAG_HT_R12_ITEM_1-3, flags.py); a do Ice Heal vira a Mystic Water no scr_seq_0141 (0778). A placa
    # leste (37,13) cai na celula da Route 5 (zona 011_R06, script 005 do overlay 0184)
    "017_R12": dict(
        origem=ORIGENS["Route12"],
        objetos={"TRAINER_FISHERMAN_KYLE - 1 + _std_npc_trainer": ((20, 12), "esquerda", {                   # Artur
                     "script": "409 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_FISHING_2", "param0": 2}),
                 "TRAINER_FISHERMAN_MARTIN - 1 + _std_npc_trainer": ((4, 18), "direita", {                   # Bia
                     "script": "454 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_PICNICGIRL_2", "param0": 1}),
                 "TRAINER_FISHERMAN_STEPHEN - 1 + _std_npc_trainer": ((29, 20), "direita", {                 # Nico
                     "script": "417 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_CAMPBOY_2", "param0": 1})},
        esconder={"TRAINER_BIRD_KEEPER_GS_JUSTIN - 1 + _std_npc_trainer",
                  "TRAINER_YOUNG_COUPLE_VIC_AND_TARA - 1 + _std_npc_trainer",
                  "TRAINER_YOUNG_COUPLE_VIC_AND_TARA - 1 + _std_npc_trainer_2",
                  "TRAINER_FISHERMAN_BARNEY - 1 + _std_npc_trainer", "TRAINER_BIRD_KEEPER_GS_GAIL - 1 + _std_npc_trainer",
                  "TRAINER_FISHERMAN_KYLER - 1 + _std_npc_trainer", "std_itemball_r12_calcium",
                  "std_itemball_r12_yellow_flute", "std_field_cut", "_EV_scr_seq_R12_000 + 1", 65535,
                  "_EV_scr_seq_R12_005 + 1"},
        placas={},
        tirar_placas={"_EV_scr_seq_R12_002 + 1", "_EV_scr_seq_R12_003 + 1", "std_hiddenitem_r12_elixir"},
        warps={}, coord={}, tirar_warps={"MAP_R11R0101", "MAP_R12R0101"},
        novos_obj=[{"de": "408_D11R0102", "script": "std_itemball_d11r0102_ice_heal", "mapa": "Route12", "gba": (14, 6),
                    "campos": {"hidden_flag": _FLAGS["FLAG_HT_R12_ITEM_1"]}},                                   # Mystic Water
                   {"de": "409_D11R0103", "script": "std_itemball_d11r0103_water_stone", "mapa": "Route12", "gba": (19, 23),
                    "campos": {"hidden_flag": _FLAGS["FLAG_HT_R12_ITEM_2"]}},                                   # Water Stone
                   {"de": "410_D11R0104", "script": "std_itemball_d11r0104_big_pearl", "mapa": "Route12", "gba": (33, 25),
                    "campos": {"hidden_flag": _FLAGS["FLAG_HT_R12_ITEM_3"]}}],                                  # Big Pearl
    ),
    # interiores de Voltara (etapa 1: so as saidas, para os warps 0, 4, 5 e 6 da zona de Saffron acima); a escada da
    # casa de Saffron (T11R0802, o andar de cima) sai: a casa 2 do GBA tem um comodo so
    # (03/12, etapa 4b) os NPCs do GBA (Palm192_*): os do HGSS com fala simples ficam nos lugares deles, com a fala e o
    # sprite do NPC do GBA, parados (no GBA eles olham em volta ou ficam parados). Centro: a mulher do gerador, a
    # viajante de Ferralia e o garoto do ROTOM; Mart: o Expert das pilhas e o homem da Team Palm; casa 1: o tecnico de
    # computadores (a TM29 do Mr. Psychic sai, overlay 0833); casa 2: a moradora (saem o homem e a BLISSEY)
    "453_T02PC0101": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                          objetos={"_EV_scr_seq_T02PC0101_002 + 1": ((6, 13), "baixo", {"graphics_id": "SPRITE_GSWOMAN1"}),
                                   "_EV_scr_seq_T02PC0101_001 + 1": ((14, 13), "baixo", {"graphics_id": "SPRITE_GSWOMAN3"}),
                                   "_EV_scr_seq_T02PC0101_003 + 1": ((4, 17), "baixo", {"graphics_id": "SPRITE_BOY1"})},
                          destinos={0: ("MAP_T11", 5)}),
    "452_T02FS0101": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                          objetos={"_EV_scr_seq_T02FS0101_002 + 1": ((10, 4), "baixo", {"graphics_id": "SPRITE_GSMAN3"}),
                                   "_EV_scr_seq_T02FS0101_003 + 1": ((7, 9), "baixo", {"graphics_id": "SPRITE_MAN3"})},
                          destinos={0: ("MAP_T11", 4)}),
    "356_T11R0501": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                         objetos={"_EV_scr_seq_T11R0501_000 + 1": ((8, 5), "baixo", {"graphics_id": "SPRITE_GSASSISTANTM"})},
                         destinos={0: ("MAP_T11", 6)}),
    "361_T11R0801": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                         objetos={"_EV_scr_seq_T11R0801_001 + 1": ((2, 8), "baixo", {"graphics_id": "SPRITE_WOMAN3"})},
                         esconder={"_EV_scr_seq_T11R0801_000 + 1", "_EV_scr_seq_T11R0801_002 + 1"},
                         tirar_warps={"MAP_T11R0802"}, destinos={0: ("MAP_T11", 0)},
                         # (29/12) a escada (8,3) nao tem andar de cima em Lunia: aviso ao pisar no tapete e um passo
                         # de volta (script 003 do overlay scr_seq_0840_T11R0801.s)
                         novos_coord=[{"script": "_EV_scr_seq_T11R0801_003 + 1", "gba": (8, 3), "width": 1, "length": 1,
                                       "value": 0, "var": "VAR_TEMP_x4003"}]),
    # (03/12, etapa 4) estacao de Voltara (PalmStationVoltara) = terminal do porto de Olivine (P01R0101), livre desde
    # que o porto de Breezeport perdeu a porta para ele. O atendente (Palm250_VoltClerk, overlay 0152) fica na frente da
    # porta de embarque, que sai; o funcionario (Palm250_Staff, no lugar do Oak) fica na frente da porta lateral, que
    # vai para um canto fora da sala (0,0) e tambem volta a Voltara; os viajantes ficam nos lugares da mulher e do
    # garoto do HGSS (a esquerda e a direita, como no GBA), parados. A saida (warp 0) volta ao warp 7 de Voltara
    "226_P01R0101": dict(origem=(0, 0),
                         objetos={"_EV_scr_seq_P01R0101_000 + 1": ((7, 3), "baixo", {"graphics_id": "SPRITE_WOMAN3"}),
                                  0: ((2, 7), "direita", {"script": "_EV_scr_seq_P01R0101_001 + 1",
                                                          "graphics_id": "SPRITE_ASSISTANTM", "hidden_flag": "FLAG_NOTHING"}),
                                  "_EV_scr_seq_P01R0101_004 + 1": ((2, 5), "baixo", {"script": "_EV_scr_seq_P01R0101_003 + 1",
                                                                                      "graphics_id": "SPRITE_MAN1"}),
                                  "_EV_scr_seq_P01R0101_003 + 1": ((12, 4), "esquerda", {"script": "_EV_scr_seq_P01R0101_004 + 1",
                                                                                          "graphics_id": "SPRITE_WOMAN2"})},
                         placas={}, tirar_placas=set(), coord={},
                         tirar_warps={"MAP_T26"}, warps={"MAP_P01R0102": [(7, 11), (0, 0)]},
                         destinos={0: ("MAP_T11", 7), 1: ("MAP_T11", 7)}),
    # (03/12, etapa 2) Data Center 1F = saguao da Silph Co. de Saffron (PalmDataCenter1F). A recepcionista e o guarda
    # viram os dois recrutas (Palm193_Grunt1/2); o Steven sai. O recruta 2 fica ao lado do elevador, olhando para ele
    # (no GBA ele guarda a escada); o 1 vigia a passagem da direita, entre o anel da estatua e a parede. As telas
    # (Palm193_Screen) ficam na parede de cima. A porta leva aos dois tiles da porta dupla de Voltara (warp 1); o
    # elevador vai direto ao 2o andar (no GBA, a escada 13,1)
    "359_T11R0701": dict(
        origem=(0, 0),
        objetos={"_EV_scr_seq_T11R0701_000 + 1": ((20, 7), "esquerda", {                       # recruta 1
                     "script": "449 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ROCKETM", "trainer_type": 1,
                     "param0": 5, "hidden_flag": "FLAG_NOTHING"}),
                 "_EV_scr_seq_T11R0701_001 + 1": ((6, 3), "esquerda", {                         # recruta 2
                     "script": "450 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ROCKETW", "trainer_type": 1,
                     "param0": 3, "hidden_flag": "FLAG_NOTHING"})},
        esconder={"_EV_scr_seq_T11R0701_004 + 1"},
        placas={}, tirar_placas=set(), warps={}, coord={},
        novos_bg=[{"script": "_EV_scr_seq_T11R0701_003 + 1", "type": 0, "gba": (17, 2), "player_facing_dir": 0}],
        destinos={0: ("MAP_T11", 1), 1: ("MAP_T11R0702", 0)}),
    # Data Center 2F = 2o andar da Silph (PalmDataCenter2F). O Vega (Palm193_Vega) fica na frente da saida do elevador,
    # olhando para ela; os reles e o log sao as maquinas da parede de cima (as placas dos aparelhos do HGSS saem). O
    # aparelho da posicao do forno (4,6) vira o ROTOM preso (Palm260_GiftRotom); os outros aparelhos e o bebe saem
    "360_T11R0702": dict(
        origem=(0, 0),
        objetos={"_EV_scr_seq_T11R0702_001 + 1": ((4, 6), "baixo", {                           # ROTOM
                     "script": "_EV_scr_seq_T11R0702_004 + 1", "hidden_flag": _FLAGS["FLAG_HT_GIFT_ROTOM"]}),
                 "_EV_scr_seq_T11R0702_002 + 1": ((7, 6), "cima", {                             # Vega
                     "script": "475 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ROCKETM", "trainer_type": 1,
                     "param0": 2, "hidden_flag": "FLAG_NOTHING"})},
        esconder={"_EV_scr_seq_T11R0702_003 + 1", "_EV_scr_seq_T11R0702_004 + 1", "_EV_scr_seq_T11R0702_005 + 1",
                  "_EV_scr_seq_T11R0702_000 + 1"},
        placas={}, tirar_placas={"_EV_scr_seq_T11R0702_007 + 1"}, warps={}, coord={},
        novos_bg=[{"script": f"_EV_scr_seq_T11R0702_00{n} + 1", "type": 0, "gba": p, "player_facing_dir": 0}
                  for n, p in ((0, (1, 4)), (0, (2, 4)), (1, (3, 3)), (1, (4, 3)), (2, (12, 4)), (3, (10, 3)),
                               (3, (11, 3)))],
        destinos={0: ("MAP_T11R0701", 1)}),
    # (03/12, etapa 3) ginasio de Voltara = ginasio de Saffron (PalmHocGym). O labirinto de paineis do HGSS fica (o
    # quebra-cabeca dos feixes e consoles do GBA nao tem como existir: o HGSS nao tem feixe que se desliga). O Hoc fica
    # no lugar da Sabrina; os tres treinadores, na ordem do GBA, nas tres salas do caminho mais curto ate ele (entrada ->
    # sala de baixo a direita -> sala do meio a direita -> sala do meio a esquerda -> sala de cima a esquerda -> centro),
    # cada um com a visao do GBA sobre a linha entre os dois paineis da sala. Sprites das classes do HGSS: Guitarist =
    # SPRITE_GSMAN2 (como na Route 9), Expert = SPRITE_GSMAN3 (como na Route 8). O 4o treinador sai; o ROTOM do Hoc fica
    # de fora (sem sprite parado de ROTOM). O guia e as estatuas ficam nos do HGSS
    "366_T11GYM0101": dict(
        origem=(0, 0),
        objetos={"_EV_scr_seq_T11GYM0101_000 + 1": ((15, 13), "baixo", {"graphics_id": "SPRITE_GSMAN1",
                                                                        "hidden_flag": "FLAG_NOTHING"}),   # Hoc
                 "_EV_scr_seq_T11GYM0101_001 + 1": ((16, 23), "baixo"),                                    # guia
                 "TRAINER_MEDIUM_REBECCA - 1 + _std_npc_trainer": ((26, 24), "direita", {                  # A (Marcos)
                     "script": "473 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSMAN2", "param0": 2}),
                 "TRAINER_PSYCHIC_M_JARED - 1 + _std_npc_trainer": ((26, 14), "direita", {                 # B (Conor)
                     "script": "420 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSMAN3", "param0": 2}),
                 "TRAINER_MEDIUM_DARCY - 1 + _std_npc_trainer": ((5, 15), "esquerda", {                    # C (Paxton)
                     "script": "493 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSMAN3", "param0": 3})},
        esconder={"TRAINER_PSYCHIC_M_FRANKLIN - 1 + _std_npc_trainer"},
        placas={}, tirar_placas=set(), warps={}, coord={},
        destinos={0: ("MAP_T11", 3)}),
    # Tidemouth (PalmTidemouth, 03/12), header de Cinnabar (MAP_T09, area 18, a mesma da Route 10). Etapa 1: os 8 NPCs do
    # GBA (Palm201_*), parados (a turista e o garoto andam a toa no GBA): os 2 NPCs de Cinnabar e a bola da Magmarizer
    # viram a Nami, o marinheiro e a turista; os outros 5 sao copias do objeto da Nami com o script e o sprite trocados.
    # Placas da cidade, do hotel, do porto, do ginasio e do terminal (scripts 008-012 do overlay 0815) e a placa sul da
    # Route 10 (016, celula de Tidemouth); saem as placas e os itens escondidos de Cinnabar. Gatilhos do porto, do
    # ginasio (2 tiles: a escada do ginasio tem 2 colunas; no GBA o gatilho cobre so a da esquerda) e do hotel (013-015).
    # Portas na ordem do GBA: 0 Centro (o de Cinnabar), 1 Mart, 2 motel, 3 casa 2, 4 casa 4, 5-6 ginasio, 7 hotel
    "054_T09": dict(
        origem=ORIGENS["Tidemouth"],
        objetos={"_EV_scr_seq_T09_000 + 1": ((31, 18), "cima", {"graphics_id": "SPRITE_GSWOMAN2",
                                                               "hidden_flag": "FLAG_NOTHING"}),                 # Nami
                 "_EV_scr_seq_T09_004 + 1": ((24, 19), "baixo", {"script": "_EV_scr_seq_T09_001 + 1",
                                                                "graphics_id": "SPRITE_SEAMAN_2",
                                                                "hidden_flag": "FLAG_NOTHING"}),                # marinheiro
                 "std_itemball_t09_magmarizer": ((10, 18), "baixo", {"script": "_EV_scr_seq_T09_002 + 1",
                                                                    "graphics_id": "SPRITE_GSWOMAN1",
                                                                    "hidden_flag": "FLAG_NOTHING"})},           # turista
        novos_obj=[{"de": "054_T09", "script": "_EV_scr_seq_T09_000 + 1", "mapa": "Tidemouth", "gba": g_, "lado": l_,
                    "campos": {"script": f"_EV_scr_seq_T09_{n_:03d} + 1", "graphics_id": sp_, "hidden_flag": "FLAG_NOTHING"}}
                   for n_, g_, l_, sp_ in ((3, (46, 18), "baixo", "SPRITE_GSMAN3"),            # recepcionista do hotel
                                           (4, (35, 38), "esquerda", "SPRITE_SEAMAN"),         # marinheiro do porto
                                           (5, (16, 28), "cima", "SPRITE_GSMAN2"),             # homem do ginasio
                                           (6, (50, 38), "baixo", "SPRITE_GSBOY1"),            # garoto
                                           (7, (8, 29), "baixo", "SPRITE_GSOLDWOMAN1"))],      # senhora
        placas={},
        tirar_placas={"_EV_scr_seq_T09_001 + 1", "_EV_scr_seq_T09_002 + 1", "std_hiddenitem_t09_w21_rare_candy",
                      "std_hiddenitem_t09_iron", "std_hiddenitem_t09_star_piece"},
        novos_bg=[{"script": f"_EV_scr_seq_T09_{n_:03d} + 1", "type": 1, "gba": g_, "player_facing_dir": 4}
                  for n_, g_ in ((8, (29, 8)), (9, (39, 14)), (10, (29, 37)), (11, (13, 27)), (12, (33, 36)))],
        novos_bg_extra=[{"script": "_EV_scr_seq_T09_016 + 1", "type": 1, "mapa": "Route10", "gba": (21, 54),
                         "player_facing_dir": 4}],
        novos_coord=[{"script": "_EV_scr_seq_T09_013 + 1", "gba": (33, 37), "width": 1, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4005"},                                                             # porto
                     {"script": "_EV_scr_seq_T09_014 + 1", "gba": (18, 25), "width": 2, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4006"},                                                             # ginasio
                     {"script": "_EV_scr_seq_T09_015 + 1", "gba": (44, 17), "width": 1, "length": 1, "value": 0,
                      "var": "VAR_TEMP_x4007"}],                                                            # hotel
        warps={"MAP_T09PC0101": (21, 14)}, coord={},
        novos_warp=[((27, 14), "MAP_T03FS0101", 0), ((7, 13), "MAP_T03R0201", 0), ((5, 27), "MAP_T02R0201", 0),
                    ((45, 25), "MAP_T24R0701", 0), ((18, 24), "MAP_T02GYM0101", 0), ((19, 24), "MAP_T02GYM0101", 0),
                    ((44, 16), "MAP_T05R0701", 0)],
    ),
    # interiores de Tidemouth (etapa 1: as saidas, para os warps 1-7 da zona de Cinnabar acima; o Centro de Cinnabar ja
    # sai no warp 0). Interiores livres do HGSS: o Mart de Pewter (Mart), a casa 2 de Pewter (motel), a casa 2 de
    # Viridian (casa 2), a casa 7 de Cianwood (casa 4), o ginasio de Viridian (ginasio, fechado nesta etapa) e a casa 7
    # de Lavender (hotel, fechado nesta etapa)
    # (09/12) a casa 4 era a casa 6 de Lavender, que no HGSS e o memorial com tumulos: passa para a casa 7 de Cianwood
    # (09/12) os NPCs do GBA (Palm202_*): os do HGSS com fala simples ficam nos lugares deles, com a fala e o sprite do NPC
    # do GBA, parados; os outros saem. Centro: o velho e a moca nos dois NPCs de Cinnabar e a menina num objeto novo
    # (script 003 do overlay 0816); Mart: o homem da capa de chuva e o senhor do barco (o balconista da loja especial de
    # Pewter voltou em 23/12); motel: o dono (sai o NIDORAN); casa 2: a moradora do WAILMER (saem o homem, a menina, o SPEAROW e o
    # RATTATA); casa 4: o morador e a moradora (sai a menininha; o AZUMARILL do GBA fica de fora: sem sprite
    # parado no HGSS)
    "460_T09PC0101": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                          objetos={"_EV_scr_seq_T09PC0101_001 + 1": ((11, 18), "esquerda", {"graphics_id": "SPRITE_GSOLDMAN1"}),
                                   "_EV_scr_seq_T09PC0101_002 + 1": ((6, 15), "baixo", {"graphics_id": "SPRITE_GSWOMAN1"})},
                          novos_obj=[{"de": "460_T09PC0101", "script": "_EV_scr_seq_T09PC0101_002 + 1", "pos": (4, 17),
                                      "lado": "baixo", "campos": {"script": "_EV_scr_seq_T09PC0101_003 + 1",
                                                                  "graphics_id": "SPRITE_GSGIRL1"}}]),
    "427_T03FS0101": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                          objetos={"_EV_scr_seq_T03FS0101_002 + 1": ((6, 9), "baixo", {"graphics_id": "SPRITE_GSMIDDLEMAN1"}),
                                   "_EV_scr_seq_T03FS0101_003 + 1": ((10, 9), "baixo", {"graphics_id": "SPRITE_GSGENTLEMAN"})},
                          destinos={0: ("MAP_T09", 1)}),
    "425_T03R0201": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                         objetos={"_EV_scr_seq_T03R0201_000 + 1": ((4, 5), "baixo")},
                         esconder={"_EV_scr_seq_T03R0201_001 + 1"},
                         destinos={0: ("MAP_T09", 2)}),
    "449_T02R0201": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                         objetos={"_EV_scr_seq_T02R0201_000 + 1": ((5, 6), "direita", {"graphics_id": "SPRITE_GSOLDWOMAN1"})},
                         esconder={f"_EV_scr_seq_T02R0201_{n:03d} + 1" for n in (1, 2, 3)},
                         destinos={0: ("MAP_T09", 3)}),
    "221_T24R0701": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                         objetos={"_EV_scr_seq_T24R0701_000 + 1": ((5, 5), "baixo", {"graphics_id": "SPRITE_GSMAN1"}),
                                  "_EV_scr_seq_T24R0701_001 + 1": ((8, 7), "baixo", {"graphics_id": "SPRITE_GSWOMAN2"})},
                         esconder={"_EV_scr_seq_T24R0701_002 + 1"},
                         destinos={0: ("MAP_T09", 4)}),
    # (09/12, Tidemouth etapa 3) ginasio de Tidemouth (GBA PalmNamiGym) no interior do ginasio de Viridian, com o
    # labirinto de setas do HGSS (as piscinas e as alavancas do GBA ficam de fora). A Nami no lugar do Blue (sempre no
    # palco: sem a flag dos dias da semana). Os tres nadadores do GBA (treinadores 465, 480 e 458) nos lugares da Salma,
    # do Bonita e da Elan, de baixo para cima como no GBA (A, B, C), com a visao do HGSS (1: o labirinto de setas joga o
    # jogador na frente deles; com a visao 4 do GBA a luta comecaria no meio de um giro); os sprites dos treinadores do
    # HGSS ficam (os nadadores do HGSS sao sprites dentro da agua). Saem o Arabella e o Ida (a dupla Elan & Ida vira um
    # treinador so). O guia, as estatuas e o gatilho do guia na entrada continuam (scripts 001, 003 e 004)
    "448_T02GYM0101": dict(
        origem=(0, 0),
        objetos={"_EV_scr_seq_T02GYM0101_000 + 1": ((5, 4), "baixo", {"graphics_id": "SPRITE_GSWOMAN2",
                                                                       "hidden_flag": "FLAG_NOTHING"}),     # Nami
                 "TRAINER_ACE_TRAINER_F_SALMA - 1 + _std_npc_trainer": ((2, 37), None, {
                     "script": "465 - 1 + _std_npc_trainer"}),                                              # A
                 "TRAINER_ACE_TRAINER_M_BONITA - 1 + _std_npc_trainer": ((2, 23), None, {
                     "script": "480 - 1 + _std_npc_trainer"}),                                              # B
                 "TRAINER_DOUBLE_TEAM_ELAN_AND_IDA - 1 + _std_npc_trainer": ((5, 11), None, {
                     "script": "458 - 1 + _std_npc_trainer"})},                                             # C
        esconder={"TRAINER_ACE_TRAINER_M_ARABELLA - 1 + _std_npc_trainer",
                  "TRAINER_DOUBLE_TEAM_ELAN_AND_IDA - 1 + _std_npc_trainer_2"},
        placas={}, tirar_placas=set(), warps={}, coord={},
        destinos={0: ("MAP_T09", 5)}),
    # (09/12, Tidemouth etapa 3) Tidemouth Grand Hotel (GBA PalmGrandHotel) no 1o andar da Radio Tower de Lavender: os
    # sete NPCs do GBA (Palm271_*). A recepcionista no balcao do HGSS; o concierge ao lado do balcao, a direita, como no
    # GBA; o funcionario que barra os andares de cima ao pe da escada (o lugar do policial do HGSS); o do elevador no
    # canto de cima, a esquerda, como no GBA; os hospedes nos lugares do GBA (a menina anda a toa, como no GBA; e uma
    # copia do homem que anda no HGSS). Sprites: GSMAN2 para os dois funcionarios (MAN_3 no GBA), WOMAN3, GSGIRL1 e
    # GSMIDDLEMAN1 para os hospedes. Saem o diretor (os dois objetos dele: o concierge e o do elevador) e as duas placas
    "394_T05R0701": dict(
        origem=(0, 0),
        objetos={"_EV_scr_seq_T05R0701_001 + 1": ((16, 3), "baixo", {"script": "_EV_scr_seq_T05R0701_002 + 1",
                                                                      "graphics_id": "SPRITE_GSMAN2"}),     # funcionario
                 "_EV_scr_seq_T05R0701_003 + 1": [
                     ((10, 8), "baixo", {"script": "_EV_scr_seq_T05R0701_001 + 1",
                                         "hidden_flag": "FLAG_NOTHING"}),                                    # concierge
                     ((5, 3), "baixo", {"graphics_id": "SPRITE_GSMAN2", "hidden_flag": "FLAG_NOTHING"})],   # elevador
                 "_EV_scr_seq_T05R0701_002 + 1": ((3, 6), "direita", {"script": "_EV_scr_seq_T05R0701_006 + 1",
                                                                       "graphics_id": "SPRITE_GSMIDDLEMAN1"}),  # hospede 3
                 "_EV_scr_seq_T05R0701_004 + 1": ((14, 5), "esquerda", {"graphics_id": "SPRITE_WOMAN3"})},  # hospede 1
        novos_obj=[{"de": "394_T05R0701", "script": "_EV_scr_seq_T05R0701_002 + 1", "pos": (4, 4),
                    "campos": {"script": "_EV_scr_seq_T05R0701_005 + 1", "graphics_id": "SPRITE_GSGIRL1"}}],  # hospede 2
        placas={}, tirar_placas={"_EV_scr_seq_T05R0701_005 + 1", "_EV_scr_seq_T05R0701_006 + 1"}, warps={}, coord={},
        destinos={0: ("MAP_T09", 7)}),
    # (09/12, Tidemouth etapa 2) complexo oceanico da Team Palm nos andares B2F e B3F do Rocket Hideout de Mahogany (o
    # B1F ja e a estacao do lago de Horizon, da mesma Team Palm). 1o andar (PalmOceanComplex1F) = B2F: o marinheiro
    # (Palm203_Boat) fica na escada de baixo, a esquerda (a que ia ao B1F e sai), no lugar do Lance; a balsa do porto
    # deixa o jogador ao lado dele. Os tres recrutas (Palm203_Grunt1-3, treinadores 444-446) sao os tres recrutas do
    # HGSS, nos lugares e com a visao deles; o 3o guarda a escada para o nucleo ("ABELF is upstairs"). A maquina de
    # geradores e a turbina (as seis placas do painel, script 010); o reservatorio e uma placa nova na parede do
    # corredor de cima. Saem o Lance, a Ariana, os Electrodes, os Murkrows, os itens e os gatilhos de senha. As
    # escadas entre B2F e B3F continuam como no HGSS (os ids dos warps do B3F para o B2F caem um, porque o do B1F sai)
    "234_D35R0103": dict(
        origem=(0, 0),
        objetos={0: [((10, 29), "direita", {"script": "_EV_scr_seq_D35R0103_000 + 1", "graphics_id": "SPRITE_SEAMAN",
                                             "hidden_flag": "FLAG_NOTHING", "trainer_type": 0})],     # marinheiro
                 "TRAINER_TEAM_ROCKET_GRUNT_18 - 1 + _std_npc_trainer": ((38, 25), None, {               # recruta 1
                     "script": "444 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ROCKETM", "hidden_flag": "FLAG_NOTHING"}),
                 "TRAINER_TEAM_ROCKET_GRUNT_16 - 1 + _std_npc_trainer": ((48, 25), None, {               # recruta 2
                     "script": "445 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ROCKETW", "hidden_flag": "FLAG_NOTHING"}),
                 "TRAINER_TEAM_ROCKET_GRUNT_17 - 1 + _std_npc_trainer": ((13, 3), None, {                # recruta 3
                     "script": "446 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_ROCKETM", "hidden_flag": "FLAG_NOTHING"})},
        esconder={"_EV_scr_seq_D35R0103_001 + 1", "_EV_scr_seq_D35R0103_004 + 1", "_EV_scr_seq_D35R0103_005 + 1",
                  "_EV_scr_seq_D35R0103_006 + 1", "std_itemball_d35r0103_tm46"},
        placas={}, tirar_placas={"std_hiddenitem_d35r0103_full_heal", "std_hiddenitem_d35r0103_x_sp__def"},
        novos_bg=[{"script": "_EV_scr_seq_D35R0103_002 + 1", "type": 0, "gba": (24, 2), "player_facing_dir": 0}] +  # tanque
                 [{"script": "_EV_scr_seq_D35R0103_010 + 1", "type": 0, "gba": (x_, 17), "player_facing_dir": 0}
                  for x_ in range(28, 34)],                         # turbina: a frente da maquina, vista do corredor
        tirar_coord={f"_EV_scr_seq_D35R0103_{n:03d} + 1" for n in (3, 8, 9, 11, 12, 13, 14)},
        warps={}, coord={}, tirar_warps={"MAP_D35R0102"}),
    # nucleo (PalmOceanComplexCore) = B3F: o escritorio do chefe e a sala do Abelf. O Abelf (Palm204_Abelf, treinador
    # 406) no lugar do Giovanni, na frente da mesa, que e o console principal (Palm204_Console, script 002); some com
    # FLAG_HT_TIDEMOUTH_COMPLEX_DONE. A Nami (Palm204_Nami, script 001) no lugar do Petrel, a direita, olhando para ele.
    # Os computadores da parede de cima sao o monitor (Palm204_Monitor, script 003). Saem os cientistas, os recrutas,
    # o rival, o Lance, os Murkrows, os itens e os gatilhos do Petrel
    "235_D35R0104": dict(
        origem=(0, 0),
        objetos={0: [None, None, None,                                                                  # Lance, Dragonite, rival
                     ((24, 7), "esquerda", {"script": "_EV_scr_seq_D35R0104_001 + 1", "graphics_id": "SPRITE_GSWOMAN2",
                                            "hidden_flag": "FLAG_NOTHING", "trainer_type": 0}),     # Nami (Petrel)
                     None,                                                                          # Murkrow 2
                     ((21, 7), "baixo", {"script": "406 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_RKANBUM",
                                         "trainer_type": 1, "param0": 4,
                                         "hidden_flag": _FLAGS["FLAG_HT_TIDEMOUTH_COMPLEX_DONE"]})]},  # Abelf (Giovanni)
        esconder={"_EV_scr_seq_D35R0104_000 + 1", "TRAINER_SCIENTIST_GS_ROSS - 1 + _std_npc_trainer",
                  "TRAINER_SCIENTIST_GS_MITCH - 1 + _std_npc_trainer", "TRAINER_TEAM_ROCKET_GRUNT_19 - 1 + _std_npc_trainer",
                  "TRAINER_TEAM_ROCKET_F_GRUNT_5 - 1 + _std_npc_trainer", "_EV_scr_seq_D35R0104_005 + 1",
                  "_EV_scr_seq_D35R0104_004 + 1", "std_itemball_d35r0104_protein", "std_itemball_d35r0104_x_special",
                  "std_itemball_d35r0104_tm49", "std_itemball_d35r0104_full_heal", "std_itemball_d35r0104_ultra_ball"},
        placas={}, tirar_placas=set(),
        novos_bg=[{"script": "_EV_scr_seq_D35R0104_002 + 1", "type": 0, "gba": (x_, 6), "player_facing_dir": 0}
                  for x_ in (21, 22)] +                                                              # console (mesa)
                 [{"script": "_EV_scr_seq_D35R0104_003 + 1", "type": 0, "gba": (x_, 3), "player_facing_dir": 0}
                  for x_ in range(20, 28)],                                                          # monitores
        tirar_coord={f"_EV_scr_seq_D35R0104_{n:03d} + 1" for n in (2, 3, 7)},
        warps={}, coord={},
        destinos={i: ("MAP_D35R0103", i) for i in range(4)}),
    # Route 11 (PalmRoute11, 09/12), header da Route 21 de Kanto (MAP_W21, area 18). Tres pescadores da Route 21 viram os
    # Cooltrainers do GBA (Vincent, Felix e Leroy, com os sprites dos Ace Trainers do HGSS; a Felix tem o retrato e o
    # sprite de mulher no GBA); os outros treinadores, o Cameron (pescador das segundas) e o homem da Route 21 saem.
    # Itens: as bolas da Route 15 (PP Up, Rose Incense) e da Route 8 de Kanto (TM41), fora de Lunia, com o item trocado no
    # scr_seq_0141 (0768). Placas leste e do tunel (scripts 002-003 do overlay 0961); o portao das insignias e um gatilho
    # na entrada leste (004). O tunel da Liga (warp 0, porta da kn_chika em 9,7) leva ao Indigo Plateau (MAP_T10), que
    # faz o papel da League Island do GBA (EverGrande); o warp 0 do Plateau (a saida para o Victory Road) volta ao tunel
    "090_W21": dict(
        origem=ORIGENS["Route11"],
        objetos={"TRAINER_FISHERMAN_ARNOLD - 1 + _std_npc_trainer": ((36, 18), "baixo", {                  # Vincent
                     "script": "508 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSMAN3", "param0": 2}),
                 "TRAINER_FISHERMAN_MURPHY - 1 + _std_npc_trainer": ((24, 12), "cima", {                    # Felix
                     "script": "436 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSWOMAN3", "param0": 1}),
                 "TRAINER_FISHERMAN_LIAM - 1 + _std_npc_trainer": ((14, 9), "baixo", {                      # Leroy
                     "script": "469 - 1 + _std_npc_trainer", "graphics_id": "SPRITE_GSMAN3", "param0": 1})},
        esconder={f"TRAINER_{t} - 1 + _std_npc_trainer" for t in (
                     "FISHERMAN_GIDEON", "SWIMMER_F_NIKKI", "SWIMMER_F_CHELAN", "SWIMMER_F_KENDRA", "SWIMMER_M_TYSON",
                     "SWIMMER_M_ESTEBAN", "SWIMMER_M_DUANE", "BIRD_KEEPER_GS_EASTON", "BIRD_KEEPER_GS_KINSLEY")} |
                 {"_EV_scr_seq_W21_000 + 1", 65535},
        placas={},
        tirar_placas={"std_hiddenitem_w21_stardust", "std_hiddenitem_w21_stardust_2", "std_hiddenitem_w21_stardust_3",
                      "std_hiddenitem_t09_w21_rare_candy"},
        novos_bg=[{"script": "_EV_scr_seq_W21_002 + 1", "type": 1, "gba": (44, 19), "player_facing_dir": 4},   # leste
                  {"script": "_EV_scr_seq_W21_003 + 1", "type": 1, "gba": (11, 8), "player_facing_dir": 4}],   # tunel
        novos_coord=[{"script": "_EV_scr_seq_W21_004 + 1", "gba": (46, 20), "width": 1, "length": 2, "value": 0,
                      "var": "VAR_TEMP_x4005"}],                                                    # portao das insignias
        novos_obj=[{"de": "020_R15", "script": "std_itemball_r15_rose_incense", "mapa": "Route11", "gba": (4, 22)},  # Full Restore
                   {"de": "013_R08", "script": "std_itemball_r08_tm41", "mapa": "Route11", "gba": (38, 4)},          # Max Revive
                   {"de": "020_R15", "script": "std_itemball_r15_pp_up", "mapa": "Route11", "gba": (21, 27)}],       # PP Max
        warps={}, coord={},
        novos_warp=[((9, 7), "MAP_T10", 0)],
    ),
    # Indigo Plateau (MAP_T10) = League Island (09/12, Route 11): a saida para o Victory Road (warp 0) leva ao tunel da
    # Route 11 (warp 0 da Route 21 de Kanto). (09/12, Liga) o header MAP_T10 passa para a ilha da Liga do desenho (parte
    # alta de Ever Grande): a saida do tunel na boca de caverna do GBA (18,27), a porta da Liga no warp do GBA (18,5), a
    # placa da Liga na do GBA (23,15; texto do GBA no banco do T10). Sai o Rare Candy escondido (o GBA nao tem item na ilha)
    "055_T10": dict(origem=ORIGENS["Liga"], objetos={}, placas={"_EV_scr_seq_T10_000 + 1": (23, 15)},
                    tirar_placas={"std_hiddenitem_t10_rare_candy"},
                    warps={"MAP_D43R0103": (18, 27), "MAP_T10R0101": (18, 5)}, coord={},
                    destinos={0: ("MAP_W21", 0)}),
    # Storm Trail (17/12, Cap. 12 etapa 1): header MAP_R28 (Route 28) nas celulas (3-4,11) da trilha. Os 2 itens do GBA
    # nessas linhas sao bolas do Mt. Silver de dentro (inalcancavel em Lunia), ja com o mesmo item e flag propria: Max
    # Elixir (30,47) e Full Restore (36,28). Saida sul (17/12, decisao do diretor: passagem direta): as setas (19-20,49;
    # warps 3 e 4) levam as setas do alto da escada da Passway (17-18,0; warps 5 e 6 do MAP_R16R0301). Os eventos da Route 28
    # (placa, bolas, arvore de Cut e as portas do portao e da casa) ficam na celula antiga (26-27,8), sem acesso. Steven,
    # Leon, Metagross, Charizard e os 7 gatilhos das cenas ficam para os eventos do programador (etapa 2)
    # (17/12, Cap. 12 etapa 2a) as bolas passam para flags proprias (flags.json, quarta faixa do flags.py: bolas da Bell
    # Tower, mapa que Lunia nao alcanca); o script da bola (o item) continua o do Mt. Silver. O Steven (22,38, olhando
    # para a esquerda; script 004 do overlay 0223) e o Leon (10,18, olhando para baixo; 005), com os gatilhos das cenas
    # do GBA: Palm220_StevenScene (19-20,38; 002) e Palm220_LeonScene (7-11,20; 003). Bonecos: o Steven do HGSS
    # (SPRITE_DAIGO, o do museu de Pewter) e, provisorio, o Ace Trainer do HGSS para o Leon (no GBA, o Tucker). O
    # Metagross e o Charizard nao entram (decisao do diretor, 17/12: nao andam ao lado deles)
    "029_R28": dict(origem=ORIGENS["StormTrail"], objetos={}, placas={}, tirar_placas=set(), warps={}, coord={},
                    novos_obj=[{"de": "417_D41R0106", "script": "std_itemball_d41r0106_max_elixir", "mapa": "StormTrail",
                                "gba": (30, 47), "campos": {"hidden_flag": _FLAGS["FLAG_HT_STORM_TRAIL_ITEM_1"]}},
                               {"de": "119_D41R0101", "script": "std_itemball_d41r0101_full_restore", "mapa": "StormTrail",
                                "gba": (36, 28), "campos": {"hidden_flag": _FLAGS["FLAG_HT_STORM_TRAIL_ITEM_2"]}},
                               {"de": "029_R28", "script": "std_itemball_r28_tm35", "mapa": "StormTrail", "gba": (22, 38),
                                "lado": "esquerda", "campos": {"script": "_EV_scr_seq_R28_004 + 1", "graphics_id": "SPRITE_DAIGO",
                                                               "hidden_flag": "FLAG_NOTHING"}},
                               {"de": "029_R28", "script": "std_itemball_r28_tm35", "mapa": "StormTrail", "gba": (10, 18),
                                "lado": "baixo", "campos": {"script": "_EV_scr_seq_R28_005 + 1", "graphics_id": "SPRITE_GSMAN3",
                                                            "hidden_flag": "FLAG_NOTHING"}},
                               # (24/12) com a montanha 7 linhas acima, a trilha inteira e as 7 ultimas linhas da crista ficam nesta
                               # zona: as duas bolas dali tambem aqui, com o mesmo item e a mesma flag da copia do 087_T31 (o
                               # HGSS so mostra os objetos da zona do header onde o jogador esta)
                               {"de": "417_D41R0106", "script": "std_itemball_d41r0106_max_revive", "mapa": "StormTrail",
                                "gba": (14, 3), "campos": {"hidden_flag": _FLAGS["FLAG_HT_STORM_TRAIL_ITEM_3"]}},
                               {"de": "103_D01R0101", "script": "std_itemball_d01r0101_pp_max", "mapa": "StormRidge",
                                "gba": (26, 42), "campos": {"hidden_flag": _FLAGS["FLAG_HT_STORM_RIDGE_ITEM_1"]}}],
                    novos_coord=[{"script": "_EV_scr_seq_R28_002 + 1", "gba": (19, 38), "width": 2, "length": 1, "value": 0,
                                  "var": "VAR_TEMP_x4005"},                                              # cena do Steven
                                 {"script": "_EV_scr_seq_R28_003 + 1", "gba": (7, 20), "width": 5, "length": 1, "value": 0,
                                  "var": "VAR_TEMP_x4005"}],                                             # cena do Leon
                    # (24/12) porta norte da casa de portao R43R0101, abaixo da escada (eram as setas de (19-20,49))
                    novos_warp=[((19, 45), "MAP_R43R0101", 1), ((20, 45), "MAP_R43R0101", 1)]),
    # as 18 linhas de cima da trilha (celulas 3-4,10) ficam com MAP_T31 (Mt. Silver por fora), o header da crista (etapa
    # 2 dos mapas): o Max Revive (14,3) do GBA, com a bola do Max Revive do Mt. Silver de dentro. O resto da zona fica na
    # celula antiga (25,8), sem acesso
    # (17/12, etapa 1b) a crista (PalmStormRidge) e o cume (PalmStormSummit) tambem sao desta zona. Itens da crista com
    # bolas de mapas sem acesso em Lunia, ja com o mesmo item e flag propria (provisorias, como as da trilha): o PP Max
    # (26,42) com a da Diglett's Cave (a porta dela na Route 11 de Kanto virou o ginasio de Pillarton) e o Full Restore
    # (10,16) com a do Mt. Mortar. A placa da cabana (16,37; script 003 do overlay 0949, texto do GBA no banco 636).
    # Warps novos (os dois do HGSS ficam na celula antiga): 2 = a porta da cabana (13,37) -> casa de descanso da Route 26
    # (R26R0101); 3 = a boca da caverna do cume (7,13) -> caverna do Moltres (D41R0105). A Cynthia e os gatilhos dela, o
    # Tavinho, o Doge e os gatilhos do cume (cena e vento) sao da etapa 2 (programador)
    # (17/12, Cap. 12 etapa 2a) as tres bolas com flags proprias (flags.json, quarta faixa); a Cynthia (18,13 da crista,
    # olhando para baixo; script 005 do overlay 0949) com o boneco oficial dela no HGSS (SPRITE_CHAMPION, o das Sinjoh
    # Ruins) e os gatilhos (17-18,14; 004) de Palm230_CynthiaStop. Depois da luta ela fica em (19,13) olhando para a
    # esquerda (script 006 no header, como o Palm230_OnTransition)
    "087_T31": dict(origem=ORIGENS["StormTrail"], objetos={}, placas={}, tirar_placas=set(), warps={}, coord={},
                    novos_obj=[{"de": "417_D41R0106", "script": "std_itemball_d41r0106_max_revive", "mapa": "StormTrail",
                                "gba": (14, 3), "campos": {"hidden_flag": _FLAGS["FLAG_HT_STORM_TRAIL_ITEM_3"]}},
                               {"de": "103_D01R0101", "script": "std_itemball_d01r0101_pp_max", "mapa": "StormRidge",
                                "gba": (26, 42), "campos": {"hidden_flag": _FLAGS["FLAG_HT_STORM_RIDGE_ITEM_1"]}},
                               {"de": "238_D38R0104", "script": "std_itemball_d38r0104_full_restore", "mapa": "StormRidge",
                                "gba": (10, 16), "campos": {"hidden_flag": _FLAGS["FLAG_HT_STORM_RIDGE_ITEM_2"]}},
                               {"de": "474_D51R0201", "script": "_EV_scr_seq_D51R0201_001 + 1", "mapa": "StormRidge",
                                "gba": (18, 13), "lado": "baixo", "campos": {"script": "_EV_scr_seq_T31_005 + 1",
                                                                           "hidden_flag": "FLAG_NOTHING"}},
                               # o Leon tambem aqui (a mesma posicao, 10,18 da trilha; script 007 = a fala de depois): o
                               # HGSS so mostra os objetos da zona do header onde o jogador esta, e a linha 18 e a
                               # divisa; sem a copia ele sumia quando o jogador passava para a linha 17 (testado)
                               {"de": "087_T31", "script": "std_itemball_t31_reaper_cloth", "mapa": "StormTrail",
                                "gba": (10, 18), "lado": "baixo", "campos": {"script": "_EV_scr_seq_T31_007 + 1",
                                                                           "graphics_id": "SPRITE_GSMAN3",
                                                                           "hidden_flag": "FLAG_NOTHING"}},
                               # (17/12, etapa 2b) o cume (Palm240_*): o Tavinho (11,6, olhando para baixo; objeto 7,
                               # script 008) com o boneco provisorio do Red (o retrato de batalha dele no GBA e no DS
                               # e o do Red), e o Doge (12,15, olhando para cima; objeto 8, script 009) com o provisorio
                               # da Liga (SPRITE_WATARU), escondido pela FLAG_HT_HIDE_SUMMIT_DOGE ate a cena (o header
                               # liga a flag antes do epilogo e desliga depois, script 012)
                               {"de": "087_T31", "script": "std_itemball_t31_reaper_cloth", "mapa": "StormSummit",
                                "gba": (11, 6), "lado": "baixo", "campos": {"script": "_EV_scr_seq_T31_008 + 1",
                                                                          "graphics_id": "SPRITE_RED",
                                                                          "hidden_flag": "FLAG_NOTHING"}},
                               {"de": "087_T31", "script": "std_itemball_t31_reaper_cloth", "mapa": "StormSummit",
                                "gba": (12, 15), "lado": "cima", "campos": {"script": "_EV_scr_seq_T31_009 + 1",
                                                                          "graphics_id": "SPRITE_WATARU",
                                                                          "hidden_flag": _FLAGS["FLAG_HT_HIDE_SUMMIT_DOGE"]}}],
                    novos_coord=[{"script": "_EV_scr_seq_T31_004 + 1", "mapa": "StormRidge", "gba": (17, 14), "width": 2,
                                  "length": 1, "value": 0, "var": "VAR_TEMP_x4005"},                   # Cynthia
                                 # (17/12, etapa 2b) a cena do Tavinho (11-12,9; Palm240_Scene, script 010) e o vento na
                                 # frente da boca da caverna (7,14; Palm242_HollowWind, script 011)
                                 {"script": "_EV_scr_seq_T31_010 + 1", "mapa": "StormSummit", "gba": (11, 9), "width": 2,
                                  "length": 1, "value": 0, "var": "VAR_TEMP_x4005"},
                                 {"script": "_EV_scr_seq_T31_011 + 1", "mapa": "StormSummit", "gba": (7, 14), "width": 1,
                                  "length": 1, "value": 0, "var": "VAR_TEMP_x4005"}],
                    novos_bg=[{"script": "_EV_scr_seq_T31_003 + 1", "type": 1, "mapa": "StormRidge", "gba": (16, 37),
                               "player_facing_dir": 4}],
                    novos_warp=[((13, 37), "MAP_R26R0101", 0, "StormRidge"), ((7, 13), "MAP_D41R0105", 0, "StormSummit")]),
    # interiores da Storm Mountain (17/12, etapa 1b; CP-DS-12_PLANO.md secao 2). Cabana da Joy = a casa de descanso da
    # Route 26 (R26R0101, casa pequena, sem uso em Lunia): a mulher do HGSS (que cura o time) sai; a Joy e a Chansey
    # entram na etapa 2 (programador). A porta volta para a da crista (warp 2 do MAP_T31)
    # (17/12, etapa 2a) a mulher do HGSS vira a Joy (Palm231_Joy: cura; script 000 do overlay 0219), no alto a esquerda
    # como no GBA (2,3 de 10x8 -> 2,4), e a Chansey (Palm231_Chansey; 001, que no HGSS ja era a fala de uma Chansey) a
    # direita da porta (6,6 -> 6,7), com o boneco parado da Chansey do HGSS
    "267_R26R0101": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                         objetos={"_EV_scr_seq_R26R0101_000 + 1": ((2, 4), "baixo", {"graphics_id": "SPRITE_PCWOMAN1",
                                                                                      "hidden_flag": "FLAG_NOTHING"})},
                         novos_obj=[{"de": "267_R26R0101", "script": "_EV_scr_seq_R26R0101_000 + 1", "pos": (6, 7),
                                     "lado": "esquerda", "campos": {"script": "_EV_scr_seq_R26R0101_001 + 1",
                                                                    "graphics_id": "SPRITE_FOLLOWER_MON_STATIC_CHANSEY",
                                                                    "hidden_flag": "FLAG_NOTHING"}}],
                         destinos={0: ("MAP_T31", 2)}),
    # caverna do Steven (PalmStormHollow, 30x32, uma entrada) = a caverna do Moltres no Mt. Silver (D41R0105, uma
    # entrada, corredores dos dois lados e a camara do meio; o D41R0104 e uma sala de 7x7). O Moltres e os dois itens
    # escondidos do HGSS saem. O montanhista (11,27 do GBA, 2 acima e 1 a direita da entrada) fica parado perto da entrada
    # (script 002 do overlay 0106); os tres itens vao para os corredores, na proporcao do GBA: Salamencite (19,3, no
    # alto a direita) no topo do corredor da direita, Full Restore (23,15) no meio dele, Garchompite (4,17) no meio do
    # da esquerda. Bolas: duas do Mt. Silver de dentro com o item trocado (0774, scr_seq_0141) e a do Full Restore da
    # Bell Tower; (17/12, etapa 2a) as flags passam a ser as FLAG_HT_HOLLOW_ITEM_1-3 do GBA (flags.json, quarta faixa).
    # A saida volta para a boca da caverna (warp 3 do MAP_T31)
    "416_D41R0105": dict(origem=(0, 0), objetos={}, placas={}, warps={}, coord={},
                         esconder={"_EV_scr_seq_D41R0105_000 + 1"},
                         tirar_placas={"std_hiddenitem_d41r0105_ultra_ball", "std_hiddenitem_d41r0105_hyper_potion"},
                         novos_obj=[{"de": "416_D41R0105", "script": "_EV_scr_seq_D41R0105_000 + 1", "pos": (11, 20),
                                     "lado": "baixo", "campos": {"script": "_EV_scr_seq_D41R0105_002 + 1",
                                                                 "graphics_id": "SPRITE_MOUNT_2",
                                                                 "hidden_flag": "FLAG_NOTHING"}},
                                    {"de": "413_D41R0102", "script": "std_itemball_d41r0102_pure_incense", "pos": (18, 2),
                                     "campos": {"hidden_flag": _FLAGS["FLAG_HT_HOLLOW_ITEM_1"]}},
                                    {"de": "413_D41R0102", "script": "std_itemball_d41r0102_dawn_stone", "pos": (2, 12),
                                     "campos": {"hidden_flag": _FLAGS["FLAG_HT_HOLLOW_ITEM_2"]}},
                                    {"de": "309_D17R0108", "script": "std_itemball_d17r0108_full_restore", "pos": (18, 11),
                                     "campos": {"hidden_flag": _FLAGS["FLAG_HT_HOLLOW_ITEM_3"]}}],
                         destinos={0: ("MAP_T31", 3)}),
    # epilogo (PalmMarineEpilogue, a cena do Kyogre) = a camara da Embedded Tower (D52R0103, onde o HGSS mostra o Kyogre e
    # o Groudon). O Rayquaza sai; o Kyogre, o Doge e a cena sao da etapa 2 (no GBA entra e sai por warpsilent do cume). A
    # porta do corredor (16,29), que o GBA nao tem, volta para a boca da caverna do cume (warp 3 do MAP_T31)
    # (17/12, etapa 2b) a cena (Palm241_Scene): o objeto do Rayquaza vira o Kyogre (o boneco parado do HGSS, o mesmo da
    # camara do Kyogre, D52R0102, no mesmo lugar: 16,11), e o Doge (provisorio da Liga, SPRITE_WATARU) fica 5 abaixo
    # (16,16), olhando para cima, como no GBA (Kyogre 9,22, Doge 9,27). O jogador chega 3 a direita e 1 acima do Doge
    # (19,15; no GBA 12,26) e fica invisivel; a cena e o script 001 do overlay 0135, pela tabela de quadros do header
    # (VAR_HT_EPILOGUE = 1)
    "478_D52R0103": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                         objetos={"_EV_scr_seq_D52R0103_000 + 1": ((16, 11), None, {
                             "graphics_id": "SPRITE_FOLLOWER_MON_STATIC_KYOGRE", "hidden_flag": "FLAG_NOTHING"})},
                         novos_obj=[{"de": "087_T31", "script": "std_itemball_t31_reaper_cloth", "pos": (16, 16),
                                     "lado": "cima", "campos": {"script": "_EV_scr_seq_D52R0103_002 + 1",
                                                                "graphics_id": "SPRITE_WATARU",
                                                                "hidden_flag": "FLAG_NOTHING"}}],
                         destinos={0: ("MAP_T31", 3)}),
    # Liga etapa 2 (16/12): o saguao da Liga (GBA EverGrandeCity_PokemonLeague_1F) no saguao do Indigo Plateau. O GBA tem
    # dois guardas na porta das salas; o HGSS tem um (counterm, na frente da porta, 11,8): o 2o e uma copia dele ao lado
    # (12,8; objeto 9, usado pelo script 008 do overlay 0819). Saem o gatilho do rival (o canone nao tem rival) e ficam
    # escondidos o lutador, o velho e o Abra do HGSS (o saguao do GBA so tem a enfermeira, o Mart e os guardas); ficam as
    # atendentes do Union Room e do Colosseum e o quadro de rankings, como nos Centros de Lunia
    "271_T10R0101": dict(origem=(0, 0), objetos={}, placas={}, tirar_placas=set(), warps={}, coord={},
                         esconder={"_EV_scr_seq_T10R0101_001 + 1", "_EV_scr_seq_T10R0101_002 + 1",
                                   "_EV_scr_seq_T10R0101_003 + 1"},
                         tirar_coord={"_EV_scr_seq_T10R0101_006 + 1"},
                         novos_obj=[{"de": "271_T10R0101", "script": "_EV_scr_seq_T10R0101_008 + 1", "pos": (12, 8)}]),
    # Liga etapa 3 (17/12): a sala do campeao (GBA EverGrandeCity_ChampionsRoom) na sala do Lance. No GBA o Doge esta
    # sozinho; a Mary e o Prof. Oak do HGSS (o canone nao tem professor nem reporter) ficam escondidos. Todos os objetos
    # da sala tem o script 0: na ordem do arquivo, o Lance (o Doge, sprite provisorio), o Oak, a Mary, a porta de tras e
    # a porta do fundo; so os dois do meio saem, os outros ficam onde estao
    "276_T10R0601": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                         objetos={0: [((6, 6), None), None, None, ((6, 26), None), ((6, 2), None)]}),
    # Liga, bonecos provisorios (17/12, 0771): so os equivalentes diretos da escolha do GBA (AUDITORIA_GBA secao 28) que o
    # HGSS tem; o resto (Angelic/Sidney, Pkas/Drake, Doge/Wallace) fica nos bonecos do HGSS ate o diretor escolher.
    # Riven = Psychic M (SPRITE_MYSTERY_2, o mesmo dos Psychic de Lunia) na sala do Koga; Du = Black Belt (SPRITE_GSFIGHTER,
    # o mesmo dos Black Belt de Lunia) na sala do Bruno. A posicao e a direcao do HGSS ficam; so troca o graphics_id
    "273_T10R0301": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                         objetos={"_EV_scr_seq_T10R0301_001 + 1": ((6, 11), None, {"graphics_id": "SPRITE_MYSTERY_2"})}),
    "274_T10R0401": dict(origem=(0, 0), placas={}, tirar_placas=set(), warps={}, coord={},
                         objetos={"_EV_scr_seq_T10R0401_001 + 1": ((6, 10), None, {"graphics_id": "SPRITE_GSFIGHTER"})}),
}


# (24/12) mar com Surf: gatilhos do escurecimento no meio do mar, nas zonas de Breezeport, Passway, Route 11 e Tidemouth (mar.py)
for _z, _ev in mar.gatilhos(ORIGENS).items():
    ZONAS[_z]["novos_coord"] = ZONAS[_z].get("novos_coord", []) + _ev


def mover(j, z):
    ox, oy = z["origem"]
    w = lambda x, y: (X0 + ox + x, Z0 + oy + y)
    usados_obj = {}
    for o in j.get("object_events", []):        # (09/12) o Indigo Plateau nao tem objetos
        if o["script"] in z["objetos"]:
            val = z["objetos"][o["script"]]
            if isinstance(val, list):                    # varios objetos com o mesmo script: na ordem do arquivo
                k = usados_obj.get(o["script"], 0); usados_obj[o["script"]] = k + 1
                val = val[k] if k < len(val) else None
                if val is None:
                    o["hidden_flag"] = "FLAG_GOT_TRAINER_CARD"
                    continue
            (x, y), lado = val[0], val[1]
            o["x"], o["z"] = w(x, y)
            if lado:
                o["movement_type"], o["initial_dir"] = OLHA[lado]
                o["movement_range_x"] = o["movement_range_z"] = 0
            for k, v in (val[2] if len(val) > 2 else {}).items():   # troca de treinador/sprite (Route 3)
                o[k] = v
        elif o["script"] in z.get("esconder", ()):
            o["hidden_flag"] = "FLAG_GOT_TRAINER_CARD"   # ligada no comeco do jogo: o NPC do HGSS nunca aparece
    j["coord_events"] = [c for c in j.get("coord_events", []) if c["script"] not in z.get("tirar_coord", ())]
    j["bg_events"] = [b for b in j.get("bg_events", []) if b["script"] not in z["tirar_placas"]]
    usados = {}
    for b in j["bg_events"]:
        if b["script"] in z["placas"]:
            pos = z["placas"][b["script"]]
            if isinstance(pos, list):                    # o mesmo script em varias placas: na ordem do arquivo
                k = usados.get(b["script"], 0); usados[b["script"]] = k + 1
                pos = pos[min(k, len(pos) - 1)]
            b["x"], b["z"] = w(*pos)
    # warps que saem (porta de um interior do HGSS que o mapa do GBA nao tem); os ids dos outros warps mudam, entao so
    # serve para um mapa cujos warps ninguem mais usa
    if "warp_events" in j or z.get("novos_warp"):
        j["warp_events"] = [wp for wp in j.get("warp_events", []) if wp["dest_header_id"] not in z.get("tirar_warps", ())]
    usados_w = {}
    for wp in j.get("warp_events", []):
        if wp["dest_header_id"] in z["warps"]:
            pos = z["warps"][wp["dest_header_id"]]
            if isinstance(pos, list):                    # varios warps com o mesmo destino: na ordem do arquivo
                k = usados_w.get(wp["dest_header_id"], 0); usados_w[wp["dest_header_id"]] = k + 1
                pos = pos[min(k, len(pos) - 1)]
            wp["x"], wp["z"] = w(*pos)
    for i, (dest, did) in z.get("destinos", {}).items():   # porta que leva a outro mapa (casa de portao)
        j["warp_events"][i]["dest_header_id"], j["warp_events"][i]["dest_warp_id"] = dest, did
    for nw in z.get("novos_warp", []):                     # seta de warp no fim de uma estrada (portao), porta nova
        (x, y), dest, did = nw[:3]
        wx, wz = gba(nw[3], x, y) if len(nw) > 3 else w(x, y)   # 4o campo: o mapa do GBA das coordenadas
        j["warp_events"].append({"x": wx, "z": wz, "dest_header_id": dest, "dest_warp_id": did, "y": 0})
    for o in z.get("novos_obj", []):
        src = json.load(open(os.path.join(HG, f"data/eventdata/zone_event/{o['de']}.json")))
        n = dict(next(e for e in src["object_events"] if e["script"] == o["script"]))
        n["id"] = len(j["object_events"])               # id numerico (um nome obj_* precisaria de simbolo no hg-engine)
        n["x"], n["z"] = w(*o["pos"]) if "pos" in o else gba(o["mapa"], *o["gba"])   # pos: tile do interior
        if o.get("lado"):
            n["movement_type"], n["initial_dir"] = OLHA[o["lado"]]
            n["movement_range_x"] = n["movement_range_z"] = 0
        for k, v in o.get("campos", {}).items():
            n[k] = v
        j["object_events"].append(n)
    for b in z.get("novos_bg", []) + z.get("novos_bg_extra", []):
        x, zz = gba(b["mapa"], *b["gba"]) if "mapa" in b else w(*b["gba"])
        j.setdefault("bg_events", []).append({"script": b["script"], "type": b["type"], "x": x, "z": zz, "y": 0,
                                              "player_facing_dir": b["player_facing_dir"]})
    for c in z.get("novos_coord", []):
        x, zz = gba(c["mapa"], *c["gba"]) if "mapa" in c else w(*c["gba"])   # mapa: o do GBA das coordenadas
        j.setdefault("coord_events", []).append({"script": c["script"], "x": x, "z": zz, "width": c["width"],
                                                 "length": c["length"], "y": 0, "value": c["value"], "var": c["var"]})
    for c in j.get("coord_events", []):
        if c["script"] in z["coord"]:
            ref, cx, cz, wd, ln = z["coord"][c["script"]][:5]
            c["x"], c["z"] = (X0 + cx, Z0 + cz) if ref == "global" else w(cx, cz)
            c["width"], c["length"] = wd, ln
            for k, v in (z["coord"][c["script"]][5] if len(z["coord"][c["script"]]) > 5 else {}).items():
                c[k] = v                                 # variavel/valor que armam o gatilho
    return j


def diff(rel, old, new):
    """Diff unificado aplicavel pelo patch(1), com a marca de arquivo sem quebra de linha no fim."""
    out = []
    for line in difflib.unified_diff(old.splitlines(True), new.splitlines(True), "a/" + rel, "b/" + rel):
        out.append(line if line.endswith("\n") else line + "\n\\ No newline at end of file\n")
    return "".join(out)


def zona(hg, out, nome, arquivo):
    rel = f"data/eventdata/zone_event/{nome}.json"
    old = open(os.path.join(hg, rel)).read()
    new = json.dumps(mover(json.loads(old), ZONAS[nome]), indent=2, ensure_ascii=False) + ("\n" if old.endswith("\n") else "")
    open(os.path.join(out, arquivo), "w").write(diff(rel, old, new))


def guarda_route4(hg, out):
    """Guarda da casa de portao da Route 4 (24/12), no 0723. Sem a insignia do Vessel (BADGE_PLAIN), quem anda para leste volta
    um passo; quem vem da Route 4 (olha para oeste) passa sempre. A insignia e conferida no proprio gatilho, e nao numa
    variavel ligada antes: assim vale tambem no CONTINUE dentro da casa e nos saves antigos. Com a insignia, a variavel
    temporaria desliga o gatilho ate a proxima entrada. Falas: banco 379, mensagens 8 (sem) e 0 (com a insignia), no texts.json."""
    rel = "data/scr_seq/include/event_R31R0101.inc"
    old = open(os.path.join(hg, rel)).read()
    a_ = ".equ _EV_scr_seq_R31R0101_002, 2\n"
    assert a_ in old
    parts = [diff(rel, old, old.replace(a_, a_ + ".equ _EV_scr_seq_R31R0101_003, 3\n"))]
    rel = "data/scr_seq/scr_seq_0231_R31R0101.s"
    old = open(os.path.join(hg, rel)).read()
    new = old.replace("scrdef scr_seq_R31R0101_002\n", "scrdef scr_seq_R31R0101_002\nscrdef scr_seq_R31R0101_003\n")
    a_ = "scr_seq_R31R0101_002:\n\tsimple_npc_msg 0\n\tend\n"
    assert new != old and a_ in new
    new = new.replace(a_, """scr_seq_R31R0101_002:   // guarda: antes da insignia do Vessel, a estrada fechada; depois, aberta
\tplay_se SEQ_SE_DP_SELECT
\tlockall
\tfaceplayer
\tcheck_badge BADGE_PLAIN, VAR_SPECIAL_RESULT
\tcompare VAR_SPECIAL_RESULT, 1
\tgoto_if_eq _HT_GuardOpen
\tnpc_msg 8
\tgoto _HT_GuardEnd
_HT_GuardOpen:
\tnpc_msg 0
_HT_GuardEnd:
\twait_button
\tclosemsg
\treleaseall
\tend

scr_seq_R31R0101_003:   // gatilho depois do guarda: sem a insignia do Vessel, quem vai para leste volta um passo
\tcheck_badge BADGE_PLAIN, VAR_TEMP_x4002
\tcompare VAR_TEMP_x4002, 1
\tgoto_if_eq _HT_GatePass
\tget_player_facing VAR_TEMP_x4002
\tcompare VAR_TEMP_x4002, DIR_EAST
\tgoto_if_ne _HT_GateEnd
\tscrcmd_609
\tlockall
\tapply_movement obj_R31R0101_counterm, _HT_GuardAlert
\twait_movement
\tnpc_msg 8
\twait_button
\tclosemsg
\ttoggle_following_pokemon_movement 0   // o seguidor recua junto, como nas barreiras do HGSS (R22R0101, Route 32)
\twait_following_pokemon_movement
\tfollowing_pokemon_movement 56
\tapply_movement obj_player, _HT_StepBack
\twait_movement
\twait_following_pokemon_movement
\ttoggle_following_pokemon_movement 1
\tfollowing_pokemon_movement 48
\treleaseall
_HT_GateEnd:
\tend
_HT_GatePass:
\tsetvar VAR_TEMP_x4003, 1
\tend

\t.balign 4
_HT_GuardAlert:
\tstep MOVEMENT_EMOTE_EXCLAMATION, 1
\tstep_end
\t.balign 4
_HT_StepBack:
\tstep MOVEMENT_UNK_71, 1
\tstep MOVEMENT_STEP_LEFT, 1
\tstep MOVEMENT_UNK_72, 1
\tstep_end
""")
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0723-portao-ferralia-route4.patch"), "a").write("".join(parts))


def route12(hg, out):
    """Route 12 River Bend (18/12, etapa 2): eventos da Route 12 de Kanto nas posicoes do GBA (0777); o script de nivel
    da Route 12 de Kanto (Cameron e Snorlax) vazio e a Mystic Water no script da bola do Ice Heal das Seafoam (0778). A
    placa leste esta na zona da Route 5 (0728/0729)."""
    zona(hg, out, "017_R12", "0777-route12-eventos-gba.patch")
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_R12_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts = [diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n")]
    rel = "data/scr_seq/scr_seq_0141.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, era, item, nota in (("222", 20, 243, "Mystic Water (PalmRoute12 14,6); era o Ice Heal das Seafoam Islands"),):
        a_ = f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {era}\n"
        assert a_ in new, scr
        new = new.replace(a_, f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {item}   // Hollowtide: {nota}\n")
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0778-route12-scripts.patch"), "w").write("".join(parts))


def storm_trilha(hg, out):
    """Cap. 12 etapa 1 (17/12): a Storm Trail (0773): zonas 029_R28 e 087_T31 e os scripts de nivel dos dois headers
    vazios (a Route 28 zerava a VAR_UNK_4126 e o Mt. Silver mexia na FLAG_UNK_189 e no Cameron ao entrar)."""
    parts = []
    for z_ in ("029_R28", "087_T31"):
        zona(hg, out, z_, "0773.tmp"); parts.append(open(os.path.join(out, "0773.tmp")).read())
    os.remove(os.path.join(out, "0773.tmp"))
    # (17/12, etapa 2a) o header do T31 roda o script 006 do overlay 0949 a cada carga dos objetos (tipo 3, como o
    # D02R0103 do HGSS, que move objetos ao carregar): com a Cynthia vencida, ela fica de lado (Palm230_OnTransition)
    # (17/12, etapa 2b) e, como o Palm240_OnTransition/OnFrame do cume: o 012 ao carregar o mapa, antes dos objetos
    # (tipo 2, como o do Mt. Silver do HGSS): antes do epilogo liga a FLAG_HT_HIDE_SUMMIT_DOGE, depois desliga; o 006
    # tambem poe o Doge em (12,7) olhando para baixo depois do epilogo; a tabela de quadros (tipo 1) roda o 013 (o fim,
    # Palm240_Ending) com VAR_HT_EPILOGUE = 2, na volta do epilogo
    t31 = ("\t.byte 1\n\t.word scr_seq_T31_map_scripts_1-.-4\n\t.byte 2\n\t.hword 13, 0\n\t.byte 3\n\t.hword 7, 0\n"
           "\t.byte 0\n\nscr_seq_T31_map_scripts_1:\n\t.hword VAR_HT_EPILOGUE, 2, 14\n\t.hword 0\n\n")
    inc = '.include "data/scr_seq/include/hollowtide_flags.inc"\n\n'
    for suf, tab, extra in (("_R28_hdr.s", "", ""), ("_T31_hdr.s", t31, inc)):
        rel = next(f"data/scr_seq/{n}" for n in sorted(os.listdir(os.path.join(hg, "data/scr_seq"))) if n.endswith(suf))
        old = open(os.path.join(hg, rel)).read()
        k_ = old.index(".data\n")
        cab = old[:k_] + extra
        corpo = tab + "\t.balign 4\n" if tab.endswith("\n\n") else tab + "\t.byte 0\n\t.balign 4\n"
        parts.append(diff(rel, old, cab + ".data\n" + corpo))
    open(os.path.join(out, "0773-storm-trilha-eventos.patch"), "w").write("".join(parts))
    storm_interiores(hg, out)


def storm_interiores(hg, out):
    """Cap. 12 etapa 1b (17/12): os interiores da Storm Mountain (0774): zonas da cabana, da caverna e do epilogo, os
    scripts de nivel da caverna (escondia o Moltres depois da luta) e do epilogo (as cenas da Embedded Tower) vazios, os
    .equ dos scripts novos dos overlays 0949 (placa da crista) e 0106 (montanhista), os itens da caverna e o banco de
    textos do header da caverna."""
    parts = []
    for z_ in ("267_R26R0101", "416_D41R0105", "478_D52R0103"):
        zona(hg, out, z_, "0774.tmp"); parts.append(open(os.path.join(out, "0774.tmp")).read())
    os.remove(os.path.join(out, "0774.tmp"))
    # (17/12, etapa 2b) o header do epilogo ganha a tabela de quadros: com VAR_HT_EPILOGUE = 1 (vindo do cume) roda o
    # script 001 do overlay 0135, a cena do Kyogre (Palm241_OnFrame)
    epi = ("\t.byte 1\n\t.word scr_seq_D52R0103_map_scripts_1-.-4\n\t.byte 0\n\n"
           "scr_seq_D52R0103_map_scripts_1:\n\t.hword VAR_HT_EPILOGUE, 1, 2\n\t.hword 0\n\n\t.balign 4\n")
    for suf, corpo, extra in (("_D41R0105_hdr.s", "\t.byte 0\n\t.balign 4\n", ""),
                              ("_D52R0103_hdr.s", epi, '.include "data/scr_seq/include/hollowtide_flags.inc"\n\n')):
        rel = next(f"data/scr_seq/{n}" for n in sorted(os.listdir(os.path.join(hg, "data/scr_seq"))) if n.endswith(suf))
        old = open(os.path.join(hg, rel)).read()
        k_ = old.index(".data\n")
        parts.append(diff(rel, old, old[:k_] + extra + ".data\n" + corpo))
    # scripts novos: T31 003 (placa) e D41R0105 002 (montanhista), etapa 1b; (17/12, etapa 2a) T31 004-006 (Cynthia), 007 (Leon) e
    # R28 002-005 (cenas e falas do Steven e do Leon); (17/12, etapa 2b) T31 008-013 (Tavinho, Doge, cena, vento, header, fim)
    for mapa_, n0, n1 in (("T31", 3, 13), ("D41R0105", 2, 2), ("R28", 2, 5)):
        rel = f"data/scr_seq/include/event_{mapa_}.inc"
        old = open(os.path.join(hg, rel)).read()
        k_ = old.index(f".equ _EV_scr_seq_{mapa_}_{n0 - 1:03d}, {n0 - 1}\n") + len(f".equ _EV_scr_seq_{mapa_}_{n0 - 1:03d}, {n0 - 1}\n")
        parts.append(diff(rel, old, old[:k_] + "".join(f".equ _EV_scr_seq_{mapa_}_{n_:03d}, {n_}\n" for n_ in range(n0, n1 + 1)) + old[k_:]))
    rel = "data/scr_seq/scr_seq_0141.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, era, item, nota in (("233", 320, 769, "Salamencite (PalmStormHollow 19,3); era o Pure Incense do Mt. Silver"),
                                 ("234", 109, 683, "Garchompite (PalmStormHollow 4,17); era a Dawn Stone do Mt. Silver")):
        a_ = f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {era}\n"
        assert a_ in new, scr
        new = new.replace(a_, f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {item}   // Hollowtide: {nota}\n")
    parts.append(diff(rel, old, new))
    rel = "armips/asm/hollowtide_cabecalhos.s"
    old = open(os.path.join(hg, rel)).read()
    a_ = "MAP_R16R0301 equ 422\n"
    b_ = ("\n// Storm Mountain (17/12, Cap. 12 etapa 1b): a caverna do Steven usa o header MAP_D41R0105 (a caverna do Moltres\n"
          "// no Mt. Silver). O banco de textos dele era o 3 (as falas de golpes das batalhas, compartilhado): passa a ser o\n"
          "// 636, o do MAP_T31 (crista e cume), onde fica a fala do montanhista (texts.json)\n"
          ".org MAP_HEADERS + MAP_D41R0105 * MAP_HEADER_SIZE + 10\n.halfword 636\n")
    assert a_ in old and "\n.close" in old
    # (17/12, etapa 2b) o clima da Storm Mountain: chuva com trovoes (GBA WEATHER_RAIN_THUNDERSTORM nos tres mapas) nos
    # headers da trilha (MAP_R28) e da crista/cume (MAP_T31): byte +20 do header = 4 (trovoada do HGSS; o 2 e a chuva
    # da Route 33). O sol depois do epilogo (Palm24x_Sunny) nao tem comando de script no HGSS: fica pendente
    b_ += ("\n// Storm Mountain (17/12, Cap. 12 etapa 2b): chuva com trovoes na trilha (MAP_R28) e na crista e no cume\n"
           "// (MAP_T31), como no GBA (WEATHER_RAIN_THUNDERSTORM): +20 = clima do header, 4 = trovoada\n"
           ".org MAP_HEADERS + MAP_R28 * MAP_HEADER_SIZE + 20\n.byte 4\n"
           ".org MAP_HEADERS + MAP_T31 * MAP_HEADER_SIZE + 20\n.byte 4\n")
    new = old.replace(a_, a_ + "MAP_D41R0105 equ 462\nMAP_R28 equ 32\nMAP_T31 equ 90\n")
    k_ = new.rindex("\n.close")
    new = new[:k_] + "\n" + b_.rstrip("\n") + "\n" + new[k_:]
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0774-storm-interiores.patch"), "w").write("".join(parts))


def main(hg, out):
    global HG
    HG = hg
    zona(hg, out, "057_T20", "0700-dawnmere-eventos-gba.patch")
    zona(hg, out, "030_R29", "0702-route1-eventos-gba.patch")
    zona(hg, out, "064_T21", "0703-harvestvale-eventos-gba.patch")
    zona(hg, out, "065_T21FS0101", "0705-harvestvale-loja-especial.patch")
    zona(hg, out, "031_R30", "0706-route2-r30-eventos-gba.patch")
    # (20/12) com as saidas das casas de Breezeport: o id de cada uma tem de ser o do warp da zona 077 que entra nela
    t26 = json.load(open(os.path.join(hg, "data/eventdata/zone_event/074_T26.json")))
    ids = {wp["dest_header_id"]: i for i, wp in enumerate(t26["warp_events"])}
    parts = []
    for z_ in ("074_T26", "214_T26R0301", "215_T26R0501", "216_T26R0601"):
        if z_ != "074_T26":
            assert ZONAS[z_]["destinos"][0] == ("MAP_T26", ids["MAP_" + z_.split("_", 1)[1]]), z_
        zona(hg, out, z_, "0710.tmp"); parts.append(open(os.path.join(out, "0710.tmp")).read())
    os.remove(os.path.join(out, "0710.tmp"))
    open(os.path.join(out, "0710-breezeport-eventos-gba.patch"), "w").write("".join(parts))
    # Breezeport: placa sul e porta trancada da Route 2 (zona de Breezeport); a saida para a Route 3 e a borda oeste
    # (passo de volta para leste) e, depois da Jay, a ponte provisoria para a Route 39 (a Route 3 do prototipo)
    rel = "data/scr_seq/scr_seq_0911_T26.s"
    old = open(os.path.join(hg, rel)).read()
    a = "scr_seq_T26_002:\nscr_seq_T26_003:\nscr_seq_T26_012:\n"
    assert a in old
    new = old.replace(a, "scr_seq_T26_012:\n")
    sign = lambda lab, msg, nota: (f"// {nota}\n{lab}:\n\tplay_se SEQ_SE_DP_SELECT\n\tlockall\n\tnpc_msg {msg}\n"
                                   "\twait_button\n\tclosemsg\n\treleaseall\n\tend\n\n")
    new = new.replace("// gatilhos de quadro e carga do HGSS (rival, Jasmine): nada\n",
                      sign("scr_seq_T26_002", 20, "placa sul da Route 2 (a linha de blocos 5 e de Breezeport)") +
                      sign("scr_seq_T26_003", 21, "porta trancada da Route 2 (Palm280_DoorLocked)") +
                      "// gatilhos de quadro e carga do HGSS (rival, Jasmine): nada\n", 1)
    new = new.replace("// saida norte (Route 3): fechada ate vencer a Jay",
                      "// saida para a Route 3: a borda oeste, como no GBA (Palm090_ToRoute03); fechada ate vencer a Jay")
    a = new.index("scr_seq_T26_023:"); b = new.index("_HT_NorthOpen:", a)
    new = new[:a] + new[a:b].replace("_HT_StepDown", "_HT_StepRight") + new[b:]
    # depois da Jay, a trava so libera a passagem (a variavel muda e o gatilho nao dispara mais): a Route 3 original
    # esta no desenho, a oeste, e se chega a pe (ate 25/11 havia aqui uma ponte provisoria para a Route 39)
    new = new.replace("_HT_NorthOpen:\n\tsetvar VAR_UNK_4078, 2\n\treleaseall\n\tend\n",
                      "_HT_NorthOpen:\n\tsetvar VAR_UNK_4078, 2   // a Route 3 fica a oeste, a pe\n\treleaseall\n\tend\n")
    new = new.rstrip("\n") + "\n_HT_StepRight:\n\tstep MOVEMENT_STEP_RIGHT, 1\n\tstep_end\n\t.balign 4\n"
    assert new.count("_HT_StepRight") == 2 and "a Route 3 fica a oeste" in new
    open(os.path.join(out, "0711-breezeport-scripts.patch"), "w").write(diff(rel, old, new))
    # Route 3: eventos nas posicoes do GBA (zona da Route 39)
    zona(hg, out, "040_R39", "0714-route3-eventos-gba.patch")
    # placas da Route 3: as da Route 39 eram placa de direcao e dicas de treinador; viram placas simples com as falas
    # do GBA (texts.json, banco 396)
    rel = "data/scr_seq/scr_seq_0249_R39.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, msg, nota in (("003", 0, "Palm100_SignPlateau"), ("004", 1, "Palm100_SignBeach"),
                           ("005", 2, "porta trancada da casa da praia (Palm280_DoorLocked)")):
        a = new.index(f"scr_seq_R39_{scr}:\n"); b = new.index("\tend\n", a) + len("\tend\n")
        new = new[:a] + (f"scr_seq_R39_{scr}:   // Route 3: {nota}\n\tplay_se SEQ_SE_DP_SELECT\n\tlockall\n"
                         f"\tnpc_msg {msg}\n\twait_button\n\tclosemsg\n\treleaseall\n\tend\n") + new[b:]
    assert new != old
    open(os.path.join(out, "0715-route3-placas.patch"), "w").write(diff(rel, old, new))
    # itens da Route 3 (GBA): Big Pearl, Great Ball e Revive, nos scripts de item da Route 39 (TM60) e da Route 38
    # (fora de Lunia)
    rel = "data/scr_seq/scr_seq_0141.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, era, item, nota in (("084", 387, 89, "Big Pearl (PalmRoute03 3,74); era TM60"),
                                 ("082", 24, 3, "Great Ball (PalmRoute03 18,29); era Max Potion da Route 38"),
                                 ("083", 255, 28, "Revive (PalmRoute03 8,9); era Lax Incense da Route 38")):
        a = f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {era}\n"
        assert a in new, scr
        new = new.replace(a, f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {item}   // Hollowtide: {nota}\n")
    open(os.path.join(out, "0716-route3-itens.patch"), "w").write(diff(rel, old, new))
    # Ferralia: os eventos de Goldenrod nas posicoes do GBA e scripts simples com as falas do GBA (banco 581)
    zona(hg, out, "073_T25", "0717-ferralia-eventos-gba.patch")
    rel = "data/scr_seq/scr_seq_0885_T25.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    npc = lambda n, k, nota: (f"scr_seq_T25_{n}:   // Ferralia: {nota}\n\tsimple_npc_msg {k}\n\tend\n")
    placa = lambda n, k, nota: (f"scr_seq_T25_{n}:   // Ferralia: {nota}\n\tplay_se SEQ_SE_DP_SELECT\n\tlockall\n"
                                f"\tnpc_msg {k}\n\twait_button\n\tclosemsg\n\treleaseall\n\tend\n")
    trocas = [("000", npc, 0, "Palm101_Greeter"), ("001", npc, 1, "Palm101_YardWorker"),
              ("003", npc, 3, "Palm101_FountainKid"), ("005", npc, 5, "Palm101_Resident"),
              ("006", npc, 6, "Palm101_HQGuard"), ("007", npc, 7, "Palm101_ParkLady"),
              ("019", placa, 8, "Palm101_CitySign"), ("020", placa, 9, "Palm101_GymSign"), ("021", placa, 10, "Palm101_HQSign"),
              ("022", placa, 11, "Palm101_YardSign"),
              ("024", placa, 13, "porta trancada (Palm280_DoorLocked)"), ("025", placa, 15, "placa do plato da Route 3"),
              ("027", placa, 50, "placa da estacao")]        # 24/12: Ferralia nova (texto proprio, no estilo da de Voltara)
    for n, f, k, nota in trocas:
        a = new.index(f"scr_seq_T25_{n}:\n")
        b = new.index("\n\n", a) + 1                      # o script vai ate a primeira linha em branco
        corpo = new[a:b]
        assert "\tend\n" in corpo or "goto" in corpo or "simple_npc_msg" in corpo, n
        new = new[:a] + f(n, k, nota) + new[b:]
    corpos = {
        # Vessel no patio (Palm102_VesselYard): sem vencer os dois recrutas, pede ajuda; depois agradece, os tres somem
        # e o ginasio abre (FLAG_HT_FERRALIA_CARGO_DONE)
        "008": ("scr_seq_T25_008:   // Ferralia: Vessel no patio de cargas (Palm102_VesselYard)\n\tplay_se SEQ_SE_DP_SELECT\n"
                "\tlockall\n\tfaceplayer\n\tgoto_if_defeated 448, _HT_VesselG2\n\tgoto _HT_VesselAsk\n_HT_VesselG2:\n"
                "\tgoto_if_defeated 447, _HT_VesselThanks\n_HT_VesselAsk:\n\tnpc_msg 16\n\twait_button\n\tclosemsg\n"
                "\treleaseall\n\tend\n_HT_VesselThanks:\n\tnpc_msg 17\n\twait_button\n\tclosemsg\n"
                "\tsetflag FLAG_HT_FERRALIA_CARGO_DONE\n\thide_person obj_T25_rocketm_6\n\thide_person obj_T25_rocketm_11\n"
                "\thide_person obj_T25_rocketm_8\n\treleaseall\n\tend\n"),
        # placa leste (Palm101_Route4Sign), 23/12 (diretor ficou 5 min procurando a saida): com a insignia do Vessel
        # (BADGE_PLAIN) diz so "East Line - Route 4" (msg 48); sem ela, a fala do GBA (estrada fechada)
        "023": ("scr_seq_T25_023:   // Ferralia: placa leste (Palm101_Route4Sign)\n\tplay_se SEQ_SE_DP_SELECT\n\tlockall\n"
                "\tcheck_badge BADGE_PLAIN, VAR_SPECIAL_RESULT\n\tcompare VAR_SPECIAL_RESULT, 1\n"
                "\tgoto_if_eq _HT_Route4SignOpen\n\tnpc_msg 12\n\tgoto _HT_Route4SignEnd\n_HT_Route4SignOpen:\n"
                "\tnpc_msg 48\n_HT_Route4SignEnd:\n\twait_button\n\tclosemsg\n\treleaseall\n\tend\n"),
        # passageiro (Palm101_Commuter), 23/12 (diretor: "pode"): com a insignia do Vessel a linha leste abriu (msg 49)
        "004": ("scr_seq_T25_004:   // Ferralia: passageiro (Palm101_Commuter)\n\tplay_se SEQ_SE_DP_SELECT\n\tlockall\n"
                "\tfaceplayer\n\tcheck_badge BADGE_PLAIN, VAR_SPECIAL_RESULT\n\tcompare VAR_SPECIAL_RESULT, 1\n"
                "\tgoto_if_eq _HT_CommuterOpen\n\tnpc_msg 4\n\tgoto _HT_CommuterEnd\n_HT_CommuterOpen:\n"
                "\tnpc_msg 49\n_HT_CommuterEnd:\n\twait_button\n\tclosemsg\n\treleaseall\n\tend\n"),
        # fa do ginasio (Palm101_GymFan): a fala muda depois do patio
        "002": ("scr_seq_T25_002:   // Ferralia: fa do ginasio (Palm101_GymFan)\n\tplay_se SEQ_SE_DP_SELECT\n\tlockall\n"
                "\tfaceplayer\n\tgoto_if_set FLAG_HT_FERRALIA_CARGO_DONE, _HT_GymFanOpen\n\tnpc_msg 2\n\twait_button\n"
                "\tclosemsg\n\treleaseall\n\tend\n_HT_GymFanOpen:\n\tnpc_msg 18\n\twait_button\n\tclosemsg\n"
                "\treleaseall\n\tend\n"),
        # porta do ginasio: fechada (fala e um passo para baixo) ate o patio de cargas
        "026": ("scr_seq_T25_026:   // Ferralia: porta do ginasio, fechada ate o patio de cargas\n"
                "\tgoto_if_set FLAG_HT_FERRALIA_CARGO_DONE, _HT_GymOpen\n\tlockall\n\tnpc_msg 19\n\twait_button\n"
                "\tclosemsg\n\tapply_movement obj_player, _HT_StepDown\n\twait_movement\n\treleaseall\n_HT_GymOpen:\n"
                "\tend\n"),
    }
    for n, corpo in corpos.items():
        a = new.index(f"scr_seq_T25_{n}:\n"); b = new.index("\n\n", a) + 1
        new = new[:a] + corpo + new[b:]
    # 29/12 (Auditorio de Aco): entrar em Ferralia, por porta, Voar ou Centro, volta o ginasio para a faixa VERSE
    a = "scr_seq_T25_018:\n"
    assert new.count(a) == 1
    new = new.replace(a, a + "\tclearflag FLAG_HT_AUDITORIUM_CHORUS   // Ferralia: o ginasio volta para a faixa VERSE\n"
                      "\tclearflag FLAG_HT_AUDITORIUM_SOLO\n")
    if "hollowtide_flags.inc" not in new:
        a = new.index('.include "data/scr_seq/include/event_T25.inc"\n') + len('.include "data/scr_seq/include/event_T25.inc"\n')
        new = new[:a] + '.include "data/scr_seq/include/hollowtide_flags.inc"\n' + new[a:]
    # portao leste (Palm103_EastGate): a Route 4 ainda nao existe; fala do GBA e um passo para oeste
    a = new.index("scr_seq_T25_017:\n"); b = new.index("\n\n", a) + 1
    new = new[:a] + ("scr_seq_T25_017:   // Ferralia: portao leste (Palm103_EastGate); a Route 4 ainda nao existe\n"
                     "\tlockall\n\tnpc_msg 14\n\twait_button\n\tclosemsg\n\tapply_movement obj_player, _HT_StepLeft\n"
                     "\twait_movement\n\treleaseall\n\tend\n") + new[b:]
    new = new.rstrip("\n") + ("\n_HT_StepLeft:\n\tstep MOVEMENT_STEP_LEFT, 1\n\tstep_end\n\t.balign 4\n"
                               "_HT_StepDown:\n\tstep MOVEMENT_STEP_DOWN, 1\n\tstep_end\n\t.balign 4\n")
    open(os.path.join(out, "0718-ferralia-scripts.patch"), "w").write(diff(rel, old, new))
    zona(hg, out, "133_T25GYM0101", "0719-ferralia-ginasio-eventos.patch")
    # Route 4: eventos da Route 34 nas posicoes do GBA, scripts simples com as falas do GBA (banco 384) e os itens
    zona(hg, out, "035_R34", "0721-route4-eventos-gba.patch")
    rel = "data/scr_seq/scr_seq_0237_R34.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for n, msg, nota, f in (("006", 18, "comerciante (Palm110_Trader)", "npc"), ("009", 33, "Palm110_SignWest", "placa"),
                            ("010", 34, "Palm110_SignEast", "placa"),
                            ("011", 35, "porta trancada do galpao (Palm280_DoorLocked)", "placa")):
        a_ = new.index(f"scr_seq_R34_{n}:\n")
        b_ = new.find("\n\n", a_) + 1 or new.index("\tend\n", a_) + len("\tend\n")   # o ultimo nao tem linha em branco
        corpo = (f"scr_seq_R34_{n}:   // Route 4: {nota}\n\tsimple_npc_msg {msg}\n\tend\n" if f == "npc" else
                 f"scr_seq_R34_{n}:   // Route 4: {nota}\n\tplay_se SEQ_SE_DP_SELECT\n\tlockall\n\tnpc_msg {msg}\n"
                 "\twait_button\n\tclosemsg\n\treleaseall\n\tend\n")
        new = new[:a_] + corpo + new[b_:]
    assert new != old
    parts = [diff(rel, old, new)]
    rel = "data/scr_seq/scr_seq_0141.s"          # itens (hunks fora dos da Route 3, 0716)
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, era, item, nota in (("047", 92, 26, "Super Potion (PalmRoute04 19,12); era Nugget da Route 34"),
                                 ("048", 390, 155, "Oran Berry (PalmRoute04 17,22); era TM63 da Route 34"),
                                 ("062", 22, 155, "Oran Berry (PalmRoute04 17,23); era Parlyz Heal da Route 35")):
        a_ = f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {era}\n"
        assert a_ in new, scr
        new = new.replace(a_, f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {item}   // Hollowtide: {nota}\n")
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0722-route4-scripts.patch"), "w").write("".join(parts))
    zona(hg, out, "094_R31R0101", "0723-portao-ferralia-route4.patch")
    guarda_route4(hg, out)
    zona(hg, out, "098_R35R0101", "0781-portao-ferralia-route3.patch")
    # Tradepost: eventos de Vermilion nas posicoes do GBA; os scripts 014-017 no include; a Great Ball; as saidas da
    # estacao e da casa do relembrador
    zona(hg, out, "051_T06", "0724-tradepost-eventos-gba.patch")
    rel = "data/scr_seq/include/event_T06.inc"
    old = open(os.path.join(hg, rel)).read()
    k_ = old.index("\n.endif")
    novos = "".join(f".equ _EV_scr_seq_T06_{n:03d}, {n}\n" for n in range(14, 18) if f"_EV_scr_seq_T06_{n:03d}," not in old)
    parts = [diff(rel, old, old[:k_] + "\n" + novos.rstrip("\n") + old[k_:])]
    rel = "data/scr_seq/scr_seq_0141.s"
    old = open(os.path.join(hg, rel)).read()
    a_ = "scr_seq_0141_187:\n\tsetvar VAR_SPECIAL_x8008, "
    i_ = old.index(a_) + len(a_); j_ = old.index("\n", i_)
    new = old[:i_] + "3   // Hollowtide: Great Ball (PalmTradepost 37,24); era o Luck Incense de Vermilion" + old[j_:]
    parts.append(diff(rel, old, new))
    # script de carga de Vermilion: rodava o script 10 ao entrar no mapa (e o 14 com uma variavel do HGSS), que no
    # script novo sao NPCs (o jogo travava ao chegar por warp); Tradepost nao tem script de carga
    rel = "data/scr_seq/scr_seq_0549_T06_hdr.s"
    old = open(os.path.join(hg, rel)).read()
    new = old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n"
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0725-tradepost-scripts.patch"), "w").write("".join(parts))
    # Route 5: eventos da Route 6 nas posicoes do GBA; as duas placas (banco 334) e os itens
    zona(hg, out, "011_R06", "0728-route5-eventos-gba.patch")
    # (01/12: o script da Route 6 virou overlay, scr_seq_0184_R06.s, com a faixa sul de Pillarton; os 002-004 entram
    # no include) (18/12: e o 005, a placa leste da Route 12)
    rel = "data/scr_seq/include/event_R06.inc"
    old = open(os.path.join(hg, rel)).read()
    k_ = old.index("\n.endif")
    novos = "".join(f".equ _EV_scr_seq_R06_{n:03d}, {n}\n" for n in range(2, 6) if f"_EV_scr_seq_R06_{n:03d}," not in old)
    parts = [diff(rel, old, old[:k_] + "\n" + novos.rstrip("\n") + old[k_:])]
    rel = "data/scr_seq/scr_seq_0141.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, item, nota in (("191", 26, "Super Potion (PalmRoute05 13,32); era o TM62 da Route 6"),
                            ("211", 237, "Soft Sand (PalmRoute05 37,22); era o TM86 da Route 11"),
                            ("061", 38, "Ether (PalmRoute05 6,11); era o TM66 da Route 35")):
        a_ = f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, "
        i_ = new.index(a_) + len(a_); j_ = new.index("\n", i_)
        new = new[:i_] + f"{item}   // Hollowtide: {nota}" + new[j_:]
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0729-route5-scripts.patch"), "w").write("".join(parts))
    # Pillarton: eventos da Route 11 nas posicoes do GBA; os scripts 004-013 do overlay no include; sem script de carga
    # (o da Route 11 rodava o script 2, que no overlay e um NPC); as saidas dos interiores
    zona(hg, out, "016_R11", "0730-pillarton-eventos-gba.patch")
    rel = "data/scr_seq/include/event_R11.inc"
    old = open(os.path.join(hg, rel)).read()
    k_ = old.index("\n.endif")
    novos = "".join(f".equ _EV_scr_seq_R11_{n:03d}, {n}\n" for n in range(4, 15) if f"_EV_scr_seq_R11_{n:03d}," not in old)
    parts = [diff(rel, old, old[:k_] + "\n" + novos.rstrip("\n") + old[k_:])]
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_R11_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts.append(diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n"))
    open(os.path.join(out, "0731-pillarton-scripts.patch"), "w").write("".join(parts))
    parts = []
    for z_ in ("363_T11PC0101", "365_T11FS0101", "322_T06GYM0101", "320_T06R0401"):
        zona(hg, out, z_, "0732.tmp"); parts.append(open(os.path.join(out, "0732.tmp")).read())
    os.remove(os.path.join(out, "0732.tmp"))
    open(os.path.join(out, "0732-pillarton-interiores-portas.patch"), "w").write("".join(parts))
    # Route 6: eventos da Route 25 nas posicoes do GBA; sem script de nivel; os itens (0141)
    zona(hg, out, "026_R25", "0733-route6-eventos-gba.patch")
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_R25_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts = [diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n")]
    rel = "data/scr_seq/scr_seq_0141.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, item, nota in (("204", 248, "Twisted Spoon (PalmRoute06 22,7); era o Protein da Route 25"),
                            ("203", 51, "PP Up (PalmRoute06 50,4); era a Max Potion da Route 9"),
                            ("202", 28, "Revive (PalmRoute06 6,31); era a Light Clay da Route 9")):
        a_ = f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, "
        i_ = new.index(a_) + len(a_); j_ = new.index("\n", i_)
        new = new[:i_] + f"{item}   // Hollowtide: {nota}" + new[j_:]
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0734-route6-scripts.patch"), "w").write("".join(parts))
    # Serenia: eventos de Cerulean nas posicoes do GBA; os scripts 014-015 do overlay no include; sem script de nivel
    zona(hg, out, "049_T04", "0735-serenia-eventos-gba.patch")
    rel = "data/scr_seq/include/event_T04.inc"
    old = open(os.path.join(hg, rel)).read()
    k_ = old.index("\n.endif")
    novos = "".join(f".equ _EV_scr_seq_T04_{n:03d}, {n}\n" for n in range(14, 17) if f"_EV_scr_seq_T04_{n:03d}," not in old)
    parts = [diff(rel, old, old[:k_] + "\n" + novos.rstrip("\n") + old[k_:])]
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_T04_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts.append(diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n"))
    open(os.path.join(out, "0736-serenia-scripts.patch"), "w").write("".join(parts))
    # ginasio de Serenia: a zona e o script de nivel vazio (o do ginasio de Cerulean rodava o script 5 e outros)
    zona(hg, out, "382_T04GYM0101", "0737-serenia-ginasio.tmp")
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_T04GYM0101_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts = [open(os.path.join(out, "0737-serenia-ginasio.tmp")).read(),
             diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n")]
    os.remove(os.path.join(out, "0737-serenia-ginasio.tmp"))
    open(os.path.join(out, "0737-serenia-ginasio.patch"), "w").write("".join(parts))
    parts = []                                   # interiores de Serenia (etapa 3)
    for z_ in ("383_T04PC0101", "381_T04FS0101", "384_T04R0101", "385_T04R0201", "386_T04R0301"):
        zona(hg, out, z_, "0738.tmp"); parts.append(open(os.path.join(out, "0738.tmp")).read())
    os.remove(os.path.join(out, "0738.tmp"))
    open(os.path.join(out, "0738-serenia-interiores.patch"), "w").write("".join(parts))
    # Route 7: eventos da Route 9 nas posicoes do GBA; os scripts 001-002 do overlay no include; os itens (0141)
    zona(hg, out, "014_R09", "0739-route7-eventos-gba.patch")
    rel = "data/scr_seq/include/event_R09.inc"
    old = open(os.path.join(hg, rel)).read()
    k_ = old.index("\n.endif")
    novos = "".join(f".equ _EV_scr_seq_R09_{n:03d}, {n}\n" for n in range(1, 6) if f"_EV_scr_seq_R09_{n:03d}," not in old)
    parts = [diff(rel, old, old[:k_] + "\n" + novos.rstrip("\n") + old[k_:])]
    rel = "data/scr_seq/scr_seq_0141.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, item, nota in (("200", 81, "Moon Stone (PalmRoute07 29,11); era a TM91 da Route 9"),
                            ("201", 644, "Pixie Plate (PalmRoute07 32,30); era o Full Restore da Route 9"),
                            ("220", 243, "Mystic Water (PalmRoute07 4,47); era o HP Up da Route 4")):
        a_ = f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, "
        i_ = new.index(a_) + len(a_); j_ = new.index("\n", i_)
        new = new[:i_] + f"{item}   // Hollowtide: {nota}" + new[j_:]
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0740-route7-scripts.patch"), "w").write("".join(parts))
    # Horizon (etapa 1): eventos de Celadon nas posicoes do GBA; os interiores so com as saidas; o script de nivel de
    # Celadon sai (os scripts 003-004 da Route 9, a faixa de Horizon nas celulas dela, entram no include pelo 0740)
    parts = []
    for z_ in ("052_T07", "431_T08FS0101", "436_T08R0601", "434_T08R0401"):
        zona(hg, out, z_, "0741.tmp"); parts.append(open(os.path.join(out, "0741.tmp")).read())
    os.remove(os.path.join(out, "0741.tmp"))
    open(os.path.join(out, "0741-horizon-eventos-gba.patch"), "w").write("".join(parts))
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_T07_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts = [diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n")]
    open(os.path.join(out, "0742-horizon-scripts.patch"), "w").write("".join(parts))
    # Horizon etapa 2: a estacao do lago no Rocket Hideout B1F; o script de nivel dele (alarme) sai
    zona(hg, out, "233_D35R0102", "0743.tmp")
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_D35R0102_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts = [open(os.path.join(out, "0743.tmp")).read(),
             diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n")]
    os.remove(os.path.join(out, "0743.tmp"))
    open(os.path.join(out, "0743-horizon-estacao.patch"), "w").write("".join(parts))
    zona(hg, out, "426_T03GYM0101", "0744.tmp")             # ginasio da Chelsia no de Pewter; script de nivel vazio
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_T03GYM0101_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts = [open(os.path.join(out, "0744.tmp")).read(),
             diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n")]
    os.remove(os.path.join(out, "0744.tmp"))
    open(os.path.join(out, "0744-horizon-ginasio.patch"), "w").write("".join(parts))
    # Horizon etapa 3: o Star Pavilion e os NPCs do GBA nos interiores (zonas novas; as do Mart e das casas 3 e 4
    # continuam no 0741); os scripts novos dos overlays no include
    parts = []
    for z_ in ("333_T07R0201", "350_T07PC0101", "339_T07R0501"):
        zona(hg, out, z_, "0745.tmp"); parts.append(open(os.path.join(out, "0745.tmp")).read())
    os.remove(os.path.join(out, "0745.tmp"))
    for mapa_, novos_n in (("T07R0201", range(6, 16)), ("T08FS0101", range(4, 5))):
        rel = f"data/scr_seq/include/event_{mapa_}.inc"
        old = open(os.path.join(hg, rel)).read()
        k_ = old.index("\n.endif")
        novos = "".join(f".equ _EV_scr_seq_{mapa_}_{n:03d}, {n}\n" for n in novos_n if f"_EV_scr_seq_{mapa_}_{n:03d}," not in old)
        parts.append(diff(rel, old, old[:k_] + "\n" + novos.rstrip("\n") + old[k_:]))
    open(os.path.join(out, "0745-horizon-pavilhao-interiores.patch"), "w").write("".join(parts))
    # Route 13: eventos da Route 24 nas posicoes do GBA; o script de nivel da Route 24 (gatilho do Rocket) sai; os itens
    # nos scripts de bola da Route 44 (0141)
    zona(hg, out, "025_R24", "0746-route13-eventos-gba.patch")
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_R24_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts = [diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n")]
    rel = "data/scr_seq/scr_seq_0141.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, era, item, nota in (("146", 77, 247, "Spell Tag (PalmRoute13 19,14); era o Max Repel da Route 44"),
                                 ("147", 29, 108, "Dusk Stone (PalmRoute13 36,15); era o Max Revive da Route 44"),
                                 ("148", 2, 87, "Big Mushroom (PalmRoute13 7,23); era a Ultra Ball da Route 44")):
        a_ = f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {era}\n"
        assert a_ in new, scr
        new = new.replace(a_, f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {item}   // Hollowtide: {nota}\n")
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0747-route13-scripts.patch"), "w").write("".join(parts))
    # Route 8: eventos da Route 7 de Kanto nas posicoes do GBA; os scripts 002-003 do overlay no include; os itens (0141)
    zona(hg, out, "012_R07", "0748-route8-eventos-gba.patch")
    rel = "data/scr_seq/include/event_R07.inc"
    old = open(os.path.join(hg, rel)).read()
    k_ = old.index("\n.endif")
    novos = "".join(f".equ _EV_scr_seq_R07_{n:03d}, {n}\n" for n in range(2, 6) if f"_EV_scr_seq_R07_{n:03d}," not in old)
    parts = [diff(rel, old, old[:k_] + "\n" + novos.rstrip("\n") + old[k_:])]
    rel = "data/scr_seq/scr_seq_0141.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, era, item, nota in (("205", 219, 849, "Ice Stone (PalmRoute08 14,9); era a Mental Herb da Route 7 de Kanto"),
                                 ("160", 40, 246, "Never-Melt Ice (PalmRoute08 3,20); era o Elixir da Route 45"),
                                 ("161", 24, 25, "Hyper Potion (PalmRoute08 29,15); era a Max Potion da Route 45")):
        a_ = f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {era}\n"
        assert a_ in new, scr
        new = new.replace(a_, f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {item}   // Hollowtide: {nota}\n")
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0749-route8-scripts.patch"), "w").write("".join(parts))
    # Passway Village (etapa 1): eventos da zona MAP_R16R0301 nas posicoes do GBA e as saidas dos interiores de Lavender
    # (0751); os scripts 001-008 do overlay no include e o script de nivel da Route 16 vazio (0752). O cabecalho (banco
    # de textos e musica) e o 0750, feito a mao (armips)
    parts = []
    zona(hg, out, "377_R16R0301", "0751-passway-eventos-gba.patch")
    zona(hg, out, "138_R43R0101", "0782-portao-passway-storm.patch")
    rel = "data/scr_seq/include/event_R16R0301.inc"
    old = open(os.path.join(hg, rel)).read()
    k_ = old.index("\n.endif")
    novos = "".join(f".equ _EV_scr_seq_R16R0301_{n:03d}, {n}\n" for n in range(1, 9))
    parts = [diff(rel, old, old[:k_] + "\n" + novos.rstrip("\n") + old[k_:])]
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_R16R0301_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts.append(diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n"))
    open(os.path.join(out, "0752-passway-scripts.patch"), "w").write("".join(parts))
    # Passway etapa 2: os interiores (saidas e NPCs do GBA); os scripts novos dos overlays no include
    parts = []
    for z_ in ("389_T05PC0101", "388_T05FS0101", "390_T05R0201", "391_T05R0301", "430_T03R0601"):
        zona(hg, out, z_, "0754.tmp"); parts.append(open(os.path.join(out, "0754.tmp")).read())
    os.remove(os.path.join(out, "0754.tmp"))
    for mapa_, novos_n in (("T05R0301", range(1, 2)), ("T03R0601", range(1, 3))):
        rel = f"data/scr_seq/include/event_{mapa_}.inc"
        old = open(os.path.join(hg, rel)).read()
        k_ = old.index("\n.endif")
        novos = "".join(f".equ _EV_scr_seq_{mapa_}_{n:03d}, {n}\n" for n in novos_n if f"_EV_scr_seq_{mapa_}_{n:03d}," not in old)
        parts.append(diff(rel, old, old[:k_] + "\n" + novos.rstrip("\n") + old[k_:]))
    # o alpinista do Centro (Palm182_PcExpert), 23/12 (diretor: "pode"): com a trilha do cume aberta (FLAG_HT_POSTGAME_DATA,
    # a mesma da escada do guardiao no overlay 0208) a fala muda (msg 3 do banco 477)
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_T05PC0101.s"))
    old = open(os.path.join(hg, rel)).read()
    inc = '.include "data/scr_seq/include/event_T05PC0101.inc"\n'
    a_ = "scr_seq_T05PC0101_003:\n\tsimple_npc_msg 2\n\tend\n"
    assert inc in old and a_ in old
    new = old.replace(inc, inc + '.include "data/scr_seq/include/hollowtide_flags.inc"\n')
    new = new.replace(a_, "scr_seq_T05PC0101_003:\n\tgoto_if_set FLAG_HT_POSTGAME_DATA, _HT_TrailOpen\n\tsimple_npc_msg 2\n\tend\n\n"
                          "_HT_TrailOpen:\n\tsimple_npc_msg 3\n\tend\n")
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0754-passway-interiores.patch"), "w").write("".join(parts))
    # Route 9: eventos da Route 10 de Kanto nas posicoes do GBA e a casa de portao com a Passway (0755); o script de
    # nivel da Route 10 vazio e os itens (0141) (0756). Os scripts 000-006 do overlay ja tem .equ no include
    parts = []
    for z_ in ("015_R10", "445_R07R0101"):
        zona(hg, out, z_, "0755.tmp"); parts.append(open(os.path.join(out, "0755.tmp")).read())
    os.remove(os.path.join(out, "0755.tmp"))
    open(os.path.join(out, "0755-route9-eventos-gba.patch"), "w").write("".join(parts))
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_R10_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts = [diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n")]
    rel = "data/scr_seq/scr_seq_0141.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, era, item, nota in (("066", 25, 242, "Magnet (PalmRoute09 5,22); era a Hyper Potion da Route 36"),
                                 ("164", 28, 83, "Thunder Stone (PalmRoute09 33,16); era o Revive da Route 45"),
                                 ("165", 59, 881, "Electric Seed (PalmRoute09 36,26); era o X Speed da Route 46")):
        a_ = f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {era}\n"
        assert a_ in new, scr
        new = new.replace(a_, f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {item}   // Hollowtide: {nota}\n")
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0756-route9-scripts.patch"), "w").write("".join(parts))
    # Voltara etapa 1: eventos de Saffron nas posicoes do GBA e as saidas dos interiores (0757); o script de nivel de
    # Saffron vazio (0758). Os scripts 000-016 do overlay 0827 ja tem .equ no include
    parts = []
    for z_ in ("056_T11", "453_T02PC0101", "452_T02FS0101", "356_T11R0501", "361_T11R0801"):
        zona(hg, out, z_, "0757.tmp"); parts.append(open(os.path.join(out, "0757.tmp")).read())
    os.remove(os.path.join(out, "0757.tmp"))
    rel = "data/scr_seq/include/event_T11R0801.inc"        # (29/12) o aviso da escada da casa 2
    old = open(os.path.join(hg, rel)).read()
    k_ = old.index("\n.endif")
    parts.append(diff(rel, old, old[:k_] + "\n.equ _EV_scr_seq_T11R0801_003, 3" + old[k_:]))
    open(os.path.join(out, "0757-voltara-eventos-gba.patch"), "w").write("".join(parts))
    # Route 10 (03/12): eventos da Route 19 de Kanto nas posicoes do GBA (0762) e os itens trocados no scr_seq_0141 (0763)
    zona(hg, out, "088_W19", "0762-route10-eventos-gba.patch")
    rel = "data/scr_seq/scr_seq_0141.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, era, item, nota in (("229", 382, 227, "Deep Sea Scale (PalmRoute10 6,21); era a TM55 da Route 19"),
                                 ("207", 49, 285, "Damp Rock (PalmRoute10 7,42); era o Calcium da Route 12"),
                                 ("208", 66, 77, "Max Repel (PalmRoute10 26,22); era a Yellow Flute da Route 12")):
        a_ = f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {era}\n"
        assert a_ in new, scr
        new = new.replace(a_, f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {item}   // Hollowtide: {nota}\n")
    open(os.path.join(out, "0763-route10-itens.patch"), "w").write(diff(rel, old, new))
    route12(hg, out)
    # Voltara etapa 2 (03/12): o Data Center nos dois andares da Silph; os scripts de nivel deles saem
    parts = []
    for z_ in ("359_T11R0701", "360_T11R0702"):
        zona(hg, out, z_, "0759.tmp"); parts.append(open(os.path.join(out, "0759.tmp")).read())
    os.remove(os.path.join(out, "0759.tmp"))
    for sufixo in ("_T11R0701_hdr.s", "_T11R0702_hdr.s"):
        rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith(sufixo))
        old = open(os.path.join(hg, rel)).read()
        parts.append(diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n"))
    open(os.path.join(out, "0759-voltara-data-center.patch"), "w").write("".join(parts))
    # Voltara etapa 3 (03/12): o ginasio do Hoc no de Saffron; o script de nivel (dias da Sabrina) sai
    parts = []
    zona(hg, out, "366_T11GYM0101", "0760.tmp"); parts.append(open(os.path.join(out, "0760.tmp")).read())
    os.remove(os.path.join(out, "0760.tmp"))
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_T11GYM0101_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts.append(diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n"))
    open(os.path.join(out, "0760-voltara-ginasio.patch"), "w").write("".join(parts))
    # Voltara etapa 4 (03/12): a estacao no terminal do porto de Olivine; o script de nivel do porto (S.S. Aqua) sai
    parts = []
    zona(hg, out, "226_P01R0101", "0761.tmp"); parts.append(open(os.path.join(out, "0761.tmp")).read())
    os.remove(os.path.join(out, "0761.tmp"))
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_P01R0101_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts.append(diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n"))
    open(os.path.join(out, "0761-voltara-estacao.patch"), "w").write("".join(parts))
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_T11_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    open(os.path.join(out, "0758-voltara-scripts.patch"), "w").write(
        diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n"))
    # Tidemouth etapa 1 (03/12): eventos de Cinnabar nas posicoes do GBA e as saidas dos interiores (0764); os scripts
    # 005-016 do overlay 0815 no include e o script de nivel de Cinnabar (Blue e Blaine) vazio (0765)
    parts = []
    for z_ in ("054_T09", "460_T09PC0101", "427_T03FS0101", "425_T03R0201", "449_T02R0201", "221_T24R0701",
               "448_T02GYM0101", "394_T05R0701"):
        zona(hg, out, z_, "0764.tmp"); parts.append(open(os.path.join(out, "0764.tmp")).read())
    os.remove(os.path.join(out, "0764.tmp"))
    open(os.path.join(out, "0764-tidemouth-eventos-gba.patch"), "w").write("".join(parts))
    rel = "data/scr_seq/include/event_T09.inc"
    old = open(os.path.join(hg, rel)).read()
    k_ = old.index("\n.endif")
    novos = "".join(f".equ _EV_scr_seq_T09_{n:03d}, {n}\n" for n in range(5, 17) if f"_EV_scr_seq_T09_{n:03d}," not in old)
    parts = [diff(rel, old, old[:k_] + "\n" + novos.rstrip("\n") + old[k_:])]
    rel = "data/scr_seq/include/event_T09PC0101.inc"                  # (09/12) a menina do Centro (script 003, overlay 0816)
    old = open(os.path.join(hg, rel)).read()
    k_ = old.index("\n\n.equ obj_")
    parts.append(diff(rel, old, old[:k_] + "\n.equ _EV_scr_seq_T09PC0101_003, 3" + old[k_:]))
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_T09_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts.append(diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n"))
    open(os.path.join(out, "0765-tidemouth-scripts.patch"), "w").write("".join(parts))
    # Tidemouth etapa 2 (09/12): o complexo oceanico da Team Palm no B2F e no B3F do Rocket Hideout; os scripts de
    # nivel deles (Lance, Electrodes, senhas) saem
    parts = []
    for z_ in ("234_D35R0103", "235_D35R0104"):
        zona(hg, out, z_, "0766.tmp"); parts.append(open(os.path.join(out, "0766.tmp")).read())
    os.remove(os.path.join(out, "0766.tmp"))
    for sufixo in ("_D35R0103_hdr.s", "_D35R0104_hdr.s"):
        rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith(sufixo))
        old = open(os.path.join(hg, rel)).read()
        parts.append(diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n"))
    open(os.path.join(out, "0766-tidemouth-complexo.patch"), "w").write("".join(parts))
    # Route 11 (09/12): eventos da Route 21 de Kanto nas posicoes do GBA e a saida do Indigo Plateau para o tunel (0767);
    # os scripts 002-004 do overlay 0961 no include, o script de nivel da Route 21 (Cameron) vazio e os itens (0768)
    parts = []
    for z_ in ("090_W21", "055_T10"):
        zona(hg, out, z_, "0767.tmp"); parts.append(open(os.path.join(out, "0767.tmp")).read())
    os.remove(os.path.join(out, "0767.tmp"))
    open(os.path.join(out, "0767-route11-eventos-gba.patch"), "w").write("".join(parts))
    parts = []
    rel = "data/scr_seq/include/event_W21.inc"
    old = open(os.path.join(hg, rel)).read()
    k_ = old.index("\n.equ obj_W21_")
    novos = "".join(f"\n.equ _EV_scr_seq_W21_{n:03d}, {n}" for n in range(2, 5))
    parts.append(diff(rel, old, old[:k_] + novos + old[k_:]))
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_W21_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    parts.append(diff(rel, old, old[:old.index(".data\n")] + ".data\n\t.byte 0\n\t.balign 4\n"))
    rel = "data/scr_seq/scr_seq_0141.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for scr, era, item, nota in (("210", 318, 23, "Full Restore (PalmRoute11 4,22); era o Rose Incense da Route 15"),
                                 ("192", 368, 29, "Max Revive (PalmRoute11 38,4); era a TM41 da Route 8 de Kanto"),
                                 ("209", 51, 53, "PP Max (PalmRoute11 21,27); era o PP Up da Route 15")):
        a_ = f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {era}\n"
        assert a_ in new, scr
        new = new.replace(a_, f"scr_seq_0141_{scr}:\n\tsetvar VAR_SPECIAL_x8008, {item}   // Hollowtide: {nota}\n")
    parts.append(diff(rel, old, new))
    open(os.path.join(out, "0768-route11-scripts.patch"), "w").write("".join(parts))
    # Liga etapa 2 (16/12): o saguao da Liga (0769); as salas da Elite sao scripts inteiros no overlay (0819-0823)
    zona(hg, out, "271_T10R0101", "0769-liga-saguao.patch")
    # Liga etapa 3 (17/12): a sala do campeao (0770); a sala e o Hall da Fama sao scripts inteiros no overlay (0824, 0825)
    zona(hg, out, "276_T10R0601", "0770-liga-campeao.patch")
    # Liga, bonecos provisorios (17/12): Riven (Psychic M) e Du (Black Belt) nas salas do Koga e do Bruno (0771)
    zona(hg, out, "273_T10R0301", "0771a.tmp"); zona(hg, out, "274_T10R0401", "0771b.tmp")
    open(os.path.join(out, "0771-liga-bonecos.patch"), "w").write(open(os.path.join(out, "0771a.tmp")).read() + open(os.path.join(out, "0771b.tmp")).read())
    os.remove(os.path.join(out, "0771a.tmp")); os.remove(os.path.join(out, "0771b.tmp"))
    # Pos-creditos (17/12): o quarto do jogador (header 0619) nao tinha script de nivel. A tabela de quadros roda o 002
    # do overlay 0846 (script 3 do header, contado de 1) com VAR_TEMP_x4009 = 0; o 002 marca 1 e so faz a cena do PC com
    # FLAG_GAME_CLEAR e sem FLAG_HT_POSTGAME_DATA (GBA LittlerootTown_BrendansHouse_2F: PalmPost_Arm/PalmPost_Data)
    rel = next(f"data/scr_seq/{n}" for n in os.listdir(os.path.join(hg, "data/scr_seq")) if n.endswith("_T20R0202_hdr.s"))
    old = open(os.path.join(hg, rel)).read()
    assert old.endswith(".data\n\n\n\t.byte 0\n\n\t.balign 4\n"), "header do quarto mudou no despejo"
    new = (old[:old.index(".data\n")] + ".data\n\n\n\t.byte 1\n\t.word scr_seq_T20R0202_map_scripts_2-.-4\n\t.byte 0\n\n"
           "scr_seq_T20R0202_map_scripts_2:\n\t.hword VAR_TEMP_x4009, 0, 3\n\t.hword 0\n\n\t.balign 4\n")
    open(os.path.join(out, "0772-poscreditos-quarto.patch"), "w").write(diff(rel, old, new))
    storm_trilha(hg, out)
    p1 = os.path.join(out, "0726-tradepost-interiores-portas.patch")
    zona(hg, out, "357_T11R0601", "0726a.tmp"); zona(hg, out, "262_T30R0601", "0726b.tmp")
    open(p1, "w").write(open(os.path.join(out, "0726a.tmp")).read() + open(os.path.join(out, "0726b.tmp")).read())
    os.remove(os.path.join(out, "0726a.tmp")); os.remove(os.path.join(out, "0726b.tmp"))
    parts = []
    for z_ in ("315_T06PC0101", "317_T06FS0101", "318_T06R0101"):
        zona(hg, out, z_, "0727.tmp"); parts.append(open(os.path.join(out, "0727.tmp")).read())
    os.remove(os.path.join(out, "0727.tmp"))
    open(os.path.join(out, "0727-tradepost-interiores.patch"), "w").write("".join(parts))
    rel = "data/scr_seq/scr_seq_0850_T21.s"
    old = open(os.path.join(hg, rel)).read()
    new = old.replace("// chegada pelo leste (Route 1)", "// chegada pelo norte (Route 1), como no GBA (Palm072_Arrival)")
    new = new.replace("// saida norte (Route 2): fechada ate vencer o Nevard",
                      "// saida sul (Route 2), como no GBA (Palm080_LeaveColheita): fechada ate vencer o Nevard; volta um passo para cima")
    a = new.index("scr_seq_T21_002:"); b = new.index("_HT_ExitOk:", a)
    new = new[:a] + new[a:b].replace("_HT_StepDown", "_HT_StepUp") + new[b:]
    new = new.rstrip("\n") + "\n_HT_StepUp:\n\tstep MOVEMENT_STEP_UP, 1\n\tstep_end\n\t.balign 4\n"
    assert new.count("_HT_StepUp") == 2
    open(os.path.join(out, "0704-harvestvale-saida-sul.patch"), "w").write(diff(rel, old, new))
    rel = "data/scr_seq/scr_seq_0842_T20.s"
    old = open(os.path.join(hg, rel)).read()
    new = old.replace("// saida oeste (Route 1): sem Pokemon, volta um passo (GBA Palm040_ExitEast)",
                      "// saida leste (Route 1), como no GBA: sem Pokemon, volta um passo para oeste (Palm040_ExitEast)")
    a = new.rindex("_HT_StepBack:")
    new = new[:a] + new[a:].replace("step MOVEMENT_STEP_RIGHT, 1", "step MOVEMENT_STEP_LEFT, 1", 1)
    assert new != old
    open(os.path.join(out, "0701-dawnmere-trava-leste.patch"), "w").write(diff(rel, old, new))
    print("patches de eventos gerados em", out)


if __name__ == "__main__":
    if sys.argv[1] == "--ferralia":                      # so as zonas de Ferralia e dos portoes (HG_ENGINE com 0714, 0717 e
        HG = sys.argv[2]                                 # 0781 revertidos)
        for z_, arq in (("040_R39", "0714-route3-eventos-gba.patch"), ("073_T25", "0717-ferralia-eventos-gba.patch"),
                        ("098_R35R0101", "0781-portao-ferralia-route3.patch")):
            zona(HG, sys.argv[3], z_, arq)
        sys.exit()
    if sys.argv[1] == "--storm-trilha":                  # so o patch novo, sobre o hg-engine montado pelo build.sh
        HG = sys.argv[2]
        storm_trilha(*sys.argv[2:4])
    else:
        main(*sys.argv[1:3])
