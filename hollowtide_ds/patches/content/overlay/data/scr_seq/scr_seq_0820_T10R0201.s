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

.include "data/scr_seq/include/event_T10R0201.inc"


// Hollowtide (16/12, Liga etapa 2): 1a sala da Elite dos Quatro. A sala do Will passa a ser de Angelic (Gelo),
// a sala de gelo (GlaciasRoom) do GBA (TRAINER_GLACIA, treinador 440 no DS), na ordem do GBA. A mecanica e a do HGSS: a porta de tras
// fecha ao entrar (000), a porta da frente fica fechada ate a vitoria (002) e abre depois dela (001), e o saguao
// zera tudo (FLAG_DEFEATED_WILL). Falas do GBA no banco 523 (0: antes da luta; 1 e 2: depois, como a fala do GBA
// depois da luta e ao falar de novo); a fala da derrota sai do Trainers.c (0100). Sem a revanche do HGSS (o segundo
// time com 8 insignias ou mais). Sprite de mapa provisorio: o do Will (o boneco da sala), ate a arte.

// text archive to grab from: 523.txt

.data


scrdef scr_seq_T10R0201_000
scrdef scr_seq_T10R0201_001
scrdef scr_seq_T10R0201_002
scrdef_end

scr_seq_T10R0201_002:
	goto_if_set FLAG_DEFEATED_WILL, _0023
	make_object_visible obj_T10R0201_stop
	make_object_visible obj_T10R0201_stop_2
	end

_0023:
	end

scr_seq_T10R0201_000:
	scrcmd_609
	lockall
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	apply_movement obj_player, _0060
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	play_se SEQ_SE_DP_KI_GASYAN
	clearflag FLAG_HIDE_WILLS_ROOM_RETREAT
	show_person obj_T10R0201_babyboy1_11
	setvar VAR_TEMP_x4001, 1
	releaseall
	end

	.byte 0x00, 0x00, 0x00
	.balign 4
_0060:

	step 12, 6
	step_end
scr_seq_T10R0201_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_DEFEATED_WILL, _00D1
	npc_msg 0
	wait_button
	closemsg
	trainer_battle 440, 0, 0, 0   // Angelic (TRAINER_GLACIA)
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _00DC
	setflag FLAG_DEFEATED_WILL
	npc_msg 1
	wait_button
	closemsg
	play_se SEQ_SE_DP_KI_GASYAN
	hide_person obj_T10R0201_leag_door2
	hide_person obj_T10R0201_stop
	hide_person obj_T10R0201_stop_2
	releaseall
	end

_00D1:
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

_00DC:
	white_out
	releaseall
	end
	.balign 4
