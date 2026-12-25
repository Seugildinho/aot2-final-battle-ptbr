import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aot2
R = sys.argv[1]; bad = ok = 0
for n in ('LINKDATA_REGION_EU.BIN', 'LINKDATA_REGION_EDEN_EU.BIN'):
    a = aot2.Archive(os.path.join(R, n)); texts = 0
    for i, (o, c, u) in enumerate(a.entries):
        if not c or not 0 < u < 1_000_000: continue
        d = a.read(i)
        if d[:4] in (b'GT1G', b'HWYX'): continue
        assert aot2.decompress(aot2.compress(d), len(d)) == d
        try: t = aot2.Table(d)
        except (ValueError, IndexError): continue
        if not any(p[0] for p in t.parts.values()): continue
        texts += 1
        if t.build() == d: ok += 1
        else: bad += 1; print('DIFERENTE', n, i, len(d), len(t.build()))
        if i == 0: print(n, 'entrada 0 secoes', [len(p[0]) if p[0] else None for p in t.parts.values()])
    print(n, 'tabelas', texts)
aot2.check('[h]a[/] %d', '%d [h]b[/]')
try: aot2.check('[h]a[/]', 'a'); print('FALHA: check aceitou'); bad += 1
except ValueError: pass
print('identicas', ok, 'diferentes', bad); sys.exit(bool(bad))
