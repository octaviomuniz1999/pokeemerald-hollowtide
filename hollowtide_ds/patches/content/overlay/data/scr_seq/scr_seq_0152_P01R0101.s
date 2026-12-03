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

.include "data/scr_seq/include/event_P01R0101.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (03/12, Voltara etapa 4): o terminal do porto de Olivine vira a estacao de Voltara (PalmStationVoltara
// do GBA). O atendente fica na frente da porta de embarque: antes do Data Center os trens estao suspensos; depois de
// FLAG_HT_VOLTARA_DONE ele oferece Ferralia e Tradepost, um de cada vez, como o Palm250_VoltClerk. O funcionario fica
// na frente da outra porta (so plataforma) e os dois viajantes ficam parados. Textos no banco 255.


// text archive to grab from: 255.txt

.data


scrdef scr_seq_P01R0101_000
scrdef scr_seq_P01R0101_001
scrdef scr_seq_P01R0101_002
scrdef scr_seq_P01R0101_003
scrdef scr_seq_P01R0101_004
scrdef_end

// atendente (Palm250_VoltClerk)
scr_seq_P01R0101_000:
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
	npc_msg 1
	wait_button
	npc_msg 2
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_VaiFerralia
	npc_msg 3
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_VaiTradepost
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

_HT_VaiFerralia:
	call _HT_Embarque
	warp MAP_T25R0501, 0, 6, 9, DIR_NORTH
	goto _HT_Chegada

_HT_VaiTradepost:
	call _HT_Embarque
	warp MAP_T11R0601, 0, 14, 10, DIR_NORTH
	goto _HT_Chegada

// embarque: a fala, a tela escurece e o sinal da estacao (no GBA, o som do trem e o "ding dong")
_HT_Embarque:
	npc_msg 5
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

// funcionario na frente da porta das plataformas (Palm250_Staff)
scr_seq_P01R0101_001:
	simple_npc_msg 6
	end

scr_seq_P01R0101_002:
	end

// viajantes (Palm250_VoltTraveler e Palm250_VoltTraveler2)
scr_seq_P01R0101_003:
	simple_npc_msg 7
	end

scr_seq_P01R0101_004:
	simple_npc_msg 8
	end
	.balign 4
