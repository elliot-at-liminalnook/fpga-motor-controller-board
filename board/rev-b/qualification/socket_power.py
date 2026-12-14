"""How much current can each contact carry when the two connectors mate?

Use the same as-filled copper meshes, primary loads and motor events as
supply_points.py. Redistribute the fixed module demand through a resistance
per mated contact and finite path to an assumed common point in the module.
Separate three bank pairs. No assertion of a module layout or R distribution.
Units at the impedance boundary are millivolts, milliohms, amperes.
"""
from functools import lru_cache
from pathlib import Path
import math

import numpy as np

from inventory import BOARD,OUT,DESIGN,table,write,digest,rows
from part_evidence import read,need,sets
from supply_points import extra_pins,pairs,rails,states,ref,actual,stages,Cache
from rail_budget import Demand
from guard_screen import feedback
from sheets import Network
from metal import CACHE

# Sipeed 52300 p5 signals. Keep the three IO banks separate within the module.
GROUPS={'5V':{'core':['J2501.'+str(i) for i in (52,54,56,58,60)]},
        '3V3':{'io01':['J2502.24','J2502.26'],'io23':['J2501.2','J2501.4'],
               'io67':['J2502.29','J2502.31']},
        'GND':{'return':['J2501.'+str(i) for i in (1,19,29,35,41,47,53,59)]+
                        ['J2502.'+str(i) for i in (1,2,15,27,28,45,50,59,60)]}}
LIMIT=.300  # Hirose DF40 p5 60 positions, rated 0.3 A.
RAILS=('5V','3V3','GND')


def contacts(net):
    return [p for v in GROUPS[net].values() for p in v]


def grouping(net):
    return np.asarray([[float(p in group) for group in GROUPS[net].values()] for p in contacts(net)])


def checked_pins(board):
    for rail in RAILS:
        parts={r+'.'+p['pin'] for r in ('J2501','J2502') for p in board[r]['pads'] if p['net']==rail}
        sets(parts,contacts(rail),'SOM supply '+rail)
        need(len(parts)==len(contacts(rail)),'Repeated supply contact')
    need(sum(len(contacts(n)) for n in RAILS)==28,'Missing supply contacts')


@lru_cache(maxsize=2)
def initial(high):
    demand=Demand(int(high)).all_loads()
    result={}
    for rail in RAILS:
        a={ref(k,i):v for (k,i),v in demand.ports[rail].items() if k.startswith('SOM.')}
        need(set(a)<=set(contacts(rail)),'New supply path '+rail)
        result[rail]=np.array([a.get(k,0.) for k in contacts(rail)])
    need(abs(sum(v.sum() for v in result.values()))<1.e-12,'Unbalanced module loads')
    return result


def matrix(cache,net,h,points):
    """Excite each socket at 1 A against the same reference port."""
    pins=contacts(net)
    ports,original,lookup=rails.samples(net,Demand(0).all_loads())
    # Preserve insertion order and align each terminal with rails.run(extra).
    for pad in sorted(points):
        if pad not in lookup:
            name='probe.'+pad
            ports[name]=[pad]
            lookup[pad]=name
    refpad='branch' if net=='GND' else lookup[ref(stages[net].top)]
    gauge=[]
    if net=='GND':
        for k in RAILS[:2]:
            stage=stages[k]
            gauge.extend([ref(stage.control,stage.ctl_pin),ref(stage.low,2)])
    m=Network(cache.read(net),ports,h,verbose=True).compile()
    columns=[]
    for pad in pins:
        out=m.solve({lookup[pad]:1.,refpad:-1.})
        columns.append([out.port[lookup[q]]-out.port[refpad] for q in pins+gauge])
    transfer=np.array(columns).T
    z=transfer[:len(pins)]
    np.testing.assert_allclose(z,z.T,atol=1.e-7,rtol=1.e-8)
    need(np.linalg.eigvalsh(z).min()>0.,'Bad transfer impedance '+net)
    # Independent combined excitation with positive and negative contacts.
    excited=np.linspace(-.2,.2,len(pins))
    amps=dict(original)
    for pad,v in zip(pins,excited,strict=True):
        point=lookup[pad]
        amps[point]=amps.get(point,0.)+v
    a=m.solve(amps)
    b=m.solve(original)
    real=np.array([(a.port[lookup[q]]-b.port[lookup[q]])-(a.port[refpad]-b.port[refpad]) for q in pins+gauge])
    err=float(np.max(np.abs(real-transfer@excited)))
    need(err<1.e-5,'Combined solve differs on '+net)
    print(net,h,'mΩ range',z.min(),z.max(),'combined injection error mV',err,flush=True)
    return dict(net=net,pins=pins,references=gauge,r_mOhm=z.tolist(),
                ground_feedback_mOhm=transfer[len(pins):].tolist(),direct_mV=err)


def balance(z,voltage,base,membership,r):
    """I positive into module. U is a common potential per contact group.

    Solve (Z + R) I + M U = Vbase + Z Ibase and Mᵀ I = Mᵀ Ibase.
    Remove open branches before solving. Keep their original share in the
    right-hand sides. A missing entire group has no DC solution here.
    """
    z,v,b,m,r=map(lambda a:np.asarray(a,dtype=float),(z,voltage,base,membership,r))
    n=len(v)
    k=m.shape[1]
    if (z.shape!=(n,n) or m.shape[0]!=n or b.shape!=(n,) or r.shape!=(n,) or
        not np.isfinite(z).all() or not np.isfinite(b).all() or not np.isfinite(v).all() or
        not np.all(r>0.) or not np.all(m.sum(axis=1)==1.) or not np.isin(m,[0.,1.]).all()):
        raise ValueError('Invalid contact data')
    live=np.isfinite(r)
    if min(m[live].sum(axis=0))<1.:
        raise ValueError('All contacts in a supply group open')
    g=m[live]
    lhs=z[live][:,live]+np.diag(r[live])
    x=np.linalg.solve(np.block([[lhs,g],[g.T,np.zeros((k,k))]]),np.r_[(v+z@b)[live],m.T@b])
    amps=np.zeros_like(r)
    amps[live]=x[:-k]
    residual=v+z@(b-amps)-m@x[-k:]
    if max(abs(residual[live]-r[live]*amps[live]))>1.e-6 or max(abs(m.T@(amps-b)))>1.e-9:
        raise ValueError('Module KCL or contact voltage error')
    return amps,x[-k:]


def variations():
    # 90 mΩ is a published low-level AC comparison. Neither it nor our
    # smaller examples bound actual DC paths through both printed boards.
    for r in (5.,20.,45.,90.):
        for extra in (0.,20.,50.):
            yield 'equal',None,r,r,extra
    for net in RAILS:
        for name in contacts(net):
            yield 'low',name,45.,5.,0.
            yield 'higher',name,20.,90.,0.
            yield 'open',name,20.,None,0.
            yield 'open',name,90.,None,0.
            yield 'low',name,45.,5.,20.


def resistors(net,change,r,exception):
    return np.array([(math.inf if exception is None else exception) if p==change else r for p in contacts(net)])


def calculate(op,matrices,settings,config):
    kind,change,r,exception,module=settings
    initial_amperes=initial(op.case=='high')
    i,raw,heat,low,high={},{},{},{},{}
    for net in RAILS:
        names=contacts(net)
        voltages=[op.pin[net][p] for p in names]
        z=matrices[net]['r_mOhm']
        rc=resistors(net,change,r,exception)
        i[net],u=balance(z,voltages,initial_amperes[net],grouping(net),rc+module)
        heat[net]=i[net]**2*np.where(np.isfinite(rc),rc,0.)
        raw.update(zip(GROUPS[net],u,strict=True))
    gshift=np.array(matrices['GND']['ground_feedback_mOhm'])@(initial_amperes['GND']-i['GND'])
    for j,rail in enumerate(RAILS[:2]):
        st=stages[rail]
        ctl=op.gnd(st.control,st.ctl_pin)+gshift[2*j]
        fb=op.gnd(st.low,2)+gshift[2*j+1]
        for group in GROUPS[rail]:
            def level(ratio,ref_v):
                return (ratio*(ctl-fb)+ctl+1000.*ref_v*(1+ratio)-op.get(rail,st.top)+raw[group]-raw['return'])
            low[group]=level(*feedback(config,rail,-1))
            high[group]=level(*feedback(config,rail,1))
    key=dict(case=op.case,event=op.name,distribution=kind,changed=change or '',contact_mOhm=r,
             exceptional_mOhm=exception,module_series_mOhm=module)
    sites=[]
    for net in RAILS:
        for j,p in enumerate(contacts(net)):
            sites.append(dict(**key,net=net,pin=p,current_A=i[net][j],
                         initial_A=initial_amperes[net][j],loss_mW=heat[net][j]))
    result=dict(**key)
    for net,tag in zip(RAILS,['input','bank','ground'],strict=True):
        j=int(np.argmax(abs(i[net])))
        result[tag+'_A']=abs(i[net][j])
        result[tag+'_pin']=contacts(net)[j]
    result.update(excess_contacts=sum(int(abs(s['current_A'])>LIMIT+1.e-9) for s in sites),
                  total_contact_mW=sum(s['loss_mW'] for s in sites),
                  core_low_mV=low['core'],core_high_mV=high['core'],return_mV=raw['return'],
                  bank_min_mV=min(low[v] for v in low if v!='core'),bank_max_mV=max(high[v] for v in high if v!='core'))
    return result,sites


def run(folder,meshes=(.07,.05)):
    cache=Cache()
    rev=digest(BOARD)
    board=read(folder/'board.json')
    need(read(folder/'reconciliation.json')['board_sha256']==rev,'Outdated inventory')
    checked_pins(board)
    points=extra_pins(list(pairs(board)))
    cfg=actual()
    names=list(variations())
    need(len(names)==len(set(names))==152,'Missing load variations')
    previous=None
    matrices={}
    inputs=[folder/'board.json',folder/'reconciliation.json',CACHE,Path(__file__),
            Path(__file__).with_name('supply_points.py')]
    inputs.extend([DESIGN/'fields'/(s+'.py') for s in ('sheets','rails','metal','rail_result','rail_budget','guard_screen')])
    for h in meshes:
        data=OUT/'probe'/'dc'/f'{h:g}'/'rails'
        inputs.extend(sorted(data.glob('*.csv')))
        inputs.extend(sorted(data.glob('*.json')))
    hashes={str(p.relative_to(DESIGN)):digest(p) for p in inputs}
    for h in meshes:
        source=OUT/'probe'/'dc'/f'{h:g}'/'rails'
        static=list(states(source,rev,True))
        need(len(static)==38,'Missing rail cases')
        sets(['5V','3V3','GND','SAFE12','DRV15','LINK'],[q.stem for q in source.glob('*.json')],'Extra or missing solutions')
        systems={net:matrix(cache,net,h,points[net]) for net in RAILS}
        matrices[str(h)]=systems
        runs=[]
        samples=[]
        peaks={}
        for op in static:
            for settings in names:
                summary,sites=calculate(op,systems,settings,cfg)
                runs.append(summary)
                if settings[0]=='equal' and settings[1] is None and settings[-1]==0.:
                    samples+=sites
                for row in sites:
                    k=row['pin'],row['distribution'],row['module_series_mOhm']
                    if k not in peaks or abs(row['current_A'])>abs(peaks[k]['current_A']):
                        peaks[k]=row
        print('mesh',h,'scenarios',len(runs),'pins in equal contact comparisons',len(samples),flush=True)
        if previous is not None:
            fields=('input_A','bank_A','ground_A','bank_min_mV','bank_max_mV','core_low_mV','core_high_mV','return_mV')
            delta={k:max(abs(a[k]-b[k]) for a,b in zip(previous,runs,strict=True)) for k in fields}
            changed=sum((a['excess_contacts']!=0)!=(b['excess_contacts']!=0) for a,b in zip(previous,runs,strict=True))
            print('Refinement',delta,'changed threshold',changed,flush=True)
        previous=runs
    need(len(meshes)==2 and meshes[0]>meshes[1] and len(samples)==4*28*38,'Resolution checks')
    totals={}
    for tag in ('equal','higher','low','open'):
        group=[v for v in runs if v['distribution']==tag]
        peak=lambda k:max(a[k] for a in group)
        totals[tag]=dict(runs=len(group),over=sum(a['excess_contacts']>0 for a in group),
                         input_A=peak('input_A'),bank_A=peak('bank_A'),ground_A=peak('ground_A'),
                         minimum_IO_mV=min(a['bank_min_mV'] for a in group),
                         minimum_core_mV=min(a['core_low_mV'] for a in group))
        print(tag,totals[tag],flush=True)
    need((digest(BOARD)==rev and hashes=={str(p.relative_to(DESIGN)):digest(p) for p in inputs}),
         'Inputs changed during socket study')
    files={'socket-power.csv':runs,'socket-pins.csv':samples,'socket-maxima.csv':list(peaks.values())}
    for k,items in files.items():
        table(folder/k,items)
    write(folder/'socket-power.json',dict(board_sha256=rev,inputs=hashes,files={k:digest(folder/k) for k in files},
            mesh_mm=meshes,transfer=matrices,maximum_mesh_change=delta,classification_changes=changed,
            cases=totals,limit_per_pin_A=LIMIT))
    need(max(delta[k] for k in fields if k.endswith('_mV'))<.5 and
         max(delta[k] for k in fields if k.endswith('_A'))<.005,'Inspect mesh dependence of individual contacts')


if __name__=='__main__':
    run(OUT/'live')
