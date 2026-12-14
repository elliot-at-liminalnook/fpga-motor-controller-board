"""Compare the two TI TPS628303 startup options at the actual distributed load.

See LOGIC.md. This checks the demand on U901 if it can remain in regulation.
Do not infer what the regulators do in current limit, or loop stability.
"""
from collections import Counter
from itertools import product
import json
import numpy as np
from inventory import OUT,BOARD,digest,table,write
from rail_caps import Demand,stages,net,TIMES

OLD='TLV62569PDDCR'
SLOW='TPS628303KRZER'
LATCH='TPS628303BDRLR'
C10='CC0805KKX7R7BB106'
C22='CC1210KKX7R8BB226'
C01='CC0603KRX7R9BB104'
C47='CC0805KKX7R6BB475'
V3=.50*(1+56.2/10.2)
SPECS={
    OLD:((C47,None,C10),2.2,3.288,10.,47.,(450.,900.,1800.)),
    SLOW:((C10,C01,C22),.47,V3,12.,200.,(530.,880.,1300.)),
    LATCH:((C10,C01,C22),.47,V3,12.,200.,(180.,300.,440.))}
P5=3.0  # TPS62933 recommended output, A. Not a dynamic current limit.


def counts(board):
    groups={s:Counter() for s in ('3V3','PHY_3V3','5V')}
    for r,v in board.items():
        if not r.startswith('C') or v['dnp'] or r in ('C907','C908','C909'):
            continue
        pins=frozenset(p['net'] for p in v['pads'])
        for name in groups:
            if pins==net(name):
                groups[name][v['mpn']]+=1
    return groups


def variant(groups,mpn):
    cin,extra,cout=SPECS[mpn][0]
    i=groups['5V']+Counter([cin]+([extra] if extra else []))
    d=groups['3V3']+Counter([cout])
    return i,d,d+groups['PHY_3V3']


def c_uF(parts,x,curves,docs):
    result=np.zeros_like(x,dtype=float)
    for code,n in parts.items():
        c=curves[code]
        if np.max(x)>c['x_V'][-1] or np.min(x)<0.:
            raise ValueError('Outside capacitor curve '+code)
        result+=n*docs[code]['nominal']*1.e6*np.interp(x,c['x_V'],c['fraction'])
    return result


def range_check(group,mpn,curves,docs):
    i,d,a=variant(group,mpn)
    (cin,bypass,cout),l,out,lo,hi,times=SPECS[mpn]
    def cap(parts,x):
        return float(c_uF(parts,x,curves,docs))
    u=Counter([cin]+([bypass] if bypass else []))
    qlocal=cap({cout:1},out)
    return dict(regulator=mpn,L_uH=l,vout_V=out,min_uF=lo,max_uF=hi,
        interpretation='nominal design range' if mpn==OLD else 'recommended effective',
        local_in_5V_uF=cap(u,5.),local_uF=qlocal,direct_nominal_uF=cap(d,0.),
        direct_biased_uF=cap(d,out),all_nominal_uF=cap(a,0.),all_biased_uF=cap(a,out),
        out_min_trial_uF=.90*qlocal,out_max_trial_uF=1.10*cap(a,out),
        fits=(cap(a,0.)<=hi if mpn==OLD else
            .9*qlocal>=lo and 1.1*cap(a,out)<=hi and .9*cap(u,5.25)>=3.))


def ramp(v0,t,rise,slew,limit):
    """Linear rise with input tracking. Derivative on each side of a corner."""
    raw=np.maximum(t-rise,0.)*slew
    return np.minimum(raw,v0),np.where((t>=rise)&(raw<v0),slew,limit)


def slopes(t,v5,t5,v3,t95,enable,delay):
    # When both values coincide, the smaller right derivative wins.
    a=np.minimum(v5,v5*t/t5)
    da=np.where(t<t5,v5/t5,0.)
    onset=enable/v5*t5+delay
    b,db=ramp(v3,t,onset,.95*v3/t95,0.)
    active=(b<a)|((b==a)&(db<da))
    return a,da,np.minimum(a,b),np.where(active,db,da)


def startup(chip,parts,curves,docs,base5,base3,eff,start,t5,t95,enable,delay,cf,dt=.5):
    """Time in µs. dV/dt in V/µs and C in µF give amperes."""
    if chip not in (SLOW,LATCH):
        raise ValueError('Wrong startup model')
    v5=stages['5V'].volts
    v3=SPECS[chip][2]
    t=np.arange(0,t5+t95*1.2+delay+dt,dt)
    a,da,b,db=slopes(t,v5,t5,v3,t95,enable,delay)
    i,d,q=variant(parts,chip)
    c5=cf*c_uF(i,a,curves,docs)*da
    c3=cf*c_uF(q,b,curves,docs)*db
    if start=='full':
        on5=np.ones_like(t)
        on3=np.ones_like(t)
    elif start=='rising':
        on5=a/v5
        on3=b/v3
    else:
        raise ValueError(start)
    i3=base3*on3+c3
    i5=base5*on5+c5+np.divide(i3*b,a*eff,out=np.zeros_like(t),where=a>0.)
    im=int(np.argmax(i5))
    # The 1.6 MHz value is an independent -20% scenario, not a device limit.
    # Dropout makes the triangular ripple tend to zero.
    duty=np.divide(b,a,out=np.zeros_like(t),where=a>0.)
    ripple=b*(1.-duty)/(.47*.70*1.6)
    return dict(regulator=chip,load_shape=start,t5_us=t5,t95_us=t95,uvlo_V=enable,
        delay_us=delay,cap_scale=cf,t5_peak_us=float(t[im]),v5_at_peak_V=float(a[im]),
        v3_at_peak_V=float(b[im]),peak5_A=float(i5[im]),over3A_us=float(dt*np.sum(i5>P5)),
        peak3_A=float(i3.max()),switch_peak3_A=float((i3+.5*ripple).max()),
        highest_charge3_A=float(c3.max()),steady5_A=float(i5[-1]),margin5_A=P5-float(i5[im]))


def sequencer():
    # TI SBVS050N pp. 3, 5–7. Threshold at 3.07 V ±1.5%, plus
    # fixed-device hysteresis up to 2.5%. Assume both signs for the
    # 1.7 µA sense current and every RT at ±0.35% including 100 K rise.
    tol=.0035
    def crossing(k):
        hi=3830.*(1+k*tol)
        lo=10000.*(1-k*tol)
        target=3.07*(1+k*.015)*(1+.025*(k>0))
        return target*(1+hi/lo)+k*1.7e-6*hi
    # Three 10k 1% resistors with a further 1% temperature scenario.
    # Lower pull-down value against both upper resistors for minimum EN.
    low=9800.
    high=10200.
    # Include reset output and EN leakage in either direction.
    ground=.4*high/(low+high)+.1e-6*high
    drive=(crossing(-1)-.4e-6*high*2)*low/(high*2+low)
    return dict(start_min_V=crossing(-1),start_max_V=crossing(1),
            en_off_max_V=ground,en_on_min_V=drive,reset_sink_max_mA=5.5/low*1000+.0001,
            delay_min_us=.95*750.,delay_max_us=1.05*1750.)


def topology(board):
    """Require the parts and pin roles assumed in the installed ramp model.

    Reference values follow the 3.255 V and 4.25 V design points in LOGIC.md.
    TI SLVSG98B p4 and SBVS050N pp3–4 specify pin order in the top view.
    """
    k10='RC0603FR-0710KL'
    rt10='RT0603BRD0710KL'
    required={
        'U902':(SLOW,'5V GND GND DC_FB33 3V3 PG33 DC_SW33 DC_EN33'),
        'U903':('TPS3808G33DBVR','DC_RAMP_OK GND 5V DC_TWAIT DC_ARM5 5V'),
        'L902':('SRP4020TA-R47M','DC_SW33 3V3'),
        'R903':('RT0603BRD0756K2L','3V3 DC_FB33'),
        'R904':('RT0603BRD0710K2L','DC_FB33 GND'),'R905':(k10,'3V3 PG33'),
        'R906':('RT0603BRD073K83L','5V DC_ARM5'),'R907':(rt10,'DC_ARM5 GND'),
        'R908':(k10,'5V DC_RAMP_OK'),'R909':(k10,'DC_RAMP_OK DC_EN33'),
        'R910':(k10,'DC_EN33 GND'),
        'C907':(C10,'5V GND'),'C908':(C01,'5V GND'),'C909':(C22,'3V3 GND'),
        'C910':(C01,'5V GND'),'C911':('CC0603JRNPO9BN131','DC_TWAIT GND')}
    for ref,(mpn,nets) in required.items():
        row=board.get(ref)
        if not row or row['dnp'] or row['mpn']!=mpn:
            raise ValueError('Wrong startup component '+ref)
        expect=sorted((str(j),net) for j,net in enumerate(nets.split(),1))
        if sorted((p['pin'],p['net']) for p in row['pads'])!=expect:
            raise ValueError('Wrong startup connection '+ref)
    for ref,row in board.items():
        if ref not in required and any(p['net'] in {
                'DC_TWAIT','DC_ARM5','DC_RAMP_OK','DC_EN33','DC_SW33','DC_FB33'}
                for p in row['pads']):
            raise ValueError('Unmodeled startup connection '+ref)
    return sorted(required)


def run(folder):
    board,curves,sheets,rec=[json.loads((folder/(f+'.json')).read_text())
          for f in ('board','bias-curves','chip-sources','reconciliation')]
    if rec['board_sha256']!=digest(BOARD) or rec['mismatches']:
        raise ValueError('Check actual inventory')
    matched=topology(board)
    groups=counts(board)
    caps=[range_check(groups,mpn,curves,sheets) for mpn in SPECS]
    loads=[]
    seq=sequencer()
    if seq['en_off_max_V']>=.35 or seq['en_on_min_V']<=.8 or seq['reset_sink_max_mA']>1.:
        raise ValueError('Recheck sequence levels')
    for n in (0,1):
        totals=Demand(n).all_loads().totals
        aux=totals['5V'][0]-totals['3V3'][1]
        dc=totals['3V3'][0]
        eff=stages['3V3'].efficiency[n]
        # Add uncertainty above the primary model's DC monitor current.
        aux+=.001
        for case in product([SLOW,LATCH],['full','rising'],TIMES['5V'],range(3),[0,1],[120.,220.],[1.,1.1],(False,True)):
            chip,shape,t5,j,index,delay,cf,seq_on=case
            en=[2.05,2.25][index]
            if seq_on:
                en=[seq['start_min_V'],seq['start_max_V']][index]
                delay+=seq['delay_min_us'] if index==0 else seq['delay_max_us']
            row=startup(chip,groups,curves,sheets,aux,dc,eff,shape,t5,SPECS[chip][-1][j],en,delay,cf)
            loads.append(dict(sequenced=seq_on,scenario=('study','high')[n],other5_A=aux,base3_A=dc,efficiency=eff,**row))
    table(folder/'logic-candidates.csv',caps)
    table(folder/'logic-startup.csv',loads)
    summary=[]
    for part,mode,kind,gate in product((SLOW,LATCH),('study','high'),('full','rising'),(False,True)):
        rows=[r for r in loads if (r['regulator'],r['scenario'],r['load_shape'],r['sequenced'])==(part,mode,kind,gate)]
        c=dict(regulator=part,sequenced=gate,scenario=mode,shape=kind,cases=len(rows),
               above_3A=sum(r['margin5_A']<0 for r in rows),
               max_us=max(r['over3A_us'] for r in rows),max_A=max(r['peak5_A'] for r in rows),
               max_switch_A=max(r['switch_peak3_A'] for r in rows))
        summary.append(c)
        print(part,mode,kind,gate,c['above_3A'],c['cases'],*(round(c[k],4) for k in ('max_us','max_A','max_switch_A')))
    write(folder/'logic-startup.json',dict(board=rec['board_sha256'],installed=board['U902']['mpn'],
           topology=matched,caps=caps,sequencer=seq,summary=summary))
    return caps,summary


if __name__=='__main__':
    run(OUT/'live')
