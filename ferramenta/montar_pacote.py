"""Monta o pacote de instalacao: python montar_pacote.py <originais REGION> <LINKDATA original> <pasta imagens> <saida.dat>
So entram as diferencas (texto em portugues e blocos de imagem redesenhados), nunca trechos do arquivo original."""
import sys, os, json, glob, struct, hashlib, zlib, collections
from multiprocessing import Pool
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import aot2, lotes_base as lb
from aplicar import TAG, OUTROS
K = 24
LK = {'A': '..\\LINKDATA_A.BIN', 'C': '..\\LINKDATA_C.BIN', 'P': '..\\PATCH\\LINKDATA_PATCH_000.BIN'}  # relativo a pasta REGION
def delta(a, b):
    """(0, pos, n) copia do original; (1, bytes) dado novo"""
    ops, novo, ix = [], bytearray(), {}
    for i in range(0, len(a) - K + 1): ix.setdefault(a[i:i + K], i)
    j = 0
    while j < len(b):
        i = j if a[j:j + K] == b[j:j + K] and len(b) - j >= K else ix.get(b[j:j + K]) if len(b) - j >= K else None
        if i is None: novo.append(b[j]); j += 1; continue
        n = K
        while i + n < len(a) and j + n < len(b) and a[i + n] == b[j + n]: n += 1
        if novo: ops.append((1, bytes(novo))); novo = bytearray()
        ops.append((0, i, n)); j += n
    if novo: ops.append((1, bytes(novo)))
    return ops
def delta_img(a, b):
    """imagens: comparacao bloco a bloco, na mesma posicao"""
    off = len(a) % 16 or 0; ops = []; ini = 0; ig = True; cuts = [0] + list(range(off, len(a) + 1, 16))
    for p, q in zip(cuts, cuts[1:]):
        x = a[p:q] == b[p:q]
        if x != ig:
            if p > ini: ops.append((0, ini, p - ini) if ig else (1, b[ini:p]))
            ini, ig = p, x
    ops.append((0, ini, len(a) - ini) if ig else (1, b[ini:])); return ops
def uma(x):
    f, e, path, L, img = x; a = aot2.Archive(path); o = a.read(e)
    if img: n = open(img, 'rb').read(); assert len(n) == len(o); ops = delta_img(o, n)
    else:
        nd = aot2.Node(o)
        for p, s in L: nd.set(tuple(p), s.encode('utf8'))
        n = nd.build(); ops = delta(o, n)
    t = b''.join(o[z[1]:z[1] + z[2]] if z[0] == 0 else z[1] for z in ops); assert t == n, (f, e)
    return f, e, hashlib.sha256(o).digest(), hashlib.sha256(n).digest(), len(n), ops
def main():
    org, lk, imgs, saida = sys.argv[1:5]; cam = {**{f: os.path.join(org, n) for f, n in TAG.items()}, **{f: os.path.join(lk, n[3:].replace('\\', '/')) for f, n in LK.items()}}; NOME = {**TAG, **LK}; src, tr, bad = lb.load(); assert not bad and len(tr) == len(src); txt = {src[k]: v for k, v in tr.items()}; por = collections.defaultdict(list)
    for i, s, b in json.load(open('textos_en.json', encoding='utf8')):
        f, e, p = i.split(':'); e = int(e)
        if (f, e) in OUTROS or not (b == 'en' or e < (12 if f == 'B' else 14)): continue
        r, t = lb.split(s); y = txt.get(t)
        if y is not None and y != t: por[f, e].append((list(map(int, p.split('.'))), r + y))
    J = [(f, e, cam[f], L, None) for (f, e), L in por.items()]
    for p in glob.glob(imgs + '/*/*.tex'): f, e = os.path.basename(p)[:-4].split('_'); J.append((f, int(e), cam[f], None, p))
    J.sort(key=lambda x: (x[0], x[1])); assert len({x[:2] for x in J}) == len(J)
    with Pool(4) as P: R = P.map(uma, J, chunksize=4)
    out = bytearray(); novos = 0
    for f in 'BFACP':
        a = aot2.Archive(cam[f]); nm = NOME[f].encode(); X = [r for r in R if r[0] == f]
        out += struct.pack('<H', len(nm)) + nm + struct.pack('<QII', os.path.getsize(a.path), a.count, len(X))
        for _, e, h0, h1, n, ops in X:
            out += struct.pack('<I', e) + h0 + h1 + struct.pack('<II', n, len(ops))
            for z in ops:
                if z[0] == 0: out += struct.pack('<BII', 0, z[1], z[2])
                else: out += struct.pack('<BI', 1, len(z[1])) + z[1]; novos += len(z[1])
        print(NOME[f], len(X), 'entradas')
    c = zlib.compressobj(9, zlib.DEFLATED, -15); d = c.compress(bytes(out)) + c.flush(); open(saida, 'wb').write(b'AOTPT1\0\0' + struct.pack('<I', len(out)) + d); print('dados novos', novos, 'pacote', len(d))
if __name__ == '__main__': main()
