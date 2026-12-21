"""Re-evaluate manufacturing, false acceptances, tolerance and stock changes independently."""
from dataclasses import replace
from .. import assembly as A, coach, study as T
from .trials import plans
from .optimize import select,blades,TEST,rate,STEEL


def evaluate():
    search=select()
    compare={}
    tests=list(blades(TEST+55,True))
    for k,choice in search['choices'].items():
        compare[k]=next(x for x in tests if x['spec']==choice['pick']['spec'])
    station={}
    b=A.shop.Batch(981255128,200)
    for k,r in plans().items():
        if k=='reference':continue
        s,w=r.layout,r.world
        station[k]=coach.compare(b,s,w,'physics',None)
    from .gears import proposal
    for key in ('match50','match75'):
        arm=proposal(key)
        station[key]=coach.compare(b,arm.layout,arm.world,'physics',None)
    r=plans()['robust']
    s,w=r.layout,r.world
    for k,w2,s2 in (
        ('more_scatter',replace(w,variability=1.6),s),
        ('strength_320',replace(w,temper=320e6),s),
        ('loose_span',replace(w,span_band=.125),s),
        ('stiff_swap',w,replace(s,stiff=STEEL['s10'],end_rate=rate(STEEL['s10'],s.stiff_length))),
        ('reclamp',w,replace(s,stiff=STEEL['s10'],stiff_length=.024,
                              end_rate=rate(STEEL['s10'],.024)))):
        station[k]=coach.compare(b,s2,w2,'physics',None)
    return dict(selection=search,test=compare,station=station)


if __name__=='__main__':
    import sys
    t=evaluate()
    T.check_or_save(T.EVIDENCE/'market_search.json',T.pack(t),sys.argv[1:]==['--record'])
    for k,v in t['station'].items():
        print(k,v['initial']['good'],*[v['final'][f] for f in ('good','miss','unsafe','false_hold','system48')])
