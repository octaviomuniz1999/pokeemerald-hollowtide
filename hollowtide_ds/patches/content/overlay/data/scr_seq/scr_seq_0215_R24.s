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
.include "data/scr_seq/include/event_R24.inc"

// Hollowtide (02/12): header da Route 24 = Route 13 (PalmRoute13), a direita da Route 7. Os tres treinadores lutam
// pela visao (std_npc_trainer, falas do 0100); os NPCs e o gatilho do Rocket da Route 24 sairam (0746/0747). A placa
// oeste (2,15) fica na celula (7,10), da Route 7 (script 005 da Route 9), mas e lida de baixo, da celula (7,11): o
// HGSS so carrega os eventos do header em que o jogador esta, entao a placa tambem entra aqui. Textos no banco 362.

// text archive to grab from: 362.txt

.data

scrdef scr_seq_R24_000
scrdef scr_seq_R24_001
scrdef scr_seq_R24_002
scrdef scr_seq_R24_003
scrdef scr_seq_R24_004
scrdef_end

// Route 13: placa oeste (Palm251_SignWest), lida da estrada abaixo dela
scr_seq_R24_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

// sem uso (eram os NPCs, o gatilho e o script de nivel do Rocket da Route 24)
scr_seq_R24_001:
scr_seq_R24_002:
scr_seq_R24_003:
scr_seq_R24_004:
	end
	.balign 4
