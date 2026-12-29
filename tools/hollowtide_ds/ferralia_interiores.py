#!/usr/bin/env python3
"""Interiores de Ferralia com os NPCs do GBA (30/11).

As portas de Ferralia levam aos interiores de Goldenrod no mesmo papel; o GBA liga as mesmas portas a interiores de
Rustboro (Centro, Mart, casas, predios) e a estacao PalmStationFerralia. As falas trocam em texts.json, os scripts que
precisam de outra logica estao no overlay (0890 bicicletaria, 0892 casa do Bill, 0893 estacao), e este gerador faz
o que muda nas zonas:
  - sai quem e do HGSS e nao tem par no GBA: Bill (a casa e a House2 do GBA), o rapaz do radio e a Whitney do
    terraco da loja, a menina do Abra do Game Corner (2o andar) — hidden_flag FLAG_GOT_TRAINER_CARD, ligada desde a
    cena da mae (como em interiores.py); o trocador do 5o andar sai porque a troca dele e a do Machoke de Tradepost;
  - a estacao ganha os tres NPCs do GBA que faltam: o funcionario do PORYGON e os dois viajantes;
  - os NPCs que andam pela sala no HGSS e ficam parados no GBA ficam parados (02/12);
  - o elevador da loja perde o "B1F" (29/12, diretor), que levava ao deposito subterraneo de Goldenrod.
Gera 0720-ferralia-interiores.patch sobre o hg-engine montado com a pasta de conteudo (sem este patch).
Uso: ferralia_interiores.py HG_ENGINE PASTA_SAIDA
"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from interiores import diff, FLAG

ESCONDER = {
    "196_T25R0401": ["obj_T25R0401_masaki"],                                   # Bill
    "189_T25R1006": ["obj_T25R1006_gsgirl2", "obj_T25R1006_gsleader3"],         # radio (Buena) e Whitney
    "185_T25R1002": ["obj_T25R1002_gsgirl1"],                                   # Abra do Game Corner
    # trocador do 5o andar (30/11): a troca dele (vaga 1 do a/1/1/2) virou a do Machoke do GBA, que e de Tradepost;
    # aqui ele pediria um Drowzee pelo Machop do HGSS e daria outra coisa
    "188_T25R1005": ["obj_T25R1005_gsbigman"],
}
# NPCs que andam pela sala no HGSS e ficam parados no GBA (02/12): ficam parados, virados como no GBA (movement_type,
# initial_dir); andando, o passeio deles mudava com cada ROM e o teste nao os achava. Regra: um NPC que fica parado no
# GBA fica parado no DS
PARADOS = {
    "196_T25R0401": {"obj_T25R0401_gsbabygirl1": (14, 0)},     # menina: RustboroCity_House2 LittleGirl, FACE_UP
    "197_T25R0301": {"obj_T25R0301_gsbabygirl1": (15, 1)},     # andarilho: RustboroCity_House1 Hiker, FACE_DOWN
    "198_T25R0801": {"obj_T25R0801_gsgirl1": (16, 2)},         # senhora: RustboroCity_House3 OldWoman, FACE_LEFT
}
# estacao: (id, sprite, script, x, z, direcao 0 cima 1 baixo 2 esquerda 3 direita)
NOVOS = {
    "190_T25R0501": [
        ("obj_T25R0501_ht_porygon", "SPRITE_ASSISTANTM", "_EV_scr_seq_T25R0501_008 + 1", 10, 9, 1),
        ("obj_T25R0501_ht_viajante", "SPRITE_MAN1", "_EV_scr_seq_T25R0501_009 + 1", 2, 12, 3),
        ("obj_T25R0501_ht_viajante2", "SPRITE_WOMAN2", "_EV_scr_seq_T25R0501_010 + 1", 11, 15, 3),   # (29/12) estava dentro da coluna (9,15)
    ],
}



def elevador(hg):
    """Elevador da loja (0905_T25R1007) sem o B1F (29/12, diretor: "pode sim"): sai a opcao do menu, o caso dela e o bloco que
    levava ao deposito de Goldenrod (D37R0103), que nao existe em Lunia. Sobram 6F a 1F e EXIT, como no elevador da loja de
    Celadon. Quem salvou dentro do deposito sai pela porta do elevador (18,6): por isso o andar 0 continua valendo como
    andar de partida nos outros blocos."""
    rel = "data/scr_seq/scr_seq_0905_T25R1007.s"
    old = open(os.path.join(hg, rel)).read()
    new = old
    for tira in ("\tmenu_item_add 122, 255, 5\n", "\tcase 5, _06B6\n"):
        assert new.count(tira) == 1, tira
        new = new.replace(tira, "")
    i, f = new.index("_06B6:\n"), new.index("_0795:\n")
    assert "MAP_D37R0103" in new[i:f] and new.count("MAP_D37R0103") == 1
    return diff(rel, old, new[:i] + new[f:])


def main(hg, out):
    parts = []
    for zona in sorted(set(ESCONDER) | set(NOVOS) | set(PARADOS)):
        rel = f"data/eventdata/zone_event/{zona}.json"
        old = open(os.path.join(hg, rel)).read()
        j = json.loads(old)
        n = 0
        for o in j["object_events"]:
            if o["id"] in ESCONDER.get(zona, []):
                o["hidden_flag"] = FLAG; n += 1
        assert n == len(ESCONDER.get(zona, [])), (zona, n)
        for o in j["object_events"]:
            if o["id"] in PARADOS.get(zona, {}):
                o["movement_type"], o["initial_dir"] = PARADOS[zona][o["id"]]
                o["movement_range_x"] = o["movement_range_z"] = 0; n += 1
        assert n == len(ESCONDER.get(zona, [])) + len(PARADOS.get(zona, {})), (zona, n)
        for oid, spr, scr, x, z, d in NOVOS.get(zona, []):
            o = copy.deepcopy(j["object_events"][0])
            o.update(id=oid, graphics_id=spr, script=scr, x=x, z=z, initial_dir=d, hidden_flag="FLAG_NOTHING",
                     movement_type=0, trainer_type=0, param0=0, param1=0, param2=0)
            j["object_events"].append(o)
        parts.append(diff(rel, old, json.dumps(j, indent=2, ensure_ascii=False) + ("\n" if old.endswith("\n") else "")))
        if zona in NOVOS:
            # o include de eventos (gerado pelo dump_scripts) precisa dos simbolos dos scripts e objetos novos
            mapa = zona.split("_", 1)[1]
            rel = f"data/scr_seq/include/event_{mapa}.inc"
            old = open(os.path.join(hg, rel)).read()
            k = old.index("\n.endif")
            nobj = sum(1 for l in old.splitlines() if l.startswith(f".equ obj_{mapa}_"))
            add = ""
            for i, (oid, _, scr, *_r) in enumerate(NOVOS[zona]):
                sym = scr.split()[0]
                add += f".equ {sym}, {int(sym.rsplit('_', 1)[1])}\n" if sym not in old else ""
            add += "".join(f".equ {oid}, {nobj + i}\n" for i, (oid, *_r) in enumerate(NOVOS[zona]))
            parts.append(diff(rel, old, old[:k] + "\n" + add.rstrip("\n") + old[k:]))
    parts.append(elevador(hg))
    open(os.path.join(out, "0720-ferralia-interiores.patch"), "w").write("".join(parts))
    print("0720-ferralia-interiores.patch gerado")


if __name__ == "__main__":
    main(*sys.argv[1:3])
