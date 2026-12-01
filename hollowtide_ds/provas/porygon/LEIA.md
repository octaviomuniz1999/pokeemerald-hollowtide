# Prova (só QA): Vessel vencido e licença de carga

Aplicar depois de `provas/visual`. O PC do quarto, além do Tyranitar e do warp, liga a flag do HGSS por trás de
`FLAG_HT_DEFEATED_VESSEL` e a da licença de carga de Tradepost (`FLAG_HT_TRADEPOST_DONE`). Serve para o teste do presente do PORYGON na estação de Ferralia
(`qa_ferralia_interiores.py --porygon`) e do FURFROU na casa de Tradepost (`qa_tradepost_interiores.py --presente`): o warp do QA recarrega o estado salvo diante do PC, então a vitória da
batalha no ginásio não chega à estação. Liga também `FLAG_GOT_TRAINER_CARD` (a da cena da mãe, no térreo): os NPCs do HGSS escondidos com ela somem,
como no jogo depois da cena. Dá também a 4ª insígnia (`BADGE_FOG`, a do Tchum), para o teste da Route 6 passar
pelo portão leste de Pillarton (`qa_route6.py`). Nunca entra numa entrega.
