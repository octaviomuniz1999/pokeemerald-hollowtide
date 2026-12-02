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
.include "data/scr_seq/include/event_R09.inc"

// Hollowtide (01/12): header da Route 9 = Route 7 (PalmRoute07), ao norte de Serenia. As tres placas do GBA (sul,
// norte e o Moon Circle); os treinadores lutam pela visao (std_npc_trainer, falas do 0100). Textos no banco 340.

// text archive to grab from: 340.txt

.data

scrdef scr_seq_R09_000
scrdef scr_seq_R09_001
scrdef scr_seq_R09_002
scrdef scr_seq_R09_003
scrdef scr_seq_R09_004
scrdef scr_seq_R09_005
scrdef_end

// Route 7: placa sul (Palm160_SignSouth)
scr_seq_R09_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

// Route 7: placa norte (Palm160_SignNorth)
scr_seq_R09_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

// Route 7: Moon Circle (Palm160_SignCircle)
scr_seq_R09_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

// Horizon: a mulher do jardim (Palm170_Woman) e a placa da cidade (Palm170_TownSign). A faixa de baixo de Horizon
// (y 36-43 do GBA) cai nas celulas da Route 7, com o header dela
scr_seq_R09_003:
	simple_npc_msg 3
	end

scr_seq_R09_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

// Route 13 (02/12): a placa oeste (Palm251_SignWest). A faixa de cima-esquerda da Route 13 cai na celula (7,10),
// que fica com o header da Route 7
scr_seq_R09_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end
	.balign 4
