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
.include "data/scr_seq/include/event_T11R0701.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (03/12, Voltara etapa 2): saguao da Silph Co. de Saffron = Data Center 1F (PalmDataCenter1F). Os dois
// recrutas da Team Palm (Palm193_Grunt1/2) sao objetos com visao e _std_npc_trainer (treinadores 449 e 450, falas no
// Trainers.c); as duas telas (Palm193_Screen) usam o script 003. O elevador leva direto ao 2o andar (no GBA, uma
// escada). O script de nivel da Silph (Steven, ROTOM do HGSS) sai. Textos no banco 537.

// text archive to grab from: 537.txt

.data

scrdef scr_seq_T11R0701_000
scrdef scr_seq_T11R0701_001
scrdef scr_seq_T11R0701_002
scrdef scr_seq_T11R0701_003
scrdef scr_seq_T11R0701_004
scrdef scr_seq_T11R0701_005
scrdef_end

// as telas (Palm193_Screen)
scr_seq_T11R0701_003:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

// sem uso: a recepcionista e o guarda viraram os recrutas; o Steven e o script de nivel saem
scr_seq_T11R0701_000:
scr_seq_T11R0701_001:
scr_seq_T11R0701_002:
scr_seq_T11R0701_004:
scr_seq_T11R0701_005:
	end
	.balign 4
