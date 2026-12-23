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

// (17/12, etapa 2a) MUSICA DA CYNTHIA: a do encontro e esta constante; a da luta vem da classe
// TRAINERCLASS_CHAMPION_CYNTHIA em src/music_tables.c (0775). 18/12: as definitivas, os temas do Platinum
// (SEQ_EYE_CHAMP e SEQ_BA_CHANP, copiados da ROM do Platinum no build: sdat_musica.py, musica.json); sem a ROM do
// Platinum as vagas recebem as provisorias de 17/12 (o tema do Eusine e a luta do campeao do HGSS).
.equ HT_MUS_CYNTHIA_ENCONTRO, SEQ_HT_CYNTHIA_ENCONTRO
// (17/12, etapa 2b) MUSICA DO TAVINHO -- ponto de troca: o GBA toca MUS_VS_KYOGRE_GROUDON antes da luta (playbgm do
// Palm240_Scene); provisoria: a luta contra o Kyogre/Groudon do HGSS (SEQ_GS_VS_KODAI, o arranjo do HGSS do mesmo
// tema). A da luta vem da classe do slot 476 (PKMN_TRAINER_RED, 0100). A musica do mapa (montanha) e a do header.
.equ HT_MUS_TAVINHO, SEQ_GS_VS_KODAI

// (23/12) comando novo do hg-engine (RunNewCommand, scrcmd 208): 100 = clima na hora (src/ht_clima.c, script_new_cmds.c)
.equ HT_NEW_CMD_SET_WEATHER, 100


// Hollowtide (17/12, Cap. 12 etapa 1b): header MAP_T31 (Mt. Silver por fora) = Storm Ridge e Storm Summit (e as 18
// linhas de cima da Storm Trail). Os scripts 000-002 do HGSS ficam como estao (o Cameron e a placa do Mt. Silver, na
// celula antiga 25,8, sem acesso). Novo: a placa da cabana da Joy na crista (003, Palm230_SignPost, 16,37 do GBA).
// (17/12, etapa 2a) a placa passa a usar a janela de placa do HGSS (como a do Mt. Silver, 002); a Cynthia na boca da
// escada longa (GBA Palm230_*): 004 os gatilhos (17-18,14), 005 falar com ela, 006 no header (tipo 3): vencida, ela
// fica de lado (19,13), como o Palm230_OnTransition; 007 o Leon (copia do objeto do MAP_R28, para ele nao sumir
// na divisa da linha 18). Textos no banco 636 (o 0 e o do HGSS).
// (17/12, etapa 2b) o cume (GBA PalmStormSummit, Palm240_*/Palm242_*): 008 falar com o Tavinho (objeto 7), 009 falar
// com o Doge (objeto 8; o Mega Ring se o jogador saiu antes), 010 a cena (gatilhos 11-12,9: a luta com o Tavinho,
// slot 476, o Medalhao, o Doge chega, a entrega e o epilogo), 011 o vento na boca da caverna (7,14), 012 no header ao
// carregar o mapa (tipo 2: o Doge escondido antes do epilogo), 013 o fim (tabela de quadros, VAR_HT_EPILOGUE = 2: a
// volta do epilogo, a tela final e o Mega Ring); o 006 tambem poe o Doge no lugar dele depois do epilogo.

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
scrdef scr_seq_T31_008
scrdef scr_seq_T31_009
scrdef scr_seq_T31_010
scrdef scr_seq_T31_011
scrdef scr_seq_T31_012
scrdef scr_seq_T31_013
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
// para a esquerda (Palm230_CynthiaAside); (etapa 2b) depois do epilogo, o Doge fica em (12,7) do cume (122,273),
// olhando para baixo (Palm240_DogeHere)
scr_seq_T31_006:
	goto_if_unset FLAG_HT_CYNTHIA_DONE, _HT_DogeLugar
	move_person_facing 5, 123, 0, 301, DIR_WEST
	set_object_movement_type 5, 16
_HT_DogeLugar:
	compare VAR_HT_EPILOGUE, 2
	goto_if_lt _HT_Fim
	move_person_facing 8, 122, 0, 273, DIR_SOUTH
	set_object_movement_type 8, 15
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

// ---------------------------------------------------------------------------------------------------------------
// o cume (etapa 2b)

// falar com o Tavinho (Palm240_Tavinho): antes da luta ele so olha; depois, a fala de depois
scr_seq_T31_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_unset FLAG_HT_SUMMIT_DONE, _HT_Solta
	buffer_players_name 0
	npc_msg 22
	wait_button
	closemsg
_HT_Solta:
	releaseall
	end

// falar com o Doge (Palm240_Doge): o Mega Ring, se o jogador saiu antes de receber; depois, a fala de depois
scr_seq_T31_009:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_unset FLAG_HT_RECEIVED_KEY_STONE, _HT_DogeKeyStone
	npc_msg 23
	wait_button
	closemsg
	releaseall
	end

_HT_DogeKeyStone:
	call _HT_DaKeyStone
	releaseall
	end

// a cena (Palm240_Scene): o jogador olha para cima, o Tavinho fala, o grito do Kyogre e a luta (TRAINER_MAXIE_MOSSDEEP
// do GBA = slot 476: Pelipper, Swampert, Scizor, Garchomp, Urshifu e o Kyogre com a Blue Orb, que vira Primal ao
// entrar); depois o Medalhao, o Doge chega, a entrega e o epilogo (VAR_HT_EPILOGUE = 1, warp para a camara)
scr_seq_T31_010:
	goto_if_set FLAG_HT_SUMMIT_DONE, _HT_Fim
	lockall
	apply_movement obj_player, _HT_OlhaCima
	wait_movement
	npc_msg 12
	wait_button
	closemsg
	play_cry SPECIES_KYOGRE, 0
	wait_cry
	npc_msg 13
	wait_button
	closemsg
	play_bgm HT_MUS_TAVINHO
	trainer_battle 476, 0, 0, 0   // Tavinho (TRAINER_MAXIE_MOSSDEEP do GBA)
	check_battle_won VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_Perdeu
	setflag FLAG_HT_SUMMIT_DONE
	buffer_players_name 0
	npc_msg 14
	wait_button
	npc_msg 15
	wait_button
	closemsg
	clearflag FLAG_HT_HIDE_SUMMIT_DOGE
	show_person 8
	apply_movement 8, _HT_DogeChega
	wait_movement
	npc_msg 16
	wait_button
	npc_msg 17
	wait_button
	closemsg
	// no GBA a entrega vem com a tela ja escura; no HGSS a tela escura (brilho das duas telas) apaga tambem a caixa de
	// texto: a fala vem logo antes de escurecer
	npc_msg 18
	wait_button
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	setvar VAR_HT_EPILOGUE, 1
	warp MAP_D52R0103, 0, 19, 15, DIR_NORTH
	releaseall
	end

// o vento (Palm242_HollowWind): antes do Tavinho, a boca da caverna (7,13) nao deixa entrar; o jogador desce um passo
scr_seq_T31_011:
	goto_if_set FLAG_HT_SUMMIT_DONE, _HT_Fim
	lockall
	npc_msg 26
	wait_button
	closemsg
	apply_movement obj_player, _HT_DesceUm
	wait_movement
	releaseall
	end

// no header ao carregar o mapa (tipo 2, antes dos objetos; Palm240_HideDoge/DogeHere): o Doge do cume so aparece
// depois do epilogo (antes, so pela cena, com show_person)
scr_seq_T31_012:
	compare VAR_HT_EPILOGUE, 2
	goto_if_ge _HT_DogeAparece
	setflag FLAG_HT_HIDE_SUMMIT_DOGE
	end

_HT_DogeAparece:
	clearflag FLAG_HT_HIDE_SUMMIT_DOGE
	end

// o fim (Palm240_Ending; tabela de quadros com VAR_HT_EPILOGUE = 2): de volta do epilogo, horas depois; o Doge fala;
// a tela final; o Mega Ring (Palm240_GiveKeyStone)
scr_seq_T31_013:
	lockall
	setvar VAR_HT_EPILOGUE, 3
	wait 30, VAR_SPECIAL_RESULT
	npc_msg 19
	// (23/12) "The storm was gone.": a trovoada para aqui, com a fala na tela (comando novo 100 do hg-engine,
	// src/ht_clima.c: clima 0 na hora); com VAR_HT_EPILOGUE >= 3 o cabecalho da trilha e do cume tambem volta limpo
	RunNewCommand HT_NEW_CMD_SET_WEATHER, 0
	wait_button
	npc_msg 20
	wait_button
	closemsg
	wait 30, VAR_SPECIAL_RESULT
	// a tela final: no GBA a frase aparece com a tela escura; no HGSS a tela escura apaga tambem a caixa de texto, entao
	// a frase vem e a tela escurece logo depois, fica escura um tempo e volta
	npc_msg 21
	wait_button
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	wait 90, VAR_SPECIAL_RESULT
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	wait 30, VAR_SPECIAL_RESULT
	call _HT_DaKeyStone
	releaseall
	end

// o Mega Ring (Palm240_GiveKeyStone): o Doge entrega e da a dica da caverna. No GBA ter o Mega Ring na bolsa libera a
// Mega Evolucao; no hg-engine quem libera e a FLAG_MEGA_EVOLUTION_ENABLED (2518, a flag do proprio hg-engine)
_HT_DaKeyStone:
	goto_if_set FLAG_HT_RECEIVED_KEY_STONE, _HT_Volta
	buffer_players_name 0
	npc_msg 24
	wait_button
	closemsg
	setvar VAR_SPECIAL_x8004, ITEM_MEGA_RING
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	setflag FLAG_HT_RECEIVED_KEY_STONE
	setflag FLAG_MEGA_EVOLUTION_ENABLED
	npc_msg 25
	wait_button
	closemsg
_HT_Volta:
	return

	.balign 4
_HT_DogeChega:
	step MOVEMENT_STEP_UP, 4
	step MOVEMENT_STEP_LEFT, 1
	step MOVEMENT_STEP_UP, 1
	step 36, 1
	step_end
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
