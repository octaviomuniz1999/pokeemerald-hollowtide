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

.include "data/scr_seq/include/event_T09PC0101.inc"


// Hollowtide (09/12): Centro de Cinnabar = Centro de Tidemouth (PacifidlogTown_PokemonCenter_1F no GBA). Os dois NPCs
// do HGSS falam as falas do velho e da moca do GBA (Palm202_PcOldMan, Palm202_PcWoman); o script 003 e a menina do
// GBA (Palm202_PcGirl), um objeto novo. Textos no banco 520.

// text archive to grab from: 520.txt

.data


scrdef scr_seq_T09PC0101_000
scrdef scr_seq_T09PC0101_001
scrdef scr_seq_T09PC0101_002
scrdef scr_seq_T09PC0101_003
scrdef_end

scr_seq_T09PC0101_000:
	setvar VAR_SPECIAL_x8007, 0
	callstd std_nurse_joy
	end

scr_seq_T09PC0101_001:
	simple_npc_msg 0
	end

scr_seq_T09PC0101_002:
	simple_npc_msg 1
	end

// menina (Palm202_PcGirl)
scr_seq_T09PC0101_003:
	simple_npc_msg 2
	end
	.balign 4
