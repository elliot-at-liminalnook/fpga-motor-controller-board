"""Drive the switching model from observed veto delays on a signed imposed ramp."""
from collections import defaultdict
from itertools import product
import csv,math,subprocess,sys
import numpy as np
from commutation import CONFIGS,deck,measure
from cases import ROOT,H,check

def vectors():
    with (ROOT/'evidence/veto.csv').open() as f:
        delays={(r['event'],r['fault']):float(r['refined_ns']) for r in csv.DictReader(f)
                if r['refined_ns']}
    for config,gate,sign,(bias,pull),route in product(
            CONFIGS[2:4],(10,15,22),(1,-1),((10,5),(12,2),(14,.55)),('mask','active','passive')):
        event='current' if sign>0 else 'negative'
        if route=='mask':
            delay=delays[event,'B_output']+45
        else:
            # 100 pF to 70%, then a hypothetical 45 ns DIS path, not specified by TI.
            delay=delays[event,'A_output']-(50 if route=='active' else 2200)*.1*math.log(.3)+45
        for method,step in [('trap',.2),('trap',.1),('gear',.1)]:
            yield config,gate,sign,bias,pull,route,delay,method,step

def run_one(config,gate,sign,bias,pull,route,delay,method,step):
    amps=60*sign
    text=deck(config,amps,60.3,gate,.4,step,method,bias,pull=pull)
    # Pulse rises at 10 ns over 4 ns. Fall begins at 1500 ns + path delay.
    check(text.count('666.666667n')==1 and text.count('Iload ph 0 ')==1,'template')
    text=text.replace('666.666667n',f'{1500+delay-14}n').replace(
        f'Iload ph 0 {amps}',f'Iload ph 0 PWL(0 {amps} 1500n {amps} 2500n {90*sign} 3500n {90*sign})')
    def observe(t,h,l,gh,gl,ih,il):
        ns=t*1e9-1500
        ramp=np.clip(ns,0,1000)*.03+60
        before=(ns>-20)&(ns<0)
        check(before.any() and np.max(np.abs(ih[before]-60))<1,'initial conduction')
        sel=ns>=0
        current=np.flatnonzero(sel & (np.abs(ih)>=.1*ramp))
        check(len(current) and current[-1]<len(ns)-2,'channel did not turn off')
        stop=ns[current[-1]+1]
        check(stop>delay and np.max(np.abs(ih[-100:]))<.1,'fall timing')
        return dict(stop_ns=stop,discharge_ns=stop-delay,margin_ns=(H['span']-60)/.03-stop,
                    peak_channel_A=np.max(ih[sel]),fault_V=np.max(np.maximum(h[sel],l[sel])),
                    transfer_uJ=np.trapezoid(np.maximum(h[sel]*ih[sel],0),t[sel])*1e6)
    return measure(text,config,amps,60.3,bias,observe)

def run(path):
    keys='geometry gate sign bias pull route delay_ns method step driven_V opposite_V off_V off_min_V idle_A gate_end_V gate_max_V gate_min_V heat_uJ damp_uJ flux charge stop_ns discharge_ns margin_ns peak_channel_A fault_V transfer_uJ error'.split()
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        for vector in vectors():
            row=dict(zip(keys[:9],(vector[0][0],*vector[1:]),strict=True))
            try:row.update(run_one(*vector))
            except (RuntimeError,AssertionError,ValueError,subprocess.TimeoutExpired) as exc:
                row['error']=type(exc).__name__
                print(row,str(exc)[:200],flush=True)
            w.writerow(row)
            f.flush()

def compare(path):
    groups=defaultdict(list)
    with open(path) as f:
        for row,v in zip(csv.DictReader(f),vectors(),strict=True):
            meta=tuple(row.values())[:9]
            check(meta==(v[0][0],*map(str,v[1:])),'case identity')
            groups[meta[:6]].append(row)
    check(len(groups)==108,'groups')
    output=csv.writer(sys.stdout,lineterminator='\n')
    output.writerow('geometry gate sign bias pull route status stop_ns margin_ns peak_channel_A fault_V transfer_uJ'.split())
    for k,rows in groups.items():
        def values(key):
            a=[float(x[key]) for x in rows]
            check(all(map(math.isfinite,a)),key)
            return a
        def spread(key):return max(values(key))-min(values(key))
        if any(r['error'] for r in rows):
            output.writerow([*k,'missing',*['']*5])
            continue
        good=(max(map(spread,'fault_V driven_V opposite_V off_V off_min_V gate_max_V gate_min_V gate_end_V'.split()))<=.2
              and max(map(spread,['heat_uJ','damp_uJ','transfer_uJ']))<=2
              and max(values('flux')+values('charge'))<=.005 and max(map(abs,values('gate_end_V')))<.5
              and spread('stop_ns')<=1 and spread('peak_channel_A')<=.2)
        output.writerow([*k,'consistent' if good else 'disagreement',max(values('stop_ns')),
            min(values('margin_ns')),max(values('peak_channel_A')),max(values('fault_V')),max(values('transfer_uJ'))])

if __name__=='__main__':
    if sys.argv[1]=='--compare':compare(sys.argv[2])
    else:run(sys.argv[1])
