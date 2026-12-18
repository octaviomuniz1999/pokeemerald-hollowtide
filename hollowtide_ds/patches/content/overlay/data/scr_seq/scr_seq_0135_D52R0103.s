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

.include "data/scr_seq/include/event_D52R0103.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (17/12, Cap. 12 etapa 2b): a camara da Embedded Tower (MAP_D52R0103, "Marine Cave") = o epilogo do GBA
// (PalmMarineEpilogue, Palm241_*). O Rayquaza do HGSS sai: o objeto 0 e o Kyogre (boneco parado do HGSS) e o 1 e o
// Doge (provisorio da Liga). 001 = a cena (tabela de quadros do header, VAR_HT_EPILOGUE = 1, vindo do cume): o jogador
// fica invisivel, "Marine Cave, Hoenn.", o Doge sobe um passo, o grito do Kyogre, a fala, o brilho da orbe, o Kyogre
// some, "sealed", VAR_HT_EPILOGUE = 2 e a volta ao cume (11,8), onde o fim continua (overlay 0949, script 013).
// 000 (o Kyogre) e 002 (o Doge): so por seguranca, o jogador nao fala com eles (fica travado e invisivel). 003: nada.
// Textos no banco 150 (o da camara no HGSS).

// (17/12, etapa 2b) MUSICA DO EPILOGO: no GBA, MUS_ABNORMAL_WEATHER (header do PalmMarineEpilogue). 18/12: a do GBA
// (SEQ_HT_ABNORMAL_WEATHER, MIDI + voicegroup do repositorio, sdat_musica.py), tambem no header 526 (headers.json).
.equ HT_MUS_EPILOGO, SEQ_HT_ABNORMAL_WEATHER

// text archive to grab from: 150.txt

.data


scrdef scr_seq_D52R0103_000
scrdef scr_seq_D52R0103_001
scrdef scr_seq_D52R0103_002
scrdef scr_seq_D52R0103_003
scrdef_end

// o Kyogre: so o grito
scr_seq_D52R0103_000:
	play_cry SPECIES_KYOGRE, 0
	wait_cry
	end

// a cena (Palm241_Scene). A tela chega escura do cume (o warp do script 010 do 0949) e clareia com o jogador ja
// invisivel; o Pokemon que segue o jogador, se houver, tambem some
scr_seq_D52R0103_001:
	lockall
	play_bgm HT_MUS_EPILOGO
	apply_movement obj_player, _HT_Some
	wait_movement
	scrcmd_729 VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _HT_SemParceiro
	apply_movement obj_partner_poke, _HT_Some
	wait_movement
_HT_SemParceiro:
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	npc_msg 0
	wait_button
	closemsg
	apply_movement 1, _HT_DogeSobe
	wait_movement
	play_cry SPECIES_KYOGRE, 0
	wait_cry
	npc_msg 1
	wait_button
	closemsg
	play_se SEQ_SE_GS_TAMA
	fade_screen 6, 1, 0, RGB_WHITE
	wait_fade
	hide_person 0
	fade_screen 6, 1, 1, RGB_WHITE
	wait_fade
	npc_msg 2
	wait_button
	closemsg
	setvar VAR_HT_EPILOGUE, 2
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	warp MAP_T31, 0, 121, 274, DIR_NORTH
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	releaseall
	end

// o Doge: so por seguranca
scr_seq_D52R0103_002:
scr_seq_D52R0103_003:
	end

	.balign 4
_HT_Some:
	step 69, 1
	step_end
	.balign 4
_HT_DogeSobe:
	step MOVEMENT_STEP_UP, 1
	step 36, 1
	step_end
	.balign 4
