from lab import *
import pickle
SH=(.03,.07,.09,.12,.16,.22,.33,.45)
def f(i):
    mo,t,ra,g=draw(i); u=710000+i; out=[]
    for w in (CH,VO,BO,EM,NM):
        out.append(one(w,u,ra,mo,t,None,fault=None))
        for s in SH:
            for b in (-1,1): out.append(one(w,u,ra,mo,t,b*s))
    return out
if __name__=='__main__':
    n=int(sys.argv[1]); rows=sum(pool(range(n),f),[]); json.dump(rows,open('a.json','w')); print(len(rows),sum('error' in r for r in rows))
