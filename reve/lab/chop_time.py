"""Check physical cutoff time by independent bisection on integrated current."""
import argparse
from math import exp,copysign
from itertools import product
import numpy as np
from . import chop as c
from .chop import check,receipt,digest,write


def reference(cfg,data):
    request,period,r,L,bus,amps,e=data
    a=period*(1.-abs(request))/2
    b=period-a
    def value(t):
        sign=copysign(1.,request)
        u=exp(-t*r/L)
        base=amps*u-e/r*(1.-u)
        return sign*base+bus/r*(1.-exp(-max(0.,t-a)*r/L))
    if cfg.threshold==0. or not request:return b/period
    if value(a)>=cfg.threshold:cross=a
    elif value(b)<cfg.threshold:return b/period
    else:
        left=a;right=b
        for _ in range(45):
            middle=(left+right)*.5
            if value(middle)>=cfg.threshold:right=middle
            else:left=middle
        cross=right
    clock=a+cfg.blank_us*1.e-6
    delay=cfg.delay_us*1.e-6
    end=max(clock,cross+delay) if cfg.overlap else max(clock,cross)+delay
    return min(end,b)/period


def run(record=False):
    rng=np.random.Generator(np.random.PCG64DXSM(4912001))
    out=[]
    with c.linked() as f:
        h=digest(c.bench.directory()/'brush.so')
        check(h==c.json.loads(c.SELECTION.read_text())['results']['binary'],'chop build')
        for config in [*c.TEST,c.replace(c.TEST[2],overlap=1)]:
            largest=0.;clipped=count=0
            config.apply(f)
            for duty,R,L,current,v in product([-1.,1.],[3.25,4.5,6.2],[52.,90.,133.,250.],
                                          [-.75,-.50,-.25,0.,.25,.50,.75],[5.,6.,6.3]):
                for width in (.05,.31,.54,.85,.96):
                    z=np.array([width*duty,1./80000,R,L*1.e-6,v,current,rng.uniform(-2.4,2.4)])
                    end=f.edge_probe(z)
                    error=abs(end-reference(config,z))*1.e9/80000.
                    check(error<1.e-5 and end>=(1.-width)/2. and end<=(1.+width)/2.,'chopping')
                    largest=max(error,largest)
                    clipped+=int(end<(1.+width)/2.)
                    count+=1
            out.append(dict(option=config.label,overlap=config.overlap,cases=count,cuts=clipped,
                         error_ns=largest))
    files=write('chop_time',[('crossings',out,False)],record)
    receipt('chop_time',[*c.INPUTS,c.SELECTION,c.__file__,__file__],dict(n=sum(x['cases'] for x in out),
              compiled=h),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
