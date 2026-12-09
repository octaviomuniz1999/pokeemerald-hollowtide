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

.include "data/scr_seq/include/event_D35R0104.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (09/12, Tidemouth etapa 2): Rocket Hideout B3F de Mahogany = nucleo do complexo oceanico da Team Palm
// (PalmOceanComplexCore). O escritorio do chefe do HGSS e a sala do Abelf: o Abelf (Palm204_Abelf, treinador 406,
// falas no Trainers.c) no lugar do Giovanni, com visao, some com FLAG_HT_TIDEMOUTH_COMPLEX_DONE; a Nami (Palm204_Nami,
// script 001) ao lado dele. O console principal (Palm204_Console, script 002) e o computador da parede de cima: depois
// do Abelf, desliga o sistema, marca FLAG_HT_TIDEMOUTH_COMPLEX_DONE e a Nami entrega o HM03 Surf
// (FLAG_HT_RECEIVED_SURF; Palm204_GiveSurf). O monitor (Palm204_Monitor, script 003) e o computador ao lado. Os
// cientistas, os recrutas, o Petrel, o rival, o Lance e os itens do HGSS saem. Textos no banco 114.

// text archive to grab from: 114.txt

.data

scrdef scr_seq_D35R0104_000
scrdef scr_seq_D35R0104_001
scrdef scr_seq_D35R0104_002
scrdef scr_seq_D35R0104_003
scrdef scr_seq_D35R0104_004
scrdef scr_seq_D35R0104_005
scrdef scr_seq_D35R0104_006
scrdef scr_seq_D35R0104_007
scrdef scr_seq_D35R0104_008
scrdef scr_seq_D35R0104_009
scrdef_end

// a Nami (Palm204_Nami)
scr_seq_D35R0104_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	buffer_players_name 0
	goto_if_set FLAG_HT_TIDEMOUTH_COMPLEX_DONE, _HT_NamiDone
	goto_if_defeated 406, _HT_NamiConsole
	npc_msg 0
	wait_button
	goto _HT_Close

_HT_NamiConsole:
	npc_msg 1
	wait_button
	goto _HT_Close

_HT_NamiDone:
	npc_msg 2
	wait_button
	call _HT_GiveSurf
	goto _HT_Close

// o console principal (Palm204_Console)
scr_seq_D35R0104_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_TIDEMOUTH_COMPLEX_DONE, _HT_ConsoleOff
	goto_if_not_defeated 406, _HT_ConsoleGuarded
	npc_msg 4
	yesno VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_Close
	play_se SEQ_SE_DP_PC_LOGOFF
	npc_msg 5
	wait_button
	setflag FLAG_HT_TIDEMOUTH_COMPLEX_DONE
	play_se SEQ_SE_DP_PINPON
	npc_msg 6
	wait_button
	buffer_players_name 0
	npc_msg 2
	wait_button
	call _HT_GiveSurf
	goto _HT_Close

_HT_ConsoleOff:
	npc_msg 7
	wait_button
	goto _HT_Close

_HT_ConsoleGuarded:
	npc_msg 3
	wait_button
	goto _HT_Close

// o monitor (Palm204_Monitor)
scr_seq_D35R0104_003:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 8
	wait_button
_HT_Close:
	closemsg
	releaseall
	end

// Palm204_GiveSurf: a Nami entrega o HM03 uma vez
_HT_GiveSurf:
	goto_if_set FLAG_HT_RECEIVED_SURF, _HT_GiveSurfEnd
	npc_msg 9
	wait_button
	closemsg
	setvar VAR_SPECIAL_x8004, ITEM_HM03
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	setflag FLAG_HT_RECEIVED_SURF
	npc_msg 10
	wait_button
_HT_GiveSurfEnd:
	return

// sem uso: os scripts do HGSS (Petrel, Giovanni, Murkrow, senhas)
scr_seq_D35R0104_000:
scr_seq_D35R0104_004:
scr_seq_D35R0104_005:
scr_seq_D35R0104_006:
scr_seq_D35R0104_007:
scr_seq_D35R0104_008:
scr_seq_D35R0104_009:
	end
	.balign 4
