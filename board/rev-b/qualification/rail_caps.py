"""Screen the actual distributed capacitor population. No converter loop model.

Each maker graph describes differential capacitance in one DC operating point.
For a changing rail use ∫C dV, not final C times V. Keep the primary fixed-C
sweeps as independent bounds. See BIAS.md for source pages and exclusions.
"""
import json
import math
import sys
import numpy as np
from inventory import DESIGN,OUT,table

sys.path[:0]=[str(DESIGN/'fields'),str(DESIGN)]
from inrush import capacitance
from rail_budget import Demand,high,stages
from metal import LEGS

# µs. Mirror the primary constant-C scenarios, plus the secondary rail.
TIMES={'3V3':[t/.95 for t in (530.,880.,1300.)],'5V':[33000.*f*v/i for f,v,i in [
    (.5,.784,6.5),(1.,.8,5.5),(1.1,.816,4.5)]],
    'DRV15':[1750.,3500.,4750.],'SAFE12':[1750.,3000.,4750.]}


def integrate(v,c):
    """Piecewise linear C in µF. Return charge in µC and energy in mJ."""
    if not (len(v)==len(c)>=2 and v[0]==0. and np.all(np.diff(v)>0.) and
            np.isfinite(c).all() and np.isfinite(v).all() and min(c)>0.):
        raise ValueError('Nonmonotone bias or invalid capacitance')
    q=np.trapezoid(c,v)
    # Simpson is exact within each interval for v times linear C.
    e=np.diff(v)@(v[:-1]*c[:-1]+(v[1:]+v[:-1])*(c[1:]+c[:-1])+v[1:]*c[1:])/6000.
    return float(q),float(e)


def bank(board,curves,sheets,contacts,volts):
    fitted={r:f for r,f in board.items() if r.startswith('C') and not f['dnp']
            and frozenset(a['net'] for a in f['pads']) in contacts}
    if not fitted or not all(f['mpn'] in curves for f in fitted.values()):
        raise ValueError('Review new capacitor or missing bank '+str(contacts))
    scales={}
    for r,f in fitted.items():
        code=f['mpn']
        scales[code]=scales.get(code,0.)+sheets[code]['nominal']*1.e6
    v=np.unique([0.,volts]+[x for code in scales for x in curves[code]['x_V'] if 0.<x<volts])
    c=np.zeros_like(v)
    for code,scale in scales.items():
        curve=curves[code]
        if curve['x_V'][-1]<volts:
            raise ValueError('DC bias off graph')
        c+=scale*np.interp(v,curve['x_V'],curve['fraction'])
    q,e=integrate(v,c)
    return dict(refs=' '.join(sorted(fitted)),count=len(fitted),volts=volts,nominal_uF=float(c[0]),
           min_uF=float(c.min()),max_uF=float(c.max()),final_uF=float(c[-1]),avg_uF=q/volts,
           charge_uC=q,energy_mJ=e)


def net(a,b='GND'):
    return frozenset((a,b))


def ramp(b,t,load):
    if t<=0. or load<0.:
        raise ValueError('Invalid startup condition')
    a=b['max_uF']*b['volts']/t
    return dict(ramp_us=t,average_cap_A=b['charge_uC']/t,peak_cap_A=a,
                nominal_constant_A=b['nominal_uF']*b['volts']/t,
                trial_load_A=load,peak_plus_load_A=load+a,plus10_cap_peak_plus_load_A=load+1.10*a)


def resonance(l,c):
    return 1.e3/(2.*math.pi*math.sqrt(l*c))


def solve(board,curves,sheets,folder):
    primary=Demand(1).all_loads().totals
    inputs={}
    for rail,stage in stages.items():
        inputs[rail]=([net(rail)],stage.volts,TIMES[rail],primary[rail][0])
    beads=[f['ref'] for f in board.values() if f['mpn']=='BLM21PG221SN1D' and
           frozenset(q['net'] for q in f['pads'])==net('3V3','PHY_3V3') and not f['dnp']]
    if len(beads)!=1:
        raise ValueError('Verify Ethernet feed')
    inputs['3V3+PHY']=([net('3V3'),net('PHY_3V3')],stages['3V3'].volts,TIMES['3V3'],primary['3V3'][0])
    for leg in LEGS:
        target=high(0)['bias_V']
        for key,v,t in [('FLOAT',target,25000.),('UVLO',target*.9/2.5,28400.)]:
            inputs[leg+'_'+key]=([net(leg+'_FLOAT',leg+'_SW')],v,[t],.0191+.0053+v/61100.)
    banks={}
    ramps=[]
    for name,(contacts,volts,times,load) in inputs.items():
        b=bank(board,curves,sheets,contacts,volts)
        expected=sum(capacitance(*tuple(pair)) for pair in contacts)
        if abs(b['nominal_uF']-expected)>1.e-6:
            raise ValueError('Primary source population differs for '+name)
        banks[name]=b
        ramps.extend(dict(rail=name,**ramp(b,t,load)) for t in times)
    c=board['L902']
    if c['mpn']!='SRP4020TA-R47M' or {p['net'] for p in c['pads']}!={'DC_SW33','3V3'}:
        raise ValueError('Review logic filter')
    limits=[]
    for name in ['3V3','3V3+PHY']:
        b=banks[name]
        for u in (.90,1.,1.10):
            cap=b['final_uF']*u
            limits.append(dict(rail=name,scale=u,biased_uF=cap,LC_kHz=resonance(.47,cap),
               effective_max_uF=200.,ceiling_margin_uF=200.-cap,effective_min_uF=12.,
               pfm_accuracy_min_uF=15.,table_8_5='100 uF requires individual check',
               scaling='All named branches lumped. No transfer function or stability claim.'))
    table(folder/'capacitor-banks.csv',[dict(rail=k,**v) for k,v in banks.items()])
    table(folder/'capacitor-start.csv',ramps)
    table(folder/'logic-filter.csv',limits)
    for n in ['DRV15','SAFE12','5V','3V3','3V3+PHY','AU_FLOAT','AU_UVLO']:
        row=banks[n]
        print(n,'nominal, average, final µF, charge µC',*(round(row[k],4) for k in
                    ['nominal_uF','avg_uF','final_uF','charge_uC']))
    return banks,ramps,limits


if __name__=='__main__':
    loc=OUT/'live'
    solve(*(json.loads((loc/(n+'.json')).read_text()) for n in ['board','bias-curves','chip-sources']),loc)
