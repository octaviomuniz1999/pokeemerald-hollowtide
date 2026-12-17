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

.include "data/scr_seq/include/event_R28.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"


// Hollowtide (17/12, Cap. 12 etapa 2a): header MAP_R28 (Route 28) = a Storm Trail (GBA PalmStormTrail), menos as 18
// linhas de cima (MAP_T31). Os scripts 000-001 do HGSS ficam como estao (o 000 era o script de nivel, que sai no 0773;
// o 001 e a placa da Route 28, na celula antiga 26-27,8, sem acesso). Novos, do GBA (cenas unicas, sem luta):
// 002 Palm220_StevenScene (gatilhos 19-20,38), 003 Palm220_LeonScene (gatilhos 7-11,20), 004 Palm220_Steven e 005
// Palm220_Leon (falar com eles depois). O Metagross e o Charizard nao aparecem (decisao do diretor, 17/12); o grito do
// Charizard na cena do Leon fica, como no GBA. Textos no banco 371 (o da Route 28; a 0 e a placa do HGSS).

// text archive to grab from: 371.txt

.data


scrdef scr_seq_R28_000
scrdef scr_seq_R28_001
scrdef scr_seq_R28_002
scrdef scr_seq_R28_003
scrdef scr_seq_R28_004
scrdef scr_seq_R28_005
scrdef_end

scr_seq_R28_000:
	setvar VAR_UNK_4126, 0
	end

scr_seq_R28_001:
	direction_signpost 0, 1, 2, VAR_SPECIAL_RESULT
	scrcmd_057 3
	scrcmd_058
	scrcmd_060 VAR_SPECIAL_RESULT
	callstd std_signpost
	end

// cena do Steven (Palm220_StevenScene): o jogador olha para a direita e o Steven fala, uma vez so
scr_seq_R28_002:
	goto_if_set FLAG_HT_STEVEN_MET, _HT_Fim
	lockall
	apply_movement obj_player, _HT_OlhaDireita
	wait_movement
	npc_msg 1
	wait_button
	closemsg
	setflag FLAG_HT_STEVEN_MET
	releaseall
	end

// cena do Leon (Palm220_LeonScene): o jogador olha para cima, o grito do Charizard e a fala, uma vez so
scr_seq_R28_003:
	goto_if_set FLAG_HT_LEON_MET, _HT_Fim
	lockall
	apply_movement obj_player, _HT_OlhaCima
	wait_movement
	play_cry SPECIES_CHARIZARD, 0
	wait_cry
	npc_msg 3
	wait_button
	closemsg
	setflag FLAG_HT_LEON_MET
	releaseall
	end

_HT_Fim:
	end

// Steven depois (Palm220_Steven)
scr_seq_R28_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

// Leon depois (Palm220_Leon)
scr_seq_R28_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

	.balign 4
_HT_OlhaDireita:
	step MOVEMENT_WALK_IN_PLACE_FACE_RIGHT, 1
	step_end
	.balign 4
_HT_OlhaCima:
	step 36, 1
	step_end
	.balign 4
