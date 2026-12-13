"""Compare shared and Kelvin gate returns with identical added source inductance."""
import csv,sys,subprocess
from collections import defaultdict
from itertools import product
from math import isfinite
from commutation import deck,measure,CONFIGS
from cases import check,ROOT

def cases():
    for c,g,a,n in product(CONFIGS[2:4],(10,22),(60,-60),(0,.5,2,5)):
        for k in (('shared','kelvin') if n else ('reference',)):
            for m,h in [('trap',.2),('trap',.1),('gear',.1)]:
                yield c,g,a,n,k,m,h

def preload(text,amps,step,settle=3000):
    # Start unloaded. Ramp the load for 500 ns, then wait at least 2.5 us
    # before the original record. Exclude startup from all energy integrals.
    check(settle in (3000,4000),'settling window')
    text='\n'.join(x for x in text.splitlines() if not x.startswith('.ic '))+'\n'
    return (text.replace(f'Iload ph 0 {amps}',f'Iload ph 0 PWL(0 0 500n {amps})')
            .replace(' 10n 4n 4n ', f' {settle+10}n 4n 4n ')
            .replace(f'.tran {step}n 3.5u 0 ', f'.tran {step}n {3.5+settle/1000}u {settle//1000}u '))

def reverse_kelvin():
    return (v for v in cases() if v[2]<0 and v[4]=='kelvin')

def taps():
    for g,a,n,k in product((10,15),(30,-30,60,-60),(2,5),(.25,.5,1,1.5)):
        for m,h in [('trap',.2),('trap',.1),('gear',.1)]:
            yield CONFIGS[3],g,a,n,k,m,h

def run(path,scale=1,nodeset=False,ramp=False,reverse=False,settle=3000,split=False):
    bus=50.4 if split else 60.3
    keys=('geometry gate amps nH return method step driven_V opposite_V off_V off_min_V idle_A '
          'gate_end_V gate_max_V gate_min_V heat_uJ damp_uJ flux charge bounce_V source_flux error').split()
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        for c,g,a,n,k,m,h in (taps() if split else reverse_kelvin() if reverse else cases()):
            x=dict(zip(keys[:7],(c[0],g,a,n,k,m,h),strict=True))
            try:
                text=deck(c,a,bus,g,.4,h,m,scale=scale,source_nh=n,kelvin=k=='kelvin',
                          common=k if split else 0)
                if split:
                    # As in the branch runs, use 2 ohms to source and 0.55 to sink.
                    side='h' if a>0 else 'l'
                    conductance=1/(g+.55)-1/(g+2)
                    pair=f'u{side} pad{side}'
                    pull=(f'Bpull {pair} I=V(u{side},pad{side})*{conductance}'
                          f'*(1-min(1,max(0,V(u{side},tap{side})/12)))')
                    text=text.replace('.options ',pull+'\n.options ')
                # Let the DC solution settle without forcing the initial gate
                # voltage. Never waive the existing gate and current tests.
                if nodeset and n:text=text.replace('.ic v(gh)','.nodeset v(gh)')
                if ramp:text=preload(text,a,h,settle)
                x.update(measure(text,c,a,bus,12,source_nh=n,common=k if split else 0))
                if not n:x.update(bounce_V=0,source_flux=0)
            except (RuntimeError,AssertionError,ValueError,subprocess.TimeoutExpired) as e:
                x['error']=type(e).__name__
                print(x,str(e)[:200],flush=True)
            w.writerow(x)
            f.flush()

def compare(*paths,split=False):
    groups=defaultdict(list)
    with (ROOT/'evidence'/'commutation.csv').open() as f:
        base={(r['geometry'],r['gate'],r['amps'],r['method'],r['step']):r for r in csv.DictReader(f)
              if r['bus']=='60.3' and r['clamp']=='0.4'}
    check(len(base)>=24,'baseline')
    for i,path in enumerate(paths):
        with open(path) as f:
            rows=list(csv.DictReader(f))
            # Retry the entire reverse Kelvin subset, including working cases.
            grid=taps() if split else reverse_kelvin() if i and len(rows)==36 else cases()
            for r,(c,g,a,n,k,m,h) in zip(rows,grid,strict=True):
                meta=tuple(r.values())[:7]
                check(meta==(c[0],*map(str,(g,a,n,k,m,h))),'source path identity')
                if not i and not n:
                    b=base[c[0],str(g),str(a),m,str(h)]
                    check(b['error']==r['error'],'reference solver status')
                    if not r['error']:
                        check(all(abs(float(b[z])-float(r[z]))<=1e-6 for z in list(b)[7:-1]),'baseline')
                groups[meta[:5]].append(r)
    check(len(groups)==(64 if split else 56),'source path grid')
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('geometry gate amps nH return status peak_V off_V min_off_V idle_A bounce_V heat_uJ damp_uJ residual dv de'.split())
    for key,rows in groups.items():
        rows=[r for r in rows if not r['error']]
        if len({(r['method'],r['step']) for r in rows})<3:
            w.writerow([*key,'missing',*['']*10])
            continue
        def values(k):
            data=[float(r[k]) for r in rows]
            check(all(map(isfinite,data)),k)
            return data
        def spread(fields):
            return max(max(values(k))-min(values(k)) for k in fields.split())
        dv=spread('driven_V opposite_V off_V off_min_V gate_max_V gate_min_V gate_end_V bounce_V')
        de=spread('heat_uJ damp_uJ')
        err=max(values('flux')+values('charge')+values('source_flux'))
        ok=(dv<=.2 and de<=2 and err<=.005 and max(map(abs,values('gate_end_V')))<.5
            and spread('idle_A')<=.2)
        w.writerow([*key,'consistent' if ok else 'disagreement',
                    max(values('driven_V')+values('opposite_V')),max(values('off_V')),min(values('off_min_V')),
                    *(max(values(k)) for k in ['idle_A','bounce_V','heat_uJ','damp_uJ']),err,dv,de])

if __name__=='__main__':
    if sys.argv[1]=='--split':run(sys.argv[2],ramp=True,split=True,settle=4000 if '--long' in sys.argv else 3000)
    elif sys.argv[1]=='--split-compare':compare(*sys.argv[2:],split=True)
    elif sys.argv[1]=='--compare':compare(*sys.argv[2:])
    else:run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 1,'--nodeset' in sys.argv,'--ramp' in sys.argv,'--reverse-kelvin' in sys.argv,
             4000 if '--long' in sys.argv else 3000)
