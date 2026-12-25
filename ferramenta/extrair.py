"""Extrai todas as linhas em ingles: python extrair.py <pasta com originais> <saida.json>"""
import sys, os, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aot2
KEY = {'en': r"\b(the|you|and|is|to|of|this)\b", 'fr': r'\b(les|vous|est|une|je|pas|le)\b', 'de': r'\b(der|die|und|ist|nicht|ich)\b', 'it': r'\b(che|di|il|non|sono|per)\b', 'es': r'\b(que|los|el|una|está|por)\b'}
out, stat, unk = [], collections.Counter(), []
for tag, n in (('B', 'LINKDATA_REGION_EU.BIN'), ('F', 'LINKDATA_REGION_EDEN_EU.BIN')):
    a = aot2.Archive(os.path.join(sys.argv[1], n))
    for i, (o, c, u) in enumerate(a.entries):
        if not c or u > 1_000_000: continue
        d = a.read(i)
        if d[:4] in (b'GT1G', b'HWYX'): continue
        t = aot2.Node(d); assert t.build() == d, (n, i)
        L = [(p, s.decode('utf8', 'replace')) for p, s in t.lines() if s]
        if not L:
            if re.search(rb'[A-Za-z ]{20,}', d): unk.append((n, i, len(d)))
            continue
        j = ' '.join(s for _, s in L); sc = {k: len(re.findall(v, j, re.I)) for k, v in KEY.items()}; b = max(sc, key=sc.get)
        if not sc[b]: b = '?'
        stat[tag + b] += 1
        if b in ('en', '?'): out += [[f'{tag}:{i}:' + '.'.join(map(str, p)), s, b] for p, s in L]
json.dump(out, open(sys.argv[2], 'w', encoding='utf8'), ensure_ascii=False, indent=0)
en = [x for x in out if x[2] == 'en' and re.search('[A-Za-z]{2}', x[1]) and 'dummy' not in x[1]]; uq = {x[1] for x in en}
strip = {re.sub(r'^（[^）]*）', '', s) for s in uq}
print(dict(stat), 'nao lidos', unk[:10]); print('linhas', len(en), 'unicas', len(uq), 'sem rotulo', len(strip), 'palavras', sum(len(s.split()) for s in strip))
