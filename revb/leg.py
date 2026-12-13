"""Resistive-driver coupon sensitivity model. No actual driver silicon model."""
from cases import check
from stress import CONFIGS,trial,FIELDS
import csv,sys,subprocess
from contextlib import contextmanager
import dual as d

@contextmanager
def resistive(gate,vbias,pull):
    old=d.NETLIST
    lines=[]
    for line in old.splitlines():
        if line.startswith('Bdrv '):
            lines.extend([f'Vp drv ph PULSE(0 {vbias} {{{{ton}}}} 4n 4n {{{{toff-ton}}}} 1m)',
                          f'Rhigh drv gh {gate+pull}'])
        elif line.startswith('Bhold '):lines.append(f'Rlow gl 0 {gate+.55}')
        else:lines.append(line)
    try:
        d.NETLIST='\n'.join(lines).replace('150k','11.111111k')+'\n'
        yield
    finally:d.NETLIST=old

def sweep(path):
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=['geometry','load_A','bus_V','gate_ohm','bias_V','pull_ohm','method','step_ns','abort']+FIELDS,lineterminator='\n')
        w.writeheader()
        for label,rl,idx,net in CONFIGS[2:4]:
            for gate in [22,4.7]:
                for volt,amps,vbias,pull in [(50.4,5,12,2),(50.4,30,12,2),(50.4,60,12,2),(60.3,60,14,.55),(60.3,60,10,5)]:
                    with resistive(gate,vbias,pull):
                        for method,step in [('trap',.2),('trap',.1),('gear',.1)]:
                            try:
                                x=trial(rl,'pulse',volt,amps,.55,.1,idx,30,net,step*1e-9,method)
                                abort=''
                            except (RuntimeError,subprocess.TimeoutExpired,ValueError,AssertionError) as exc:
                                abort=type(exc).__name__
                                x={}
                            w.writerow(dict(geometry=label,load_A=amps,bus_V=volt,gate_ohm=gate,bias_V=vbias,
                                            pull_ohm=pull,method=method,step_ns=step,abort=abort,**x))
                            f.flush()
                            print(label,gate,amps,vbias,abort or (round(x['peak_low_V'],1),round(x['off_gate_V'],2)),flush=True)
if __name__=='__main__':sweep(sys.argv[1])
