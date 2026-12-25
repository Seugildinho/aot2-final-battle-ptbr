"""Leitura e gravacao de texturas BC3 do jogo (GT1G) e da tabela de recortes (HWYX)."""
import struct, zlib
import numpy as np

def rects(d):
    n = struct.unpack_from('<I', d, 0x14)[0]
    return [struct.unpack_from('<4I', d, 32 + 16 * i) for i in range(n)]

def info(d):
    hs = struct.unpack_from('<I', d, 12)[0]; o = hs + struct.unpack_from('<I', d, hs)[0]
    w, h = 1 << (d[o + 2] & 15), 1 << (d[o + 2] >> 4)
    return d[o + 1], w, h, len(d) - w * h

def decode(b, w, h):
    """blocos BC3 -> matriz RGBA"""
    b = np.frombuffer(b, np.uint8).reshape(-1, 16); n = len(b)
    a0, a1 = b[:, 0].astype(int), b[:, 1].astype(int); bits = np.zeros(n, np.uint64)
    for k in range(6): bits |= b[:, 2 + k].astype(np.uint64) << np.uint64(8 * k)
    p = np.zeros((n, 8), int); p[:, 0], p[:, 1] = a0, a1; g = a0 > a1
    for k in range(1, 7):
        p[:, k + 1] = np.where(g, ((7 - k) * a0 + k * a1) // 7, ((5 - k) * a0 + k * a1) // 5 if k < 5 else (0 if k == 5 else 255))
    ix = np.stack([((bits >> np.uint64(3 * k)) & np.uint64(7)).astype(int) for k in range(16)], 1)
    out = np.zeros((n, 16, 4), np.uint8); out[:, :, 3] = np.take_along_axis(p, ix, 1)
    c = b[:, 8:12].copy().view('<u2').astype(int); q = np.zeros((n, 4, 3), int)
    for j in range(2):
        r, gg, bb = c[:, j] >> 11, (c[:, j] >> 5) & 63, c[:, j] & 31
        q[:, j] = np.stack([r << 3 | r >> 2, gg << 2 | gg >> 4, bb << 3 | bb >> 2], 1)
    q[:, 2] = (2 * q[:, 0] + q[:, 1]) // 3; q[:, 3] = (q[:, 0] + 2 * q[:, 1]) // 3
    ci = b[:, 12:16].copy().view('<u4')[:, 0]; ix = np.stack([(ci >> (2 * k)) & 3 for k in range(16)], 1).astype(int)
    out[:, :, :3] = np.take_along_axis(q, ix[:, :, None].repeat(3, 2), 1)
    return out.reshape(h // 4, w // 4, 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(h, w, 4)

def encode(img):
    """matriz RGBA (lados multiplos de 4) -> blocos BC3"""
    h, w = img.shape[:2]
    B = img.reshape(h // 4, 4, w // 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 4).astype(float); n = len(B)
    out = np.zeros((n, 16), np.uint8); A = B[:, :, 3]
    hi, lo = A.max(1), A.min(1); f = np.where(hi > lo, (hi - A.T) / np.maximum(hi - lo, 1), 0).T
    lv = np.rint(f * 7).astype(int); code = np.array([0, 2, 3, 4, 5, 6, 7, 1])[lv]; code[hi == lo] = 0
    out[:, 0], out[:, 1] = hi, lo; bits = np.zeros(n, np.uint64)
    for k in range(16): bits |= code[:, k].astype(np.uint64) << np.uint64(3 * k)
    for k in range(6): out[:, 2 + k] = (bits >> np.uint64(8 * k)) & np.uint64(255)
    C, wt = B[:, :, :3], (A > 0) + 1e-3; m = (C * wt[:, :, None]).sum(1) / wt.sum(1)[:, None]
    D = (C - m[:, None]) * np.sqrt(wt)[:, :, None]; cov = np.einsum('nij,nik->njk', D, D)
    v = np.linalg.eigh(cov)[1][:, :, 2]; t = np.einsum('nij,nj->ni', C - m[:, None], v); t = np.where(A > 0, t, 0)
    e = [m + v * t.max(1)[:, None], m + v * t.min(1)[:, None]]
    q = [np.clip(np.rint(np.clip(x, 0, 255) * [31 / 255, 63 / 255, 31 / 255]), 0, [31, 63, 31]).astype(int) for x in e]
    c = [x[:, 0] << 11 | x[:, 1] << 5 | x[:, 2] for x in q]; s = c[0] < c[1]
    c0, c1 = np.where(s, c[1], c[0]), np.where(s, c[0], c[1])
    def ex(c): r, g, b = c >> 11, (c >> 5) & 63, c & 31; return np.stack([r << 3 | r >> 2, g << 2 | g >> 4, b << 3 | b >> 2], 1).astype(float)
    p0, p1 = ex(c0), ex(c1); P = np.stack([p0, p1, (2 * p0 + p1) / 3, (p0 + 2 * p1) / 3], 1)
    k = ((C[:, :, None] - P[:, None]) ** 2).sum(3).argmin(2).astype(np.uint32); k[c0 == c1] = 0; ci = np.zeros(n, np.uint32)
    for j in range(16): ci |= k[:, j] << np.uint32(2 * j)
    out[:, 8:10] = c0.astype('<u2').view(np.uint8).reshape(-1, 2); out[:, 10:12] = c1.astype('<u2').view(np.uint8).reshape(-1, 2)
    out[:, 12:16] = ci.astype('<u4').view(np.uint8).reshape(-1, 4)
    return out.tobytes()

def png(fn, a):
    h, w, c = a.shape; raw = b''.join(b'\0' + a[y].tobytes() for y in range(h))
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    with open(fn, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, {3: 2, 4: 6}[c], 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 3)) + ch(b'IEND', b''))

W4 = np.array([0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64])
def bc7(px):
    """px: (n, 16, 3) pixels opacos -> blocos BC7 no modo 6"""
    n = len(px); C = px.astype(float); m = C.mean(1); D = C - m[:, None]; v = np.linalg.eigh(np.einsum('nij,nik->njk', D, D))[1][:, :, 2]; t = np.einsum('nij,nj->ni', D, v)
    e = [m + v * t.min(1)[:, None], m + v * t.max(1)[:, None]]; melhor = None
    for _ in range(3):
        q = [np.clip(np.rint((np.clip(x, 0, 255) - 1) / 2), 0, 127).astype(int) for x in e]; a, b = q[0] * 2 + 1, q[1] * 2 + 1
        P = ((64 - W4)[None, :, None] * a[:, None] + W4[None, :, None] * b[:, None] + 32) >> 6; d = ((C[:, :, None] - P[:, None]) ** 2).sum(3); k = d.argmin(2); er = d.min(2).sum(1)
        if melhor is None: melhor = [er, q[0].copy(), q[1].copy(), k.copy()]
        else: s = er < melhor[0]; melhor[0][s] = er[s]; melhor[1][s] = q[0][s]; melhor[2][s] = q[1][s]; melhor[3][s] = k[s]
        w = W4[k] / 64.; A, B, G = ((1 - w) ** 2).sum(1), (w * (1 - w)).sum(1), (w ** 2).sum(1); dt = A * G - B * B; ok = np.abs(dt) > 1e-6; X, Y = np.einsum('ni,nij->nj', 1 - w, C), np.einsum('ni,nij->nj', w, C); dd = np.where(ok, dt, 1)[:, None]
        e = [np.where(ok[:, None], (G[:, None] * X - B[:, None] * Y) / dd, e[0]), np.where(ok[:, None], (A[:, None] * Y - B[:, None] * X) / dd, e[1])]
    _, a, b, k = melhor; s = k[:, 0] >= 8; a[s], b[s] = b[s].copy(), a[s].copy(); k[s] = 15 - k[s]
    bits = np.zeros((n, 128), np.uint8); bits[:, 6] = 1; p = 7
    for c in range(3):
        for z in (a, b): bits[:, p:p + 7] = (z[:, c, None] >> np.arange(7)) & 1; p += 7
    bits[:, p:p + 14] = 1; p += 14; bits[:, p:p + 2] = 1; p += 2
    for i in range(16): w = 3 if i == 0 else 4; bits[:, p:p + w] = (k[:, i, None] >> np.arange(w)) & 1; p += w
    assert p == 128
    return np.packbits(bits, axis=1, bitorder='little').tobytes()
