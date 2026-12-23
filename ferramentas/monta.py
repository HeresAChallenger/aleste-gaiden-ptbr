#!/usr/bin/env python3
"""Monta o Aleste Gaiden em português: monta.py ORIGINAL.dsk SAIDA.dsk"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import textos as T                                    # noqa: E402
from compressao import comp, desc                     # noqa: E402
from fonte_6x13 import LETRAS                         # noqa: E402

LETRAS["/"] = bytes([0, 0, 8, 8, 16, 16, 32, 64, 64, 128, 128, 0, 0])
SHA1 = "d8150e889b32275e7dd2b0e42d2a2769c6e57053"
JOGO, FINAL = 32, 704                                 # setores dos programas que rodam em 4000h


def w16(v):
    return v.to_bytes(2, "little")


class Prog:
    def __init__(self, d, setor):
        self.d, self.i = d, setor * 512 - 0x4000

    def le(self, a, n):
        return bytes(self.d[self.i + a:self.i + a + n])

    def poe(self, a, b, antes=None):
        if antes is not None:
            assert self.le(a, len(antes)) == antes, "%04X: %s" % (a, self.le(a, len(antes)).hex())
        assert 0x4000 <= a and a + len(b) <= 0x8000
        self.d[self.i + a:self.i + a + len(b)] = b


class Zonas:
    """Áreas livres (início, fim) onde cabem os blocos novos."""

    def __init__(self, prog, zonas):
        self.p, self.z = prog, [list(z) for z in zonas]

    def guarda(self, b):
        for z in self.z:
            if z[1] - z[0] >= len(b):
                a = z[0]
                self.p.poe(a, b)
                z[0] += len(b)
                return a
        raise SystemExit("sem espaço para %d bytes: %s" % (len(b), self.z))


# ------------------------------------------------------------- imagens de 4 bits por ponto
def ponto(o, x, y, c):
    i = y * 128 + x // 2
    o[i] = o[i] & 0xF0 | c if x & 1 else o[i] & 0x0F | c << 4


def le_ponto(o, x, y):
    return o[y * 128 + x // 2] >> (0 if x & 1 else 4) & 15


def troca_bloco(d, setor, pos, img, mesmo_tamanho):
    """Regrava um bloco comprimido no mesmo lugar, sem mexer nos seguintes."""
    a = setor * 512 + pos
    velho, fim = desc(d, a)
    assert len(velho) == len(img)
    n = fim - a
    c = comp(bytes(img), n if mesmo_tamanho else None)
    assert len(c) <= n, "bloco %d+%X: %d > %d" % (setor, pos, len(c), n)
    assert desc(c, 0)[0] == bytes(img)
    d[a:a + n] = c.ljust(n, b"\0")


def troca_fonte(d, img):
    """A fonte do painel ocupa sozinha os setores 288 a 290: pode crescer até 1536 bytes."""
    a = 288 * 512
    fim = desc(d, a)[1]
    c = comp(bytes(img))
    assert not any(d[fim:a + 1536]) and len(c) <= 1536
    d[a:a + 1536] = c.ljust(1536, b"\0")


# ------------------------------------------------------------- letras do texto
def largura(c):
    if c == " ":
        return 4, 0
    u = 0
    for b in LETRAS[c]:
        u |= b
    esq = next(i for i in range(8) if u >> (7 - i) & 1)
    dir_ = next(i for i in range(7, -1, -1) if u >> (7 - i) & 1)
    w = dir_ - esq + 2
    return w + w % 2, esq


def mede(l):
    return sum(16 if c == ">" else largura(c)[0] for c in l)


def folha(img, usadas):
    """32 letras de 8x16 por linha."""
    for i in range(len(img)):
        img[i] = 0
    assert len(usadas) <= len(img) // 2048 * 32
    for n, c in enumerate(usadas):
        esq = largura(c)[1]
        for y, b in enumerate(LETRAS[c]):
            for x in range(8 - esq):
                if b << esq >> (7 - x) & 1:
                    ponto(img, n % 32 * 8 + x, n // 32 * 16 + y + 1, 15)


def textos(d, prog, zon, rot, tab, frases, primeiro, cmd, jp, x_max):
    usadas = sorted(set("".join(frases)) - set("|>"))
    # rotina de letra: código -> x = código*8, y = linha*16, 8 pontos de largura
    prog.poe(rot, bytes.fromhex("070707e6f8fd77007" "9e6e00f211bd586"),
             bytes.fromhex("07070707e6f0fd77007" "9e6f0211bd586"))
    larg = zon.guarda(bytes(largura(c)[0] for c in usadas))
    sub = zon.guarda(b"\x21" + w16(larg) + bytes.fromhex("060009" "86" "dd7707" "c9"))
    prog.poe(rot + 0x1F, b"\xCD" + w16(sub) + b"\0\0", bytes.fromhex("c610dd7707"))
    prog.poe(rot + 0x2A, bytes.fromhex("fd360808"), bytes.fromhex("fd360810"))
    x0, vel = prog.le(cmd + 3, 3)[0], prog.le(cmd + 5, 1)[0]
    pior = 0
    for k, f in enumerate(frases):
        for l in f.split("|"):
            assert x0 + mede(l) <= x_max, (x0 + mede(l), l)
        assert len(f.split("|")) <= 4
        b = bytes({"|": 0xFE, ">": 0xFD}.get(c) or usadas.index(c) for c in f) + b"\xFF"
        prog.poe(tab + 2 * (primeiro + k), w16(zon.guarda(b)))
        pior = max(pior, sum(c not in "|>" for c in f) / jp[k])
    nv = max(2, round(vel / pior))
    prog.poe(cmd + 5, bytes([nv]))
    print("letras: %d  velocidade: %d -> %d  livre: %s" % (len(usadas), vel, nv, zon.z))
    return usadas


# ------------------------------------------------------------- letras de 8x8 do próprio jogo
class Caixa8:
    def __init__(self, creditos, fonte):
        def pega(o, x, y, v):
            return [[le_ponto(o, x + i, y + j) == v for i in range(8)] for j in range(8)]
        self.g = {}
        for i in range(26):                           # alfabeto do painel (cor 7)
            c = 0x61 + i
            self.g[chr(65 + i)] = pega(fonte, c % 32 * 8, c // 32 * 8, 7)
        for y, s in ((0, "SOUND"), (8, "GAME DESIGN"), (16, "PROGRAM"), (24, "CHARACTER DESIGN")):
            for i, c in enumerate(s):
                if c != " ":
                    self.g[c] = pega(creditos, i * 8, y, 15)
        a5 = "..###... .##.##.. ##...##. #######. ##...##."
        novas = {"Ã": ".##..#.. #..##... ........ " + a5, "Á": "....##.. ...##... ........ " + a5,
                 "Ç": "..####.. .##..##. ##...... ##...... .##..##. ..####.. ...##... ..##...."}
        for c, t in novas.items():
            self.g[c] = [[p == "#" for p in l] for l in t.split()]
        self.g[" "] = [[False] * 8] * 8

    def escreve(self, o, x, y, s, cor):
        for i, c in enumerate(s):
            for j in range(8):
                for k in range(8):
                    ponto(o, x + i * 8 + k, y + j, cor if self.g[c][j][k] else 0)


def fim(o):
    """FIM no lugar de END: mesmas cores e contorno, nos mesmos 56x24 pontos."""
    cor = [le_ponto(o, 134, y) for y in range(17, 36)]
    for y in range(16, 40):
        for x in range(128, 184):
            ponto(o, x, y, 0)
    m = set()

    def ret(x, y, w, h):
        m.update((i, j) for i in range(x, x + w) for j in range(y, y + h))
    ret(4, 0, 4, 19); ret(2, 0, 13, 4); ret(4, 8, 10, 3)                       # noqa: E702  F
    ret(20, 0, 4, 19); ret(18, 0, 8, 3); ret(18, 16, 8, 3)                     # noqa: E702  I
    ret(30, 0, 4, 19); ret(44, 0, 4, 19)                                       # noqa: E702  M
    for k in range(6):
        ret(33 + k, 1 + k, 2, 5)
        ret(43 - k, 1 + k, 2, 5)
    for x, y in m:
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if (x + i, y + j) not in m:
                    ponto(o, 130 + x + i, 17 + y + j, 6)
    for x, y in m:
        ponto(o, 130 + x, 17 + y, cor[y])


def epilogo(img):
    """EPÍLOGO em letras de 6x13 engrossadas, no lugar de エピローグ (80x16)."""
    for y in range(16):
        for x in range(80):
            ponto(img, x, y, 0)
    x = 12
    for c in "EPÍLOGO":
        if c == "Í":                                  # I inteiro com o acento acima
            for i in range(2):
                ponto(img, x + 2 + i, 0, 15)
                ponto(img, x + 1 + i, 1, 15)
            c = "I"
        w, esq = largura(c)
        for y, b in enumerate(LETRAS[c]):
            for i in range(8):
                if b << esq >> (7 - i) & 1:
                    ponto(img, x + i, y + 1, 15)
                    ponto(img, x + i + 1, y + 1, 15)
        x += w + 2
    assert x <= 80


def creditos(d, p, cx):
    img = bytearray(desc(d, 672 * 512)[0])
    alto = {"SOUND": (0, 0, 0), "GAME DESIGN": (1, 0, 8), "PROGRAM": (2, 0, 16), "CHARACTER DESIGN": (3, 0, 24),
            "GRAPHIC": (4, 0, 32), "SOUND DIRECTOR": (5, 0, 40), "SPECIAL THANKS": (7, 0, 56),
            "PRODUCE": (6, 0, 48), "SOUND PROGRAM": (42, 128, 40)}
    # A tabela guarda x, y, largura e altura; a ordem dos itens vem dela mesma.
    achado = {}
    for i in range(52):
        achado.setdefault(p.le(0x5624 + 4 * i, 2), i)
    lista = p.le(0x557A, 0x5624 - 0x557A)
    linhas = {}
    i = 0
    while lista[i] != 0xFF:
        if lista[i] == 0xFE:
            i += 1
        else:
            linhas[lista[i + 1]] = 0x557A + i
            i += 2
    for velho, (_, x, y) in alto.items():
        item = achado[bytes([x, y])]
        novo = T.CREDITOS[velho]
        w = 8 * len(novo)
        for j in range(8):                            # limpa o título antigo
            for k in range(8 * len(velho)):
                ponto(img, x + k, y + j, 0)
        assert w <= 128
        cx.escreve(img, x, y, novo, 15)
        p.poe(0x5624 + 4 * item, bytes([x, y, w, 8]))
        p.poe(linhas[item], bytes([(256 - w) // 2 & ~7]))
    fim(img)
    # títulos e logotipo são lidos em sequência no mesmo bloco de 32 setores
    a = 672 * 512
    _, meio = desc(d, a)
    _, ult = desc(d, meio)
    novo = comp(bytes(img)) + bytes(d[meio:ult])
    assert len(novo) <= 16384 and not any(d[ult:a + len(novo)])
    d[a:a + len(novo)] = novo


def janelas(d, p):
    """Fim de jogo, pausa e teste de som."""
    def troca(a, velho, novo):
        assert len(novo) <= len(velho), novo
        p.poe(a, novo.replace("ã", "{").ljust(len(velho)).encode(), velho.encode())
    z = "\0"
    a = p.le(0x4000, 0x4000).index(b"game  over") + 0x4000 - 2
    troca(a, z * 2 + "game  over" + z * 2, " fim de jogo  ")
    a = p.le(0x4000, 0x4000).index(b" continue ") + 0x4000 - 2
    troca(a + 2, " continue ", "continuar ")
    a = p.le(0x4000, 0x4000).index(b"    yes   ") + 0x4000
    troca(a, "    yes   ", "    sim   ")
    a = p.le(0x4000, 0x4000).index(b"    n o   ") + 0x4000
    troca(a, "    n o   ", "    não   ")
    # pausa: a janela é copiada de 6A80h para D100h, 16 colunas por linha
    troca(0x6A94, "round", "fase")
    p.poe(0x6A94 + 4, b"\0")
    p.poe(0x67E9, bytes.fromhex("3219d1"), bytes.fromhex("321ad1"))      # número da fase
    troca(0x6AB1, "score", "ponto")
    p.poe(0x6AB6, b"s", b"\0")
    p.poe(0x6AD1, b"vidas".ljust(14, b"\0"), b"\0\0\0aleste\0left\0"[:14])
    p.poe(0x67FA, bytes.fromhex("325dd1"), bytes.fromhex("3252d1"))      # vidas: dezena e unidade à direita
    p.poe(0x6803, bytes.fromhex("325cd1"), bytes.fromhex("3251d1"))
    troca(0x7504, " sound test ", "teste de som")
    troca(0x752B, "round select", "escolha fase")
    # letra Ã no código 7Bh
    img = bytearray(desc(d, 288 * 512)[0])
    cx = Caixa8(desc(d, 672 * 512)[0], img)
    cx.escreve(img, 0x7B % 32 * 8, 0x7B // 32 * 8, "Ã", 7)
    troca_fonte(d, img)
    return cx


def main():
    d = bytearray(open(sys.argv[1], "rb").read())
    if hashlib.sha1(d).hexdigest() != SHA1:
        sys.exit("Disco diferente do esperado (SHA1 %s)" % hashlib.sha1(d).hexdigest())
    jogo, final = Prog(d, JOGO), Prog(d, FINAL)
    cx = janelas(d, jogo)

    z = Zonas(jogo, [(0x7A6D, 0x7AEB), (0x7D30, 0x7E00), (0x7BCC, 0x7C00)])
    us = textos(d, jogo, z, 0x6F22, 0x7A61, T.ABERTURA, 0, 0x7591, [14, 10, 10, 11, 20, 12], 250)
    img = bytearray(desc(d, 416 * 512 + 0xF89)[0])
    folha(img, us)
    troca_bloco(d, 416, 0xF89, img, False)

    z = Zonas(final, [(0x5375, 0x54E4), (0x663C, 0x6800)])
    us = textos(d, final, z, 0x448D, 0x5359, T.EPILOGO, 6, 0x4DFC, [39, 8, 14, 15, 37, 37, 11, 15], 250)
    img = bytearray(desc(d, 608 * 512 + 0x2020)[0])
    folha(img, us)
    troca_bloco(d, 608, 0x2020, img, False)
    img = bytearray(desc(d, 576 * 512)[0])
    epilogo(img)
    troca_bloco(d, 576, 0, img, True)
    creditos(d, final, cx)
    assert len(d) == 737280
    open(sys.argv[2], "wb").write(d)


if __name__ == "__main__":
    main()
