"""Recorta os letreiros em ingles das telas: python letreiros_extrair.py <pasta LINKDATA original> <unicos.pkl>"""
import sys,struct,pickle,hashlib;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import aot2,telas,imagem as im,numpy as np
from concurrent.futures import ProcessPoolExecutor as X
R=sys.argv[1].rstrip('/')+'/'
def crop(k,q,P):
    o,u0,v0,u1,v1,u2,v2,w,h=k.rec[q]
    f=struct.unpack_from('<8f',k.d,64+56*q+4);xs,ys=f[0::2],f[1::2]
    x0,x1,y0,y1=[int(round(v)) for v in(min(xs)*w,max(xs)*w,min(ys)*h,max(ys)*h)]
    return (x0,y0,x1,y1),P[o][y0:y1,x0:x1]
def um(t):
    n,ini,P=t;a=aot2.Archive(R+n);out=[]
    try:
        d=a.read(ini+P)
        if d[:4]!=b'TLSK': return []
        k=telas.Kslt(d);I={o:k.imagem(o) for o in k.pag};O=[]
        for p in(24,26,27,30):
            if a.entries[ini+p][1]:
                e=a.read(ini+p)
                if e[:4]==b'TLSK': j=telas.Kslt(e);J={o:j.imagem(o) for o in j.pag};O.append({m:crop(j,q,J)[1] for q,m in enumerate(j.nomes)})
        for q,m in enumerate(k.nomes):
            r,c=crop(k,q,I);dif=any(m in o and (o[m].shape!=c.shape or np.abs(o[m].astype(int)-c).mean()>.5) for o in O);out.append((n,ini+P,m,k.off[q],r,c,dif or P==23,any(m in o for o in O)))
    except Exception as e: out.append((n,ini,'ERRO '+repr(e),0,(0,0,0,0),None,False,False))
    return out
if __name__=='__main__':
    T=[]
    for n in('LINKDATA_A.BIN','LINKDATA_C.BIN','PATCH/LINKDATA_PATCH_000.BIN'):
        a=aot2.Archive(R+n)
        with open(a.path,'rb') as f:
            for i,(o,c,u) in enumerate(a.entries):
                if c>4 and not u:
                    f.seek(o*a.align)
                    if f.read(4)==b'LCSK' and i+21<len(a.entries) and 1: T+=[(n,i,p) for p in (21,23) if a.entries[i+p][1]]
    T.sort(key=lambda t:t[2])
    with X(6) as x: L=[r for s in x.map(um,T,chunksize=2) for r in s]
    g={}
    for r in L:
        if r[6]: g.setdefault((r[5].shape,hashlib.md5(r[5].tobytes()).digest()),[]).append(r)
    U=list(g.values()); assert len(U)==445,len(U)
    X2={}
    for n in ('cmd_infe_sel','cmd_infe_sel_fog','cmd_sm_infe','win_onl_result_greengroup','win_onl_result_purplegroup'): X2[n]=[r for r in L if r[2]==n and not r[6]]
    U+=X2.values(); a=aot2.Archive(R+'LINKDATA_A.BIN')
    for e,q in ((10763,(48,4,552,208)),(8977,(388,0,448,32))):  # atlas comuns: RANK UP e New
        d=a.read(e);f,w,h,o=im.info(d);U.append([('LINKDATA_A.BIN',e,'atlas',None,q,im.decode(d[o:o+w*h],w,h)[q[1]:q[3],q[0]:q[2]],True,False)])
    pickle.dump(U,open(sys.argv[2],'wb'));print(len(U),'imagens',sum(map(len,U)),'lugares',[len(u) for u in U[445:]])
