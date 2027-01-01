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

.include "data/scr_seq/include/event_T25GYM0101.inc"


// text archive to grab from: 582.txt


.include "data/scr_seq/include/hollowtide_flags.inc"
// text archive to grab from: 582.txt
// Hollowtide: ginasio de Ferralia (GBA MauvilleCity_Gym do Hollowtide, lider Vessel, tipo Aco) no interior do ginasio
// de Goldenrod. Vessel (treinador 513) da a 3a insignia (Resonance Badge, no lugar da Plain Badge) e a TM91 Flash
// Cannon, como no GBA. Os treinadores lutam pela visao (std_npc_trainer, falas do 0100).
// Desde 29/12, Auditorio de Aco (auditorio.json): cada console escolhe a faixa que toca, e cada faixa estica as passarelas
// de uma cor. As marcas FLAG_HT_AUDITORIUM_CHORUS e _SOLO (no maximo uma; nenhuma = VERSE) trocam a sala, que so muda ao
// recarregar o mapa com a tela escura. Entrar em Ferralia apaga as duas (scr_seq_T25_018).
// Vessel espera no palco; depois da 1a luta (FLAG_HT_VESSEL_DOWN) ele fica na plateia, em (3,23), perto da porta: quem perdeu
// nao refaz o caminho.

.data

scrdef scr_seq_T25GYM0101_000
scrdef scr_seq_T25GYM0101_001
scrdef scr_seq_T25GYM0101_002
scrdef scr_seq_T25GYM0101_003
scrdef scr_seq_T25GYM0101_004
scrdef scr_seq_T25GYM0101_005
scrdef_end

// Vessel
scr_seq_T25GYM0101_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_DEFEATED_VESSEL, _HT_VesselAfter
	npc_msg 1
	wait_button
	closemsg
	setflag FLAG_HT_VESSEL_DOWN
	trainer_battle 513, 0, 0, 0
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Lost
	settrainerflag 513
	give_badge BADGE_PLAIN
	setflag FLAG_HT_DEFEATED_VESSEL
	buffer_players_name 0
	play_fanfare SEQ_ME_BADGE
	npc_msg 2
	wait_fanfare
	wait_button
	closemsg
	setvar VAR_SPECIAL_x8004, ITEM_TM091
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	npc_msg 3
	wait_button
	closemsg
	// venceu no palco: os dois descem para a plateia, com a faixa de entrada
	get_player_coords VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	compare VAR_SPECIAL_x8005, 18
	goto_if_ge _HT_WonDown
	clearflag FLAG_HT_AUDITORIUM_CHORUS
	clearflag FLAG_HT_AUDITORIUM_SOLO
	setvar VAR_SPECIAL_x8004, 4
	setvar VAR_SPECIAL_x8005, 23
	setvar VAR_SPECIAL_x8006, DIR_WEST
	call _HT_Reload
_HT_WonDown:
	releaseall
	end

_HT_VesselAfter:
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

_HT_Lost:
	white_out
	releaseall
	end

// gatilho da Whitney no meio do ginasio: sai (zona 0719)
scr_seq_T25GYM0101_001:
	end

// guia do ginasio
scr_seq_T25GYM0101_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	buffer_players_name 0
	goto_if_set FLAG_HT_DEFEATED_VESSEL, _HT_GuideAfter
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end

_HT_GuideAfter:
	npc_msg 6
	wait_button
	closemsg
	releaseall
	end

// estatuas da entrada
scr_seq_T25GYM0101_003:
	play_se SEQ_SE_DP_SELECT
	lockall
	buffer_players_name 0
	goto_if_set FLAG_HT_DEFEATED_VESSEL, _HT_StatueCertified
	npc_msg 7
	wait_button
	closemsg
	releaseall
	end

_HT_StatueCertified:
	npc_msg 8
	wait_button
	closemsg
	releaseall
	end

// entrada no mapa, antes de os bonecos aparecerem (move_person, como no HGSS)
scr_seq_T25GYM0101_004:
	goto_if_set FLAG_HT_DEFEATED_VESSEL, _HT_EntryDown   // vencido no ginasio antigo (save de antes de 29/12)
	goto_if_unset FLAG_HT_VESSEL_DOWN, _HT_EntryEnd
_HT_EntryDown:
	move_person obj_T25GYM0101_gsleader3, 3, 23
_HT_EntryEnd:
	end

// os tres consoles: a faixa que toca
scr_seq_T25GYM0101_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 9
	touchscreen_menu_hide
	menu_init 1, 1, 0, 1, VAR_TEMP_x4000
	menu_item_add 10, 255, 0
	menu_item_add 11, 255, 1
	menu_item_add 12, 255, 2
	menu_item_add 13, 255, 3
	menu_exec
	touchscreen_menu_show
	switch VAR_TEMP_x4000
	case 0, _HT_Verse
	case 1, _HT_Chorus
	case 2, _HT_Solo
	closemsg
	releaseall
	end

_HT_Verse:
	goto_if_set FLAG_HT_AUDITORIUM_CHORUS, _HT_VerseOn
	goto_if_unset FLAG_HT_AUDITORIUM_SOLO, _HT_Playing
_HT_VerseOn:
	closemsg
	clearflag FLAG_HT_AUDITORIUM_CHORUS
	clearflag FLAG_HT_AUDITORIUM_SOLO
	call _HT_ReloadHere
	npc_msg 14
	goto _HT_ConsoleEnd

_HT_Chorus:
	goto_if_set FLAG_HT_AUDITORIUM_CHORUS, _HT_Playing
	closemsg
	clearflag FLAG_HT_AUDITORIUM_SOLO
	setflag FLAG_HT_AUDITORIUM_CHORUS
	call _HT_ReloadHere
	npc_msg 15
	goto _HT_ConsoleEnd

_HT_Solo:
	goto_if_set FLAG_HT_AUDITORIUM_SOLO, _HT_Playing
	closemsg
	clearflag FLAG_HT_AUDITORIUM_CHORUS
	setflag FLAG_HT_AUDITORIUM_SOLO
	call _HT_ReloadHere
	npc_msg 16
	goto _HT_ConsoleEnd

_HT_Playing:
	npc_msg 17
_HT_ConsoleEnd:
	wait_button
	closemsg
	releaseall
	end

// recarrega a sala com a tela escura: o jogador fica onde esta
_HT_ReloadHere:
	get_player_coords VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	get_player_facing VAR_SPECIAL_x8006
_HT_Reload:
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	warp MAP_T25GYM0101, 0, VAR_SPECIAL_x8004, VAR_SPECIAL_x8005, VAR_SPECIAL_x8006
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	return
	.balign 4
