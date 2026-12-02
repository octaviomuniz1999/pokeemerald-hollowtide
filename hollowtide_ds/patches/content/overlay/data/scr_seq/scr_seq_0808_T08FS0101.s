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

.include "data/scr_seq/include/event_T08FS0101.inc"


// text archive to grab from: 513.txt

// Hollowtide (02/12, Horizon etapa 3): o Mart de Fuchsia = o Mart de Horizon (GBA MossdeepCity_Mart). Script novo 004:
// o marinheiro do GBA (Palm171_MartSailor), mensagem 4 do banco 513.

.data


scrdef scr_seq_T08FS0101_000
scrdef scr_seq_T08FS0101_001
scrdef scr_seq_T08FS0101_002
scrdef scr_seq_T08FS0101_003
scrdef scr_seq_T08FS0101_004
scrdef_end

scr_seq_T08FS0101_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	callstd std_mart_intro
	holdmsg
	setvar VAR_SPECIAL_x8004, 24
	callstd std_special_mart
	releaseall
	end

scr_seq_T08FS0101_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	callstd std_mart_intro
	holdmsg
	setvar VAR_SPECIAL_x8004, 1
	callstd std_pokemart
	releaseall
	end

scr_seq_T08FS0101_002:
	simple_npc_msg 0
	end

scr_seq_T08FS0101_003:
	simple_npc_msg 2
	end
scr_seq_T08FS0101_004:
	simple_npc_msg 4
	end
	.balign 4
