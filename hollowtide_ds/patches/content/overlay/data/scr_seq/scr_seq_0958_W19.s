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

.include "data/scr_seq/include/event_W19.inc"


// Hollowtide (03/12): header da Route 19 de Kanto (MAP_W19) = Route 10 (PalmRoute10, a costa dos farois), entre
// Voltara e Tidemouth. Os treinadores lutam pela visao (std_npc_trainer, falas do 0100). As placas sul e do farol do
// GBA (scripts 004-005); a placa norte cai nas celulas de Voltara (script 015 do overlay 0827). Os scripts 000-003
// eram os operarios da obra da Route 19 (sairam): ficam vazios para os .equ do include. Textos no banco 740.

// text archive to grab from: 740.txt

.data

scrdef scr_seq_W19_000
scrdef scr_seq_W19_001
scrdef scr_seq_W19_002
scrdef scr_seq_W19_003
scrdef scr_seq_W19_004
scrdef scr_seq_W19_005
scrdef_end

// sem evento (os operarios da Route 19 sairam)
scr_seq_W19_000:
scr_seq_W19_001:
scr_seq_W19_002:
scr_seq_W19_003:
	end

// Route 10: placa sul (Palm200_SignSouth)
scr_seq_W19_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

// Route 10: placa do farol (Palm200_SignBeacon)
scr_seq_W19_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end
	.balign 4
