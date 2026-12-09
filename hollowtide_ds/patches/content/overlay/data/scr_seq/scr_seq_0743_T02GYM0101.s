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

.include "data/scr_seq/include/event_T02GYM0101.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"


// text archive to grab from: 454.txt
// Hollowtide (09/12, Tidemouth etapa 3): ginasio de Tidemouth (GBA PalmNamiGym, "the Locks", lider Nami, tipo Agua)
// no interior do ginasio de Viridian. Nami (treinador 505) da a 8a insignia (Tide Badge, no lugar da Rising Badge: a
// do Waterfall no HGSS) e o HM07 Waterfall, como no GBA. As tres piscinas e as tres alavancas do GBA ficam de fora (o
// HGSS nao tem piscina que se esvazia): fica o labirinto de setas do ginasio de Viridian, como os paineis de Saffron
// no Hoc, e os tres nadadores lutam pela visao no caminho (std_npc_trainer, falas do Trainers.c). O WAILMER da Nami
// fica de fora: sem sprite parado de WAILMER. O guia continua vindo ate a entrada na 1a visita e guardando o Pokemon
// que segue (o chao de setas do HGSS nao aceita o Pokemon que segue): script 003 do HGSS, inteiro.

.data

scrdef scr_seq_T02GYM0101_000
scrdef scr_seq_T02GYM0101_001
scrdef scr_seq_T02GYM0101_002
scrdef scr_seq_T02GYM0101_003
scrdef scr_seq_T02GYM0101_004
scrdef_end

// script de nivel: o do HGSS sem os dias da semana do Blue (a Nami fica sempre no palco)
scr_seq_T02GYM0101_002:
	viridian_gym_init
	setvar VAR_UNK_4127, 0
	end

// Nami
scr_seq_T02GYM0101_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	check_badge BADGE_RISING, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_NamiAfter
	buffer_players_name 0
	npc_msg 0
	closemsg
	trainer_battle 505, 0, 0, 0
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Lost
	settrainerflag 505
	give_badge BADGE_RISING
	addvar VAR_UNK_4135, 1
	add_special_game_stat 22
	buffer_players_name 0
	play_fanfare SEQ_ME_BADGE
	npc_msg 1
	wait_fanfare
	wait_button
	closemsg
	setvar VAR_SPECIAL_x8004, ITEM_HM07
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	closemsg
	buffer_players_name 0
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

_HT_NamiAfter:
	buffer_players_name 0
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

_HT_Lost:
	white_out
	releaseall
	end

// guia do ginasio (o do HGSS: tambem guarda o Pokemon que segue)
scr_seq_T02GYM0101_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	buffer_players_name 0
	check_badge BADGE_RISING, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_GuideAfter
	npc_msg 6
	scrcmd_600
	set_follow_poke_inhibit_state 1
	scrcmd_607
	scrcmd_109 253, 56
	setvar VAR_UNK_4127, 1
	wait_button
	closemsg
	releaseall
	end

_HT_GuideAfter:
	npc_msg 7
	wait_button
	closemsg
	releaseall
	end

// a 1a visita: o guia vem ate a entrada (o do HGSS, com a fala do GBA na mensagem 8)
scr_seq_T02GYM0101_003:
	scrcmd_609
	lockall
	goto_if_set FLAG_UNK_13A, _037D
	get_player_coords VAR_TEMP_x4000, VAR_TEMP_x4001
	compare VAR_TEMP_x4000, 1
	goto_if_ne _01C9
	apply_movement obj_T02GYM0101_sunglasses, _0394
	apply_movement obj_player, _040C
	goto _02AB

_01C9:
	compare VAR_TEMP_x4000, 2
	goto_if_ne _01EC
	apply_movement obj_T02GYM0101_sunglasses, _03A4
	apply_movement obj_player, _040C
	goto _02AB

_01EC:
	compare VAR_TEMP_x4000, 3
	goto_if_ne _020F
	apply_movement obj_T02GYM0101_sunglasses, _03B4
	apply_movement obj_player, _040C
	goto _02AB

_020F:
	compare VAR_TEMP_x4000, 4
	goto_if_ne _0232
	apply_movement obj_T02GYM0101_sunglasses, _03C4
	apply_movement obj_player, _0418
	goto _02AB

_0232:
	compare VAR_TEMP_x4000, 5
	goto_if_ne _0255
	apply_movement obj_T02GYM0101_sunglasses, _03D4
	apply_movement obj_player, _0418
	goto _02AB

_0255:
	compare VAR_TEMP_x4000, 6
	goto_if_ne _0278
	apply_movement obj_T02GYM0101_sunglasses, _03E4
	apply_movement obj_player, _0418
	goto _02AB

_0278:
	compare VAR_TEMP_x4000, 8
	goto_if_ne _029B
	apply_movement obj_T02GYM0101_sunglasses, _03F0
	apply_movement obj_player, _0424
	goto _02AB

_029B:
	apply_movement obj_T02GYM0101_sunglasses, _03FC
	apply_movement obj_player, _0424
_02AB:
	wait_movement
	npc_msg 8
	closemsg
	setflag FLAG_UNK_13A
	compare VAR_TEMP_x4000, 1
	goto_if_ne _02D1
	apply_movement obj_T02GYM0101_sunglasses, _0430
	goto _037B

_02D1:
	compare VAR_TEMP_x4000, 2
	goto_if_ne _02EC
	apply_movement obj_T02GYM0101_sunglasses, _043C
	goto _037B

_02EC:
	compare VAR_TEMP_x4000, 3
	goto_if_ne _0307
	apply_movement obj_T02GYM0101_sunglasses, _0448
	goto _037B

_0307:
	compare VAR_TEMP_x4000, 4
	goto_if_ne _0322
	apply_movement obj_T02GYM0101_sunglasses, _0454
	goto _037B

_0322:
	compare VAR_TEMP_x4000, 5
	goto_if_ne _033D
	apply_movement obj_T02GYM0101_sunglasses, _0460
	goto _037B

_033D:
	compare VAR_TEMP_x4000, 6
	goto_if_ne _0358
	apply_movement obj_T02GYM0101_sunglasses, _046C
	goto _037B

_0358:
	compare VAR_TEMP_x4000, 8
	goto_if_ne _0373
	apply_movement obj_T02GYM0101_sunglasses, _046C
	goto _037B

_0373:
	apply_movement obj_T02GYM0101_sunglasses, _0474
_037B:
	wait_movement
_037D:
	scrcmd_600
	set_follow_poke_inhibit_state 1
	scrcmd_607
	scrcmd_109 253, 56
	setvar VAR_UNK_4127, 1
	releaseall
	end

	.balign 4
_0394:

	step 2, 1
	step 75, 1
	step 14, 5
	step_end
	.balign 4
_03A4:

	step 2, 1
	step 75, 1
	step 14, 4
	step_end
	.balign 4
_03B4:

	step 2, 1
	step 75, 1
	step 14, 3
	step_end
	.balign 4
_03C4:

	step 2, 1
	step 75, 1
	step 14, 2
	step_end
	.balign 4
_03D4:

	step 2, 1
	step 75, 1
	step 14, 1
	step_end
	.balign 4
_03E4:

	step 2, 1
	step 75, 1
	step_end
	.balign 4
_03F0:

	step 3, 1
	step 75, 1
	step_end
	.balign 4
_03FC:

	step 3, 1
	step 75, 1
	step 15, 1
	step_end
	.balign 4
_040C:

	step 65, 2
	step 3, 1
	step_end
	.balign 4
_0418:

	step 63, 2
	step 3, 1
	step_end
	.balign 4
_0424:

	step 63, 2
	step 2, 1
	step_end
	.balign 4
_0430:

	step 15, 5
	step 1, 1
	step_end
	.balign 4
_043C:

	step 15, 4
	step 1, 1
	step_end
	.balign 4
_0448:

	step 15, 3
	step 1, 1
	step_end
	.balign 4
_0454:

	step 15, 2
	step 1, 1
	step_end
	.balign 4
_0460:

	step 15, 1
	step 1, 1
	step_end
	.balign 4
_046C:

	step 1, 1
	step_end
	.balign 4
_0474:

	step 14, 1
	step 1, 1
	step_end
// estatuas da entrada: o quadro do GBA (Palm205_Board), so o titulo; com a insignia, o "Certified Trainer" do HGSS
scr_seq_T02GYM0101_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	buffer_players_name 0
	check_badge BADGE_RISING, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_StatueCertified
	npc_msg 9
	wait_button
	closemsg
	releaseall
	end

_HT_StatueCertified:
	npc_msg 10
	wait_button
	closemsg
	releaseall
	end
	.balign 4
