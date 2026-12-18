#!/usr/bin/env python3
"""Musica do GBA no DS: MIDI do repositorio -> SSEQ, e o voicegroup da musica -> SBNK + SWAR (as amostras do GBA).

Hollowtide (18/12, Cap. 12): as tres musicas de Hoenn (Route 120, Cave of Origin, Abnormal Weather) nao existem em
nenhum jogo de DS. A conversao usa as fontes do proprio repositorio GBA:
  - sound/songs/midi/<musica>.mid (as mesmas que o mid2agb converte; as opcoes de midi.cfg: -V = volume mestre);
  - sound/voicegroups/<voicegroup>.inc (+ keysplits/ e drumsets/), sound/keysplit_tables.inc;
  - sound/direct_sound_samples/*.wav (com os blocos smpl/agbp/agbl do wav2agb) e
    sound/programmable_wave_samples/*.pcm.
O banco sai das amostras do GBA (nao de um banco do HeartGold): o timbre e o da musica original. So entram os
programas e as notas que a musica toca (memoria do heap de som). As vozes do GB (quadrada, onda programavel e ruido)
viram amostras PCM8 curtas em laco (o mesmo som, sem depender dos canais PSG do DS).

Equivalencias (m4a do GBA -> sequenciador NITRO do DS):
  - 24 ticks/seminima (MIDI) -> 48 ticks/seminima (SSEQ); o laco sao os marcadores "[" e "]" do MIDI (como no
    mid2agb), com rotulo e salto em cada trilha;
  - volume (CC7, x volume mestre/127), expressao e velocidade: o m4a e linear e o DS usa a tabela de decibeis ao
    quadrado, entao valor_DS = 127 * sqrt(valor_GBA / 127);
  - pitch bend (14 bits -> s8), CC20 = faixa do bend, CC1 = profundidade do vibrato, CC21 = velocidade do LFO;
  - envelopes: DirectSound (exponencial por quadro de 60 Hz) e GB (degraus de 1/15 por N quadros) convertidos para
    os valores ADSR do DS pelo tempo equivalente (o envelope do DS anda em decibeis a cada 5,2 ms).
Sem dependencias alem do ndspy (o parser de MIDI e daqui).
"""
import math, os, re, struct

import ndspy.soundBank as SB
import ndspy.soundSequence as SQ
import ndspy.soundWave as SW
import ndspy.soundWaveArchive as SWA

GBA_FRAME = 1 / 59.7275          # quadro do GBA (o m4a roda o envelope uma vez por quadro)
DS_FRAME = 64 * 2728 / 33513982   # quadro do som do DS (~5,21 ms): ADSR e LFO
MIXER_RATE = 13379               # taxa do mixer do Emerald (vozes "no_resample" tocam nela)
PSG_AMP = 32                     # amplitude das vozes do GB em PCM8 (~1/4 de uma voz DirectSound cheia)


# ----------------------------------------------------------------------------------------------------------- MIDI
def _vlq(d, p):
    v = 0
    while True:
        b = d[p]; p += 1
        v = (v << 7) | (b & 0x7F)
        if not b & 0x80:
            return v, p


def ler_midi(path):
    """Devolve (divisao, tempo_us, laco(ini, fim) ou None, trilhas) com trilhas = [[(tick, tipo, dados...)]]."""
    d = open(path, "rb").read()
    assert d[:4] == b"MThd", path
    fmt, ntr, div = struct.unpack(">HHH", d[8:14])
    p = 14
    tempo, laco_ini, laco_fim, trilhas = 500000, None, None, []
    for _ in range(ntr):
        assert d[p:p + 4] == b"MTrk"
        ln = struct.unpack(">I", d[p + 4:p + 8])[0]
        q, fim = p + 8, p + 8 + ln
        p = fim
        tick, rs, ev = 0, 0, []
        while q < fim:
            dt, q = _vlq(d, q)
            tick += dt
            b = d[q]
            if b == 0xFF:
                ty = d[q + 1]
                ln2, q2 = _vlq(d, q + 2)
                dados = d[q2:q2 + ln2]
                q = q2 + ln2
                if ty == 0x51 and tick == 0:
                    tempo = int.from_bytes(dados, "big")
                elif ty == 0x51:
                    ev.append((tick, "tempo", int.from_bytes(dados, "big")))
                elif ty in (0x06, 0x01) and dados == b"[":
                    laco_ini = tick
                elif ty in (0x06, 0x01) and dados == b"]":
                    laco_fim = tick
                continue
            if b in (0xF0, 0xF7):
                ln2, q2 = _vlq(d, q + 1)
                q = q2 + ln2
                continue
            if b & 0x80:
                rs = b; q += 1
            st = rs >> 4
            n = 1 if st in (0xC, 0xD) else 2
            a = d[q:q + n]; q += n
            if st == 0x9 and a[1] > 0:
                ev.append((tick, "on", a[0], a[1]))
            elif st in (0x8, 0x9):
                ev.append((tick, "off", a[0]))
            elif st == 0xB:
                ev.append((tick, "cc", a[0], a[1]))
            elif st == 0xC:
                ev.append((tick, "prog", a[0]))
            elif st == 0xE:
                ev.append((tick, "bend", (a[0] | (a[1] << 7)) - 8192))
        trilhas.append(ev)
    laco = (laco_ini, laco_fim) if laco_ini is not None and laco_fim is not None else None
    return div, tempo, laco, trilhas


# ------------------------------------------------------------------------------------------------------ SSEQ
def _wvlq(v):
    out = [v & 0x7F]
    v >>= 7
    while v:
        out.append(0x80 | (v & 0x7F)); v >>= 7
    return bytes(reversed(out))


def _quad(v):
    """Valor linear do m4a (0-127) -> valor do DS (tabela de decibeis ao quadrado)."""
    v = max(0, min(127, v))
    return max(0, min(127, round(127 * math.sqrt(v / 127))))


def notas_por_programa(trilhas):
    """{programa: set(notas)} na ordem em que as trilhas tocam (programa corrente de cada trilha)."""
    usados = {}
    for ev in trilhas:
        prog = 0
        for e in sorted(ev, key=lambda e: (e[0], 0 if e[1] == "prog" else 1)):
            if e[1] == "prog":
                prog = e[2]
            elif e[1] == "on":
                usados.setdefault(prog, set()).add(e[2])
    return usados


def midi_para_sseq(path, mvl=127, tempo_mult=1.0):
    """MIDI do GBA -> bytes dos eventos SSEQ (para SSEQ.eventsData) e informacoes (trilhas, laco, programas)."""
    div, tempo_us, laco, trilhas = ler_midi(path)
    esc = 48 / div
    bpm = round(60_000_000 / tempo_us * tempo_mult)
    canais = [ev for ev in trilhas if any(e[1] == "on" for e in ev)]
    assert 1 <= len(canais) <= 16, f"{path}: {len(canais)} trilhas"
    if laco:
        l0, l1 = round(laco[0] * esc), round(laco[1] * esc)
    else:
        l0 = l1 = None

    def corpo(ev):
        """Eventos de uma trilha -> lista (tick_SSEQ, ordem, bytes) ja com as notas pareadas."""
        out, abertas = [], {}
        for e in ev:
            t = round(e[0] * esc)
            if l1 is not None and t > l1:
                continue
            k = e[1]
            if k == "on":
                if l1 is not None and t >= l1:
                    continue
                abertas.setdefault(e[2], []).append((t, e[3], len(out)))
                out.append(None)                                   # vaga da nota (a duracao vem com o "off")
            elif k == "off":
                if abertas.get(e[2]):
                    t0, vel, i = abertas[e[2]].pop(0)
                    out[i] = (t0, 2, bytes([e[2], _quad(vel)]) + _wvlq(max(1, t - t0)))
            elif k == "prog":
                out.append((t, 1, b"\x81" + _wvlq(e[2])))
            elif k == "bend":
                out.append((t, 1, bytes([0xC4, (max(-128, min(127, e[2] >> 6))) & 0xFF])))
            elif k == "tempo":
                out.append((t, 1, b"\xE1" + struct.pack("<H", round(60_000_000 / e[2] * tempo_mult))))
            elif k == "cc":
                c, v = e[2], e[3]
                if c == 7:
                    out.append((t, 1, bytes([0xC1, _quad(v * mvl / 127)])))
                elif c == 11:
                    out.append((t, 1, bytes([0xD5, _quad(v)])))
                elif c == 10:
                    out.append((t, 1, bytes([0xC0, v])))
                elif c == 1:
                    out.append((t, 1, bytes([0xCA, v])))
                elif c == 20:
                    out.append((t, 1, bytes([0xC5, v])))
                elif c == 21:
                    # LFO do m4a: fase de 8 bits + LFOS por tick; do DS: fase de 15 bits + (velocidade << 6) por quadro
                    f = v * (bpm * 24 / 60) / 256
                    out.append((t, 1, bytes([0xCB, max(1, min(127, round(f * 32768 / 64 * DS_FRAME)))])))
                elif c == 22:
                    out.append((t, 1, bytes([0xCC, min(2, v)])))
                elif c == 26:
                    out.append((t, 1, bytes([0xE0]) + struct.pack("<H", v * 2)))
        for nota, lst in abertas.items():                          # nota sem "off": vai ate o fim do laco
            for t0, vel, i in lst:
                fim = l1 if l1 is not None else t0 + 48
                out[i] = (t0, 2, bytes([nota, _quad(vel)]) + _wvlq(max(1, fim - t0)))
        return sorted((x for x in out if x is not None), key=lambda x: (x[0], x[1]))

    corpos = [corpo(ev) for ev in canais]
    fim_geral = l1 if l1 is not None else max((c[-1][0] for c in corpos if c), default=0)

    def serializar(lst, cabeca=b""):
        """Bytes da trilha com descansos; devolve (bytes, posicao do rotulo do laco ou None, posicoes de saltos)."""
        b = bytearray(cabeca)
        t, rot, saltos = 0, None, []
        marcou = l0 is None
        for tk, _, dados in lst + [(fim_geral, 9, b"")]:
            if not marcou and tk >= l0:
                if l0 > t:
                    b += b"\x80" + _wvlq(l0 - t); t = l0
                rot, marcou = len(b), True
            if tk > t:
                b += b"\x80" + _wvlq(tk - t); t = tk
            b += dados
        if l1 is not None:
            if rot is None:
                rot = len(b)
            saltos.append(len(b))
            b += b"\x94\0\0\0"
        else:
            b += b"\xFF"
        return bytes(b), rot, saltos

    n = len(corpos)
    mask = (1 << n) - 1
    cab0 = b"\xFE" + struct.pack("<H", mask) + b"".join(bytes([0x93, i]) + b"\0\0\0" for i in range(1, n))
    cab0 += b"\xE1" + struct.pack("<H", bpm)
    partes = [serializar(corpos[0], cab0)] + [serializar(c) for c in corpos[1:]]
    base, offs = 0, []
    for p in partes:
        offs.append(base); base += len(p[0])
    dados = bytearray(b"".join(p[0] for p in partes))
    for i in range(1, n):                                          # abrir trilhas: 93 i off24 (a partir de 3)
        pos = 3 + (i - 1) * 5 + 2
        dados[pos:pos + 3] = offs[i].to_bytes(3, "little")
    for k, (b, rot, saltos) in enumerate(partes):
        for s in saltos:
            dados[offs[k] + s + 1:offs[k] + s + 4] = (offs[k] + rot).to_bytes(3, "little")
    info = {"trilhas": n, "bpm": bpm, "laco": (l0, l1), "programas": notas_por_programa(canais)}
    return bytes(dados), info


def sseq_de_eventos(dados, bankID, volume, cp, pp, player):
    """Arquivo SSEQ (cabecalho NITRO + bloco DATA) com os eventos prontos."""
    corpo = b"DATA" + struct.pack("<II", 12 + len(dados), 0x1C) + dados
    corpo += b"\0" * ((-len(corpo)) % 4)
    arq = b"SSEQ" + struct.pack("<HHIHH", 0xFEFF, 0x100, 16 + len(corpo), 0x10, 1) + corpo
    return SQ.SSEQ(arq, 0, bankID, volume, cp, pp, player)


# ------------------------------------------------------------------------------------------------ voicegroups
class Voicegroups:
    def __init__(self, repo):
        self.repo = repo
        self.grupos = {}
        base = os.path.join(repo, "sound/voicegroups")
        for raiz, _, arqs in os.walk(base):
            for a in arqs:
                if a.endswith(".inc"):
                    self._ler(os.path.join(raiz, a))
        self.splits = self._ler_splits(os.path.join(repo, "sound/keysplit_tables.inc"))
        self.amostras = self._rotulos(os.path.join(repo, "sound/direct_sound_data.inc"))
        self.ondas = self._rotulos(os.path.join(repo, "sound/programmable_wave_data.inc"))

    def _ler(self, path):
        nome, ini, vozes = None, 0, []
        for ln in open(path):
            ln = ln.split("@")[0].strip()
            if not ln:
                continue
            m = re.match(r"voice_group\s+(\w+)(?:\s*,\s*(\d+))?", ln)
            if m:
                if nome:
                    self.grupos[nome] = (ini, vozes)
                nome, ini, vozes = m.group(1), int(m.group(2) or 0), []
                continue
            m = re.match(r"(\w+)\s*(.*)", ln)
            vozes.append((m.group(1), [x.strip() for x in m.group(2).split(",")] if m.group(2) else []))
        if nome:
            self.grupos[nome] = (ini, vozes)

    @staticmethod
    def _ler_splits(path):
        tabs, nome = {}, None
        for ln in open(path):
            ln = ln.split("@")[0].strip()
            m = re.match(r"keysplit\s+(\w+)(?:\s*,\s*(\d+))?", ln)
            if m:
                nome, ultimo = m.group(1), int(m.group(2) or 0)
                tabs[nome] = []
                continue
            m = re.match(r"split\s+(\d+)\s*,\s*(\d+)", ln)
            if m and nome:
                tabs[nome].append((ultimo, int(m.group(2)) - 1, int(m.group(1))))
                ultimo = int(m.group(2))
        return tabs

    @staticmethod
    def _rotulos(path):
        out, rot = {}, None
        for ln in open(path):
            m = re.match(r"\s*(\w+)::", ln)
            if m:
                rot = m.group(1)
            m = re.search(r'\.incbin\s+"([^"]+)"', ln)
            if m and rot:
                out[rot] = m.group(1); rot = None
        return out

    def voz(self, grupo, idx):
        ini, vozes = self.grupos[grupo]
        i = idx - ini
        if 0 <= i < len(vozes):
            return vozes[i]
        return None


# ------------------------------------------------------------------------------------------------ envelopes
def _decay_valor(rate):
    """Inverso do CalcDecayRate do NITRO-SDK (valor 0-127 -> passo do envelope por quadro)."""
    melhor, err = 127, 1e18
    for v in range(128):
        r = 0xFFFF if v == 127 else 0x3C00 if v == 126 else v * 2 + 1 if v < 50 else 0x1E00 / (126 - v)
        e = abs(math.log(max(r, 0.5)) - math.log(max(rate, 0.5)))
        if e < err:
            melhor, err = v, e
    return melhor


def _rate_db(db_por_s):
    """Queda em dB/s -> valor de decay/release do DS (o envelope anda R/128 decimos de dB por quadro)."""
    if db_por_s <= 0:
        return 0
    return _decay_valor(db_por_s * 10 * 128 * DS_FRAME)


_ATTACK_TAB = [0, 1, 5, 14, 26, 38, 51, 63, 73, 84, 92, 100, 109, 116, 123, 127, 132, 137, 143]


def _attack_valor(segundos):
    if segundos <= 0.004:
        return 127
    melhor, err = 127, 1e9
    for v in range(127):
        a = 255 - v if v < 109 else _ATTACK_TAB[127 - v]
        env, n = -92544, 0
        while env < 0 and n < 20000:
            env = -((-env * a) >> 8); n += 1
        e = abs(n * DS_FRAME - segundos)
        if e < err:
            melhor, err = v, e
    return melhor


def adsr_directsound(a, d, s, r):
    att = 127 if a >= 255 else _attack_valor(255 / max(a, 1) * GBA_FRAME)
    dec = 127 if d == 0 else _rate_db(-20 * math.log10(d / 256) / GBA_FRAME) if d < 256 else 0
    sus = _quad(s * 127 / 255)
    rel = 127 if r == 0 else _rate_db(-20 * math.log10(r / 256) / GBA_FRAME) if r < 256 else 0
    return att, dec, sus, rel


def adsr_cgb(a, d, s, r):
    """Envelope do GB (m4a): +-1/15 a cada N quadros; aproximado pelo tempo ate ~-40 dB."""
    att = 127 if a == 0 else _attack_valor(15 * a * GBA_FRAME)
    sus = _quad(s * 127 / 15)
    if d == 0 or s >= 15:
        dec = 127
    else:
        alvo = 20 * math.log10(max(s, 0.5) / 15)
        dec = _rate_db(-alvo / ((15 - s) * d * GBA_FRAME))
    rel = 127 if r == 0 else _rate_db(40 / (15 * r * GBA_FRAME))
    return att, dec, sus, rel


# ------------------------------------------------------------------------------------------------ amostras
def _ler_wav_gba(path):
    w = open(path, "rb").read()
    p, fmt, dados, laco, agbp, agbl = 12, None, None, None, None, None
    while p < len(w) - 8:
        cid, sz = w[p:p + 4], struct.unpack_from("<I", w, p + 4)[0]
        c = w[p + 8:p + 8 + sz]
        if cid == b"fmt ":
            fmt = struct.unpack_from("<HHIIHH", c)
        elif cid == b"data":
            dados = c
        elif cid == b"smpl" and sz >= 36:
            if struct.unpack_from("<I", c, 28)[0] >= 1:
                laco = struct.unpack_from("<II", c, 36 + 8)
        elif cid == b"agbp":
            agbp = struct.unpack_from("<I", c)[0]
        elif cid == b"agbl":
            agbl = struct.unpack_from("<I", c)[0]
        p += 8 + sz + (sz & 1)
    assert fmt and fmt[1] == 1 and fmt[5] == 8, f"{path}: precisa ser PCM 8 bits mono"
    taxa = agbp / 1024 if agbp else fmt[2]
    pcm = bytes(((b ^ 0x80) & 0xFF) for b in dados)              # sem sinal -> com sinal
    tam = agbl if agbl else len(pcm)
    tam = min(tam, len(pcm))
    ini_laco = laco[0] if laco else None
    return pcm[:tam], taxa, ini_laco


def _swav_pcm8(pcm, taxa, ini_laco=None):
    """PCM8 com laco alinhado a palavras (4 amostras): o laco e reamostrado para um multiplo de 4 (a taxa acompanha,
    a altura fica igual) e o inicio leva enchimento."""
    if ini_laco is None:
        dados = pcm + b"\0" * ((-len(pcm)) % 4)
        dados = dados + b"\0" * max(0, 16 - len(dados))
        return SW.SWAV.fromData(dados, waveType=0, isLooped=False, sampleRate=round(taxa),
                                time=int(16756991 / taxa), loopOffset=0, totalLength=len(dados) // 4)
    s8 = lambda b: [((x + 128) & 0xFF) - 128 for x in b]
    ataque, laco = s8(pcm[:ini_laco]), s8(pcm[ini_laco:])
    nl = max(16, -(-len(laco) // 4) * 4)
    fr = nl / len(laco)
    if nl != len(laco):
        laco = _reamostrar(laco, nl, circular=True)
        ataque = _reamostrar(ataque, int(round(len(ataque) * fr))) if ataque else []
    pad = (-len(ataque)) % 4
    ataque = [ataque[0] if ataque else 0] * pad + ataque
    dados = bytes((max(-128, min(127, x))) & 0xFF for x in ataque + laco)
    taxa = taxa * fr
    return SW.SWAV.fromData(dados, waveType=0, isLooped=True, sampleRate=round(taxa), time=int(16756991 / taxa),
                            loopOffset=len(ataque) // 4, totalLength=len(dados) // 4)


def _freq(nota):
    return 440 * 2 ** ((nota - 69) / 12)


def _swav_quadrada(duty):
    alto = {0: 1, 1: 2, 2: 4, 3: 6}[duty]                         # 12,5 / 25 / 50 / 75 %
    ciclo = bytes([PSG_AMP if i < alto else (-PSG_AMP) & 0xFF for i in range(8)])
    dados = ciclo * 8
    taxa = 8 * _freq(60)
    return SW.SWAV.fromData(dados, waveType=0, isLooped=True, sampleRate=round(taxa), time=int(16756991 / taxa),
                            loopOffset=0, totalLength=len(dados) // 4)


def _swav_onda(path):
    b = open(path, "rb").read()[:16]
    nib = []
    for x in b:
        nib += [x >> 4, x & 15]
    ciclo = bytes((round((n - 7.5) * PSG_AMP / 7.5)) & 0xFF for n in nib)
    dados = ciclo * 2
    taxa = 32 * _freq(60) / 2                                      # o canal de onda do GB toca uma oitava abaixo
    return SW.SWAV.fromData(dados, waveType=0, isLooped=True, sampleRate=round(taxa), time=int(16756991 / taxa),
                            loopOffset=0, totalLength=len(dados) // 4)


def _swav_ruido(curto):
    lfsr, out = 0x7FFF, bytearray()
    n = 127 * 4 if curto else 4096
    for _ in range(n):
        bit = (lfsr ^ (lfsr >> 1)) & 1
        lfsr = (lfsr >> 1) | (bit << 14)
        if curto:
            lfsr = (lfsr & ~0x40) | (bit << 6)
        out.append(PSG_AMP if not lfsr & 1 else (-PSG_AMP) & 0xFF)
    taxa = 4096                                                    # nota 60 -> NR43 0x44 (524288/4/32 Hz)
    return SW.SWAV.fromData(bytes(out), waveType=0, isLooped=True, sampleRate=taxa, time=int(16756991 / taxa),
                            loopOffset=0, totalLength=len(out) // 4)


# ------------------------------------------------------------------------------------------------ ondas (PCM/ADPCM)
_IMA = [7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97,
        107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796,
        876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871,
        5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385,
        24623, 27086, 29794, 32767]
_IDX = [-1, -1, -1, -1, 2, 4, 6, 8]


def _passo(pcm, idx, nib):
    t = _IMA[idx]
    diff = t >> 3
    if nib & 1: diff += t >> 2
    if nib & 2: diff += t >> 1
    if nib & 4: diff += t
    pcm = max(pcm - diff, -0x7FFF) if nib & 8 else min(pcm + diff, 0x7FFF)
    return pcm, max(0, min(88, idx + _IDX[nib & 7]))


def decodificar(sw):
    """SWAV -> (amostras int16, inicio do laco em amostras ou None)."""
    t, d = int(sw.waveType), sw.data
    if t == 0:
        a = [((x + 128) & 0xFF) - 128 << 8 for x in d]
        lo = sw.loopOffset * 4
    elif t == 1:
        a = list(struct.unpack(f"<{len(d) // 2}h", d[:len(d) // 2 * 2]))
        lo = sw.loopOffset * 2
    else:
        pcm, idx = struct.unpack_from("<hB", d, 0)
        a = []
        for x in d[4:]:
            for nib in (x & 15, x >> 4):
                pcm, idx = _passo(pcm, idx, nib)
                a.append(pcm)
        lo = max(0, (sw.loopOffset - 1) * 8)
    return a, (lo if sw.isLooped else None)


def _adpcm(amostras):
    """Codificador IMA-ADPCM do DS (cabecalho de 4 bytes + nibbles, o baixo primeiro), escolhendo o melhor nibble."""
    pcm = amostras[0] if amostras else 0
    idx = 0
    # indice inicial: o que melhor acompanha o primeiro salto
    if len(amostras) > 1:
        dlt = abs(amostras[1] - amostras[0])
        while idx < 88 and _IMA[idx] < dlt:
            idx += 1
    cab = struct.pack("<hBB", pcm, idx, 0)
    nibs = []
    for alvo in amostras:
        melhor = None
        for nib in range(16):
            p2, i2 = _passo(pcm, idx, nib)
            e = abs(p2 - alvo)
            if melhor is None or e < melhor[0]:
                melhor = (e, nib, p2, i2)
        _, nib, pcm, idx = melhor
        nibs.append(nib)
    if len(nibs) % 2:
        nibs.append(0)
    return cab + bytes(nibs[i] | (nibs[i + 1] << 4) for i in range(0, len(nibs), 2))


def _reamostrar(a, n_novo, circular=False):
    """Reamostragem linear com filtro passa-baixa simples quando reduz (media movel do tamanho da razao)."""
    n = len(a)
    if n_novo == n or n == 0:
        return list(a)
    r = n / n_novo
    if r > 1.01:
        k = max(1, int(round(r)))
        if circular:
            ext = a[-k:] + a + a[:k]
            a = [sum(ext[i:i + k]) / k for i in range(k // 2, k // 2 + n)]
        else:
            acc = [0.0]
            for x in a:
                acc.append(acc[-1] + x)
            a = [(acc[min(n, i + k - k // 2)] - acc[max(0, i - k // 2)]) / (min(n, i + k - k // 2) - max(0, i - k // 2))
                 for i in range(n)]
    out = []
    for j in range(n_novo):
        x = j * r
        i = int(x); f = x - i
        a0 = a[i % n] if circular else a[min(i, n - 1)]
        a1 = a[(i + 1) % n] if circular else a[min(i + 1, n - 1)]
        out.append(int(round(a0 + (a1 - a0) * f)))
    return out


class Onda:
    """Uma onda do banco novo: a original (bytes exatos, se ja for do DS) ou amostras + taxa + laco, com reducao
    progressiva (PCM8 -> ADPCM -> metade da taxa ...) para caber no orcamento do heap de som."""

    def __init__(self, amostras16=None, taxa=None, laco=None, original=None, pcm8=None):
        self.a, self.taxa, self.laco = amostras16, taxa, laco
        self.original = original            # SWAV pronto (Platinum): mantido enquanto nao precisar reduzir
        self.pcm8 = pcm8                    # SWAV PCM8 exato (GBA)
        self.nivel = 0                      # 0 = original/PCM8, 1 = ADPCM na taxa original, 2+ = ADPCM com taxa / 2^(n-1)
        self._cache = {}

    def swav(self, nivel=None):
        nivel = self.nivel if nivel is None else nivel
        if nivel == 0 and self.original is not None:
            return self.original
        if nivel == 0 and self.pcm8 is not None:
            return self.pcm8
        if nivel == 0:
            nivel = 1
        if nivel not in self._cache:
            # a original do DS ja e ADPCM: o 1o degrau ja e a metade da taxa
            ja_adpcm = self.original is not None and int(self.original.waveType) == 2
            self._cache[nivel] = self._fazer(0.5 ** (nivel if ja_adpcm else nivel - 1))
        return self._cache[nivel]

    def tamanho(self, nivel=None):
        return len(self.swav(nivel).data) + 0x24 + 8

    def _fazer(self, fator):
        a, lo = self.a, self.laco
        if lo is None:
            n = max(8, int(round(len(a) * fator)))
            b = _reamostrar(a, n)
            fr = n / len(a)
            b += [0] * ((-len(b)) % 8)
            dados = _adpcm(b)
            taxa = self.taxa * fr
            return SW.SWAV.fromData(dados, waveType=2, isLooped=False, sampleRate=round(taxa),
                                    time=int(16756991 / taxa), loopOffset=1, totalLength=len(dados) // 4)
        ataque, laco = a[:lo], a[lo:]
        nl = max(8, int(round(len(laco) * fator / 8)) * 8)    # laco em multiplos de 8 amostras (palavras ADPCM)
        fr = nl / len(laco)
        la = _reamostrar(laco, nl, circular=True)
        na = int(round(len(ataque) * fr))
        at = _reamostrar(ataque, na) if na else []
        pad = (-len(at)) % 8
        at = [at[0] if at else la[0]] * pad + at
        dados = _adpcm(at + la)
        taxa = self.taxa * fr
        return SW.SWAV.fromData(dados, waveType=2, isLooped=True, sampleRate=round(taxa), time=int(16756991 / taxa),
                                loopOffset=1 + len(at) // 8, totalLength=len(dados) // 4)


def caber(ondas, orcamento, taxa_min=3000):
    """Reduz as maiores ondas ate o total caber no orcamento (bytes). Devolve o total final."""
    def total():
        return sum(o.tamanho() for o in ondas)
    while total() > orcamento:
        cand = [o for o in ondas if (o.taxa or 0) * 0.5 ** max(0, o.nivel) >= taxa_min and o.a is not None]
        if not cand:
            break
        o = max(cand, key=lambda o: o.tamanho())
        o.nivel += 1
    return total()


# ------------------------------------------------------------------------------------------------ banco
class Banco:
    """Monta o SBNK e o SWAR de uma musica a partir do voicegroup (so os programas e notas usados)."""

    def __init__(self, vg, grupo):
        self.vg, self.grupo = vg, grupo
        self.ondas, self.chaves = [], {}

    def _onda(self, chave, fabrica):
        if chave not in self.chaves:
            self.chaves[chave] = len(self.ondas)
            self.ondas.append(fabrica())
        return self.chaves[chave]

    def nota_def(self, voz, nota_base=60, ritmo_nota=None):
        """voz (macro, args) -> NoteDefinition. ritmo_nota: a tecla tocada, quando a voz e de bateria
        (keysplit_all): ela toca sempre na altura da propria voz (o "key" da macro)."""
        macro, a = voz
        ritmo = ritmo_nota is not None
        pan = 64
        if macro.startswith("voice_directsound"):
            key, panv, rot, at, de, su, re_ = int(a[0]), int(a[1]), a[2], *map(int, a[3:7])
            arq = os.path.join(self.vg.repo, self.vg.amostras[rot].replace(".bin", ".wav"))
            fixa = macro == "voice_directsound_no_resample"
            pcm, taxa, ini = _ler_wav_gba(arq)
            if fixa:
                taxa = MIXER_RATE
            idx = self._onda(("ds", rot, fixa), lambda: Onda([(((x + 128) & 0xFF) - 128) << 8 for x in pcm], taxa,
                                                              ini, pcm8=_swav_pcm8(pcm, taxa, ini)))
            if ritmo and panv:
                pan = panv
            if ritmo:
                base = ritmo_nota if fixa else ritmo_nota - key + 60
            else:
                base = 60
            att, dec, sus, rel = adsr_directsound(at, de, su, re_)
        elif macro.startswith("voice_square"):
            if macro.startswith("voice_square_1"):
                key, panv, _sw, duty, at, de, su, re_ = map(int, a[:8])
            else:
                key, panv, duty, at, de, su, re_ = map(int, a[:7])
            idx = self._onda(("sq", duty), lambda: Onda(pcm8=_swav_quadrada(duty)))
            base = (ritmo_nota - key + 60) if ritmo else 60
            if ritmo and panv:
                pan = panv
            att, dec, sus, rel = adsr_cgb(at, de, su, re_)
        elif macro.startswith("voice_programmable_wave"):
            key, panv, rot, at, de, su, re_ = int(a[0]), int(a[1]), a[2], *map(int, a[3:7])
            arq = os.path.join(self.vg.repo, self.vg.ondas[rot])
            idx = self._onda(("pw", rot), lambda: Onda(pcm8=_swav_onda(arq)))
            base = (ritmo_nota - key + 60) if ritmo else 60
            if ritmo and panv:
                pan = panv
            att, dec, sus, rel = adsr_cgb(at, de, su, re_)
        elif macro.startswith("voice_noise"):
            key, panv, periodo, at, de, su, re_ = map(int, a[:7])
            idx = self._onda(("ns", periodo), lambda: Onda(pcm8=_swav_ruido(periodo == 1)))
            base = (ritmo_nota - key + 60) if ritmo else 60
            if ritmo and panv:
                pan = panv
            att, dec, sus, rel = adsr_cgb(at, de, su, re_)
        else:
            raise ValueError(f"voz nao suportada: {macro}")
        base = max(0, min(127, base))
        return SB.NoteDefinition(idx, 0, base, att, dec, sus, rel, pan, SB.NoteType.PCM)

    def instrumento(self, prog, notas):
        voz = self.vg.voz(self.grupo, prog)
        if voz is None:
            return None
        macro, a = voz
        if macro == "voice_keysplit_all":                         # bateria: uma definicao por tecla
            sub = a[0].replace("voicegroup_", "")
            lo, hi = min(notas), max(notas)
            defs, primeira = [], None
            for k in range(lo, hi + 1):
                sv = self.vg.voz(sub, k) if k in notas else None
                if sv is None:
                    defs.append(None)
                else:
                    nd = self.nota_def(sv, ritmo_nota=k)
                    primeira = primeira or nd
                    defs.append(nd)
            defs = [d if d is not None else primeira for d in defs]
            return SB.RangeInstrument(lo, defs)
        if macro == "voice_keysplit":                             # regioes do keysplit (so as tocadas ganham amostra)
            sub = a[0].replace("voicegroup_", "")
            tab = self.vg.splits[a[1].replace("keysplit_", "")]
            usadas = {}
            for k in notas:
                faixa = next((t for t in tab if t[0] <= k <= t[1]), tab[0] if k < tab[0][0] else tab[-1])
                usadas[faixa[2]] = True
            regioes, uma = [], None
            for i, (lo, hi, sv_idx) in enumerate(tab):
                ultimo = 127 if i == len(tab) - 1 else hi
                if sv_idx in usadas:
                    nd = self.nota_def(self.vg.voz(sub, sv_idx))
                    uma = uma or nd
                else:
                    nd = None
                regioes.append([ultimo, nd])
            for r in regioes:
                if r[1] is None:
                    r[1] = uma
            return SB.RegionalInstrument([SB.RegionalInstrument.Region(u, nd) for u, nd in regioes])
        return SB.SingleNoteInstrument(self.nota_def(voz))

    def montar(self, programas, swar_id):
        """programas: {prog: notas}. Devolve (SBNK, [Onda]); o SBNK aponta para o SWAR swar_id."""
        n = max(programas) + 1
        insts = [None] * n
        for p in sorted(programas):
            insts[p] = self.instrumento(p, programas[p])
        b = SB.SBNK()
        b.waveArchiveIDs = [swar_id]
        b.instruments = insts
        return b, self.ondas


def swar_de(ondas):
    w = SWA.SWAR()
    w.waves = [o.swav() for o in ondas]
    return w
