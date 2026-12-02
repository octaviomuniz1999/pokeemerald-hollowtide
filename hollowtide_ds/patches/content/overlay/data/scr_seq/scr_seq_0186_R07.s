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
.include "data/scr_seq/include/event_R07.inc"

// Hollowtide (02/12): header da Route 7 de Kanto = Route 8 (PalmRoute08), ao norte de Horizon. Os quatro treinadores
// lutam pela visao (std_npc_trainer, falas do 0100). As tres placas do GBA e o portao norte de Horizon: as 4 linhas de
// cima de Horizon caem nas celulas da Route 8 (header R07), entao o gatilho do portao (Palm170_NorthGate) fica aqui.
// Passway Village (02/12): as linhas de baixo da vila tambem caem nas celulas da Route 8, entao a placa da cidade
// e o menino ficam aqui (scripts 004-005). Textos no banco 336.

// text archive to grab from: 336.txt

.data

scrdef scr_seq_R07_000
scrdef scr_seq_R07_001
scrdef scr_seq_R07_002
scrdef scr_seq_R07_003
scrdef scr_seq_R07_004
scrdef scr_seq_R07_005
scrdef_end

// Route 8: placa sul (Palm180_SignSouth)
scr_seq_R07_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

// Route 8: mirante do lago (Palm180_SignView)
scr_seq_R07_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

// Route 8: placa norte (Palm180_SignNorth)
scr_seq_R07_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

// Horizon: portao norte, fechado sem a 6a insignia (Palm170_NorthGate); volta um passo para baixo
scr_seq_R07_003:
	check_badge BADGE_MINERAL, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_Livre
	lockall
	npc_msg 3
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
	end

_HT_Livre:
	end

	.balign 4
_HT_StepDown:
	step MOVEMENT_STEP_DOWN, 1
	step_end
	.balign 4

// Passway Village: placa da cidade (Palm181_TownSign)
scr_seq_R07_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

// Passway Village: o menino (Palm181_Kid)
scr_seq_R07_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end
