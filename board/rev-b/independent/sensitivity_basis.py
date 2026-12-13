"""Reduce the filled board to two observers for a fixed 30 A per motor load."""
import math
import numpy as np
import json
from sensitivity_models import projected


def read(p):
    return json.loads(p.read_text())


def heat_components(folder,amp,h,weights):
    """Preserve the exact primary load vector. Separate the branch copper by subtraction."""
    from heat_load import devices,states,DEAD,FREQ
    from plate import heat
    from metal import digest

    q=heat(folder,amp,h)
    names=('conduction','edges','board','bias')
    loads=np.zeros((len(names),*q.shape))
    raw=read(folder/'loss.json')
    if raw['pcb']!=digest() or FREQ!=raw['freq_Hz'] or DEAD!=raw['dead_us']*1.e-6:
        raise ValueError('Stale heat assumptions')
    _,_,currents=states(amp)
    stats={i:read(folder/f'spice_{int(i)}'/'switch.json') for i in set(currents.values())}
    if any(d['prompt']['PCB']!=digest() for d in stats.values()):
        raise ValueError('Stale thermal device data')
    stats={i:v['stats'] for i,v in stats.items()}
    expected=devices(amp,stats)
    dc=devices(amp,stats,dead=0.,freq=0.)
    details=raw['loads'][str(amp)]
    if not set(expected)<=set(details['by_key_W']):
        raise ValueError('No matching power loss table')
    # Bias also includes support electronics. The shunts remain with the PCB.
    for part,total in details['by_key_W'].items():
        if part.endswith('.SH'):
            if abs(total-expected[part])>1.e-8:
                raise ValueError('Missing shunt')
            continue
        region,w=weights(part)
        if part in expected:
            if abs(expected[part]-total)>1.e-8:
                raise ValueError('Different device assumptions '+part)
            loads[0,0][region]+=dc[part]*w
            loads[1,0][region]+=(total-dc[part])*w
        else:
            loads[3,0][region]+=total*w
    loads[2]=q-loads.sum(axis=0)
    total=loads.sum(axis=(1,2,3))
    assert abs(total[2]-details['copper_W']-sum(v for k,v in expected.items() if k.endswith('.SH')))<1.e-7
    assert abs(total[3]-raw['aux_W'])<1.e-7
    # Every corner of the independent positive uncertainty box must remain physical.
    lower=np.array([.75,.6,.8,.8])
    upper=np.array([1.25,1.4,1.2,1.2])
    m=loads.reshape(len(names),-1)
    worst=(lower@np.maximum(0.,m)+upper@np.minimum(0.,m)).min()
    if worst < -1.e-7 or np.min(total)<=0 or np.max(abs(q-loads.sum(axis=0)))>1.e-10:
        raise ValueError(f'Nonphysical heat split. Minimum cell {worst} W')
    return q,m,dict(zip(names,total.tolist(),strict=True))


def generate(folder,h=2.):
    from heat_load import Grid,contacts,fraction,model
    from plate_solve import Plate,solver
    from plate import AIR,surface,PAD
    from metal import digest,Cache

    copper=contacts(Cache())
    control=read(folder/f'main_30_{h:g}.json')
    if control['board']!=digest() or control['pitch_mm']!=h or control['phase_A']!=30:
        raise ValueError('Thermal reference board or loading mismatch')
    with np.load(folder/f'primary_{h:g}.npz') as raw:
        if str(raw['pcb'])!=digest():
            raise ValueError('Wrong plate geometry')
        links=[raw[k] for k in ('gx','gy','gz','cap')]
    grid=Grid(pitch=h)
    def weights(key):
        return fraction(grid,copper[model().parts[key].ref])
    probes=['BU.QH','BU.TEMP']
    q,bases,watts=heat_components(folder,30,h,weights)
    observers=[]
    for key in probes:
        cells=np.zeros_like(q)
        region,w=weights(key)
        cells[0][region]=w
        observers.append(cells.ravel())
    observers=np.asarray(observers)
    contacts_per_area=PAD*2.**np.linspace(-1.,1.,7)
    table=dict(pitch_mm=h,contact=contacts_per_area.tolist(),probes=probes,watts=watts,
               curves=[],board=digest())
    area=surface(h)
    def network(coefficient):
        return Plate(*links,area,h*.001,pad=coefficient)
    for contact in contacts_per_area:
        # For symmetric A and constant heat, w' inv(A) q = inv(A)w ' q.
        # Solve only for the two observer rows and the cooling body vector.
        net=network(contact)
        invert=solver(net.A,net.shape)
        z=invert(net.g)
        body=net.g.sum()-net.g@z
        if not body>0.:
            raise ValueError('Non-passive thermal body')
        rows=[]
        for w in observers:
            response=invert(w)
            assert np.isclose(response@net.g,w@z,rtol=1.e-7)
            rows.append(np.r_[bases@response,bases@z,body,w@z].tolist())
        table['curves'].append(rows)
        print('Contact',round(contact,2),'W/m²K',watts,flush=True)
    comparisons=[]
    def check(condition,direct,source,limit):
        values=projected(np.asarray([condition]),table)
        error=max(abs(float(values[k][0])-float(direct[k])) for k in probes)
        comparisons.append(dict(source=source,condition=condition,direct=direct,
                projected={k:float(values[k][0]) for k in probes},error_C=error,limit_C=limit))
        if error>limit:
            raise ValueError(f'Thermal response error {error:.5f} °C for {source}')
    for name,r in control['paths_K_W'].items():
        check([PAD,r,AIR,1.,1.,1.,1.],
              {k:control['steady'][name]['probes_C'][k] for k in probes},name,.001)
    # Hold out asymmetric mixtures and contact conductances between sample points.
    for i,coeff in enumerate(([870.,.60,35.,1.2,.62,.9,1.1],[2600.,2.45,43.,.85,1.25,1.17,.93],
                              [1700.,1.23,40.,1.04,1.23,.82,.86])):
        contact,r,amb,*scales=coeff
        x,_=network(contact).factor()((np.array(scales)@bases).reshape(q.shape),r)
        truth={k:float(amb+w@x.ravel()) for k,w in zip(probes,observers,strict=True)}
        check(coeff,truth,'withheld '+str(i+1),.1)
    table['controls']=comparisons
    return table
