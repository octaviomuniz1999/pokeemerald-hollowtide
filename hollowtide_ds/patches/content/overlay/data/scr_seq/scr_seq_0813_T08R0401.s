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

.include "data/scr_seq/include/event_T08R0401.inc"


// text archive to grab from: 517.txt

// Hollowtide (02/12, Horizon etapa 3): a casa R0401 de Fuchsia = a casa 3 de Horizon (GBA MossdeepCity_House3): o
// pescador da SUPER ROD, com as falas do GBA. Sem flag nova (o conjunto acabou): ele confere se a vara ja esta na
// bolsa (hasitem). Textos no banco 517 (0-4); o garoto de Fuchsia sai.

.data


scrdef scr_seq_T08R0401_000
scrdef scr_seq_T08R0401_001
scrdef_end

scr_seq_T08R0401_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	hasitem ITEM_SUPER_ROD, 1, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_JaTem
	npc_msg 0
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _HT_NaoQuer
	buffer_players_name 0
	npc_msg 1
	wait_button
	closemsg
	setvar VAR_SPECIAL_x8004, ITEM_SUPER_ROD
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

_HT_NaoQuer:
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

_HT_JaTem:
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

scr_seq_T08R0401_001:
	simple_npc_msg 1
	end
	.balign 4
