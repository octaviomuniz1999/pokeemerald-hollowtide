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

.include "data/scr_seq/include/event_T10R0601.inc"


// Hollowtide (17/12, Liga etapa 3): sala do campeao. A sala do Lance passa a ser do Doge (GBA
// EverGrandeCity_ChampionsRoom; TRAINER_WALLACE, treinador 511 no DS). A entrada e a do HGSS (a porta de tras fecha,
// 001/002, sem mudanca) e o gatilho no meio da sala leva o jogador ate o campeao, como no HGSS. Depois da vitoria,
// como no GBA: a porta do fundo abre, a fala de depois, o Doge olha para a porta e de volta, "come with me" e os dois
// saem pela porta para o Hall da Fama. Sai a cena da Mary e do Prof. Oak (o canone nao tem professor nem reporter;
// os dois objetos ficam escondidos pelo 0770) e, com ela, o Oak do porto de Olivine (FLAG_HIDE_OLIVINE_PORT_OAK,
// VAR_UNK_411A). Sai a revanche do HGSS (o segundo time do Lance com 8 insignias de Kanto). Falas do GBA no banco 527
// (0: antes da luta; 2: depois; 4: "come with me"); a fala da derrota sai do Trainers.c (0100). Sprite de mapa
// provisorio: o do Lance (o boneco da sala), ate a arte.

// text archive to grab from: 527.txt

.data


scrdef scr_seq_T10R0601_000
scrdef scr_seq_T10R0601_001
scrdef scr_seq_T10R0601_002
scrdef_end

scr_seq_T10R0601_001:
	scrcmd_609
	lockall
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	apply_movement obj_player, _0048
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	play_se SEQ_SE_DP_KI_GASYAN
	clearflag FLAG_UNK_210
	show_person obj_T10R0601_babyboy1_11
	setvar VAR_UNK_40C8, 1
	releaseall
	end

	.byte 0x00, 0x00
	.balign 4
_0048:

	step 12, 6
	step_end
scr_seq_T10R0601_002:
	setflag FLAG_UNK_210
	setvar VAR_UNK_40C8, 0
	end

scr_seq_T10R0601_000:
	scrcmd_609
	lockall
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	get_player_coords VAR_TEMP_x4000, VAR_TEMP_x4001
	compare VAR_TEMP_x4000, 5
	goto_if_ne _008B
	apply_movement obj_player, _0298
	goto _00AE

_008B:
	compare VAR_TEMP_x4000, 6
	goto_if_ne _00A6
	apply_movement obj_player, _02A8
	goto _00AE

_00A6:
	apply_movement obj_player, _02B0
_00AE:
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	apply_movement obj_T10R0601_wataru, _02C0
	wait_movement
	buffer_players_name 0
	npc_msg 0
	wait_button
	closemsg
	trainer_battle 511, 0, 0, 0   // Doge (TRAINER_WALLACE)
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _0290
	// GBA EverGrandeCity_ChampionsRoom_EventScript_Defeated: a porta abre antes da fala
	play_se SEQ_SE_DP_KI_GASYAN
	hide_person obj_T10R0601_leag_door2
	buffer_players_name 0
	npc_msg 2
	wait_button
	closemsg
	apply_movement obj_T10R0601_wataru, _HT_OlhaPorta
	wait_movement
	wait 20, VAR_SPECIAL_x8004
	apply_movement obj_T10R0601_wataru, _HT_OlhaJogador
	wait_movement
	npc_msg 4
	wait_button
	closemsg
	wait 30, VAR_SPECIAL_x8004
	// os dois saem pela porta (o Doge na frente), como no GBA; o Pokemon que segue o jogador some com ele, como no HGSS
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	apply_movement obj_T10R0601_wataru, _HT_DogeSai
	apply_movement obj_player, _HT_JogadorSai
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	scrcmd_729 VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _0268
	apply_movement obj_partner_poke, _03A4
	wait_movement
_0268:
	play_se SEQ_SE_DP_KAIDAN2
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	warp MAP_T10R0701, 0, 6, 22, DIR_NORTH
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	releaseall
	end

_0290:
	white_out
	releaseall
	end

	.byte 0x00, 0x00
	.balign 4
_0298:

	step 12, 2
	step 15, 1
	step 32, 1
	step_end
	.balign 4
_02A8:

	step 12, 2
	step_end
	.balign 4
_02B0:

	step 12, 2
	step 14, 1
	step 32, 1
	step_end
	.balign 4
_02C0:

	step 33, 1
	step_end
	.balign 4
_HT_OlhaPorta:

	step 36, 1
	step_end
	.balign 4
_HT_OlhaJogador:

	step 37, 1
	step_end
	.balign 4
_HT_DogeSai:

	step 12, 4
	step 69, 1
	step_end
	.balign 4
_HT_JogadorSai:

	step 12, 3
	step 63, 1
	step 12, 3
	step 69, 1
	step_end
	.balign 4
_03A4:

	step 69, 1
	step_end
	.balign 4
