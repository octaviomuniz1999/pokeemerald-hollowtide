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

.include "data/scr_seq/include/event_T07GYM0101.inc"


.include "data/scr_seq/include/hollowtide_flags.inc"
// text archive to grab from: 492.txt
// Hollowtide: ginasio do Nevard em Harvestvale (interior do ginasio da Erika). Falas do GBA (RustboroCity_Gym_Text_*).
// Comportas (GBA: Palm065_Gate1-3): cada uma e uma roda na parede da estufa (bg_event no tile da roda, bloqueado,
// falando de lado); ligar grava a flag e recarrega o mapa no mesmo ponto (warp), e o gancho HT_MapMatrix_Load troca o
// bloco do ginasio pela flag (comportas.json). Ordem 1-2-3; a 1 pede o Marc (471), a 2 o Josh (463) e a 3 o Tommy (507):
// 3 lutas obrigatorias (diretor, 23/12). Comporta ja aberta num save antigo continua aberta; com o Nevard vencido, tudo
// aberto. Estufa nova (21/12, estufa_nevard.txt): rodas em (1,36), (19,24) e (1,12).

.data

scrdef scr_seq_T07GYM0101_000
scrdef scr_seq_T07GYM0101_001
scrdef scr_seq_T07GYM0101_002
scrdef scr_seq_T07GYM0101_003
scrdef scr_seq_T07GYM0101_004
scrdef scr_seq_T07GYM0101_005
scrdef_end

// Nevard
scr_seq_T07GYM0101_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_DEFEATED_NEVARD, _HT_NevardAfter
	npc_msg 0
	closemsg
	trainer_battle 497, 0, 0, 0
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Lost
	give_badge BADGE_ZEPHYR
	settrainerflag 463
	settrainerflag 507
	settrainerflag 471
	setflag FLAG_HT_DEFEATED_NEVARD
	setflag FLAG_HT_NEVARD_GATE_1
	setflag FLAG_HT_NEVARD_GATE_2
	setflag FLAG_HT_NEVARD_GATE_3
	setvar VAR_SCENE_CHERRYGROVE_CITY_OW, 3
	buffer_players_name 0
	npc_msg 2
	play_fanfare SEQ_ME_BADGE
	wait_fanfare
	npc_msg 3
	closemsg
	setvar VAR_SPECIAL_x8004, ITEM_TM009
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

_HT_NevardAfter:
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end

_HT_Lost:
	white_out
	releaseall
	end

// estatuas da entrada (sem bg_event desde a estufa nova de 21/12: nao ha estatuas)
scr_seq_T07GYM0101_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 6
	wait_button
	closemsg
	releaseall
	end

scr_seq_T07GYM0101_002:
	end

// comporta 1 (roda em 1,36; o jogador em 2,36, virado para oeste)
scr_seq_T07GYM0101_003:
	lockall
	goto_if_set FLAG_HT_DEFEATED_NEVARD, _HT_GateOpen
	goto_if_set FLAG_HT_NEVARD_GATE_1, _HT_GateOpen
	goto_if_not_defeated 471, _HT_GateMarc
	setflag FLAG_HT_NEVARD_GATE_1
	play_se SEQ_SE_DP_SELECT
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	warp MAP_T07GYM0101, 0, 2, 36, DIR_WEST
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	npc_msg 7
	goto _HT_GateEnd

// comporta 1 sem o Marc. Num save de antes de 24/12 gravado dentro do ginasio, o CONTINUE traz o Marc no lugar antigo
// (17,8), atras das tres comportas: recarrega o mapa no mesmo ponto, e ele aparece no corredor da entrada (10,38)
_HT_GateMarc:
	get_person_coords obj_T07GYM0101_picnicgirl_2, VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	compare VAR_SPECIAL_x8005, 36
	goto_if_ge _HT_GateMarcSay
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	warp MAP_T07GYM0101, 0, 2, 36, DIR_WEST
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
_HT_GateMarcSay:
	npc_msg 14
	goto _HT_GateEnd

// comporta 2 (roda em 19,24; o jogador em 18,24, virado para leste)
scr_seq_T07GYM0101_004:
	lockall
	goto_if_set FLAG_HT_DEFEATED_NEVARD, _HT_GateOpen
	goto_if_set FLAG_HT_NEVARD_GATE_2, _HT_GateOpen
	goto_if_unset FLAG_HT_NEVARD_GATE_1, _HT_GateWait
	goto_if_not_defeated 463, _HT_GateJosh
	setflag FLAG_HT_NEVARD_GATE_2
	play_se SEQ_SE_DP_SELECT
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	warp MAP_T07GYM0101, 0, 18, 24, DIR_EAST
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	npc_msg 8
	goto _HT_GateEnd

// comporta 3 (roda em 1,12; o jogador em 2,12, virado para oeste)
scr_seq_T07GYM0101_005:
	lockall
	goto_if_set FLAG_HT_DEFEATED_NEVARD, _HT_GateOpen
	goto_if_set FLAG_HT_NEVARD_GATE_3, _HT_GateOpen
	goto_if_unset FLAG_HT_NEVARD_GATE_2, _HT_GateWait
	goto_if_not_defeated 507, _HT_GateTommy
	setflag FLAG_HT_NEVARD_GATE_3
	play_se SEQ_SE_DP_SELECT
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	warp MAP_T07GYM0101, 0, 2, 12, DIR_WEST
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	npc_msg 9
	goto _HT_GateEnd

_HT_GateOpen:
	npc_msg 10
	goto _HT_GateEnd

_HT_GateWait:
	npc_msg 11
	goto _HT_GateEnd

_HT_GateJosh:
	npc_msg 12
	goto _HT_GateEnd

_HT_GateTommy:
	npc_msg 13
_HT_GateEnd:
	wait_button
	closemsg
	releaseall
	end
	.balign 4
