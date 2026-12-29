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

.include "data/scr_seq/include/event_T26GYM0101.inc"


.include "data/scr_seq/include/hollowtide_flags.inc"
// text archive to grab from: 606.txt
// Hollowtide: Teatro dos Ecos (ginasio do Jay) em Breezeport. Desde 28/12, o desafio das tres sombras: o cartaz da a
// ordem de entrada do elenco e cada mesa de luz acende uma figura do palco (mesa C, depois A, depois B). O progresso
// sao as marcas FLAG_HT_THEATRE_1 a 3, que tambem trocam a sala (teatro.json): a sala so muda ao recarregar o mapa,
// com a tela escura (_HT_Reload), como nas comportas do Nevard. Na 3a a cortina abre e a luta comeca.
// Jay (obj_T26GYM0101_gsleader6) e um boneco so; quem o esconde ou muda de lugar e o script 007, que roda a cada entrada
// no mapa: escondido ate a cortina abrir, no palco ate ser vencido, e depois na plateia (5,11).
// Quem perde encontra a cortina aberta e fala com o Jay do vao entre as mesas (script 012) ou da
// frente de qualquer mesa, sem refazer as mesas.
// Linh e Yumi lutam ao conversar. Echo Badge (2a insignia) e TM65 Shadow Claw (no GBA era TM Hex; o hg-engine nao tem
// TM de Hex: troca decidida pelo diretor em 24/11/2026).

.data

scrdef scr_seq_T26GYM0101_000
scrdef scr_seq_T26GYM0101_001
scrdef scr_seq_T26GYM0101_002
scrdef scr_seq_T26GYM0101_003
scrdef scr_seq_T26GYM0101_004
scrdef scr_seq_T26GYM0101_005
scrdef scr_seq_T26GYM0101_006
scrdef scr_seq_T26GYM0101_007
scrdef scr_seq_T26GYM0101_008
scrdef scr_seq_T26GYM0101_009
scrdef scr_seq_T26GYM0101_010
scrdef scr_seq_T26GYM0101_011
scrdef scr_seq_T26GYM0101_012
scrdef_end

// Jay na plateia, depois de vencido
scr_seq_T26GYM0101_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 3
	goto _HT_End

// entrada no mapa, antes de os bonecos aparecerem
scr_seq_T26GYM0101_007:
	goto_if_set FLAG_HT_DEFEATED_JAY, _HT_JayDown
	goto_if_set FLAG_HT_THEATRE_3, _HT_JayStage
	setflag FLAG_HT_THEATRE_HIDE_JAY
	end

_HT_JayStage:
	clearflag FLAG_HT_THEATRE_HIDE_JAY
	end

_HT_JayDown:
	clearflag FLAG_HT_THEATRE_HIDE_JAY
	// move_person, como no HGSS: o move_person_facing aqui, antes de o boneco existir, trava o jogo com a tela preta
	move_person obj_T26GYM0101_gsleader6, 5, 11
	end

// vao entre as mesas (8,9), na frente do Jay (8,7), que ja olha para a plateia: a luta de novo, para quem perdeu
scr_seq_T26GYM0101_012:
	goto_if_set FLAG_HT_DEFEATED_JAY, _HT_Nothing
	goto_if_unset FLAG_HT_THEATRE_3, _HT_Nothing
	play_se SEQ_SE_DP_SELECT
	lockall
_HT_JayBattle:
	npc_msg 1
	wait_button
	closemsg
	trainer_battle 484, 0, 0, 0
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Lost
	settrainerflag 484
	give_badge BADGE_HIVE
	setflag FLAG_HT_DEFEATED_JAY
	setvar VAR_UNK_4078, 2
	// o Jay desce para a plateia, ao lado do jogador
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	warp MAP_T26GYM0101, 0, 6, 11, DIR_WEST
	apply_movement obj_T26GYM0101_gsleader6, _HT_FaceRight
	wait_movement
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	play_fanfare SEQ_ME_BADGE
	npc_msg 2
	wait_fanfare
	wait_button
	closemsg
	setvar VAR_SPECIAL_x8004, ITEM_TM065
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	closemsg
	releaseall
_HT_Nothing:
	end

_HT_Lost:
	white_out
	releaseall
	end

// Linh e Yumi: lutam ao conversar
scr_seq_T26GYM0101_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_defeated 486, _HT_LinhAfter
	npc_msg 4
	wait_button
	closemsg
	trainer_battle 486, 0, 0, 0
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Lost
	settrainerflag 486
	releaseall
	end

_HT_LinhAfter:
	npc_msg 12
	wait_button
	closemsg
	releaseall
	end

scr_seq_T26GYM0101_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_defeated 491, _HT_YumiAfter
	npc_msg 5
	wait_button
	closemsg
	trainer_battle 491, 0, 0, 0
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Lost
	settrainerflag 491
	releaseall
	end

_HT_YumiAfter:
	npc_msg 13
	wait_button
	closemsg
	releaseall
	end

// mesa C (direita, Drifloon): a 1a do cartaz. Nunca erra: e a 1a a acender e nao apaga sozinha
scr_seq_T26GYM0101_009:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_DEFEATED_JAY, _HT_AlreadyOn
	goto_if_set FLAG_HT_THEATRE_1, _HT_AlreadyOn
	setflag FLAG_HT_THEATRE_1
	call _HT_ReloadHere
	npc_msg 6
	goto _HT_End

// mesa A (esquerda, Misdreavus): a 2a
scr_seq_T26GYM0101_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_DEFEATED_JAY, _HT_AlreadyOn
	goto_if_set FLAG_HT_THEATRE_2, _HT_AlreadyOn
	goto_if_unset FLAG_HT_THEATRE_1, _HT_WrongA
	setflag FLAG_HT_THEATRE_2
	call _HT_ReloadHere
	npc_msg 7
	goto _HT_End

// mesa B (meio, Dusclops): a 3a; a cortina abre e a luta comeca
scr_seq_T26GYM0101_011:
	play_se SEQ_SE_DP_SELECT
	lockall
	goto_if_set FLAG_HT_DEFEATED_JAY, _HT_AlreadyOn
	goto_if_set FLAG_HT_THEATRE_3, _HT_AlreadyOn
	goto_if_unset FLAG_HT_THEATRE_2, _HT_WrongB
	setflag FLAG_HT_THEATRE_3
	npc_msg 9
	wait_button
	closemsg
	setvar VAR_SPECIAL_x8004, 6
	setvar VAR_SPECIAL_x8005, 11
	setvar VAR_SPECIAL_x8006, DIR_NORTH
	call _HT_Reload
	goto _HT_JayBattle

_HT_AlreadyOn:
	goto_if_set FLAG_HT_DEFEATED_JAY, _HT_AlreadyOnText
	goto_if_set FLAG_HT_THEATRE_3, _HT_JayBattle       // cortina aberta e Jay no palco: a frente das mesas tambem o chama
_HT_AlreadyOnText:
	npc_msg 14
	goto _HT_End

_HT_WrongA:
	npc_msg 10
	goto _HT_Wrong

_HT_WrongB:
	npc_msg 11
_HT_Wrong:
	wait_button
	closemsg
	goto_if_unset FLAG_HT_THEATRE_1, _HT_LightsOut
	clearflag FLAG_HT_THEATRE_1
	clearflag FLAG_HT_THEATRE_2
	call _HT_ReloadHere
_HT_LightsOut:
	npc_msg 8
_HT_End:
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
	warp MAP_T26GYM0101, 0, VAR_SPECIAL_x8004, VAR_SPECIAL_x8005, VAR_SPECIAL_x8006
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	return

// cartaz do elenco, na janela de placa do HGSS
scr_seq_T26GYM0101_010:
	scrcmd_055 2, 0
	scrcmd_057 3
	scrcmd_058
	trainer_tips 0, VAR_SPECIAL_RESULT
	callstd std_signpost
	end

scr_seq_T26GYM0101_001:
scr_seq_T26GYM0101_002:
scr_seq_T26GYM0101_003:
scr_seq_T26GYM0101_006:
	end

	.balign 4
_HT_FaceRight:
	step 3, 1
	step_end
	.balign 4
