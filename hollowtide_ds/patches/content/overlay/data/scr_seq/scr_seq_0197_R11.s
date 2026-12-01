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

.include "data/scr_seq/include/event_R11.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (01/12): header da Route 11 = Pillarton (PalmPillarton), linhas 0-31 do GBA. A represa (tres valvulas,
// FLAG_HT_PILLARTON_VALVE_*), a admin Lela (depois das valvulas; a agua volta: FLAG_HT_PILLARTON_WATER, o ginasio abre),
// os NPCs, as placas, a porta trancada da usina, a porta do ginasio (fechada ate a agua) e o portao leste (Route 6,
// fechado ate a 4a insignia). Textos no banco 346.

// text archive to grab from: 346.txt

.data

scrdef scr_seq_R11_000
scrdef scr_seq_R11_001
scrdef scr_seq_R11_002
scrdef scr_seq_R11_003
scrdef scr_seq_R11_004
scrdef scr_seq_R11_005
scrdef scr_seq_R11_006
scrdef scr_seq_R11_007
scrdef scr_seq_R11_008
scrdef scr_seq_R11_009
scrdef scr_seq_R11_010
scrdef scr_seq_R11_011
scrdef scr_seq_R11_012
scrdef scr_seq_R11_013
scrdef scr_seq_R11_014
scrdef_end

// Lela, admin da Team Palm (Palm131_Lela): provoca ate as tres valvulas abertas; depois luta
scr_seq_R11_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_unset FLAG_HT_PILLARTON_VALVE_1, _HT_LelaProvoca
	goto_if_unset FLAG_HT_PILLARTON_VALVE_2, _HT_LelaProvoca
	goto_if_unset FLAG_HT_PILLARTON_VALVE_3, _HT_LelaProvoca
	npc_msg 1
	wait_button
	closemsg
	trainer_battle 500, 0, 0, 0
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_LelaPerdeu
	npc_msg 2
	wait_button
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	setflag FLAG_HT_PILLARTON_WATER
	hide_person obj_R11_mystery_2
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

_HT_LelaProvoca:
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

_HT_LelaPerdeu:
	white_out
	releaseall
	end

// senhor do canal seco (Palm130_OldCanal)
scr_seq_R11_001:
	simple_npc_msg 4
	end

// moca do jardim (Palm130_GardenLady)
scr_seq_R11_002:
	simple_npc_msg 5
	end

// menina (Palm130_Kid)
scr_seq_R11_003:
	simple_npc_msg 6
	end

// fa do ginasio (Palm130_GymFan)
scr_seq_R11_004:
	simple_npc_msg 7
	end

// placa do ginasio (Palm130_GymSign)
scr_seq_R11_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 8
	wait_button
	closemsg
	releaseall
	end

// placa da usina (Palm130_PlantSign)
scr_seq_R11_006:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 9
	wait_button
	closemsg
	releaseall
	end

// placa da represa (Palm130_DamSign)
scr_seq_R11_007:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 10
	wait_button
	closemsg
	releaseall
	end

// valvula 1 da represa (Palm131_Valve1)
scr_seq_R11_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_PILLARTON_VALVE_1, _HT_ValvulaAberta
	buffer_players_name 0
	npc_msg 11
	wait_button
	setflag FLAG_HT_PILLARTON_VALVE_1
	play_se SEQ_SE_DP_KI_GASYAN
	goto _HT_ValvulaConta

// valvula 2 da represa (Palm131_Valve2)
scr_seq_R11_009:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_PILLARTON_VALVE_2, _HT_ValvulaAberta
	buffer_players_name 0
	npc_msg 11
	wait_button
	setflag FLAG_HT_PILLARTON_VALVE_2
	play_se SEQ_SE_DP_KI_GASYAN
	goto _HT_ValvulaConta

// valvula 3 da represa (Palm131_Valve3)
scr_seq_R11_010:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_PILLARTON_VALVE_3, _HT_ValvulaAberta
	buffer_players_name 0
	npc_msg 11
	wait_button
	setflag FLAG_HT_PILLARTON_VALVE_3
	play_se SEQ_SE_DP_KI_GASYAN
	goto _HT_ValvulaConta

_HT_ValvulaAberta:
	npc_msg 12
	wait_button
	closemsg
	releaseall
	end

_HT_ValvulaConta:
	goto_if_unset FLAG_HT_PILLARTON_VALVE_1, _HT_ValvulaMais
	goto_if_unset FLAG_HT_PILLARTON_VALVE_2, _HT_ValvulaMais
	goto_if_unset FLAG_HT_PILLARTON_VALVE_3, _HT_ValvulaMais
	npc_msg 14
	wait_button
	closemsg
	releaseall
	end

_HT_ValvulaMais:
	npc_msg 13
	wait_button
	closemsg
	releaseall
	end

// porta trancada da usina (Palm280_DoorLocked)
scr_seq_R11_011:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 15
	wait_button
	closemsg
	releaseall
	end

// porta do ginasio: fechada ate a agua voltar (gatilho no tile da frente; fala e um passo para baixo)
scr_seq_R11_012:
	goto_if_set FLAG_HT_PILLARTON_WATER, _HT_GymAberto
	lockall
	npc_msg 16
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
_HT_GymAberto:
	end

// portao leste (Palm142_EastGate): a Route 6 (Serenia) abre com a 4a insignia (a do Tchum); a Route 6 ainda nao existe
// Route 6: placa oeste (Palm140_SignWest). As 6 primeiras colunas da Route 6 caem na celula (3,12), com o header de
// Pillarton: a placa fica na zona de Pillarton (016_R11)
scr_seq_R11_014:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 18
	wait_button
	closemsg
	releaseall
	end

scr_seq_R11_013:
	check_badge BADGE_FOG, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_LesteOk
	lockall
	npc_msg 17
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepLeft
	wait_movement
	releaseall
_HT_LesteOk:
	end

	.balign 4
_HT_StepDown:
	step MOVEMENT_STEP_DOWN, 1
	step_end
	.balign 4
_HT_StepLeft:
	step MOVEMENT_STEP_LEFT, 1
	step_end
	.balign 4
