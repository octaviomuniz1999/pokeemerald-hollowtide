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

.include "data/scr_seq/include/event_T09.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (03/12): header de Cinnabar = Tidemouth (PalmTidemouth), ao sul da Route 10. Etapa 1: os NPCs, as placas e
// os gatilhos do GBA (Palm201_*, Palm270_*, Palm280_Terminal). A Nami fala da mare e marca FLAG_HT_TIDEMOUTH_NAMI_MET.
// O porto (013), o ginasio (014) e o hotel (015) ficam fechados nesta etapa: o gatilho fala e devolve o jogador um passo
// para baixo, como no GBA. Depois da Nami, o porto leva ao complexo da Team Palm (etapa 2, 09/12); o ginasio e o
// hotel abrem com FLAG_HT_TIDEMOUTH_COMPLEX_DONE, como no GBA (etapa 3, 09/12: os gatilhos passam e a placa do hotel muda). A placa sul da Route 10 cai nas celulas de Tidemouth (016).
// Textos no banco 519.

// text archive to grab from: 519.txt

.data

scrdef scr_seq_T09_000
scrdef scr_seq_T09_001
scrdef scr_seq_T09_002
scrdef scr_seq_T09_003
scrdef scr_seq_T09_004
scrdef scr_seq_T09_005
scrdef scr_seq_T09_006
scrdef scr_seq_T09_007
scrdef scr_seq_T09_008
scrdef scr_seq_T09_009
scrdef scr_seq_T09_010
scrdef scr_seq_T09_011
scrdef scr_seq_T09_012
scrdef scr_seq_T09_013
scrdef scr_seq_T09_014
scrdef scr_seq_T09_015
scrdef scr_seq_T09_016
scrdef_end

// Nami (Palm201_Nami)
scr_seq_T09_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_TIDEMOUTH_NAMI_MET, _HT_NamiAgain
	buffer_players_name 0
	npc_msg 0
	wait_button
	closemsg
	setflag FLAG_HT_TIDEMOUTH_NAMI_MET
	releaseall
	end

_HT_NamiAgain:
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

// marinheiro (Palm201_Sailor)
scr_seq_T09_001:
	simple_npc_msg 4
	end

// turista (Palm201_Tourist)
scr_seq_T09_002:
	simple_npc_msg 5
	end

// recepcionista do hotel (Palm201_HotelClerk); depois do complexo, o hotel aberto (23/12)
scr_seq_T09_003:
	goto_if_set FLAG_HT_TIDEMOUTH_COMPLEX_DONE, _HT_HotelClerkOpen
	simple_npc_msg 6
	end

_HT_HotelClerkOpen:
	simple_npc_msg 20
	end

// marinheiro do porto (Palm201_PortGuard)
scr_seq_T09_004:
	simple_npc_msg 7
	end

// homem na frente do ginasio (Palm201_GymGuard)
scr_seq_T09_005:
	simple_npc_msg 8
	end

// garoto (Palm201_Kid)
scr_seq_T09_006:
	simple_npc_msg 9
	end

// senhora (Palm201_OldWoman)
scr_seq_T09_007:
	simple_npc_msg 10
	end

// placa: cidade (Palm201_TownSign)
scr_seq_T09_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 11
	wait_button
	closemsg
	releaseall
	end

// placa: hotel (Palm270_HotelSign; fechado nesta etapa)
scr_seq_T09_009:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_TIDEMOUTH_COMPLEX_DONE, _HT_HotelSignOpen
	npc_msg 12
	wait_button
	closemsg
	releaseall
	end

// placa: porto (Palm201_PortSign)
scr_seq_T09_010:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 13
	wait_button
	closemsg
	releaseall
	end

// placa: ginasio (Palm201_GymSign)
scr_seq_T09_011:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 14
	wait_button
	closemsg
	releaseall
	end

// placa: terminal das balsas (Palm280_Terminal)
scr_seq_T09_012:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 15
	wait_button
	closemsg
	releaseall
	end

// porto (Palm201_PortLock): balsas suspensas; volta um passo. (09/12, etapa 2) depois da Nami, o marinheiro leva ao
// complexo da Team Palm (Palm201_Boat; Palm201_BoatCalm depois do complexo): chega no Rocket Hideout B2F, ao lado do
// marinheiro que espera na escada (no GBA, PalmOceanComplex1F 10,26)
scr_seq_T09_013:
	lockall
	goto_if_set FLAG_HT_TIDEMOUTH_NAMI_MET, _HT_Boat
	npc_msg 2
	wait_button
	goto _HT_BoatNo

_HT_Boat:
	goto_if_set FLAG_HT_TIDEMOUTH_COMPLEX_DONE, _HT_BoatCalm
	npc_msg 17
	goto _HT_BoatAsk

_HT_BoatCalm:
	npc_msg 18
_HT_BoatAsk:
	yesno VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_BoatNo
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	warp MAP_D35R0103, 0, 11, 29, DIR_WEST
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	releaseall
	end

_HT_BoatNo:
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
	end

// ginasio (Palm201_GymLock): o bilhete da Nami na porta; volta um passo
scr_seq_T09_014:
	goto_if_set FLAG_HT_TIDEMOUTH_COMPLEX_DONE, _HT_TriggerEnd
	lockall
	npc_msg 3
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
	end

// hotel (Palm270_HotelClosed): a fala do recepcionista; volta um passo
scr_seq_T09_015:
	goto_if_set FLAG_HT_TIDEMOUTH_COMPLEX_DONE, _HT_TriggerEnd
	lockall
	npc_msg 6
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
	end

// (etapa 3) depois do complexo: ginasio e hotel abertos (Palm201_GymLock / Palm270_HotelClosed passam)
_HT_TriggerEnd:
	end

// (etapa 3) placa do hotel aberto (Palm270_HotelSignOpen)
_HT_HotelSignOpen:
	npc_msg 19
	wait_button
	closemsg
	releaseall
	end

// placa sul da Route 10 (Palm200_SignSouth), nas celulas de Tidemouth
scr_seq_T09_016:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 16
	wait_button
	closemsg
	releaseall
	end

	.balign 4
_HT_StepDown:
	step MOVEMENT_STEP_DOWN, 1
	step_end
	.balign 4
