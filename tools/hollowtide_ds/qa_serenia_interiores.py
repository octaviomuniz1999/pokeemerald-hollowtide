#!/usr/bin/env python3
"""Teste dirigido dos interiores de Serenia (01/12, etapa 3), na ROM de conteudo + provas/visual + provas/porygon
(a porygon liga FLAG_GOT_TRAINER_CARD, a da cena da mae, que esconde os NPCs do HGSS que saem).

Para cada NPC que recebeu a fala do GBA (Centro, Mart e casas de Cerulean = os interiores de Fortree no GBA): warp para a frente dele, vira, aperta A, confere a caixa de texto e salva a captura (revisar). A
sala do Mart tambem e fotografada com os dois vendedores (o especial voltou em 23/12). Mesmo laco do qa_tradepost_interiores.
Uso: qa_serenia_interiores.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import qa_tradepost_interiores as T

CENTRO, MART, CASA1, CASA2, CASA3 = 428, 426, 429, 430, 431
CASOS = [
    # nome, mapa, x, z (onde o jogador fica), lado para falar ou None (so a foto)
    ("centro_senhor", CENTRO, 11, 17, "UP"),
    ("centro_homem", CENTRO, 4, 18, "UP"),
    ("mart_moca", MART, 10, 10, "UP"),
    ("mart_menina", MART, 10, 5, "UP"),
    ("mart_dois_vendedores", MART, 5, 6, None),
    ("casa1_especialista", CASA1, 5, 6, "UP"),
    ("casa2_vazia", CASA2, 5, 5, None),
    ("casa3_colecionador", CASA3, 5, 7, "UP"),
    ("casa3_garoto", CASA3, 8, 7, "UP"),
]

if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if T.main(*sys.argv[1:4], casos=CASOS, rotulo="Serenia interiores") else 1)
