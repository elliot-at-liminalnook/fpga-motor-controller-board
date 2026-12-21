"""Transform a build cohort into physical parameters. All internal dimensions SI.

Published measurements constrain only indicated components. Incidence,
correlation and assembly mechanics are explicit engineering hypotheses.
See docs/rev-d/BUILD.md. Forbidden inputs to the diagnostic algorithm.
"""
from __future__ import annotations
from dataclasses import dataclass,replace
import numpy as np
from . import shop,leaf,drives
from .study import require


@dataclass(frozen=True)
class Layout:
    name: str
    guide: str         # pivot, printed, thin, wide or fold
    location: str      # pins, slot or nest
    drive: str         # path in drives.py
    route: str         # tied, remote, takeup or rack
    capture: bool      # shoulder sleeve, captive leaf, captured plugs
    register: float    # pair of nominal diametral allowances in one field
    spacing: float=.030
    guide_rate: float=60.
    blade: float=.0002
    length: float=.0245
    end_rate: float=6500.
    engagement: float=.00075
    cpr: int=16384
    normal_scale: float=1.
    stroke: float=.00865
    preload: float=.65
    thickness: float=.00012
    kinematic: float=1.

    @property
    def spring(self):
        return leaf.SOFT.rate*(self.blade/.0002*.0245/self.length)**3


BASE=Layout('pins','pivot','pins','drum100s','tied',False,.00036)
SEAT=Layout('seat','pivot','slot','drum100s','takeup',True,.00072)
WIDE=Layout('cassette','wide','nest','drum100s','takeup',True,.00086,guide_rate=125.)
FOLD=replace(WIDE,name='fold',guide='fold',guide_rate=59.,thickness=.0001)
THIN=replace(WIDE,name='thin',guide='thin',guide_rate=60.,thickness=.0001)
PLASTIC=replace(WIDE,name='print',guide='printed',guide_rate=93.,capture=False)
RACK=replace(WIDE,name='rack',route='rack',drive='rack')
REMOTE=replace(SEAT,name='remote',route='remote',drive='remote')
ALL={x.name:x for x in [BASE,SEAT,THIN,WIDE,FOLD,PLASTIC,RACK,REMOTE]}


@dataclass(frozen=True)
class World:
    variability: float=1.
    errors: float=1.
    wear: float=0.         # scenario, not elapsed years or cycles
    material: str='PLA'
    axial: float=1.765197 # half of 360 g
    temperature: float=0.
    cell_sd: float=.005   # electronics and mounting, not catalogue tolerance
    gear_sd: float=.27
    bridge_mass: float=.015
    obstruction: float=0.
    temper: float=965.e6
    slip_scale: float=1.
    preload_scale: float=1.
    group_scale: float=1.
    bad_jig: float=0.
    workflow: str='default'
    span_band: float=.001 # bounded uniform raw cell full-scale gain tolerance


# Assign keys once. Correlation fractions are variance shares, not
# correlations estimated from a field study.
FIELDS={
    'fastener':.40,'nut':.30,'seat':.25,'cable':.30,'bearing':.10,'adhesive':.12,
    'cast':.50,'cavity':.4,'cavity2':.1,'mix':.5,'angle':.20,'position':.1,
    'copper':.35,'magnet':.40,'dry':.30,'viscous':.30,'loss':.35,'flank':.3,
    'amplifier':.5,'zero':.4,'bend':.3,'hys':.4,'ripple':.2,'eccentric':.3,
    'digitizer':.2,'current':.4,'mass':.5,'thrust':.2,'section':.3,'gearshift':.35,
    'sleeve':.4,'end':.25,'support':.45,'bias':.3,'length':.17,'brake':.23,
    'noise':.15,'shear':.3,'elastic':.45,'face':.3,'relax':.3,'output':.2,
}
FRESH={'fastener','nut','seat','cable','bearing','adhesive','angle','position','end',
       'eccentric','thrust','brake','output'}
BANDS=['strip','blade2','guide','gain','offset','temp','memory','temp_gain','pawl']
# Per-attempt scenarios. There is no observed novice frequency model.
#                 exposed, captive   (both multiplied by the scenario rate)
FAULTS={
    'reverse':(.012,.0004),'polarity':(.010,.0004),'routing':(.030,.002),
    'unseated':(.025,.005),'washer':(.021,.001),'wrong':(.011,.002),
    'pad':(.020,.007),'bridge':(.007,.002),'bind':(.018,.004),
    'loose':(.019,.003),'backwards':(.012,.001),'snag':(.009,.002),
    'shorted':(.006,.002),'missing':(.009,.001),'sensor_gap':(.013,.004),
    'swapped':(.006,.001),'stuck_side':(.007,.002),'weak':(.005,.002),
}


def variables(batch:shop.Batch,world=World()):
    w=world
    require(w.variability>=0. and 0.<=w.group_scale<=1. and 0.<=w.wear<=2.
            and w.errors>=0. and w.preload_scale>0.,'distribution')
    z=shop.printed(batch,w.material,w.variability)
    for j,(name,f) in enumerate(FIELDS.items()):
        z[name]=batch.normal(100+j,f*w.group_scale,name in FRESH)*w.variability
    for j,name in enumerate(BANDS):
        z[name]=batch.band(200+j,.8*w.group_scale)*w.variability
    # A common skill multiplier, independent per-defect opportunity.
    z['skill']=np.exp(.6*batch.values(311,shared=True)-.18)
    for j,k in enumerate(FAULTS):
        z['fault_'+k]=batch.u(320+j,renew=k not in ('wrong','weak','bridge','shorted'))
    # The independent scale is shared across a system. A mistake is common.
    z['jig']=.0015*batch.values(400,shared=True)+w.bad_jig
    z['tool_error']=.002*batch.values(401,shared=True)
    return z


def issues(z,spec,world,force=None):
    f={}
    for key,rates in FAULTS.items():
        require(world.workflow in ('default','exposed','captive'),'workflow')
        rate=rates[int(spec.capture if world.workflow=='default' else world.workflow=='captive')]
        if key=='routing' and spec.route=='rack': rate=0.
        roll=z['fault_'+key]
        if force is not None:
            f[key]=np.full(len(roll),key in force)
        else:
            f[key]=roll<np.clip(world.errors*rate*z['skill'],0.,1.)
    return f


def surroundings(z,s,f,w):
    """Registration, interference, fastener support and travel."""
    captive=s.capture
    # Diameter does not measure placement. Actual spacing model is a
    # separate hypothesis based on outside dimensions and local offsets.
    span=s.spacing*z['long']+z['location']
    x=z['first']+s.register
    y=z['second']+s.register
    left=x.min(1)
    right=y.min(1)
    # Opposed cylindrical pins require enough radial freedom on both.
    clearance=.5*(x[:,0]+y[:,0])
    if s.location=='pins':
        fit=(np.minimum(left,right)>=.000020)&(np.maximum(x.max(1),y.max(1))<=.00020)
        fit&=(abs(span)+.000020<=clearance)
        side=(np.maximum(left,0.)+np.maximum(right,0.))*.25
        side+=abs(span)*.5
    elif s.location=='slot':
        # A round hole and a relieved longitudinal slot. Preload seats
        # the two pin faces. The load still has to stay on that side.
        fit=(np.minimum(left,y[:,1])>=.00010)&(abs(span)<.00075)
        side=abs(.25*(x[:,1]-y[:,1]))+.000015*abs(z['seat'])
    elif s.location=='nest':
        fit=(np.minimum(left,right)>=.00010)&(abs(span)*.5+.00003<.5*np.minimum(x[:,0],y[:,0]))
        # Separate three edge stops, holes only clear the sleeves.
        side=abs(z['location'])*.50+.000010*abs(z['seat'])
    else: raise ValueError('register type')
    # Three mm fastener, provisional 0.10 N m and K=0.2. This calculates
    # a distribution of forces and does not specify a user torque.
    torque=.10*w.preload_scale*np.exp(.34*z['fastener'])
    clamp=torque/(.003*.20*np.exp(.22*z['nut']))
    clamp*=np.where(f['loose'],.06,1.)
    sleeve=captive&~f['washer']
    clamp*=np.where(sleeve,1.-.015*w.wear,1.-.17*w.wear)
    plastic=np.where(sleeve,np.minimum(clamp,28.+3.*z['sleeve']),clamp)
    bow=plastic/(24.e-6)*.004/1.4e9
    settle=side+abs(bow-.000004)+.0006*f['unseated']+.0004*f['washer']
    stop=s.stroke*(1.+z['long'])-settle+.00007*z['end']-w.obstruction
    stop-=.0014*f['bind']+.001*f['snag']
    return dict(span=span,fit=fit,clamp=clamp,plastic=plastic,settle=settle,stop=stop,
        preload_ok=(clamp>=np.where(sleeve,30.,55.))&(plastic<432.)&(clamp<750.))


def support(z,s,f,w,m):
    """Compute restoring stiffness and axial margin, plus contact parasitic travel."""
    if hasattr(s,'stock_guide'):
        return s.stock_guide(z,f,w)
    zeros=np.zeros_like(z['strip'])
    wear=w.wear
    pivot=s.guide=='pivot'
    if pivot:
        k=s.guide_rate*np.exp(.08*z['support'])
        # Effective lever arc. Assume that bearing support is sufficient
        # only inside the explicitly stated shear test range.
        loss=.035-np.sqrt(.035**2-.008**2)
        normal=np.where(s.capture,2.+abs(z['bearing']),.035*m['clamp'])
        normal+=12.*f['washer']+8.*f['bind']+4.*f['unseated']
        dry=.10*.003/.035*(normal+1.8)*np.exp(.25*z['thrust']+.2*wear)
        return dict(guide=k,limit=zeros+np.inf,parasitic=zeros+loss,
              pivot=dry,guide_stress=zeros,guide_ok=(dry<.16)&(w.axial<=3.))
    length=.032 if s.guide=='fold' else .040
    length=length*(1.+z['long'])+.00010*z['length']
    if s.guide=='printed':
        modulus=2.5e9*np.exp(.13*z['elastic']-.15*wear)
        th=np.maximum(.00018,.0005+z['thin']+.00004*z['section'])
        width=.0095
        # 1.5% assumed strain screen for printed stock.
        strength=.015*modulus
    else:
        th=s.thickness+.000010*z['guide']
        modulus=leaf.E301
        width=.012 if s.guide=='wide' else .010
        strength=w.temper
    k=2.*modulus*width*(th/length)**3
    limit=np.pi**2/12.*length*k
    shift=1.2*w.axial/length
    if s.guide=='fold':
        # Unsupported middle shuttle. Reject any unstable half.
        a=.004*(1.+shift/k)
        b=.008-a
        stress=3.*modulus*th*np.maximum(abs(a),abs(b))/length**2
        sag=.6*abs(a*a-b*b)/length
        k*=.5
    else:
        stress=3.*modulus*th*.008/length**2
        sag=.6*.008**2/length
    # Off-axis drag from an accidental collision is not intrinsic friction.
    drag=.2*f['bind']+.05*f['unseated']
    return dict(guide=k,limit=limit,parasitic=sag,pivot=drag,guide_stress=stress,
              guide_ok=(stress<strength)&(limit>abs(w.axial))&(k>=20.)&(k<220.))


def cable(z,s,f,w,m):
    radius=drives.PATHS[s.drive].radius
    wear=w.wear
    line=s.route!='rack'
    if s.route=='tied':
        tension=s.preload+.32*z['cable']-1000*m['settle']-.35*wear
    elif s.route=='remote':
        tension=s.preload+.19*z['cable']-400*m['settle']-.17*wear
    elif s.route=='takeup':
        tension=s.preload+.075*z['cable']-150*m['settle']-.055*wear
    else: tension=np.ones_like(z['cable'])
    tension-=1.35*f['routing']
    lash=radius*np.pi/180*np.exp(.35*z['flank']+.35*wear)
    if line:
        # A tensioner retains the return strand, not the gear teeth.
        lash+=.000015+.00004*wear+.0006*np.maximum(0.,.15-tension)
        if s.route=='remote': lash+=.00010+.000035*abs(z['bend'])
    else:
        tooth=.00015+z['wide']*.55+m['settle']*.35
        lash+=np.maximum(0.,tooth)
        tension=np.where(tooth<0.,-1.,tension)
    lash+=.0004*f['snag']
    got_radius=radius*(1.+z['long'])+.5*z['wide']
    # Output travel per rotor radian changes with substitution and seating.
    # A discrete wrong ratio is exposed to the independent diagnostic only.
    ratio=np.where(f['wrong'],.755,1.)
    motion=got_radius/radius/ratio
    return dict(lash=lash,preload=tension,motion=motion,route_ok=(lash<.00047)&
                (tension>.08)&(tension<1.50)&(abs(motion-1.)<.06))


def springs(z,s,f,w,m):
    if hasattr(s,'stock_springs'):
        return s.stock_springs(z,f,w,m)
    a=(s.blade+.000012*z['strip'])/.0002
    length=s.length*(1+z['long'])+.00012*z['length']+.12*m['settle']
    k1=leaf.SOFT.rate*(a*.0245/length)**3
    k2=s.end_rate*(1.+.05*z['blade2'])**3
    knee=s.engagement+(.15 if s.capture else .8)*z['thin']+.2*m['settle']+.00004*z['end']
    knee+=.0006*f['unseated']
    knee=np.maximum(.00006,knee)
    high=(6.9+knee*k2)/(k1+k2)
    extension=np.minimum(high,6.9/k1)
    stress=3*leaf.E301*.0002*a*extension/length**2
    stress2=3*leaf.E301*.0003*(1.+.05*z['blade2'])*np.maximum(0.,extension-knee)/.02125**2
    return dict(k1=k1,k2=k2,knee=knee,extension=extension,stress=np.maximum(stress,stress2),
                spring_ok=(stress<w.temper)&(stress2<w.temper)&(extension<.0026))


def backing(z,s,f,w,m):
    # Nominal C surface and measured compression sensitivity. Mild relief
    # and a thin rim make the initial response softer than the backing.
    hardness=np.exp(.13*z['mix']+.10*z['cast']-.06*w.wear)
    height=.003*np.exp(.055*z['cavity'])
    factor=.003*hardness/height*s.normal_scale
    k=7185.*factor*np.where(f['pad'],.35,1.)
    engage=np.maximum(.00002,.00025+.000055*z['cavity2']+.000045*z['cast'])
    engage+=.00040*f['pad']
    # Bounds at engagement neglect the normal stiffness of a thin web.
    compression=6.9/k
    return dict(face_k=k,face_knee=engage,face_height=height,firmness=factor,
      strain=compression/height,pad_ok=(engage<.00060)&(compression<height*.58))


def sensor(z,s,f,w,m):
    tilt=(.012 if s.capture else .036)*z['angle']+m['settle']/.016
    tilt+=f['unseated']*.12
    gain=(1.+w.span_band*z['gain']+w.cell_sd*z['amplifier'])*np.cos(tilt)
    gain*=np.where(f['bridge'],.70,1.)
    # A physical obstruction can divert force around the sensing beam
    # only at high force. It disappears on unloading.
    leak=np.where(f['snag'],.35,0.)
    zero=.110*z['offset']+.00018*m['plastic']+.007*z['zero']
    drift=.00038245935*z['temp']*w.temperature
    memory=.0038245935*(.5+.45*z['memory'])*np.exp(.12*w.wear)
    return dict(tilt=tilt,beta=gain,zero=zero,leak=leak,drift=drift,memory=memory,
        nonlin=.0038*z['bias'],sensor_ok=(gain>.85)&(gain<1.15)&(leak==0.)&
                (abs(tilt)<.10)&(abs(zero)<.30))


def motor(z,s,f,w,m):
    wear=w.wear
    kt=(1.+.08*z['magnet'])*np.where(f['weak'],.52,1.)
    resistance=np.exp(.06*z['copper'])*(1.+.00393*w.temperature)
    dry=np.exp(w.gear_sd*z['dry']+.20*wear)
    drag=np.exp(.22*z['viscous']+.08*wear)
    ratio=np.exp(.24*z['loss']+.10*wear)
    extra=.08*np.maximum(m['preload'],0.)+.07*abs(z['bearing'])+.12*m['settle']/.00020
    if s.route=='remote': extra+=.26
    if s.route=='rack': extra+=.10+.17*abs(z['bearing'])
    extra+=1.6*f['bind']
    return dict(kt=kt,resistance=resistance,gear=dry,drag=drag,loss=ratio,extra=extra,
            drive_ok=(kt>.65)&(kt<1.4)&(dry<2.3)&(resistance>.65)&(resistance<1.5))


def realize(z,s,w,f):
    m=surroundings(z,s,f,w)
    for fn in (support,cable,springs,backing,sensor,motor):
        m.update(fn(z,s,f,w,m))
    m['connection_ok']=~np.logical_or.reduce([f[k] for k in ('reverse','polarity','routing',
            'backwards','shorted','missing','sensor_gap','swapped','stuck_side','unseated','washer')])
    m['stroke_ok']=m['stop']>=.008
    m['usable']=np.logical_and.reduce([m[k] for k in CHECKS])
    return m,f


def construct(z,s,w=World(),force=None):
    return realize(z,s,w,issues(z,s,w,force))


CHECKS=('fit','preload_ok','guide_ok','route_ok','spring_ok','pad_ok','sensor_ok',
         'drive_ok','connection_ok','stroke_ok')
