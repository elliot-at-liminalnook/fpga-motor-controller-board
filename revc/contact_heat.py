"""Test the heavy drive's cooling requirement at two independent surfaces.

Treat the manufacturer's Foster impedances as fixed-boundary responses.
Do not connect the two descriptions or interpret their branches as layers.
"""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache
from itertools import product
import math
from io import BytesIO
import re
import subprocess as sp

import numpy as np
from PIL import Image

from . import drive_heat as dh,installed_support as ins
from .held import HERE,ROOT,EVIDENCE,need,digest,canonical,data_hash
from .baseline import rounded,tab,save

ip=ins.ip
a=ins.dist.REFERENCE
SHEETS=ROOT/'docs/datasheets/revc'
PAPERS={
    'epc2361':'dfd5f61b9406a5a7e9cb5816f0853f6c5cea632e47b782cd7c57c64638cafb58',
    'epc2361th':'f99cafbd7b05198d33ca3b8305df9284d360d76af00007818732491281a221b9',
    'tgp6000':'2bf50f4fb634d054f1a76468a3f02447ce18f29dbddfd2d994b196c9525cf3fd',
    'tsp3500':'dcdc2b2277186165cc1f2197f0342aef5a4b5720c6db0e8e26c35bc5c0343d38'
}
# EPC2361 thermal response, pp. 5 and 6. (kelvins per watt, joules per kelvin)
FOSTER={
    'board':((.0683,.000983),(.693,.0104),(.749,.0244)),
    'case':((.0247,.000301),(.0421,.155),(.173,.00271))
}
# Blue finite element points read to 0.01 K at 1 W. Do not fit to the red curves.
TIMES=(1.e-6,)+tuple(m*10.**e for e in range(-5,0) for m in (1.,2.,5.))
FEA={'board':(.01,.02,.03,.04,.06,.09,.14,.20,.31,.60,.90,1.22,1.46,1.51,1.51,1.51),
     'case':(.01,.02,.03,.04,.06,.09,.14,.18,.21,.22,.23,.24,.24,.24,.24,.24)}
AREA=2.600*4.470 # exposed source face, square mm
# Typical test fixture results in kelvin square inches per watt.
TESTS={'TGP10':.34,'TGP20':.29,'TGP30':.26,'TSP10':.57,'TSP25':.43,'TSP50':.33,
       'TSP100':.25,'TSP200':.20}
TARGET=125.   # comparison temperature of semiconductor, not device maximum


def sources():
    for k,h in PAPERS.items():
        need(digest(SHEETS/(k+'.pdf'))==h,'Source '+k)
    pdf=SHEETS/'epc2361th.pdf'
    for which,page,x0,x1,y0,dy in [('board',5,129,904,725,303.),('case',6,125,903,727,1912.)]:
        args=['-f',str(page),'-l',str(page)]
        txt=sp.check_output(['pdftotext',*args,'-layout',pdf,'-'],text=True)
        vals=[float(n) for n in re.findall(r'\b\d\.\d\de-\d\d\b',txt)]
        need(vals==[v for group in zip(*FOSTER[which]) for v in group],'Foster table '+which)
        buf=sp.check_output(['pdftoppm',*args,'-singlefile','-r','125','-png',pdf])
        with Image.open(BytesIO(buf)) as image:
            red,green,blue=np.asarray(image.convert('RGB'),dtype=int).transpose(2,0,1)
        y,x=np.where((blue>128)&(blue-red>80)&(blue-green>25))
        for t,expected in zip(TIMES,FEA[which],strict=True):
            xc=x0+(x1-x0)*(1+math.log10(t)/6.)
            index=(abs(x-xc)<=5)&(y>245)&(y<740)&(x>=x0-1)
            need(index.sum()>=5,'Missing graph point')
            actual=(y0-float(np.median(y[index])))/dy
            need(abs(actual-expected)<=.005+3./dy,'Graph check '+str((t,expected,actual)))


def gain(r,c,on,period):
    """Peak periodic thermal response to a unit pulse, after infinite cycles."""
    need(0<r<math.inf and 0<c<math.inf and 0<=on<=period and period>0,'Passive thermal parameters')
    return r*math.expm1(-on/(r*c))/math.expm1(-period/(r*c))


def device(face,start,high,on,period):
    need(high>=start>=0 and face in FOSTER,'Power increase')
    return sum(r*start+(high-start)*gain(r,c,on,period) for r,c in FOSTER[face])


def reference():
    for face in FOSTER:
        for t,value in zip(TIMES,FEA[face],strict=True):
            est=device(face,0.,1.,t,math.inf)
            # 0.01 K/W display resolution, plus 2% of that path's full scale.
            tol=.005+.02*sum(r for r,c in FOSTER[face])
            need(abs(est-value)<=tol,'Reference model discrepancy')
            yield rounded(dict(face=face,seconds=t,chart_K_W=value,model_K_W=est,
                               difference_K_W=est-value,tolerance_K_W=tol))


def pad_K_W(code):
    return TESTS[code]*25.4**2/AREA


def interfaces():
    for code,z in TESTS.items():
        gap=code.startswith('TGP')
        thick=1.016*(1.-int(code[3:])*.01) if gap else .254
        k=6. if gap else 3.5
        simple=1.e3*thick/(k*AREA)
        total=pad_K_W(code)
        stress='' if gap else int(code[3:])*6894.757*AREA*1.e-6
        yield rounded(dict(code=code,thickness_mm=thick,contact_mm2=AREA,bulk_K_W=simple,
                           typical_K_in2_W=z,area_scaled_K_W=total,force_N=stress))


@dataclass(frozen=True)
class State:
    amps:float
    chip:float
    bridge:float
    card:float
    bank:float
    others:float
    conversion:float
    sensing:float
    source:float


def regional(s,v,turning,boost,mesh=720):
    """At a common local voltage, budget a group of H,H,arm,P.

    Count local heat but exclude the motors, external coils, phase wires
    and feed cable. Place the branch cutoff and coil conversion on the card.
    Both heavy cards may request the pulse. Use worst-angle power for the
    stationary bridge. Chip stress keeps the worst device even in motion.
    """
    w=ip.sized(s,a)
    hold=ip.loads(s,w.phases,'run' if turning else 'hold',a,w.setting)
    peaks=ip.loads(s,w.phases,'peak',a,w.setting)
    need([u.k for u in hold[:4]]==['H','H','arm','P'] and s.name=='region','Regional loading')
    def contribution(u):
        data=u.point(v)
        total,bridge,capacitors,_,margin,_=data
        need(margin>0.,'Cannot deliver duty')
        chip=0.
        if u.k=='H':
            heat=dh.bridge(ip.surface(),v,u.i,u.gear,u.speed,u.wire+u.terminal,n=mesh)
            chosen=heat['bridge_W' if turning else 'worst_hold_W']
            total+=chosen-bridge
            bridge=chosen
            chip=heat['worst_device_W']
            need(heat['voltage_clipped']==0 and 0<chip<bridge,'Power interpolation')
        amps=total/v
        conv=u.support*(1.-a.coil_efficiency)
        card=bridge+capacitors+u.phase_W+u.controls+u.cooling+conv+amps**2*a.branch_ohms(u.k)
        return chip,bridge,card,conv,amps
    unit=replace(peaks[0],speed=hold[0].speed) if boost else hold[0]
    need(hold[0]==hold[1] and peaks[0]==peaks[1],'Two equal heavy drives')
    hot,bridge,card,conv,amps=contribution(unit)
    other=sum(contribution(m)[2] for m in hold[2:4])+sum(m.gate_aux_W for m in hold[:4])
    return State(unit.i,hot,bridge,card,2.*card+other,other,conv,unit.phase_W,amps)


@lru_cache(maxsize=256)
def slab(code,on,period,terms=32):
    """1D heat equation for a constant area, heat flux into one end,
    far surface held fixed. Attribute excess test resistance to contact
    without storage. Treat any omitted faster modes as already hot.
    """
    need(code.startswith('TGP') and code in TESTS and 0<on<=period and terms>=1,'Slab')
    d=.001016*(1.-int(code[3:])*.01)
    bulk=d/(6.*AREA*1.e-6)
    need(bulk<=pad_K_W(code),'Negative pad contact')
    alpha=6./(3200.*1000.)
    value=pad_K_W(code)
    for j in range(terms):
        index=math.pi*(2*j+1)
        tau=(2.*d/index)**2/alpha
        value-=bulk*8./index**2*(1.-gain(1.,tau,on,period))
    return value


def surface(path,p,q,on,period):
    """Switch-to-common-boundary estimate. Neither side cools the other."""
    if path=='board':
        return device('board',p,q,on,period)
    if path=='board+5':
        return device('board',p,q,on,period)+5.*q
    code=path.split('-')[0]
    z=pad_K_W(code)
    pulse=slab(code,on,period) if path.endswith('-slab') else z
    return device('case',p,q,on,period)+p*z+(q-p)*pulse


def reservoir(R,C,p,q,on,period):
    need(0<p<=q,'Reservoir effort')
    return R*p+(q-p)*gain(R,C,on,period)


def maximum_R(room,C,p,q,on,period):
    """Highest K/W consistent with the shared temperature allowance."""
    if room<=0.:
        return ''
    lo,hi=0.,room/p
    for _ in range(48):
        r=.5*(lo+hi)
        if reservoir(r,C,p,q,on,period)<=room:lo=r
        else:hi=r
    need(abs(room-reservoir(lo,C,p,q,on,period))<1.e-7,'Inverse thermal limit')
    return lo


def steady_bypass(plate,power,code='TGP20'):
    """How much upward heat is possible at equilibrium for this plate?

    One-path heat estimate only. This is not transient current division
    between Foster networks. It does not count a specific second path.
    """
    up=max(0.,TARGET-plate)/(sum(r for r,c in FOSTER['case'])+pad_K_W(code))
    return max(0.,1.-up/power)


def cases():
    losses=[]
    budgets=[]
    periodic=[]
    for label,gear,turning,edge in product(('8','9','10'),(8,12),(False,True),('low','full')):
        s=ins.Installation('region',24,ins.rail.LIMITS[label],gear,extra='both')
        v=s.profile.low*.95 if edge=='low' else s.profile.full
        tag=dict(cells=s.cells,gear=gear,regime='moving' if turning else 'hold',rail=edge,local_V=v)
        moments=[]
        for hi in (False,True):
            p=regional(s,v,turning,hi)
            fine=regional(s,v,turning,hi,2880)
            need(abs(p.chip-fine.chip)<.003 and abs(p.bank-fine.bank)<.01,'Angular thermal check')
            moments.append(p)
            losses.append(rounded(dict(**tag,amplitude_A=p.amps,
                bridge_W=p.bridge,chip_W=p.chip,phase_sensors_trace_W=p.sensing,
                coil_conversion_W=p.conversion,dc_A=p.source,card_W=p.card,
                other_cards_gateway_W=p.others,regional_W=p.bank,mesh_W=fine.chip-p.chip,
                bank_mesh_W=fine.bank-p.bank)))
        start,high=moments
        for path in ('board','board+5','TGP10','TGP20','TGP20-slab','TGP30','TSP50'):
            for seconds in (.001,.01,.05,.2):
                local=surface(path,start.chip,high.chip,seconds,10.)
                budgets.append(rounded(dict(**tag,feed=path,ms=seconds*1000.,
                    junction_rise_K=local,boundary_max_C=TARGET-local,
                    continuous_boundary_max_C=TARGET-surface(path,start.chip,start.chip,seconds,10.),
                    steady_peak_boundary_max_C=TARGET-surface(path,high.chip,high.chip,seconds,10.),
                    other_fraction_at_70C=steady_bypass(70.,high.chip) if path=='TGP20' else '')))
            for period,ambient in product((.5,2.,10.),(40.,50.)):
                on=.2
                delta=surface(path,start.chip,high.chip,on,period)
                room=TARGET-ambient-delta
                for which,C,R in [('one',10.,3.),('shared',40.,1.)]:
                    b0,b1=(start.card,high.card) if which=='one' else (start.bank,high.bank)
                    r=maximum_R(room,C,b0,b1,on,period)
                    plate=ambient+reservoir(R,C,b0,b1,on,period)
                    idle=ambient+R*b0+surface(path,start.chip,start.chip,on,period)
                    jb=surface('board',start.chip,high.chip,on,period)
                    periodic.append(rounded(dict(**tag,feed=path,ambient_C=ambient,
                        location=which,storage_J_K=C,period_s=period,boost_s=on,
                        base_W=b0,boost_W=b1,limit_K_W=r,example_K_W=R,
                        shared_boundary_C=plate,junction_C=plate+delta,base_junction_C=idle,
                        board_spreading_available_K_W=(TARGET-plate-jb)/high.chip,
                        margin_K=TARGET-plate-delta,at_example=int(plate+delta<=TARGET),
                        no_loss_slope_base_K_s=b0/C,no_loss_slope_high_K_s=b1/C)))
    return {'losses':losses,'boundary':budgets,'periodic':periodic}


def verify(record=False,local=False):
    if local:
        sources()
    doc=dict(papers=PAPERS,inputs=ins.inputs(),tables={})
    for p in ['contact_heat.py','drive_heat.py','installed_power.py','evidence/rail-power.json',
              'evidence/pack-edges.json','evidence/pack-edges.csv']:
        doc['inputs']['revc/'+p]=digest(HERE/p)
    tables={'pulse':list(reference()),'contact':list(interfaces()),**cases()}
    for name,rows in tables.items():
        body=tab(rows)
        save(EVIDENCE/('contact-heat-'+name+'.csv'),body,record)
        doc['tables'][name]=data_hash(body.encode())
        print(name,len(rows))
    save(EVIDENCE/'contact-heat.json',canonical(doc),record)
    print('Source hashes, graph points and coefficients checked.' if local
          else 'SKIPPED original documents. Use --local.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--local',action='store_true')
    verify(**vars(p.parse_args()))
