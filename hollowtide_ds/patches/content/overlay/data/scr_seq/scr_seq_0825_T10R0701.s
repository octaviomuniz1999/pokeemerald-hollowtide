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

.include "data/scr_seq/include/event_T10R0701.inc"


// Hollowtide (17/12, Liga etapa 3): Hall da Fama (GBA EverGrandeCity_HallOfFame). O Doge (o boneco do Lance, ate a
// arte) entra com o jogador e fala as duas falas do GBA (banco 528); depois o registro, a estatistica e os creditos
// do HGSS (hof_credits liga a FLAG_GAME_CLEAR e manda o jogador para casa, como o GameClear do GBA).
// Sai o que o HGSS faz depois do registro e que Lunia nao tem: o S.S. Ticket (a cena da mae com o Prof. Elm,
// VAR_SCENE_PLAYERS_HOUSE_1F 3), o Pryce no Lake of Rage, o Red no Mt. Silver (FLAG_UNK_25F), a volta dos lendarios
// de Johto e Kanto e dos errantes. Esses testes liam FLAG_CAUGHT_MEWTWO e FLAG_CAUGHT_ZAPDOS, que em Lunia sao
// FLAG_HT_GIFT_ROTOM e FLAG_HT_VOLTARA_RELAY_1 (flags.json): nenhuma das duas e lida nem mexida aqui.
// Ficam as flags de sistema do HGSS ligadas no registro (FLAG_UNK_97E; FLAG_UNK_998 na 1a vez).

// text archive to grab from: 528.txt

.data


scrdef scr_seq_T10R0701_000
scrdef scr_seq_T10R0701_001
scrdef_end

scr_seq_T10R0701_001:
	stop_bgm 0
	end

scr_seq_T10R0701_000:
	scrcmd_609
	lockall
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	apply_movement obj_player, _0188
	apply_movement obj_T10R0701_wataru, _0194
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	buffer_players_name 0
	npc_msg 0
	wait_button
	npc_msg 1
	wait_button
	closemsg
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	apply_movement obj_player, _01A8
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	party_count_not_egg VAR_SPECIAL_RESULT
	hall_of_fame_anim VAR_SPECIAL_RESULT
	add_special_game_stat 23
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	goto_if_set FLAG_GAME_CLEAR, _01C3
	setflag FLAG_UNK_998
_01C3:
	setflag FLAG_UNK_97E
	hof_credits 0
	restore_overworld
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	releaseall
	end

	.balign 4
_0188:

	step 12, 14
	step 3, 2
	step_end
	.balign 4
_0194:

	step 12, 12
	step 3, 2
	step 15, 1
	step 2, 2
	step_end
	.balign 4
_01A8:

	step 0, 2
	step 12, 4
	step_end
	.balign 4
