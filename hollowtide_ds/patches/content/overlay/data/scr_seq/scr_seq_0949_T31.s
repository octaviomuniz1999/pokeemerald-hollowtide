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

.include "data/scr_seq/include/event_T31.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// (17/12, etapa 2a) MUSICA DA CYNTHIA -- ponto de troca: a do encontro e esta constante (provisoria: o tema do
// Eusine, SEQ_GS_E_MINAKI, o do HGSS mais proximo do tema de encontro do Platinum); a da luta vem da classe
// TRAINERCLASS_CHAMPION_CYNTHIA em src/music_tables.c (0775, provisoria: a do campeao do HGSS). A definitiva
// (sequencias do Platinum) entra numa etapa separada trocando so estas duas linhas.
.equ HT_MUS_CYNTHIA_ENCONTRO, SEQ_GS_E_MINAKI


// Hollowtide (17/12, Cap. 12 etapa 1b): header MAP_T31 (Mt. Silver por fora) = Storm Ridge e Storm Summit (e as 18
// linhas de cima da Storm Trail). Os scripts 000-002 do HGSS ficam como estao (o Cameron e a placa do Mt. Silver, na
// celula antiga 25,8, sem acesso). Novo: a placa da cabana da Joy na crista (003, Palm230_SignPost, 16,37 do GBA).
// (17/12, etapa 2a) a placa passa a usar a janela de placa do HGSS (como a do Mt. Silver, 002); a Cynthia na boca da
// escada longa (GBA Palm230_*): 004 os gatilhos (17-18,14), 005 falar com ela, 006 no header (tipo 3): vencida, ela
// fica de lado (19,13), como o Palm230_OnTransition; 007 o Leon (copia do objeto do MAP_R28, para ele nao sumir
// na divisa da linha 18). O Tavinho e o Doge sao da etapa 2b. Textos no banco 636 (o 0 e o do HGSS).

// text archive to grab from: 636.txt

.data


scrdef scr_seq_T31_000
scrdef scr_seq_T31_001
scrdef scr_seq_T31_002
scrdef scr_seq_T31_003
scrdef scr_seq_T31_004
scrdef scr_seq_T31_005
scrdef scr_seq_T31_006
scrdef scr_seq_T31_007
scrdef_end

scr_seq_T31_001:
	goto_if_unset FLAG_UNK_189, _001F
	clearflag FLAG_UNK_189
	end

_001F:
	get_weekday VAR_TEMP_x4000
	compare VAR_TEMP_x4000, 3
	goto_if_eq _0043
	compare VAR_TEMP_x4000, 5
	goto_if_eq _0043
	setflag FLAG_HIDE_CAMERON
	end

_0043:
	clearflag FLAG_HIDE_CAMERON
	end

scr_seq_T31_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 0
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _0171
	photo_album_is_full VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _0185
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 1
	closemsg
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	get_player_facing VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _00C2
	apply_movement obj_player, _019C
	apply_movement obj_T31_gsmiddleman1, _01E8
	goto _0110

_00C2:
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _00DD
	apply_movement obj_player, _01B4
	goto _0110

_00DD:
	compare VAR_SPECIAL_RESULT, 3
	goto_if_ne _0100
	apply_movement obj_player, _01D4
	apply_movement obj_T31_gsmiddleman1, _01E8
	goto _0110

_0100:
	apply_movement obj_player, _01C0
	apply_movement obj_T31_gsmiddleman1, _01E8
_0110:
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	scrcmd_729 VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _0137
	apply_movement obj_partner_poke, _01F4
	wait_movement
_0137:
	setflag FLAG_UNK_189
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	cameron_photo 77
	lockall
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	clearflag FLAG_UNK_189
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 2
	wait_button
	closemsg
	releaseall
	end

_0171:
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 5
	wait_button
	closemsg
	releaseall
	end

_0185:
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 3
	wait_button
	closemsg
	releaseall
	end

	.byte 0x00, 0x00, 0x00
	.balign 4
_019C:

	step 15, 1
	step 12, 2
	step 14, 1
	step 12, 3
	step 33, 1
	step_end
	.balign 4
_01B4:

	step 12, 3
	step 33, 1
	step_end
	.balign 4
_01C0:

	step 12, 1
	step 14, 1
	step 12, 3
	step 33, 1
	step_end
	.balign 4
_01D4:

	step 12, 1
	step 15, 1
	step 12, 3
	step 33, 1
	step_end
	.balign 4
_01E8:

	step 63, 1
	step 32, 1
	step_end
	.balign 4
_01F4:

	step 15, 1
	step 12, 1
	step 1, 1
	step_end
scr_seq_T31_002:
	scrcmd_055 2, 0
	scrcmd_057 3
	scrcmd_058
	trainer_tips 0, VAR_SPECIAL_RESULT
	callstd std_signpost
	end

// Storm Ridge: placa da cabana da Joy (Palm230_SignPost: POKEMON LEAGUE FIELD POST), na janela de placa do HGSS
scr_seq_T31_003:
	scrcmd_055 2, 0
	scrcmd_057 3
	scrcmd_058
	trainer_tips 1, VAR_SPECIAL_RESULT
	callstd std_signpost
	end

// gatilhos da Cynthia (Palm230_CynthiaStop): o jogador olha para cima e ela fala; depois da luta, nada
scr_seq_T31_004:
	goto_if_set FLAG_HT_CYNTHIA_DONE, _HT_Fim
	lockall
	apply_movement obj_player, _HT_OlhaCima
	wait_movement
	goto _HT_CynthiaFala

// falar com a Cynthia (Palm230_Cynthia)
scr_seq_T31_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_CYNTHIA_DONE, _HT_CynthiaDepois
	goto _HT_CynthiaFala

// Palm230_CynthiaTalk: aviso, "Will you turn back?"; SIM -> recua; NAO duas vezes -> luta (TRAINER_STEVEN do GBA =
// slot 503); depois a Joy sobe e cura, a Cynthia sai da frente e a FLAG_HT_CYNTHIA_DONE liga
_HT_CynthiaFala:
	play_bgm HT_MUS_CYNTHIA_ENCONTRO
	npc_msg 3
	wait_button
	npc_msg 4
	yesno VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Recua
	npc_msg 5
	wait_button
	npc_msg 4
	yesno VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Recua
	npc_msg 7
	wait_button
	closemsg
	trainer_battle 503, 0, 0, 0   // Cynthia (TRAINER_STEVEN do GBA)
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Perdeu
	npc_msg 8
	wait_button
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	play_fanfare SEQ_ME_ASA
	wait_fanfare
	heal_party
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	npc_msg 9
	wait_button
	closemsg
	apply_movement 5, _HT_CynthiaDeLado
	wait_movement
	setflag FLAG_HT_CYNTHIA_DONE
	npc_msg 10
	wait_button
	closemsg
	releaseall
	end

// Palm230_TurnBack: o agradecimento, a musica do mapa volta e o jogador desce um passo
_HT_Recua:
	npc_msg 6
	wait_button
	closemsg
	reset_bgm
	apply_movement obj_player, _HT_DesceUm
	wait_movement
	releaseall
	end

_HT_CynthiaDepois:
	npc_msg 10
	wait_button
	closemsg
	releaseall
	end

_HT_Perdeu:
	white_out
	releaseall
	end

// no header (tipo 3, a cada carga dos objetos): vencida, a Cynthia fica de lado (19,13 da crista = 123,301), olhando
// para a esquerda (Palm230_CynthiaAside)
scr_seq_T31_006:
	goto_if_unset FLAG_HT_CYNTHIA_DONE, _HT_Fim
	move_person_facing 5, 123, 0, 301, DIR_WEST
	set_object_movement_type 5, 16
_HT_Fim:
	end

// o Leon visto do alto da trilha (copia do objeto do MAP_R28 na mesma posicao): a fala de depois (Palm220_Leon)
scr_seq_T31_007:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 11
	wait_button
	closemsg
	releaseall
	end

	.balign 4
_HT_OlhaCima:
	step 36, 1
	step_end
	.balign 4
_HT_DesceUm:
	step MOVEMENT_STEP_DOWN, 1
	step_end
	.balign 4
_HT_CynthiaDeLado:
	step MOVEMENT_STEP_RIGHT, 1
	step 38, 1
	step_end
	.balign 4
