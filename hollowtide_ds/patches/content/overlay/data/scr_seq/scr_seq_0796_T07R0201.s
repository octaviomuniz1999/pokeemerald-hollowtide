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
.include "data/scr_seq/include/event_T07R0201.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (02/12, Horizon etapa 3): a Celadon Mansion 1F = o Star Pavilion de Horizon (GBA PalmStarPavilion). Os
// cinco NPCs do GBA (o atendente perto da escada, a guia na entrada, o astronomo e o garoto diante dos quadros, a
// visitante) e as exposicoes: os quadros da parede de cima e tres pecas na lateral do bloco da escada. A escada e a
// porta dos fundos saem (o GBA nao tem andar de cima). Textos no banco 501.

// text archive to grab from: 501.txt

.data

scrdef scr_seq_T07R0201_000
scrdef scr_seq_T07R0201_001
scrdef scr_seq_T07R0201_002
scrdef scr_seq_T07R0201_003
scrdef scr_seq_T07R0201_004
scrdef scr_seq_T07R0201_005
scrdef scr_seq_T07R0201_006
scrdef scr_seq_T07R0201_007
scrdef scr_seq_T07R0201_008
scrdef scr_seq_T07R0201_009
scrdef scr_seq_T07R0201_010
scrdef scr_seq_T07R0201_011
scrdef scr_seq_T07R0201_012
scrdef scr_seq_T07R0201_013
scrdef scr_seq_T07R0201_014
scrdef scr_seq_T07R0201_015
scrdef_end

// NPCs (Palm261_Attendant, _Guide, _Stargazer, _Kid, _Visitor)
scr_seq_T07R0201_000:
	simple_npc_msg 0
	end

scr_seq_T07R0201_001:
	simple_npc_msg 1
	end

scr_seq_T07R0201_002:
	simple_npc_msg 2
	end

scr_seq_T07R0201_003:
	simple_npc_msg 3
	end

scr_seq_T07R0201_004:
	simple_npc_msg 4
	end

// script de nivel do HGSS (mantido sem efeito)
scr_seq_T07R0201_005:
	end

scr_seq_T07R0201_006:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end

scr_seq_T07R0201_007:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 6
	wait_button
	closemsg
	releaseall
	end

scr_seq_T07R0201_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 7
	wait_button
	closemsg
	releaseall
	end

scr_seq_T07R0201_009:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 8
	wait_button
	closemsg
	releaseall
	end

scr_seq_T07R0201_010:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 9
	wait_button
	closemsg
	releaseall
	end

scr_seq_T07R0201_011:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 10
	wait_button
	closemsg
	releaseall
	end

scr_seq_T07R0201_012:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 11
	wait_button
	closemsg
	releaseall
	end

scr_seq_T07R0201_013:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 12
	wait_button
	closemsg
	releaseall
	end

scr_seq_T07R0201_014:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 13
	wait_button
	closemsg
	releaseall
	end

// elevador (3,2), sem destino em Lunia: aviso ao andar contra a porta ou com A
scr_seq_T07R0201_015:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 14
	wait_button
	closemsg
	releaseall
	end

	.balign 4
