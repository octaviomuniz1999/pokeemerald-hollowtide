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
.include "data/scr_seq/include/event_R16R0301.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (02/12): header MAP_R16R0301 = Passway Village (PalmPassway), ao norte da Route 8. O cabecalho e
// ajustado no arm9 (0750): banco de textos 354 (era o 3, as falas de golpes das batalhas) e a musica de Azalea.
// NPCs, placas, a fonte termal (descanso que cura o time) e a escada do guardiao: como no GBA, ela so abre no
// pos-jogo (FLAG_HT_POSTGAME_DATA, ligada pela convocacao do Doge no PC do quarto). No alto da escada, as setas (17-18,0)
// levam ao pe da Storm Trail (17/12). A placa da cidade e o menino estao na zona da Route 8 (as linhas de baixo da vila
// caem nas celulas dela). Textos no banco 354.

// text archive to grab from: 354.txt

.data

scrdef scr_seq_R16R0301_000
scrdef scr_seq_R16R0301_001
scrdef scr_seq_R16R0301_002
scrdef scr_seq_R16R0301_003
scrdef scr_seq_R16R0301_004
scrdef scr_seq_R16R0301_005
scrdef scr_seq_R16R0301_006
scrdef scr_seq_R16R0301_007
scrdef scr_seq_R16R0301_008
scrdef_end

// guardiao da escada (Palm181_Guardian)
scr_seq_R16R0301_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

// o velho que olha o cume (Palm181_Watcher)
scr_seq_R16R0301_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

// viajante (Palm181_Traveler)
scr_seq_R16R0301_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

// operario (Palm181_Worker)
scr_seq_R16R0301_003:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

// banhista (Palm181_Bather)
scr_seq_R16R0301_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

// mural na rocha (Palm181_Mural)
scr_seq_R16R0301_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end

// placa da trilha do cume (Palm181_StairSign)
scr_seq_R16R0301_006:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 6
	wait_button
	closemsg
	releaseall
	end

// fonte termal (Palm181_Spring): descansar cura o time
scr_seq_R16R0301_007:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 7
	yesno VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_SpringNo
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	play_fanfare SEQ_ME_ASA
	wait_fanfare
	heal_party
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	npc_msg 8
	wait_button
	closemsg
	releaseall
	end

_HT_SpringNo:
	closemsg
	releaseall
	end

// escada do guardiao (Palm181_StairGate): sem FLAG_HT_POSTGAME_DATA, fechada: o jogador volta um passo para baixo
scr_seq_R16R0301_008:
	goto_if_set FLAG_HT_POSTGAME_DATA, _HT_StairOk
	lockall
	npc_msg 9
	wait_button
	closemsg
	apply_movement obj_player, _HT_StepDown
	wait_movement
	releaseall
	end

_HT_StairOk:
	end

	.balign 4
_HT_StepDown:
	step MOVEMENT_STEP_DOWN, 1
	step_end
	.balign 4
