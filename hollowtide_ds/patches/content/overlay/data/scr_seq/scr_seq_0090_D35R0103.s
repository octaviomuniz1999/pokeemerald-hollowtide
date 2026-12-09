.include "asm/include/interop_macros.inc"

.include "asm/include/scriptmacros.inc"
.include "asm/include/flags.inc"
.include "asm/include/soundeffects.inc"
.include "asm/include/vars.inc"

.include "asm/include/events.inc"
.include "asm/include/game_stats.inc"
.include "asm/include/maps.inc"
.include "asm/include/map_sections.inc"
.include "asm/include/movements.inc"
.include "asm/include/rankings.inc"
.include "asm/include/spawns.inc"
.include "asm/include/std_scripts.inc"
.include "asm/include/trainers.inc"

#include "constants/item.h"
#include "constants/moves.h"
#include "constants/species.h"

.include "data/scr_seq/include/event_D35R0103.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (09/12, Tidemouth etapa 2): Rocket Hideout B2F de Mahogany = 1o andar do complexo oceanico da Team Palm
// (PalmOceanComplex1F). O marinheiro (Palm203_Boat, script 000) espera na escada de baixo, a esquerda, e leva de volta ao
// porto de Tidemouth. Os tres recrutas (Palm203_Grunt1-3, treinadores 444-446, falas no Trainers.c) sao os tres
// recrutas do HGSS, nos lugares e com a visao deles. A maquina de geradores do meio e a turbina (Palm203_Turbine,
// script 010, nas seis placas do painel); o reservatorio (Palm203_Tank, script 002) e uma placa na parede do corredor de
// cima. A escada de cima, a esquerda, leva ao nucleo (B3F). O script de nivel (Lance, Electrodes) sai. Textos no
// banco 113.

// text archive to grab from: 113.txt

.data

scrdef scr_seq_D35R0103_000
scrdef scr_seq_D35R0103_001
scrdef scr_seq_D35R0103_002
scrdef scr_seq_D35R0103_003
scrdef scr_seq_D35R0103_004
scrdef scr_seq_D35R0103_005
scrdef scr_seq_D35R0103_006
scrdef scr_seq_D35R0103_007
scrdef scr_seq_D35R0103_008
scrdef scr_seq_D35R0103_009
scrdef scr_seq_D35R0103_010
scrdef scr_seq_D35R0103_011
scrdef scr_seq_D35R0103_012
scrdef scr_seq_D35R0103_013
scrdef scr_seq_D35R0103_014
scrdef scr_seq_D35R0103_015
scrdef_end

// o marinheiro (Palm203_Boat): volta ao porto de Tidemouth (GBA 33,38, logo abaixo do gatilho do porto)
scr_seq_D35R0103_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 0
	yesno VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_Close
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	warp MAP_T09, 0, 257, 174, DIR_SOUTH
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	releaseall
	end

// a turbina (Palm203_Turbine): o painel da maquina de geradores
scr_seq_D35R0103_010:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 1
	wait_button
	goto _HT_Close

// o reservatorio (Palm203_Tank)
scr_seq_D35R0103_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 2
	wait_button
_HT_Close:
	closemsg
	releaseall
	end

// sem uso: Lance, Ariana, Electrodes, senhas e alarmes do HGSS
scr_seq_D35R0103_001:
scr_seq_D35R0103_003:
scr_seq_D35R0103_004:
scr_seq_D35R0103_005:
scr_seq_D35R0103_006:
scr_seq_D35R0103_007:
scr_seq_D35R0103_008:
scr_seq_D35R0103_009:
scr_seq_D35R0103_011:
scr_seq_D35R0103_012:
scr_seq_D35R0103_013:
scr_seq_D35R0103_014:
scr_seq_D35R0103_015:
	end
	.balign 4
