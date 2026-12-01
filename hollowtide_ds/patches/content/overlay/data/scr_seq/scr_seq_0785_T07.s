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
.include "data/scr_seq/include/event_T07.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (01/12): header de Celadon = Horizon (PalmHorizon), ao norte da Route 7. Etapa 1: a Chelsia (lider) na
// beira do lago conta da cheia e vai para a estacao de controle (FLAG_HT_HORIZON_CHELSIA_MET destranca a porta da
// estacao; o evento do lago e a etapa 2); NPCs e placas do GBA; gatilhos da estacao trancada, do portao norte (Route 8,
// 6a insignia), do Star Pavilion fechado e da porta do ginasio fechada ate o lago (FLAG_HT_HORIZON_DONE). O PIPLUP da
// Chelsia fica de fora: o HGSS nao tem sprite parado de PIPLUP (o grito e a fala dele ficam na cena). A placa da
// cidade e a mulher do jardim estao na zona da Route 7 (a faixa de baixo de Horizon cai nas celulas dela). Textos no
// banco 491.

// text archive to grab from: 491.txt

.data

scrdef scr_seq_T07_000
scrdef scr_seq_T07_001
scrdef scr_seq_T07_002
scrdef scr_seq_T07_003
scrdef scr_seq_T07_004
scrdef scr_seq_T07_005
scrdef scr_seq_T07_006
scrdef scr_seq_T07_007
scrdef scr_seq_T07_008
scrdef scr_seq_T07_009
scrdef scr_seq_T07_010
scrdef scr_seq_T07_011
scrdef scr_seq_T07_012
scrdef scr_seq_T07_013
scrdef scr_seq_T07_014
scrdef scr_seq_T07_015
scrdef scr_seq_T07_016
scrdef scr_seq_T07_017
scrdef scr_seq_T07_018
scrdef_end

// Chelsia (Palm170_Chelsia): a cheia do lago; o PIPLUP aponta a estacao; ela vai na frente
scr_seq_T07_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 0
	wait_button
	closemsg
	play_cry SPECIES_PIPLUP, 0
	npc_msg 1
	wait_button
	wait_cry
	closemsg
	buffer_players_name 0
	npc_msg 2
	wait_button
	closemsg
	setflag FLAG_HT_HORIZON_CHELSIA_MET
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	hide_person obj_T07_gsbigman
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	releaseall
	end

// sem uso (o PIPLUP da Chelsia fica de fora)
scr_seq_T07_001:
	end

// senhor (Palm170_OldMan)
scr_seq_T07_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_HORIZON_DONE, _HT_OldManDone
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

_HT_OldManDone:
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

// pescador, astronomo, menina e operario (Palm170_Fisher, _Astronomer, _Girl, _Worker)
scr_seq_T07_003:
	simple_npc_msg 5
	end

scr_seq_T07_004:
	simple_npc_msg 6
	end

scr_seq_T07_005:
	simple_npc_msg 7
	end

scr_seq_T07_006:
	simple_npc_msg 8
	end

// guarda do ginasio (Palm170_GymGuard)
scr_seq_T07_007:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_HORIZON_DONE, _HT_GuardDone
	npc_msg 9
	wait_button
	closemsg
	releaseall
	end

_HT_GuardDone:
	npc_msg 10
	wait_button
	closemsg
	releaseall
	end

// placas: estacao, Star Pavilion (aberto depois do lago) e ginasio (Palm170_StationSign, Palm260_PavilionSign,
// Palm170_GymSign)
scr_seq_T07_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 11
	wait_button
	closemsg
	releaseall
	end

scr_seq_T07_009:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_HORIZON_DONE, _HT_PavilionOpen
	npc_msg 12
	wait_button
	closemsg
	releaseall
	end

_HT_PavilionOpen:
	npc_msg 13
	wait_button
	closemsg
	releaseall
	end

scr_seq_T07_010:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 14
	wait_button
	closemsg
	releaseall
	end

// porta da estacao trancada ate a Chelsia (Palm170_StationLock)
scr_seq_T07_011:
	goto_if_set FLAG_HT_HORIZON_CHELSIA_MET, _HT_Livre
	lockall
	npc_msg 15
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
	end

// portao norte (Palm170_NorthGate): a Route 8 abre com a 6a insignia (a da Chelsia, vaga da Mineral Badge)
scr_seq_T07_012:
	check_badge BADGE_MINERAL, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_Livre
	lockall
	npc_msg 16
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
	end

// Star Pavilion fechado ate o lago (Palm260_PavilionClosed)
scr_seq_T07_013:
	goto_if_set FLAG_HT_HORIZON_DONE, _HT_Livre
	lockall
	npc_msg 17
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
	end

// porta do ginasio fechada ate o lago (no GBA, metatile de porta fechada; aqui a fala da porta trancada)
scr_seq_T07_014:
	goto_if_set FLAG_HT_HORIZON_DONE, _HT_Livre
	lockall
	npc_msg 18
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
	end

// sem uso
scr_seq_T07_015:
scr_seq_T07_016:
scr_seq_T07_017:
scr_seq_T07_018:
_HT_Livre:
	end

	.balign 4
_HT_StepDown:
	step MOVEMENT_STEP_DOWN, 1
	step_end
	.balign 4
