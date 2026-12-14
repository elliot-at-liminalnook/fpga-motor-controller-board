"""Can consecutive data transitions add at the temperature comparator?

A four-bit linear response is computed from a single ngspice unit step.
Replay the selected history directly through a PWL source. The two checks
use separate transition schedules. Solve only the routed AU neighbor.
"""
from dataclasses import replace,asdict
from itertools import product
from pathlib import Path

from temp_noise import (Trial,Paths,VDD,RESULT,ROOT,BOARD,read,need,digest,write,table,solve,
                        line_model,deck,primary_sources,duration,np)
from part_evidence import verify_sha

COUNT=4
PERIOD=1000./18.
OUTPUTS=['rx','dout','hot','openwire']
STEP=1.
SPACING=.005


def pulse(bits,rise,period=PERIOD):
    if rise<=0 or rise>=period or not bits or any(k not in ('0','1') for k in bits):
        raise ValueError('Use a binary history with positive finite rise time')
    pairs=[(0.,0.)]
    last=0.
    for i,b in enumerate(bits):
        v=int(b)*VDD
        if v!=last:
            time=STEP+i*period
            pairs.extend([(time,last),(time+rise,v)])
        last=v
    pairs.append((STEP+len(bits)*period,last))
    return 'vsource input 0 pwl('+' '.join(f'{t:.11f}n {v:g}' for t,v in pairs)+')'


def response(paths,sections,t,bits,period=PERIOD):
    lines=deck(paths,sections,t)
    i,=[j for j,x in enumerate(lines) if x.startswith('vsource input 0 ')]
    lines[i]=pulse(bits,t.rise,period)
    return solve(lines,OUTPUTS,t.step_ps,t.method,stop=STEP+len(bits)*period)


def weights(ns,signal,offsets,bits=COUNT,period=PERIOD):
    """Final-bit response per binary input. The initial level is zero."""
    lag=STEP+offsets[None,:]+period*np.arange(bits-1,-1,-1)[:,None]
    need(ns[0]<=STEP and ns[-1]>=lag.max()-1.e-6 and len(ns)==len(signal),'Truncated response')
    raw=np.interp(lag,ns,signal)
    return raw-np.vstack([raw[1:],np.zeros_like(raw[0])])


def extrema(w):
    """Enumerate all finite inputs independently of the PWL construction."""
    words=np.array(list(product((0.,1.),repeat=w.shape[0])))
    result=words@w
    # Also bound each instant directly by the signs of the contributions.
    need(np.allclose(result.max(0),np.maximum(w,0.).sum(0),atol=1.e-13) and
         np.allclose(result.min(0),np.minimum(w,0.).sum(0),atol=1.e-13),'Binary histories')
    row,k=np.unravel_index(np.argmax(abs(result)),result.shape)
    return ''.join(str(int(j)) for j in words[row]),int(k),result[row]


def edge(ns,x):
    # Observe the first 10–90% crossing at the requested node. The
    # request ramp time is different from the driven, loaded pin.
    def cross(q):
        i=int(np.flatnonzero(x>=VDD*q)[0])
        need(i>0 and x[i]>x[i-1],'Missing rising transition')
        return ns[i-1]+(VDD*q-x[i-1])*(ns[i]-ns[i-1])/(x[i]-x[i-1])
    return cross(.9)-cross(.1)


def alternatives():
    default=Trial('nominal')
    quick=Trial('quick',drive=22.,load=12.,rise=.4)
    combination=replace(quick,name='cold_stack',loss=1.,pin=2.,temp=-40.,esl=3.,esr=.12)
    for item in [default,replace(default,name='cold',temp=-40.),quick,replace(quick,name='quick_cold',temp=-40.),
                 combination,replace(combination,name='hot_stack',temp=100.)]:
        yield item,False
    for item in [quick,combination]:
        yield replace(item,name=item.name+'_47',series=47.),False
        yield replace(item,name=item.name+'_68',series=68.),False
        yield replace(item,name=item.name+'_470p',extra_pf=470.,extra_esr=1.),False
        yield replace(item,name=item.name+'_spacing'),True


def evaluate(paths,original,t,wider,check=True):
    sections,pairs=original
    # Hold length, other neighbors and return assumptions fixed. Trial
    # inserts the .54 mm field profile on the two tighter stretches.
    changed=[k for k in pairs if k<.54-1.e-6]
    if wider:
        alt,=[k for k in pairs if abs(k-.54)<1.e-6]
        need(len(changed)==2,'Review the tight parallel regions')
        pairs={k:(pairs[alt] if k in changed else v) for k,v in pairs.items()}
    model=(sections,pairs)
    ns,data=response(paths,model,t,'1'*COUNT)
    rx=data['rx']
    crossings=np.flatnonzero(np.diff((rx>=.7*VDD).astype(int)))
    need(len(crossings)>0 and rx[-1]>.7*VDD,'Missing digital high')
    common=dict(**asdict(t),wider=wider,rise_at_source_ns=float(edge(ns,data['dout'])),
                rise_at_receive_ns=float(edge(ns,rx)),high_stable_ns=float(ns[crossings[-1]+1]-STEP),
                count70=len(crossings),rx_hi_V=float(max(rx)),rx_lo_V=float(min(rx)))
    x=np.arange(0.,PERIOD,SPACING)
    answers=[]
    replay={}
    for pin in ('hot','openwire'):
        v=1000.*data[pin]
        w=weights(ns,v,x)
        bits,k,selected=extrema(w)
        worst=max(abs(selected))
        first=float(np.abs(v[ns<STEP+PERIOD]).max())
        # Step-response order indexes the initial bit first. Replay
        # the defect-sensitive case with direct transition events.
        duration_ns=duration(x,selected,5.)
        over=duration(x,selected,37.69)
        delta=peak_delta=direct_peak=None
        if check:
            if bits not in replay:
                replay[bits]=response(paths,model,t,bits)
            n,z=replay[bits]
            probe=x+STEP+(COUNT-1)*PERIOD
            direct=np.interp(probe,n,z[pin])*1000.
            direct_peak=float(max(abs(direct)))
            delta=float(np.max(abs(direct-selected)))
            peak_delta=abs(worst-direct_peak)
        ans=dict(**common,pin_id=pin,history=bits,first_mV=first,worst_mV=float(worst),
                 from_last_ns=float(x[k]),gain_mV=float(worst-first),over5_ns=float(duration_ns),
                 over37_ns=float(over),residual_mV=float(max(abs(v[ns>STEP+3.75*PERIOD]))),
                 direct_peak_mV=direct_peak,trace_delta_mV=delta,peak_delta_mV=peak_delta)
        answers.append(ans)
    return answers


def run():
    paths=Paths()
    inputs,_,_=primary_sources(paths)
    base=read(RESULT/'study.json')
    need(base['board_sha256']==digest(BOARD) and base['inputs']==inputs,'Rerun the single-edge comparison')
    for f,h in base['files'].items():
        verify_sha(RESULT/f,h)
    for p in (Path(__file__).resolve(),RESULT/'study.json'):
        inputs[str(p.relative_to(ROOT))]=digest(p)
    _,profiles=line_model(paths)
    rows=[]
    refinements=[]
    for t,wider in alternatives():
        pair=evaluate(paths,profiles[-1],t,wider)
        rows+=pair
        print(t.name,'mV',*[round(z['worst_mV'],4) for z in pair],
              'bits',*[z['history'] for z in pair],'mV difference',round(max(z['trace_delta_mV'] for z in pair),4),flush=True)
    top=max((r for r in rows if not r['wider'] and not r['extra_pf'] and r['series']==33.),key=lambda q:q['worst_mV'])
    names={'nominal','quick','cold_stack',top['name']}
    for t,wider in alternatives():
        if t.name not in names:
            continue
        for mode,trial in [('halved',replace(t,step_ps=2.5,pitch_mm=2.5)),('gear',replace(t,method='gear'))]:
            for r in evaluate(paths,profiles[-1],trial,wider,check=False):
                basecase,=[p for p in rows if p['pin_id']==r['pin_id'] and p['name']==r['name']]
                refinements.append(dict(mode=mode,**r,delta_mV=r['worst_mV']-basecase['worst_mV']))
            print(mode,t.name,'mV',round(refinements[-1]['worst_mV'],4),flush=True)
    files={}
    for name,points in [('trains',rows),('train-detail',refinements)]:
        target=RESULT/(name+'.csv')
        table(target,points)
        files[target.name]=digest(target)
    diff=max(r['trace_delta_mV'] for r in rows)
    step=max(abs(r['delta_mV']) for r in refinements)
    # Only compare pulse heights across different meshes. Even a small
    # lag can dominate a pointwise difference on a steep signal.
    status='agreement' if diff<=2. and step<=2. else 'disagreement'
    write(RESULT/'train.json',dict(board_sha256=digest(BOARD),inputs=inputs,files=files,period_ns=PERIOD,
          depth=COUNT,sample_ns=SPACING,replay_change_mV=diff,refinement_change_mV=step,status=status,
          scope='Initial all zeros, four data bits. One aggressor, linear load. No time or level guarantee.'))
    print(status,'largest mV shift on replay',diff,'and on refinement',step)


if __name__=='__main__':
    run()
