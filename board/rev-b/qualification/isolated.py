"""Floating supply limits and the TLV760 short on all six phase sensors.

Study rails are relative to local sensor or bridge returns. µF, µC, µs,
µH, V and A. No measured switching waveform, damage or clamp model.
"""
from dataclasses import dataclass
from itertools import product
from pathlib import Path
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from inventory import OUT,BOARD,digest,table,write
from part_evidence import need,read,sets
from rail_caps import high,LEGS,bank,net
from shorted_buck import chart

MOD_LIMIT=6.5  # TI SBAS734D p4
LOW=4.75
HIGH=5.25
DIVIDER=(2.4675,2.5,2.5325) # TI SLUSF10B p10. Use once.


def verify(leg,items):
    """Independent order, polarity and topology assertions for this channel."""
    def one(role,mpn,terminals):
        p=items[leg+'.'+role]
        bynum={x['pin']:x['net'] for x in p['pads'] if x['pin']}
        want={str(k):leg+'_'+v if v not in ('GND','DRV15') else v for k,v in terminals.items()}
        need(not p['dnp'] and p['mpn']==mpn and all(bynum[k]==v for k,v in want.items()),
             f'Isolated supply mismatch {leg} {role}')
        return bynum
    for role,mpn,a,b in [('FB1','RT0603BRD0751K1L','FLOAT','FB'),('FB2','RT0603BRD0710KL','FB','SW'),
             ('CFB','CC0603JRNPO9BN331','FB','SW'),('LIM','RC0805FR-0768RL','FLOAT','VAUX'),
             ('CRIN','CC0603KRX7R8BB105','VAUX','GND_SENSE'),('CROUT','CC0603KRX7R8BB105','V5ISO','GND_SENSE'),
             ('CMA','CC0603KRX7R9BB104','V5ISO','GND_SENSE'),('COA','CC0603KRX7R9BB104','V5ISO','GND_SENSE')]:
        one(role,mpn,{1:a,2:b})
    pins=one('BIAS','UCC14141QDWNRQ1',{6:'DRV15',7:'DRV15',28:'FLOAT',29:'FLOAT',
        30:'SW',31:'SW',33:'FB',34:'FB',35:'SW'})
    need(pins['32'].startswith('unconnected-'),'Expected optional RLIM open per TI Fig 9-2')
    one('REG','TLV76050DBZR',{1:'V5ISO',2:'VAUX',3:'GND_SENSE'})
    one('MOD','AMC1306M05DWVR',{1:'V5ISO',4:'GND_SENSE'})
    one('OC','AMC23C12DWVR',{1:'V5ISO',4:'GND_SENSE'})
    one('DRVH','UCC21750DWR',{3:'SW',5:'FLOAT',8:'SW'})


def divider(temp,sign,top=51100.):
    """Adverse independent drift (25 ppm/K), ±0.1% initial. sign = -1/0/+1."""
    delta=(.001+abs(temp-25.)*.000025)*sign
    upper=top*(1.+delta)
    lower=10000.*(1.-delta)
    ref=DIVIDER[sign+1]
    gain=1+upper/lower
    return gain*ref,gain*.0123


def operation(s,level,temp,sign):
    """Joint supply calculation. Hold measured-device currents at study values."""
    v,ripple=divider(temp,sign)
    lim=68.*(1.-sign*(.01+.0001*abs(temp-25.)))
    vin=v-s['load_A']*lim
    out_a=s['mod_A']+s['comp_A']
    # Include p5 output-voltage spread at 6.5 V as a sensitivity.
    # Do not claim this bounds every combined line and load change.
    peak=vin*s['load_A']-LOW*out_a
    watts=v*s['local_A']
    eta=(.30,.22)[level]
    conv=watts*(1/eta-1)
    return dict(temp_C=temp,edge=sign,level=level,set_V=v,upper_hyst_addition_V=ripple,
        vs_15_mV=(v-15.)*1.e3,driver_vs_13_mV=(v-13.)*1.e3,
        load_mA=1000.*s['local_A'],bias_W=watts,efficiency=eta,conversion_W=conv,
        conv_Tj_est_C=temp+52.3*conv,conv_ambient_at150_C=150.-52.3*conv,
        series_ohm=lim,series_W=lim*s['load_A']**2,linear_in_V=vin,linear_mA=1000.*out_a,
        linear_475_W=peak,linear_Tj_est_C=temp+275.2*peak,linear_ambient_at125_C=125.-275.2*peak,
        short_resistor_sink_A=(v-MOD_LIMIT)/lim,short_resistor_W=(v-MOD_LIMIT)**2/lim)


def phase_caps(board,curves,sheets,items,leg):
    def select(name,roles):
        # Same pair of nets as fitted. Exclude no fitted capacitor on that net.
        target={net(leg+'_'+name,leg+'_GND_SENSE')}
        info=bank(board,curves,sheets,target,5.)
        sets([items[leg+'.'+k]['ref'] for k in roles],info['refs'].split(),leg+' '+name)
        def charge(v):
            return bank(board,curves,sheets,target,v)['charge_uC']
        return info,chart(info,board,sheets,curves),charge
    return select('VAUX',['CRIN']),select('V5ISO',['CROUT','CMA','COA'])


def surplus(qa,qb,vi,vo,fa=1.,fb=1.):
    """First check entirely without feed current, lead inductance or load."""
    def balance(v):
        return (qa(vi)-qa(v))*fa-(qb(v)-qb(vo))*fb
    available=(qa(vi)-qa(MOD_LIMIT))*fa
    needed=(qb(MOD_LIMIT)-qb(vo))*fb
    # Never claim behavior beyond the modulator's limit. The theoretical
    # unloaded equilibrium is a counterfactual voltage on passive capacitors.
    eq=brentq(balance,vo,vi,xtol=1.e-8)
    return dict(available_uC=available,needed_uC=needed,excess_uC=available-needed,equalized_V=eq)


@dataclass(frozen=True)
class PathCase:
    source:float=15.275
    resistor:float=68.
    initial_in:float=14.4318
    initial_out:float=5.
    supply_i:float=.0124
    load:float=.0104
    loop_nH:float=5.
    ohm:float=.1


def excursion(c,cin,cout,*,dt=.002,isolate=False):
    """Trace a shorted pass element to first 6.5 V only. Assumed return held local."""
    if min(c.loop_nH,c.ohm,c.resistor,dt)<=0:
        raise ValueError('Nonphysical short model')
    ignd=0. if isolate else c.supply_i-c.load
    load=0. if isolate else c.load
    def rhs(t,x):
        a,b,i=x
        feed=0. if isolate else (c.source-a)/c.resistor
        return [(feed-ignd-i)/cin(a),(i-load)/cout(b),(a-b-c.ohm*i)*1000./c.loop_nH]
    def threshold(t,x):
        return x[1]-MOD_LIMIT
    def op(t,x):
        return x[1]-5.5
    threshold.terminal=True
    threshold.direction=op.direction=1
    s=solve_ivp(rhs,(0.,.8),[c.initial_in,c.initial_out,load],events=[op,threshold],max_step=dt,
                method='DOP853',atol=1.e-11,rtol=1.e-9)
    if not s.success:
        raise ValueError('Short transient integration failed')
    when,abs_t=s.t_events
    return dict(operating_ns=float(when[0]*1.e3) if len(when) else None,
         limit_ns=float(abs_t[0]*1.e3) if len(abs_t) else None,at_boundary_V=float(s.y[0,-1]),
         current_at_boundary_A=float(s.y[2,-1]),end_ns=float(s.t[-1]*1.e3))


def run(folder):
    revision=digest(BOARD)
    board=read(folder/'board.json')
    curves=read(folder/'bias-curves.json')
    sheets=read(folder/'chip-sources.json')
    items={f['function']:f for f in board.values() if f['function']}
    for key in ('ti','reconciliation'):
        need(read(folder/(key+'.json'))['board_sha256']==revision,'Stale supply check')
    design=[]
    exposed=[]
    charges=[]
    paths=[]
    config={}
    for leg in LEGS:
        verify(leg,items)
        (a,ca,qa),(b,cb,qb)=phase_caps(board,curves,sheets,items,leg)
        scope={k:items[leg+'.'+k]['ref'] for k in ('BIAS','REG','FB1','FB2','LIM','CRIN','CROUT','CMA','COA','DRVH','MOD','OC')}
        exposed.append(dict(leg=leg,**scope))
        config[leg]=[a,b]
        for level in [0,1]:
            s=high(level)
            for temp,sign in product([25.,45.,70.,85.,100.,125.],[-1,0,1]):
                w=operation(s,level,temp,sign)
                design.append(dict(leg=leg,**w))
        # Equivalent legs share capacitor construction, return and studies.
        for level,corner,vi,vo,fa,fb in [
            (0,'base',high(0)['reg_input_V'],5.,1.,1.),
            (1,'loaded',high(1)['reg_input_V'],LOW,1.,1.),
            (1,'low_transfer',operation(high(1),1,125.,-1)['linear_in_V'],LOW,.9,1.1),
            (0,'high_transfer',operation(high(0),0,125.,1)['linear_in_V'],HIGH,1.1,.9)]:
            result=surplus(qa,qb,vi,vo,fa,fb)
            charges.append(dict(leg=leg,case=corner,vi=vi,vo=vo,cin_scale=fa,cout_scale=fb,**result))
            if leg!='AU':
                continue
            for ohm,nh in product([.05,.25,1.],[2.,10.,50.]):
                s=high(level)
                sign={'low_transfer':-1,'high_transfer':1}.get(corner,0)
                w=operation(s,level,125.,sign)
                c=PathCase(w['set_V'],w['series_ohm'],vi,vo,s['load_A'],s['mod_A']+s['comp_A'],nh,ohm)
                test=lambda dt:excursion(c,lambda v:fa*ca(v),lambda v:fb*cb(v),dt=dt)
                coarse,fine=test(.002),test(.001)
                need((coarse['limit_ns'] is None)==(fine['limit_ns'] is None),'Crossing changed')
                err=abs((coarse['limit_ns'] or 0.)-(fine['limit_ns'] or 0.))
                need(err<.05,'Refine excursion step')
                paths.append(dict(case=corner,ohm=ohm,loop_nH=nh,**fine,step_delta_ns=err))
    for leg in LEGS[1:]:
        for old,new in zip(config['AU'],config[leg],strict=True):
            need(all(old[k]==new[k] for k in old if k not in ('rail','refs')),'Different phase capacitors')
    files={'isolated-map.csv':exposed,'isolated-supply.csv':design,'sensor-charge.csv':charges,'sensor-short.csv':paths}
    for name,records in files.items():
        table(folder/name,records)
    need(revision==digest(BOARD),'Board changed during study')
    inputs=[folder/(k+'.json') for k in ['board','ti','bias-curves','chip-sources','reconciliation']]
    inputs.extend([Path(__file__),Path(__file__).with_name('rail_caps.py'),
                   Path(__file__).with_name('shorted_buck.py'),Path(__file__).parents[1]/'fields/rail_budget.py'])
    write(folder/'isolated.json',dict(board_sha256=revision,legs=LEGS,capacitance=config,
        inputs={p.name:digest(p) for p in inputs},files={k:digest(folder/k) for k in files}))
    print('Limits exceeded in hypothetical capacitor sharing',sum(t['excess_uC']>0 for t in charges),len(charges))
    print('First crossings (ns)',[t['limit_ns'] for t in paths])


if __name__=='__main__':
    run(OUT/'live')
