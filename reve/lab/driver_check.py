"""Replace the timing assumptions on both sides of the plant interface."""
from dataclasses import dataclass
from . import paired_feed as pair
from .paired_feed import (replace,Choice,check,h,jt,lt,p,receipt,product,
                           EVIDENCE,argparse,patch,pm)
from . import crest

INPUTS=[*pair.INPUTS,pair.__file__,__file__,'docs/rev-e/GATES-TEST.md',
            'reve/reference/drivers.tsv',EVIDENCE/'drivers-sources.json',EVIDENCE/'paired_feed.json']
FRESH=range(11680,11712,4)
LEARN=p.c.learn


@dataclass(frozen=True)
class Path:
    stage:str
    # Nominal end-to-end delay, switch transition estimate, nonoverlap, veto budget (ns)
    delay:int
    rise:int
    gap:int
    veto:int

    def profile(self):
        ref=LEARN.STAGES[self.stage]
        return {self.stage:replace(ref,delay=self.delay/1e9,rise=self.rise/1e9,gap=self.gap/1e9)}


DRIVERS={
    'old_g':Path('G',25,6,60,120),
    'old_s':Path('S',80,35,180,120),
    'three':Path('S',200,42,180,265),
    'interlock':Path('S',30,35,100,120),
    'small':Path('G',35,9,60,120),
    'slow':Path('G',50,15,75,140),
}


def veto(name,extra=0.):
    v=DRIVERS[name]
    # A stage must not silently inherit a gate timing promise.
    w=pm.d.balanced()
    new=replace(crest.NORMAL,veto=v.veto+extra)
    rate=crest.slope(*crest.CONFIG['M83all'])
    row=crest.row(new,rate,w['filter_ns'],w['pair'])
    return dict(driver=name,additional_ns=extra,ns_after_compare=new.veto,
                admissible=int(row['last']<=72.),**row)


def jobs():
    for i in (*pair.GROUPS,*FRESH):
        for driver,v in DRIVERS.items():
            for route in (('short','low') if driver in ('interlock','small') else ('short',)):
                yield i,driver,route


def one(item):
    n,(i,name,mode)=item
    v=DRIVERS[name]
    spec=Choice(mode,cable='short')
    with patch.dict(LEARN.STAGES,v.profile()):
        data,motors,_=pair.one((n,(n,i,v.stage,spec,0,0)))
        for z in motors:
            u=p.sc.t.power(v.stage,'confirmation',z['device'])
            z.update(delay_ns=u.delay*1.e9,edge_ns=u.ramp*1.e9,gap_ns=u.gap*1.e9)
    vt=veto(name)
    data.update(driver=name,batch='replay' if i in pair.GROUPS else 'new',
                veto=vt['admissible'],room_ns=vt['spare_ns'],
                fastest_ns=min(r['edge_ns']for r in motors))
    return data,motors,[]


def confirm(sources):
    old=crest.tables('paired_feed-groups')
    for row in sources:
        if row['batch']!='replay' or not row['driver'].startswith('old'):continue
        base,=[t for t in old if t['stage']==row['stage'] and t['name']=='short_one'
                    and t['slices']=='100' and int(t['device'])==row['device']]
        check(all(float(base[k])==row[k] for k in ('minimum','maximum','phase','source_W','passed')),
              ('motion changed',base['id']))


def run(record=False,workers=1):
    check(1<=workers<=4,'process count')
    tool=h.library()
    h.connect()
    sources,axes,_=jt.series(one,jobs(),workers)
    confirm(sources)
    checks=[veto(k,r) for k in DRIVERS for r in (0.,50.,100.,200.)]
    out=p.cc.write('driver_check',[('groups',lt.columns(sources),False),
              ('members',lt.columns(axes),True),('stop',checks,False)],record)
    receipt('driver_check',INPUTS,dict(tool=tool,axes=len(axes),groups=len(sources)),record,out)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
