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
.include "data/scr_seq/include/event_T11R0702.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (03/12, Voltara etapa 2): 2o andar da Silph Co. de Saffron = Data Center 2F (PalmDataCenter2F). O Vega
// (Palm193_Vega, treinador 475, falas no Trainers.c) e objeto com visao; enquanto ele nao perde, os reles ficam de
// guarda. Os tres reles (Palm193_Relay1-3) sao as maquinas da parede; desligados os tres, FLAG_HT_VOLTARA_DONE (a
// energia volta a Voltara e o Hoc vai para o ginasio). O log (Palm193_Log) e o console da direita. O ROTOM
// (Palm260_GiftRotom) e o aparelho do HGSS na posicao do forno: preso ate os reles apagarem, depois vem com o jogador
// e o aparelho some (FLAG_HT_GIFT_ROTOM). Os outros aparelhos e o bebe do HGSS saem. Textos no banco 538.

// text archive to grab from: 538.txt

.data

scrdef scr_seq_T11R0702_000
scrdef scr_seq_T11R0702_001
scrdef scr_seq_T11R0702_002
scrdef scr_seq_T11R0702_003
scrdef scr_seq_T11R0702_004
scrdef scr_seq_T11R0702_005
scrdef scr_seq_T11R0702_006
scrdef scr_seq_T11R0702_007
scrdef_end

// rele 1 (Palm193_Relay1)
scr_seq_T11R0702_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_VOLTARA_RELAY_1, _HT_RelayOff
	goto_if_not_defeated 475, _HT_RelayGuarded
	npc_msg 1
	yesno VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_Close
	setflag FLAG_HT_VOLTARA_RELAY_1
	goto _HT_RelayDown

// rele 2 (Palm193_Relay2)
scr_seq_T11R0702_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_VOLTARA_RELAY_2, _HT_RelayOff
	goto_if_not_defeated 475, _HT_RelayGuarded
	npc_msg 1
	yesno VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_Close
	setflag FLAG_HT_VOLTARA_RELAY_2
	goto _HT_RelayDown

// rele 3 (Palm193_Relay3)
scr_seq_T11R0702_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_VOLTARA_RELAY_3, _HT_RelayOff
	goto_if_not_defeated 475, _HT_RelayGuarded
	npc_msg 1
	yesno VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_Close
	setflag FLAG_HT_VOLTARA_RELAY_3
	goto _HT_RelayDown

// Palm193_CheckDone: com os tres apagados, a energia volta
_HT_RelayDown:
	play_se SEQ_SE_DP_PC_LOGOFF
	npc_msg 2
	wait_button
	goto_if_unset FLAG_HT_VOLTARA_RELAY_1, _HT_Close
	goto_if_unset FLAG_HT_VOLTARA_RELAY_2, _HT_Close
	goto_if_unset FLAG_HT_VOLTARA_RELAY_3, _HT_Close
	setflag FLAG_HT_VOLTARA_DONE
	play_se SEQ_SE_DP_PINPON
	npc_msg 4
	wait_button
	goto _HT_Close

_HT_RelayOff:
	npc_msg 3
	wait_button
	goto _HT_Close

_HT_RelayGuarded:
	npc_msg 0
	wait_button
_HT_Close:
	closemsg
	releaseall
	end

// o log (Palm193_Log)
scr_seq_T11R0702_003:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end

// ROTOM (Palm260_GiftRotom): preso ate os reles apagarem; equipe cheia, ele espera
scr_seq_T11R0702_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_GIFT_ROTOM, _HT_RotomAfter
	goto_if_unset FLAG_HT_VOLTARA_DONE, _HT_RotomBefore
	npc_msg 7
	wait_button
	get_party_count VAR_SPECIAL_x8005
	compare VAR_SPECIAL_x8005, 6
	goto_if_eq _HT_RotomFull
	give_mon SPECIES_ROTOM, 40, 0, 0, 0, VAR_SPECIAL_RESULT
	setflag FLAG_HT_GIFT_ROTOM
	buffer_players_name 0
	npc_msg 8
	play_fanfare SEQ_ME_POKEGET
	wait_fanfare
	npc_msg 9
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _HT_RotomNoNick
	closemsg
	setvar VAR_TEMP_x4000, 0
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	nickname_input VAR_SPECIAL_x8005, VAR_TEMP_x4000
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
_HT_RotomNoNick:
	touchscreen_menu_show
	npc_msg 11
	wait_button
	closemsg
	hide_person 0
	releaseall
	end

_HT_RotomAfter:
	npc_msg 11
	wait_button
	goto _HT_Close

_HT_RotomBefore:
	npc_msg 6
	wait_button
	goto _HT_Close

_HT_RotomFull:
	npc_msg 10
	wait_button
	goto _HT_Close

// sem uso: os aparelhos, o bebe e as placas dos aparelhos do HGSS saem
scr_seq_T11R0702_005:
scr_seq_T11R0702_006:
scr_seq_T11R0702_007:
	end
	.balign 4
