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

.include "data/scr_seq/include/event_R26R0101.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"


// Hollowtide (17/12, Cap. 12 etapa 2a): a casa de descanso da Route 26 (MAP_R26R0101) = a cabana da Joy na Storm Ridge
// (GBA PalmStormCabin). 000 = a Joy (Palm231_Joy: fala, cura e "Please be careful"; depois da Cynthia, a outra fala),
// no lugar da mulher do HGSS, que ja curava aqui (mesma sequencia de cura); 001 = a Chansey (Palm231_Chansey: grito e
// fala). Textos no banco 366 (o desta casa), mensagens 0-3 trocadas pelas do GBA.

// text archive to grab from: 366.txt

.data


scrdef scr_seq_R26R0101_000
scrdef scr_seq_R26R0101_001
scrdef_end

scr_seq_R26R0101_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_CYNTHIA_DONE, _HT_JoyDepois
	npc_msg 0
	goto _HT_Cura

_HT_JoyDepois:
	npc_msg 1
_HT_Cura:
	wait_button
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	play_fanfare SEQ_ME_ASA
	wait_fanfare
	heal_party
	scrcmd_436
	restore_overworld
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

scr_seq_R26R0101_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	play_cry SPECIES_CHANSEY, 0
	npc_msg 3
	wait_cry
	wait_button
	closemsg
	releaseall
	end
	.balign 4
