"""Can a stuck or badly timed manual clear re-enable an asynchronous trip?"""
import csv,subprocess,tempfile,sys
from itertools import product
from pathlib import Path
import numpy as np
from cases import check
from veto import net

def qualify(text,rc,factor=1):
    check(factor in (1,8),"reset memory ratio")
    # The latch can be set only while a local low-clear observation remains.
    # A trip additionally discharges that memory. Retain original run latch RC.
    lines=[]
    for line in text.splitlines():
        if line.startswith(('BlA ','BlB ')):
            p=line[2]
            lines.extend([
                f'Bprep{p} prep{p} 0 V=(V(ok{p})>0.5 && V(clear)<0.5) ? 1 : 0',
                f'Rprep{p} prep{p} ready{p} {factor}k',
                f'Cprep{p} ready{p} 0 {rc/factor:g}p IC=0',
                f'Bdrain{p} ready{p} 0 I=(V(ok{p})<0.5) ? V(ready{p})/50 : 0'])
            line=line.replace('V(clear)>0.5',f'(V(clear)>0.5 && V(ready{p})>0.5)')
        lines.append(line)
    return '\n'.join(lines)+'\n'

def fixture(case,path,step,rc,shunt=None,factor=1):
    text=net('stop',path,step)
    pulse='0 0 200n 0 201n 1 301n 1 302n 0'
    stimulus={
        'startup_high':'0 1',
        'held':'0 0 200n 0 201n 1',
        'during':pulse+' 1400n 0 1401n 1',
        'coincident':pulse+' 2001n 0 2002n 1',
        'fresh':pulse+' 2600n 0 2601n 1 2701n 1 2702n 0',
        'idle':pulse,
        'bounce':pulse+' 1200n 0 1201n 1 2050n 1 2051n 0 2056n 0 2057n 1',
    }
    duration=1000
    if case=='runt':
        duration=.4
        manual=pulse
    elif case.startswith('pulse'):
        duration=int(case[5:])
        manual=pulse
    else:manual=stimulus[case]
    text=text.replace('Vclear clear 0 PULSE(0 1 0.2u 1n 1n 100n 20u)',f'Vclear clear 0 PWL({manual})')
    text=text.replace('1u 1n 1n 1u 20u',f'1u 1n 1n {duration}n 20u')
    check('Vclear clear 0 PWL' in text and f'1n 1n {duration}n' in text,'stimulus')
    if case=='runt':text=text.replace('1u 1n 1n 0.4n','1u 0.1n 0.1n 0.4n')
    if rc:text=qualify(text,rc,factor)
    if shunt:
        for p in 'AB':
            pull=f'Btrip{p} q{p} 0 I=(V(ok{p})<0.5) ? V(q{p})/{shunt} : 0'
            text=text.replace('.tran ',pull+'\n.tran ')
    return text

def observe(case,path,step,rc,shunt=None,factor=1):
    with tempfile.TemporaryDirectory() as d:
        Path(d,'case.cir').write_text(fixture(case,path,step,rc,shunt,factor))
        p=subprocess.run(['ngspice','-b','case.cir'],cwd=d,capture_output=True,text=True,timeout=15)
        check(not p.returncode and 'aborted' not in p.stderr.lower(),p.stderr)
        t,a,b,*_=np.loadtxt(Path(d,'out')).T
    t=t*1e9
    check(t[-1]>=3999 and np.all(np.diff(t)>0) and np.isfinite([a,b]).all(),'trace')
    on=(a>.5)&(b<.5)
    if case=='startup_high':
        return 'startup_enabled' if on.any() else 'inhibited',None
    check(all(on[(t>=500)&(t<1000)]),'first manual clear')
    falling=np.flatnonzero((t>1000)&~on)
    if not len(falling):return 'missed',None
    k=falling[0]
    later=t[k:][on[k:]]
    if case=='fresh':
        check(len(later)>0 and 2600<later[0]<2620 and all(on[t>=2750]),'fresh reset')
        state='fresh_reset'
    else:state='restarted' if len(later) else 'inhibited'
    return state,t[k]-1000

def combinations():
    return product(('idle','startup_high','held','during','coincident','bounce','fresh',
                    'pulse2','pulse5','pulse12','pulse25'),
                   ('none','A_output','B_output'),(0,30,40,60))

def verify(case,rc,state):
    expected='inhibited'
    if case=='fresh':expected='fresh_reset'
    elif case in ('pulse2','pulse5'):expected='missed'
    elif not rc and case=='startup_high':expected='startup_enabled'
    elif not rc and case in ('held','during','coincident','bounce'):expected='restarted'
    check(state==expected,(case,rc,state,expected))

def run():
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('case broken qualify_ns outcome coarse_ns refined_ns'.split())
    for case,path,rc in combinations():
        (state,a),(ref,b)=[observe(case,path,step,rc) for step in (.5,.25)]
        check(state==ref and (a is None and b is None or abs(a-b)<1),'step check')
        w.writerow([case,path,rc,state,a,b])
        verify(case,rc,state)

if __name__=='__main__':run()
