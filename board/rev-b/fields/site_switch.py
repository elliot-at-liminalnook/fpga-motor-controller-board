"""Compare the same routed phase pulses with and without induced copper current.

The branch matrices, source and gate ports, devices, direction and pulse
must agree. Hold the base distribution fixed by removing only the explicit
shorted magnetic modes. Write separate output from the original studies.
"""
import argparse
import csv
from dataclasses import replace
from pathlib import Path

import numpy as np

from division import response
from drive_cases import locations,assembly
from eddy_review import checked
from edge_sweep import execute,records,reuse,write,digest,WORK
from loops import LEGS,ROOT,read_result,dump,table
from metal import digest as board_hash
from winding_spice import test as verify_circuit

STEPS={'coarse':(.16,.25,60),'mid':(.125,.2,68),'fine':(.10,.125,72)}
TAGS={'coarse':'eddy_sites','mid':'eddy_sites_mid','fine':'eddy_sites_fine'}
PORTS='PCB Leg Model Case Modes Drives MaxAC_mOhm MaxR_pct DiagR_pct MaxL_pct DiagL_pct Max_mOhm Max_nH'
TRIALS=('p15','n15','p30','n30','p60','n60','p_sharp','n_sharp','p_loose','n_loose')
MEASURE=('maxV','peakIdleA','idleGateV','minGateV','onGateV','stepExcess_uJ','activeEdge_uJ',
         'idleEdge_uJ','on10_ns','to1V_ns','turnOnV','turnOffV','peakChannelA','reverseA')


def phase_site(leg,mesh):
    return (TAGS[mesh] if leg!='AU' else {'coarse':'eddy','mid':'eddy_medium','fine':'eddy_fine'}[mesh])


def check_network(leg,mesh):
    name=phase_site(leg,mesh)
    d=checked(ROOT/name,leg,board_hash())
    if (d['h_mm'],d['pitch_mm'],d['eddy']['steps'])!=STEPS[mesh]:
        raise ValueError('Incorrect induction mesh')
    if (d['gate_caps'],d['drive_bypass'],d['gate_position'],d['margin_mm'],
        d['package_height_mm'],d['wire_radius_mm'],d['bulk_height_mm'])!=('GX','CG',0.,10.,1.,.6,4.):
        raise ValueError('Wrong port layout')
    fixed='site_fixed_'+mesh
    control={k:v for k,v in d.items() if k!='eddy'}
    if mesh=='fine':
        legacy=read_result(ROOT/'g_nominal',leg,d['PCB'])
        if legacy['names']!=d['names']:
            raise ValueError('Original port list changed')
        for k in ('L_nH','R_mOhm'):
            np.testing.assert_allclose(legacy[k],d[k],rtol=1.e-7,atol=1.e-7)
    dump(ROOT/fixed/(leg+'.json'),control)
    rows=[]
    for label,r in [('fixed',control),('induced',d)]:
        for v in (50.4,60.3):
            f=np.array([1.,3.6,5.,10.,20.,40.])
            ports,z,amp=response(r,f,v)
            for i,mhz in enumerate(f):
                rows.append(dict(PCB=d['PCB'],leg=leg,mesh=mesh,distribution=label,V=v,MHz=mhz,
                     R_mOhm=z[i].real,L_nH=z[i].imag/(2*np.pi*mhz),largest=ports[abs(amp[i]).argmax()],
                     max_A_A=abs(amp[i]).max(),nodes=d['eddy']['nodes'],blocks=d['eddy']['steps']))
                if mhz==10. and v==50.4:
                    print(leg,mesh,label,'10 MHz mΩ, nH',round(rows[-1]['R_mOhm'],5),round(rows[-1]['L_nH'],5))
    return fixed,name,rows


def stimuli(leg,mesh,*,omit=False):
    base={name.removeprefix(leg+'_'):p for name,p in locations() if p.leg==leg}
    if set(base)!=set(TRIALS):
        raise ValueError('Phase pulse coverage')
    source=phase_site(leg,mesh)
    for key in TRIALS:
        p=base[key]
        yield key+'_fixed',replace(p,board='site_fixed_'+mesh)
        yield key+'_coupled',replace(p,board=source)
    if mesh=='fine':
        for key in ('p_loose','n_loose','p30','n30'):
            p=base[key]
            yield key+'_step',replace(p,board=source,step=.25,reltol=1.e-5)
        if omit:
            for key,p in assembly():
                if key in ('p_loose_drive','n_loose_drive','p_loose_idle','n_loose_idle',
                           'p_normal_drive','n_normal_drive','p_sharp_drive','n_sharp_drive',
                           'p_sharp_idle','n_sharp_idle'):
                    event=replace(p,leg=leg,board=source,freeze=0.)
                    fitted=base[key.split('_')[0]+'60' if '_normal_' in key else key.rsplit('_',1)[0]]
                    if {k:x for k,x in vars(event).items() if k!='missing'}!=vars(replace(fitted,board=source)):
                        raise ValueError('The omitted component is not the only change')
                    yield key+'_absent',event
                    if key.endswith(('loose_drive','sharp_drive')):
                        yield key+'_absent_step',replace(event,step=.25,reltol=1.e-5)
                    if key.endswith('loose_drive'):
                        yield key+'_absent_fine',replace(event,step=.125,reltol=5.e-6)


def check_pair(p,q):
    if p.board==q.board or replace(p,board=q.board)!=q:
        raise ValueError('Comparisons use different electrical assumptions')


def numerical(p,stats):
    # Same numerical gates as drive_checks.py. These are separate from
    # any limits on transistor voltage or current.
    if not (stats['maxKCLA']<.001 and max(stats[k] for k in ('activeEnergyError_pct',
            'idleEnergyError_pct','capError_pct'))<.5 and
            min(stats[k] for k in ('on10_ns','off90_ns','width50_ns'))>0):
        raise ValueError('Check continuity, charge, energy or completed switch event')
    for side in 'HL':
        cap,_=p.gate_components(side)
        scale=max(1.,stats['GX'+side+'_vpk']*cap)
        if not stats['GX'+side+'_chargeError_nC']<.01*scale:
            raise ValueError('Check gate capacitor charge')


def values(path,cases):
    with path.with_suffix('.csv').open() as f:
        rows=list(csv.DictReader(f))
    if [r['name'] for r in rows]!=list(cases):
        raise ValueError('Missing site waveform')
    out={}
    for row in rows:
        k=row['name']
        p=cases[k]
        stats=reuse(path/k,p,records(p))
        if not stats or row['status']!='computed' or row['PCB']!=board_hash():
            raise ValueError('Stale waveform '+k)
        numerical(p,stats)
        for field in MEASURE:
            if field not in stats or (stats[field] is None and row[field]!='') or (
                    stats[field] is not None and float(row[field])!=stats[field]):
                raise ValueError('Waveform statistics differ '+k+' '+field)
        out[k]=stats
    return out


def summarize(leg,mesh,cases,stats):
    results=[]
    for k in TRIALS:
        a,b=k+'_fixed',k+'_coupled'
        check_pair(cases[a],cases[b])
        s,t=stats[a],stats[b]
        step=stats.get(k+'_step')
        # The design screen and component ceiling are different questions.
        results.append(dict(PCB=board_hash(),leg=leg,mesh=mesh,trial=k,phase_A=cases[a].amp,
                bus_V=cases[a].bus,**{mode+'_'+v:w[v] for mode,w in [('fixed',s),('coupled',t)] for v in MEASURE},
                followup_step_V=step['maxV'] if step else None,
                step_change_pct=(step['maxV']/t['maxV']-1.)*100 if step else None,
                over_screen=t['maxV']>160.,over_device=t['maxV']>200.,
                gate_above_20=max(t['onGateV'],t['idleGateV'],-t['minGateV'])>20.))
        print(leg,mesh,k,'fixed to coupled peak',round(s['maxV'],3),round(t['maxV'],3),
              'V. Idle',round(s['peakIdleA'],4),round(t['peakIdleA'],4),'A')
    return results


def run(leg,meshes,omit=False):
    assert len(set(meshes))==len(meshes) and leg in LEGS
    if omit and 'fine' not in meshes:
        raise ValueError('Request the fine mesh for omission comparisons')
    tag='site_'+leg
    all_edges=[]
    measured=[]
    check=[]
    inputs=[Path(__file__).resolve()]
    for mesh in meshes:
        fixed,source,ports=check_network(leg,mesh)
        measured+=ports
        check+=verify_circuit(source,leg,all_ports=True)
        inputs.extend(ROOT/n/(leg+'.json') for n in [fixed,source])
        prefix=tag+'_'+mesh
        cases=dict(stimuli(leg,mesh,omit=omit))
        expected=20+(4+int(omit)*16 if mesh=='fine' else 0)
        if len(cases)!=expected:
            raise ValueError('Missing phase cases')
        execute(prefix,cases.items(),resume=True)
        stats=values(WORK/prefix,cases)
        inputs.append(WORK/(prefix+'.csv'))
        all_edges+=summarize(leg,mesh,cases,stats)
    folder=WORK/tag
    folder.mkdir(exist_ok=True)
    write(folder/'network.csv',measured)
    table(folder/'ac.csv',PORTS,check)
    write(folder/'edges.csv',all_edges)
    dump(folder/'proof.json',dict(PCB=board_hash(),leg=leg,meshes=meshes,omission=omit,
        inputs={str(p.relative_to(Path(__file__).resolve().parents[1])):digest(p) for p in inputs},
        outputs={p.name:digest(p) for p in folder.glob('*.csv')}))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('leg',choices=LEGS)
    p.add_argument('--meshes',nargs='+',choices=STEPS,default=list(STEPS))
    p.add_argument('--omissions',action='store_true')
    args=p.parse_args()
    run(args.leg,args.meshes,args.omissions)
