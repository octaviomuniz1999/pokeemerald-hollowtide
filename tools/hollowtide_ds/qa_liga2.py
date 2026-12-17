#!/usr/bin/env python3
"""Teste dirigido da Liga por dentro (16/12, Liga etapa 2), na ROM de conteudo + provas/visual + provas/porygon (warp
pelo PC do quarto). 300 = MAP_T10R0101 (o saguao), 301-304 = as salas do Will, do Koga, do Bruno e da Karen no HGSS
(Angelic, Riven, Du e Pkas), 305 = MAP_T10R0601 (a sala do campeao, etapa 3).

Casos:
- textos no ROM: as falas do GBA nos bancos 522 (guardas) e 523-526 (as quatro salas), lidas da ROM pronta;
- sem a 8a insignia: o guarda fala, recusa e a passagem continua fechada (o jogador nao chega a porta);
- com ela (o PC da prova recebe na RAM give_badge BADGE_RISING antes do warp): os dois guardas saem, "go forth", e a
  porta leva a 1a sala;
- em cada sala, numa sessao so (as flags e variaveis da Elite valem de uma sala para a outra): a porta de tras fecha
  ao entrar; a porta da frente esta fechada antes da luta; a fala de antes; a luta com o treinador certo (os golpes e
  niveis dos Pokemon do adversario na memoria da batalha batem com o time do slot no 0100, e com nenhum outro slot
  da Liga); a fala de depois; falando de novo, a mesma fala e sem luta; a porta da frente abre e leva a proxima sala;
- depois do Pkas a porta leva a sala do campeao.
Batalhas: o robo so aperta A (o Tyranitar da prova usa o Crunch). O teste confere os scripts, nao o balanceamento:
durante a luta ele mantem o Tyranitar com HP cheio, sem status e com PP, e os Pokemon do adversario com 1 HP
(BattlePokemon do hg-engine: golpes em +0x0C, PP em +0x2C, nivel em +0x34, HP em +0x4C, HP maximo em +0x50,
status em +0x6C), como o modo de QA das lutas longas no GBA.
Capturas de cada pagina das falas em PASTA (<caso>_pNN.png).
Uso: qa_liga2.py ROM ESTADO_DO_QUARTO PASTA   (HG_ENGINE: variavel HG, padrao /home/user/blurosie/hg-engine)
"""
import os, re, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita, PADRAO
from qa_cap1 import walk, advance

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HG = os.environ.get("HG", "/home/user/blurosie/hg-engine")
SAGUAO, CAMPEAO = 300, 305
RAM0 = 0x02000000
BADGE_RISING = 7                       # a 8a insignia de Lunia (Tide Badge, da Nami)
TYRANITAR, CRUNCH = 248, 242
# sala (header), nome, slot no DS (trainer_slots.json), slot do GBA, banco de texto
SALAS = [(301, "angelic", 440, "TRAINER_GLACIA", 523), (302, "riven", 494, "TRAINER_PHOEBE", 524),
         (303, "du", 501, "TRAINER_SIDNEY", 525), (304, "pkas", 429, "TRAINER_DRAKE", 526)]
TEXTOS = {(522, 5): "Beyond this point, only those", (522, 6): "Trainer! Believe in yourself",
          (522, 27): "You haven’t obtained all the Badges.",
          (523, 0): "Angelic: Oh. A challenger.", (523, 1): "Angelic: Go on, the next room is open.",
          (524, 0): "Riven: Welcome. I’m Riven", (524, 1): "Riven: Keep the data you got",
          (525, 0): "Du: Finally! It’s my turn!", (525, 1): "Du: The last one is Pkas.",
          (526, 0): "Pkas: I’m Pkas, the last", (526, 1): "Pkas: Behind that door is Doge"}


def ram(d):
    return bytes(d.emu.memory.unsigned[RAM0:RAM0 + 0x400000])


def times():
    """Time de cada slot da Liga no 0100 (golpes e nivel de cada Pokemon), com os numeros dos golpes do hg-engine."""
    moves = {k: int(v) for k, v in re.findall(r"#define\s+(MOVE_\w+)\s+(\d+)", open(os.path.join(HG, "include/constants/moves.h")).read())}
    patch = open(os.path.join(REPO, "hollowtide_ds/patches/content/0100-trainers.patch"), encoding="utf-8").read()
    out = {}
    for _, _, slot, _, _ in SALAS:
        # o lado novo do diff (linhas + e de contexto) da entrada do slot
        a = patch.index(f"\n+    [{slot}] = {{")
        linhas = []
        for l in patch[a + 1:].split("\n")[1:]:
            if l.startswith("-"):
                continue
            if l[1:].startswith("    [") or l.startswith("@@"):
                break
            linhas.append(l[1:])
        bloco = "\n".join(linhas)
        lv = [int(x) for x in re.findall(r"\.level = (\d+)", bloco)]
        mv = [[moves[m.strip()] for m in x.split(",")] for x in re.findall(r"\.moves = \{ ([^}]*) \}", bloco)]
        assert len(lv) == len(mv) == 5, slot
        out[slot] = list(zip(lv, mv))
    return out


def textos_no_rom(rom):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "msg_dump.py"), HG, rom, tmp],
                       check=True, capture_output=True)
        falhas = []
        for (banco, i), ini in TEXTOS.items():
            msgs = open(os.path.join(tmp, f"{banco:03d}.txt"), encoding="utf-8", newline="").read().split("\r\n")
            if i >= len(msgs) or not msgs[i].startswith(ini):
                falhas.append((banco, i, msgs[i][:40] if i < len(msgs) else None))
    return falhas


class Sessao:
    def __init__(self, v, pasta):
        self.v, self.d, self.pasta, self.ok = v, v.d, pasta, True
        self.times = times()

    def confere(self, nome, ok, extra=""):
        self.ok &= bool(ok)
        print(f"{nome:32} {self.d.where()} {extra} {'ok' if ok else 'FALHOU'}")

    def foto(self, nome):
        self.v.foto(f"{self.pasta}/{nome}.png")

    def ir(self, mapa, x, z, cod=b"", lado=1):
        """Warp pelo PC da prova; cod: comandos de script antes do warp (escritos na RAM, no lugar do warp da prova)."""
        d = self.d
        d.load(self.v.pc); d.wait(2)
        d.press("A", 4, 4)
        i = ram(d).find(PADRAO)
        assert i >= 0, "comando warp da prova nao achado na RAM"
        prog = cod + struct.pack("<6H", 176, mapa, 0, x, z, lado) + struct.pack("<2H", 97, 2)   # warp; releaseall; end
        for k, b in enumerate(prog):
            d.emu.memory.write_byte(RAM0 + i + k, b)
        for _ in range(60):
            d.wait(15)
            w = d.where()
            if w and w[0] == mapa and w[1:] == (x, z):
                break
        d.wait(150)
        advance(d, 2); d.wait(30)

    def falas(self, nome, limite=80, tecla="A"):
        """Le ate a caixa sumir, com uma captura de cada pagina nova. Devolve o numero de paginas."""
        d = self.d
        n, ultimo, calmo = 0, None, 0
        for _ in range(limite):
            im = d.emu.screenshot()
            if d.box_visible(im):
                calmo = 0
                for _ in range(40):                     # ate a pagina terminar de escrever (letra a letra)
                    d.wait(8)
                    im2 = d.emu.screenshot()
                    if im2.crop(d.BOX).tobytes() == im.crop(d.BOX).tobytes():
                        break
                    im = im2
                crop = im.crop(d.BOX).tobytes()
                if crop != ultimo and d.box_visible(im):
                    ultimo = crop
                    n += 1
                    im.crop((0, 0, 256, 192)).save(f"{self.pasta}/{nome}_p{n:02d}.png")
                d.press(tecla, 4, 30)
                continue
            if not d.top_is_field():
                break                                   # comecou a batalha
            calmo += 1
            if calmo >= 6:
                break
            d.wait(20)
        return n

    def falar(self, lado, nome):
        d = self.d
        d.press(lado, 4, 20); d.press("A", 4, 30)
        for _ in range(20):
            if d.box_visible():
                break
            d.wait(10)
        return self.falas(nome)

    def ate_parar(self, tecla, limite=14, mapa_fim=None):
        """Anda numa direcao ate parar (parede, objeto) ou trocar de mapa."""
        d = self.d
        for _ in range(limite):
            antes = d.where()
            walk(d, [tecla]); d.wait(10)
            w = d.where()
            if mapa_fim is not None and w and w[0] == mapa_fim:
                break
            if w == antes:
                walk(d, [tecla]); d.wait(10)          # o 1o aperto numa direcao nova so vira
                if d.where() == antes:
                    break
        return d.where()

    def passo(self, tecla):
        """Um tile numa direcao (o 1o aperto numa direcao nova pode so virar)."""
        d = self.d
        antes = d.where()
        for _ in range(3):
            walk(d, [tecla]); d.wait(10)
            if d.where() != antes:
                return True
        return False

    def ate_y(self, y, limite=16):
        """Sobe ou desce pela coluna atual ate a linha y."""
        d = self.d
        for _ in range(limite):
            w = d.where()
            if w[2] == y:
                return True
            if not self.passo("UP" if w[2] > y else "DOWN"):
                return False
        return d.where()[2] == y

    def batalha(self, slot):
        """A luta inteira (aperta A), com o modo de QA na memoria; devolve (houve, slots achados, especies)."""
        d = self.d
        mem = d.emu.memory
        pad = {}
        for s, time in self.times.items():
            for lv, mv in time:
                pad[struct.pack("<4H", *mv)] = (s, lv)
        achados, especies, houve, calmo = set(), set(), False, 0
        for it in range(2500):
            campo = d.top_is_field()
            if not campo:
                houve = True; calmo = 0
                if it % 3 == 0:
                    r = ram(d)
                    for p, (s, lv) in pad.items():
                        k = r.find(p)
                        while k >= 0:
                            base = k - 0x0C
                            if r[base + 0x34] == lv:
                                hp, mx = struct.unpack_from("<iI", r, base + 0x4C)
                                if 0 < mx < 1000 and 0 <= hp <= mx:
                                    achados.add(s); especies.add(struct.unpack_from("<H", r, base)[0])
                                    if hp > 1:
                                        mem.write_long(RAM0 + base + 0x4C, 1)
                            k = r.find(p, k + 1)
                    for m in re.finditer(rb"\xf8\x00.{10}\xf2\x00", r, re.S):
                        base = m.start()
                        if r[base + 0x34] == 100:
                            hp, mx = struct.unpack_from("<iI", r, base + 0x4C)
                            if 0 < mx < 1000 and 0 <= hp <= mx:
                                mem.write_long(RAM0 + base + 0x4C, mx)
                                mem.write_long(RAM0 + base + 0x6C, 0)
                                mem.write_byte(RAM0 + base + 0x2C, 10)
                d.press("A", 4, 20)
                continue
            if d.box_visible():
                calmo = 0
                if houve:
                    break                               # a fala de depois da luta
                d.press("A", 4, 30); continue
            calmo += 1
            if houve and calmo >= 10:
                break
            d.wait(15)
        return houve, achados, especies


def guardas(s):
    d = s.d
    # sem a 8a insignia: fala, recusa; a passagem continua fechada
    s.ir(SAGUAO, 11, 9, lado=0)
    n = s.falar("UP", "guarda_sem_insignia")
    advance(d, 4); d.wait(30)
    s.ate_parar("UP", 3, mapa_fim=301)
    w = d.where()
    s.foto("guarda_sem_insignia_depois")
    s.confere("guarda_sem_insignia_barra", n >= 3 and w is not None and w[0] == SAGUAO and w[1:] == (11, 9), f"paginas={n}")
    # com ela: os guardas saem e a porta leva a 1a sala (pelo lado: o jogador vai para a frente, como no GBA)
    s.ir(SAGUAO, 10, 8, cod=struct.pack("<2H", 295, BADGE_RISING), lado=0)
    n = s.falar("RIGHT", "guarda_com_insignia")
    advance(d, 4); d.wait(60)
    w = d.where()
    s.foto("guardas_sairam")
    s.confere("guardas_saem", n >= 3 and w is not None and w[:2] == (SAGUAO, 11), f"paginas={n}")
    # falando de novo (o guarda da direita, agora em 13,8): so o "go forth"
    n2 = 0
    if w is not None and w[1:] == (11, 9):
        s.passo("RIGHT"); s.passo("UP")                       # (12,9) -> (12,8), ao lado do guarda (13,8)
        n2 = s.falar("RIGHT", "guarda_de_novo")
        advance(d, 4); d.wait(30)
        s.passo("DOWN"); s.passo("LEFT")                      # volta a (11,9)
    s.confere("guarda_de_novo_go_forth", n2 == 1, f"paginas={n2}")
    w = s.ate_parar("UP", 4, mapa_fim=301)
    d.wait(300)
    s.foto("sala1_entrada")
    s.confere("porta_para_a_1a_sala", d.where() is not None and d.where()[0] == 301)


def sala(s, mapa, nome, slot, gba_slot, proxima):
    d = s.d
    w = d.where()
    s.confere(f"{nome}_sala", w is not None and w[0] == mapa)
    if not (w and w[0] == mapa):
        return False
    # a porta de tras fechou: descendo, o jogador para antes da saida (6,22)
    y0 = w[2]
    s.ate_parar("DOWN", 8)
    w = d.where()
    s.confere(f"{nome}_porta_de_tras_fechada", w[0] == mapa and w[2] < 22, f"(entrou em y={y0})")
    # ate o membro da Elite (sobe pela coluna 6 ate parar)
    s.ate_parar("UP", 14)
    ponto = d.where()
    # a porta da frente fechada antes da luta: pela coluna 5 ate o fim
    s.passo("LEFT"); s.ate_parar("UP", 14, mapa_fim=proxima)
    w = d.where()
    s.foto(f"{nome}_porta_fechada")
    s.confere(f"{nome}_porta_da_frente_fechada", w[0] == mapa and w[2] == 3)
    s.ate_y(ponto[2]); s.passo("RIGHT"); d.wait(20)
    # a fala de antes e a luta
    d.press("UP", 4, 20); d.press("A", 4, 30)
    for _ in range(20):
        if d.box_visible():
            break
        d.wait(10)
    n = s.falas(f"{nome}_antes")
    houve, achados, especies = s.batalha(slot)
    n_dep = s.falas(f"{nome}_depois")
    advance(d, 4); d.wait(90)
    s.confere(f"{nome}_fala_antes", n >= 2, f"paginas={n}")
    s.confere(f"{nome}_luta_slot_{slot}", houve and achados == {slot}, f"({gba_slot}) slots={sorted(achados)} especies={sorted(especies)}")
    s.confere(f"{nome}_fala_depois", n_dep >= 2 and d.where()[0] == mapa, f"paginas={n_dep}")
    # falando de novo: a mesma fala, sem luta
    n2 = s.falar("UP", f"{nome}_de_novo")
    luta = not d.top_is_field()
    advance(d, 4); d.wait(30)
    s.confere(f"{nome}_de_novo_sem_luta", n2 >= 2 and not luta, f"paginas={n2}")
    # a porta da frente abriu: pela coluna 5 ate a proxima sala
    s.passo("LEFT"); s.ate_parar("UP", 16, mapa_fim=proxima)
    d.wait(300)
    w = d.where()
    s.foto(f"{nome}_porta_aberta")
    s.confere(f"{nome}_porta_abre", w is not None and w[0] == proxima, f"-> {w}")
    return w is not None and w[0] == proxima


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    falhas = textos_no_rom(rom)
    ok = not falhas
    print(f"{'textos_no_rom':32} {falhas} {'ok' if ok else 'FALHOU'}")
    v = Visita(rom, estado, pasta)
    s = Sessao(v, pasta)
    s.ok &= ok
    guardas(s)
    for k, (mapa, nome, slot, gba_slot, _) in enumerate(SALAS):
        proxima = SALAS[k + 1][0] if k + 1 < len(SALAS) else CAMPEAO
        if not sala(s, mapa, nome, slot, gba_slot, proxima):
            s.ok = False
            break
    s.foto("sala_do_campeao")
    s.confere("chega_a_sala_do_campeao", s.d.where() is not None and s.d.where()[0] == CAMPEAO)
    print("RESULTADO Liga por dentro:", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    import shutil
    if "FAKETIME" not in os.environ and shutil.which("faketime"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(0 if main(*a[:3]) else 1)
