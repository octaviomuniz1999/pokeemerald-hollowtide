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
.include "data/scr_seq/include/event_T03GYM0101.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (01/12, Horizon etapa 2): ginasio de Horizon (GBA SootopolisCity_Gym do Hollowtide, lider Chelsia, tipo
// Fada) no interior do ginasio de Pewter. A Chelsia (treinador 464) da a 6a insignia (Horizon Badge, no lugar da
// Mineral Badge: o portao norte de Horizon confere BADGE_MINERAL). Depois da insignia ela da a TM Dazzling Gleam do GBA
// (02/12: a TM127 do hg-engine, trocada para Dazzling Gleam no 0753) e a fala da TM, como no GBA. O quebra-cabeca das estrelas de gelo fica de fora (o ginasio de Pewter nao tem gelo); os tres
// treinadores lutam pela visao (std_npc_trainer, falas do 0100). O PIPLUP fica de fora: sem sprite parado. Textos no
// banco 462.

// text archive to grab from: 462.txt

.data

scrdef scr_seq_T03GYM0101_000
scrdef scr_seq_T03GYM0101_001
scrdef scr_seq_T03GYM0101_002
scrdef scr_seq_T03GYM0101_003
scrdef_end

// Chelsia (Palm173_Chelsia)
scr_seq_T03GYM0101_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	check_badge BADGE_MINERAL, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_ChelsiaAfter
	npc_msg 0
	closemsg
	trainer_battle 464, 0, 0, 0
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Lost
	settrainerflag 464
	give_badge BADGE_MINERAL
	buffer_players_name 0
	play_fanfare SEQ_ME_BADGE
	npc_msg 1
	wait_fanfare
	wait_button
	closemsg
	setvar VAR_SPECIAL_x8004, ITEM_TM127
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	closemsg
	buffer_players_name 0
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

_HT_ChelsiaAfter:
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

_HT_Lost:
	white_out
	releaseall
	end

// guia do ginasio (Palm173_Guide)
scr_seq_T03GYM0101_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	buffer_players_name 0
	check_badge BADGE_MINERAL, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_GuideAfter
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

_HT_GuideAfter:
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end

// estatuas (Palm173_Statue)
scr_seq_T03GYM0101_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	buffer_players_name 0
	check_badge BADGE_MINERAL, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_StatueWon
	npc_msg 6
	wait_button
	closemsg
	releaseall
	end

_HT_StatueWon:
	npc_msg 7
	wait_button
	closemsg
	releaseall
	end

// sem uso (o script de nivel do ginasio de Pewter)
scr_seq_T03GYM0101_003:
	end
	.balign 4
