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

.include "data/scr_seq/include/event_T05R0701.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"


// text archive to grab from: 482.txt
// Hollowtide (09/12, Tidemouth etapa 3): Tidemouth Grand Hotel (GBA PalmGrandHotel, Palm271_*) no 1o andar da
// Radio Tower de Lavender. A porta da cidade so abre depois do complexo (gatilho 015 do overlay 0815). A recepcionista
// oferece o descanso de graca e cura o time (Palm271_Reception); o concierge, o funcionario na escada, o do elevador e
// os tres hospedes falam como no GBA. O AZUMARILL mascote fica de fora: sem sprite parado de AZUMARILL. Saem o
// diretor, as placas do predio e o cartaz da Poke Flute da Radio Tower.

.data

scrdef scr_seq_T05R0701_000
scrdef scr_seq_T05R0701_001
scrdef scr_seq_T05R0701_002
scrdef scr_seq_T05R0701_003
scrdef scr_seq_T05R0701_004
scrdef scr_seq_T05R0701_005
scrdef scr_seq_T05R0701_006
scrdef_end

// recepcionista (Palm271_Reception): descansar cura o time
scr_seq_T05R0701_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 0
	wait_button
	npc_msg 1
	yesno VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_HotelNo
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	play_fanfare SEQ_ME_ASA
	wait_fanfare
	heal_party
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

_HT_HotelNo:
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

// concierge (Palm271_Concierge)
scr_seq_T05R0701_001:
	simple_npc_msg 4
	end

// funcionario na escada (Palm271_Staff)
scr_seq_T05R0701_002:
	simple_npc_msg 5
	end

// homem do elevador (Palm271_Elevator)
scr_seq_T05R0701_003:
	simple_npc_msg 6
	end

// hospedes (Palm271_Guest1-3)
scr_seq_T05R0701_004:
	simple_npc_msg 7
	end

scr_seq_T05R0701_005:
	simple_npc_msg 8
	end

scr_seq_T05R0701_006:
	simple_npc_msg 9
	end
	.balign 4
