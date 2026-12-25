"""Grava as paginas prontas como texturas BC7: python manual_gravar.py <originais do jogo> <pasta img> <saida>"""
import sys, os
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import aot2, imagem as im
from multiprocessing.pool import ThreadPool
org, S, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
A = {'F': aot2.Archive(org + '/LINKDATA_REGION_EDEN_EU.BIN'), 'E': aot2.Archive(org + '/LINKDATA_REGION_EU.BIN')}
def f(k):
    g, i = k[0], int(k[1:]); W, H, hh = (1920, 1080, 2048) if g == 'F' else (1728, 972, 1024); d = bytearray(A[g].read(i)); f_, w, h, off = im.info(d); assert (f_, w, h) == (0x5f, 2048, hh)
    en = np.fromfile(f'{S}/rgb/{k}_2048x{hh}.rgba', np.uint8).reshape(hh, 2048, 4); nv = np.fromfile(f'{S}/pronto/{k}.rgba', np.uint8).reshape(H, W, 4); dif = np.zeros((hh, 2048), bool); dif[:H, :W] = np.abs(nv[..., :3].astype(int) - en[:H, :W, :3]).max(-1) > 3
    by, bx = np.nonzero(dif.reshape(hh // 4, 4, 512, 4).any((1, 3))); full = en.copy(); full[:H, :W, :3] = nv[..., :3]
    px = np.stack([full[4 * y:4 * y + 4, 4 * x:4 * x + 4, :3] for y, x in zip(by, bx)]).reshape(-1, 16, 3); z = im.bc7(px)
    for q, (y, x) in enumerate(zip(by, bx)): p = off + 16 * (y * 512 + x); d[p:p + 16] = z[16 * q:16 * q + 16]
    open(f"{out}/{'F' if g == 'F' else 'B'}_{i}.tex", 'wb').write(d); os.makedirs(S + '/man2', exist_ok=True); open(f'{S}/man2/{k}_2048x{hh}.bc7', 'wb').write(d[off:]); return k, len(by)
print(ThreadPool(6).map(f, [f'F{i}' for i in range(120, 136)] + [f'E{i}' for i in range(120, 130)]))
