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

.include "data/scr_seq/include/event_T20R0202.inc"
.include "data/scr_seq/include/hollowtide_flags.inc"


// Hollowtide (17/12, pos-creditos): quarto do jogador na casa de Dawnmere (GBA LittlerootTown_BrendansHouse_2F).
// 000 (o PC) e 001 ficam como no HGSS. 002 e o PC que apita na 1a vez no quarto depois do Hall da Fama (GBA
// PalmPost_Arm/PalmPost_Data): o GBA arma VAR_TEMP_9 no ON_TRANSITION (FLAG_SYS_GAME_CLEAR sem
// FLAG_HT_POSTGAME_DATA) e o ON_FRAME roda a cena. No DS, a tabela de quadros do header (0619, gerado pelo
// eventos_gba.py, 0772) roda o 002 com VAR_TEMP_x4009 = 0 (zera ao entrar no mapa): ele marca 1 (nao roda de novo
// nesta visita) e, so com FLAG_GAME_CLEAR e sem FLAG_HT_POSTGAME_DATA, faz a cena. Falas do GBA no banco 546 (3-7);
// sons: SE_PC_ON -> SEQ_SE_DP_PC_ON, SE_PIN -> SEQ_SE_DP_PINPON, SE_PC_OFF -> SEQ_SE_DP_PC_LOGOFF.


// text archive to grab from: 546.txt

.data


scrdef scr_seq_T20R0202_000
scrdef scr_seq_T20R0202_001
scrdef scr_seq_T20R0202_002
scrdef_end

scr_seq_T20R0202_000:
	scrcmd_609
	lockall
	play_se SEQ_SE_DP_PC_ON
	buffer_players_name 0
	npc_msg 0
	closemsg
	scrcmd_377 VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _004B
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	scrcmd_376
	restore_overworld
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	releaseall
	end

_004B:
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

scr_seq_T20R0202_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end
	.balign 4

scr_seq_T20R0202_002:
	setvar VAR_TEMP_x4009, 1
	goto_if_unset FLAG_GAME_CLEAR, _HT_PostEnd
	goto_if_set FLAG_HT_POSTGAME_DATA, _HT_PostEnd
	lockall
	wait 40, VAR_SPECIAL_x800A
	play_se SEQ_SE_DP_PC_ON
	buffer_players_name 0
	npc_msg 3
	wait_button
	npc_msg 4
	wait_button
	npc_msg 5
	wait_button
	npc_msg 6
	wait_button
	play_se SEQ_SE_DP_PINPON
	npc_msg 7
	wait_button
	closemsg
	play_se SEQ_SE_DP_PC_LOGOFF
	setflag FLAG_HT_POSTGAME_DATA
	releaseall
_HT_PostEnd:
	end
	.balign 4
