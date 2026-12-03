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
.include "data/scr_seq/include/event_T11GYM0101.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// text archive to grab from: 531.txt
// Hollowtide (03/12, Voltara etapa 3): ginasio de Voltara (GBA PalmHocGym, lider Hoc, tipo Eletrico) no interior do
// ginasio de Saffron. Hoc (treinador 437) da a 7a insignia (Circuit Badge, no lugar da Glacier Badge: a saida sul de
// Voltara confere BADGE_GLACIER), a TM Volt Switch (TM161 do hg-engine, trocada no 0753) e o recado do Riven, como no
// GBA. "Venceu o Hoc" e a propria insignia (como a Chelsia). O quebra-cabeca dos feixes e dos quatro consoles do GBA
// fica de fora (o HGSS nao tem feixe que se desliga): fica o labirinto de paineis de Saffron, e os tres treinadores
// lutam pela visao no caminho (std_npc_trainer, falas do 0100). O ROTOM do Hoc fica de fora: sem sprite parado de
// ROTOM. O painel do meio (003) volta a entrada, como no HGSS.

.data

scrdef scr_seq_T11GYM0101_000
scrdef scr_seq_T11GYM0101_001
scrdef scr_seq_T11GYM0101_002
scrdef scr_seq_T11GYM0101_003
scrdef scr_seq_T11GYM0101_004
scrdef_end

// Hoc
scr_seq_T11GYM0101_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	check_badge BADGE_GLACIER, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_HocAfter
	buffer_players_name 0
	npc_msg 0
	closemsg
	trainer_battle 437, 0, 0, 0
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Lost
	settrainerflag 437
	give_badge BADGE_GLACIER
	buffer_players_name 0
	play_fanfare SEQ_ME_BADGE
	npc_msg 1
	wait_fanfare
	wait_button
	closemsg
	setvar VAR_SPECIAL_x8004, ITEM_TM161
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	closemsg
	npc_msg 2
	wait_button
	closemsg
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

_HT_HocAfter:
	buffer_players_name 0
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

_HT_Lost:
	white_out
	releaseall
	end

// guia do ginasio
scr_seq_T11GYM0101_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	buffer_players_name 0
	check_badge BADGE_GLACIER, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_GuideAfter
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end

_HT_GuideAfter:
	npc_msg 6
	wait_button
	closemsg
	releaseall
	end

// estatuas da entrada
scr_seq_T11GYM0101_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	buffer_players_name 0
	check_badge BADGE_GLACIER, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_StatueCertified
	npc_msg 7
	wait_button
	closemsg
	releaseall
	end

_HT_StatueCertified:
	npc_msg 8
	wait_button
	closemsg
	releaseall
	end

// painel do meio: volta a entrada (o do HGSS)
scr_seq_T11GYM0101_003:
	scrcmd_609
	lockall
	scrcmd_600
	play_se SEQ_SE_PL_BOWABOWA
	apply_movement obj_player, _HT_Gira
	wait_movement
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	warp MAP_T11GYM0101, 0, 15, 23, DIR_SOUTH
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	releaseall
	end

// script de nivel da Sabrina (dias da semana): sem uso, o script de nivel do ginasio sai
scr_seq_T11GYM0101_004:
	end

	.balign 4
_HT_Gira:

	step 1, 2
	step 2, 2
	step 0, 2
	step 3, 2
	step 1, 2
	step 2, 2
	step 0, 2
	step 3, 2
	step 1, 2
	step 2, 2
	step 0, 2
	step 3, 2
	step 1, 2
	step 2, 2
	step 0, 2
	step 3, 1
	step 69, 0
	step_end
	.balign 4
