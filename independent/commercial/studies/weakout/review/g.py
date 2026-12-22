from lab import *
from independent.commercial.studies.weakout import stops as T
# healthy bench: their monitor at noise between the study's 0.6 and 4.7 codes; and moteus rules with hot copper / a wrong inductance. own machines
def f(i):
    out=[]
    for no in ():
        for w in (EM,NM):
            hit=0
            for wk in ('eased','steps','eased, high speed','steps, high speed'):
                c=T.case(w,'confirmation',770000+i,wk); c['joint']['sense']['noise_codes']=no; r=T.run(c); hit|=r.get('mon_why',0)
            out.append(['noise %g'%no,w,hit])
    for nm,ch,w in [(a,b,w) for a,b in (('as is',{}),('copper +20%',dict(r=1.2)),('copper +40%',dict(r=1.4)),('L -30%',dict(l=.7))) for w in (BO,NM,EM) if not (w==BO and a in ('as is','copper +40%','L -30%'))]:
        hit=set()
        for wk in T.WORKS:
            if 'weakening' in wk: continue
            c=T.case(w,'confirmation',770000+i,wk); m=c['joint']['motor']; cf=c['joint']['config']; 
            # program keeps the settings of the unchanged motor
            R0=m['r_ohm']+.005; L0=m['l_h']; m['r_ohm']*=ch.get('r',1); m['l_h']*=ch.get('l',1)
            cf['r_err']=(1+cf.get('r_err',0))*R0/(m['r_ohm']+.005)-1; cf['l_err']=(1+cf.get('l_err',0))*L0/m['l_h']-1
            q=T.run(c); hit.add(q.get('mon_why') or q.get('fault'))
        out.append([nm,w,sorted(x for x in hit if x)])
    return out
if __name__=='__main__':
    T.rig(); rows=sum(pool(range(20),f,4),[]); json.dump(rows,open('g.json','w'))
    for k in dict.fromkeys((r[0],r[1]) for r in rows):
        z=[r[2] for r in rows if (r[0],r[1])==k]; print(k,len(z),'stopped',sum(bool(x) for x in z),{str(x):z.count(x) for x in z})
