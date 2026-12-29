#!/usr/bin/env python3
"""Retratos novos da tela "VS" (NARC a/1/0/9 do HGSS), tirados da ROM do Pokemon Platinum no build.

retrato_vs.json (pasta de patches):
  "narc_hgss": o NARC dos efeitos de entrada do HGSS;
  "retratos": [{"nome", "indice": primeira vaga nova (fim do NARC), "platinum": {"narc", "arquivos": [paleta, tiles,
     celula, animacao]}, "sha1": de cada arquivo, "reserva_hgss": os 4 do HGSS usados sem a ROM do Platinum, "_por_que"}]
Os arquivos entram como sao: nada e redesenhado nem recolorido. Tipo e tamanho tem de ser os mesmos da reserva, que o
efeito do HGSS ja carrega; se nao forem, para com erro.

A ROM do Platinum: a mesma regra de sdat_musica.py (--platinum ARQ, HT_PLATINUM_ROM, ou ../platinum/platinum_us.nds ao
lado da pasta da ROM do HeartGold). Sem ela, as vagas recebem a reserva e o build avisa. Nenhum grafico fica no repositorio.

Uso: retrato_vs.py ROM.nds retrato_vs.json [--platinum ARQ] [--rom-hg ROM_HEARTGOLD]
"""
import argparse
import hashlib
import json

import ndspy.narc
import ndspy.rom

from sdat_musica import achar_platinum


def aplicar(rom_path, js_path, platinum=None, rom_hg=None):
    cfg = json.load(open(js_path, encoding="utf-8"))
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    fid = rom.filenames.idOf(cfg["narc_hgss"])
    narc = ndspy.narc.NARC(rom.files[fid])
    pl_path = achar_platinum(platinum, rom_hg)
    pl = ndspy.rom.NintendoDSRom.fromFile(pl_path) if pl_path else None
    for e in cfg["retratos"]:
        if len(narc.files) != e["indice"]:
            raise SystemExit(f"retrato_vs: {cfg['narc_hgss']} tem {len(narc.files)} arquivos; {e['nome']} espera a vaga "
                             f"{e['indice']} (retrato ja aplicado?)")
        reserva = [bytes(narc.files[i]) for i in e["reserva_hgss"]]
        if pl:
            origem = ndspy.narc.NARC(pl.getFileByName(e["platinum"]["narc"]))
            novos = [bytes(origem.files[i]) for i in e["platinum"]["arquivos"]]
            for n, r, h in zip(novos, reserva, e["sha1"], strict=True):
                if hashlib.sha1(n).hexdigest() != h:
                    raise SystemExit(f"retrato_vs: arquivo do Platinum diferente do esperado ({e['nome']})")
                if n[:4] != r[:4] or len(n) != len(r):
                    raise SystemExit(f"retrato_vs: formato diferente do da tela do HGSS ({e['nome']})")
            print(f"retrato_vs: {e['nome']} = {e['indice']}-{e['indice'] + len(novos) - 1}: Platinum "
                  f"{e['platinum']['narc']} {e['platinum']['arquivos']}")
        else:
            novos = reserva
            print(f"retrato_vs: AVISO: sem a ROM do Platinum; a tela VS de {e['nome']} usa o retrato do HGSS "
                  f"{e['reserva_hgss']}")
        narc.files.extend(novos)
    rom.files[fid] = narc.save()
    rom.saveToFile(rom_path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("json")
    ap.add_argument("--platinum")
    ap.add_argument("--rom-hg")
    a = ap.parse_args()
    aplicar(a.rom, a.json, a.platinum, a.rom_hg)
