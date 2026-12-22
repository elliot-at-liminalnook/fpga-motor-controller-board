from lab import *
# healthy machines, bumped: does the rule stop them? 40 machines, own seeds
def f(i):
    mo,t,ra,g=draw(i); u=720000+i; out=[]
    for n,d in ((50,.05),(100,.02),(150,.01),(200,.005),(400,.002)):
        sgn=(-1,1)[int(g.integers(2))]; pu=dict(t=t-.02,dur=d,n=n*1.0,angle=sgn*math.pi/2)
        for w in (CH,BO,NM,EM):
            r=one(w,u,ra,mo,t,None,fault='none',push=pu,supx=dict(watch_only=1)); r['push']=(n,d); out.append(r)
    return out
if __name__=='__main__':
    rows=sum(pool(range(int(sys.argv[1])),f,int(sys.argv[2])),[]); json.dump(rows,open('b.json','w'))
    print(sum('error' in r for r in rows),'errors',[r for r in rows if 'error' in r][:2])
    for p in sorted({tuple(r['push']) for r in rows if 'push' in r}):
        for w in (CH,BO,NM,EM):
            z=[r for r in rows if r['way']==w and tuple(r.get('push',()))==p and 'error' not in r]; print(p,w,len(z),'own stop',sum(r['own'] is not None and (r['ended'] is None or r['own']<=r['ended']) for r in z),'why',{k:sum(r['why']==k for r in z) for k in {r['why'] for r in z}},'codes',{str(k):sum(str(r['mon'] or r['code'])==str(k) for r in z) for k in {str(r['mon'] or r['code']) for r in z}})
