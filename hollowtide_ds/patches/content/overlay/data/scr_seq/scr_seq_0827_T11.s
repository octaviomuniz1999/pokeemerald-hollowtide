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
.include "data/scr_seq/include/event_T11.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (03/12): header de Saffron = Voltara (PalmVoltara), a leste da Route 9. Etapa 1: os NPCs, as placas e os
// gatilhos do GBA (Palm191_*). O Hoc conta do apagao e manda ao Data Center (FLAG_HT_VOLTARA_HOC_MET); o recruta da
// Team Palm na porta do Data Center some depois disso. A saida sul (Route 10) abre com a 7a insignia (Glacier). A
// estacao, o Data Center e o ginasio ficam fechados nesta etapa (tiles bloqueados no desenho). Textos no banco 529.
// Etapa 2: o Data Center abre. Etapa 3: o ginasio abre; ate FLAG_HT_VOLTARA_DONE, o gatilho da frente da porta (014)
// fala a porta trancada e devolve o jogador (no GBA, o metatile da porta fica fechado ate essa flag).

// text archive to grab from: 529.txt

.data

scrdef scr_seq_T11_000
scrdef scr_seq_T11_001
scrdef scr_seq_T11_002
scrdef scr_seq_T11_003
scrdef scr_seq_T11_004
scrdef scr_seq_T11_005
scrdef scr_seq_T11_006
scrdef scr_seq_T11_007
scrdef scr_seq_T11_008
scrdef scr_seq_T11_009
scrdef scr_seq_T11_010
scrdef scr_seq_T11_011
scrdef scr_seq_T11_012
scrdef scr_seq_T11_013
scrdef scr_seq_T11_014
scrdef scr_seq_T11_015
scrdef scr_seq_T11_016
scrdef_end

// Hoc (Palm191_Hoc)
scr_seq_T11_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_VOLTARA_HOC_MET, _HT_HocAgain
	buffer_players_name 0
	npc_msg 0
	wait_button
	closemsg
	setflag FLAG_HT_VOLTARA_HOC_MET
	releaseall
	end

_HT_HocAgain:
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

// operario (Palm191_Worker)
scr_seq_T11_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_VOLTARA_DONE, _HT_WorkerDone
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

_HT_WorkerDone:
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end

// cientista (Palm191_Scientist)
scr_seq_T11_002:
	simple_npc_msg 6
	end

// menina (Palm191_Girl)
scr_seq_T11_003:
	simple_npc_msg 7
	end

// recruta da Team Palm na porta do Data Center (Palm191_DoorGrunt)
scr_seq_T11_004:
	simple_npc_msg 8
	end

// guarda da saida sul (Palm191_SouthGuard)
scr_seq_T11_005:
	simple_npc_msg 9
	end

// velho (Palm191_OldMan)
scr_seq_T11_006:
	simple_npc_msg 10
	end

// placas: cidade, estacao, Data Center e ginasio (Palm191_*Sign)
scr_seq_T11_007:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 11
	wait_button
	closemsg
	releaseall
	end

scr_seq_T11_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 12
	wait_button
	closemsg
	releaseall
	end

scr_seq_T11_009:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 13
	wait_button
	closemsg
	releaseall
	end

scr_seq_T11_010:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 14
	wait_button
	closemsg
	releaseall
	end

// portas trancadas: os dois escritorios e o predio grande de apartamentos (Palm280_DoorLocked)
scr_seq_T11_011:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 15
	wait_button
	closemsg
	releaseall
	end

// porta do Data Center: o recruta barra a entrada ate o Hoc dar a missao (Palm191_DataLock)
scr_seq_T11_012:
	goto_if_set FLAG_HT_VOLTARA_HOC_MET, _HT_DataOk
	lockall
	npc_msg 2
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
_HT_DataOk:
	end

// saida sul (Route 10): so com a insignia de Voltara, a 7a (Palm191_SouthGate)
scr_seq_T11_013:
	check_badge BADGE_GLACIER, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_SulOk
	lockall
	npc_msg 3
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepUp
	wait_movement
	releaseall
_HT_SulOk:
	end

// porta do ginasio: fechada ate os tres reles do Data Center (Palm191_Load, FLAG_HT_VOLTARA_DONE); era o Cameron
scr_seq_T11_014:
	goto_if_set FLAG_HT_VOLTARA_DONE, _HT_GinasioOk
	lockall
	npc_msg 15
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
_HT_GinasioOk:
	end

// placa norte da Route 10 (Palm200_SignNorth, GBA 20,4 da Route 10): as 20 linhas de cima da rota caem nas celulas de
// Voltara (03/12); era um NPC de dia da semana de Saffron
scr_seq_T11_015:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 16
	wait_button
	closemsg
	releaseall
	end

// sem uso (era o script de nivel)

scr_seq_T11_016:
	end

	.balign 4
_HT_StepDown:
	step MOVEMENT_STEP_DOWN, 1
	step_end

	.balign 4
_HT_StepUp:
	step MOVEMENT_STEP_UP, 1
	step_end
	.balign 4
