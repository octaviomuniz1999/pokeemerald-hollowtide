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

.include "data/scr_seq/include/event_T25R0501.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (25/11): estacao de Ferralia com os NPCs do GBA (PalmStationFerralia): o guarda e o atendente
// (trens suspensos ate Voltara; a catraca do Magnet Train fica atras dele), o funcionario do PORYGON (presente
// depois da insignia do Vessel) e os dois viajantes. Textos no banco 587 (hollowtide_ds/data/texts.json).
// (03/12, Voltara etapa 4) depois de FLAG_HT_VOLTARA_DONE o atendente vende as viagens para Voltara e Tradepost.


// text archive to grab from: 587.txt

.data


scrdef scr_seq_T25R0501_000
scrdef scr_seq_T25R0501_001
scrdef scr_seq_T25R0501_002
scrdef scr_seq_T25R0501_003
scrdef scr_seq_T25R0501_004
scrdef scr_seq_T25R0501_005
scrdef scr_seq_T25R0501_006
scrdef scr_seq_T25R0501_007
scrdef scr_seq_T25R0501_008
scrdef scr_seq_T25R0501_009
scrdef scr_seq_T25R0501_010
scrdef_end

scr_seq_T25R0501_006:
	scrcmd_582 MAP_T25, 214, 470   // ponto de saida especial: a frente da estacao de Ferralia (era Goldenrod)
	goto_if_set FLAG_RESTORED_POWER, _0037
	end

_0037:
	setvar VAR_UNK_410B, 0
	end

scr_seq_T25R0501_005:
	goto_if_set FLAG_RESTORED_POWER, _004C
	end

_004C:
	move_person_facing obj_T25R0501_policeman, 4, 0, 6, DIR_EAST
	end

// atendente (Palm250_FerrClerk): trens suspensos ate o Data Center; depois de FLAG_HT_VOLTARA_DONE (Voltara etapa
// 4, 03/12) oferece Voltara e Tradepost, um de cada vez, como no GBA
scr_seq_T25R0501_000:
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
	npc_msg 11
	wait_button
	npc_msg 12
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_VaiVoltara
	npc_msg 13
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_VaiTradepost
	npc_msg 14
	wait_button
	closemsg
	releaseall
	end

_HT_VaiVoltara:
	call _HT_Embarque
	warp MAP_P01R0101, 0, 7, 4, DIR_NORTH
	goto _HT_Chegada

_HT_VaiTradepost:
	call _HT_Embarque
	warp MAP_T11R0601, 0, 14, 10, DIR_NORTH
	goto _HT_Chegada

_HT_Embarque:
	npc_msg 15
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

scr_seq_T25R0501_001:
	scrcmd_609
	lockall
	apply_movement obj_player, _013C
	wait_movement
	// catraca: os trens de Lunia estao suspensos (sem passe do Magnet Train); fala de staff do GBA e volta
	npc_msg 1
	wait_button
	closemsg
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	apply_movement obj_player, _0144
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	releaseall
	end

	.byte 0x00, 0x00
	.balign 4
_013C:

	step 34, 1
	step_end
	.balign 4
_0144:

	step 13, 2
	step_end
scr_seq_T25R0501_007:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 9
	wait_button
	closemsg
	releaseall
	end

scr_seq_T25R0501_002:
	end

scr_seq_T25R0501_003:
	end

scr_seq_T25R0501_004:
	end

// funcionario do PORYGON (Palm260_GiftPorygon do GBA): so depois da insignia do Vessel
scr_seq_T25R0501_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_GIFT_PORYGON, _HT_PorygonAfter
	goto_if_unset FLAG_HT_DEFEATED_VESSEL, _HT_PorygonBefore
	npc_msg 6
	wait_button
	get_party_count VAR_SPECIAL_x8005
	compare VAR_SPECIAL_x8005, 6
	goto_if_eq _HT_PorygonFull
	give_mon SPECIES_PORYGON, 24, 0, 0, 0, VAR_SPECIAL_RESULT
	setflag FLAG_HT_GIFT_PORYGON
	buffer_players_name 0
	npc_msg 4
	play_fanfare SEQ_ME_POKEGET
	wait_fanfare
	npc_msg 5
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _HT_PorygonNoNick
	closemsg
	setvar VAR_TEMP_x4000, 0
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	nickname_input VAR_SPECIAL_x8005, VAR_TEMP_x4000
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
_HT_PorygonNoNick:
	touchscreen_menu_show
_HT_PorygonAfter:
	npc_msg 8
	wait_button
	closemsg
	releaseall
	end

_HT_PorygonBefore:
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

_HT_PorygonFull:
	npc_msg 7
	wait_button
	closemsg
	releaseall
	end

scr_seq_T25R0501_009:
	simple_npc_msg 2
	end

scr_seq_T25R0501_010:
	simple_npc_msg 3
	end
	.balign 4
