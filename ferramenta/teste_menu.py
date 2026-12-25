"""Teste do menu: python teste_menu.py aplicar|restaurar|conferir <pasta REGION>"""
import sys, os, shutil, hashlib, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aot2
FILES = ('LINKDATA_REGION_EU.BIN', 'LINKDATA_REGION_EDEN_EU.BIN')
TXT = {'Story Mode': 'Modo História (ã õ Ã Õ)', 'Another Mode': 'Outro Modo: Missões',
       'Character Episode Mode': 'Episódios de Personagem', 'Territory Recovery Mode': 'Recuperação de Território',
       'Gallery': 'Galeria: coleções', 'Options': 'Opções (ã õ ç)', 'Load': 'Carregar', 'Save': 'Salvar',
       'YES': 'SIM', 'NO': 'NÃO', 'Main Menu': 'Menu Principal', 'Display Area Size': 'Dimensão da Área de Exibição',
       'Sound Effect Volume': 'Volume dos Efeitos (ã õ)', 'Offline Play': 'Jogar sem Conexão', 'Online Play': 'Jogar em Conexão'}
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while b := f.read(1 << 22): h.update(b)
    return h.hexdigest()
def running():
    o = subprocess.run(['tasklist'], capture_output=True).stdout.decode('latin1').upper()
    return 'AOT2_' in o
if __name__ == '__main__':
    cmd, reg = sys.argv[1], sys.argv[2]; bk = os.path.join(reg, '_backup_ptbr')
    if cmd != 'conferir' and running(): sys.exit('Feche o jogo antes.')
    if cmd == 'aplicar':
        os.makedirs(bk, exist_ok=True)
        for n in FILES:
            src, b = os.path.join(reg, n), os.path.join(bk, n)
            if os.path.exists(b): sys.exit('Ja existe backup. Restaure primeiro.')
            shutil.copyfile(src, b + '.tmp')
            if sha(src) != sha(b + '.tmp'): sys.exit('Backup com defeito; nada foi alterado.')
            os.rename(b + '.tmp', b)
        for n in FILES:
            a = aot2.Archive(os.path.join(reg, n)); t = aot2.Table(a.read(0)); k = 0
            for s, _ in t.parts.values():
                for i, x in enumerate(s or []):
                    y = TXT.get(x.decode('utf8'))
                    if y: aot2.check(x.decode(), y); s[i] = y.encode('utf8'); k += 1
            a.append(0, t.build()); print(n, 'frases trocadas:', k)
    elif cmd == 'restaurar':
        for n in FILES:
            b = os.path.join(bk, n); shutil.copyfile(b, os.path.join(reg, n))
            if sha(b) != sha(os.path.join(reg, n)): sys.exit('Falha ao restaurar ' + n)
            os.remove(b)
        os.rmdir(bk); print('Original restaurado.')
    elif cmd == 'conferir':
        for n in FILES:
            a, o = aot2.Archive(os.path.join(reg, n)), aot2.Archive(os.path.join(bk, n))
            assert a.count == o.count and a.entries[1:] == o.entries[1:]
            size = os.path.getsize(o.path); tab = 16 + 16 * o.count
            with open(a.path, 'rb') as f, open(o.path, 'rb') as g:
                x, y = f.read(tab), g.read(tab); assert x[:16] == y[:16] and x[32:] == y[32:]
                while y := g.read(1 << 22): assert f.read(len(y)) == y
            t, u = aot2.Table(a.read(0)), aot2.Table(o.read(0))
            dif = [(p.decode(), q.decode()) for (s, _), (v, _) in zip(u.parts.values(), t.parts.values()) for p, q in zip(s, v) if p != q]
            assert all(TXT[p] == q for p, q in dif); print(n, 'ok; diferencas:', len(dif), '; dados originais intactos; +', os.path.getsize(a.path) - size, 'bytes')
