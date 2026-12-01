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
.include "data/scr_seq/include/event_R25.inc"

// Hollowtide (01/12): header da Route 25 = Route 6 (PalmRoute06), a leste de Pillarton. Ficam a placa leste e o santuario do GBA (a
// oeste fica na zona de Pillarton: a coluna 3 cai numa celula com o header dela); os eventos da Route 25 do HGSS (Misty, Suicune, Eusine, o gatilho da casa do Bill)
// saem, e o script de nivel tambem (0734). Os treinadores lutam pela visao (std_npc_trainer, falas do 0100). Textos
// no banco 363.

// text archive to grab from: 363.txt

.data

scrdef scr_seq_R25_000
scrdef scr_seq_R25_001
scrdef scr_seq_R25_002
scrdef scr_seq_R25_003
scrdef scr_seq_R25_004
scrdef scr_seq_R25_005
scrdef scr_seq_R25_006
scrdef scr_seq_R25_007
scrdef scr_seq_R25_008
scrdef scr_seq_R25_009
scrdef_end

// sem uso (gatilhos, objetos escondidos e scripts de nivel da Route 25 do HGSS)
scr_seq_R25_000:
scr_seq_R25_001:
scr_seq_R25_002:
scr_seq_R25_003:
scr_seq_R25_004:
scr_seq_R25_007:
scr_seq_R25_008:
scr_seq_R25_009:
	end

// Route 6: placa leste (Palm140_SignEast)
scr_seq_R25_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

// Route 6: o santuario (Palm140_Shrine)
scr_seq_R25_006:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end
	.balign 4
