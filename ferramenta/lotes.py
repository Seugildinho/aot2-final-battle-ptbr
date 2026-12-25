import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lotes_base import *
c = sys.argv[1]
if c == 'montar':
    rows = json.load(open('textos_en.json', encoding='utf8')); seen = {}
    rank = lambda i: next(k for k, p in enumerate(ORD) if i.startswith(p))
    for i, s, b in sorted((r for r in rows if r[2] == 'en'), key=lambda r: rank(r[0])):
        t = split(s)[1]
        if re.search('[A-Za-z]{2}', t) and 'dummy' not in t.lower() and t not in seen: seen[t] = i
    json.dump([[n, t, i] for n, (t, i) in enumerate(seen.items(), 1)], open(W + '/linhas.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
elif c == 'ver':
    feito = load()[1]
    for n, t, i in json.load(open(W + '/linhas.json', encoding='utf8'))[int(sys.argv[2]) - 1:int(sys.argv[3])]:
        if n not in feito: print(f'{n}|' + t.replace('\n', '\\n'))
elif c == 'conferir':
    s, t, bad = load(); print('traduzidas', len(t), 'de', len(s), 'erros', len(bad)); [print(b) for b in bad[:40]]
elif c == 'resumo':
    import itertools
    for g, r in itertools.groupby(json.load(open(W + '/linhas.json', encoding='utf8')), key=lambda x: ':'.join(x[2].split(':')[:2]) if int(x[2].split(':')[1]) < 20 or int(x[2].split(':')[1]) > 1600 and x[2][0] == 'F' or int(x[2].split(':')[1]) > 2399 else x[2][0] + ':batalha'):
        r = list(r); print(g, f'{r[0][0]}-{r[-1][0]}', sum(len(x[1].split()) for x in r), 'palavras')
