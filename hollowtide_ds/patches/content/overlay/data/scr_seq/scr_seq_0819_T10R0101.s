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

.include "data/scr_seq/include/event_T10R0101.inc"


// Hollowtide (16/12, Liga etapa 2): saguao da Liga (GBA EverGrandeCity_PokemonLeague_1F) no saguao do Indigo Plateau.
// Ficam a enfermeira (000), o Mart (004), as atendentes do Union Room e do Colosseum e o quadro de rankings (007), como
// nos Centros de Lunia. Os dois guardas do GBA (EventScript_DoorGuard) ficam na passagem para as salas: o guarda do HGSS
// (counterm, objeto 8, na frente da porta) e um segundo igual ao lado dele (objeto 9, novo no 0769). Falando com
// qualquer um: a fala das insignias; sem a 8a (Tide Badge, a vaga da BADGE_RISING) o som de erro e a recusa; com ela os
// dois saem do caminho (um para cada lado, virados para baixo), fanfarra e "go forth", como no GBA. A marca de que os
// guardas ja sairam e a do HGSS (VAR_TEMP_x4005, do mapa): voltando ao saguao eles estao de novo na porta e conferem a
// insignia outra vez (o GBA guarda com FLAG_ENTERED_ELITE_FOUR; as flags livres do HGSS acabaram). Saem o rival do
// HGSS (006 e o gatilho: o canone nao tem rival) e a regra dos dias da semana dele no script de nivel (005); o lutador,
// o velho e o Abra do HGSS ficam escondidos (o GBA nao os tem). Textos no banco 522.

// text archive to grab from: 522.txt

.data


scrdef scr_seq_T10R0101_000
scrdef scr_seq_T10R0101_001
scrdef scr_seq_T10R0101_002
scrdef scr_seq_T10R0101_003
scrdef scr_seq_T10R0101_004
scrdef scr_seq_T10R0101_005
scrdef scr_seq_T10R0101_006
scrdef scr_seq_T10R0101_007
scrdef scr_seq_T10R0101_008
scrdef_end

// script de nivel: o do HGSS (as salas fecham de novo e a Elite volta a lutar), sem o rival
scr_seq_T10R0101_005:
	setflag FLAG_HIDE_WILLS_ROOM_RETREAT
	setflag FLAG_HIDE_KOGAS_ROOM_RETREAT
	setflag FLAG_HIDE_BRUNOS_ROOM_RETREAT
	setflag FLAG_HIDE_KARENS_ROOM_RETREAT
	clearflag FLAG_HIDE_WILLS_ROOM_EXIT
	clearflag FLAG_HIDE_KOGAS_ROOM_EXIT
	clearflag FLAG_HIDE_BRUNOS_ROOM_EXIT
	clearflag FLAG_HIDE_KARENS_ROOM_EXIT
	clearflag FLAG_DEFEATED_WILL
	clearflag FLAG_DEFEATED_KOGA
	clearflag FLAG_DEFEATED_BRUNO
	clearflag FLAG_DEFEATED_KAREN
	setvar VAR_UNK_4119, 0
	end

// o lutador, o velho e o Abra do HGSS (escondidos; o gatilho do rival saiu)
scr_seq_T10R0101_001:
scr_seq_T10R0101_002:
scr_seq_T10R0101_003:
scr_seq_T10R0101_006:
	end

// guardas da passagem para as salas (GBA EverGrandeCity_PokemonLeague_1F_EventScript_DoorGuard)
scr_seq_T10R0101_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	compare VAR_TEMP_x4005, 1
	goto_if_ge _HT_GoForth
	get_player_coords VAR_TEMP_x4000, VAR_TEMP_x4001
	compare VAR_TEMP_x4000, 13
	call_if_ge _HT_FromRight
	compare VAR_TEMP_x4000, 10
	call_if_le _HT_FromLeft
	npc_msg 5
	wait 120, VAR_SPECIAL_x800A
	check_badge BADGE_RISING, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_NotAllBadges
	closemsg
	apply_movement obj_T10R0101_counterm, _HT_LeftGuardOut
	apply_movement 9, _HT_RightGuardOut
	wait_movement
	wait 10, VAR_SPECIAL_x800A
	play_fanfare SEQ_ME_BADGE
	npc_msg 6
	wait_fanfare
	closemsg
	setvar VAR_TEMP_x4005, 1
	releaseall
	end

_HT_FromRight:
	apply_movement obj_player, _HT_MoveToFrontFromRight
	wait_movement
	return

_HT_FromLeft:
	apply_movement obj_player, _HT_MoveToFrontFromLeft
	wait_movement
	return

_HT_NotAllBadges:
	play_se SEQ_SE_DP_BOX03
	npc_msg 27
	wait_button
	closemsg
	releaseall
	end

_HT_GoForth:
	faceplayer
	npc_msg 6
	wait_button
	closemsg
	apply_movement VAR_SPECIAL_LAST_TALKED, _HT_FaceDown
	wait_movement
	releaseall
	end

	.balign 4
_HT_MoveToFrontFromRight:
	step MOVEMENT_STEP_DOWN, 1
	step MOVEMENT_STEP_LEFT, 1
	step MOVEMENT_FACE_UP, 1
	step_end
	.balign 4
_HT_MoveToFrontFromLeft:
	step MOVEMENT_STEP_DOWN, 1
	step MOVEMENT_STEP_RIGHT, 1
	step MOVEMENT_FACE_UP, 1
	step_end
	.balign 4
_HT_LeftGuardOut:
	step MOVEMENT_STEP_LEFT, 1
	step MOVEMENT_FACE_DOWN, 1
	step_end
	.balign 4
_HT_RightGuardOut:
	step MOVEMENT_STEP_RIGHT, 1
	step MOVEMENT_FACE_DOWN, 1
	step_end
	.balign 4
_HT_FaceDown:
	step MOVEMENT_FACE_DOWN, 1
	step_end

scr_seq_T10R0101_000:
	setvar VAR_SPECIAL_x8007, 0
	callstd std_nurse_joy
	end

scr_seq_T10R0101_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	callstd std_mart_intro
	holdmsg
	setvar VAR_SPECIAL_x8004, 13
	callstd std_special_mart
	releaseall
	end

scr_seq_T10R0101_007:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 7
	touchscreen_menu_hide
_02CD:
	menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
	menu_item_add 8, 255, 0
	menu_item_add 9, 255, 1
	menu_item_add 10, 255, 2
	menu_exec
	switch VAR_SPECIAL_RESULT
	case 0, _0317
	case 1, _0456
	goto _058C

	.byte 0x02, 0x00
_0317:
	compare VAR_UNK_40E6, 0
	goto_if_eq _037A
	npc_msg 11
	menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
	menu_item_add 12, 255, 0
	menu_item_add 13, 255, 1
	menu_item_add 14, 255, 2
	menu_exec
	switch VAR_SPECIAL_RESULT
	case 0, _037A
	case 1, _03F1
	goto _0371

	.byte 0x02
	.byte 0x00
_0371:
	npc_msg 7
	goto _02CD

_037A:
	npc_msg 15
	menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
	menu_item_add 16, 255, 0
	menu_item_add 17, 255, 1
	menu_item_add 18, 255, 2
	menu_item_add 19, 255, 3
	menu_item_add 26, 255, 4
	menu_exec
	compare VAR_SPECIAL_RESULT, 4
	goto_if_eq _03CF
	closemsg
	view_rankings RANKINGS_RECORD_BATTLE_TOWER_WIFI_WINS, VAR_SPECIAL_RESULT
	npc_msg 7
	touchscreen_menu_hide
	goto _02CD

_03CF:
	compare VAR_UNK_40E6, 0
	goto_if_ne _03EB
	npc_msg 7
	goto _02CD

	.byte 0x16, 0x00, 0x06, 0x00, 0x00, 0x00
_03EB:
	goto _0317

_03F1:
	npc_msg 15
	menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
	menu_item_add 20, 255, 0
	menu_item_add 21, 255, 1
	menu_item_add 22, 255, 2
	menu_item_add 23, 255, 3
	menu_item_add 24, 255, 4
	menu_item_add 25, 255, 5
	menu_item_add 26, 255, 6
	menu_exec
	compare VAR_SPECIAL_RESULT, 6
	goto_if_eq _03CF
	closemsg
	view_rankings RANKINGS_RECORD_BATTLE_TOWER_MULTI_COMM_WINS, VAR_SPECIAL_RESULT
	npc_msg 7
	touchscreen_menu_hide
	goto _02CD

_0456:
	compare VAR_UNK_40E6, 0
	goto_if_eq _04B0
	npc_msg 11
	menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
	menu_item_add 12, 255, 0
	menu_item_add 13, 255, 1
	menu_item_add 14, 255, 2
	menu_exec
	switch VAR_SPECIAL_RESULT
	case 0, _04B0
	case 1, _0527
	goto _02CD

	.byte 0x02, 0x00
_04B0:
	npc_msg 15
	menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
	menu_item_add 16, 255, 0
	menu_item_add 17, 255, 1
	menu_item_add 18, 255, 2
	menu_item_add 19, 255, 3
	menu_item_add 26, 255, 4
	menu_exec
	compare VAR_SPECIAL_RESULT, 4
	goto_if_eq _0505
	closemsg
	view_rankings RANKINGS_RECORD_BATTLE_TOWER_DOUBLE_WINS, VAR_SPECIAL_RESULT
	npc_msg 7
	touchscreen_menu_hide
	goto _02CD

_0505:
	compare VAR_UNK_40E6, 0
	goto_if_ne _0521
	npc_msg 7
	goto _02CD

	.byte 0x16, 0x00, 0x06, 0x00, 0x00
	.byte 0x00
_0521:
	goto _0456

_0527:
	npc_msg 15
	menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
	menu_item_add 20, 255, 0
	menu_item_add 21, 255, 1
	menu_item_add 22, 255, 2
	menu_item_add 23, 255, 3
	menu_item_add 24, 255, 4
	menu_item_add 25, 255, 5
	menu_item_add 26, 255, 6
	menu_exec
	compare VAR_SPECIAL_RESULT, 6
	goto_if_eq _0505
	closemsg
	view_rankings RANKINGS_RECORD_BATTLE_TOWER_SINGLE_WINS, VAR_SPECIAL_RESULT
	npc_msg 7
	touchscreen_menu_hide
	goto _02CD

_058C:
	touchscreen_menu_show
	closemsg
	releaseall
	end
	.balign 4
