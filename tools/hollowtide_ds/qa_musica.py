#!/usr/bin/env python3
"""Teste das musicas definitivas do Cap. 12 (18/12), na ROM de conteudo + provas/visual + provas/porygon (warp pelo
PC do quarto, como no qa_storm2/3). Para cada mapa/cena confere qual sequencia toca e que ela nao fica muda:
  - o id pedido ao PlayBGM (gancho em 0x02005D48, r0) e o id da BGM atual na RAM (trabalho do som do HGSS, logo
    depois do heap de som: SND_BGM_ATUAL, levantado no QA de bancada de 18/12 comparando trilha, caverna e crista);
  - o banco e o SWAR novos da sequencia estao carregados no heap de som (a tabela FAT do SDAT na RAM guarda o
    endereco de cada arquivo carregado; sem banco, o sequenciador nao toca);
  - o audio gravado (WAV do nucleo do DeSmuME, sincrono com a emulacao) tem nivel (RMS) acima do do mapa sem musica
    (so chuva e trovao: ~1100 na trilha, medido com o banco sem carregar).
Casos: trilha, crista e cume (SEQ_HT_ROUTE120), caverna do Steven (SEQ_HT_CAVE_OF_ORIGIN), o epilogo pelo header e
pela cena (SEQ_HT_ABNORMAL_WEATHER; no fim da cena a volta ao cume toca a da montanha), o encontro com a Cynthia
(SEQ_HT_CYNTHIA_ENCONTRO, no aviso) e a luta com ela (SEQ_HT_VS_CYNTHIA). Antes, na ROM: as cinco vagas do SDAT,
os bancos nas vagas 739-749 e a musica dos headers 32, 90, 462 e 526.
Os WAV (alguns segundos de cada musica) ficam em PASTA/<musica>.wav. Uso: qa_musica.py ROM ESTADO_DO_QUARTO PASTA
"""
import ctypes, math, os, re, struct, sys, wave
sys.path.insert(0, os.path.dirname(__file__))
import ndspy.rom
import ndspy.soundArchive as SA
from qa_visual import Visita
from qa_storm2 import Teste, textos
from hgss_catalog import HDR

PLAYBGM = 0x02005D48
SND_HEAP = 0x02111A00             # heap de quadros do som (NNS): +0x24 cabeca, +0x28 cauda
SND_BGM_ATUAL = 0x021D0554        # u16: a BGM que esta tocando
RMS_MIN = 1500                    # acima do ambiente da trilha sem musica (~1100)
SETVAR = 41
SEQS = {"SEQ_HT_CYNTHIA_ENCONTRO": 1362, "SEQ_HT_VS_CYNTHIA": 1363, "SEQ_HT_ROUTE120": 1364,
        "SEQ_HT_CAVE_OF_ORIGIN": 1365, "SEQ_HT_ABNORMAL_WEATHER": 1366}
HEADERS = {32: "SEQ_HT_ROUTE120", 90: "SEQ_HT_ROUTE120", 462: "SEQ_HT_CAVE_OF_ORIGIN", 526: "SEQ_HT_ABNORMAL_WEATHER"}


def arquivos_sdat(rom):
    """{seq: (arquivo do banco, [arquivos dos SWAR fora a WAVE_ARC_BASIC])} pela INFO do SDAT pronto."""
    raw = ndspy.rom.NintendoDSRom.fromFile(rom).getFileByName("data/sound/gs_sound_data.sdat")
    io = struct.unpack_from("<I", raw, 0x18)[0]

    def reg(parte, i):
        base = io + struct.unpack_from("<I", raw, io + 8 + 4 * parte)[0]
        o = struct.unpack_from("<I", raw, base + 4 + 4 * i)[0]
        return io + o if o else None
    out = {}
    for nome, sid in SEQS.items():
        r = reg(0, sid)
        if r is None:
            continue
        fid, _, bank = struct.unpack_from("<HHH", raw, r)
        rb = reg(2, bank)
        bfile = struct.unpack_from("<H", raw, rb)[0]
        arcs = [a for a in struct.unpack_from("<4H", raw, rb + 4) if a not in (0xFFFF, 700)]
        out[nome] = (bank, bfile, [struct.unpack_from("<H", raw, reg(3, a))[0] for a in arcs])
    return out


def conferir_rom(rom):
    falhas = []
    sd = SA.SDAT(ndspy.rom.NintendoDSRom.fromFile(rom).getFileByName("data/sound/gs_sound_data.sdat"))
    for nome, sid in SEQS.items():
        n, q = sd.sequences[sid]
        if q is None or n != nome or not 739 <= q.bankID < 750:
            falhas.append(f"{nome}: {n} banco={getattr(q, 'bankID', None)}")
    r = ndspy.rom.NintendoDSRom.fromFile(rom)
    a9 = r.loadArm9()
    sec = next(s for s in a9.sections if s.ramAddress <= HDR < s.ramAddress + len(s.data))
    for h, nome in HEADERS.items():
        dia, noite = struct.unpack_from("<HH", sec.data, HDR - sec.ramAddress + 24 * h + 12)
        if dia != SEQS[nome] or noite != SEQS[nome]:
            falhas.append(f"header {h}: {dia}/{noite} (esperado {SEQS[nome]})")
    return falhas


class Musica(Teste):
    def __init__(self, v, pasta, rom):
        super().__init__(v, pasta, rom)
        self.arqs = arquivos_sdat(rom)
        self.pedidas = []
        d = self.d
        d.emu.memory.register_exec(PLAYBGM, lambda a, s: self.pedidas.append(d.emu.memory.register_arm9.r0))
        lib = d.emu.lib
        lib._Z9WAV_BeginPKc7WAVMode.argtypes = [ctypes.c_char_p, ctypes.c_int]
        self.lib = lib

    def confere(self, nome, ok, info=""):
        print(f"{nome:32} {info} {'ok' if ok else 'FALHOU'}")
        self.ok &= bool(ok)

    def livre(self):
        m = self.d.emu.memory.unsigned
        cab, cauda = struct.unpack("<II", bytes(m[SND_HEAP + 0x24:SND_HEAP + 0x2C]))
        return cauda - cab

    def bgm_ram(self):
        return self.d.emu.memory.unsigned.read_short(SND_BGM_ATUAL)

    def carregado(self, nome):
        """O banco e os SWAR novos da sequencia tem endereco na FAT do SDAT na RAM."""
        m = bytes(self.d.emu.memory.unsigned[0x02000000:0x02400000])
        _, bfile, swars = self.arqs[nome]
        i = m.find(b"FAT ")
        while i >= 0:
            n = struct.unpack_from("<I", m, i + 8)[0]
            if 1000 < n < 5000:
                mem = lambda f: struct.unpack_from("<I", m, i + 12 + 16 * f + 8)[0]
                return mem(bfile) != 0 and all(mem(f) != 0 for f in swars)
            i = m.find(b"FAT ", i + 1)
        return False

    def gravar(self, arq, quadros):
        p = os.path.join(self.pasta, arq + ".wav")
        self.lib._Z9WAV_BeginPKc7WAVMode(p.encode(), 0)
        self.d.wait(quadros)
        self.lib._Z7WAV_Endv()
        w = wave.open(p)
        b = w.readframes(w.getnframes())
        a = struct.unpack(f"<{len(b) // 2}h", b)
        return math.sqrt(sum(x * x for x in a) / max(1, len(a))), w.getnframes() / w.getframerate()

    def tocando(self, caso, nome, arq, quadros=900):
        """Confere a sequencia que toca agora e grava o audio."""
        esperado = SEQS[nome]
        pedida = self.pedidas[-1] if self.pedidas else None
        ram_ = self.bgm_ram()
        carregou = self.carregado(nome)
        rms, seg = self.gravar(arq, quadros)
        self.confere(caso, pedida == esperado and ram_ == esperado and carregou and rms >= RMS_MIN,
                     f"PlayBGM={pedida} RAM={ram_} (esperado {esperado} {nome}) banco_carregado={carregou} "
                     f"RMS={rms:.0f} ({seg:.0f} s) heap_livre={self.livre()}")
        return rms


def mapas(s):
    s.ir_gba("StormTrail", 14, 38)
    s.tocando("trilha_route120", "SEQ_HT_ROUTE120", "musica_route120_trilha")
    s.ir_gba("StormRidge", 17, 20)
    s.tocando("crista_route120", "SEQ_HT_ROUTE120", "musica_route120_crista", 300)
    s.ir_gba("StormSummit", 12, 17)
    s.tocando("cume_route120", "SEQ_HT_ROUTE120", "musica_route120_cume", 300)
    s.ir(462, 10, 10)
    s.tocando("caverna_cave_of_origin", "SEQ_HT_CAVE_OF_ORIGIN", "musica_cave_of_origin", 1200)
    s.ir(526, 19, 15)
    s.tocando("epilogo_header", "SEQ_HT_ABNORMAL_WEATHER", "musica_abnormal_weather_header", 300)


def epilogo_cena(s):
    d = s.d
    cod = struct.pack("<3H", SETVAR, s.num["VAR_HT_EPILOGUE"], 1)
    s.ir(526, 19, 15, cod=cod)
    s.tocando("epilogo_cena", "SEQ_HT_ABNORMAL_WEATHER", "musica_abnormal_weather", 900)
    for _ in range(300):                                  # a cena segue sozinha ate a volta ao cume
        w = d.where()
        if w and w[0] == 90:
            break
        if d.box_visible():
            d.press("A", 4, 30)
        else:
            d.wait(20)
    d.wait(200)
    s.tocando("epilogo_volta_ao_cume", "SEQ_HT_ROUTE120", "_volta_cume", 120)


def cynthia(s, pag):
    d = s.d
    s.ir_gba("StormRidge", 17, 15, lado=0)
    s.passo("UP")
    s.pagina(None)                                        # 1a pagina do aviso: a musica do encontro ja tocou
    s.tocando("cynthia_encontro", "SEQ_HT_CYNTHIA_ENCONTRO", "musica_cynthia_encontro", 900)
    k, ult = s.ler("cynthia_aviso", pag(636, 3))          # o fluxo do qa_storm2 (cynthia_nao) a partir daqui
    ult = s.pergunta("cynthia_pergunta1", False, ult)
    k2, ult = s.ler("cynthia_aviso2", pag(636, 5), ult)
    ult = s.pergunta("cynthia_pergunta2", False, ult)
    s.falas("cynthia_antes_da_luta")
    for _ in range(60):                                   # a luta comeca (tela de baixo deixa de ser o campo)
        if not d.top_is_field():
            break
        d.wait(10)
    d.wait(240)
    s.foto("cynthia_luta")
    s.tocando("cynthia_luta", "SEQ_HT_VS_CYNTHIA", "musica_cynthia_luta", 1200)


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    falhas = conferir_rom(rom)
    print(f"{'rom_sdat_e_headers':32} {falhas or ''} {'ok' if not falhas else 'FALHOU'}")
    _, pag = textos(rom)
    v = Visita(rom, estado, pasta)
    s = Musica(v, pasta, rom)
    s.ok &= not falhas
    mapas(s)
    epilogo_cena(s)
    cynthia(s, pag)
    print("RESULTADO musicas do Cap. 12:", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3]) else 1)
