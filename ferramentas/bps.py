#!/usr/bin/env python3
"""Gera um patch BPS (só SourceRead e TargetRead). Uso: bps.py ORIGINAL NOVO SAIDA.bps"""
import sys
import zlib


def num(n):
    r = bytearray()
    while True:
        x, n = n & 0x7F, n >> 7
        if not n:
            return bytes(r + bytes([x | 0x80]))
        r.append(x)
        n -= 1


def crc(b):
    return zlib.crc32(b).to_bytes(4, "little")


def bps(a, b):
    out = bytearray(b"BPS1" + num(len(a)) + num(len(b)) + num(0))
    igual = lambda i: i < len(a) and a[i] == b[i]
    i = 0
    while i < len(b):
        j = i
        while j < len(b) and igual(j):
            j += 1
        if j - i >= 4 or j == len(b):
            out += num((j - i - 1) << 2)
            i = j
            continue
        while j < len(b) and not (j + 4 <= len(b) and all(igual(k) for k in range(j, j + 4))):
            j += 1
        out += num((j - i - 1) << 2 | 1) + b[i:j]
        i = j
    out += crc(a) + crc(b)
    return bytes(out + crc(out))


def aplica(a, p):
    pos = 4

    def le():
        nonlocal pos
        n, s = 0, 1
        while True:
            x = p[pos]
            pos += 1
            n += (x & 0x7F) * s
            if x & 0x80:
                return n
            s <<= 7
            n += s

    if p[:4] != b"BPS1" or crc(p[:-4]) != p[-4:]:
        raise ValueError("patch estragado")
    if le() != len(a) or crc(a) != p[-12:-8]:
        raise ValueError("ROM de origem errada")
    tam, meta = le(), le()
    pos += meta
    r = bytearray()
    while pos < len(p) - 12:
        c = le()
        n = (c >> 2) + 1
        if c & 3 == 0:
            r += a[len(r):len(r) + n]
        elif c & 3 == 1:
            r += p[pos:pos + n]
            pos += n
        else:
            raise ValueError("comando não usado")
    if len(r) != tam or crc(r) != p[-8:-4]:
        raise ValueError("resultado errado")
    return bytes(r)


if __name__ == "__main__":
    a, b = (open(x, "rb").read() for x in sys.argv[1:3])
    p = bps(a, b)
    assert aplica(a, p) == b
    open(sys.argv[3], "wb").write(p)
    print("patch de", len(p), "bytes, conferido")
