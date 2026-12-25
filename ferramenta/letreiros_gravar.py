"""Grava os letreiros nas texturas: python letreiros_gravar.py <LINKDATA original> <unicos.pkl> <novos.pkl> <imagens/telas>"""
import sys, os, pickle, collections
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import aot2, telas, imagem as im
COD = {'LINKDATA_A.BIN': 'A', 'LINKDATA_C.BIN': 'C', 'PATCH/LINKDATA_PATCH_000.BIN': 'P'}
def grava(t):
    org, sai, n, e, L = t; d = bytearray(aot2.Archive(org + '/' + n).read(e)); k = telas.Kslt(bytes(d)) if d[:4] == b'TLSK' else None; por = collections.defaultdict(list)
    for o, r, a in L: por[o].append((r, a))
    for o, V in por.items():
        if k: f, w, h, z, p = k.pag[o]; I = k.imagem(o)
        else: f = 3; _, w, h, p = im.info(d); I = im.decode(bytes(d[p:p + w * h]), w, h)
        toc = np.zeros((h // 4, w // 4), bool)
        for (x0, y0, x1, y1), a in V: I[y0:y1, x0:x1] = a; toc[y0 // 4:-(-y1 // 4), x0 // 4:-(-x1 // 4)] = True
        if f == 0: d[p:p + w * h * 4] = I.tobytes(); continue
        # so recomprime os blocos tocados
        by, bx = np.where(toc); B = I.reshape(h // 4, 4, w // 4, 4, 4).transpose(0, 2, 1, 3, 4)[by, bx]; E = np.frombuffer(im.encode(B.reshape(-1, 4, 4)), np.uint8).reshape(-1, 16)
        q = np.frombuffer(bytes(d[p:p + w * h]), np.uint8).reshape(h // 4, w // 4, 16).copy(); q[by, bx] = E; d[p:p + w * h] = q.tobytes()
    open(f'{sai}/{COD[n]}_{e}.tex', 'wb').write(d); return len(L)
if __name__ == '__main__':
    org, u, v, sai = sys.argv[1:5]; U, N = pickle.load(open(u, 'rb')), pickle.load(open(v, 'rb')); g = collections.defaultdict(list); os.makedirs(sai, exist_ok=True)
    for i, a in N.items():
        for r in U[i]: assert r[5].shape == a.shape, (i, r[5].shape, a.shape); g[r[0], r[1]].append((r[3], r[4], a))
    from multiprocessing import Pool
    with Pool(6) as P: print(sum(P.imap_unordered(grava, [(org.rstrip('/'), sai, n, e, L) for (n, e), L in g.items()])), 'letreiros em', len(g), 'texturas')
