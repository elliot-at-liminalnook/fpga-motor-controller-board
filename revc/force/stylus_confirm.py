"""Independent surfaces after the gain and approach speed experiments."""
import argparse
from dataclasses import replace
from .stylus_panel import sample,s,pole,store,TRAIN,FRESH,summarize
from ..baseline import tab,save
from . import EVIDENCE


def method(rate=.004,f=155.,**changes):
    return pole.poles(f,**(dict(prefilter=1.,launch=.030,arrival=.0022,
                                 count=3.,poke=rate)|changes))


def goal(rate=.004):
    return s.step_script(seek=.19+.00118/rate,hold=.08)


def training():
    for rate in (.004,.0035,.0004):
        for freq in (120.,155.,180.):
            c=method(rate,freq)
            for i in range(36):
                label="fit_%d_%d"%(round(rate*1.e6),int(freq))
                yield label,i,sample(i,TRAIN),c,goal(rate),{}


def fresh():
    # These cases use a separate parameter draw. Test both decisions on
    # exactly the same 72 virtual tools. Compare the two wall model families
    # separately. The controller never receives their identities.
    for rate in (.004,.0004):
        for i in range(72):
            p=sample(i,FRESH)
            tag=("fast_" if rate>.001 else "slow_")+("smooth" if p.onset else "abrupt")
            yield tag,i,p,method(rate),goal(rate),{}


def refinement():
    for i in (25,35,30,3):
        for mode in (0.,1.):
            for n in (24,32,48,96,384):
                h=replace(sample(i),integration=mode)
                label=("centred" if not mode else "new")+str(n)
                yield label,i,h,method(.004,160.,count=2.,arrival=.002),s.step_script(
                              seek=.455,hold=.08),dict(steps=n)
    for i in (0,2,3,4,25,30):
        for change in ("original","bare","smooth_start"):
            p=sample(i)
            if change=="bare":p=replace(p,outboard=0.)
            c=method(.007,180.,count=2.,arrival=.002,
                     launch=.03 if change=="smooth_start" else 0.)
            yield change,i,p,c,s.step_script(seek=.32,hold=.08),{}


def main(record):
    store(refinement(),"stylus_refine",record,range(58))
    rows=store(training(),"stylus_train",record)
    save(EVIDENCE/"stylus_speeds.csv",tab(summarize(rows)),record)
    checked=store(fresh(),"stylus_fresh",record,[0,1,2,3,5,10,13,72,73,74,75])
    save(EVIDENCE/"stylus_confirm.csv",tab(summarize(checked)),record)


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--record",action="store_true")
    main(a.parse_args().record)
