"""Limpa o texto antigo das paginas: python manual_fundos.py <pasta com .rgba> <saida> [E|F]"""
import sys, os, re, json
import numpy as np
from multiprocessing.pool import ThreadPool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manual_textos import M
S, O, G = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(O, exist_ok=True)
H, W = (1080, 1920) if G == 'F' else (972, 1728); hh = 2048 if G == 'F' else 1024; N = 16 if G == 'F' else 10
def le(i): return np.fromfile(f'{S}/{G}{i}_2048x{hh}.rgba', np.uint8).reshape(hh, 2048, 4)[:H, :W, :3].copy()
# areas ocupadas por paineis, fotos e icones em cada pagina (x0, y0, x1, y1): nao servem de fundo
OC = {'F': {0: [(36, 212, 1100, 280), (36, 276, 1888, 864)], 1: [(36, 212, 1100, 280), (36, 276, 1888, 994)], 2: [(1212, 140, 1888, 540), (36, 425, 114, 700)], 3: [(36, 212, 1100, 280), (36, 276, 1888, 1036)], 4: [(36, 212, 1100, 280), (36, 346, 742, 976), (700, 276, 1888, 1046)], 5: [(36, 212, 1888, 980)],
            6: [(1232, 140, 1888, 540), (36, 706, 1888, 1066), (36, 300, 330, 366)], 7: [(36, 165, 1880, 984)], 8: [(36, 165, 1880, 984)], 11: [(36, 150, 1888, 1046)], 12: [(36, 150, 1888, 1046)], 13: [(36, 212, 1888, 880)], 14: [(36, 212, 1760, 1020)],
            15: [(36, 340, 672, 1012), (972, 340, 1888, 1012)]},
      'E': {0: [(40, 266, 1690, 774)], 1: [(40, 270, 1690, 868)], 2: [(1160, 196, 1690, 504), (40, 622, 1690, 894), (46, 216, 104, 574)], 3: [(1156, 214, 1690, 526)], 4: [(40, 140, 1680, 940), (940, 40, 1690, 140)], 5: [(316, 235, 960, 700), (1262, 322, 1548, 746), (1202, 306, 1222, 390), (1222, 376, 1262, 746), (1408, 306, 1430, 330), (56, 782, 410, 884)],
            6: [(400, 80, 1690, 900), (40, 360, 410, 900)], 7: [(40, 204, 1690, 876)], 8: [(40, 190, 1640, 876)], 9: [(40, 302, 1352, 876), (1352, 590, 1690, 876)]}}[G]
def moda(PG, IDI, y0=0, y1=H, minimo=0, claro=False):
    """valor mais repetido em cada pixel entre paginas e idiomas, fora das areas ocupadas"""
    X = np.stack([le(120 + p + N * k)[y0:y1] for p in PG for k in IDI]); n = len(X); livre = np.ones((len(PG), H, W), bool)
    for i, p in enumerate(PG):
        for a, b, c, d in OC.get(p, []): livre[i, b:d, a:c] = False
    livre = np.repeat(livre[:, y0:y1], len(IDI), 0)
    def f(y):
        x = X[:, y:y + 10].astype(np.int16); r, g, b = x[..., 0], x[..., 1], x[..., 2]; mx, mn = x.max(-1), x.min(-1)
        ok = livre[:, y:y + 10] & ((mx > 70) & (mn < 225) & (b > r + 18) if G == 'F' else (mx > 100) & (r >= b + 2) & (r - g < 60) & (g - r < 12)); q = np.zeros(x.shape[:3], np.int16)
        for a in range(n): q[a] = ((np.abs(x - x[a]).max(-1) < 7) & ok).sum(0)
        q = np.where(ok, q, -1)
        if claro: v = np.where(q >= minimo, x.sum(-1), -1); k = np.where(v.max(0) > 0, v.argmax(0), q.argmax(0))
        else: k = q.argmax(0)
        return np.take_along_axis(x, k[None, :, :, None], 0)[0].astype(np.uint8)
    return np.concatenate(ThreadPool(6).map(f, range(0, y1 - y0, 10)))
def suave(v, w, r):
    from numpy import convolve
    k = np.exp(-np.arange(-2 * r, 2 * r + 1) ** 2 / (2 * r * r)); g = lambda a: np.apply_along_axis(lambda z: convolve(z, k, 'same'), 1, np.apply_along_axis(lambda z: convolve(z, k, 'same'), 0, a))
    d = g(w.astype(float)); return np.stack([g(v[..., c] * w) for c in range(3)], -1) / np.maximum(d, 1e-9)[..., None], d
if G == 'F':
    comum = moda([0, 2, 4, 6, 13, 15, 1, 5], range(6)); comum[40:132] = moda([p for p in range(16) if p not in (9, 10)], range(6), 40, 132, 3, True); tit = comum.copy(); tit[40:132] = moda([9, 10, 0, 1, 5, 7], range(6), 40, 132, 3, True)
    # tira pontos soltos do canto com mais texto: mediana local, que preserva as arestas do desenho
    y0, y1, x0, x1, q = 284, 660, 36, 760, 8; w = np.lib.stride_tricks.sliding_window_view(comum[y0 - q:y1 + q + 1, x0 - q:x1 + q + 1], (2 * q + 1, 2 * q + 1), (0, 1))[..., ::2, ::2]
    comum[y0:y1 + 1, x0:x1 + 1] = np.concatenate(ThreadPool(6).map(lambda i: np.median(w[i:i + 20].reshape(*w[i:i + 20].shape[:3], -1), -1), range(0, y1 - y0 + 1, 20)))
    z = le(130)[900:1030, 700:1250].reshape(-1, 3).astype(float); c = comum[900:1030, 700:1250].reshape(-1, 3).astype(float); tec = tit.astype(float)
    for k in range(3): m, q = np.polyfit(c[:, k], z[:, k], 1); tec[160:1035, 40:1870, k] = comum[160:1035, 40:1870, k] * m + q
    tec = np.clip(tec, 0, 255)
else:
    comum = moda([5, 3, 2, 9, 0, 7], range(6)); comum[40:124] = moda([0, 1, 2, 3, 5, 7, 8, 9], range(6), 40, 124, 4, True); tec = comum
def proprio(v):
    """fundo a partir dos idiomas da propria pagina: descarta letras longe da cor geral da area e completa o que faltar"""
    n, h, w = v.shape[:3]; yy, xx = np.indices((h, w)) / 100.; A = np.stack([np.ones((h, w)), xx, yy, xx * yy, xx ** 2, yy ** 2], -1).reshape(-1, 6); z = np.median(v, 0).reshape(-1, 3); ok = np.ones(len(z), bool)
    for _ in range(6): co = np.linalg.lstsq(A[ok], z[ok], rcond=None)[0]; e = np.abs(A @ co - z).max(-1); ok = e < max(12, np.percentile(e, 45))
    ref = (A @ co).reshape(h, w, 3); b = np.abs(v - ref).max(-1) < 17; g = b.copy()
    for a, d in ((0, 1), (0, -1), (1, 1), (1, -1), (0, 2), (0, -2), (1, 2), (1, -2)): g &= np.roll(b, d, a + 1)
    m = g.sum(0); r = np.where(m[..., None] > 0, (v * g[..., None]).sum(0) / np.maximum(m, 1)[..., None], ref); f = m == 0
    if f.any() and not f.all(): q, d = suave(r, ~f, 3); r[f] = np.where((d[f] > .02)[:, None], q[f], ref[f])
    return r
def pagina(k):
    i = int(k[1:]); V = np.stack([le(i + N * z) for z in range(6)]); en = V[0]; bg = en.copy(); ic = {}
    base = tec if k in ('F129', 'F130') else comum; lim = en.copy().astype(float)
    for f, x, y, w, h, e, t in M[k]:
        s = np.s_[y:y + h, x:x + w]; v = V[(slice(None),) + s].astype(float)
        if f == 'B': r = proprio(v) if (k in ('F129', 'F130') and y > 140) or (k == 'F126' and y == 518) or (k == 'F135' and x == 980) else base[s].astype(float)
        elif f == 'F':
            z = en[s].reshape(-1, 3); u, c = np.unique(z // 4, axis=0, return_counts=True); m = u[c.argmax()]; r = np.broadcast_to(np.median(z[(z // 4 == m).all(1)], 0), (h, w, 3)).astype(float)
        else:
            ok = (v[..., 0] < 60) & (v[..., 2] > 95) if f == 'P' else (v.min(-1) > 176)
            # so vale o pixel sem letra por perto
            z = ok.copy()
            for a, b in ((0, 1), (0, -1), (1, 1), (1, -1)) + (((0, 2), (0, -2), (1, 2), (1, -2)) if f == 'Q' else ()): z &= np.roll(ok, b, a + 1)
            n = z.sum(0); r = np.where(n[..., None] > 0, (v * z[..., None]).sum(0) / np.maximum(n, 1)[..., None], 0); falta = n == 0
            if falta.any(): q, d = suave(r, ~falta, 4); r[falta] = q[falta]
        lim[s] = r
    bg = np.clip(np.rint(lim), 0, 255).astype(np.uint8)
    for t in {q for it in M[k] for q in re.findall(r'\[\[([\d,]+)\]\]', it[6])}:
        x, y, w, h = map(int, t.split(',')); c = en[y:y + h, x:x + w]; d = np.abs(c.astype(int) - bg[y:y + h, x:x + w]).max(-1); a = np.clip((d - 14) * 12, 0, 255)
        # preenche o miolo do icone
        o = a > 100; L = np.maximum.accumulate(o, 1) & np.maximum.accumulate(o[:, ::-1], 1)[:, ::-1] & np.maximum.accumulate(o, 0) & np.maximum.accumulate(o[::-1], 0)[::-1]; a = np.where(L, 255, a)
        ic[t] = [w, h, np.dstack([c, a.astype(np.uint8)]).reshape(-1).tolist()]
    np.dstack([bg, np.full((H, W), 255, np.uint8)]).tofile(f'{O}/{k}.limpo'); json.dump(ic, open(f'{O}/{k}.icones', 'w'))
for k in sorted(M):
    if k[0] == G: pagina(k)
json.dump({k: v for k, v in M.items() if k[0] == G}, open(f'{O}/textos_{G}.json', 'w', encoding='utf8'), ensure_ascii=False); print(G, 'ok')
