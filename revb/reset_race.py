"""Short trip concurrent with a second manual clear. Offline normalized logic."""
import csv,sys
from math import log,exp
from itertools import product
import numpy as np
from cases import check
from commutation import transient
from manual_veto import fixture

def cases(factor=1):
    # Width measured between event half-scale crossings. Treat simultaneous
    # assertions as a fault, not a new authorization to start.
    return product(((40,100,1.12),(60,150,1.65),(60,250,2.6),(40,100,.6)),
                   ('none','A_output','B_output'),(-1,0,.25),(50,15) if factor==1 else (50,))

def expected(rc,shunt,width,offset,drain,factor=1):
    # Both memories begin near unity. Ready also decays before the fault
    # for a clear that rises early. It cannot charge while the fault is high.
    trip_ns=15*shunt/(1000+shunt)*log(2)
    ready=exp(min(offset,0)/rc-width*(1/1000+factor/drain)*1000/rc)
    if width<trip_ns:return 'missed'
    # After the fault the clear remains high. The latch must rise to
    # half-scale before the remaining ready memory crosses down through half.
    run=exp(-width* (1+1000/shunt)/15)
    rise=15*log(2*(1-run))
    return 'restarted' if ready>.5 and rc*log(2*ready)>rise else 'inhibited'

def simulate(rc,shunt,width,path,offset,drain,step,factor):
    text=fixture('pulse2',path,step,rc,shunt,factor)
    t=1000+offset
    text=text.replace('1u 1n 1n 2n 20u',f'1u .1n .1n {width-.1}n 20u')
    text=text.replace('302n 0)',f'302n 0 {t}n 0 {t+.1}n 1)')
    text=text.replace('4u 0 ', '1.16u 0 ').replace('wrdata out','wrdata data')
    text=text.replace(')/50 :',f')/{drain} :')
    check(text.count(f')/{drain} :')==2 and '302n 0)' not in text,'race stimulus')
    t,mask,disable,*_=transient(text).T
    t=t*1e9
    on=(mask>.5)&(disable<.5)
    check(t[-1]>1159 and np.all(np.diff(t)>0) and np.all(on[(t>500)&(t<1000)]),'prior permission')
    off=np.flatnonzero((t>=1000)&~on)
    if not len(off):return 'missed'
    return 'restarted' if any(on[off[0]:]) else 'inhibited'

def margin(factor,parasitic):
    # Illustrative +/-10 percent R and C corners and 0.4 to 0.6 thresholds.
    # Latest ready-clear time versus earliest run loss. Positive is the
    # remaining allowance for differential detector and switch delay.
    def parallel(a,b):return a*b/(a+b)
    early=parallel(900,90)*13.5e-3*log(1/.6)
    late=parallel(1100*factor,55)*(44/factor+parasitic)*1e-3*log(1/.4)
    return early-late

def verify(rows,factor):
    for r,((rc,shunt,width),path,offset,drain) in zip(rows,cases(factor),strict=True):
        check((float(r['ready_pF']),int(r['trip_ohm']),float(r['width_ns']),r['path'],
               float(r['offset_ns']),int(r['drain_ohm']))==
              (rc/factor,shunt,width,path,offset,drain),'race identity')
        result=expected(rc,shunt,width,offset,drain,factor)
        check(r['coarse']==r['fine']==r['analytic']==result,'race model')
        if factor==8:check(result!='restarted','overlap restart')
    check(margin(1,0)<0<margin(8,2) and margin(8,7)<0,'timing order sensitivity')

def run(factor=1):
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('ready_pF trip_ohm width_ns path offset_ns drain_ohm analytic coarse fine'.split())
    for (rc,shunt,width),path,offset,drain in cases(factor):
        result=expected(rc,shunt,width,offset,drain,factor)
        outcomes=[simulate(rc,shunt,width,path,offset,drain,step,factor) for step in (.04,.02)]
        w.writerow([rc if factor==1 else rc/factor,shunt,width,path,offset,drain,result,*outcomes])
        sys.stdout.flush()
if __name__=='__main__':run(*map(int,sys.argv[1:]))
