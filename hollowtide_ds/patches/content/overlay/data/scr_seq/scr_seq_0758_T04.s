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
.include "data/scr_seq/include/event_T04.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (01/12): header de Cerulean = Serenia (PalmSerenia), a leste da Route 6. O evento do santuario como no
// GBA: a Jade (lider) conta da ilusao; depois de falar com ela as tres pedras de ilusao do corredor das sebes somem
// ao toque; o fragmento no alto vai para o altar do tanque e o ginasio abre (FLAG_HT_SERENIA_DONE). O jardineiro da
// o EEVEE (nivel 30) depois disso. O portao norte (Route 7) abre com a 5a insignia. A LAU (ESPEON da Jade) fica de
// fora: o HGSS nao tem sprite parado de ESPEON. Textos no banco 467. Objetos novos 8-13: as pedras (zona 0735).

// text archive to grab from: 467.txt

.data

scrdef scr_seq_T04_000
scrdef scr_seq_T04_001
scrdef scr_seq_T04_002
scrdef scr_seq_T04_003
scrdef scr_seq_T04_004
scrdef scr_seq_T04_005
scrdef scr_seq_T04_006
scrdef scr_seq_T04_007
scrdef scr_seq_T04_008
scrdef scr_seq_T04_009
scrdef scr_seq_T04_010
scrdef scr_seq_T04_011
scrdef scr_seq_T04_012
scrdef scr_seq_T04_013
scrdef scr_seq_T04_014
scrdef scr_seq_T04_015
scrdef scr_seq_T04_016
scrdef_end

// Jade (Palm141_Jade)
scr_seq_T04_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_SERENIA_DONE, _HT_JadeDone
	goto_if_set FLAG_HT_SERENIA_JADE_MET, _HT_JadeAgain
	npc_msg 0
	wait_button
	closemsg
	setflag FLAG_HT_SERENIA_JADE_MET
	releaseall
	end

_HT_JadeAgain:
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

_HT_JadeDone:
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

// sem uso (a LAU, ESPEON da Jade, fica de fora)
scr_seq_T04_001:
	end

// fragmento (Palm141_Fragment)
scr_seq_T04_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 5
	wait_button
	closemsg
	setflag FLAG_HT_SERENIA_FRAGMENT
	hide_person obj_T04_gswoman1
	releaseall
	end

// senhora (Palm141_Elder)
scr_seq_T04_003:
	simple_npc_msg 10
	end

// menina (Palm141_Girl)
scr_seq_T04_004:
	simple_npc_msg 11
	end

// guarda do ginasio (Palm141_GymGuard); com o santuario resolvido, o ginasio aberto (23/12)
scr_seq_T04_005:
	goto_if_set FLAG_HT_SERENIA_DONE, _HT_GymGuardOpen
	simple_npc_msg 12
	end

_HT_GymGuardOpen:
	simple_npc_msg 25
	end

// jardineiro: o EEVEE depois do santuario (Palm260_GiftEevee)
scr_seq_T04_006:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_GIFT_EEVEE, _HT_EeveeAfter
	goto_if_unset FLAG_HT_SERENIA_DONE, _HT_EeveeBefore
	npc_msg 18
	wait_button
	get_party_count VAR_SPECIAL_x8005
	compare VAR_SPECIAL_x8005, 6
	goto_if_eq _HT_EeveeFull
	give_mon SPECIES_EEVEE, 30, 0, 0, 0, VAR_SPECIAL_RESULT
	setflag FLAG_HT_GIFT_EEVEE
	buffer_players_name 0
	npc_msg 19
	play_fanfare SEQ_ME_POKEGET
	wait_fanfare
	npc_msg 20
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _HT_EeveeNoNick
	closemsg
	setvar VAR_TEMP_x4000, 0
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	nickname_input VAR_SPECIAL_x8005, VAR_TEMP_x4000
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
_HT_EeveeNoNick:
	touchscreen_menu_show
_HT_EeveeAfter:
	npc_msg 22
	wait_button
	closemsg
	releaseall
	end

_HT_EeveeBefore:
	npc_msg 17
	wait_button
	closemsg
	releaseall
	end

_HT_EeveeFull:
	npc_msg 21
	wait_button
	closemsg
	releaseall
	end

// pedras de ilusao (Palm141_Illusion1-3): firmes ate falar com a Jade; depois somem (objetos 8-13)
scr_seq_T04_007:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_unset FLAG_HT_SERENIA_JADE_MET, _HT_IlusaoFirme
	npc_msg 4
	wait_button
	closemsg
	setflag FLAG_HT_SERENIA_ILLUSION_1
	hide_person 8
	hide_person 9
	releaseall
	end

scr_seq_T04_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_unset FLAG_HT_SERENIA_JADE_MET, _HT_IlusaoFirme
	npc_msg 4
	wait_button
	closemsg
	setflag FLAG_HT_SERENIA_ILLUSION_2
	hide_person 10
	hide_person 11
	releaseall
	end

scr_seq_T04_009:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_unset FLAG_HT_SERENIA_JADE_MET, _HT_IlusaoFirme
	npc_msg 4
	wait_button
	closemsg
	setflag FLAG_HT_SERENIA_ILLUSION_3
	hide_person 12
	hide_person 13
	releaseall
	end

_HT_IlusaoFirme:
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

// placas: cidade, ginasio e fonte (Palm141_TownSign, _GymSign, _SpringSign)
scr_seq_T04_010:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 13
	wait_button
	closemsg
	releaseall
	end

scr_seq_T04_011:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 14
	wait_button
	closemsg
	releaseall
	end

scr_seq_T04_012:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 15
	wait_button
	closemsg
	releaseall
	end

// altar do tanque (Palm141_Altar): com o fragmento, o ginasio abre
scr_seq_T04_013:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_SERENIA_DONE, _HT_AltarDone
	goto_if_set FLAG_HT_SERENIA_FRAGMENT, _HT_AltarPlace
	npc_msg 6
	wait_button
	closemsg
	releaseall
	end

_HT_AltarPlace:
	npc_msg 7
	wait_button
	closemsg
	npc_msg 8
	wait_button
	closemsg
	setflag FLAG_HT_SERENIA_DONE
	play_se SEQ_SE_DP_DOOR_OPEN
	npc_msg 9
	wait_button
	closemsg
	releaseall
	end

_HT_AltarDone:
	npc_msg 8
	wait_button
	closemsg
	releaseall
	end

// portao norte (Palm141_NorthGate): a Route 7 abre com a 5a insignia (a da Jade); a Route 7 ainda nao existe
scr_seq_T04_014:
	check_badge BADGE_STORM, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_NorteOk
	lockall
	npc_msg 16
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
_HT_NorteOk:
	end

// porta do ginasio fechada ate o santuario (no GBA, metatile de porta fechada; aqui a fala da porta trancada)
scr_seq_T04_015:
	goto_if_set FLAG_HT_SERENIA_DONE, _HT_GymAberto
	lockall
	npc_msg 23
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
_HT_GymAberto:
	end

// Route 6: placa leste (Palm140_SignEast). A ponta leste da Route 6 cai na celula (5,12), com o header de Serenia
scr_seq_T04_016:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 24
	wait_button
	closemsg
	releaseall
	end

	.balign 4
_HT_StepDown:
	step MOVEMENT_STEP_DOWN, 1
	step_end
	.balign 4
