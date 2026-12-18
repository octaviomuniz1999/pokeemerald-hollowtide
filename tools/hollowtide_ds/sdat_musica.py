#!/usr/bin/env python3
"""Musicas novas no SDAT do HeartGold (data/sound/gs_sound_data.sdat), na ROM pronta — passo do build.sh.

Hollowtide (18/12, Cap. 12). Formato de `musica.json` na pasta de patches:
  {"sequencias": [
     {"seq": "SEQ_HT_...", "modelo": "SEQ_GS_...", "orcamento": 50000, "platinum": "SEQ_EYE_CHAMP", "_por_que": "..."},
     {"seq": "SEQ_HT_...", "modelo": "SEQ_GS_...", "orcamento": 50000, "midi": "sound/songs/midi/x.mid",
      "voicegroup": "route120", "volume_mestre": 80, "volume": 100, "_por_que": "..."}]}
  - seq: constante de include/constants/sndseq.h (patch 0776); a vaga do SDAT tem de estar vazia (sem arquivo);
  - modelo: a sequencia do HGSS de onde vem o player e as prioridades (campo, luta, encontro) e, se a fonte faltar, a
    musica provisoria (a vaga recebe a mesma entrada do modelo);
  - orcamento: bytes do heap de som para banco + ondas (+ a sequencia, se o player do modelo nao tiver heap
    proprio). O HGSS deixa a WAVE_ARC_BASIC (~430 KB) e as ondas dos efeitos sonoros carregadas; sobra pouco para
    a musica (medido no QA: ~44 KB livres na trilha e ~39 KB na luta, alem da musica corrente). As ondas que nao
    cabem sao reduzidas (PCM8 -> ADPCM -> metade da taxa), as maiores primeiro;
  - platinum: sequencia do pl_sound_data.sdat do Pokemon Platinum EUA (a ROM do diretor, SHA-1 conferido). O banco
    novo usa as ondas do Platinum que ja estao identicas na WAVE_ARC_BASIC do HGSS (residente) e copia so as outras
    tocadas pela musica;
  - midi + voicegroup: musica do repositorio GBA (gba_musica.py).
A ROM do Platinum: --platinum ARQ, ou a variavel HT_PLATINUM_ROM, ou ../platinum/platinum_us.nds ao lado da pasta da
ROM do HeartGold. Sem ela (ou com outro SHA-1), as entradas "platinum" ficam com a musica do modelo (provisoria) e o
build segue, com aviso.
Uso: sdat_musica.py ROM.nds HG_ENGINE musica.json [...] [--platinum ARQ] [--rom-hg ROM_HEARTGOLD]
"""
import hashlib, json, os, re, sys

import ndspy.rom
import ndspy.soundArchive as SA
import ndspy.soundBank as SB
import ndspy.soundSequence as SQ
import ndspy.soundWaveArchive as SWA

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gba_musica as G

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SDAT_HG = "data/sound/gs_sound_data.sdat"
SDAT_PL = "data/sound/pl_sound_data.sdat"
PL_SHA1 = "c5072bf51a5ecc51ade99d3506c023f5bac3eeb3"
ARC_BASIC = 700                      # WAVE_ARC_BASIC do HGSS: carregada o tempo todo
# Bancos novos: nas vagas vazias logo depois dos bancos de musica (BANK_BGM_ARCEUS = 738). Um banco acrescentado no
# fim da lista (>= 778, a contagem do SDAT do HGSS) nao carrega no jogo (QA de bancada, 18/12); os SWAR novos podem
# ir para o fim.
VAGAS_BANCO = range(739, 750)


def achar_platinum(arg, rom_hg):
    cands = [arg, os.environ.get("HT_PLATINUM_ROM")]
    if rom_hg:
        cands.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(rom_hg))), "platinum",
                                  "platinum_us.nds"))
    for c in cands:
        if c and os.path.isfile(c):
            h = hashlib.sha1(open(c, "rb").read()).hexdigest()
            if h == PL_SHA1:
                return c
            print(f"sdat_musica: AVISO: {c} nao e o Platinum EUA esperado (SHA-1 {h})")
    return None


def _defs(ins):
    if ins is None:
        return []
    if hasattr(ins, "noteDefinition"):
        return [ins.noteDefinition]
    if hasattr(ins, "noteDefinitions"):
        return list(ins.noteDefinitions)
    return [r.noteDefinition for r in ins.regions]


def _def_da_nota(ins, nota):
    if hasattr(ins, "noteDefinition"):
        return ins.noteDefinition
    if hasattr(ins, "noteDefinitions"):
        k = max(0, min(len(ins.noteDefinitions) - 1, nota - ins.firstPitch))
        return ins.noteDefinitions[k]
    for r in ins.regions:
        if nota <= r.lastPitch:
            return r.noteDefinition
    return ins.regions[-1].noteDefinition


def uso_da_sequencia(q):
    """{programa: set(notas)} simulando o fluxo de cada trilha do SSEQ (saltos, chamadas e retornos)."""
    ev = q.events
    pos = {id(e): i for i, e in enumerate(ev)}
    inicios = [0] + [pos[id(e.firstEvent)] for e in ev if isinstance(e, SQ.BeginTrackSequenceEvent)]
    out = {}
    for st in inicios:
        vistos, pilha = set(), [(st, 0, ())]
        while pilha:
            i, prog, cs = pilha.pop()
            while i < len(ev):
                if (i, prog, cs) in vistos:
                    break
                vistos.add((i, prog, cs))
                e = ev[i]
                if isinstance(e, SQ.InstrumentSwitchSequenceEvent):
                    prog = e.instrumentID
                elif isinstance(e, SQ.NoteSequenceEvent):
                    out.setdefault(prog, set()).add(e.type)
                elif isinstance(e, SQ.JumpSequenceEvent):
                    i = pos[id(e.destination)]; continue
                elif isinstance(e, SQ.CallSequenceEvent):
                    cs = cs + (i + 1,); i = pos[id(e.destination)]; continue
                elif isinstance(e, SQ.ReturnSequenceEvent):
                    if cs:
                        i = cs[-1]; cs = cs[:-1]; continue
                    break
                elif isinstance(e, SQ.EndTrackSequenceEvent):
                    break
                i += 1
    return out


def _copia_def(nd, **mud):
    c = SB.NoteDefinition(nd.waveID, nd.waveArchiveIDID, nd.pitch, nd.attack, nd.decay, nd.sustain, nd.release,
                          nd.pan, nd.type)
    for k, v in mud.items():
        setattr(c, k, v)
    return c


def banco_do_platinum(pl, hg, q_pl):
    """Banco novo para uma sequencia do Platinum: so os programas/notas tocados; ondas identicas as da
    WAVE_ARC_BASIC do HGSS apontam para ela (indice 0), as outras vao para o SWAR novo (indice 1)."""
    bank_pl = pl.banks[q_pl.bankID][1]
    basic = {w.save(): i for i, w in enumerate(hg.waveArchives[ARC_BASIC][1].waves)}
    uso = uso_da_sequencia(q_pl)
    ondas, chaves = [], {}
    compartilhadas = 0

    def nova_def(nd):
        nonlocal compartilhadas
        if nd.type != SB.NoteType.PCM:
            return _copia_def(nd)
        arc = bank_pl.waveArchiveIDs[nd.waveArchiveIDID]
        sw = pl.waveArchives[arc][1].waves[nd.waveID]
        dados = sw.save()
        if dados in basic:
            compartilhadas += 1
            return _copia_def(nd, waveArchiveIDID=0, waveID=basic[dados])
        if (arc, nd.waveID) not in chaves:
            a, lo = G.decodificar(sw)
            chaves[(arc, nd.waveID)] = len(ondas)
            ondas.append(G.Onda(a, sw.sampleRate, lo, original=sw))
        return _copia_def(nd, waveArchiveIDID=1, waveID=chaves[(arc, nd.waveID)])

    n = max(uso) + 1
    insts = [None] * n
    for p, notas in uso.items():
        ins = bank_pl.instruments[p]
        if hasattr(ins, "noteDefinition"):
            insts[p] = SB.SingleNoteInstrument(nova_def(ins.noteDefinition))
        elif hasattr(ins, "noteDefinitions"):
            lo, hi = min(notas), max(notas)
            lo = max(lo, ins.firstPitch)
            hi = min(hi, ins.firstPitch + len(ins.noteDefinitions) - 1)
            defs, uma = [], None
            for k in range(lo, hi + 1):
                if k in notas:
                    d = nova_def(ins.noteDefinitions[k - ins.firstPitch]); uma = uma or d
                else:
                    d = None
                defs.append(d)
            insts[p] = SB.RangeInstrument(lo, [d or uma for d in defs])
        else:
            usadas = {id(_def_da_nota(ins, k)) for k in notas}
            regs, uma = [], None
            for r in ins.regions:
                d = nova_def(r.noteDefinition) if id(r.noteDefinition) in usadas else None
                uma = uma or d
                regs.append([r.lastPitch, d])
            insts[p] = SB.RegionalInstrument([SB.RegionalInstrument.Region(u, d or uma) for u, d in regs])
    b = SB.SBNK()
    b.instruments = insts
    return b, ondas, compartilhadas


def _tam_sbnk(b):
    r = b.save()
    return len(r[0] if isinstance(r, tuple) else r)


def _tam_sseq(q):
    r = q.save()
    return len(r[0] if isinstance(r, tuple) else r)


def aplicar(rom_path, hg, jsons, platinum=None, rom_hg=None):
    nomes = {k: int(v) for k, v in re.findall(r"#define\s+(SEQ_\w+)\s+(\d+)",
                                                open(os.path.join(hg, "include/constants/sndseq.h")).read())}
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    hg_sdat = SA.SDAT(rom.getFileByName(SDAT_HG))
    pl_rom = achar_platinum(platinum, rom_hg)
    pl = SA.SDAT(ndspy.rom.NintendoDSRom.fromFile(pl_rom).getFileByName(SDAT_PL)) if pl_rom else None
    vg = None
    resumo = []
    for jp in jsons:
        for e in json.load(open(jp))["sequencias"]:
            alvo = e["seq"] if isinstance(e["seq"], int) else nomes[e["seq"]]
            mod_id = nomes[e["modelo"]]
            mod = hg_sdat.sequences[mod_id][1]
            vaga_nome, vaga = hg_sdat.sequences[alvo]
            if isinstance(e["seq"], int):       # so em experimentos (QA de bancada): troca uma sequencia existente
                e["seq"] = f"SEQ_TESTE_{alvo}"
            else:
                assert vaga is None, f"{e['seq']} ({alvo}): a vaga do SDAT ja tem sequencia ({vaga_nome})"
            orc = e.get("orcamento", 50000)
            player_heap = hg_sdat.sequencePlayers[mod.playerID][1].heapSize
            if "platinum" in e and pl is None:
                hg_sdat.sequences[alvo] = (e["seq"], SQ.SSEQ(mod.save()[0], mod.unk02, mod.bankID, mod.volume,
                                                             mod.channelPressure, mod.polyphonicPressure,
                                                             mod.playerID))
                resumo.append(f"{e['seq']}={alvo}: PROVISORIA ({e['modelo']}; sem a ROM do Platinum)")
                print(f"sdat_musica: AVISO: sem a ROM do Platinum; {e['seq']} toca a provisoria {e['modelo']}")
                continue
            bank_id = e.get("_teste_banco") or next(i for i in VAGAS_BANCO if hg_sdat.banks[i][1] is None)
            swar_id = e.get("_teste_swar", len(hg_sdat.waveArchives))
            if "platinum" in e:
                i = next(i for i, (n, _) in enumerate(pl.sequences) if n == e["platinum"])
                q_pl = pl.sequences[i][1]
                arq = q_pl.save()[0]
                q_pl.parse()
                b, ondas, comp = banco_do_platinum(pl, hg_sdat, q_pl)
                b.waveArchiveIDs = [ARC_BASIC, swar_id] if ondas else [ARC_BASIC]
                seq = SQ.SSEQ(arq, 0, bank_id, e.get("volume", q_pl.volume), mod.channelPressure,
                              mod.polyphonicPressure, mod.playerID)
                origem = f"Platinum {e['platinum']} ({comp} notas com ondas da WAVE_ARC_BASIC)"
            else:
                vg = vg or G.Voicegroups(REPO)
                dados, info = G.midi_para_sseq(os.path.join(REPO, e["midi"]), e.get("volume_mestre", 127))
                b, ondas = G.Banco(vg, e["voicegroup"]).montar(info["programas"], swar_id)
                seq = G.sseq_de_eventos(dados, bank_id, e.get("volume", 100), mod.channelPressure,
                                        mod.polyphonicPressure, mod.playerID)
                origem = f"GBA {os.path.basename(e['midi'])} + voicegroup {e['voicegroup']}"
            fixo = _tam_sbnk(b) + 32 + (0 if player_heap else _tam_sseq(seq) + 32)
            total = G.caber(ondas, orc - fixo - 64) if ondas else 0
            red = {}
            for o in ondas:
                if o.nivel and o.a is not None:
                    f = round(o.taxa / o.swav().sampleRate) if o.swav().sampleRate else 0
                    k = "ADPCM" if f <= 1 else f"taxa/{f}"
                    red[k] = red.get(k, 0) + 1
            reduzidas = ", ".join(f"{k}: {v}" for k, v in sorted(red.items())) or "nenhuma"
            hg_sdat.sequences[alvo] = (e["seq"], seq)
            if bank_id < len(hg_sdat.banks):
                hg_sdat.banks[bank_id] = (e["seq"].replace("SEQ_", "BANK_"), b)
            else:
                hg_sdat.banks.append((e["seq"].replace("SEQ_", "BANK_"), b))
            if ondas:
                if swar_id < len(hg_sdat.waveArchives):
                    hg_sdat.waveArchives[swar_id] = (e["seq"].replace("SEQ_", "WAVE_ARC_"), G.swar_de(ondas))
                else:
                    hg_sdat.waveArchives.append((e["seq"].replace("SEQ_", "WAVE_ARC_"), G.swar_de(ondas)))
            resumo.append(f"{e['seq']}={alvo}: {origem}; banco {bank_id}, {len(ondas)} ondas novas, "
                          f"{fixo + total} de {orc} bytes; ondas reduzidas: {reduzidas}")
    rom.setFileByName(SDAT_HG, hg_sdat.save())
    rom.saveToFile(rom_path)
    for r in resumo:
        print("sdat_musica:", r)
    return resumo


if __name__ == "__main__":
    args, plat, romhg = [], None, None
    it = iter(sys.argv[1:])
    for a in it:
        if a == "--platinum":
            plat = next(it)
        elif a == "--rom-hg":
            romhg = next(it)
        else:
            args.append(a)
    aplicar(args[0], args[1], args[2:], plat, romhg)
