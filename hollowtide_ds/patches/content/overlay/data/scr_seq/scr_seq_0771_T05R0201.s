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

.include "data/scr_seq/include/event_T05R0201.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"


// Hollowtide (02/12, Passway etapa 2): a casa 1 de Lavender = a pousada de Passway (GBA PacifidlogTown_House1). O
// estalajadeiro oferece descanso, que cura o time (Palm182_Innkeeper); a hospede (Palm182_InnGuest) diz a fala base: as
// variantes dela (depois de Voltara e no pos-jogo) esperam as flags dessas partes. Os scripts 002-004 (os Pokemon da
// casa de Lavender) ficam, mas os objetos saem da sala. Textos no banco 478.
// (17/12, Cap. 12 etapa 2b) as variantes da hospede, como no GBA: depois de Voltara (FLAG_HT_VOLTARA_DONE) os trens,
// no pos-jogo (FLAG_HT_POSTGAME_DATA, a trilha do cume aberta) as nuvens; a do pos-jogo vale primeiro.

// text archive to grab from: 478.txt

.data


scrdef scr_seq_T05R0201_000
scrdef scr_seq_T05R0201_001
scrdef scr_seq_T05R0201_002
scrdef scr_seq_T05R0201_003
scrdef scr_seq_T05R0201_004
scrdef_end

// estalajadeiro (Palm182_Innkeeper): descansar cura o time
scr_seq_T05R0201_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	npc_msg 0
	wait_button
	npc_msg 5
	yesno VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _HT_InnNo
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	play_fanfare SEQ_ME_ASA
	wait_fanfare
	heal_party
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	npc_msg 6
	wait_button
	closemsg
	releaseall
	end

_HT_InnNo:
	npc_msg 7
	wait_button
	closemsg
	releaseall
	end

// a hospede (Palm182_InnGuest)
scr_seq_T05R0201_001:
	goto_if_set FLAG_HT_POSTGAME_DATA, _HT_GuestStorm
	goto_if_set FLAG_HT_VOLTARA_DONE, _HT_GuestTrains
	simple_npc_msg 1
	end

_HT_GuestTrains:
	simple_npc_msg 8
	end

_HT_GuestStorm:
	simple_npc_msg 9
	end

scr_seq_T05R0201_002:
	play_cry SPECIES_PSYDUCK, 0
	simple_npc_msg 2
	wait_cry
	end

scr_seq_T05R0201_003:
	play_cry SPECIES_NIDORINO, 0
	simple_npc_msg 3
	wait_cry
	end

scr_seq_T05R0201_004:
	play_cry SPECIES_PIDGEY, 0
	simple_npc_msg 4
	wait_cry
	end
	.balign 4
