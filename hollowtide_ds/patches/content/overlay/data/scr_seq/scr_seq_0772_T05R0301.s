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

.include "data/scr_seq/include/event_T05R0301.inc"


// Hollowtide (02/12, Passway etapa 2): a casa 2 de Lavender = a casa da ancia de Passway (GBA SootopolisCity_House7):
// a ancia (000, Palm182_Elder) e a neta (001, novo; Palm182_ElderGrandkid). Textos no banco 479.

// text archive to grab from: 479.txt

.data


scrdef scr_seq_T05R0301_000
scrdef scr_seq_T05R0301_001
scrdef_end

scr_seq_T05R0301_000:
	simple_npc_msg 0
	end

scr_seq_T05R0301_001:
	simple_npc_msg 1
	end
	.balign 4
