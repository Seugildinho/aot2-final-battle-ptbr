"""Telas do jogo (kscl/kslt): localiza as texturas com letreiros por idioma."""
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import aot2
def nomes(d):
    n = struct.unpack_from('<I', d, 4)[0]; o = struct.unpack_from('<%dI' % n, d, 8); b = 8 + 4 * n
    return [d[b + x:d.index(b'\0', b + x)].decode('latin1') for x in o]
def telas(a):
    """entradas agrupadas: cada tela comeca em LCSK"""
    t, r = [], None
    for i, (o, c, u) in enumerate(a.entries):
        if not c: continue
        d = a.read(i) if c < 3_000_000 and u < 40_000_000 else b'    '
        m = d[:4]
        if m == b'LCSK': r = dict(ini=i, nome=None, tex=[], nom=[]); t.append(r); continue
        if r is None or i - r['ini'] > 40: continue
        if m == b'TLSK': r['tex'].append((i - r['ini'], struct.unpack_from('<I', d, 8)[0], len(d)))
        elif m == b'\0\0\0\0' and len(d) > 12:
            try: L = nomes(d)
            except Exception: continue
            r['nom'].append((i - r['ini'], L))
            if r['nome'] is None and L: r['nome'] = L[0]
    return t

import numpy as np, imagem as im
class Kslt:
    """recortes com nome sobre paginas de textura"""
    def __init__(s, d):
        s.d = d; n, _, R, N, s.npag = struct.unpack_from('<5I', d, 8); s.n = n; e = 64 + R + 20 * n; s.nomes = [x.decode('latin1') for x in d[e:e + N].split(b'\0')[:n]]
        s.off = [struct.unpack_from('<I', d, 64 + R + 20 * i)[0] for i in range(n)]; s.pag = {}; s.rec = []
        for o in sorted(set(s.off)):
            f, w, h = struct.unpack_from('<IHH', d, o); s.pag[o] = (f, w, h, struct.unpack_from('<I', d, o + 28)[0], o + 72)
        for i in range(n):
            u0, v0, u1, v1, _, _, u2, v2 = struct.unpack_from('<8f', d, 64 + 56 * i + 8 - 8 + 0) if 0 else struct.unpack_from('<8f', d, 64 + 56 * i + 4)
            f, w, h, _, _ = s.pag[s.off[i]]; s.rec.append((s.off[i], u0, v0, u1, v1, u2, v2, w, h))
    def imagem(s, o):
        f, w, h, z, p = s.pag[o]; b = s.d[p:p + z]
        if f == 0: return np.frombuffer(b, np.uint8, w * h * 4).reshape(h, w, 4).copy()
        if f == 3 or z >= w * h > z // 4: return im.decode(b[:w * h], w, h)
        return None
