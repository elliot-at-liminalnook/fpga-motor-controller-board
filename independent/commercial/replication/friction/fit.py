"""Error of output torque inferred from motor current, before/after friction fits, on public recordings.
Run: ../../bin/light python3 -I fit.py servo|ergocub   (writes fit_<which>.json)
Every fit is made on training recordings only; errors are on recordings the fit never saw."""
import sys, os, json, zipfile, glob
import numpy as np
from scipy.signal import savgol_filter
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
RAW=os.path.join(HERE,'../../data/raw/mechanics')
G=9.81; V0=0.02           # V0: speed (rad/s) over which the friction sign is smoothed
VS=(0.03,0.05,0.1,0.2)   # capped: above ~0.2 rad/s the Stribeck term is collinear with viscous drag
Z0=(0.002,0.005,0.01,0.02,0.05)  # Stribeck speed, pre-slide travel (rad)

def play(q,z0):
    """Pre-sliding state (-1..1): spring that yields after z0 of travel; remembers direction at rest."""
    z=np.empty(len(q)); s=0.; p=q[0]
    for k,x in enumerate(q):
        s=min(1.,max(-1.,s+(x-p)/z0)); p=x; z[k]=s
    return z

def feats(r,kind,vs,z0):
    i,v,a=r['i'],r['v'],r['a']; s=np.tanh(v/V0)
    base=[i,-a]
    if kind=='none': return np.c_[tuple(base)]
    if kind=='cv': return np.c_[tuple(base+[-s,-v])]
    if kind=='load_stribeck': d=s
    if kind=='memory': d=r['z'][z0]
    return np.c_[tuple(base+[-d,-v,-d*np.abs(i),-d*np.exp(-np.abs(v)/vs)])]

def fit(train,kind):
    best=None
    for vs in (VS if kind in('load_stribeck','memory') else (1.,)):
        for z0 in (Z0 if kind=='memory' else (None,)):
            A=np.vstack([feats(r,kind,vs,z0) for r in train]); y=np.concatenate([r['tau'] for r in train])
            c,*_=np.linalg.lstsq(A,y,rcond=None); e=float(np.mean((A@c-y)**2))
            if best is None or e<best[0]: best=(e,c,vs,z0)
    return best[1:]

def score(test,pred):
    e=np.concatenate([p-r['tau'] for p,r in zip(pred,test)]); y=np.concatenate([r['tau'] for r in test])
    v=np.concatenate([r['v'] for r in test]); mv=np.abs(v)>0.1
    per=np.array([np.mean((p-r['tau'])**2) for p,r in zip(pred,test)]); w=np.array([len(p) for p in pred])
    rng=np.random.default_rng(1); b=[]
    for _ in range(400):
        k=rng.integers(0,len(per),len(per)); b.append(np.sqrt(np.sum(per[k]*w[k])/np.sum(w[k])))
    f=lambda x: float(np.sqrt(np.mean(x**2))) if len(x) else None
    return dict(rms=f(e),rms_ci95_over_recordings=[float(x) for x in np.percentile(b,[2.5,97.5])],
        rms_moving=f(e[mv]),rms_slow=f(e[~mv]),p95=float(np.percentile(np.abs(e),95)),load_rms=f(y),load_max=float(np.abs(y).max()),
        pct_of_load_rms=100*f(e)/f(y),n_rec=len(test),n=len(e))

def study(train,test):
    out={}; cm=fit(train,'memory'); K=float(cm[0][0])
    cl=fit(train,'load_stribeck')
    out['K_Nm_per_A']=K
    J=float(cm[0][1])                      # rotor inertia is not friction: compensate it everywhere
    g=np.vstack([np.c_[r['i']] for r in train]); y=np.concatenate([r['tau']+J*r['a'] for r in train])
    gain=float((g[:,0]@y)/(g[:,0]@g[:,0])); out['best_gain_Nm_per_A']=gain
    out['before_ideal_constant']=score(test,[K*r['i']-J*r['a'] for r in test])
    out['before_best_single_constant']=score(test,[gain*r['i']-J*r['a'] for r in test])
    for k,n in (('cv','after_coulomb_viscous'),('load_stribeck','after_load_stribeck'),('memory','after_load_stribeck_memory')):
        c,vs,z0=fit(train,k) if k!='memory' else cm
        out[n]=score(test,[feats(r,k,vs,z0)@c for r in test]); out[n]['coef']=[float(x) for x in c]; out[n]['vs_z0']=[vs,z0]
    for k in out:
        if isinstance(out[k],dict): out[k]['rms_as_current_mA']=1e3*out[k]['rms']/K
    out['mean_abs_current_A']=float(np.mean(np.abs(np.concatenate([r['i'] for r in test]))))
    return out

def servo(lag=0,slow=False):
    z=zipfile.ZipFile(RAW+'/dxl-bench/servo_bench_logs.zip'); recs={}
    for n in sorted(z.namelist()):
        if '_processed/' not in n or not n.endswith('.json'): continue
        j=json.loads(z.read(n)); E=j['entries']; en=np.array([e['torque_enable'] for e in E])
        if j['trajectory']=='nothing' or len(E)<100: continue
        f=lambda k:np.array([e[k] for e in E],float); q=f('position'); i=f('load'); dt=j['dt']
        sg=lambda x,d:savgol_filter(x,21,3,deriv=d,delta=dt); qs=sg(q,0); v=sg(q,1); a=sg(q,2)
        if slow and j['trajectory'] not in ('up_and_down','half_sine'): continue
        i=np.roll(i,-lag)                                     # lag>0: current register reported late
        m,l,ma=j['mass'],j['length'],j['arm-mass']
        tau=(m*l+ma*l/2)*G*np.sin(qs)+(m*l*l+ma*l*l/3)*a      # pendulum: gravity + inertia = output torque
        ok=en.copy(); ok[:20]=False; ok[-20:]=False
        off=np.flatnonzero(~en)
        if len(off): ok[max(0,off[0]-12):]=False
        if ok.sum()<100: continue
        zz={k:play(q,k) for k in Z0}
        recs.setdefault(j['motor'],[]).append(dict(i=sg(i,0)[ok],v=v[ok],a=a[ok],tau=tau[ok],z={k:zz[k][ok] for k in Z0},l=l,m=m))
    out={}
    for mot,R in recs.items():
        tr=[r for r in R if r['l']!=0.15]; te=[r for r in R if r['l']==0.15]
        out[mot]=study(tr,te); out[mot]['n_train']=len(tr)
    return out

def ergocub():
    from safeload import load
    R={}
    for p in sorted(glob.glob(RAW+'/ergocub/*.pickle')):
        d=load(p); n=os.path.basename(p); joint=n[:10].rstrip('_'); 
        sgn=np.sign(np.polyfit(d['s'][::50],d['theta'][::50],1)[0])
        for c in np.unique(d['chunks']):
            m=np.flatnonzero(d['chunks']==c)[::10]
            if len(m)<100: continue
            q=d['s'][m]
            R.setdefault(joint,[]).append(dict(i=sgn*d['im_filtered'][m],v=d['ds'][m],a=d['dds'][m],tau=d['tauj'][m],z={k:play(q,k) for k in Z0},ramp='ramp' in n))
    out={}
    for a,b in (('l_hip_roll','r_hip_roll'),('r_hip_roll','l_hip_roll')):
        out[f'{b} | fitted on {a}']=study(R[a],R[b])                       # another physical joint
    for a in ('l_hip_roll','r_hip_roll'):
        out[f'{a} | same joint, odd->even recordings']=study(R[a][::2],R[a][1::2])
    # Hip yaw carries almost no load, so the current itself is friction (plus rotor inertia); work in amperes.
    for a in ('l_hip_yaw','r_hip_yaw'):
        o={}
        for name,tr,te in (('odd->even',R[a][::2],R[a][1::2]),):
            for k in ('none','cv','load_stribeck','memory'):
                def F(r,vs,z0,k=k):
                    s=np.tanh(r['v']/V0) if k!='memory' else r['z'][z0]
                    if k=='none': return np.c_[r['a']]
                    X=[r['a'],s,r['v']]
                    if k!='cv': X.append(s*np.exp(-np.abs(r['v'])/vs))
                    return np.c_[tuple(X)]
                best=None
                for vs in VS:
                    for z0 in Z0:
                        A=np.vstack([F(r,vs,z0) for r in tr]); y=np.concatenate([r['i'] for r in tr]); c=np.linalg.lstsq(A,y,rcond=None)[0]
                        e=np.mean((A@c-y)**2)
                        if best is None or e<best[0]: best=(e,c,vs,z0)
                        if k!='memory': break
                    if k in('none','cv'): break
                _,c,vs,z0=best; e=np.concatenate([F(r,vs,z0)@c-r['i'] for r in te]); o[k+'_rms_mA']=1e3*float(np.sqrt(np.mean(e**2)))
        o['tau_joint_rms_Nm']=float(np.sqrt(np.mean(np.concatenate([r['tau'] for r in R[a]])**2))); out[a+' (nearly unloaded, amperes)']=o
    return out

if __name__=='__main__':
    w=sys.argv[1]; o={'servo':servo,'servo_slow':lambda:servo(slow=True),'ergocub':ergocub}[w]()
    json.dump(o,open(os.path.join(HERE,f'fit_{w}.json'),'w'),indent=1)
    for k,r in o.items():
        print('\n',k,{a:round(b,3) for a,b in r.items() if not isinstance(b,dict)})
        for a,b in r.items():
            if isinstance(b,dict): print('  %-30s rms %.3f CI %s mov %s slow %.3f p95 %.3f load_rms %.2f max %.2f  %5.1f%%  =%.0f mA  vs,z0 %s coef %s'%(a,b['rms'],np.round(b['rms_ci95_over_recordings'],3),np.round(b['rms_moving'],3),b['rms_slow'],b['p95'],b['load_rms'],b['load_max'],b['pct_of_load_rms'],b['rms_as_current_mA'],b.get('vs_z0'),np.round(b.get('coef',[]),3)))
