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
.include "data/scr_seq/include/event_D35R0102.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (01/12, Horizon etapa 2): o Rocket Hideout B1F (Mahogany) = a estacao de controle do lago de Horizon
// (PALM_LAKE_STATION). O evento do GBA: a Chelsia fica na entrada; tres recrutas da Team Palm; tres amplificadores
// (Sim/Nao) e os POKEMON presos em redes; com tudo desligado e solto, o terminal mostra o registro e o lago volta
// (FLAG_HT_HORIZON_DONE). O PIPLUP e o LOTAD ficam de fora (o HGSS nao tem sprite parado deles): o terminal pede os
// dois que ficam (MARILL e PSYDUCK). O alarme das estatuas de Persian, o piso eletrico e os objetos do HGSS saem.
// Textos no banco 112.

// text archive to grab from: 112.txt

.data

scrdef scr_seq_D35R0102_000
scrdef scr_seq_D35R0102_001
scrdef scr_seq_D35R0102_002
scrdef scr_seq_D35R0102_003
scrdef scr_seq_D35R0102_004
scrdef scr_seq_D35R0102_005
scrdef scr_seq_D35R0102_006
scrdef scr_seq_D35R0102_007
scrdef scr_seq_D35R0102_008
scrdef scr_seq_D35R0102_009
scrdef scr_seq_D35R0102_010
scrdef scr_seq_D35R0102_011
scrdef scr_seq_D35R0102_012
scrdef scr_seq_D35R0102_013
scrdef scr_seq_D35R0102_014
scrdef scr_seq_D35R0102_015
scrdef scr_seq_D35R0102_016
scrdef scr_seq_D35R0102_017
scrdef scr_seq_D35R0102_018
scrdef scr_seq_D35R0102_019
scrdef scr_seq_D35R0102_020
scrdef scr_seq_D35R0102_021
scrdef scr_seq_D35R0102_022
scrdef scr_seq_D35R0102_023
scrdef scr_seq_D35R0102_024
scrdef scr_seq_D35R0102_025
scrdef scr_seq_D35R0102_026
scrdef scr_seq_D35R0102_027
scrdef scr_seq_D35R0102_028
scrdef scr_seq_D35R0102_029
scrdef scr_seq_D35R0102_030
scrdef scr_seq_D35R0102_031
scrdef scr_seq_D35R0102_032
scrdef_end

// Chelsia (Palm172_Chelsia)
scr_seq_D35R0102_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_HORIZON_DONE, _HT_ChelsiaDone
	buffer_players_name 0
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

_HT_ChelsiaDone:
	buffer_players_name 0
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

// MARILL e PSYDUCK presos em redes (Palm172_FreeMARILL, _FreePSYDUCK)
scr_seq_D35R0102_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	play_cry SPECIES_MARILL, 0
	npc_msg 2
	wait_button
	wait_cry
	closemsg
	setflag FLAG_HT_HORIZON_PKMN_1
	hide_person obj_D35R0102_aji_peru_2
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

scr_seq_D35R0102_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	play_cry SPECIES_PSYDUCK, 0
	npc_msg 4
	wait_button
	wait_cry
	closemsg
	setflag FLAG_HT_HORIZON_PKMN_2
	hide_person obj_D35R0102_aji_peru_3
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end

// amplificadores (Palm172_Amp1-3): Sim/Nao
scr_seq_D35R0102_003:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_HORIZON_AMP_1, _HT_AmpOff
	npc_msg 6
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _HT_AmpNo
	setflag FLAG_HT_HORIZON_AMP_1
	goto _HT_AmpDown

scr_seq_D35R0102_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_HORIZON_AMP_2, _HT_AmpOff
	npc_msg 6
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _HT_AmpNo
	setflag FLAG_HT_HORIZON_AMP_2
	goto _HT_AmpDown

scr_seq_D35R0102_006:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_HORIZON_AMP_3, _HT_AmpOff
	npc_msg 6
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _HT_AmpNo
	setflag FLAG_HT_HORIZON_AMP_3
_HT_AmpDown:
	closemsg
	play_se SEQ_SE_DP_PC_LOGOFF
	wait_se SEQ_SE_DP_PC_LOGOFF
	npc_msg 7
	wait_button
	closemsg
	releaseall
	end

_HT_AmpNo:
	closemsg
	releaseall
	end

_HT_AmpOff:
	npc_msg 8
	wait_button
	closemsg
	releaseall
	end

// terminal (Palm172_Terminal): com os amplificadores desligados e os POKEMON soltos, o registro; o lago volta
scr_seq_D35R0102_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_HORIZON_DONE, _HT_TerminalDone
	goto_if_unset FLAG_HT_HORIZON_AMP_1, _HT_TerminalBusy
	goto_if_unset FLAG_HT_HORIZON_AMP_2, _HT_TerminalBusy
	goto_if_unset FLAG_HT_HORIZON_AMP_3, _HT_TerminalBusy
	goto_if_unset FLAG_HT_HORIZON_PKMN_1, _HT_TerminalBusy
	goto_if_unset FLAG_HT_HORIZON_PKMN_2, _HT_TerminalBusy
	npc_msg 9
	wait_button
	closemsg
	play_se SEQ_SE_DP_PC_LOGIN
	wait_se SEQ_SE_DP_PC_LOGIN
	npc_msg 10
	wait_button
	closemsg
	setflag FLAG_HT_HORIZON_DONE
	buffer_players_name 0
	npc_msg 11
	wait_button
	closemsg
	releaseall
	end

_HT_TerminalBusy:
	npc_msg 12
	wait_button
	closemsg
	releaseall
	end

_HT_TerminalDone:
	npc_msg 10
	wait_button
	closemsg
	releaseall
	end

// escada (10,29), sem destino em Lunia: aviso ao pisar no tapete e um passo de volta para a sala
scr_seq_D35R0102_007:
	lockall
	npc_msg 13
	wait_button
	closemsg
	toggle_following_pokemon_movement 0   // o seguidor recua junto, como nas barreiras do HGSS
	wait_following_pokemon_movement
	following_pokemon_movement 55
	apply_movement obj_player, _HT_StepRight
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	releaseall
	end

// as cinco estatuas (011 e 012) nao dizem nada: sem o alarme e a luta do HeartGold
scr_seq_D35R0102_008:
scr_seq_D35R0102_009:
scr_seq_D35R0102_010:
scr_seq_D35R0102_011:
scr_seq_D35R0102_012:
scr_seq_D35R0102_013:
scr_seq_D35R0102_014:
scr_seq_D35R0102_015:
scr_seq_D35R0102_016:
scr_seq_D35R0102_017:
scr_seq_D35R0102_018:
scr_seq_D35R0102_019:
scr_seq_D35R0102_020:
scr_seq_D35R0102_021:
scr_seq_D35R0102_022:
scr_seq_D35R0102_023:
scr_seq_D35R0102_024:
scr_seq_D35R0102_025:
scr_seq_D35R0102_026:
scr_seq_D35R0102_027:
scr_seq_D35R0102_028:
scr_seq_D35R0102_029:
scr_seq_D35R0102_030:
scr_seq_D35R0102_031:
scr_seq_D35R0102_032:
	end
	.balign 4
_HT_StepRight:
	step MOVEMENT_STEP_RIGHT, 1
	step_end
	.balign 4
