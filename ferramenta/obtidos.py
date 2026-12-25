"""Traduz as linhas 'Obtained skill ...' com os nomes ja traduzidos."""
import json, re, sys
sys.path.insert(0, 'ferramenta'); import lotes_base as lb
s, t, _ = lb.load(); nome = {s[k].lower().replace('-', ' '): v for k, v in t.items()}
K = {'skill': 'Habilidade obtida', 'gesture': 'Gesto obtido', 'regiment administration': 'Administração da tropa obtida', 'policy': 'Política obtida', 'military buildup': 'Reforço militar obtido'}
o, f = [], []
for n, x in s.items():
    m = re.fullmatch(r'Obtained ([a-z ]+?) "(.*?)\.?"\.?', x)
    if not m or n in t and 'Obtained' in x and t[n] == x: continue
    v = nome.get(m[2].lower().replace('-', ' ')) or nome.get(m[2].lower().replace('-', ' ') + '.')
    if v and m[1] in K: o.append(f'{n}|{K[m[1]]}: "{v}".')
    else: f.append((n, x))
open('traducao/pt_obtidos.txt', 'w', encoding='utf8').write('\n'.join(o) + '\n'); print(len(o), 'faltam', f)
