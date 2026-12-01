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

.include "data/scr_seq/include/event_T04GYM0101.inc"

.include "data/scr_seq/include/hollowtide_flags.inc"
// text archive to grab from: 469.txt
// Hollowtide: ginasio de Serenia (GBA PalmJadeGym do Hollowtide, lider Jade, tipo Psiquico) no interior do ginasio
// de Cerulean. Jade (treinador 481) da a 5a insignia (Serenity Badge, no lugar da Storm Badge: o portao norte de
// Serenia confere BADGE_STORM) e a TM29 Psychic, como no GBA. O quebra-cabeca dos espelhos e portas do GBA fica de
// fora; os tres treinadores lutam pela visao (std_npc_trainer, falas do 0100); sem estatuas (o GBA nao tem).
// A LAU (ESPEON da Jade) fica de fora: sem sprite parado de ESPEON.

.data

scrdef scr_seq_T04GYM0101_000
scrdef scr_seq_T04GYM0101_001
scrdef scr_seq_T04GYM0101_002
scrdef scr_seq_T04GYM0101_003
scrdef scr_seq_T04GYM0101_004
scrdef scr_seq_T04GYM0101_005
scrdef scr_seq_T04GYM0101_006
scrdef scr_seq_T04GYM0101_007
scrdef_end

// Jade
scr_seq_T04GYM0101_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_DEFEATED_JADE, _HT_JadeAfter
	npc_msg 0
	closemsg
	trainer_battle 481, 0, 0, 0
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Lost
	settrainerflag 481
	give_badge BADGE_STORM
	setflag FLAG_HT_DEFEATED_JADE
	buffer_players_name 0
	play_fanfare SEQ_ME_BADGE
	npc_msg 1
	wait_fanfare
	wait_button
	closemsg
	setvar VAR_SPECIAL_x8004, ITEM_TM029
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

_HT_JadeAfter:
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

_HT_Lost:
	white_out
	releaseall
	end

// guia do ginasio
scr_seq_T04GYM0101_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	buffer_players_name 0
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

// sem uso (estatuas tiradas, gatilhos e scripts de nivel do ginasio de Cerulean)
scr_seq_T04GYM0101_002:
scr_seq_T04GYM0101_003:
scr_seq_T04GYM0101_004:
scr_seq_T04GYM0101_005:
scr_seq_T04GYM0101_006:
scr_seq_T04GYM0101_007:
	end
	.balign 4
