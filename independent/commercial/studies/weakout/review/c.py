from lab import *
# worst share: fine scan on moving joints. own seeds
def f(i):
    mo,t,ra,g=draw(3*i+1 if i%4 else 3*i); u=730000+i; out=[]
    sh=[round(-.30+.01*k,2) for k in range(33)] if mo=='lower' else [round(.0+.01*k,2) for k in range(1,31)]
    for w in (BO,NM):
        o,r,c=one(w,u,ra,mo,t,None,fault=None,keep=True); out.append(o); T0=r.tr
        for s in sh:
            if s==0: continue
            o,r,c=one(w,u,ra,mo,t,s,keep=True)
            if 'error' not in o:
                n=min(len(T0['t']),len(r.tr['t'])); o['apart']=400*float(np.abs(r.tr['q'][:n,0]-T0['q'][:n,0]).max())
            out.append(o)
    return out
if __name__=='__main__':
    rows=sum(pool(range(int(sys.argv[1])),f,4),[]); json.dump(rows,open('c.json','w')); print(len(rows))
