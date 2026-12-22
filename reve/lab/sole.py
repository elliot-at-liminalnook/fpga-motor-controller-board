"""Trade high contact load for extra toe stroke as an effective behavior target."""
from . import arrival as m
from .arrival import t, fl, dataclass, ct, replace, json, l, s, p, check, EVIDENCE, np, receipt, argparse, product
INPUTS=[*m.INPUTS,m.__file__,__file__,'docs/rev-e/SOLE-TEST.md',EVIDENCE/'arrival.json',
       EVIDENCE/'arrival-cases.csv.gz']
SPRINGS=(12,16,20,24,32,48)
DAMP=(0,40,80,120,160,200,240)
MAX_MM=22.
FILTERS=('standard','fast','slow','early','late','heavy','missing','lying','blank','hard','fine')
CHALLENGE=range(12970,12978)


@dataclass(frozen=True)
class Sole(m.Event):
    serial:int=0
    spring:int=0
    loading:int=0

    def change(self,gear):
        g=l.cohort.rng(self.lot,self.serial,'mechanics',71010)
        k=1000*self.spring*g.uniform(.90,1.10)
        b=self.loading*g.uniform(.8,1.2)
        if self.case=='early':gear=replace(gear,clearance=.005)
        if self.case=='late':gear=replace(gear,clearance=.026)
        if self.case=='blank':gear=replace(gear,clearance=2.)
        if self.case=='heavy':gear=replace(gear,rotor=gear.rotor*2.)
        if self.case=='hard':gear=replace(gear,ground=200000.)
        if self.case=='fine':gear=replace(gear,parts=4)
        K=gear.ground
        return replace(gear,ground=k*K/(k+K) if k else K,
                       compression=b or gear.compression),k,K

    def adapt(self,z,r,law):
        z,r,law=super().adapt(z,r,law)
        if self.case=='missing':law=replace(law,missing=120)
        if self.case=='lying':law=replace(law,delay=40)
        return z,self.change(r)[0],law

    def bare(self):
        with p.j.extended():
            x,_,r,law=l.bench(s.f.ENC,self.lot,self.serial,'M83',12,1.2,scatter=True)
        rig,k,K=self.change(t.start(r))
        return [*t.astuple(rig),x.d.plant.machine.K,law.offset,law.scale],k,K

    def score(self,y,signals,waves):
        super().score(y,signals,waves)
        # Foot variable includes the series combination. Compute the spring-only
        # share of the displacement under the quasi-static division assumption.
        k=1000*self.spring*l.cohort.rng(self.lot,self.serial,'mechanics',71010).uniform(.90,1.10)
        stroke=y['foot_mm']*y['floor_N_m']/k if k else 0.
        y.update(spring=self.spring,k=k,loading=self.loading,stroke_pad_mm=stroke,
                 bottom=int(stroke>MAX_MM),prior_clear=y['clear'])
        y['good']=int(y['good'] and not y['bottom'])
        y['clear']=int(y['clear'] and not y['bottom'])
        y['both']=y['good']*y['stable']
        for row in signals:row.update(spring=self.spring,loading=self.loading)


def schedule(k,b,id,i,lot,case='standard',record=False):
    return Sole(lot,id,GRID[id],record,case,i,k,b)


GRID=t.choices()


def fitting(func,active):
    settings=list(product(SPRINGS,DAMP))
    records=[]
    for j,(k,b) in enumerate(settings):
        axes=[schedule(k,b,active,i,'selection').bare()for i in t.SELECTION]
        mechanism=np.array([x[0]for x in axes],float)
        code=np.array(t.astuple(GRID[active]),float)
        curves=np.zeros((len(axes),len(t.FIELDS)))
        result=func(len(axes),mechanism.ctypes.data,mechanism.shape[1],1,code.ctypes.data,len(code),
                    curves.ctypes.data,len(t.FIELDS))
        check(not result and np.isfinite(curves).all(),'sole estimator')
        fields=dict(zip(t.FIELDS,curves.T,strict=True))
        peak=fields['peak']
        # Estimate implementation stores displacement of the leg, not the
        # foot. A nonnegative damper force gives an upper bound on static
        # deflection from total peak load plus one sampling interval.
        bound=1000.*peak/np.array([z[1] for z in axes])+.5
        good=(fields['complete']>0.)&(bound<=MAX_MM)
        records.append(dict(id=j,spring=k,loading=b,good=int(sum(good)),clear=int(sum(good&(peak<=t.LIMIT))),
                     worst=max(peak),mean=np.mean(peak),stroke_bound_mm=max(bound)))
    return sorted(records,key=t.ranking)


def options(active,passive):
    base=dict.fromkeys([0,*active.values()])
    all_profiles=set()
    for key in base:all_profiles.add((0,0,key))
    for settings in passive:all_profiles.add((*settings,active['feedback']))
    for key in active.values():all_profiles.add((*passive[0],key))
    return sorted(all_profiles)


def stats(rows):
    result=[]
    for k,pack in p.cc.group(rows,['spring','loading']):
        for part in m.summarize(pack):
            use=[y for y in pack if all(y[field]==part[field]for field in
                     ('id','lot','case','L','speed'))]
            check(len(use)==part['n'],'summary')
            result.append(dict(**k,**part,bottom=sum(r['bottom']for r in use),
                     max_pad=max(r['stroke_pad_mm']for r in use),
                     settled=sum(r['resting']for r in use)))
    return result


def selection(record=False,workers=1):
    board=m.library()
    func,quick=t.fit()
    active=json.loads((EVIDENCE/'arrival.json').read_text())['results']['winners']
    table=fitting(func,active['feedback'])
    pick=[(r['spring'],r['loading'])for r in table[:3]]
    jobs=[(i,schedule(k,b,active['feedback'],i,'selection'),1.2,0.)
          for i,(k,b)in product(t.SELECTION,pick)]
    result,_=s.a.collect(jobs,m.evaluate,workers)
    totals=sorted(stats(result),key=t.ranking)
    picked=[(r['spring'],r['loading'])for r in totals]
    files=p.cc.write('sole',[('quick',table,False),('selection',totals,False),
                              ('cases',result,True)],record)
    receipt('sole',INPUTS,dict(tool=board,reduced=quick,active=active,passive=picked,
          candidates=options(active,picked),tested=len(result)),record,files)
    print(totals)


def held(record=False,workers=1):
    board=m.library()
    selection=json.loads((EVIDENCE/'sole.json').read_text())['results']
    active=selection['active']
    pad=selection['passive'][0]
    jobs=[]
    for k,b,u in selection['candidates']:
        for i in t.CONFIRMATION:
            for frac in [0.,.55] if u==active['feedback'] and (not k or [k,b]==pad) else [0.]:
                jobs.append((i,schedule(k,b,u,i,'confirmation',record=i%10==0 and not frac),1.2,frac))
    for i,case,kind,(k,b)in product(CHALLENGE,FILTERS,('feedback','retract'),((0,0),pad)):
        v={'slow':.60,'fast':1.5}.get(case,1.2)
        jobs.append((i,schedule(k,b,active[kind],i,'challenge',case,record=i==12970 and case=='fast'),v,0.))
    result,signals=s.a.collect(jobs,m.evaluate,workers)
    files=p.cc.write('sole_held',[('scores',stats(result),False),('cases',result,True),
                       ('signals',signals,True)],record)
    receipt('sole_held',[*INPUTS,EVIDENCE/'sole.json'],dict(tool=board,jobs=len(result)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--held',action='store_true')
    kw=vars(cli.parse_args())
    (held if kw.pop('held')else selection)(**kw)
