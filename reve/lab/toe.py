"""Physically separate the foot, the spring and the floor in the full switching experiment."""
from . import sole as ss
from .sole import t, fl, l, p, m, s, ct, dataclass, check, json, np, product, replace, receipt, argparse, EVIDENCE
from unittest.mock import patch

INPUTS=[*ss.INPUTS,ss.__file__,__file__,'reve/lab/toe.hpp','docs/rev-e/TOE-TEST.md',
        EVIDENCE/'sole_held.json',EVIDENCE/'sole_held-cases.csv.gz',EVIDENCE/'sole.json']
READ=WRITE=None
FIELDS=('shoe_mass shoe_spring shoe_damping extension_ratio deepest longest damper_J compressive_N '
        'tensile_N check_N balance_shoe_J local_J strain_J total_depth').split()
PADS=((32,160),(32,120),(24,200))
ORIGINAL=m.insert


def extend(body):
    return s.f.a.changed(ORIGINAL(body),
        ('"../../lab/landing.hpp"','"../../lab/toe.hpp"'),
        ('Physical model(r);','Three model(r);'),
        ('Result rec{x.body,x.foot,','Result rec{x.body,model.plate,'))


def library():
    global READ,WRITE
    with patch.object(m,'insert',extend):
        info=m.library()
    lib=ct.CDLL(str(fl.OUT/'bin/arrival.so'))
    WRITE=lib.shoe_parameters
    WRITE.argtypes=[ct.c_double]*4
    WRITE.restype=None
    READ=lib.shoe_out
    READ.argtypes=[ct.c_void_p,ct.c_uint]
    READ.restype=ct.c_uint
    return info


@dataclass(frozen=True)
class Boot(ss.Sole):
    mass:float=.050
    drag:float=0.

    def shoe(self):
        g=l.cohort.rng(self.lot,self.serial,'mechanics',71010)
        return self.mass,1000.*self.spring*g.uniform(.90,1.1),self.loading*g.uniform(.8,1.2),self.drag

    def adapt(self,z,r,law):
        z,prior,law=m.Event.adapt(self,z,r,law)
        # Unlike the lumped target, no floor stiffness or damping is replaced.
        rig=ss.Sole.change(replace(self,spring=0,loading=0),prior)[0]
        if self.case=='lying':law=replace(law,delay=40)
        WRITE(*self.shoe())
        return z,rig,law

    def score(self,y,signals,waves):
        m.Event.score(self,y,signals,waves)
        vals=np.zeros(len(FIELDS))
        check(READ(vals.ctypes.data,len(vals))==0 and np.isfinite(vals).all(),'plate diagnostics')
        check(tuple(vals[:4])==tuple(self.shoe()),'shoe model')
        y.update(dict(zip(FIELDS,vals,strict=True)))
        y.update(spring=self.spring,loading=self.loading,stroke_pad_mm=y['deepest']*1000.,
                 bottom=int(y['deepest']*1000.>ss.MAX_MM),prior_clear=y['clear'])
        y['good']=int(y['good'] and not y['bottom'])
        y['clear']=int(y['clear'] and not y['bottom'])
        y['both']=y['good']*y['stable']
        for row in signals:row.update(spring=self.spring,loading=self.loading)


def schedule(i,k,b,lot='confirmation',case='standard',id=229,keep=False,drag=0.,mass=.050):
    return Boot(lot,id,ss.GRID[id],keep,case,i,k,b,mass,drag)


def run(record=False,workers=1):
    board=library()
    jobs=[(i,schedule(i,k,b,keep=i%10==0),1.2,0.)for i,(k,b)in product(t.CONFIRMATION,PADS)]
    for i,case in product(t.CONFIRMATION,('fine','heavy_plate','fast','rebound')):
        ex=schedule(i,32,160,case=case,drag=1. if case=='rebound'else 0.,
                    mass=.150 if case=='heavy_plate'else .050)
        jobs.append((i,ex,1.5 if case=='fast'else 1.2,0.))
    result,signals=s.a.collect(jobs,m.evaluate,workers)
    score=ss.stats(result)
    comparison={(int(y['device']),int(y['spring']),int(y['loading'])):y
                for y in fl.d.c.tables('sole_held-cases') if y['lot']=='confirmation'
                and y['id']=='229' and not float(y['L'])}
    base={y['device']:y for y in result if y['case']=='standard'and
          (y['spring'],y['loading'])==(32,160)}
    for y in result:
        prev=comparison[y['device'],y['spring'],y['loading']]
        y.update(old_target_N=float(prev['ground']),old_clear=int(prev['clear']),
                 extra_N=y['ground']-float(prev['ground']),
                 difference_N=y['ground']-base[y['device']]['ground'])
    files=p.cc.write('toe',[('cases',result,True),('signals',signals,True),('scores',score,False)],record)
    receipt('toe',INPUTS,dict(plant=board,n=len(result)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
