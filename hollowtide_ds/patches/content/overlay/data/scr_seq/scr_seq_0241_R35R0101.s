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

.include "data/scr_seq/include/event_R35R0101.inc"


// Hollowtide (24/12): a casa de portao entre a Route 3 e Ferralia. O porteiro entregava o Spearow "Kenya" do HGSS e a
// moca falava do Radio Card: saem os dois (nenhum presente, item ou flag). Cada um tem uma fala antes e outra depois da
// insignia do Vessel (BADGE_PLAIN). Textos no banco 388 (hollowtide_ds/data/texts.json).


// text archive to grab from: 388.txt

.data


scrdef scr_seq_R35R0101_000
scrdef scr_seq_R35R0101_001
scrdef_end

// porteiro
scr_seq_R35R0101_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	check_badge BADGE_PLAIN, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_GuardAfter
	npc_msg 0
	goto _HT_End

_HT_GuardAfter:
	npc_msg 1
	goto _HT_End

// viajante
scr_seq_R35R0101_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	check_badge BADGE_PLAIN, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_TravelerAfter
	npc_msg 2
	goto _HT_End

_HT_TravelerAfter:
	npc_msg 3
_HT_End:
	wait_button
	closemsg
	releaseall
	end
	.balign 4
