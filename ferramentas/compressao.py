"""Compressão das imagens do Aleste Gaiden: 80h+n repete um byte, n copia n bytes, 0 termina."""


def desc(d, p):
    o = bytearray()
    while d[p]:
        c = d[p]
        p += 1
        if c & 128:
            o += bytes([d[p]]) * (c & 127)
            p += 1
        else:
            o += d[p:p + c]
            p += c
    return bytes(o), p + 1


def comp(b, tamanho=None):
    """Com tamanho, o resultado sai com esse número exato de bytes."""
    t, i, lit = [], 0, bytearray()

    def solta():
        for k in range(0, len(lit), 127):
            t.append((0, bytes(lit[k:k + 127])))
        lit.clear()
    while i < len(b):
        j = i
        while j < len(b) and b[j] == b[i] and j - i < 127:
            j += 1
        if j - i >= 3 or (j - i == 2 and not lit):
            solta()
            t.append((j - i, b[i:i + 1]))
        else:
            lit += b[i:j]
        i = j
    solta()
    total = sum(1 + len(x) for _, x in t) + 1
    if tamanho is not None:
        falta = tamanho - total
        assert falta >= 0, "não cabe: %d > %d" % (total, tamanho)
        r = []
        for n, x in t:
            if n == 0:                                # dividir uma cópia custa 1 byte
                while falta and len(x) > 1:
                    r.append((0, x[:1]))
                    x = x[1:]
                    falta -= 1
            else:                                     # dividir uma repetição custa 2
                while falta >= 2 and n > 1:
                    r.append((1, x))
                    n -= 1
                    falta -= 2
            r.append((n, x))
        assert falta == 0
        t = r
    return b"".join(bytes([128 | n if n else len(x)]) + x for n, x in t) + b"\0"
