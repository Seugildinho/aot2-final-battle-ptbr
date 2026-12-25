"""Carimbos e avisos com texto desenhado: python carimbos.py <pasta com originais> <pasta de saida>"""
import sys, os, json, subprocess, struct
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import aot2, imagem as im
SER, SAN = 'Constantia', 'Candara'
# atlas: indice -> (linhas, opcoes)
#  z: areas a limpar (x0, x1, y0, y1)   tb: area do texto (padrao: a primeira de z)   a: angulo   f: fonte   s: tamanho maximo da letra
#  e: estilo ('luz' = preto com brilho, 'plano', 'carimbo', 'fixo')   al='e': alinhado a esquerda   cor/cd: cor da letra e do contorno
T = (0, 168, 0, 60); C = {}
def c(i, t, **o): A[i] = (t, o)
A = C[84] = {}
c(14, 'Conclusão', z=[(0, 150, 0, 30)], tb=(2, 112, 2, 26), al='e'); c(20, 'Novo', z=[(0, 60, 0, 60)], tb=(1, 59, 0, 26))
for i, w in ((29, 42), (149, 60)): c(i, 'Nv', z=[(0, w, 0, 42)], tb=(4, w - 4, 7, 37))
for i, t in ((226, 'Subiu de nível'), (227, 'Subiu de rank')): c(i, t, tb=(62, 316, 18, 68), cor=(255, 190, 20), cd=(95, 45, 0))
c(41, 'Vamos lá!', z=[(0, 126, 0, 60), (0, 137, 18, 60)], tb=(3, 130, 14, 50)); c(42, 'Oi!', z=[T], s=30); c(43, 'Até|mais!', z=[(0, 114, 0, 60)]); c(45, 'Não!', f=SAN, tb=(30, 138, 6, 54))
c(46, 'Valeu!', z=[(0, 168, 27, 60), (0, 90, 0, 60)], tb=(8, 150, 20, 58)); c(47, 'Foi mal.', f=SAN, tb=(24, 144, 16, 50), s=25); c(48, 'De nada.', z=[T], s=31); c(49, 'Não|esquenta!', z=[(38, 168, 0, 60)])
c(50, 'Vou matar|todos eles!', tb=(8, 160, 4, 56)); c(51, 'Hã...|Nada mau.', f=SAN, z=[T]); c(52, 'Dediquem|o coração!', tb=(6, 162, 5, 55)); c(53, 'Sim,|senhor!', tb=(4, 122, 3, 56))
c(54, 'Nossa luta|começa agora!', z=[T]); c(55, 'Este mundo|é cruel.', f=SAN, z=[T]); c(56, 'Bom,|fui.', z=[(0, 108, 0, 60)], tb=(10, 100, 4, 56)); c(57, 'Espera|um pouco.', z=[(40, 126, 0, 60)])
c(58, 'Preparado?', z=[T], s=31); c(59, 'Tudo pronto.', z=[T], s=29); c(60, 'Socorro!', tb=(16, 152, 10, 50), s=33); c(61, 'Concentrem|os ataques!', tb=(22, 166, 5, 56)); c(62, 'Mirem nas|mãos e pés!', z=[T])
c(63, 'Mirem|na nuca!', z=[T]); c(64, 'Vamos derrubar|o chefe!', z=[T]); c(65, 'Ataquem|em cadeia!', z=[T]); c(66, 'Vamos montar|uma base!', z=[T]); c(67, 'Reabas-|tecendo!', z=[(36, 168, 0, 60)])
c(68, 'Reunir!', z=[(54, 116, 14, 46)], tb=(26, 142, 12, 48), s=30); c(69, 'Espalhem-se!', tb=(3, 165, 10, 50), z=[(0, 42, 0, 60), (124, 168, 0, 60)]); c(70, 'Sigam-me!', z=[T], s=31); c(71, 'Bom trabalho!', tb=(4, 164, 10, 52))
c(72, 'Muito bem!', z=[(0, 125, 0, 60)], tb=(2, 126, 14, 52)); c(73, 'Boa!', z=[(0, 125, 0, 60)], tb=(0, 118, 0, 60), s=34); c(74, 'Desculpa,|foi engano.', f=SAN, tb=(24, 146, 6, 54)); c(75, 'Vamos|de novo!', tb=(12, 156, 6, 56))
c(76, 'A próxima é|minha última.', z=[T]); c(77, 'Vendo os|menus!', z=[(0, 100, 0, 60)], tb=(1, 106, 3, 57)); c(78, 'Trocando|armas!', z=[(0, 84, 0, 60), (0, 107, 31, 50)], tb=(1, 96, 3, 57)); c(79, 'Trocando|habilidades!', z=[(0, 90, 0, 60)], tb=(1, 98, 3, 57))
c(80, 'Outro|gesto!', z=[(0, 86, 0, 60), (0, 106, 31, 52)], tb=(1, 92, 3, 57)); c(81, 'Vou|nessa!', z=[(0, 108, 0, 60)]); c(82, 'Preparando...|Um momento.', z=[(0, 127, 0, 60), (0, 168, 38, 60)], tb=(1, 124, 3, 57)); c(83, 'Que tal outra|missão?', z=[(0, 126, 0, 60)], tb=(1, 132, 3, 57))
c(84, 'Já volto.', z=[T], s=31); c(85, 'Voltei!', z=[(0, 110, 0, 60)], tb=(0, 104, 0, 60), s=32); c(86, 'Sou|novato.', z=[(0, 50, 0, 60), (0, 62, 25, 60), (88, 168, 0, 60), (0, 168, 36, 60)], tb=T, s=26); c(87, 'Sou|veterano!', tb=T); c(88, 'Deixo com|você!', z=[(0, 168, 0, 23), (76, 168, 0, 60), (0, 16, 0, 60)], tb=T, s=26)
c(89, 'Volto|logo...', z=[T]); c(90, 'Fazendo|compras...', z=[(40, 168, 0, 60)]); c(91, 'Trocando de|personagem', z=[(0, 110, 0, 60)], tb=(1, 118, 3, 57))
A = C[96] = {}
Q = (0, 145, 0, 72); D2 = (5, 140, 20, 69); D1 = (5, 140, 38, 70); IN = (14, 131, 28, 63)
c(68, 'Abate', a=-12, e='fixo', cor=(235, 40, 20), solido=1, z=[(17, 127, 31, 65)], tb=(22, 122, 30, 66))
for i in (149, 151): c(i, 'Missões', e='luz', z=[Q], tb=D1)
c(150, 'Notícia|crítica', e='luz', z=[Q], tb=D2, a=4)
for i in (152, 159): c(i, 'Missões|secundárias', e='luz', z=[Q], tb=D2)
for i in (153, 154, 342): c(i, 'Sinal de fumaça|avistado', e='luz', z=[Q], tb=(6, 139, 21, 66), a=-5)
c(156, 'Sinal de fumaça|extinto', e='luz', z=[Q], tb=(6, 139, 21, 66), a=-5); c(155, 'Pedido|urgente', e='luz', z=[Q], tb=(8, 137, 21, 66), a=-4); c(157, 'Abate|crítico', e='luz', z=[Q], tb=(12, 133, 10, 66), a=4); c(158, 'Missões|finais', e='luz', z=[Q], tb=D2)
c(214, 'Obtido', z=[(0, 120, 0, 54)], tb=(5, 115, 3, 43)); c(228, 'Abate', z=[(0, 120, 0, 66)], tb=(8, 112, 17, 51), a=4)
for i, t in ((239, 'Em espera'), (240, 'Operação em curso'), (241, 'Em combate'), (242, 'Entrando em combate'), (243, 'Não pode entrar no combate')): c(i, t, e='plano', z=[(9, 189, 9, 33)], tb=(10, 188, 7, 35), s=22)
c(256, 'Capturado', e='plano', z=[(9, 123, 9, 33)], tb=(10, 122, 6, 36)); c(244, 'Pontuação geral', z=[(0, 300, 0, 120)], tb=(12, 288, 38, 90), a=-12)
for i, t in ((253, 'Em andamento'), (254, 'Fracasso'), (255, 'Sucesso')): c(i, t, z=[(0, 192, 0, 48)], tb=(5, 186, 6, 45), al='e', s=29)
c(257, 'Fugindo', a=-13, e='carimbo', z=[(16, 116, 26, 52)], tb=(18, 114, 24, 54)); c(258, 'Subiu de rank', a=5.5, e='carimbo', z=[(52, 464, 64, 152)], tb=(62, 454, 66, 150))
A = C[108] = {}
for i, t in ((69, 'fundos'), (70, 'materiais'), (71, 'materiais')): c(i, 'Faltam|' + t, a=-6.5, e='carimbo', z=[(15, 129, 28, 56)], tb=(17, 127, 24, 60))
for i, t in ((79, 'Fortalecimento'), (80, 'Aprimoramento'), (81, 'Reforço'), (82, 'Desenvolvimento')): c(i, t + '|concluído', a=-6.2, e='carimbo', z=[(50, 466, 58, 152)], tb=(58, 458, 56, 154))
A = C[216] = {}; c(89, 'Habilidade', e='luz', z=[(0, 276, 0, 48)], tb=(40, 236, 5, 43), s=30)
A = C[228] = {}; c(19, 'Abate', e='plano', a=5, z=[(13, 107, 14, 50)], tb=(14, 106, 14, 52))
for i in (41, 43, 49, 56, 57, 67, 72, 73, 77, 78, 79, 80, 81, 82, 83, 85, 86, 88, 90, 91): C[84][i][1]['ori'] = 1
for i, r in ((226, 7), (227, 7), (71, 5), (74, 5), (75, 4), (60, 4), (50, 4)): C[84][i][1]['borra'] = r
for i, b in ((60, (34, 136, 16, 44)), (50, (32, 138, 17, 44)), (75, (34, 128, 19, 42)), (71, (16, 152, 20, 44)), (74, (34, 136, 16, 46))): C[84][i][1]['bz'] = b
# mesmos desenhos no arquivo do jogo base
PAR = {84: {**{k: k - 2 for k in range(41, 77)}, 14: 13, 20: 19, 29: 28, 149: 128, 226: 185, 227: 186},
       96: {**{k: k - 13 for k in list(range(149, 160)) + [214, 228]}, **{k: k - 14 for k in (239, 240, 241, 242, 243, 244, 253, 254, 255, 256, 257, 258, 342)}, 68: 68},
       108: {69: 69, 70: 70, 71: 71, 79: 77, 80: 78, 81: 79, 82: 80}, 216: {89: 79}, 228: {19: 19}}

def blur(a, r):
    n = int(3 * r + .5); k = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * r * r)); k = k / k.sum()
    p = np.pad(a, len(k) // 2); p = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, p)
    return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, p)

def dil(a, r):
    """engrossa a mascara em r pixels (com meio-tom)"""
    n = int(np.ceil(r)); p = np.pad(a, n); out = np.zeros_like(a); h, w = a.shape
    for y in range(-n, n + 1):
        for x in range(-n, n + 1):
            f = np.clip(r + 1 - np.hypot(x, y), 0, 1)
            if f > 0: out = np.maximum(out, p[n + y:n + y + h, n + x:n + x + w] * f)
    return out

def letras(itens, tmp):
    j, b = os.path.join(tmp, 'letras.json'), os.path.join(tmp, 'letras.bin'); json.dump(itens, open(j, 'w', encoding='utf8'), ensure_ascii=False)
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(D, 'letras.ps1'), j, b], check=True)
    d, p, out = open(b, 'rb').read(), 0, []
    for _ in itens:
        w, h = struct.unpack_from('<ii', d, p); m = np.frombuffer(d, np.uint8, w * h * 4, p + 8).reshape(h, w, 4)[:, :, 0] / 255.; p += 8 + w * h * 4; out.append(m)
    return out

def fundo(I):
    """I: versoes por idioma do mesmo recorte -> (fundo sem texto, mascara de texto por idioma)"""
    P = [x.astype(float) for x in I]; U = []
    for x in P:
        if not any(np.abs(x - u).mean() < 1 for u in U): U.append(x)
    X = np.stack(U); pm = np.concatenate([X[..., :3] * X[..., 3:] / 255, X[..., 3:]], -1)
    d = np.abs(pm[:, None] - pm[None]).max(-1); ac = (d < 26).sum(0)          # quantos idiomas concordam
    k = ac.argmax(0); n = ac.max(0); a = X[..., 3]; mi = a.argmin(0)
    claro = a.min(0) < 40; k = np.where(claro, mi, k); ok = claro | (n >= max(3, len(U) - 2))
    y, x = np.indices(k.shape); bg = X[k, y, x].copy(); w = ok.astype(float); v = np.concatenate([bg[..., :3] * bg[..., 3:] / 255, bg[..., 3:]], -1) * w[..., None]
    for r in (1, 2, 4, 8, 16):
        if w.min() > 0: break
        W = blur(w, r); V = np.stack([blur(v[..., c], r) for c in range(4)], -1); f = (w == 0) & (W > .02); v[f] = V[f] / W[f][:, None]; w[f] = 1
    al = np.maximum(v[..., 3:], 1e-6); out = np.concatenate([np.clip(v[..., :3] * 255 / al, 0, 255), v[..., 3:]], -1)
    return out, [np.abs(np.concatenate([p[..., :3] * p[..., 3:] / 255, p[..., 3:]], -1) - v).max(-1) > 45 for p in P]

def caixa(m, a):
    """caixa do texto no eixo inclinado: centro, largura, altura"""
    y, x = np.nonzero(m); t = np.deg2rad(a); c, s = np.cos(t), np.sin(t); u, v = x * c + y * s, -x * s + y * c
    u0, u1, v0, v1 = np.percentile(u, .3), np.percentile(u, 99.7), np.percentile(v, .3), np.percentile(v, 99.7)
    return u0, u1, v0, v1

def pinta(base, m, cor):
    """sobrepoe cor com mascara m (0..1) a base RGBA"""
    A = base[..., 3:] / 255; m = m[..., None]; o = m + A * (1 - m); c = (np.asarray(cor, float) * m + base[..., :3] * A * (1 - m)) / np.maximum(o, 1e-6)
    return np.concatenate([np.where(o > 0, c, base[..., :3]), o * 255], -1)

def desenha(I, linhas, o, mk, px):
    en = I[0].astype(float); bg = en.copy() if o.get('ori') else fundo(I)[0]; H, W = bg.shape[:2]; a = o.get('a', 0); e = o.get('e', 'claro'); t = np.deg2rad(a)
    Yg, Xg = np.indices((H, W)); Z = o.get('z', []); tb = o.get('tb') or Z[0]
    for (x0, x1, y0, y1) in Z:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; U, V = (Xg - cx) * np.cos(t) + (Yg - cy) * np.sin(t), -(Xg - cx) * np.sin(t) + (Yg - cy) * np.cos(t)
        q = (abs(U) <= (x1 - x0) / 2) & (abs(V) <= (y1 - y0) / 2) if a and e in ('carimbo', 'fixo') else (Xg >= x0) & (Xg < x1) & (Yg >= y0) & (Yg < y1)
        bg[q] = np.median(np.concatenate([x[q] for x in I]), 0) if o.get('solido') else 0
    if o.get('borra'):
        r = o['borra']; q = np.zeros((H, W)); b = o.get('bz', tb); q[b[2]:b[3], b[0]:b[1]] = 1; q = blur(q, 2)[..., None]; v = np.concatenate([bg[..., :3] * bg[..., 3:] / 255, bg[..., 3:]], -1)
        v = v * (1 - q) + q * np.stack([blur(v[..., c], r) for c in range(4)], -1); bg = np.concatenate([np.clip(v[..., :3] * 255 / np.maximum(v[..., 3:], 1e-6), 0, 255), v[..., 3:]], -1)
    d = np.concatenate([en[..., :3] * en[..., 3:] / 255 - bg[..., :3] * bg[..., 3:] / 255, en[..., 3:] - bg[..., 3:]], -1); M = [np.abs(d).max(-1) > 45]
    cx, cy = (tb[0] + tb[1]) / 2, (tb[2] + tb[3]) / 2; pad = {'luz': 3, 'plano': 0, 'fixo': 0}.get(e, 2.5 if H < 100 else 4)
    u0, u1, v0, v1 = tb[0] - cx + pad, tb[1] - cx - pad, tb[2] - cy + pad, tb[3] - cy - pad
    n = len(linhas); t = np.deg2rad(a); c, s = np.cos(t), np.sin(t); S = 4
    yy, xx = np.meshgrid((np.arange(H * S) + .5) / S, (np.arange(W * S) + .5) / S, indexing='ij'); u, v = (xx - cx) * c + (yy - cy) * s, -(xx - cx) * s + (yy - cy) * c
    alt = (v1 - v0) / (1 if n == 1 else 1.72); K = .93                       # altura das maiusculas+descendente em em
    T = np.zeros((H * S, W * S))
    for i, m in enumerate(mk):
        q = np.nonzero(m.max(0) > .1)[0]; m = m[:, q[0]:q[-1] + 1]; f = min(alt / K, o.get('s', 99) * 1.) / px; lw = m.shape[1] * f; mw = (u1 - u0) * (1 if n == 1 else .95); g = min(1, mw / lw)
        if g < .74: f *= max(g / .74, .55); lw = m.shape[1] * f; g = min(1, mw / lw)
        lw *= g; r = np.nonzero(m.max(1) > .1)[0]; asc = .2 * px                                         # topo das maiusculas
        l0 = (u0 + u1 - lw) / 2 if n == 1 and o.get('al') != 'e' else (u0 if i == 0 or n == 1 else u1 - lw)
        if n == 2 and lw < .6 * (u1 - u0): l0 += (.12 if i == 0 else -.12) * (u1 - u0)
        if n == 1: top = (v0 + v1) / 2 - (r[0] + r[-1]) / 2 * f
        else: top = (v0 - asc * f) if i == 0 else (v1 - 1.0 * px * f * 1.13)
        X, Y = (u - l0) / (f * g), (v - top) / f; x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int); ok = (x0 >= 0) & (y0 >= 0) & (x0 < m.shape[1]) & (y0 < m.shape[0])
        # media sobre a area do pixel: reduz antes por fator inteiro
        z = np.zeros_like(T); z[ok] = m[y0[ok], x0[ok]]; T = np.maximum(T, z)
    T = T.reshape(H, S, W, S).mean((1, 3)); R = M[0] & (en[..., 3] > 150); lum = en[..., :3].mean(-1); px_ = en[R]
    yy = np.arange(H)[:, None] * c - np.arange(W)[None] * s                                               # linha no eixo inclinado
    if e == 'luz':
        sat = (en[..., :3].max(-1) - en[..., :3].min(-1)) * (en[..., 3] > 120); q = sat >= np.percentile(sat[sat > 0], 88); cor = np.median(en[..., :3][q], 0)
        g = np.clip(blur(dil(T, 1.5), 2) * 1.9, 0, 1); x = pinta(bg, g, cor); return pinta(x, T, (0, 0, 0))
    if e == 'fixo': return pinta(bg, T, o['cor'])
    if e == 'plano':
        q = en[..., 3] > 200; cor = np.median(en[..., :3][q], 0); return pinta(bg, T, cor)
    if e == 'carimbo':
        sat = en[..., :3].max(-1) - en[..., :3].min(-1); q = M[0] & (sat > 140); cor = np.median(en[..., :3][q], 0)
        return pinta(pinta(bg, dil(T, 1.6 if H < 100 else 3.2), (250, 240, 215)), T, cor)
    hi = np.percentile(px_[:, :3].mean(1), 62); lo = np.percentile(px_[:, :3].mean(1), 12); esc = lum < lo + 6; cd = np.median(en[..., :3][R & esc], 0) * .7
    F = R & (lum >= hi); vv = yy[F]; q0, q1 = np.percentile(vv, 3), np.percentile(vv, 97); cor = np.zeros((H, W, 3)); pts = np.linspace(q0, q1, 7); cs = []
    for z in pts:
        w = np.abs(vv - z) <= (q1 - q0) / 8 + .5; cs.append(np.median(en[..., :3][F][w], 0) if w.sum() > 3 else (cs[-1] if cs else np.median(en[..., :3][F], 0)))
    for k in range(3): cor[..., k] = np.interp(yy, pts, [z[k] for z in cs])
    if 'cor' in o: cor = np.asarray(o['cor'], float) * np.clip(1.12 - .5 * (np.indices((H, W))[0] - tb[2]) / (tb[3] - tb[2]), .5, 1.1)[..., None]; cor = np.minimum(cor, 255); cd = o['cd']
    r = 1.6 if H < 80 else 3
    x = pinta(bg, np.clip(blur(dil(T, r), 1.5) * .8, 0, 1), cd); x = pinta(x, np.clip(dil(T, r - .5), 0, 1), cd); return pinta(x, T, cor)

def atlas(a, e):
    I = []
    for k in range(6): d = a.read(e + 2 * k); f, w, h, o = im.info(d); I.append(im.decode(d[o:], w, h))
    return I, im.rects(a.read(e + 1)), d[:o]

def main():
    org, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
    F, B = aot2.Archive(os.path.join(org, 'LINKDATA_REGION_EDEN_EU.BIN')), aot2.Archive(os.path.join(org, 'LINKDATA_REGION_EU.BIN')); PX = 96
    for ed, eu in ((84, 72), (96, 84), (108, 108), (216, 180), (228, 192)):
        if len(sys.argv) > 3 and str(ed) not in sys.argv[3:]: continue
        I, r, _ = atlas(F, ed); J, s, _ = atlas(B, eu); it = []; ch = sorted(C[ed])
        for k in ch:
            o = C[ed][k][1]
            for t in C[ed][k][0].split('|'): it.append(dict(t=t.replace(' ', ' \u2009'), fonte=o.get('f', SER), estilo=1, px=PX))
        mk = letras(it, out); p = 0; N, Q = I[0].copy(), J[0].copy(); us = set(); mos = []
        for k in ch:
            ls = C[ed][k][0].split('|'); o = C[ed][k][1]; m = mk[p:p + len(ls)]; p += len(ls); x, y, w, h = r[k]
            novo = np.clip(np.rint(desenha([i[y:y + h, x:x + w] for i in I], ls, o, m, PX)), 0, 255).astype(np.uint8); N[y:y + h, x:x + w] = novo; mos.append((I[0][y:y + h, x:x + w], novo))
            if k in PAR[ed]:
                X, Y, W, H = s[PAR[ed][k]]; assert (W, H) == (w, h), (ed, k); Q[Y:Y + H, X:X + W] = novo; us.add(k)
                df = np.abs(J[0][Y:Y + H, X:X + W].astype(int) - I[0][y:y + h, x:x + w]).mean()
                if df > 8: print('  par diferente', ed, k, round(df, 1))
        print(ed, 'feitos', len(ch), 'sem par no jogo base', [k for k in ch if k not in us])
        for tag, arq, e, velho, nv in (('F', F, ed, I[0], N), ('B', B, eu, J[0], Q)):
            d = bytearray(arq.read(e)); f, w, h, off = im.info(d); dif = (velho != nv).any(-1); blk = dif.reshape(h // 4, 4, w // 4, 4).any((1, 3)); by, bx = np.nonzero(blk)
            pix = np.stack([nv[4 * y:4 * y + 4, 4 * x:4 * x + 4] for y, x in zip(by, bx)]).reshape(-1, 4, 4); enc = im.encode(pix)
            for q, (y, x) in enumerate(zip(by, bx)): z = off + 16 * (y * (w // 4) + x); d[z:z + 16] = enc[16 * q:16 * q + 16]
            open(os.path.join(out, f'{tag}_{e}.tex'), 'wb').write(d)
        sh = np.full((1600, 1560, 3), 90, np.uint8); X = Y = hh = 0
        for a_, b_ in mos:
            h, w = a_.shape[:2]
            if X + 2 * w + 8 > 1560: X = 0; Y += hh + 4; hh = 0
            for t in (a_, b_):
                al = t[..., 3:] / 255.; sh[Y:Y + h, X:X + w] = t[..., :3] * al + np.array([70, 90, 130]) * (1 - al); X += w + 2
            X += 4; hh = max(hh, h)
        im.png(os.path.join(out, f'folha_{ed}.png'), sh[:Y + hh])
if __name__ == '__main__': main()
