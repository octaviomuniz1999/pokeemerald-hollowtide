#!/usr/bin/env python3
"""Teste dirigido do ginasio da Nami e do Tidemouth Grand Hotel (09/12, Tidemouth etapa 3), na ROM de conteudo +
provas/visual + provas/porygon (496 = MAP_T02GYM0101, o ginasio de Viridian; 439 = MAP_T05R0701, o 1o andar da Radio
Tower de Lavender).

FLAG_HT_TIDEMOUTH_COMPLEX_DONE (o console do complexo, testado no qa_tidemouth_complexo) e ligada na RAM: o endereco
das flags sai da propria ROM, comparando a RAM antes e depois da fala da Nami em Tidemouth (que liga
FLAG_HT_TIDEMOUTH_NAMI_MET = FLAG_GOT_HM08, 389). O warp de prova recarrega sempre o mesmo estado, entao o endereco vale
para todos os casos; cada caso que precisa do complexo liga a flag depois do warp.

Casos: sem o complexo, o gatilho do ginasio fala e devolve o jogador, e a placa do hotel diz fechado; com o complexo, a
placa do hotel muda, os gatilhos do ginasio e do hotel deixam passar e as portas levam aos interiores; no ginasio, o
guia vem ate a entrada na 1a visita (e guarda o Pokemon que segue), o guia e a estatua falam, e os tres nadadores lutam;
a Nami fala, luta, da a insignia (Tide Badge, a vaga da Rising Badge), o HM07 e a fala do Waterfall; falando de novo,
nao luta. No hotel, a recepcionista oferece o descanso (sim: cura e fala da manha; nao: a fala da recusa) e os seis
outros NPCs falam.
Uso: qa_tidemouth_ginasio.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk, advance
from qa_route3 import batalha
import lunia_mundo as L

TIDEMOUTH, GINASIO, HOTEL = 57, 496, 439
NAMI_MET, COMPLEX_DONE = 389, 198
# ligadas pela prova (0922/0923) no PC do quarto: FLAG_GOT_TRAINER_CARD, FLAG_HT_DEFEATED_VESSEL, FLAG_HT_TRADEPOST_DONE
LIGADAS = (284, 305, 311)
RAM0 = 0x02000000
CHECKFLAG = 0x020665AC                   # CheckScriptFlagPassSave(ScriptState *, u16) (rom.ld do hg-engine)
FLAGS_OFS = 0x170 * 2                     # ScriptState: u16 vars[0x170]; u8 flags[...]


def ram(d):
    return bytes(d.emu.memory.unsigned[RAM0:RAM0 + 0x400000])


class Sessao:
    def __init__(self, v, pasta):
        self.v, self.d, self.pasta, self.ok, self.base = v, v.d, pasta, True, []

    def onde(self):
        w = self.d.where()
        if w and w[0] == TIDEMOUTH:
            o = L.ORIGENS["Tidemouth"]
            return (w[0], w[1] - o[0], w[2] - o[1])
        return w

    def confere(self, nome, ok, extra=""):
        self.ok &= bool(ok)
        print(f"{nome:28} {self.onde()} {extra} {'ok' if ok else 'FALHOU'}")

    def foto(self, nome):
        self.v.foto(f"{self.pasta}/{nome}.png")

    def ir(self, xy, mapa=None, complexo=False):
        if mapa is None:
            self.v.ir(*L.gba("Tidemouth", *xy), espera=40)
        else:
            self.v.ir(*xy, espera=40, mapa=mapa)
        if complexo:
            self.liga(COMPLEX_DONE)
        advance(self.d, 3); self.d.wait(20)

    def liga(self, flag):
        for b in self.base:
            a = b + flag // 8
            self.d.emu.memory.write_byte(a, self.d.emu.memory.unsigned[a] | (1 << (flag % 8)))

    def ler(self, lado, nome, sim=None):
        """Vira para o lado, A, foto da 1a caixa; le ate o fim. sim=False responde NAO no sim/nao (B), sim=True SIM (A)."""
        d = self.d
        d.press(lado, 4, 20); d.press("A", 4, 60); d.wait(120)
        caixa = d.box_visible()
        self.foto(nome)
        tecla = "B" if sim is False else "A"
        for _ in range(60):
            if not d.box_visible():
                d.wait(40)
                if not d.box_visible():
                    break
            d.press(tecla if sim is not None else "A", 4, 40)
        d.wait(60)
        return caixa

    def caixa_ao_andar(self, tecla):
        d = self.d
        walk(d, [tecla])
        for _ in range(20):
            if d.box_visible():
                return True
            d.wait(10)
        return False


def descobre_flags(s):
    """Endereco das flags de evento: o byte em que so o bit de FLAG_GOT_HM08 liga durante a fala da Nami, que nao mudou
    com o jogo parado, num bloco em que as tres flags que a prova liga no PC do quarto estao ligadas e a do complexo nao.
    17/12: o bloco tambem tem de ser alinhado (4 bytes) e bater com o ScriptState que o jogo passa a
    CheckScriptFlagPassSave (r0 + 0x2E0, como no qa_liga3); na regressao 71 um 2o bloco de lixo do heap (desalinhado,
    cheio de 0xff) passava nos outros filtros."""
    d = s.d
    ptrs = set()
    d.emu.memory.register_exec(CHECKFLAG, lambda addr, size: ptrs.add(d.emu.memory.register_arm9.r0))
    s.ir((31, 19))
    a0 = ram(d)
    d.wait(60)
    antes = ram(d)
    falou = s.ler("UP", "nami_tidemouth")
    depois = ram(d)
    d.wait(60)
    depois2 = ram(d)
    liga = lambda r, b, f: r[b + f // 8 - RAM0] & (1 << (f % 8))
    byte, bit = NAMI_MET // 8, 1 << (NAMI_MET % 8)
    cand = [RAM0 + i - byte for i in range(byte, len(antes) - 400)
            if antes[i] ^ depois[i] == bit and depois[i] & bit and a0[i] == antes[i] and depois2[i] == depois[i]]
    blocos = [b for b in cand if all(liga(antes, b, f) for f in LIGADAS) and not liga(antes, b, COMPLEX_DONE)]
    do_jogo = {p + FLAGS_OFS for p in ptrs if RAM0 <= p < RAM0 + 0x400000}
    s.base = [b for b in blocos if b % 4 == 0 and b in do_jogo]
    s.confere("enderecos_das_flags", falou and len(s.base) == 1 and len(do_jogo) == 1,
              f"{len(cand)} -> {[hex(b) for b in blocos]} script={[hex(b) for b in do_jogo]} -> {[hex(b) for b in s.base]}")


def luta_e_falas(s, nome):
    """Aperta A enquanto houver caixa ou batalha; conta as caixas depois da luta (fotos de algumas)."""
    d = s.d
    lutou, falas, calmo = False, 0, 0
    for _ in range(900):
        if not d.top_is_field():
            lutou = True; calmo = 0
            d.press("A", 4, 20); continue
        if d.box_visible():
            calmo = 0
            if lutou:
                falas += 1
                if falas in (2, 6, 10, 14, 18):
                    s.foto(f"{nome}_depois_{falas:02d}")
            d.press("A", 4, 40); continue
        calmo += 1
        if calmo >= 8 and (lutou or calmo >= 40):
            break
        d.wait(15)
    advance(d, 6); d.wait(60)
    return lutou, falas


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    s = Sessao(v, pasta)
    d = s.d
    descobre_flags(s)
    if "--flags" in sys.argv:                                   # depuracao: so o endereco das flags
        return s.ok
    # sem o complexo: o ginasio fechado (fala e volta) e a placa do hotel fechado
    s.ir((18, 26))
    c = s.caixa_ao_andar("UP"); s.foto("ginasio_fechado"); advance(d, 10); d.wait(60)
    s.confere("ginasio_fechado", c and s.onde() == (TIDEMOUTH, 18, 26))
    s.ir((39, 15))
    s.confere("placa_hotel_fechado", s.ler("UP", "placa_hotel_fechado"))
    # com o complexo: a placa do hotel aberto; os gatilhos passam e as portas levam aos interiores
    s.ir((39, 15), complexo=True)
    s.confere("placa_hotel_aberto", s.ler("UP", "placa_hotel_aberto"))
    s.ir((18, 26), complexo=True)
    c = s.caixa_ao_andar("UP")
    s.confere("gatilho_ginasio_passa", not c and s.onde() == (TIDEMOUTH, 18, 25))
    walk(d, ["UP"]); d.wait(240)
    s.foto("ginasio_entrada")
    s.confere("porta_do_ginasio", s.onde() is not None and s.onde()[0] == GINASIO)
    # 1a visita: um passo para dentro, o guia vem ate a entrada (gatilho do HGSS na linha 46)
    c = s.caixa_ao_andar("UP"); s.foto("guia_na_entrada")
    advance(d, 14); d.wait(90)
    s.confere("guia_vem_a_entrada", c and s.onde()[0] == GINASIO)
    s.ir((44, 18), complexo=True)
    c = s.caixa_ao_andar("UP")
    s.confere("gatilho_hotel_passa", not c and s.onde() == (TIDEMOUTH, 44, 17))
    walk(d, ["UP"]); d.wait(240)
    s.foto("hotel_entrada")
    s.confere("porta_do_hotel", s.onde() is not None and s.onde()[0] == HOTEL)
    # ginasio: o guia, a estatua e os tres nadadores (A, B, C de baixo para cima)
    s.ir((6, 46), GINASIO)
    s.confere("guia", s.ler("RIGHT", "guia"))
    s.ir((3, 46), GINASIO)
    s.confere("estatua", s.ler("UP", "estatua"))
    for nome, xy, lado in (("nadadora_a", (3, 37), "LEFT"), ("nadador_b", (3, 23), "LEFT"), ("nadadora_c", (5, 12), "UP")):
        s.ir(xy, GINASIO)
        d.press(lado, 4, 20); d.press("A", 4, 60)
        houve = False
        for _ in range(20):
            if d.box_visible() or not d.top_is_field():
                s.foto(nome)
                houve = batalha(d, 1500)
                break
            d.wait(15)
        advance(d, 8); d.wait(60)
        s.confere(nome, houve and s.onde()[0] == GINASIO)
    # a Nami: fala, luta, insignia, HM07 e a fala do Waterfall; de novo, sem luta
    s.ir((5, 5), GINASIO)
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
    fala = d.box_visible()
    s.foto("nami_fala")
    lutou, falas = luta_e_falas(s, "nami")
    s.confere("nami_luta_insignia_hm07", fala and lutou and falas >= 4 and s.onde()[0] == GINASIO, f"falas={falas}")
    d.press("UP", 4, 20); d.press("A", 4, 60); d.wait(120)
    de_novo = d.box_visible()
    s.foto("nami_de_novo")
    luta_de_novo = False
    for _ in range(12):
        if not d.top_is_field():
            luta_de_novo = True
            break
        d.press("A", 4, 30); d.wait(30)
    advance(d, 6); d.wait(60)
    s.confere("nami_de_novo_sem_luta", de_novo and not luta_de_novo)
    # hotel: a recepcionista (NAO e depois SIM, com a cura) e os outros seis
    s.ir((7, 8), HOTEL)
    s.confere("recepcao_nao", s.ler("DOWN", "recepcao_nao", sim=False) and s.onde()[0] == HOTEL)
    s.ir((7, 8), HOTEL)
    s.confere("recepcao_descanso", s.ler("DOWN", "recepcao_descanso", sim=True) and s.onde()[0] == HOTEL)
    for nome, xy, lado in (("concierge", (9, 8), "RIGHT"), ("funcionario_escada", (16, 4), "UP"),
                           ("elevador", (5, 4), "UP"), ("hospede_1", (13, 5), "RIGHT"), ("hospede_3", (4, 6), "LEFT")):
        s.ir(xy, HOTEL)
        s.confere(nome, s.ler(lado, nome))
    # a menina anda a toa (como no GBA): tenta dos lados de onde ela pode estar
    ok_menina = False
    for xy, lado in (((4, 5), "UP"), ((5, 4), "LEFT"), ((4, 3), "DOWN"), ((6, 4), "LEFT"), ((4, 6), "UP")):
        v.ir(*xy, espera=40, mapa=HOTEL)                        # sem o A de limpeza do s.ir: ele falaria com ela
        if s.ler(lado, "hospede_2"):
            ok_menina = True
            break
    s.confere("hospede_2", ok_menina)
    print("RESULTADO ginasio da Nami e hotel:", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    if not os.environ.get("FAKETIME"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
