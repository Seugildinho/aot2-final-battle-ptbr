"""Lotes: lotes.py montar | ver INI FIM | conferir | resumo"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import aot2
W = 'traducao'
ORD = ['F:0:', 'F:8:', 'F:10:', 'F:3:', 'F:1:', 'F:2:', 'F:13:', 'F:4:', 'F:6:', 'F:7:', 'F:5:', 'B:0:', 'B:8:', 'B:3:', 'B:1:', 'B:2:', 'B:11:', 'B:4:', 'B:6:', 'B:7:', 'B:5:',
       'F:1645:', 'F:1639:', 'F:1651:', 'F:1633:', 'B:2424:', 'B:2418:', 'B:2412:', 'F:1627:', 'B:2400:', 'F:', 'B:']
split = lambda s: re.match(r'(（[^）]*）)?(.*)', s, re.S).groups(default='')
def load():
    tr, bad = {}, []
    src = {x[0]: x[1] for x in json.load(open(W + '/linhas.json', encoding='utf8'))}
    for f in sorted(glob.glob(W + '/pt_*.txt')):
        for ln in open(f, encoding='utf8'):
            ln = ln.rstrip('\n')
            if not ln.strip(): continue
            k, _, t = ln.partition('|')
            if not k.isdigit() or int(k) not in src: bad.append((f, ln[:80], 'id')); continue
            t = src[int(k)] if t == '=' else t.replace('\\n', '\n')
            try: aot2.check(src[int(k)], t); tr[int(k)] = t
            except ValueError as e: bad.append((f, k, str(e)[:220]))
    return src, tr, bad
