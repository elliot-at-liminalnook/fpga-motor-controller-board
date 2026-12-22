from lab import *
# other forms of the fault, each on 24 machines. own seeds
FORM={'rot60':dict(js=dict(w_rot=math.pi/3)),'rot-60':dict(js=dict(w_rot=-math.pi/3)),'d axis':dict(js=dict(w_rot=-math.pi/2)),'stub':dict(js=dict(w_stub=1)),'stub no wire':dict(js=dict(w_stub=1),wire=False)}
def f(i):
    mo,t,ra,g=draw(i); u=740000+i; out=[]
    for w in (BO,NM,EM):
        o,r0,_=one(w,u,ra,mo,t,None,fault=None,keep=True); o['form']='stop'; out.append(o)
        def go(form,s,**k):
            o,r,_=one(w,u,ra,mo,t,s,keep=True,**k); o['form']=form; n=min(len(r0.tr['t']),len(r.tr['t'])); o['apart']=400*float(np.abs(r.tr['q'][:n,0]-r0.tr['q'][:n,0]).max()); out.append(o)
        for n,k in FORM.items():
            for s in (-.2,.3): go(n,s,**k)
        for sc in (0.0001,.5,-1.,1.5): go('scale %g'%sc,1,js=dict(w_scale=sc))
        for e in (30,60,90,150): 
            for b in (-1,1): go('angle jump',b*math.radians(e)/7,fault='enc_jump')
        go('one current sensor stuck at zero',None,fault='phase_sensor'); go('angle sensor frozen',None,fault='enc_freeze')
    return out
if __name__=='__main__':
    rows=sum(pool(range(int(sys.argv[1])),f,4),[]); json.dump(rows,open('d.json','w'))
    for fo in dict.fromkeys(r['form'] for r in rows):
        for w in (BO,NM,EM):
            z=[r for r in rows if r['form']==fo and r['way']==w]; o=sorted(r['own'] for r in z if r['own'] is not None and r['own']>=0); print(fo,'|',w,len(z),'own',len(o),'slowest',round(o[-1],2) if o else None,'past %.0f'%max(r['past'] for r in z),'apart %.0f'%max(r.get('apart',0) for r in z))
