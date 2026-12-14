"""Can a long run of data imitate an open temperature sensor?

Solve the same passive ngspice ladder in normal modes. There is no transient
time step in the solver. Check the result against unrelated analytic problems
and independently integrated waveforms. Retain the original mesh disagreement.
"""
from dataclasses import dataclass,replace
from pathlib import Path
from collections import Counter
import math

import numpy as np
from scipy.linalg import solve,eig
import temp_train as train
from temp_margin import RESULT,verify_sha,read,need,rows,digest,write,table,ROOT,BOARD,dc,FOLDER


def number(value,unit):
    if not value.endswith(unit):
        raise ValueError('Expected '+unit)
    result=float(value[:-len(unit)])
    if not 0.<result<1.e6:
        raise ValueError('Nonphysical value')
    return result


def ohms(value):
    # The temperature ladder includes 10k and 590k bias paths.
    val=number(value,'k')*1000. if value.endswith('k') else float(value)
    need(math.isfinite(val) and val>0.,'Resistance')
    return val


def nanofarads(name,value):
    # Keep the board's 100 nF C1403 separate from the pF line loads.
    return number(value,'n') if name=='c1403' else number(value,'p')*.001


@dataclass
class Modes:
    poles:np.ndarray  # 1/ns
    coef:np.ndarray   # step residual at node per volt
    dc:float

    def response(self,x,rise,period,count):
        """Columns at offsets x, rows in order of time since the transition."""
        need(0.<rise<period and count>=2 and min(x)>=0. and max(x)<=period,'Time grid')
        v=self.poles
        # Average the unit step over the ramp. Use a factored expression
        # containing only negative real exponents, including for stiff modes.
        b=self.coef*np.expm1(v*rise)/(v*rise)
        z=np.arange(count)[:,None]*period
        m=b[None,:]*np.exp(z*v)
        raw=np.empty((count,len(x)))
        # Chunk the spectral basis so a finer mesh cannot exhaust memory.
        for i in range(0,len(x),300):
            col=slice(i,i+300)
            q=x[col]
            data=m@np.exp(v[:,None]*(q[None,:]-rise).clip(min=0.))
            early=q<rise
            if any(early):
                data[1:,early]=(b[None,:]*np.exp((z[1:]-rise)*v))@np.exp(v[:,None]*q[early])
                data[0,early]=(self.dc*(q[early]/rise-1.)+
                           (self.coef/(v*rise))@np.expm1(v[:,None]*q[early]))
            need(np.max(abs(data.imag))<1.e-7,'Complex residual')
            raw[:,col]=self.dc+data.real
        # Contribution of an unknown binary history older than count.
        # Sum the absolute geometric tail separately for each mode.
        a=v.real
        tail=abs(b*np.expm1(v*period))*np.exp(a*((count-1)*period-rise))/(-np.expm1(a*period))
        return np.diff(raw,axis=0,prepend=0.),float(tail.sum())


def network(lines,node):
    """Reduce two-terminal series RL arms. Read pF for line loads and nF for C1403. Use nH, ohms and ns."""
    items=[s.split() for s in lines if s]
    labels=[s[0] for s in items]
    need(len(set(labels))==len(items) and set(k[0] for k in labels)<={'k','l','r','c','v'},'Element names')
    sources=[s for s in items if s[0].startswith('v')]
    need(len(sources)==1 and sources[0][0:3]==['vsource','input','0'],'Source card')
    need(all(len(s)==4 for s in items if s[0][0]!='v'),'Unexpected component fields')
    devices={s[0]:s[1:] for s in items if s[0][0] in 'rlc'}
    links=Counter(q for a,b,_ in devices.values() for q in (a,b))
    caps={k:v for k,v in devices.items() if k[0]=='c'}
    resistors={k:v for k,v in devices.items() if k[0]=='r'}
    arms={}
    for k,(a,b,val) in devices.items():
        if k[0]!='l':
            continue
        # Keep the inductor orientation. The only eliminated vertices are
        # the interiors of the series resistor / inductor combinations.
        adjacent=[(r,u,v,d) for r,(u,v,d) in resistors.items()
                  if any(n in (u,v) and links[n]==2 and n not in ('input','0') for n in (a,b))]
        need(len(adjacent)==1,'Series branch '+k)
        r,u,v,d=adjacent[0]
        if a in (u,v):
            a=u if a==v else v
        elif b in (u,v):
            b=u if b==v else v
        del resistors[r]
        arms[k]=(a,b,number(val,'n'),ohms(d))
    nodes=sorted({p for a,b,_ in caps.values() for p in (a,b)}-{'0'})
    need('input' not in nodes and node in nodes and links['input']==1,'Not a passive ladder')
    size=len(nodes)
    m=len(arms)
    pin={tag:i for i,tag in enumerate(nodes)}
    def inc(a,b):
        col=np.zeros(size)
        for q,sign in ((a,1.),(b,-1.)):
            if q not in ('0','input'):
                col[pin[q]]+=sign
        need(np.max(abs(col))==1.,'Degenerate branch')
        return col
    cap=np.zeros((size,size))
    g=cap.copy()
    current=np.zeros(size+m)
    for name,(a,b,val) in caps.items():
        x=inc(a,b)
        cap+=np.outer(x,x)*nanofarads(name,val)
    for a,b,v in resistors.values():
        resistance=ohms(v)
        x=inc(a,b)
        g+=np.outer(x,x)/resistance
        if 'input' in (a,b):
            current[:size]-=x*(1. if a=='input' else -1.)/resistance
    conn=np.zeros((size,m))
    ll=np.zeros((m,m))
    rr=np.zeros((m,m))
    names={k:i for i,k in enumerate(arms)}
    for i,(a,b,L,R) in enumerate(arms.values()):
        need('input' not in (a,b) and R>0.,'Arm')
        conn[:,i]=inc(a,b)
        ll[i,i],rr[i,i]=L,R
    for k,a,b,c in (s for s in items if s[0][0]=='k'):
        i,j=names[a],names[b]
        need(i!=j and abs(float(c))<1. and ll[i,j]==0.,'Nonpassive or repeated coupling')
        ll[i,j]=ll[j,i]=float(c)*math.sqrt(ll[i,i]*ll[j,j])
    # Solve with a unit step at the input, initial capacitor voltages and
    # inductor currents zero. Rescale currents for numerical conditioning.
    op=np.block([[-g,-conn],[conn.T,-rr]])
    need(current.any(),'Missing drive')
    settled=solve(op,-current)
    need(np.linalg.norm(op@settled+current,np.inf)<1.e-10,'DC residual')
    d=np.vstack((solve(cap,op[:size],assume_a='pos'),
                 solve(ll,op[size:],assume_a='pos') if m else op[size:]))
    d[:size,size:]/=50.
    d[size:,:size]*=50.
    settled[size:]*=50.
    poles,basis=eig(d)
    need(max(poles.real)<0.,'Undamped mode')
    k=pin[node]
    weights=basis[k,:]*solve(basis,-settled)
    need(abs(settled[k]+weights.sum())<1.e-8,'Initial condition')
    return Modes(poles,weights,float(settled[k]))

def envelope(weights):
    """Maximum positive excursion at any given instant over all binary words."""
    limit=np.maximum(weights,0.).sum(0)
    j=int(np.argmax(limit))
    bits=(weights[:,j]>0.).astype(int)
    y=bits@weights
    need(abs(y[j]-limit[j])<1.e-10,'Wrong history')
    return float(limit[j]),''.join(map(str,bits[::-1])),j,y


def time_above(x,y,threshold):
    # Integrate each straight segment of the positive excursion.
    live=y>threshold
    flat=live[:-1]&live[1:]
    changes=live[:-1]!=live[1:]
    prop=flat.astype(float)
    prop[changes]=(np.maximum(y[:-1],y[1:])[changes]-threshold)/abs(np.diff(y)[changes])
    return float(prop@np.diff(x))


def run():
    from temp_noise import tests
    pcb=digest(BOARD)
    files=[]
    for k in ('study','train','cold-edges'):
        base=RESULT/(k+'.json')
        rec=read(base)
        need(rec['board_sha256']==pcb,'Stale inputs')
        files.append(base)
        for key,h in rec['inputs'].items():
            verify_sha(ROOT/key,h)
        for key,h in rec['files'].items():
            verify_sha(RESULT/key,h)
            files.append(RESULT/key)
    files.append(Path(__file__).resolve())
    paths=train.Paths()
    _,profiles=train.line_model(paths,mesh=(1.25,))
    sections,pairs=profiles[-1]
    trace=rows(RESULT/'trace.csv')
    controls=[]
    for t in tests():
        points=[q for q in trace if q['name']==t.name and float(q['time_ns'])>=train.STEP]
        if not points:
            continue
        a=network(train.deck(paths,profiles[-1],t),'openwire')
        x=np.array([float(j['time_ns']) for j in points])-train.STEP
        y=np.array([float(j['openwire_V']) for j in points])
        w,_=a.response(x,t.rise,train.PERIOD,2)
        error=np.abs(train.VDD*w[0]-y)*1000.
        controls.append(dict(name=t.name,peak_change_mV=float(error.max()),
                      rms_change_mV=float(np.sqrt(np.mean(error**2))),points=len(points)))
        print('Step comparison',controls[-1],flush=True)
    need(len(controls)==4,'Comparison cases')
    results=[]
    original=rows(RESULT/'trains.csv')
    supply=dc(pcb,FOLDER/'dc/0.05/rails')
    signals=[]
    stack=[(t,w) for t,w in train.alternatives() if t.name.startswith('cold_stack')]
    # Worst binary sequence from 64 prior values, with an explicit envelope
    # for the unobserved preceding sequence. No finite word enumeration.
    bits=64
    for t,wider in stack:
        model=profiles[-1]
        if wider:
            g,=[k for k in pairs if abs(k-.54)<1.e-6]
            model=sections,{k:(pairs[g] if k<.54-1.e-6 else v) for k,v in pairs.items()}
        for pitch in [5.,2.5,1.25,.625]:
            a=network(train.deck(paths,model,replace(t,pitch_mm=pitch)),'openwire')
            need(abs(a.dc)<1.e-8,'DC leakage between nets')
            x=np.arange(0.,train.PERIOD,.0025)
            r,tail=a.response(x,t.rise,train.PERIOD,bits)
            short,_,_,_=envelope(r[:4])
            peak,hist,n,pulse=envelope(r)
            mid=envelope(r[:,::2])[0]
            absolute=max(short,envelope(-r[:4])[0])*3300.
            ref,=[q for q in original if q['name']==t.name and q['pin_id']=='openwire']
            unit=min(supply,key=lambda q:q['cold_mV']-q['driver_mV']*peak)
            driver=unit['driver_mV']
            limit=unit['cold_mV']
            left=limit-peak*driver
            low=min(q['cold_mV']-q['driver_mV']*(peak+tail) for q in supply)
            result=dict(name=t.name,pitch_mm=pitch,order=len(a.poles),slow_ns=-1./max(a.poles.real),
                        four_absolute_mV=absolute,ngspice_difference_mV=absolute-float(ref['worst_mV']),
                        four_positive_mV=short*driver,long_positive_mV=peak*driver,old_tail_mV=tail*driver,
                        sample_change_mV=(peak-mid)*driver,margin_mV=left,margin_with_tail_mV=low,
                        crossing_ns=time_above(x,pulse*driver,limit),at_ns=x[n],
                        worst_word=hist,**unit)
            results.append(result)
            print(t.name,pitch,'mm',len(a.poles),'modes, mV positive 4/64, margin, tail, cumulative ns',
                *[round(result[k],6) for k in ('four_positive_mV','long_positive_mV','margin_mV',
                                                'old_tail_mV','crossing_ns')],flush=True)
            if pitch==.625:
                signals.extend(dict(name=t.name,t_ns=x[j],voltage_mV=pulse[j]*driver,threshold_mV=limit)
                              for j in range(0,len(x),4))
    need(len(results)==20 and signals,'All candidate responses')
    hashes={}
    for name,data in [('modes',results),('modes-steps',controls),('modes-peaks',signals)]:
        target=RESULT/(name+'.csv')
        table(target,data)
        hashes[target.name]=digest(target)
    checks=[abs(v['ngspice_difference_mV']) for v in results if v['pitch_mm']==5.]
    changes=[abs(q['margin_mV']-p['margin_mV']) for p,q in zip(results,results[1:])
             if q['pitch_mm']==.625]
    sample=max(v['sample_change_mV'] for v in results)
    matched=(max(checks)<=2. and max(changes)<=2. and max(v['peak_change_mV'] for v in controls)<=2.
             and sample<=.1)
    write(RESULT/'modes.json',dict(board_sha256=pcb,inputs={str(f.relative_to(ROOT)):digest(f) for f in files},
          files=hashes,mode_count=bits,max_step_difference_mV=max(z['peak_change_mV'] for z in controls),
          max_sample_difference_mV=sample,max_four_difference_mV=max(checks),
          max_fine_mesh_difference_mV=max(changes),status='agreement' if matched else 'disagreement',
          scope='Linear ladder. Normal modes vs transient integration. Ideal references. Sampled binary envelope.'))
    print('Matched numerical checks',matched,flush=True)


if __name__=='__main__':
    run()
