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

.include "data/scr_seq/include/event_T11R0501.inc"


// text archive to grab from: 534.txt

.data


scrdef scr_seq_T11R0501_000
scrdef_end

// Hollowtide (03/12, Voltara etapa 4b): casa 1 de Voltara (MauvilleCity_House1 do GBA): o tecnico de computadores so
// fala (Palm192_House1Man); a TM29 do Mr. Psychic sai. Texto no banco 534.
scr_seq_T11R0501_000:
	simple_npc_msg 0
	end
	.balign 4
