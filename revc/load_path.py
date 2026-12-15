"""Compare how a parked joint transfers load after either holding path breaks.

No brake or mounting is qualified. The parked calculation assumes both
preloads have been achieved, independently observed and mechanically retained.
"""
import argparse
from dataclasses import dataclass,replace
import itertools
import math
from . import support
from .baseline import rounded,save,tab
from .held import HERE,ROOT,EVIDENCE,digest,need,data_hash,canonical

LOAD=17.28
K=21762.478
PAPERS={
    'kpm':('Kendrion PM Line, 17 November 2025 p9',
         'https://www.kendrion.com/en/productfinder/group/product?cHash=17cc24196b1637f421bd966ca1c74d40&tx_avsite_directdownload%5Baction%5D=directDownload&tx_avsite_directdownload%5Bcontroller%5D=Download&tx_avsite_directdownload%5Bdownloadfile%5D=1547&type=1646138079',
         '4bb5629d4cad83665980c45c179fead08078beebf6f27e67d4af8c1542401d3b'),
    'kpmops':('BA 86 611..H00, 13 September 2021 pp9,35,37-38',
         'https://www.kendrion.com/en/productfinder/group/product?cHash=b3bb4913bcdcfcd310323b3f212012f4&tx_avsite_directdownload%5Baction%5D=directDownload&tx_avsite_directdownload%5Bcontroller%5D=Download&tx_avsite_directdownload%5Bdownloadfile%5D=1080&type=1646138079',
         '20c323140612b4a30e6ff3071090445ab5d2b4f27348933c5b34cc13852df7f8'),
    'ringsIR':('RINGSPANN IR, p1',
         'https://static-files.ringspann.com/Datasheet-IR-843.pdf',
         '63d1013178e87b699a46db28fe16d33c2c2cbc051b7c607ac15d3ab4fb5418e5')}


@dataclass(frozen=True)
class Path:
    size:int
    ratio:int
    stiffness:float
    hot:float=.9

    def __post_init__(self):
        need(self.size in support.BRAKES and 1<=self.ratio<=20 and
             self.stiffness>0. and .7<=self.hot<=1.,'Brake path')
        need((self.size<120)==(self.ratio>1),'Geared and direct examples')

    @property
    def f(self):return support.BRAKES[self.size]

    @property
    def pull(self):return self.f['pull_W']

    @property
    def name(self):return f'{self.size}x{self.ratio}'

    @property
    def transfer(self):
        # Trial reserve for the secondary gearing, separate from temperature.
        return .9 if self.ratio>1 else 1.

    @property
    def static(self):return self.f['nominal_Nm']*self.hot*self.transfer*self.ratio

    @property
    def reflected(self):return self.f['J_micro']*1.e-6*self.ratio**2


PRIMARY=Path(80,12,K)
OPTIONS=[Path(z,g,4000.) for z,g in ((70,14),(80,10),(80,12),(90,6),(90,8),(90,10),(100,4),(100,5),(100,6),(100,8))]
OPTIONS.extend(Path(z,1,K) for z in (120,140))


@dataclass(frozen=True)
class Event:
    load:float=LOAD
    fraction:float=0.
    gap_deg:float=0.
    release_J:float=0.

    def __post_init__(self):
        need(self.load>0. and 0.<=self.fraction<=1. and self.gap_deg>=0. and self.release_J>=0. and
             not(self.fraction and self.gap_deg),'Preloaded path cannot have slack in the load direction')

    def result(self,path):
        # Positive torque pulls down. Undamped spring. One-way peak at rest.
        t=self.load
        k=path.stiffness
        g=math.radians(self.gap_deg)
        deficit=t*(1.-self.fraction)
        amp=math.sqrt(deficit**2+2.*k*(t*g+self.release_J))
        strain=(deficit+amp)/k
        step=g+strain
        moment=t+amp
        work=t*self.fraction*strain+.5*k*strain**2
        need(abs(work-self.release_J-t*step)<1.e-8 and abs(moment-t*self.fraction-k*strain)<1.e-8,
             'Lost energy in passive catch')
        return step,moment


def transfer(primary,other,load,secondary_fraction,returned,shock=0.):
    """Each result assumes the opposite path failed instantaneously."""
    f=secondary_fraction
    need(0.<=returned<=1. and 0.<=f<=1.,'Split and fraction of released elastic energy')
    p=Event(load,1.-f,release_J=shock+returned*.5*(load*f)**2/other.stiffness)
    s=Event(load,f,release_J=shock+returned*.5*(load*(1.-f))**2/primary.stiffness)
    return p.result(primary),s.result(other)


def capacity(a,b,share,error,returned,travel_deg):
    """Worst allowable load from either break, no further impact energy.

    At fixed preload fractions, demand scales linearly with original load.
    Evaluate the unfavorable endpoint of the actual load share for each path.
    """
    need(travel_deg>0. and 0.<=error<=.2 and share-error>0 and share+error<1.,'Two loaded paths')
    p=transfer(a,b,1.,share+error,returned)[0]
    s=transfer(a,b,1.,share-error,returned)[1]
    travel=math.radians(travel_deg)
    return min(a.static/p[1],travel/p[0]),min(b.static/s[1],travel/s[0])


def optimum(a,b,error,returned,travel_deg):
    """The two admissible loads are monotone in opposite directions."""
    lo,hi=error+.05,1.-error-.05
    for _ in range(45):
        mid=.5*(lo+hi)
        p,s=capacity(a,b,mid,error,returned,travel_deg)
        if p>s:lo=mid
        else:hi=mid
    share=(lo+hi)*.5
    return share,min(capacity(a,b,share,error,returned,travel_deg))


def response(path,t,present,gap,shock):
    e=Event(t,present,gap,shock)
    q,m=e.result(path)
    return rounded(dict(support=path.name,rate_Nm_rad=path.stiffness,load_Nm=t,
        share_before=present,slack_deg=gap,incident_J=shock,available_Nm=path.static,
        peak_required_Nm=m,travel_if_stuck_deg=math.degrees(q),remaining_Nm=path.static-m,
        slip='unresolved' if m>path.static else 'within assumed capacity'))


def catch_rows():
    for p in OPTIONS:
        for k,t,shock in itertools.product([4000.,K],[LOAD,1.2*LOAD],[0.,.005,.05]):
            for share,gap in [(0.,x) for x in (0.,.05,.15,.33)]+[(f,0.) for f in (.5,.9,1.)]:
                yield response(replace(p,stiffness=k),t,share,gap,shock)


def holding():
    for candidate in OPTIONS:
        for k,hot,error,returned,travel in itertools.product((4000.,K),(.7,.9),(0.,.05),(0.,1.),(.1,1.)):
            a=replace(PRIMARY,hot=hot)
            b=replace(candidate,stiffness=k,hot=hot)
            best,limit=optimum(a,b,error,returned,travel)
            p=transfer(a,b,LOAD,best+error,returned)[0]
            s=transfer(a,b,LOAD,best-error,returned)[1]
            eq=min(capacity(a,b,.5,error,returned,travel))
            f=min(a.static,b.static)/(1.30*1.25)
            need(limit>=eq-1e-10,'Unsuccessful split search')
            yield rounded(dict(support=b.name,original=a.name,rate_Nm_rad=k,torque_scale=hot,
                 share_error=error,spring_return=returned,travel_limit_deg=travel,
                 primary_Nm=a.static,support_Nm=b.static,secondary_share=best,maximum_load_Nm=limit,
                 equal_share_Nm=eq,separate_test_load_Nm=f,combined_load_Nm=min(limit,f),
                 primary_left_Nm=p[1],primary_deg=math.degrees(p[0]),
                 second_left_Nm=s[1],second_deg=math.degrees(s[0]),
                 fits_load=int(min(limit,f)>=LOAD),fits_plus20=int(min(limit,f)>=1.2*LOAD),
                 extra_body_g=b.f['mass_g'],less_than_140_g=support.BRAKES[140]['mass_g']-b.f['mass_g'],
                 extra_open_W=b.f['open_W'],extra_release_W=b.pull,reflected_kgm2=b.reflected))


def moving():
    """Shaft already gone, brake not yet carrying the joint. No motor action."""
    for b in OPTIONS:
        for timing,derate,speed in itertools.product(('mean','later','slow'),(.7,.9),(0.,1.,12.)):
            c=support.Case(size=b.size,gear=b.ratio,initial=speed,output=b.ratio==1,
                     variant='slow' if timing=='slow' else 'dc',
                     hot=derate*b.transfer,delay_ms=3. if timing=='later' else 0.,
                     time_scale=1.2 if timing=='later' else 1.)
            # Only the load and the independently attached rotor remain.
            J=.18+b.reflected
            _,_,delay,ramp,_=c.capacities()
            bound=(speed+(delay+ramp)*LOAD/J)*b.ratio*60./math.tau
            derate_speed=1. if bound<b.f['first_rpm'] else .85 if bound<b.f['second_rpm'] else .7
            torque=b.static*derate/.9*derate_speed if bound<=b.f['max_rpm'] else 0.
            r=support.arrest(J,LOAD,speed,torque,delay,ramp)
            ok=math.isfinite(r.angle)
            yield rounded(dict(support=b.name,timing=timing,scale=derate,initial_rad_s=speed,
                 inertia_kgm2=J,initial_load_Nm=LOAD,upper_rpm=bound,maximum_rpm=b.f['max_rpm'],
                 delay_ms=delay*1000.,rise_ms=ramp*1000.,effective_Nm=torque,
                 travel_deg=math.degrees(r.angle) if ok else '',absorbed_J=r.brake_J if ok else '',
                 first_energy_band_J=b.f['work_J'],stop_ms=r.time*1000. if ok else '',
                 result='unscored speed' if not torque else 'insufficient torque' if not ok else
                      'outside first speed band' if derate_speed!=1. else 'above energy' if r.brake_J>b.f['work_J']
                      else 'estimate only'))

def robust(paths,error,returned,travel_deg):
    """One fixed preload target for all allowed stiffness combinations."""
    need(paths and 0.<=error<=.2,'Robust comparison')
    def ends(f):
        v=[capacity(a,b,f,error,returned,travel_deg) for a,b in paths]
        return min(x for x,y in v),min(y for x,y in v)
    lo,hi=error+.05,1.-error-.05
    for _ in range(46):
        f=.5*(lo+hi)
        p,s=ends(f)
        if p>s:lo=f
        else:hi=f
    f=.5*(lo+hi)
    return f,min(ends(f)),min(ends(.5))


def sharing():
    primary=PRIMARY
    for candidate in OPTIONS:
        for domain,hot,error,travel in itertools.product(['fixed primary','both uncertain'],(.7,.9),
                                                          (.025,.05,.10),(.1,1.)):
            a=replace(primary,hot=hot)
            b=replace(candidate,hot=hot)
            paths=[(replace(a,stiffness=k),replace(b,stiffness=j))
                  for k,j in itertools.product([K] if domain=='fixed primary' else [4000.,K],[4000.,K])]
            f,maximum,equal=robust(paths,error,1.,travel)
            first=(0.,0.)
            second=(0.,0.)
            for left,right in paths:
                u=transfer(left,right,LOAD,f+error,1.)[0]
                v=transfer(left,right,LOAD,f-error,1.)[1]
                first=tuple(max(x,y) for x,y in zip(first,u))
                second=tuple(max(x,y) for x,y in zip(second,v))
            static=min(a.static,b.static)/(1.30*1.25)
            yield rounded(dict(support=candidate.name,domain=domain,scale=hot,error=error,travel_deg=travel,
                 fraction=f,primary_peak_Nm=first[1],support_peak_Nm=second[1],
                 primary_travel_deg=math.degrees(first[0]),support_travel_deg=math.degrees(second[0]),
                 equal_load_Nm=equal,capacity_Nm=maximum,diagnostic_Nm=static,net_Nm=min(maximum,static),
                 meets=int(min(maximum,static)>=LOAD),plus20=int(min(maximum,static)>=LOAD*1.2)))


def tolerance():
    """Offset of the two locked spring origins for a prescribed load split.

    Ignores any extra motion in pads, teeth, bearings, and housings unless
    included in the stated rates. Never infer support force from angle alone.
    """
    for kp,ks,f,bits in itertools.product([4000.,K],[4000.,K],[.28,.36,.50],[14,16,18,20]):
        k=kp*ks/(kp+ks)
        offset=LOAD*(f/ks-(1.-f)/kp)
        lsb=math.tau/2**bits
        yield rounded(dict(primary_K=kp,secondary_K=ks,fraction=f,bits=bits,
             offset_mrad=offset*1000.,one_count_mrad=lsb*1000.,one_count_Nm=lsb*k,
             one_count_share=lsb*k/LOAD,angle_for_five_percent_mrad=1000.*LOAD*.05/k,
             one_count_fits=int(lsb*k<LOAD*.05)))


def alternate():
    """Hold both stiffnesses uncertain. Count both brake bodies and their electrical loads."""
    for motor,gear in [('H',12),('H',8),('arm',8)]:
        t,scale,sizes,alternatives,base=(LOAD,1.,(80,90,100),[(80,10),(80,12),(90,8),(90,10),(100,5),
             (100,6),(100,8),(120,1),(140,1)],80) if motor=='H' else (3.2,.25,(50,60,70),
             [(50,12),(60,6),(60,8),(70,3),(70,4),(80,3),(90,2)],60)
        lower,upper=4000.*scale,K*scale
        for pn,(sn,ratio),hot in itertools.product(sizes,alternatives,(.9,.7)):
            p=Path(pn,gear,upper,hot)
            s=Path(sn,ratio,upper,hot)
            paths=[(replace(p,stiffness=i),replace(s,stiffness=j))
                    for i,j in itertools.product((lower,upper),repeat=2)]
            f,m,e=robust(paths,.05,1.,1.)
            static=min(p.static,s.static)/1.625
            mass=p.f['mass_g']+s.f['mass_g']
            opened=p.f['open_W']+s.f['open_W']
            def diff(k):return p.f[k]+s.f[k]-support.BRAKES[base][k]
            yield rounded(dict(job=motor,primary=p.name,support=s.name,torque_scale=hot,goal_Nm=t,
                secondary_share=f,capacity_Nm=m,equal_nominal_Nm=e,static_diagnostic_Nm=static,
                load_limit_Nm=min(m,static),fits_load=int(min(m,static)>=t),
                fits_plus20=int(min(m,static)>=1.2*t),min_stiffness=lower,max_stiffness=upper,
                two_bodies_g=mass,open_W=opened,pull_W=p.pull+s.pull,
                both_reflected_kgm2=p.reflected+s.reflected,
                extra_g=diff('mass_g'),extra_open_W=diff('open_W'),extra_pull_W=diff('pull_W'),
                extra_reflected_kgm2=p.reflected+s.reflected-support.BRAKES[base]['J_micro']*1.e-6*gear**2))


def verify(record=False,local=False):
    docs=dict(PAPERS)
    for name,h in support.SOURCES.items():
        docs[name]=('See support sources in datasheet-log.md','',h)
    if local:
        for k,(_,_,h) in docs.items():
            p=ROOT/'docs/datasheets/revc'/(k+'.pdf')
            need(p.is_file() and digest(p)==h,'Missing or changed source '+k)
    items=[HERE/'load_path.py',HERE/'support.py',support.TABLE,support.PROFILES]
    meta=dict(inputs={str(p.relative_to(ROOT)):digest(p) for p in items},sources=docs,tables={})
    for k,x in [('catch',catch_rows()),('holding',holding()),('moving',moving()),
                ('sharing',sharing()),('tolerance',tolerance()),('alternate',alternate())]:
        rows=list(x)
        body=tab(rows)
        save(EVIDENCE/('path-'+k+'.csv'),body,record)
        meta['tables'][k]=data_hash(body.encode())
        print(k,len(rows))
    save(EVIDENCE/'load-path.json',canonical(meta),record)
    print('Source hashes verified' if local else 'SKIPPED original sheets. Use --local.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--local',action='store_true')
    verify(**vars(p.parse_args()))
