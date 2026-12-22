"""Hold out motor groups, timing errors and unavailable brake paths."""
from dataclasses import replace
import argparse
import json
from . import recover as b
from .recover import h,s,st,p,q,check,SCENES,EVIDENCE,receipt,Group,Policy,np,Setting

INPUTS=[*b.INPUTS,b.__file__,__file__,b.RECEIPT,EVIDENCE/'recover-options.csv']
FRESH=range(10240,10256,4)
STRESS=range(10260,10268,4)


def fixed():
    winner=json.loads(b.RECEIPT.read_text())['results']['choice']
    check(winner['acceptable'],'diagnostic only')
    return Policy(2,winner['knee'],winner['width']),Setting(winner['step'],winner['derivative'])


def cases():
    chosen,rest=fixed()
    for i in FRESH:
        for sign in (1,-1):
            for name,net in SCENES.items():
                o=Group(i,'confirmation',s.PLAN,name,net,lead='base')
                for plan,step in [(b.early(),Setting()),(chosen,rest)]:
                    show=i==FRESH[0]and sign==1
                    yield o,replace(plan,sign=sign),step,show
                if i==FRESH[0]:
                    yield replace(o,slices=400),replace(chosen,sign=sign),rest,False
    for i in STRESS:
        for sign in (1,-1):
            plan=replace(chosen,sign=sign)
            for name,src in SCENES.items():
                g=Group(i,'challenge',s.PLAN,name,src,lead='base')
                for bias in (-250,250):
                    yield g,replace(plan,bias=bias),rest,False
                for delay in (1,3,8):
                    yield g,replace(plan,lag=delay),rest,False
                for bad in (1,2,3,4,5,6,7,8,9):
                    # Inject from the start of braking in the observation only.
                    # For 3 and 4 the change is present from first power-up.
                    yield g,replace(plan,fault=bad,start=1060),rest,False
                for tag,config in [('C',dict(capacity=.0004)),('delay',dict(delay=5.e-5,
                                  on=2.5,off=.5)),('plus',dict(brake=src.brake*1.05))]:
                    if not src.brake and tag!='C':continue
                    yield replace(g,case=name+'_'+tag,supply=replace(src,**config)),plan,rest,False


def grids(rows):
    data=[]
    for row in rows:
        if row['grid']==100:continue
        base,=[d for d in rows if d['grid']==100 and all(d[k]==row[k]for k in (
                'device','sign','step','event','lot'))]
        ds={k:abs(row[k]-base[k])for k in ('minimum','maximum','phase','wire_peak','source',
              'sink','retained','average','total_motion','high_band')}
        data.append(dict(id=row['id'],parent=base['id'],**ds,
              consistent=int(base['electrical']==row['electrical'] and
                        (base['retained']>=.5)==(row['retained']>=.5)),
              stable=int(max(ds['minimum'],ds['maximum'])<.1 and
                max(ds[k]for k in ('phase','wire_peak','source','sink'))<1.
                and ds['retained']<.02)))
    return data


def run(workers=1,record=False):
    check(1<=workers<=4,'worker count')
    info=b.library()
    b.connect()
    rows,traces=b.batch(workers,cases())
    out=p.cc.write('brake_trials',[('cases',rows,False),('grid',grids(rows),False),
                     ('traces',traces,True)],record)
    receipt('brake_trials',INPUTS,dict(compiler=info,count=len(rows)),record,out)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
