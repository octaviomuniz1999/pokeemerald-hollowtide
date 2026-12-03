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
.include "data/scr_seq/include/event_R10.inc"

// Hollowtide (02/12): header da Route 10 de Kanto = Route 9 (PalmRoute09, o Iron Corridor), entre a Passway e
// Voltara. Os quatro treinadores lutam pela visao (std_npc_trainer, falas do 0100). As quatro placas do GBA (scripts
// 000-003). Os scripts 004-006 nao tem mais evento (o Lt. Surge, o Zapdos e a placa da Route 10 sairam): ficam vazios
// para os .equ do include. Textos no banco 341.

// text archive to grab from: 341.txt

.data

scrdef scr_seq_R10_000
scrdef scr_seq_R10_001
scrdef scr_seq_R10_002
scrdef scr_seq_R10_003
scrdef scr_seq_R10_004
scrdef scr_seq_R10_005
scrdef scr_seq_R10_006
scrdef_end

// Route 9: placa oeste (Palm190_SignWest)
scr_seq_R10_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

// Route 9: placa leste (Palm190_SignEast)
scr_seq_R10_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

// Route 9: placa da subestacao (Palm190_SignStation)
scr_seq_R10_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

// Route 9: a porta trancada da subestacao (Palm190_SubstationDoor)
scr_seq_R10_003:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

// sem evento
scr_seq_R10_004:
scr_seq_R10_005:
scr_seq_R10_006:
	end
	.balign 4
