"""Select stock strips and a gear/drum pair before any coupled job is opened."""
from dataclasses import dataclass, replace, asdict
from itertools import product
import csv,json
import numpy as np
from .refresh import ROOT
from .. import assembly as A, panel, drives, leaf, study as T

with (ROOT/'goods.csv').open() as f:
    GOODS = {r['key']:r for r in csv.DictReader(f)}
SPECS=json.loads((ROOT/"specs.json").read_text())
STEEL = {k:float(r['mpn'].split('-')[1])*25.4e-6 for k,r in GOODS.items()
         if r['maker']=='Starrett'}
E = 200e9   # tempered steel scenario, no mill cert
W = .0127
TARGET = (leaf.SOFT.rate,6500.,125.)
TRAIN, TEST = 991667133, 991667859


def rate(t,L):
    return 2*E*W*(t/L)**3


def paid(key,n):
    return next(float(p) for q,p in reversed([x.split(':') for x in GOODS[key]['usd'].split()]) if int(q)<=n)


def cuts(spec,n):
    # Reserve both rounded ends. Two strips per stage. No credit for nesting different lengths.
    total={}
    for key,L in spec:
        pieces=int(.290/(L+.011))   # 5 mm each clamp and 1 mm cut
        total[key]=total.get(key,0)+int(np.ceil(2*n/pieces))
    return total


@dataclass(frozen=True)
class Stock(A.Layout):
    stiff:float=.000254
    stiff_length:float=.022
    guide_length:float=.043

    @property
    def spring(self):
        return rate(self.blade,self.length)

    def stock_guide(self,z,f,w):
        t=self.thickness+.000010*z['guide']
        L=self.guide_length*(1+z['long'])+.00010*z['length']
        k=rate(t,L)
        limit=np.pi**2/12*L*k
        stress=3*E*t*.008/L**2
        return dict(guide=k,limit=limit,parasitic=.6*.008**2/L,
            pivot=.2*f['bind']+.05*f['unseated'],guide_stress=stress,
            guide_ok=(stress<w.temper)&(limit>abs(w.axial))&(k>=20.)&(k<220.))

    def stock_springs(self,z,f,w,m):
        # Same gauge means shared sheet error. Separate contact gap and mounting errors.
        a=self.blade+.000012*z['strip']
        b=a if self.blade==self.stiff else self.stiff+.000012*z['blade2']
        L=self.length*(1+z['long'])+.00012*z['length']+.12*m['settle']
        H=self.stiff_length*(1+z['long'])+.00012*z['end']+.12*m['settle']
        k,h=rate(a,L),rate(b,H)
        knee=np.maximum(.00006,self.engagement+.15*z['thin']+.2*m['settle']+
                        .00004*z['end']+.0006*f['unseated'])
        x=np.minimum((6.9+knee*h)/(k+h),6.9/k)
        stress=3*E*np.maximum(a*x/L**2,b*np.maximum(0.,x-knee)/H**2)
        return dict(k1=k,k2=h,knee=knee,extension=x,stress=stress,
                    spring_ok=(stress<w.temper)&(x<.0026))


def blades(seed,robust):
    z=A.variables(A.shop.Batch(seed,40,24),A.World())
    d1,d2,d3=(z[k]*int(robust) for k in ('strip','blade2','guide'))
    # Nominal solutions rounded to printable 0.5 mm increments, plus neighbors.
    def options(keys,target,lo,hi):
        for k in keys:
            optimal=STEEL[k]*(2*E*W/target)**(1/3)
            for j in range(-2,3):
                L=(round(optimal*2000)+j)/2000
                if lo<=L<=hi:
                    yield k,L
    choices=[*options(('s8','s10','s12'),TARGET[0],.023,.041)]
    extra=[*options(('s8','s10','s12'),TARGET[1],.017,.034)]
    guide=[*options(['s5'],TARGET[2],.038,.046)]
    for spec in product(choices,extra,guide):
        (i,L),(j,H),(g,G)=spec
        a=STEEL[i]+12e-6*d1
        b=STEEL[j]+12e-6*(d1 if i==j else d2)
        c=STEEL[g]+10e-6*d3
        k,h,p=rate(a,L),rate(b,H),rate(c,G)
        x=np.minimum((6.9+.00075*h)/(k+h),6.9/k)
        stress=3*E*np.maximum.reduce([a*x/L**2,b*np.maximum(0.,x-.00075)/H**2,c*.008/G**2])
        bad=(stress>965e6)|(p*G*np.pi**2/12<1.765197)|(p>=220)|(x>.0026)
        err=np.max(abs(np.array([k/TARGET[0],h/6500,p/125])-1),axis=0)
        cash=sum(paid(key,n)*n for key,n in cuts(spec,9).items())/9
        # Units of loss: 1 percentage point of p95 mismatch per dollar of stock.
        loss=float(np.quantile(err,.95)+4*bad.mean()+.01*cash)
        yield dict(spec=spec,loss=loss,p95=float(np.quantile(err,.95)),bad=float(bad.mean()),
                   per_start=cash,stress95=float(np.quantile(stress,.95)/1e6))


def motors():
    for key in ('drum50','drum75','drum100','drum100s'):
        o=drives.overview(key)
        part='g'+str(drives.PATHS[key].gear)
        T.require(int(GOODS[part]['mpn'])==drives.GEARS[drives.PATHS[key].gear][0],'drive mismatch')
        spec=SPECS[part]
        T.require(list(drives.GEARS[drives.PATHS[key].gear][1:])==
            [spec[a] for a in ('ratio','rpm','efficiency_point_kgf_cm','loaded_rpm','loaded_A')],
            'catalogue and existing drive model disagree')
        # Require headroom at the 6.55 N request if torque per amp falls by 20%.
        o.update(part=part,price=paid(part,9),weak_N=.8*o['moving_N'])
        yield o


def select():
    pool=list(motors())
    out={}
    for label in ('catalog','robust'):
        robust=label=='robust'
        possible=[o for o in pool if o['weak_N' if robust else 'moving_N']>=6.55]
        drive=max(possible,key=lambda o:o['free_mm_s']/o['price'])
        candidates=sorted(blades(TRAIN,robust),key=lambda b:b['loss'])
        out[label]=dict(motor=drive['motor'],pick=candidates[0],search=candidates)
    return dict(choices=out,motors=pool)


def recipe(label,search):
    if label=='reference': return label
    r=panel.recipe('default')
    if label=='ideal': return r
    a=search['choices'][label if label in ('catalog','robust') else 'robust']
    (i,L),(j,H),(g,G)=a['pick']['spec']
    s=Stock(**(asdict(r.layout)|dict(blade=STEEL[i],length=L,stiff=STEEL[j],stiff_length=H,
        end_rate=rate(STEEL[j],H),thickness=STEEL[g],guide_length=G,guide_rate=rate(STEEL[g],G),
        drive={'alternate':'drum50','kit':'drum100s'}.get(label,a['motor']),
        cpr=SPECS['kit']['counts_motor_rev'] if label=='kit' else 2**SPECS['mt6701']['bits'])))
    return replace(r,label=label,layout=s,world=replace(r.world,
         temper=550e6 if label=='weak' else r.world.temper))
