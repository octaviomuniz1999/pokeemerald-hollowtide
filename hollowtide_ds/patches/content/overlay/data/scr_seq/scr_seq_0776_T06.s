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

.include "data/scr_seq/include/event_T06.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (30/11): Tradepost (PalmTradepost do GBA) no header de Vermilion. Script novo inteiro: Wen e a
// licenca de carga (FLAG_HT_TRADEPOST_*), o operador da estacao, os NPCs, as placas, o portao norte (Route 5) e as
// quatro trocas (vagas 0-3 do a/1/1/2, trades.json). Textos no banco 483 (hollowtide_ds/data/texts.json); objetos e
// posicoes na zona 051_T06 (eventos_gba.py, 0724).

// text archive to grab from: 483.txt

.data

scrdef scr_seq_T06_000
scrdef scr_seq_T06_001
scrdef scr_seq_T06_002
scrdef scr_seq_T06_003
scrdef scr_seq_T06_004
scrdef scr_seq_T06_005
scrdef scr_seq_T06_006
scrdef scr_seq_T06_007
scrdef scr_seq_T06_008
scrdef scr_seq_T06_009
scrdef scr_seq_T06_010
scrdef scr_seq_T06_011
scrdef scr_seq_T06_012
scrdef scr_seq_T06_013
scrdef scr_seq_T06_014
scrdef scr_seq_T06_015
scrdef scr_seq_T06_016
scrdef scr_seq_T06_017
scrdef_end

// Wen, chefe da Associacao (Palm111_Wen)
scr_seq_T06_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_TRADEPOST_DONE, _HT_WenDone
	goto_if_set FLAG_HT_TRADEPOST_PERMIT, _HT_WenResolve
	npc_msg 0
	wait_button
	closemsg
	setflag FLAG_HT_TRADEPOST_WEN_ASKED
	releaseall
	end

_HT_WenResolve:
	npc_msg 1
	wait_button
	closemsg
	apply_movement obj_T06_follower_mon_static_machop, _HT_MessengerLeaves
	wait_movement
	hide_person obj_T06_follower_mon_static_machop
	hide_person obj_T06_breakrock
	setflag FLAG_HT_TRADEPOST_DONE
	npc_msg 2
	wait_button
	closemsg
	setvar VAR_SPECIAL_x8004, ITEM_AMULET_COIN
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	closemsg
	releaseall
	end

_HT_WenDone:
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

// operador da estacao (Palm111_StationOperator): a licenca de carga original
scr_seq_T06_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_TRADEPOST_PERMIT, _HT_OperatorAfter
	goto_if_unset FLAG_HT_TRADEPOST_WEN_ASKED, _HT_OperatorIdle
	npc_msg 5
	wait_button
	buffer_players_name 0
	play_fanfare SEQ_ME_KEYITEM
	npc_msg 6
	wait_fanfare
	wait_button
	setflag FLAG_HT_TRADEPOST_PERMIT
_HT_OperatorAfter:
	npc_msg 7
	wait_button
	closemsg
	releaseall
	end

_HT_OperatorIdle:
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

// fruteira (Palm111_FruitSeller): a fala muda depois da licenca
scr_seq_T06_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_TRADEPOST_DONE, _HT_FruitHappy
	npc_msg 8
	wait_button
	closemsg
	releaseall
	end

_HT_FruitHappy:
	npc_msg 9
	wait_button
	closemsg
	releaseall
	end

// mensageira da Team Palm (Palm111_PalmMessenger)
scr_seq_T06_003:
	simple_npc_msg 10
	end

// carregador (Palm111_Porter)
scr_seq_T06_004:
	simple_npc_msg 11
	end

// placa da cidade (Palm111_TownSign)
scr_seq_T06_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 14
	wait_button
	closemsg
	releaseall
	end

// placa da Associacao (Palm111_AssociationSign)
scr_seq_T06_006:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 15
	wait_button
	closemsg
	releaseall
	end

// placa da estacao (Palm111_StationSign)
scr_seq_T06_007:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 16
	wait_button
	closemsg
	releaseall
	end

// placa do norte (Palm111_NorthSign)
scr_seq_T06_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 17
	wait_button
	closemsg
	releaseall
	end

// placa do quiosque (Palm111_KioskSign)
scr_seq_T06_009:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 18
	wait_button
	closemsg
	releaseall
	end

// marinheiro do cais (Palm111_DockSailor)
scr_seq_T06_010:
	simple_npc_msg 12
	end

// portao norte (Palm121_NorthGate): fechado ate a licenca; a Route 5 ainda nao existe (alem do portao, arvores)
scr_seq_T06_011:
	goto_if_set FLAG_HT_TRADEPOST_DONE, _HT_NorthOk
	lockall
	npc_msg 20
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
_HT_NorthOk:
	end

// operario do norte (Palm111_NorthWorker)
scr_seq_T06_012:
	simple_npc_msg 13
	end

// porta trancada (Palm280_DoorLocked)
scr_seq_T06_013:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 19
	wait_button
	closemsg
	releaseall
	end

// troca: KADABRA (Palm261_TradeKadabra), vaga 0
scr_seq_T06_014:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_TRADE_VIOLET_CITY_BELLSPROUT_ONIX, _HT_Troca14Feita
	npc_msg 21
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _HT_Troca14Nao
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	scrcmd_566
	get_party_selection VAR_SPECIAL_RESULT
	restore_overworld
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	compare VAR_SPECIAL_RESULT, 255
	goto_if_eq _HT_Troca14Nao
	load_npc_trade 0
	copyvar VAR_SPECIAL_x8004, VAR_SPECIAL_RESULT
	get_partymon_species VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	npc_trade_get_req_species VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_x8005, VAR_SPECIAL_RESULT
	goto_if_ne _HT_Troca14Errado
	npc_trade_exec VAR_SPECIAL_x8004
	npc_trade_end
	setflag FLAG_TRADE_VIOLET_CITY_BELLSPROUT_ONIX
	npc_msg 22
	wait_button
	closemsg
	releaseall
	end

_HT_Troca14Errado:
	npc_trade_end
	npc_msg 25
	wait_button
	closemsg
	releaseall
	end

_HT_Troca14Nao:
	npc_msg 23
	wait_button
	closemsg
	releaseall
	end

_HT_Troca14Feita:
	npc_msg 24
	wait_button
	closemsg
	releaseall
	end

// troca: MACHOKE (Palm261_TradeMachoke), vaga 1
scr_seq_T06_015:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_TRADE_GOLDENROD_CITY_DROWZEE_MACHOP, _HT_Troca15Feita
	npc_msg 26
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _HT_Troca15Nao
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	scrcmd_566
	get_party_selection VAR_SPECIAL_RESULT
	restore_overworld
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	compare VAR_SPECIAL_RESULT, 255
	goto_if_eq _HT_Troca15Nao
	load_npc_trade 1
	copyvar VAR_SPECIAL_x8004, VAR_SPECIAL_RESULT
	get_partymon_species VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	npc_trade_get_req_species VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_x8005, VAR_SPECIAL_RESULT
	goto_if_ne _HT_Troca15Errado
	npc_trade_exec VAR_SPECIAL_x8004
	npc_trade_end
	setflag FLAG_TRADE_GOLDENROD_CITY_DROWZEE_MACHOP
	npc_msg 27
	wait_button
	closemsg
	releaseall
	end

_HT_Troca15Errado:
	npc_trade_end
	npc_msg 30
	wait_button
	closemsg
	releaseall
	end

_HT_Troca15Nao:
	npc_msg 28
	wait_button
	closemsg
	releaseall
	end

_HT_Troca15Feita:
	npc_msg 29
	wait_button
	closemsg
	releaseall
	end

// troca: GRAVELER (Palm261_TradeGraveler), vaga 2
scr_seq_T06_016:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_TRADE_OLIVINE_CITY_KRABBY_VOLTORB, _HT_Troca16Feita
	npc_msg 31
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _HT_Troca16Nao
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	scrcmd_566
	get_party_selection VAR_SPECIAL_RESULT
	restore_overworld
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	compare VAR_SPECIAL_RESULT, 255
	goto_if_eq _HT_Troca16Nao
	load_npc_trade 2
	copyvar VAR_SPECIAL_x8004, VAR_SPECIAL_RESULT
	get_partymon_species VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	npc_trade_get_req_species VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_x8005, VAR_SPECIAL_RESULT
	goto_if_ne _HT_Troca16Errado
	npc_trade_exec VAR_SPECIAL_x8004
	npc_trade_end
	setflag FLAG_TRADE_OLIVINE_CITY_KRABBY_VOLTORB
	npc_msg 32
	wait_button
	closemsg
	releaseall
	end

_HT_Troca16Errado:
	npc_trade_end
	npc_msg 35
	wait_button
	closemsg
	releaseall
	end

_HT_Troca16Nao:
	npc_msg 33
	wait_button
	closemsg
	releaseall
	end

_HT_Troca16Feita:
	npc_msg 34
	wait_button
	closemsg
	releaseall
	end

// troca: HAUNTER (Palm261_TradeHaunter), vaga 3
scr_seq_T06_017:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_TRADE_BLACKTHORN_CITY_DRAGONAIR_DODRIO, _HT_Troca17Feita
	npc_msg 36
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _HT_Troca17Nao
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	scrcmd_566
	get_party_selection VAR_SPECIAL_RESULT
	restore_overworld
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	compare VAR_SPECIAL_RESULT, 255
	goto_if_eq _HT_Troca17Nao
	load_npc_trade 3
	copyvar VAR_SPECIAL_x8004, VAR_SPECIAL_RESULT
	get_partymon_species VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	npc_trade_get_req_species VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_x8005, VAR_SPECIAL_RESULT
	goto_if_ne _HT_Troca17Errado
	npc_trade_exec VAR_SPECIAL_x8004
	npc_trade_end
	setflag FLAG_TRADE_BLACKTHORN_CITY_DRAGONAIR_DODRIO
	npc_msg 37
	wait_button
	closemsg
	releaseall
	end

_HT_Troca17Errado:
	npc_trade_end
	npc_msg 40
	wait_button
	closemsg
	releaseall
	end

_HT_Troca17Nao:
	npc_msg 38
	wait_button
	closemsg
	releaseall
	end

_HT_Troca17Feita:
	npc_msg 39
	wait_button
	closemsg
	releaseall
	end

	.balign 4
_HT_MessengerLeaves:
	step MOVEMENT_STEP_RIGHT, 2
	step MOVEMENT_STEP_UP, 3
	step_end
	.balign 4
_HT_StepDown:
	step MOVEMENT_STEP_DOWN, 1
	step_end
	.balign 4
