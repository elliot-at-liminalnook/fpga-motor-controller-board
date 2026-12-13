"""Sensitivity to finite command rise and fall, a new B model. Keep A untouched."""
import csv,sys
from pathlib import Path
from stress import CONFIGS,TESTS,trial,FIELDS,check
import dual as d
from contextlib import contextmanager

@contextmanager
def ramp(ns):
    # Endpoints force accepted solver timepoints. Crossfade source and sink for ns.
    original=d.NETLIST
    line=next(x for x in original.splitlines() if x.startswith('Bdrv '))
    src,sink=line.split('? ')[1].split(' : ')
    new=('Vcmd ctl 0 PULSE(0 1 {{ton}} '+str(ns)+'n '+str(ns)+'n {{toff-ton}} 1m)\n'
         +'Bdrv ph gh I = v(ctl)*('+src+')+(1-v(ctl))*('+sink+')')
    try:
        d.NETLIST=original.replace(line,new)
        yield
    finally:d.NETLIST=original

def run(path,smoke=False):
    with Path(path).open('w') as f:
        w=csv.DictWriter(f,lineterminator='\n',fieldnames=['config','event','rise_ns','method','step_ns','error']+FIELDS)
        w.writeheader()
        for label,rl,idx,net in CONFIGS:
            if smoke and label!='tight':continue
            for event in TESTS:
                if event[0]=='short' or (smoke and event[0]!='normal'):continue
                with ramp(1):
                    for m,h in [('trap',.2),('trap',.1),('gear',.1)]:
                        try:
                            row=trial(rl,*event,idx,30,net,h*1e-9,m)
                            err=''
                        except RuntimeError as ex:
                            row={}
                            err=str(ex)
                        print(label,event[0],m,h,err or round(max(row['peak_high_V'],row['peak_low_V']),3),flush=True)
                        w.writerow(dict(config=label,event=event[0],rise_ns=1,method=m,step_ns=h,error=err,**row))
                        f.flush()
if __name__=='__main__':run(sys.argv[1],'--smoke' in sys.argv)
