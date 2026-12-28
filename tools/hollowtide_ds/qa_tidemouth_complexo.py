#!/usr/bin/env python3
"""Teste dirigido do complexo oceanico da Team Palm (09/12, Tidemouth etapa 2), na ROM de conteudo + provas/visual +
provas/porygon. Uma sessao so, a pe, desde a Nami em Tidemouth (248 = MAP_D35R0103, o 1o andar no Rocket Hideout B2F;
249 = MAP_D35R0104, o nucleo no B3F):

- a Nami em Tidemouth (FLAG_HT_TIDEMOUTH_NAMI_MET) e o caminho ate o porto, contornando o terminal e o marinheiro;
- o gatilho do porto oferece a balsa (sim/nao) e leva ao B2F, ao lado do marinheiro (11,29);
- o marinheiro leva de volta ao porto (abaixo do gatilho) e a balsa leva de novo ao complexo;
- a turbina (painel da maquina de geradores);
- o recruta 1 (pela visao, no corredor de cima) e o recruta 2 (pela visao, no corredor de baixo);
- a escada do B2F ao B3F, o corredor da direita do B3F ate a escada de cima, de volta ao B2F (corredor de cima): o
  reservatorio; o recruta 3 guarda a escada da esquerda; a escada leva ao B3F, na sala da esquerda;
- no escritorio: a Nami e o console antes do Abelf (o Abelf de guarda); o Abelf pela visao; a Nami depois dele; o
  console desliga o sistema, a imagem da montanha, a fala da Nami e o HM03; o console apagado; a Nami de novo (sem
  segundo HM03); o monitor.
Uso: qa_tidemouth_complexo.py ROM ESTADO_DO_QUARTO PASTA
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from qa_visual import Visita
from qa_cap1 import walk
from qa_route3 import batalha
import lunia_mundo as L

TIDEMOUTH, B2F, B3F = 57, 248, 249


class Sessao:
    def __init__(self, v, pasta):
        self.v, self.d, self.pasta, self.ok, self.n = v, v.d, pasta, True, 0

    def onde(self):
        w = self.d.where()
        if w and w[0] == TIDEMOUTH:
            o = L.ORIGENS["Tidemouth"]
            return (w[0], w[1] - o[0], w[2] - o[1])
        return w

    def fala(self, limite=80):
        """Le a caixa ate o fim (A em cada pagina); devolve se houve caixa."""
        d, houve = self.d, False
        for _ in range(limite):
            if not d.box_visible():
                d.wait(30)
                if not d.box_visible():
                    break
            houve = True
            d.press("A", 4, 30)
        return houve

    def foto(self, nome):
        self.n += 1
        self.v.foto(f"{self.pasta}/{self.n:02d}_{nome}.png")

    def confere(self, nome, ok, extra=""):
        self.ok &= bool(ok)
        print(f"{nome:28} {self.onde()} {extra} {'ok' if ok else 'FALHOU'}")

    def andar(self, teclas):
        for k in teclas:
            walk(self.d, [k])
        self.d.wait(30)
        return self.onde()

    def ler(self, lado, nome, sim=None):
        """Vira para o lado, A, foto da primeira caixa; sim=True/False responde o sim/nao (A escolhe YES, que e o padrao;
        B passa as paginas e escolhe NO). None: so le."""
        d = self.d
        d.press(lado, 4, 20); d.press("A", 4, 60); d.wait(90)
        caixa = d.box_visible()
        self.foto(nome)
        if sim is False:
            for _ in range(12):
                if not d.box_visible():
                    break
                d.press("B", 4, 40)
        self.fala(120)
        return caixa

    def ate_batalha(self, tecla, maximo=20):
        """Anda numa direcao ate um treinador ver o jogador (caixa de texto); luta."""
        d = self.d
        for _ in range(maximo):
            walk(d, [tecla])
            for _ in range(6):
                if d.box_visible() or not d.top_is_field():
                    return batalha(d, 1500)
                d.wait(10)
        return False


def main(rom, estado, pasta):
    os.makedirs(pasta, exist_ok=True)
    v = Visita(rom, estado, pasta)
    s = Sessao(v, pasta)
    d = s.d
    # Nami em Tidemouth
    v.ir(*L.gba("Tidemouth", 31, 19), espera=40)
    s.confere("nami_tidemouth", s.ler("UP", "nami_tidemouth"))
    # ate o porto: contorna o terminal pela direita e o marinheiro pela praia. Pela coluna 38: as quinas do terminal
    # cobrem a 37 nas linhas 30 e 36, bloqueadas desde 24/12 (colisao no contorno do predio); a rota de 09/12 descia pela 37
    w = s.andar(["RIGHT", "RIGHT"] + ["DOWN"] * 8 + ["RIGHT"] * 5 + ["DOWN"] * 12 + ["LEFT"] * 5 + ["UP"])
    s.confere("frente_do_porto", w == (TIDEMOUTH, 33, 38))
    walk(d, ["UP"])
    for _ in range(20):
        if d.box_visible():
            break
        d.wait(10)
    s.foto("balsa_pergunta")
    caixa = d.box_visible()
    s.fala(); d.wait(400)
    s.foto("chegada_b2f")
    s.confere("balsa_ao_complexo", caixa and s.onde() == (B2F, 11, 29))
    # o marinheiro leva de volta, e a balsa de novo ao complexo
    s.ler("LEFT", "marinheiro", sim=True)
    d.wait(400)
    s.foto("volta_ao_porto")
    s.confere("marinheiro_volta_ao_porto", s.onde() == (TIDEMOUTH, 33, 38))
    walk(d, ["UP"])
    for _ in range(20):
        if d.box_visible():
            break
        d.wait(10)
    s.fala(); d.wait(400)
    s.confere("balsa_de_novo", s.onde() == (B2F, 11, 29))
    # recruta 1: pelo corredor de cima (linha 25), visao para a esquerda
    s.andar(["UP"] * 4)
    s.confere("recruta_1", s.ate_batalha("RIGHT", 30))
    s.foto("depois_recruta_1")
    # a turbina: o painel da maquina, pela passagem do meio (30-31, 20-23)
    w = s.onde()
    s.andar(["LEFT"] * (w[1] - 30) + ["UP"] * (w[2] - 17))
    s.confere("turbina", s.ler("UP", "turbina"))
    # recruta 2: corredor de baixo (linha 29), visao para baixo na coluna 48
    s.andar(["DOWN"] * 12)
    s.confere("recruta_2", s.ate_batalha("RIGHT", 25))
    s.foto("depois_recruta_2")
    # escada do B2F ao B3F (51,29): o recruta 2 desceu ate a linha 29, entao pela linha 30
    w = s.onde()
    s.andar(["RIGHT"] * (50 - w[1]) + ["UP"] * (w[2] - 29) + ["RIGHT", "RIGHT"])   # sobe no degrau e entra
    d.wait(200)
    s.confere("escada_b2f_b3f", s.onde()[0] == B3F)
    # B3F: corredor da direita ate a escada de cima (51,4), de volta ao B2F
    w = s.onde()
    s.andar(["LEFT"] + ["UP"] * (w[2] - 4) + ["RIGHT", "RIGHT"])
    d.wait(200)
    s.confere("escada_b3f_b2f_cima", s.onde()[0] == B2F)
    # B2F, corredor de cima: o reservatorio (placa 24,2) e o recruta 3 (13,3, visao para baixo)
    w = s.onde()
    s.andar(["LEFT"] * (w[1] - 24) + ["UP"] * (w[2] - 3))
    s.confere("reservatorio", s.ler("UP", "reservatorio"))
    s.andar(["DOWN"])
    s.confere("recruta_3", s.ate_batalha("LEFT"))
    s.foto("depois_recruta_3")
    w = s.onde()
    s.andar(["LEFT"] * (w[1] - 10 + 1))
    d.wait(200)
    s.confere("escada_para_o_nucleo", s.onde()[0] == B3F)
    s.foto("chegada_b3f")
    # B3F: da sala da esquerda ao escritorio (corredor 23-24, linhas 13-16)
    w = s.onde()
    s.andar(["RIGHT"] * (13 - w[1]) + ["DOWN"] * (17 - w[2]) + ["RIGHT"] * 10 + ["UP"] * 10)
    s.foto("escritorio")
    s.confere("no_escritorio", s.onde() == (B3F, 23, 7))
    s.confere("nami_antes", s.ler("RIGHT", "nami_antes"))
    s.andar(["LEFT"])
    s.confere("console_de_guarda", s.onde() == (B3F, 22, 7) and s.ler("UP", "console_de_guarda"))
    # o Abelf pela visao (coluna 21). O Tyranitar da prova so tem o Crunch (15 PP) e chega aqui quase sem PP depois dos
    # tres recrutas (e perdia: desmaio, Centro Pokemon). O escritorio nao depende de nada do caminho (o console e a Nami
    # so olham o Abelf vencido e FLAG_HT_TIDEMOUTH_COMPLEX_DONE), entao o QA volta ao PC (Tyranitar descansado) e vai
    # direto para (23,8), embaixo de onde estava
    v.ir(23, 8, espera=40, mapa=B3F)
    s.confere("abelf", s.ate_batalha("LEFT", 3) and s.onde()[0] == B3F)
    s.foto("depois_abelf")
    w = s.onde()
    s.andar(["RIGHT"] * (23 - w[1]) + ["UP"] * (w[2] - 7))
    s.confere("nami_depois_do_abelf", s.ler("RIGHT", "nami_depois_do_abelf") and s.onde()[0] == B3F)
    s.andar(["LEFT"])
    s.confere("console_desliga", s.ler("UP", "console", sim=True) and s.onde() == (B3F, 22, 7))
    s.foto("depois_console")
    s.confere("console_apagado", s.ler("UP", "console_apagado") and s.onde() == (B3F, 22, 7))
    s.andar(["RIGHT"])
    s.confere("nami_depois", s.ler("RIGHT", "nami_depois") and s.onde()[0] == B3F)
    s.andar(["UP", "UP", "UP"])
    s.confere("monitor", s.ler("UP", "monitor") and s.onde()[0] == B3F)
    print("RESULTADO complexo de Tidemouth:", "ok" if s.ok else "FALHOU")
    return s.ok


if __name__ == "__main__":
    if not os.environ.get("FAKETIME"):
        os.execvp("faketime", ["faketime", "-f", "@2026-11-25 13:00:00", sys.executable] + sys.argv)
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
