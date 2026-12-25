"""Leitura e gravacao dos textos de Attack on Titan 2 (arquivos LINKDATA)."""
import os, re, struct, zlib

MAGIC, CHUNK = 0x00077DF9, 32768
CODES = re.compile(r'\[[^\]\n]{1,40}\]|%[0-9]*[a-z]')

class Archive:
    def __init__(self, path):
        self.path = path
        with open(path, 'rb') as f:
            magic, self.count, self.align, _ = struct.unpack('<4I', f.read(16))
            if magic != MAGIC: raise ValueError('nao e um arquivo LINKDATA: ' + path)
            raw = f.read(16 * self.count)
        self.entries = [struct.unpack_from('<QII', raw, 16 * i) for i in range(self.count)]

    def read(self, i):
        off, csize, usize = self.entries[i]
        with open(self.path, 'rb') as f:
            f.seek(off * self.align); d = f.read(csize)
        return decompress(d, usize) if usize else d

    def append(self, i, data):
        """Anexa a nova versao da entrada i ao fim e atualiza o indice."""
        c = compress(data)
        with open(self.path, 'r+b') as f:
            f.seek(0, 2); end = f.tell(); start = -(-end // self.align) * self.align
            f.write(b'\0' * (start - end) + c + b'\0' * (-len(c) % self.align))
            f.flush(); os.fsync(f.fileno())
            e = (start // self.align, len(c), len(data))
            f.seek(16 + 16 * i); f.write(struct.pack('<QII', *e))
        self.entries[i] = e

def decompress(d, usize):
    if struct.unpack_from('<I', d, 0)[0] != usize: raise ValueError('tamanho inesperado')
    out, pos = bytearray(), 4
    while len(out) < usize:
        n = struct.unpack_from('<I', d, pos)[0]
        out += zlib.decompress(d[pos + 4:pos + 4 + n]); pos += 4 + n
    return bytes(out)

def compress(data):
    out = [struct.pack('<I', len(data))]
    for p in range(0, len(data), CHUNK):
        z = zlib.compress(data[p:p + CHUNK], 9); out += [struct.pack('<I', len(z)), z]
    return b''.join(out) + b'\0\0\0\0'

def _section(d, o):
    n = struct.unpack_from('<I', d, o)[0]; base = 4 + 8 * n; pos = base; out = []
    if not n or o + base > len(d): return None
    for k in range(n):
        a, l = struct.unpack_from('<II', d, o + 4 + 8 * k)
        if a != pos or not l or o + a + l > len(d) or d[o + a + l - 1]: return None
        out.append(d[o + a:o + a + l - 1]); pos += l
    return out, o + pos

def _pack(strings):
    pos = 4 + 8 * len(strings); idx = [struct.pack('<I', len(strings))]
    for s in strings: idx.append(struct.pack('<II', pos, len(s) + 1)); pos += len(s) + 1
    return b''.join(idx) + b''.join(s + b'\0' for s in strings)

class Table:
    """Tabela com varias secoes; secoes que nao sao texto passam intactas."""
    def __init__(self, d):
        n = struct.unpack_from('<I', d, 0)[0]
        if not 0 < n < 64 or 4 + 4 * n > len(d): raise ValueError('nao e tabela')
        self.off = struct.unpack_from('<%dI' % n, d, 4)
        real = sorted({o for o in self.off if o}); self.head = d[:real[0]]
        self.parts = {}
        for o, end in zip(real, real[1:] + [len(d)]):
            raw = d[o:end]; s = _section(raw, 0) if len(raw) >= 4 else None
            self.parts[o] = [s[0], raw[s[1]:]] if s else [None, raw]

    def strings(self, sec):
        o = self.off[sec]; return self.parts[o][0] if o else None

    def build(self):
        out, new = bytearray(self.head), {}
        for o, (s, rest) in self.parts.items():
            new[o] = len(out)
            if s is None: out += rest; continue
            body = _pack(s); out += body
            if any(rest): out += rest
            else: out += b'\0' * (-len(out) % 16)
        n = len(self.off)
        struct.pack_into('<%dI' % n, out, 4, *[new.get(o, 0) for o in self.off])
        return bytes(out)

def check(src, dst):
    a, b = sorted(CODES.findall(src)), sorted(CODES.findall(dst))
    if a != b: raise ValueError('codigos diferentes: %r -> %r' % (src, dst))

class Node:
    """Le qualquer container de texto (lista, tabela, banco aninhado) e regrava igual."""
    def __init__(self, d, depth=0):
        self.raw, self.kind, self.kids, self.strs = d, 'raw', [], None
        if len(d) < 8 or depth > 5: return
        try: s = _section(d, 0)
        except struct.error: s = None
        if s and not any(d[s[1]:]):
            self.kind, self.strs, self.pad = 'list', s[0], len(d) - s[1]; return
        n = struct.unpack_from('<I', d, 0)[0]
        if not 0 < n < 5000: return
        if 4 + 8 * n <= len(d):
            p = [struct.unpack_from('<II', d, 4 + 8 * k) for k in range(n)]; pos = 4 + 8 * n
            for a, l in p:
                if a != -(-pos // 4) * 4 or a + l > len(d) or any(d[pos:a]): break
                pos = a + l
            else:
                self.kind, self.tail = 'bank', d[pos:]
                if not any(self.tail) and len(self.tail) < 16:
                    self.kids = [Node(d[a:a + l], depth + 1) for a, l in p]; return
                self.kind = 'raw'
        if n < 64:
            try: t = Table(d)
            except (ValueError, IndexError, struct.error): return
            if any(p[0] for p in t.parts.values()) and t.build() == d: self.kind, self.table = 'table', t

    def lines(self, path=()):
        if self.kind == 'list':
            for i, s in enumerate(self.strs): yield path + (i,), s
        elif self.kind == 'table':
            for j, (s, _) in enumerate(self.table.parts.values()):
                for i, x in enumerate(s or []): yield path + (j, i), x
        for k, c in enumerate(self.kids): yield from c.lines(path + (k,))

    def set(self, path, b):
        if self.kind == 'list': self.strs[path[0]] = b
        elif self.kind == 'table': list(self.table.parts.values())[path[0]][0][path[1]] = b
        else: self.kids[path[0]].set(path[1:], b)

    def build(self):
        if self.kind == 'raw': return self.raw
        if self.kind == 'table': return self.table.build()
        if self.kind == 'list':
            b = _pack(self.strs)
            return b + b'\0' * (self.pad if self.strs == _section(self.raw, 0)[0] else (-len(b) % 16 if self.pad else 0))
        idx, body, pos = [struct.pack('<I', len(self.kids))], bytearray(), 4 + 8 * len(self.kids)
        for c in self.kids:
            z = -pos % 4; body += b'\0' * z; pos += z; b = c.build()
            idx.append(struct.pack('<II', pos, len(b))); body += b; pos += len(b)
        return b''.join(idx) + bytes(body) + self.tail
