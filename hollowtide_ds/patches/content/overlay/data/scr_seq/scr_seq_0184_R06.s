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

.include "data/scr_seq/include/event_R06.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"

// Hollowtide (01/12): header da Route 6 = Route 5 (PalmRoute05) e a faixa sul de Pillarton (y 32-43 do GBA, que cai
// nas celulas da Route 5): placas da Route 5, o Tchum, a placa da cidade e as portas trancadas. Textos no banco 334.
// (18/12) Tambem a placa leste da Route 12 (as 6 colunas do leste da Route 12 caem nas celulas da Route 5).

// text archive to grab from: 334.txt

.data

scrdef scr_seq_R06_000
scrdef scr_seq_R06_001
scrdef scr_seq_R06_002
scrdef scr_seq_R06_003
scrdef scr_seq_R06_004
scrdef scr_seq_R06_005
scrdef_end

// Route 5: placa norte (Palm120_SignNorth)
scr_seq_R06_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

// Route 5: placa sul (Palm120_SignSouth)
scr_seq_R06_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

// Pillarton: Tchum, o lider, na rua antes da agua voltar (Palm130_Tchum; some com FLAG_HT_PILLARTON_WATER)
scr_seq_R06_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_HT_PILLARTON_WATER, _HT_TchumDepois
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

_HT_TchumDepois:
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

// Pillarton: placa da cidade (Palm130_CitySign)
scr_seq_R06_003:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 4
	wait_button
	closemsg
	releaseall
	end

// Pillarton: porta trancada (Palm280_DoorLocked)
scr_seq_R06_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 5
	wait_button
	closemsg
	releaseall
	end

// (18/12) Route 12: placa leste (Palm250_SignEast), na coluna 37 da Route 12, que cai nas celulas da Route 5; na janela
// de placa do HGSS (como a placa da Route 12 de Kanto, scr_seq_R12_003)
scr_seq_R06_005:
	scrcmd_055 2, 0
	scrcmd_057 3
	scrcmd_058
	trainer_tips 6, VAR_SPECIAL_RESULT
	callstd std_signpost
	end

	.balign 4
