#!/usr/bin/env python3
"""Pessoas e itens nas divisas de zona (24/12, defeito do diretor: "o velho aparece do nada na troca de rota"), na ROM de
conteudo + provas/visual. Os objetos sao lidos do campo na RAM, a cada quadro.

1. cruza: cada divisa a pe, ida, volta e ida, pelos passos em que se ve mais gente. Ninguem que esta no alcance da camera
   pode surgir, sumir, trocar de lugar na lista (seria recriado: pisca) nem existir em dobro.
2. fala: quem tem copia fala igual depois de o jogador cruzar a linha e chegando direto pela zona dele.
3. copia: falar com a copia sem cruzar a linha, onde se chega a ela, da a mesma fala, o item (uma vez) ou a luta (uma vez).
4. treinador: a copia nao luta nem trava; depois da linha o treinador enxerga, luta uma vez e nao repete.
5. item: apanhado depois da linha, some das duas zonas e nao volta ao cruzar.
6. flag: com a flag de sumico ligada nao ha original nem copia, nos dois sentidos.
7. salva: SAVE do jogo ao lado da linha com a copia a vista, emulador fechado, CONTINUE: os mesmos objetos, e cruza bem.
Uso: qa_npcs_divisa.py ROM ESTADO_DO_QUARTO PASTA [caso ...] [--zona N] [--so COPIA_ZONA_ID]
"""
import collections, os, re, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_visual import Visita
from qa_liga2 import Sessao, ram, RAM0
from qa_liga3 import Flags
from qa_divisas import Trilha, DIRS
from qa_cap1 import advance
import divisas as D
import lunia_mundo as L

NOMES = {v: k for k, v in DIRS.items()}
FACE = {"UP": 0, "DOWN": 1, "LEFT": 2, "RIGHT": 3}
PASSO, COPIA_BIT, INVISIVEL = 0x12C, 1 << 25, 1 << 9
SEGUIDOR, JOGADOR = 253, 255
FLAG_TREINADOR = 1360                                         # TRAINER_FLAG_BASE; o script do treinador N e 2999 + N
REPELENTE = 0x0202DB04                                        # quantos passos faltam (r0 = ponteiro), como no qa_mar
OLHA = {14: "UP", 15: "DOWN", 16: "LEFT", 17: "RIGHT"}        # movimentos parados dos treinadores de Lunia
PARADO = 5                                                    # fotos iguais seguidas (40 quadros) = a fala acabou
SALVAR = (124, 115)                                           # botao SAVE no menu da prova (sem a Pokedex)

# a guarda no comeco da Route 7 (gatilho em z 285) so deixa subir a Passway com a Mineral Badge: a prova da a insignia
GUARDA, INSIGNIA = {(236, 285), (237, 285)}, struct.pack("<2H", 295, 5)

Vivo = collections.namedtuple("Vivo", "lugar zona id copia x z tipo script gfx inv")


class Caminhos(Trilha):
    """Os caminhos passam pelo mato: o repelente do teste esta sempre ligado."""
    def livre(self, t, mato=True):
        return super().livre(t, True)


class Teste(Sessao):
    def __init__(self, rom, estado, pasta):
        self.v = Visita(rom, estado, pasta); self.d = self.v.d
        self.rom, self.estado, self.pasta, self.ok = rom, estado, pasta, True
        self.fl = Flags(self.d)
        self.t, self.w = Caminhos(rom), D.Mundo(rom)
        self.pas = D.passagens(self.w, L.CELLS)
        self.copias = [(z, o) for z in sorted({z for k in self.pas for z in k}) for o in self.w.objetos(z)
                       if o.copia and o.param[1]]                       # as antigas do HGSS (param1 0) ficam fora de Lunia
        self.repetidos = self.ids_repetidos()

    def linha(self, nome, ok, txt=""):
        self.ok &= bool(ok)
        print(f"{nome:34} {txt} {'ok' if ok else 'FALHOU'}", flush=True)

        self.repele()

    def repele(self):
        mem = self.d.emu.memory
        mem.register_exec(REPELENTE + 2, lambda a, n: mem.write_byte(mem.register_arm9.r0, 200))     # sem selvagens

    def ids_repetidos(self):
        """Duas pessoas com o mesmo id na mesma zona (Breezeport, id 5: ja era assim). Nenhuma tem copia; a conta separa."""
        n = collections.Counter(o.chave for z in {z for k in self.pas for z in k} for o in self.w.objetos(z) if not o.copia)
        r = {k for k, v in n.items() if v > 1}
        assert not r & {o.chave for _, o in self.copias}, r
        return r

    def chave(self, o):
        k = (o.zona, o.id)
        return k + (o.gfx,) if k in self.repetidos else k

    # --- os objetos do campo ------------------------------------------------------------------------------------------
    def vivos(self):
        d = self.d
        mgr = d.u32(d.fsys + 0x3C); base = d.u32(mgr + 0x124); n = d.u32(mgr + 4)
        b = bytes(d.emu.memory.unsigned[base:base + PASSO * min(n, 64)])
        out = []
        for i in range(len(b) // PASSO):
            u = struct.unpack_from("<10I", b, i * PASSO)
            if u[0] & 1 and u[2] not in (SEGUIDOR, JOGADOR):
                cp = bool(u[0] & COPIA_BIT)
                x, z = struct.unpack_from("<I4xI", b, i * PASSO + 0x64)
                out.append(Vivo(i, u[7] if cp else u[3], u[2], cp, x, z, u[6], u[8], u[4], bool(u[0] & INVISIVEL)))
        return out

    def acha(self, chave):
        return [o for o in self.vivos() if (o.zona, o.id) == chave]

    def tile(self):
        w = self.d.where()
        return (w[1], w[2])

    # --- andar olhando ------------------------------------------------------------------------------------------------
    def quadro(self):
        """Um quadro; confere que ninguem a vista surgiu, sumiu, mudou de lugar na lista ou dobrou."""
        self.d.wait(1); self.n += 1
        t, agora = self.tile(), {}
        for o in self.vivos():
            k = self.chave(o)
            if k in agora:
                self.erros.append(f"{k} em dobro no quadro {self.n}")
            agora[k] = o
        for k in agora.keys() ^ self.antes.keys():
            o = agora.get(k) or self.antes[k]
            if abs(o.x - t[0]) <= D.LADOS and -D.NORTE <= o.z - t[1] <= D.SUL:
                self.trocas.append((self.n, k in agora, k, (o.gfx, o.x, o.z)))
        for k in agora.keys() & self.antes.keys():
            if agora[k].lugar != self.antes[k].lugar or agora[k].inv != self.antes[k].inv:
                self.erros.append(f"{k} recriado no quadro {self.n}")
        self.antes = agora
        if self.fotos is not None:
            self.fotos.append(self.d.emu.screenshot().crop((0, 0, 256, 192)).convert("RGB"))

    def comeca(self, fotos=None):
        self.n, self.erros, self.trocas, self.fotos = 0, [], [], fotos
        self.antes = {self.chave(o): o for o in self.vivos()}

    def anda(self, caminho):
        from ds_driver import KEYS, keymask
        for alvo in caminho[1:]:
            for i in range(8):
                t = self.tile()
                if t == alvo:
                    break
                if i and self.d.box_visible():                 # placa que se le sozinha ao subir ate ela
                    advance(self.d, 3)
                dv = (alvo[0] - t[0], alvo[1] - t[1])
                if dv not in DIRS:
                    return f"fora do caminho em {t}, indo a {alvo}"
                k = keymask(KEYS[NOMES[dv] if dv in NOMES else DIRS[dv]])
                self.d.emu.input.keypad_add_key(k)
                for _ in range(16):
                    self.quadro()
                self.d.emu.input.keypad_rm_key(k)
                for _ in range(8):
                    self.quadro()
            else:
                self.foto(f"parado_{alvo[0]}_{alvo[1]}")
                return f"parado em {self.tile()} antes de {alvo}, com {[o for o in self.vivos() if (o.x, o.z) == alvo]}"
        return None

    def surgiu(self):
        """As trocas que se notam. A mesma pessoa posta nas duas zonas (mesmo grafico e lugar) troca sem se notar se for no
        mesmo quadro."""
        r = []
        for n, veio, k, onde in self.trocas:
            par = [m for m, v2, k2, o2 in self.trocas if v2 != veio and o2 == onde and k2 != k]
            if not par or min(abs(m - n) for m in par) > 0:
                r.append(f"{k} {'surgiu' if veio else 'sumiu'} em {onde[1:]} no quadro {n}"
                         + (f" (par a {min(abs(m - n) for m in par)} quadros)" if par else ""))
        return r

    # --- 1. divisas ---------------------------------------------------------------------------------------------------
    def reta(self, p, q, folga=3):
        """Tiles em linha: ate `folga` antes de p, p, q, ate `folga` depois de q."""
        dx, dz = q[0] - p[0], q[1] - p[1]
        if not (self.t.livre(p, True) and self.t.livre(q, True)):
            return None
        a, b = [p], [q]
        for s, l in ((-1, a), (1, b)):
            while len(l) <= folga:
                v = (l[-1][0] + s * dx, l[-1][1] + s * dz)
                if not self.t.livre(v, True) or self.w.header(*v) != self.w.header(*l[0]):
                    break
                l.append(v)
        return a[::-1] + b

    def casos(self, a, b):
        """Os passos da divisa que juntos mostram todos os objetos vistos dali; [(caminho, chaves)]."""
        pq = self.pas[(a, b)]
        objs = {o.chave: o for z in (a, b) for o in self.w.objetos(z) if o.some != D.NUNCA_N and not self.fl(o.some or 0)}
        op = []
        for p, q in pq:
            r = self.reta(p, q)
            if r:
                op.append((r, {k for k, o in objs.items() if D.ve(p, o) or D.ve(q, o)}))
        falta, out = set().union(*[s for _, s in op]) if op else set(), []
        while op and (falta or not out):
            r, s = max(op, key=lambda c: (len(c[1] & falta), min(3, c[0].index(c[0][0]) + len(c[0]))))
            out.append((r, s)); falta -= s
        return out

    def cruza(self, zona=None):
        so_surf, total = [], 0
        for (a, b) in sorted(self.pas):
            if zona and zona not in (a, b):
                continue
            cs = self.casos(a, b)
            if not cs:
                so_surf.append((a, b)); continue
            for i, (r, chaves) in enumerate(cs):
                self.ir(a, *r[0]); self.d.wait(60)
                self.comeca()
                erro = self.anda(r) or self.anda(r[::-1]) or self.anda(r)
                s = self.surgiu()
                total += 1
                bom = not erro and not s and not self.erros
                self.linha(f"cruza_{a}_{b}_{i}", bom, f"{r[0]} -> {r[-1]} x3, {len(chaves)} a vista"
                           + "".join(f"; {x}" for x in ([erro] if erro else []) + s[:3] + self.erros[:3]))
                if not bom:
                    self.foto(f"cruza_{a}_{b}_{i}")
        print(f"divisas a pe: {total} passagens; so com Surf: {so_surf}")

    # --- falar --------------------------------------------------------------------------------------------------------
    def chega(self, chave, dentro=None):
        """Anda ate o lado do objeto (onde ele estiver) e vira para ele. None ou o motivo."""
        for _ in range(6):
            o = self.acha(chave)
            if len(o) != 1:
                return f"{len(o)} objetos {chave}"
            o = o[0]; t = self.tile()
            for dv, k in DIRS.items():
                if (t[0] + dv[0], t[1] + dv[1]) == (o.x, o.z):
                    self.d.press(k, 2, 20)
                    return None
            prev = self.t.busca(t, alcance=60, dentro=dentro)
            lados = [u for u in prev if abs(u[0] - o.x) + abs(u[1] - o.z) == 1]
            if not lados:
                return f"nao se chega a {chave} de {t}"
            c = min((self.t.volta(prev, u) for u in lados), key=len)
            erro = self.anda(c)
            if erro and "fora" not in erro and "parado" not in erro:
                return erro
        return "o objeto andou"

    def parada(self, nome, im, fotos=150):
        """Espera a pagina acabar de ser escrita; devolve a ultima foto com a caixa aberta. Acabou = PARADO fotos seguidas
        iguais, de 8 em 8 quadros: a letra sai de 4 em 4 quadros e o espaco nao muda a caixa, entao uma igualdade so pode cair
        no meio da frase. A seta nao serve de sinal: a ultima pagina nao tem. Se nunca parar, falha em vez de aceitar."""
        d, iguais = self.d, 0
        for _ in range(fotos):
            d.wait(8); im2 = d.emu.screenshot()
            if not d.box_visible(im2):                         # fechou sozinha: vale o que estava escrito
                return im
            iguais = iguais + 1 if im2.crop(d.BOX).tobytes() == im.crop(d.BOX).tobytes() else 0
            im = im2
            if iguais >= PARADO:
                return im
        self.linha(nome + "_texto", False, f"a caixa nao parou de mudar em {8 * fotos} quadros")
        return im

    def le(self, nome, limite=40):
        """A e as paginas da fala (o recorte da caixa), ate voltar ao campo ou comecar uma luta."""
        d = self.d
        d.press("A", 4, 30)
        for _ in range(20):
            if d.box_visible():
                break
            d.wait(10)
        pag, calmo = [], 0
        for _ in range(limite):
            im = d.emu.screenshot()
            if d.box_visible(im):
                calmo = 0
                im = self.parada(nome, im)
                c = im.crop(d.BOX).convert("RGB").tobytes()
                if not pag or pag[-1] != c:
                    pag.append(c)
                    if len(pag) == 1:
                        im.crop((0, 0, 256, 192)).save(f"{self.pasta}/{nome}.png")
                d.press("B", 4, 30)
                continue
            calmo += 1
            if calmo >= 6 or not d.top_is_field():
                break
            d.wait(20)
        return pag

    def original(self, o):
        return next(x for x in self.w.objetos(o.zona) if x.id == o.id and not x.copia)

    def passagem(self, z, o):
        """Caminho de z para a zona do original com o objeto a vista; prefere o mais perto dele."""
        k = (min(z, o.zona), max(z, o.zona))
        op = []
        for p, q in self.pas.get(k, []):
            p, q = (p, q) if z < o.zona else (q, p)
            r = self.reta(p, q)
            if r and (D.ve(p, o) or D.ve(q, o)):
                op.append((abs(o.x - q[0]) + abs(o.z - q[1]) - len(r), r))
        return min(op)[1] if op else None

    def reais(self, filtro, zona=None):
        """[(zona da copia, copia, original)] que o filtro aceita."""
        return [(z, c, self.original(c)) for z, c in self.copias if filtro(self.original(c)) and (not zona or zona in (z, c.zona))]

    def fala(self, zona=None):
        for z, c, o in self.reais(lambda o: o.tipo == 0 and o.script < 2000, zona):
            nome, r = f"fala_{z}_{o.zona}_{o.id}", self.passagem(z, c)
            if not r:
                self.linha(nome, True, "sem passagem a pe com ele a vista (fica com o calculo)"); continue
            self.ir(z, *r[0]); self.comeca()
            erro = self.anda(r)
            copia = [x for x in self.antes.values() if (x.zona, x.id) == c.chave]
            if not erro and (len(copia) != 1 or copia[0].copia):
                erro = f"depois da linha: {copia}"
            fim = self.tile()
            erro = erro or self.chega(c.chave)
            if erro and erro.startswith("nao se chega"):
                self.linha(nome, True, erro + " (atras de balcao, cerca ou agua)"); continue
            a = self.le(nome) if not erro else []
            self.ir(o.zona, *fim); self.comeca()
            erro = erro or self.chega(c.chave)
            b = self.le(nome + "_direto") if not erro else []
            self.linha(nome, not erro and a and a == b, f"{len(a)} paginas, direto {len(b)}" + (f"; {erro}" if erro else ""))

    # --- 3. a copia, sem cruzar ---------------------------------------------------------------------------------------
    def luta(self, script):
        """Depois do A ou da vista: le ate a luta, vence; [treinadores que ficaram vencidos]."""
        d = self.d
        antes = [n for n in range(1, 760) if self.fl(FLAG_TREINADOR + n)]
        for _ in range(60):
            if not d.top_is_field():
                break
            if d.box_visible():
                d.press("A", 4, 20)
            d.wait(10)
        else:
            return None
        venceu = self.vence()
        advance(d, 6); d.wait(60)
        agora = [n for n in range(1, 760) if self.fl(FLAG_TREINADOR + n)]
        return [n + 2999 for n in agora if n not in antes] if venceu and d.top_is_field() else []

    def vence(self):
        """A luta inteira no A (Crunch), com o Tyranitar da prova sempre cheio, sem status e com PP (como no qa_storm2)."""
        d, mem = self.d, self.d.emu.memory
        for i in range(2500):
            if d.top_is_field():
                d.wait(60)
                if d.top_is_field():
                    return True
            if i % 3 == 0:
                r = ram(d)
                for m in re.finditer(rb"\xf8\x00.{10}\xf2\x00", r, re.S):
                    b = m.start()
                    hp, mx = struct.unpack_from("<iI", r, b + 0x4C)
                    if r[b + 0x34] == 100 and 0 < mx < 1000 and 0 <= hp <= mx:
                        mem.write_long(RAM0 + b + 0x4C, mx); mem.write_long(RAM0 + b + 0x6C, 0); mem.write_byte(RAM0 + b + 0x2C, 10)
            d.press("A", 4, 20)
        return False

    def copia(self, zona=None):
        """Quem da para alcancar do lado da copia."""
        for z, c, o in self.reais(lambda o: True, zona):
            dentro = lambda t: self.w.header(*t) == z
            perto = [(c.x + a, c.z + b) for a, b in DIRS if dentro((c.x + a, c.z + b)) and (c.x + a, c.z + b) in self.t.terra
                     and self.w.perm(c.x + a, c.z + b) & 0x8000 == 0]
            if not perto:
                continue
            nome, u = f"copia_{z}_{o.zona}_{o.id}", perto[0]
            lado = DIRS[(c.x - u[0], c.z - u[1])]
            self.ir(z, *u, lado=FACE[lado]); self.d.wait(30)
            v = self.acha(c.chave)
            if len(v) != 1 or not v[0].copia:
                self.linha(nome, False, f"sem a copia: {v}"); continue
            self.d.press(lado, 2, 20)
            if o.script < 2000:
                a = self.le(nome)
                self.ir(o.zona, *next(iter(self.livres_perto(o)))); self.comeca()
                erro = self.chega(c.chave); b = self.le(nome + "_direto") if not erro else []
                self.linha(nome, a and a == b, f"de {u}: {len(a)} paginas, na zona dela {len(b)}; {erro or ''}")
            elif o.tipo:
                self.d.press("A", 4, 30); venceu = self.luta(o.script)
                v = [x for x in self.vivos() if (x.x, x.z) == (c.x, c.z)]
                self.d.press(lado, 2, 20); self.d.press("A", 4, 30)
                de_novo = self.luta(o.script) if not self.d.top_is_field() else None
                self.linha(nome, venceu == [o.script] and de_novo is None and len(v) == 1, f"luta {venceu}, repete {de_novo}, {len(v)} no lugar")
                advance(self.d, 6)
                self.vai_e_vem(nome, z, c, [c.chave])
            else:
                antes = self.fl(o.flag); p = self.le(nome); advance(self.d, 3)
                some = [x for x in self.vivos() if (x.x, x.z) == (c.x, c.z)]
                self.linha(nome, not antes and self.fl(o.flag) and p and not some, f"item: flag {antes} -> {self.fl(o.flag)}, no chao {some}")
                self.vai_e_vem(nome, z, c, [])

    def livres_perto(self, o):
        return [(o.x + a, o.z + b) for k in (1, 2, 3) for a, b in ((0, k), (k, 0), (-k, 0), (0, -k))
                if self.t.livre((o.x + a, o.z + b), True) and self.w.header(o.x + a, o.z + b) == o.zona]

    def vai_e_vem(self, nome, z, c, espera):
        """Do lugar em que esta (na zona z ou na do original), cruza ate o outro lado e volta; so `espera` pode existir."""
        r = self.passagem(z, c)
        if self.w.header(*self.tile()) != z:
            r = r[::-1]
        prev = self.t.busca(self.tile(), alcance=80, dentro=lambda t: self.w.header(*t) == self.w.header(*self.tile()))
        if r[0] not in prev:
            self.linha(nome + "_volta", False, f"sem caminho de {self.tile()} a {r[0]}"); return
        res = []
        self.comeca()
        erro = self.anda(self.t.volta(prev, r[0]))
        for cam in (r, r[::-1], r):
            erro = erro or self.anda(cam)
            res.append(len(self.acha(c.chave)))
        s = self.surgiu()
        self.linha(nome + "_volta", not erro and res == [len(espera)] * 3 and not self.erros and not s,
                   f"cruza x3: {res} no campo" + "".join(f"; {x}" for x in ([erro] if erro else []) + s[:2] + self.erros[:2]))

    # --- 4. treinadores -----------------------------------------------------------------------------------------------
    def treinador(self, zona=None):
        feitos = set()
        for z, c, o in self.reais(lambda o: o.tipo, zona):
            if o.chave in feitos and not zona:
                continue
            nome, r = f"treinador_{z}_{o.zona}_{o.id}", self.passagem(z, c)
            if not r:
                self.linha(nome, True, "sem passagem a pe com ele a vista (fica com o calculo)"); continue
            feitos.add(o.chave)
            dx, dz = {v: k for k, v in DIRS.items()}[OLHA[o.mov]]
            vista = [(o.x + dx * k, o.z + dz * k) for k in range(1, o.param[0] + 1)]
            self.ir(z, *r[0], cod=INSIGNIA); self.comeca()
            erro = self.anda(r)
            guarda = set(self.t.evita)                         # entra de proposito na vista dele
            self.t.evita -= set(vista) | GUARDA
            prev = self.t.busca(self.tile(), alcance=120)
            self.t.evita = guarda
            alvo = next((u for u in vista if u in prev), None)
            if erro or not alvo or not self.d.top_is_field():
                self.linha(nome, False, f"{erro or 'nao se chega a vista dele ' + str(vista)}"); continue
            cam = self.t.volta(prev, alvo)
            self.anda_ate_luta(cam)
            venceu = self.luta(o.script)
            t = self.tile()
            self.foto(nome)
            volta = cam[::-1]
            volta = volta[volta.index(t):] if t in volta else None
            erro = "fora do caminho depois da luta" if not volta else self.anda(volta)
            self.comeca()
            erro = erro or self.anda(r[::-1]) or self.anda(r)
            s = self.surgiu()
            erro = erro or self.anda(cam)                      # outra vez na vista dele: nao luta de novo
            self.d.wait(60)
            self.linha(nome, venceu == [o.script] and not erro and self.d.top_is_field() and not s and not self.erros,
                       f"visto em {alvo}, venceu {venceu}, de novo na vista: em campo {self.d.top_is_field()}"
                       + "".join(f"; {x}" for x in ([erro] if erro else []) + s[:2] + self.erros[:2]))

    def anda_ate_luta(self, cam):
        for alvo in cam[1:]:
            t = self.tile()
            for _ in range(4):
                if self.tile() == alvo or self.d.box_visible() or not self.d.top_is_field():
                    break
                t = self.tile(); dv = (alvo[0] - t[0], alvo[1] - t[1])
                if dv not in DIRS:
                    return
                self.d.press(DIRS[dv], 16, 8)
            else:
                return                                         # parado: o treinador viu

    # --- 5 e 6. itens e flags -----------------------------------------------------------------------------------------
    def item(self, zona=None):
        for z, c, o in self.reais(lambda o: o.script >= 7000, zona):
            nome, r = f"item_{z}_{o.zona}_{o.id}", self.passagem(z, c)
            if not r:
                self.linha(nome, True, "sem passagem a pe com ele a vista (fica com o calculo)"); continue
            self.ir(z, *r[0]); self.comeca()
            erro = self.anda(r) or self.chega(c.chave)
            if erro and erro.startswith("nao se chega"):
                self.linha(nome, True, erro); continue
            antes, p = self.fl(o.flag), self.le(nome) if not erro else []
            advance(self.d, 3)
            self.linha(nome, not erro and p and not antes and self.fl(o.flag) and not self.acha(c.chave),
                       f"flag {antes} -> {self.fl(o.flag)}" + (f"; {erro}" if erro else ""))
            if not erro:
                self.vai_e_vem(nome, z, c, [])

    def flag(self, zona=None):
        for z, c, o in self.reais(lambda o: o.flag, zona):
            nome, r = f"flag_{z}_{o.zona}_{o.id}", self.passagem(z, c)
            if not r:
                self.linha(nome, True, "sem passagem a pe com ele a vista (fica com o calculo)"); continue
            res = []
            for de, cam in ((z, r), (o.zona, r[::-1])):
                self.ir(de, *cam[0], cod=struct.pack("<2H", 30, o.flag))
                res.append(len(self.acha(c.chave)))
                for x in (cam, cam[::-1]):
                    self.comeca(); erro = self.anda(x); res.append(erro or len(self.acha(c.chave)))
            self.linha(nome, res == [0] * 6 and self.fl(o.flag), f"com a flag {o.flag} ligada, nos dois sentidos: {res} no campo")

    # --- 7. SAVE e CONTINUE -------------------------------------------------------------------------------------------
    def salva(self, zona=None):
        from qa_save import DSV_DIR
        from qa_mar import COD                                # as flags que poem o botao SAVE no menu
        os.makedirs(DSV_DIR, exist_ok=True)
        for z, chave in ((33, (67, 0)), (28, (17, 2)), (77, (34, 10))):      # o velho, um treinador, um item
            c = next((o for a, o in self.copias if a == z and o.chave == chave), None)
            if not c:
                self.linha(f"salva_{z}_{chave[0]}_{chave[1]}", False, "sem a copia (trocar o exemplo)"); continue
            r = self.passagem(z, c)
            for tag, de, cam in (("copia", z, r), ("original", c.zona, r[::-1])):
                nome = f"salva_{tag}_{z}_{chave[0]}_{chave[1]}"
                self.ir(de, *cam[0], cod=COD); self.comeca()
                self.anda(cam); self.anda(cam[::-1])                  # os papeis ja trocaram duas vezes antes do SAVE
                t, antes = self.tile(), sorted(tuple(o)[1:-1] for o in self.vivos())
                d = self.d
                d.touch(*SALVAR, 8, 120)
                for _ in range(6):
                    d.press("A", 4, 150)
                d.wait(750); self.foto(nome + "_salvou")
                p = subprocess.run([sys.executable, os.path.abspath(__file__), "--continue", self.rom, self.estado, self.pasta, nome,
                                    repr((t, antes, cam, chave))], capture_output=True, text=True)
                l = [x for x in p.stdout.splitlines() if x.startswith(nome)]
                print("\n".join(l) if l else p.stdout[-300:] + p.stderr[-900:], flush=True)
                self.ok &= len(l) == 2 and not any("FALHOU" in x for x in l)


def continua(rom, estado, pasta, nome, dados):
    from ds_driver import DS
    import ast
    t0, antes, cam, chave = ast.literal_eval(dados)
    s = Teste.__new__(Teste)
    s.d = d = DS(rom); s.rom, s.pasta, s.ok, s.fl = rom, pasta, True, Flags(d)
    s.v = Visita.__new__(Visita); s.v.d = d
    s.t, s.w = Caminhos(rom), D.Mundo(rom)
    s.pas = D.passagens(s.w, L.CELLS); s.copias = []; s.repetidos = s.ids_repetidos()
    s.repele()
    for i in range(200):
        d.wait(60); d.press("START" if i % 2 else "A", 4, 30)
        if i > 10 and d.top_is_field():
            break
    d.wait(200); advance(d, 3)
    for k in ("LEFT", "RIGHT"):                                # o gancho do avatar so dispara quando o jogador anda
        if not d.where():
            d.press(k, 2, 30)
    s.foto(nome + "_continue")
    if not d.where():
        s.linha(nome, False, "nao entrou no jogo"); return
    agora = sorted(tuple(o)[1:-1] for o in s.vivos())
    dele = lambda l: [o for o in l if (o[0], o[1]) == chave]
    s.linha(nome, s.tile() == t0 and [o[:3] for o in agora] == [o[:3] for o in antes] and dele(agora) == dele(antes),
            f"salvou em {t0} com {len(antes)} objetos; CONTINUE em {s.tile()} com {len(agora)}")
    s.comeca()
    erro = s.anda(cam) or s.anda(cam[::-1]) or s.anda(cam)
    x = s.surgiu()
    s.linha(nome + "_cruza", not erro and not x and not s.erros and len(s.acha(chave)) == 1,
            "x3" + "".join(f"; {y}" for y in ([erro] if erro else []) + x[:2] + s.erros[:2]))


def main(argv):
    if argv[0] == "--continue":
        continua(*argv[1:]); return 0
    rom, estado, pasta = argv[:3]
    resto, zona = argv[3:], None
    so = resto.index("--so") if "--so" in resto else None      # --so 54_38_2: so os casos desse par e objeto
    if so is not None:
        z, dele, n = map(int, resto[so + 1].split("_")); del resto[so:so + 2]
    if "--zona" in resto:
        i = resto.index("--zona"); zona = int(resto[i + 1]); del resto[i:i + 2]
    os.makedirs(pasta, exist_ok=True)
    s = Teste(rom, estado, pasta)
    if so is not None:
        s.copias = [(a, o) for a, o in s.copias if (a, o.chave) == (z, (dele, n))]
    for caso in resto or ["cruza", "fala", "copia", "treinador", "item", "flag", "salva"]:
        getattr(s, caso)(zona)
    print("RESULTADO pessoas nas divisas (jogo):", "ok" if s.ok else "FALHOU")
    return 0 if s.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
