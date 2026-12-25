"""Redesenha os letreiros das telas: mede cor, contorno e brilho do original e aplica ao texto em portugues.
python letreiros.py <unicos.pkl> <saida.pkl> [indices]"""
import sys, os, math, pickle, tempfile
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from carimbos import letras, blur
from letreiros_textos import PT, SANS
from letreiros_areas import AREA
SS = 4; R = 26
def dist(m):
    """distancia (ate R) ao ponto mais proximo da mascara"""
    h, w = m.shape; g = np.full((h + 2 * R, w), 1e6)
    for k in range(-R, R + 1): g[R + k:R + k + h] = np.minimum(g[R + k:R + k + h], np.where(m, k * k, 1e6))
    g = g[R:R + h]; o = np.full((h, w), 1e6)
    for k in range(-min(R, w - 1), min(R, w - 1) + 1):
        a, b = max(0, k), min(w, w + k); o[:, a:b] = np.minimum(o[:, a:b], g[:, a - k:b - k] + k * k)
    return np.sqrt(np.minimum(o, R * R))
def erode_d(m): return dist(~m)
def kdois(C):
    y = C @ [.3, .59, .11]; c = [C[y <= np.percentile(y, 15)].mean(0), C[y >= np.percentile(y, 85)].mean(0)]
    for _ in range(12):
        k = ((C - c[0]) ** 2).sum(1) > ((C - c[1]) ** 2).sum(1)
        if k.all() or not k.any(): break
        c = [C[~k].mean(0), C[k].mean(0)]
    return c
CLARO, ESCURO, LISO = {118, 146}, {337, 450}, {145}
def nucleo(P, A, dentro, fundo_a, i=-1):
    """cobertura (0..1) da letra propriamente dita, separada de contorno e brilho"""
    op = dentro & (A > max(110, .45 * A[dentro].max()))
    C = P[op]; c = kdois(C); s = np.abs(c[0] - c[1]).max()
    if s < 45 or i in LISO: return np.clip(A / max(1, np.percentile(A[op], 60)), 0, 1) * dentro, True
    v = c[1] - c[0]; t = np.clip(((P - c[0]) @ v) / (v @ v), 0, 1)
    fora = dist(~op | ~dentro) if fundo_a < 60 else None
    if fora is None: k = 1  # fundo opaco: letra e a cor clara
    else: k = 1 if fora[op & (t > .5)].mean() > fora[op & (t <= .5)].mean() else 0
    if i in CLARO: k = 1
    if i in ESCURO: k = 0
    if k == 0: t = 1 - t
    return t * np.clip(A / 200, 0, 1) * dentro, False
def reduz(m, w, h):
    """media por area ate w x h"""
    for ax, n in ((0, h), (1, w)):
        s = np.concatenate([np.zeros_like(np.take(m, [0], ax)), np.cumsum(m, ax)], ax); p = np.linspace(0, m.shape[ax], n + 1); i = np.minimum(p.astype(int), m.shape[ax] - 1); f = p - i
        f = f.reshape((-1, 1) if ax == 0 else (1, -1)); q = np.take(s, i, ax) * (1 - f) + np.take(s, i + 1, ax) * f; m = np.diff(q, axis=ax) / (m.shape[ax] / n)
    return m
def caixa(m, t=.4):
    y, x = np.where(m > t); return x.min(), x.max() + 1, y.min(), y.max() + 1
class Falha(Exception): pass
def faz(i, a, ref, novo):
    """a: recorte original; ref: linhas do ingles rasterizadas (mesma fonte); novo: linhas em portugues"""
    h, w = a.shape[:2]; P = a[..., :3].astype(float); A = a[..., 3].astype(float); Y, X = np.mgrid[:h, :w] + .5
    car = i in AREA; cx, cy, aw, ah, g = AREA.get(i, (w / 2, h / 2, w, h, 0)); c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
    U = (X - cx) * c + (Y - cy) * s; V = -(X - cx) * s + (Y - cy) * c; dentro = (abs(U) <= aw / 2) & (abs(V) <= ah / 2)
    borda = dentro & ~((abs(U) <= aw / 2 - 5) & (abs(V) <= ah / 2 - 5)); fa = float(np.median(A[borda])) if car else 0.
    N, liso = nucleo(P, A, dentro, fa, i)
    if i in (70, 71, 72): N = N * (P[..., 0] > 110) * (A > 120) * (abs(V + 4) < 40)
    M = N > .5; Mt = M & dentro
    if car:  # so o que esta longe da moldura
        r = (abs(U) < aw / 2 - 3) & (abs(V) < ah / 2 - 3); M &= r
    if M.sum() < 20: raise Falha('sem letra')
    lin = np.array([M[(V >= v) & (V < v + 1)].sum() for v in range(-h, h)]); col = np.array([M[(U >= u) & (U < u + 1)].sum() for u in range(-w, w)])
    lim = 1 if not car else 2; ly = np.where(lin > lim)[0]; lx = np.where(col > lim)[0]; v0, v1, u0, u1 = ly[0] - h, ly[-1] + 1 - h, lx[0] - w, lx[-1] + 1 - w
    dt = dist(Mt)
    # perfil do contorno: cor pre-multiplicada em funcao da distancia a letra
    dm = dist(M); zona = dentro & ~M; prof = np.zeros((R + 1, 4)); pre = np.dstack([P * A[..., None] / 255, A]); bg = np.zeros(4)
    if car:
        longe = dentro & (dt > 9); W = blur(longe.astype(float), 14) if longe.any() else np.zeros((h, w)); W2 = blur(longe.astype(float), 45); base = np.zeros((h, w, 4))
        for k in range(4):
            q = pre[..., k] * longe; b1, b2 = blur(q, 14), blur(q, 45); m = np.clip(W * 8, 0, 1); base[..., k] = np.where(W > 1e-4, b1 / np.maximum(W, 1e-9), 0) * m + np.where(W2 > 1e-6, b2 / np.maximum(W2, 1e-9), 0) * (1 - m)
    else: base = np.zeros((h, w, 4))
    if i in (71, 72, 152, 153, 415, 416, 448, 449): k = np.clip((dt - 5) / 4, 0, 1)[..., None]; base = pre * k + base * (1 - k)
    if i in (71, 72):  # centro da estrela, que ficava atras das letras
        q = np.exp(-(((X - 234) / 50) ** 2 + ((Y - 99) / 44) ** 2))[..., None] * .95; luz = np.dstack([255 * np.ones((h, w)), 225 * np.ones((h, w)), 110 + 90 * np.exp(-((X - 234) ** 2 + (Y - 99) ** 2) / 900), 255 * np.ones((h, w))]); base = np.maximum(base, luz * q)
    # camada do contorno sobre a base: alfa efetivo e cor
    dif = pre - base; esc = []
    for k in range(R + 1):
        z = zona & (dm >= k - .5) & (dm < k + .5) & ((abs(U) < aw / 2 - 2) & (abs(V) < ah / 2 - 2) if car else True)
        prof[k] = np.median(dif[z], 0) if z.sum() > 12 else (prof[k - 1] * .6 if k else 0)
    # junto da letra a cor se mistura; repete o anel mais forte entre 1 e 3 px
    f = np.abs(prof[1:4]).sum(1); j = 1 + int(f.argmax()) if not liso else 1; prof[:j] = prof[j] if not liso else 0
    if liso: prof[:] = 0 if np.abs(prof[2:5]).max() < 14 else prof
    fim = [k for k in range(R + 1) if np.abs(prof[k]).max() > 6]; ext = (fim[-1] if fim else 0) + 1; prof[ext + 1:] = 0
    # cor da letra por altura
    cor = np.zeros((2 * h + 2, 4)); ok = np.zeros(2 * h + 2, bool); forte = N > .85
    for v in range(-h, h):
        z = forte & (V >= v) & (V < v + 1)
        if z.sum() > 6: cor[v + h] = np.median(pre[z], 0); ok[v + h] = True
    med = np.median(pre[forte], 0) if forte.any() else np.median(pre[M], 0)
    if ok.any():
        x = np.where(ok)[0]
        for k in range(4): cor[:, k] = np.interp(np.arange(len(cor)), x, cor[x, k])
        if np.abs(cor[ok][:, :3] - med[:3]).max(1).mean() < 12: cor[:] = med
        else: cor = np.stack([np.convolve(np.pad(cor[:, k], 1, 'edge'), [.25, .5, .25], 'valid') for k in range(4)], 1)
    # tamanho: a altura da linha em ingles (mesma fonte) da a escala
    def bloco(ls, passo):
        W = max(m.shape[1] for m in ls); H = ls[0].shape[0]; o = np.zeros((int(H + passo * (len(ls) - 1)), W))
        for k, m in enumerate(ls):
            x0, x1 = caixa(m)[:2]; n = m[:, x0:x1]; x = {'c': (W - n.shape[1]) // 2, 'e': 0, 'd': W - n.shape[1]}[al]; y = int(k * passo); o[y:y + H, x:x + n.shape[1]] = np.maximum(o[y:y + H, x:x + n.shape[1]], n)
        return o
    mc, md = u0 + w / 2 if not car else 99, w / 2 - u1 if not car else 99
    al = 'c' if car or i == 425 or abs(mc - md) < max(24, .12 * w) else ('e' if mc < md else 'd')
    px = ref[0].shape[0] / 1.45; passo = px * 1.0; er = bloco(ref, passo); _, _, ey0, ey1 = caixa(er); esc = (v1 - v0) / (ey1 - ey0); base0 = v0 - ey0 * esc
    al = al if len(novo) == 1 or al != 'c' else 'c'; bl = bloco(novo, passo * (.92 if len(novo) > 1 else 1)); x0, x1, y0, y1 = caixa(bl, .2); bl = bl[max(0, y0 - 2):y1 + 2, max(0, x0 - 2):x1 + 2]
    mg = min(ext, max(5, int(.035 * w))) + 2 if not car else 7; lw = (aw if car else w) - 2 * mg; lh = (ah if car else h) - 2 * (min(ext, 4) + 1)
    ey = min(esc, lh / bl.shape[0]) if len(novo) > 1 or not car else min(esc, lh / bl.shape[0])
    ex = ey
    if bl.shape[1] * ex > lw:
        f = lw / (bl.shape[1] * ex); q = max(f, .84); ex *= f; ey *= f / q
    tw, th = max(1, round(bl.shape[1] * ex)), max(1, round(bl.shape[0] * ey))
    # posicao: mesma linha de base quando cabe; senao centraliza na altura do original
    if len(novo) == len(ref): py = base0 + (y0 - 2) * esc + (bl.shape[0] * esc - th) / 2
    else: py = (v0 + v1) / 2 - th / 2
    lo, hi = (-ah / 2 + min(ext, 4) + 1, ah / 2 - min(ext, 4) - 1); py = min(max(py, lo), hi - th)
    uc = (u0 + u1) / 2 if al == 'c' else 0
    if al == 'c' and abs(uc) < .06 * aw: uc = 0
    pxx = {'c': uc - tw / 2, 'e': u0, 'd': u1 - tw}[al]; pxx = min(max(pxx, -aw / 2 + mg), aw / 2 - mg - tw)
    # rasteriza no recorte (com giro) por superamostragem
    T = 3; big = reduz(bl, tw * T, th * T); ys, xs = (np.mgrid[:h * T, :w * T] + .5) / T
    uu = (xs - cx) * c + (ys - cy) * s; vv = -(xs - cx) * s + (ys - cy) * c; bx = (uu - pxx) * T - .5; by = (vv - py) * T - .5
    xi, yi = np.floor(bx).astype(int), np.floor(by).astype(int); fx, fy = bx - xi, by - yi; pad = np.pad(big, 2); H2, W2 = pad.shape
    q = lambda y, x: pad[np.clip(y + 2, 0, H2 - 1), np.clip(x + 2, 0, W2 - 1)]
    K = (q(yi, xi) * (1 - fx) + q(yi, xi + 1) * fx) * (1 - fy) + (q(yi + 1, xi) * (1 - fx) + q(yi + 1, xi + 1) * fx) * fy; K = np.clip(K, 0, 1)
    peso = lambda Z: Z.reshape(h, T, w, T).mean((1, 3)); cob = peso(K); dn = dist(cob > .5) - (cob - .5).clip(-.5, .5) * (cob > .02) * (cob <= .98)
    dn = np.clip(dn, 0, R); k0 = np.floor(dn).astype(int); fr = (dn - k0)[..., None]; con = prof[k0] * (1 - fr) + prof[np.minimum(k0 + 1, R)] * fr
    tela = np.clip(base + con, 0, 255); vi = np.clip(np.floor(V).astype(int) + h, 0, len(cor) - 1); lt = cor[vi]; tela = tela * (1 - cob[..., None]) + lt * cob[..., None]
    if i in (119, 121, 122, 142, 143, 433, 434, 117):  # textura gasta
        rg = np.random.default_rng(i); n = blur(rg.normal(size=(h, w)), 1.2); n2 = blur(rg.normal(size=(h, w)), 5); n = n / n.std() * .6 + n2 / n2.std() * .8; tela[..., :3] *= (1 + .10 * np.clip(n, -2, 2) * (cob > .1))[..., None]
    al8 = np.clip(tela[..., 3], 0, 255); rgb = np.where(al8[..., None] > .5, tela[..., :3] * 255 / np.maximum(al8[..., None], .5), 0)
    o = np.dstack([np.clip(rgb, 0, 255), al8]).round().astype(np.uint8)
    if car: o = np.where(dentro[..., None], o, a)
    return o, dict(escala=round(ex / esc, 2), alt=round(ey / esc, 2), ext=ext, liso=liso, al=al, esc=round(esc, 3))
def um(t):
    i, a, ref, novo = t
    try:
        if i == 146:  # barras cobertas pelo texto: usa o lado espelhado
            a = a.copy(); a[8:39, 140:400] = a[112:143, 140:400][::-1]; a[117:, 400:] = a[117:, ::-1][:, 400:]
        if i == 132: a = a.copy(); a[119:127, 175:215] = a[119:127, 225:265]
        if i == 120:  # sangue sobre a palavra do 119: mesma escala, deslocado 70 x 23
            b, base = a; o = faz(119, base, ref, novo)[0].astype(float); cob = np.clip(o[..., :3].mean(2) / 125, 0, 1) * o[..., 3] / 255; h, w = b.shape[:2]; k = np.zeros((h, w)); z = cob[23:23 + h, 70:70 + w]; k[:z.shape[0], :z.shape[1]] = z
            rg = np.random.default_rng(7); n = blur(rg.normal(size=(h, w)), 9); n = n / n.std() + (np.linspace(-1.6, 1.0, h))[:, None]; m = np.zeros((h, w, 4), np.uint8)
            m[..., :3] = np.median(b[b[..., 3] > 200][:, :3], 0); m[..., 3] = (k * np.clip(n * 6, 0, 1) * 255).astype(np.uint8); return i, m, dict(escala=1)
        return i, *faz(i, a, ref, novo)
    except Falha as e: return i, None, str(e)
def main():
    U = pickle.load(open(sys.argv[1], 'rb')); ids = [int(x) for x in sys.argv[3:]] or sorted(PT); J = []; ix = []
    for i in ids:
        e, p = PT[i]
        for tx in (e, p):
            ix.append([]);
            for l in tx.split('|'): ix[-1].append(len(J)); san = i in SANS; J.append(dict(t=l, fonte='Candara' if san else 'Constantia', estilo=0 if san else 1, px=160))
    with tempfile.TemporaryDirectory() as t: G = letras(J, t)
    orig = {i: U[i][0][5] for i in ids}
    if 120 in orig: orig[120] = (U[120][0][5], U[119][0][5])
    az = U[420][0][5][:, ::-1].astype(float); f = np.clip(az[..., :3].max(2) / 212, 0, 1); f = np.where(az[..., 2] > az[..., 0] + 20, f, az[..., :3].mean(2) / 255); vm = np.dstack([f * 228, f * 4, f * 4, az[..., 3]]).astype(np.uint8)
    for k in (150, 406, 421): orig[k] = vm  # a moldura azul esta inteira: espelha e troca a cor
    for k in range(8):  # estes estao em japones no jogo: usa o estilo do ingles europeu
        if k in orig: orig[k] = U[423 if k == 2 else 423 + k][0][5]
    T = [(i, orig[i], [G[k] for k in ix[2 * n]], [G[k] for k in ix[2 * n + 1]]) for n, i in enumerate(ids)]
    from multiprocessing import Pool
    with Pool(6) as P: r = P.map(um, T, chunksize=4)
    pickle.dump({i: o for i, o, _ in r if o is not None}, open(sys.argv[2], 'wb'))
    for i, o, x in r:
        if o is None or x['escala'] < .7: print(i, PT[i][1], x)
if __name__ == '__main__': main()
