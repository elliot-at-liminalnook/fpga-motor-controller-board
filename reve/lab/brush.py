"""Compare an invariant cap, driver timing and obtainable series inductors."""
from dataclasses import dataclass,asdict
from itertools import product
from math import exp,expm1,log1p,sqrt
import argparse
import json
import numpy as np

from revd.market.refresh import parse
from ..controller import pulse_dc as limit
from .sources import CACHED,verify
from .records import EVIDENCE,canonical,check,compare,receipt
from .coast_compare import write

STOCK=EVIDENCE/'brush-stock.json'
INPUTS=[__file__,limit.__file__,parse.__code__.co_filename,EVIDENCE/'brushed-sources.json',
        'reve/reference/brushed.tsv','docs/rev-e/BRUSH-TEST.md']
ITEMS={"swpa8040":["Sunlord","SWPA8040S680MT","C36418"],"swpa6045":["Sunlord","SWPA6045S101MT","C60633"],"swpa6028":["Sunlord","SWPA6028S101MT","C114214"],"eb8213":["Texas Instruments","DRV8213DSGR","C22407186"],"eb8833":["Texas Instruments","DRV8833PWPR","C50506"],"eb240":["Texas Instruments","INA240A1DR","C2060769"]}
TARGET=.75


def stock(local,record):
    data=verify('brushed',local=local or record)['sources']
    result={}
    if local or record:
        for key,(maker,mpn,code) in ITEMS.items():
            row=dict(maker=maker,mpn=mpn,code=code)
            detail=parse((CACHED/(key+'.html')).read_bytes(),row)
            check(detail['tiers'] and not detail.get('unverified'),'check assembly offer')
            result[key]=dict(**row,**detail)
        compare(STOCK,canonical(result),record)
    answer=json.loads(STOCK.read_text())
    for key,(maker,mpn,code) in ITEMS.items():
        x=answer[key]
        check(x['sha256']==data[key]['sha256'] and (maker,mpn,code)==(x['maker'],x['mpn'],x['code']),
             'changed identity')
    return answer


@dataclass(frozen=True)
class Filter:
    name:str
    uH:float
    nominal:float
    upper:float
    saturation:float
    heat:float

    def hot(self):
        return self.uH*.8*.7,self.upper*1.25


FILTERS=(Filter('none',0.,0.,0.,100.,100.),Filter('swpa6028',100.,.50,.650,.65,.70),
         Filter('swpa6045',100.,.433,.563,.95,.8),Filter('swpa8040',68.,.196,.255,1.45,1.25))
# R, L, winding at 20 C are a working fit to the 6 V gears. Input
# inductance and resistance bounds need individual qualification.
BRIDGES={'eb8833':(.49,.74),'eb8213':(.37,.67)}
SPEED=(.0,.7,1.6,2.5)


def bound(hz,extra,emf):
    return limit.Boundary(6.3,TARGET,3.25,(52.+extra)*1.e-6,hz,emf,.4e-6)


def edges(i,emf,duty,resistance,inductance,hz,bus,early=0.):
    # Piecewise time integration in seconds, independent of the ceiling expression.
    first=(1.-duty)/(2.*hz)
    answer=[i]
    for dt,voltage in [(first-early,0.),(duty/hz,bus),(first+early,0.)]:
        check(dt>=-1.e-15,'width')
        fixed=(voltage-emf)/resistance
        i=fixed+(i-fixed)*exp(-resistance*dt/inductance)
        answer.append(i)
    return answer


def stationary_mean_ceiling(R,L,f,V,E,maximum=TARGET):
    z=R/L/f
    margin=(maximum*R+E)/V
    if not 0<margin<1:return 0. if margin<=0 else (V-E)/R
    d=-log1p(margin*expm1(-z))/z
    return (V*d-E)/R


def dc(R,L,f,V,mean,E=0.):
    # Stationary pulse train, constant induced voltage.
    a,_,_,b=edges(0.,E,(mean*R+E)/V,R,L,f,V)
    initial=b/(-expm1(-R/L/f))
    q=edges(initial,E,(mean*R+E)/V,R,L,f,V)
    check(abs(q[-1]-initial)<1.e-12,'periodic')
    return max(q),min(q)


def periodic(offers):
    for (bridge,paths),part,hz,motor in product(BRIDGES.items(),FILTERS,(40000,80000),(65,250,650)):
        for condition in ('nominal','low_L','hot'):
            high=condition=='hot'
            u,d=part.hot() if high else (part.uH,part.nominal)
            if condition=='low_L':u*=.56
            r=(5.2 if high else 4.)+paths[int(high)]+d
            inductance=1.e-6*(motor*(.8 if condition!='nominal' else 1.)+u)
            v=6.3 if condition=='low_L' else 6.
            critical=stationary_mean_ceiling(r,inductance,hz,v,0.)
            a,b=dc(r,inductance,hz,v,.60)
            test=dc(r,inductance,hz,v,critical)[0]
            check(abs(test-TARGET)<1.e-10,'mean threshold')
            yield dict(bridge=bridge,filter=part.name,kHz=hz/1000.,winding_uH=motor,
                 condition=condition,added_uH=u,series=r,voltage=v,mean_limit=critical,
                 high=a,low=b,above=int(a>TARGET),
                 part_USD=offers[part.name]['tiers'][0][1] if part.uH else 0.,
                 saturation_ok=int(part.saturation>=TARGET),heat_at_peak=int(part.heat>=TARGET),
                 static_loss_mW=.60**2*d*1.e3)


def cases():
    for part,f,e in product(FILTERS,(40000,80000),SPEED):
        b=bound(f,part.hot()[0],e)
        margin=0;count=0
        try:
            ticks=b.ticks(1024)
            duty=ticks/1024.
            for R,u,h,i,emf,voltage,delta in product(
                  [3.25,4.,5.,6.2],[52.,65.,250.,650.],[.56,.8,1.,1.2],
                  [-.75,-.25,0.,.25,.75],[-e,0.,e],[5.4,6.,6.3],[0.,.1e-6,.4e-6]):
                args=i,emf,duty+delta*f,R,(u+part.uH*h)*1.e-6,f,voltage
                q=edges(*args)
                high=max(map(abs,q[1:]))
                check(high<=TARGET+1.e-12,('invariant',high,args))
                margin=max(margin,high)
                count+=1
            ideal=b.ceiling()+f*b.extra_seconds
            contact=max(edges(TARGET,-e,ideal,b.resistance,b.inductance,f,b.voltage)[1:])
            check(abs(contact-TARGET)<1.e-10,'tight limit')
            violates=(.75,-e,duty+f*.4e-6,b.resistance,b.inductance,f,b.voltage)
            upper=max(edges(*violates)[1:])
            miss=max(edges(*violates,early=min(.25e-6,(1.-duty-f*.4e-6)*.45/f))[1:])
            inspect=max(edges(.75,-e,duty+f*.4e-6,b.resistance,b.inductance*.5,f,b.voltage)[1:])
            supply=max(edges(.75,-e,duty+f*.4e-6,b.resistance,b.inductance,f,7.2)[1:])
            moving=max(edges(.75,-max(e,2.55),duty+f*.4e-6,b.resistance,b.inductance,f,b.voltage)[1:])
        except limit.Unsupported:
            check(e>b.resistance*b.peak,'unexpected refusal')
            ticks=None
            upper=miss=inspect=supply=moving=''
        yield dict(filter=part.name,kHz=f/1000.,back_V=e,width=ticks,
                  count=count,envelope_A=margin if ticks else '',upper_A=upper,early_A=miss,
                  half_L_A=inspect,supply_A=supply,motion_A=moving)


def run(local=False,record=False):
    offers=stock(local,record)
    grid=list(periodic(offers))
    bounds=list(cases())
    files=write('brush',[('periodic',grid,False),('interval',bounds,False)],record)
    receipt('brush',INPUTS+[STOCK],dict(tests=sum(z['count'] for z in bounds),
            parts=[asdict(x) for x in FILTERS],paths=BRIDGES),record,files)
    print(len(grid),sum(z['count'] for z in bounds))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--local',action='store_true')
    run(**vars(cli.parse_args()))
