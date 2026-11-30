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

.include "data/scr_seq/include/event_T06R0101.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (30/11): casa de Tradepost (VerdanturfTown_House no GBA): a dona do salao da o FURFROU depois da licenca
// de carga (Palm260_GiftFurfrou; antes, a fala da Liga) e a moradora fala da Liga. Textos no banco 487.

// text archive to grab from: 487.txt

.data

scrdef scr_seq_T06R0101_000
scrdef scr_seq_T06R0101_001
scrdef_end

scr_seq_T06R0101_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_GIFT_FURFROU, _HT_FurfrouAfter
	goto_if_unset FLAG_HT_TRADEPOST_DONE, _HT_FurfrouBefore
	npc_msg 2
	wait_button
	get_party_count VAR_SPECIAL_x8005
	compare VAR_SPECIAL_x8005, 6
	goto_if_eq _HT_FurfrouFull
	give_mon SPECIES_FURFROU, 27, 0, 0, 0, VAR_SPECIAL_RESULT
	setflag FLAG_HT_GIFT_FURFROU
	buffer_players_name 0
	npc_msg 3
	play_fanfare SEQ_ME_POKEGET
	wait_fanfare
	npc_msg 4
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _HT_FurfrouNoNick
	closemsg
	setvar VAR_TEMP_x4000, 0
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	nickname_input VAR_SPECIAL_x8005, VAR_TEMP_x4000
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
_HT_FurfrouNoNick:
	touchscreen_menu_show
_HT_FurfrouAfter:
	npc_msg 6
	wait_button
	closemsg
	releaseall
	end

_HT_FurfrouBefore:
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

_HT_FurfrouFull:
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end

scr_seq_T06R0101_001:
	simple_npc_msg 1
	end
	.balign 4
