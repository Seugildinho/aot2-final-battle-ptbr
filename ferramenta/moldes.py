# Frases que só mudam no nome: gera traducao/pt_moldes.txt
import json,re
L=json.load(open('traducao/linhas.json',encoding='utf8'))
NOMES={'Shadis':'Sadies','the Merchant Association boss':'o chefe da Associação de Mercadores','Section Commander Hange':'a comandante Hange'}
M=[(re.compile(r"^\(It? looks like you're going to need a little more time before you can further strengthen your relationship with (.+?)\.\.\.\)$"),
    '(Parece que ainda vai levar um tempo até você fortalecer mais sua relação com {}...)')]
o=[]
for n,t,_ in L:
    for r,p in M:
        m=r.match(t)
        if m: o.append(f"{n}|{p.format(NOMES.get(m[1],m[1]))}")
open('traducao/pt_moldes.txt','w',encoding='utf8',newline='\n').write('\n'.join(o)+'\n')
print(len(o),'linhas')
