"""Check drive, leakage and heating on the three long permission lines.

The distributed copper sets the capacitance estimate and a pessimistic
series drop. RC crossings are one-pole estimates. No propagation guarantee.
"""
from dataclasses import dataclass
import json
import math
from inventory import OUT,HERE,BOARD,digest,write,table
from supply_points import Cache,states,actual,shifted
from disconnect import LINES,connected,reaches,cuts
from ti import checked_file


SOURCES={'DRIVER_EN':('WAKE','U1508',6,'21'),
         'ALLOW_A':('A_ALLOW','U1615',6,'21'),
         'BLOCK_B':('B_DENY','U1710',4,'14')}


@dataclass(frozen=True)
class Estimate:
    title:str
    up:float
    down:float
    line_pF_mm:float
    barrel_pF:float
    hcs_pF:float
    driver_pF:float
    pad_pF:float


# Equivalent driver resistances, not model parameters supplied by TI.
# 4.5 V table endpoints give 0.5 V / 6 mA and 0.3 V / 4 mA.
MODELS=(Estimate('light',35.,35.,.09,.20,3.,5.,.20),
        Estimate('study',.5/.006,.30/.004,.12,.35,5.,10.,.35),
        Estimate('heavy',160.,160.,.16,.70,10.,20.,.70))


def assure(cache,n,board):
    res,code,pins,bias=LINES[n]
    parent,src,out,section=SOURCES[n]
    route=cache.nets[n]
    drive=cache.nets[parent]
    if board[src]['mpn']!='SN74HCS'+section+'PWR':
        raise ValueError('Wrong driver')
    staging={res+'.1',src+'.'+str(out)}
    if n=='ALLOW_A':
        staging.add('U1801.1')
    if set(drive['pads'])!=staging or res+'.2' not in route['pads']:
        raise ValueError('Wrong source')
    if board[res]['mpn']!='RC0805FR-0733RL':
        raise ValueError('Changed damping resistor')
    receivers=[k for k in route['pads'] if k.startswith('U')]
    if len(receivers)!=12 or len(route['pads'])!=19:
        raise ValueError('Changed fanout')
    for r,p in (k.split('.') for k in receivers):
        if board[r]['mpn']!=code or int(p) not in pins:
            raise ValueError('Wrong input')
    return src,receivers


def wire(cache,n):
    # Total length, including all branches, upper estimate of series resistance.
    # Copper at 100 C, 35 µm foil and 25 µm plating. Same nominal cross-section
    # as fields/sheets.py. Not all segments carry the whole fanout current.
    pre=cache.nets[SOURCES[n][0]]
    post=cache.nets[n]
    tracks=pre['tracks']+post['tracks']
    holes=pre['barrels']+post['barrels']
    resistivity=.0172*(1+.0039*80)/1000.
    length=sum(math.hypot(a-x,b-y) for _,_,x,y,a,b in tracks)
    squares=sum(math.hypot(a-x,b-y)/w for _,w,x,y,a,b in tracks)
    ohm=resistivity*(squares/.035+sum(1.565/(math.pi*(q[2]+.025)*.025) for q in holes))
    return length,len(holes),len(pre['pads'])+len(post['pads']),ohm


def crossing(lo,hi,level,r,c,rising):
    """ns for one equivalent resistance in ohms and capacitance in pF."""
    if not lo<level<hi:
        raise ValueError('Logic threshold outside expected swing')
    return .001*r*c*math.log((hi-lo)/((hi-level) if rising else (level-lo)))


def trial(n,z,estimate,supply_max=3.6):
    length,holes,pads,ohm=z
    driver=n=='DRIVER_EN'
    extra=n=='ALLOW_A'
    pull_high=n=='BLOCK_B'
    load=12*(estimate.driver_pF if driver else estimate.hcs_pF)+extra*estimate.hcs_pF
    c=load+holes*estimate.barrel_pF+length*estimate.line_pF_mm+pads*estimate.pad_pF
    # 90 µA at a driver input includes the internal pull. Use the maximum
    # magnitude for both polarities, without counting the nominal 50 kΩ twice.
    leakage=12*(90.e-6 if driver else 1.e-6)+extra*1.e-6
    fixed=6*supply_max/(47000.*.98)
    rise=leakage+(0. if pull_high else fixed)
    fall=leakage+(fixed if pull_high else 0.)
    series=33*1.02+ohm
    rup,rdn=estimate.up+series,estimate.down+series
    dc=max(rise,fall)**2*33*1.02
    # Allocate an entire C V² to the resistor as a repetitive heating screen.
    # This omits reflection, faults and DC/AC cross terms. Report a separate
    # static short with full supply across the resistor.
    return dict(net=n,resistor=LINES[n][0],trial=estimate.title,total_mm=length,vias=holes,
                line_ohm=ohm,load_pF=c,rising_ohm=rup,falling_ohm=rdn,
                load_high_mA=rise*1000,load_low_mA=fall*1000,
                high_loss_V=rise*rup,low_loss_V=fall*rdn,
                static_mW=1000*dc,charge_nJ=c*supply_max**2*.001,
                stress60k_mW=1.e3*(dc+c*1.e-12*supply_max**2*60000.),
                hot_rating_mW=125*55./85.,output_short_mA=1000*supply_max/(33*.98),
                short_W=supply_max*supply_max/(33.*.98))


def logic(row,op,shift,source,key):
    n=row['net']
    target=key.split('.')[0]
    def volt(ref):
        a,b=(15,9) if ref.startswith('U') and n=='DRIVER_EN' and ref!=source else (14,7)
        return ((op.pin['3V3'][ref+'.'+str(a)]+shift)*.001,op.pin['GND'][ref+'.'+str(b)]*.001)
    top,zero=volt(source)
    v,g=volt(target)
    span=v-g
    # HCS extrema of the threshold/supply ratios at 2.0, 4.5 and 6.0 V.
    # UCC21750 p7 gives a 3.3 V test. Include both the tabulated value
    # and a proportional estimate as sensitivity to the local supply.
    if n=='DRIVER_EN':
        up,down=max(.70*span,2.31),min(.30*span,.99)
    else:
        up,down=.685*span,.26*span
    hi=top-g-row['high_loss_V']
    lo=zero-g+row['low_loss_V']
    return dict(input=key,load=op.case,path=op.name,
                receiver_supply_V=span,high_V=hi,low_V=lo,
                off_ground_mV=(zero-g)*1000.,off_supply_mV=(top-v)*1000.,
                high_margin_V=hi-up,low_margin_V=down-lo,
                rise_ns=crossing(lo,hi,up,row['rising_ohm'],row['load_pF'],True),
                fall_ns=crossing(lo,hi,down,row['falling_ohm'],row['load_pF'],False))

def detached(copper,m):
    """Lumped capacitance on every disconnected group of inputs.

    One fault per test. Keep both pieces of a failed via as capacitive
    loads. Removing a segment can miss capacitance on the severed ends.
    """
    net=copper.net
    root=LINES[net][0]+'.2'
    sinks={p for p in copper.pads if p.startswith('U')}
    pulls=set(copper.pads)-sinks-{root}
    adj,edges=connected(copper)
    for item in [*edges,'part']:
        lost=sinks-reaches(adj,root,{item}) if item!='part' else sinks.copy()
        while lost:
            data=reaches(adj,min(lost),{item})
            pins=sinks&data
            lost-=pins
            pads=len(data&set(copper.pads))
            # Include the annuli of an open if attached, even without a barrel.
            vias=len({k.split('@')[0] for k in data if k.startswith('barrel')})
            length=0.
            for k in data:
                if k.startswith('trace'):
                    a=edges[k]
                    length+=math.hypot(a['x']-a['to_x'],a['y']-a['to_y'])
            nn=len(pins)
            npull=len(pulls&data)
            driver=net=='DRIVER_EN'
            cap=length*m.line_pF_mm+vias*m.barrel_pF+pads*m.pad_pF+nn*(m.driver_pF if driver else m.hcs_pF)
            # One nominal 50 kΩ pulldown in each UCC21750. Do not apply
            # terminal 90 µA as another pull against this internal bias.
            conductance=npull/(47000.*1.02)+(nn/50000. if driver else 0.)
            if not conductance:
                raise ValueError(f'Floating {net} {pins}')
            r=1./conductance
            # Uniform 3.3 V, equal local returns, initially driven to a rail.
            # Adverse HCS leakage. Include sensitivity to lower logic supply.
            leak=0. if driver else nn*1.e-6
            threshold=.30 if driver else (1.-.685 if LINES[net][-1] else .26)
            def delay(supply):
                if threshold*supply<=leak*r:
                    raise ValueError('Leakage defeats bias')
                return .001*cap*r*math.log((supply-leak*r)/(threshold*supply-leak*r))
            yield dict(net=net,trial=m.title,open=item,inputs=' '.join(sorted(pins)),
                       pulls=npull,length_mm=length,vias=vias,load_pF=cap,bias_ohm=r,
                       adverse_leak_V=leak*r,delay_ns=delay(3.3),at_3V_ns=delay(3.))


def study(cache,board,db):
    definition=actual()
    for n in LINES:
        source,targets=assure(cache,n,board)
        z=wire(cache,n)
        for m in MODELS:
            row=trial(n,z,m)
            points=[]
            for op in db:
                for side in (-1,1):
                    dv=shifted(op,definition,'3V3',side)
                    for k in targets:
                        points.append(dict(corner=side,**logic(row,op,dv,source,k)))
            assert len(points)==38*2*12
            row.update(probes=len(points),source=source,fastest_rise_ns=min(i['rise_ns'] for i in points),
                       fastest_fall_ns=min(i['fall_ns'] for i in points))
            for key,fn in [('high_margin_V',min),('low_margin_V',min),
                           ('rise_ns',max),('fall_ns',max),
                           ('off_ground_mV',min),('off_supply_mV',max)]:
                event=fn(points,key=lambda i:i[key])
                row[key]=event[key]
                row[key+'_case']=' '.join(str(event[k]) for k in ['input','load','path','corner'])
            if row['stress60k_mW']>row['hot_rating_mW'] or max(row['load_high_mA'],row['load_low_mA'])>35.:
                raise ValueError('Check permission drive loading')
            yield row


def run(folder):
    cache=Cache()
    sha=cache.header['sha256']
    supply=json.loads((folder/'local-rails.json').read_text())
    trace=json.loads((folder/'permission-cuts.json').read_text())
    assert supply['sha256']==sha==digest(BOARD)
    assert sha==trace['board_sha256'] and not trace['floating']
    board=json.loads((folder/'board.json').read_text())
    docs=json.loads((HERE/'ti-sources.json').read_text())
    inputs={k:docs[k] for k in ['sn74hcs08','sn74hcs14','sn74hcs21','sn74hcs32','ucc21750']}
    for doc in inputs.values():
        checked_file(doc)
    test=supply['settings'][-1]
    path=OUT/'sample'/'dc'/f"{test['h_mm']:g}"/'rails'
    for k,v in test['files'].items():
        if k.startswith('sample/') and digest(path/k.split('/')[1])!=v:
            raise ValueError('Supply results do not match')
    db=list(states(path,sha,True))
    rows=list(study(cache,board,db))
    off=[]
    for n in LINES:
        copper=cache.read(n)
        check={event['item']:event['isolated'] for event in cuts(n,board,copper)}
        for m in MODELS:
            data=list(detached(copper,m))
            count={k:0 for k in check}
            for q in data:
                count[q['open']]+=len(q['inputs'].split())
            assert check==count
            off.extend(data)
    assert len(rows)==9
    table(folder/'fanout.csv',rows)
    table(folder/'open-bias.csv',off)
    write(folder/'fanout.json',dict(sha256=sha,conditions=len(db),sources=inputs,models=[vars(m) for m in MODELS],
          supply_sha256=digest(folder/'local-rails.json'),cuts_sha256=digest(folder/'permission-cuts.json'),
          probes=sum(t['probes'] for t in rows),islands=len(off)))
    for r in rows:
        key=r['net'],r['trial']
        worst=max(q['at_3V_ns'] for q in off if (q['net'],q['trial'])==key)
        print(*key,'margin V, rise/fall ns, open bias ns, stressed mW',
              *[round(q,4) for q in (min(r['high_margin_V'],r['low_margin_V']),
                  r['rise_ns'],r['fall_ns'],worst,r['stress60k_mW'])])


if __name__=='__main__':
    run(OUT/'live')
