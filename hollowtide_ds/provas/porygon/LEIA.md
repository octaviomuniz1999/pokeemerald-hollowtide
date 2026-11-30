# Prova (só QA): Vessel vencido

Aplicar depois de `provas/visual`. O PC do quarto, além do Tyranitar e do warp, liga a flag do HGSS por trás de
`FLAG_HT_DEFEATED_VESSEL`. Serve para o teste do presente do PORYGON na estação de Ferralia
(`qa_ferralia_interiores.py --porygon`): o warp do QA recarrega o estado salvo diante do PC, então a vitória da
batalha no ginásio não chega à estação. Nunca entra numa entrega.
