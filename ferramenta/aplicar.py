"""python aplicar.py aplicar|restaurar <pasta REGION>  -- grava a traducao a partir dos originais"""
import sys, os, json, shutil, collections, multiprocessing
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import aot2, lotes_base as lb
from teste_menu import sha, running, FILES
TAG = {'B': FILES[0], 'F': FILES[1]}
OUTROS = {('B', e) for e in (47, 71, 1772, 1787, 1788, 1789, 1801, 1828)}  # de outros idiomas, detectadas como ingles por engano
def gravar(a):
    f, n, reg, bk, por, txt = a
    novo = os.path.join(reg, n + '.novo'); shutil.copyfile(os.path.join(bk, n), novo)
    a = aot2.Archive(novo); cont = ent = 0; ult = {}
    for (g, e), L in sorted(por.items()):
        if g != f: continue
        node = aot2.Node(a.read(e)); k = 0
        for p, s in L:
            rot, t = lb.split(s); y = txt.get(t)
            if y is not None and y != t: node.set(p, (rot + y).encode('utf8')); k += 1
        if k: d = node.build(); a.append(e, d); ult[e] = d; cont += k; ent += 1
    c, o = aot2.Archive(novo), aot2.Archive(os.path.join(bk, n))
    assert all(c.read(e) == d for e, d in ult.items())
    assert all(c.entries[e] == o.entries[e] for e in range(o.count) if e not in ult)
    os.replace(novo, os.path.join(reg, n)); return f'{n}: {cont} linhas gravadas em {ent} tabelas {sorted(ult)}'

def main():
    cmd, reg = sys.argv[1], sys.argv[2]; bk = os.path.join(reg, '_backup_ptbr')
    if running(): sys.exit('Feche o jogo antes.')
    if cmd == 'restaurar':
        for n in FILES:
            shutil.copyfile(os.path.join(bk, n), os.path.join(reg, n))
            if sha(os.path.join(bk, n)) != sha(os.path.join(reg, n)): sys.exit('Falha ao restaurar ' + n)
        print('Original restaurado (backup mantido).'); return
    for n in FILES:
        if not os.path.exists(os.path.join(bk, n)): sys.exit('Falta o backup de ' + n)
    src, tr, bad = lb.load()
    if bad: sys.exit('Ha %d erros nas traducoes; nada foi gravado.' % len(bad))
    txt = {src[k]: v for k, v in tr.items()}
    por = collections.defaultdict(list)
    for i, s, b in json.load(open('textos_en.json', encoding='utf8')):
        f, e, p = i.split(':')
        if (f, int(e)) in OUTROS: continue
        if b == 'en' or int(e) < (12 if f == 'B' else 14): por[f, int(e)].append((tuple(map(int, p.split('.'))), s))
    with multiprocessing.Pool(2) as p: r = p.map(gravar, [(f, n, reg, bk, dict(por), txt) for f, n in TAG.items()])
    print('\n'.join(r)); assert len(r) == 2
if __name__ == '__main__': main()
