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

.include "data/scr_seq/include/event_W21.inc"


// Hollowtide (09/12): header da Route 21 de Kanto (MAP_W21, area 18) = Route 11 (PalmRoute11, a estrada da Liga), a
// oeste de Tidemouth. Os treinadores lutam pela visao (std_npc_trainer, falas do 0100). Placas leste e do tunel do GBA
// (scripts 002-003) e o portao das insignias (Palm210_BadgeGate, 004): sem a insignia da Nami (a 8a, BADGE_RISING) o
// guarda manda voltar e o jogador da um passo para leste, como no GBA. Os scripts 000-001 eram o Cameron (o pescador
// das segundas) e o horario dele (sairam). Textos no banco 743.

// text archive to grab from: 743.txt

.data

scrdef scr_seq_W21_000
scrdef scr_seq_W21_001
scrdef scr_seq_W21_002
scrdef scr_seq_W21_003
scrdef scr_seq_W21_004
scrdef_end

// sem evento (o Cameron da Route 21 saiu)
scr_seq_W21_000:
scr_seq_W21_001:
	end

// Route 11: placa leste (Palm210_SignEast)
scr_seq_W21_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

// Route 11: placa do tunel da Liga (Palm210_SignCave)
scr_seq_W21_003:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

// portao das insignias (Palm210_BadgeGate, gatilho na entrada leste): sem a 8a insignia, a fala do guarda e um passo
// para leste
scr_seq_W21_004:
	check_badge BADGE_RISING, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_GateOk
	lockall
	npc_msg 2
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepRight
	wait_movement
	releaseall
	end

_HT_GateOk:
	end

	.balign 4
_HT_StepRight:
	step MOVEMENT_STEP_RIGHT, 1
	step_end
	.balign 4
