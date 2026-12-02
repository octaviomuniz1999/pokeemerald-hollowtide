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

.include "data/scr_seq/include/event_T06GYM0101.inc"

.include "data/scr_seq/include/hollowtide_flags.inc"
// text archive to grab from: 485.txt
// Hollowtide: ginasio de Pillarton (GBA FortreeCity_Gym do Hollowtide, lider Tchum, tipo Terra) no interior do
// ginasio de Vermilion. Tchum (treinador 515) da a 4a insignia (Pillar Badge, no lugar da Fog Badge: o portao leste
// de Pillarton confere BADGE_FOG). Depois da insignia ele da a TM Bulldoze do GBA (02/12: a TM106 do
// hg-engine, trocada para Bulldoze no 0753) e a fala da TM (mensagem 7). O quebra-cabeca dos portoes giratorios do GBA fica de fora (o HGSS
// nao tem portao giratorio); a barreira eletrica (objetos na zona 0732, feixes no land.json) e as latas de
// lixo (zona 0732) de Vermilion saem. Os seis
// treinadores lutam pela visao (std_npc_trainer, falas do 0100).

.data

scrdef scr_seq_T06GYM0101_000
scrdef scr_seq_T06GYM0101_001
scrdef scr_seq_T06GYM0101_002
scrdef scr_seq_T06GYM0101_003
scrdef scr_seq_T06GYM0101_004
scrdef scr_seq_T06GYM0101_005
scrdef scr_seq_T06GYM0101_006
scrdef scr_seq_T06GYM0101_007
scrdef scr_seq_T06GYM0101_008
scrdef scr_seq_T06GYM0101_009
scrdef scr_seq_T06GYM0101_010
scrdef scr_seq_T06GYM0101_011
scrdef scr_seq_T06GYM0101_012
scrdef scr_seq_T06GYM0101_013
scrdef scr_seq_T06GYM0101_014
scrdef scr_seq_T06GYM0101_015
scrdef scr_seq_T06GYM0101_016
scrdef scr_seq_T06GYM0101_017
scrdef scr_seq_T06GYM0101_018
scrdef scr_seq_T06GYM0101_019
scrdef scr_seq_T06GYM0101_020
scrdef scr_seq_T06GYM0101_021
scrdef scr_seq_T06GYM0101_022
scrdef scr_seq_T06GYM0101_023
scrdef scr_seq_T06GYM0101_024
scrdef scr_seq_T06GYM0101_025
scrdef_end

// latas de lixo (000-014, placas tiradas na zona) e barreira eletrica (015-020, objetos escondidos): nada
scr_seq_T06GYM0101_000:
scr_seq_T06GYM0101_001:
scr_seq_T06GYM0101_002:
scr_seq_T06GYM0101_003:
scr_seq_T06GYM0101_004:
scr_seq_T06GYM0101_005:
scr_seq_T06GYM0101_006:
scr_seq_T06GYM0101_007:
scr_seq_T06GYM0101_008:
scr_seq_T06GYM0101_009:
scr_seq_T06GYM0101_010:
scr_seq_T06GYM0101_011:
scr_seq_T06GYM0101_012:
scr_seq_T06GYM0101_013:
scr_seq_T06GYM0101_014:
scr_seq_T06GYM0101_015:
scr_seq_T06GYM0101_016:
scr_seq_T06GYM0101_017:
scr_seq_T06GYM0101_018:
scr_seq_T06GYM0101_019:
scr_seq_T06GYM0101_020:
	end

// scripts de nivel (sorteio das latas e barreira ao carregar o mapa): nada. O vermilion_gym_init so abre a barreira
// com a Thunder Badge; os feixes (modelos 199 e 200 do bloco 313) saem no land.json e a colisao era dos objetos
scr_seq_T06GYM0101_021:
scr_seq_T06GYM0101_022:
	end

// Tchum
scr_seq_T06GYM0101_023:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_DEFEATED_TCHUM, _HT_TchumAfter
	npc_msg 0
	closemsg
	trainer_battle 515, 0, 0, 0
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Lost
	settrainerflag 515
	give_badge BADGE_FOG
	setflag FLAG_HT_DEFEATED_TCHUM
	buffer_players_name 0
	play_fanfare SEQ_ME_BADGE
	npc_msg 1
	wait_fanfare
	wait_button
	closemsg
	setvar VAR_SPECIAL_x8004, ITEM_TM106
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	closemsg
	npc_msg 7
	wait_button
	closemsg
	releaseall
	end

_HT_TchumAfter:
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

_HT_Lost:
	white_out
	releaseall
	end

// guia do ginasio
scr_seq_T06GYM0101_024:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	buffer_players_name 0
	goto_if_set FLAG_HT_DEFEATED_TCHUM, _HT_GuideAfter
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

_HT_GuideAfter:
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

// estatuas da entrada
scr_seq_T06GYM0101_025:
	play_se SEQ_SE_DP_SELECT
	lockall
	buffer_players_name 0
	goto_if_set FLAG_HT_DEFEATED_TCHUM, _HT_StatueCertified
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end

_HT_StatueCertified:
	npc_msg 6
	wait_button
	closemsg
	releaseall
	end
	.balign 4
