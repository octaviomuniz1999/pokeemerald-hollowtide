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

.include "data/scr_seq/include/event_T11R0601.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (03/12, Voltara etapa 4): a estacao de Saffron e a de Tradepost (PalmStationTradepost); so o atendente
// muda (os trens de Lunia). O resto e o script do HGSS, com as falas do banco 535 trocadas pelas do GBA.


// text archive to grab from: 535.txt

.data


scrdef scr_seq_T11R0601_000
scrdef scr_seq_T11R0601_001
scrdef scr_seq_T11R0601_002
scrdef scr_seq_T11R0601_003
scrdef scr_seq_T11R0601_004
scrdef scr_seq_T11R0601_005
scrdef scr_seq_T11R0601_006
scrdef scr_seq_T11R0601_007
scrdef scr_seq_T11R0601_008
scrdef_end

scr_seq_T11R0601_006:
	scrcmd_582 MAP_T06, 79, 488   // ponto de saida especial: a frente da estacao de Tradepost (era a de Saffron)
	goto_if_set FLAG_RESTORED_POWER, _003F
	goto _0045

_003F:
	setvar VAR_UNK_411D, 0
_0045:
	setflag FLAG_UNK_2F7
	check_registered_phone_number PHONE_CONTACT_LT__SURGE, VAR_TEMP_x4001
	compare VAR_TEMP_x4001, 0
	goto_if_eq _007E
	get_phone_book_rematch PHONE_CONTACT_LT__SURGE, VAR_TEMP_x4001
	compare VAR_TEMP_x4001, 0
	goto_if_ne _007E
	goto_if_set FLAG_TRADE_LT_SURGE_PIKACHU, _007E
	clearflag FLAG_UNK_2F7
_007E:
	end

scr_seq_T11R0601_005:
	goto_if_set FLAG_RESTORED_POWER, _008D
	end

_008D:
	move_person_facing obj_T11R0601_policeman, 12, 0, 7, DIR_EAST
	end

// atendente na frente da catraca (Palm250_TradClerk): trens suspensos ate o Data Center; depois de
// FLAG_HT_VOLTARA_DONE oferece Voltara e Ferralia, um de cada vez, como no GBA (a fala e o passo para o lado do
// guarda do HGSS, com FLAG_RESTORED_POWER, saem)
scr_seq_T11R0601_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_VOLTARA_DONE, _HT_Trem
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

_HT_Trem:
	npc_msg 20
	wait_button
	npc_msg 21
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_VaiVoltara
	npc_msg 22
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_VaiFerralia
	npc_msg 23
	wait_button
	closemsg
	releaseall
	end

_HT_VaiVoltara:
	call _HT_Embarque
	warp MAP_P01R0101, 0, 7, 4, DIR_NORTH
	goto _HT_Chegada

_HT_VaiFerralia:
	call _HT_Embarque
	warp MAP_T25R0501, 0, 6, 9, DIR_NORTH
	goto _HT_Chegada

_HT_Embarque:
	npc_msg 24
	wait_button
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	play_se SEQ_SE_DP_PINPON
	wait_se SEQ_SE_DP_PINPON
	return

_HT_Chegada:
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	releaseall
	end

	.balign 4
scr_seq_T11R0601_004:
	scrcmd_609
	lockall
	apply_movement obj_player, _017C
	wait_movement
	goto_if_set FLAG_UNK_123, _0158
	npc_msg 1
	closemsg
	setflag FLAG_UNK_123
_0116:
	wait 50, VAR_SPECIAL_x8004
	hasitem ITEM_PASS, 1, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ge _0163
	npc_msg 2
	closemsg
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	apply_movement obj_player, _0184
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	releaseall
	end

_0158:
	npc_msg 3
	closemsg
	goto _0116

_0163:
	npc_msg 4
	wait_button
	closemsg
	setvar VAR_UNK_411D, 1
	setvar VAR_UNK_411F, 1
	releaseall
	end

	.byte 0x00, 0x00
	.balign 4
_017C:

	step 34, 1
	step_end
	.balign 4
_0184:

	step 13, 2
	step_end
scr_seq_T11R0601_007:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 12
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _024F
	npc_msg 14
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	scrcmd_566
	get_party_selection VAR_SPECIAL_RESULT
	restore_overworld
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	compare VAR_SPECIAL_RESULT, 255
	goto_if_eq _024F
	load_npc_trade 10
	copyvar VAR_SPECIAL_x8004, VAR_SPECIAL_RESULT
	get_partymon_species VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	npc_trade_get_req_species VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_x8005, VAR_SPECIAL_RESULT
	goto_if_ne _0242
	npc_trade_exec VAR_SPECIAL_x8004
	npc_trade_end
	setflag FLAG_TRADE_LT_SURGE_PIKACHU
	npc_msg 16
	closemsg
	get_player_facing VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _022C
	apply_movement obj_T11R0601_gsleader9, _025C
	goto _0234

_022C:
	apply_movement obj_T11R0601_gsleader9, _0268
_0234:
	wait_movement
	hide_person obj_T11R0601_gsleader9
	setflag FLAG_UNK_2F7
	releaseall
	end

_0242:
	npc_trade_end
	npc_msg 17
	wait_button
	closemsg
	releaseall
	end

_024F:
	npc_msg 15
	wait_button
	closemsg
	releaseall
	end

	.byte 0x00, 0x00
	.balign 4
_025C:

	step 78, 5
	step 77, 10
	step_end
	.balign 4
_0268:

	step 77, 10
	step_end
scr_seq_T11R0601_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_RESTORED_POWER, _028E
	npc_msg 8
	wait_button
	closemsg
	releaseall
	end

_028E:
	npc_msg 9
	wait_button
	closemsg
	releaseall
	end

scr_seq_T11R0601_002:
	simple_npc_msg 10
	end

scr_seq_T11R0601_003:
	simple_npc_msg 11
	end

scr_seq_T11R0601_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 18
	wait_button
	closemsg
	releaseall
	end
	.balign 4
