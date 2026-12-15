"""Rank uncertainty in four Revision C decisions with pinned offline SALib.

Each margin is positive on the favorable side. Independent uniform ranges
exercise the equations. They describe no population of manufactured robots.
"""
import argparse
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np

from . import upstream as up, island, source_window as sw, junction as hot, commercial as shop
from .tools import uncertain as worker
from .held import ROOT,HERE,EVIDENCE,WORK,need,canonical,digest,data_hash
from .baseline import rounded,tab,save

SEED=26742
N=4096
BOOT=64


def one(name,**equals):
    row,=[r for r in sw.read(name+'.csv') if all(r[key]==str(v) for key,v in equals.items())]
    return row


def source(series,ratio,cell):
    fixed=dict(source=cell,axes=24,architecture='region',gear=ratio,series=series,parallel=5)
    full,base=[one('source-work',**fixed,event=k) for k in ('two','run')]
    a,b=[float(r['full_allowance_A']) for r in (base,full)]
    curves=sw.load_curves()[cell]
    u,v=curves[20.],curves[30.]
    need(20.<=a/5<b/5<=30. and all(x[0]==y[0] for x,y in zip(u,v,strict=True)),'Cell domain')
    return dict(kind='source',units='V',s=series,p=5,gear=ratio,cell=cell,
      capacity_Ah=sw.SOURCES[cell].capacity_Ah,amps=[20.,30.],
      floor_V=float(full['first_V']),lines=[[x[0] for x in u],[x[1] for x in u],[x[1] for x in v]],
      ranges=dict(reserve_A=[a,b],removed=[.70,.80],path_mohm=[0.,6.],
                  sag_V=[0.,.10],plot_V=[-.03,.03]),
      reference=dict(reserve_A=b,removed=.75,path_mohm=3.,sag_V=0.,plot_V=0.),
      recorded=float(full['three_quarter_margin_V']))


def disconnected(series,ratio,forced):
    row=one('rail-choice-storage',window=series,job='H',gear=ratio,condition='change',speed_ratio='1.0',extra_trip_V='0.0')
    trip,limit,parts=[float(row[k]) for k in ('late_V','hot_rail_V','installed')]
    need(parts==6 and float(row['sufficient_uF'])==576.,'Six active capacitors expected')
    ref=dict(winding_uH=18.4,kt=.088,phase_A=72.,delay_us=5.,remaining=.64,esr_mohm=30.,trip_V=trip,rad_s=12.)
    return dict(kind='island',units='V',gear=ratio,s=series,max_V=limit,count=int(parts),nominal_uF=150.*parts,
        ranges=dict(winding_uH=[13.6,18.4],kt=[.072,.088],phase_A=[62.,72.],delay_us=[1.,10.],
            remaining=[.64,1.],esr_mohm=[15.,30.],trip_V=[trip-1.,trip+1.],rad_s=[12.,24.] if forced else [6.,12.]),
        reference=ref,recorded=float(row['headroom_V']))


def joint(gear,slow):
    task='loaded_slow' if slow else 'gravity'
    row=one('gearbox-limits',estimate=f'g{gear}_{task}')
    a=float(row['phase_command_cap_A'])
    load,rotor,torque=[float(row[k]) for k in ('output_kgm2','motor_kgm2','plateau_Nm')]
    return dict(kind='joint',units='Nm',gear=gear,accel=49. if slow else 100.,peak_A=a,
        ranges=dict(available=[.9,1.],efficiency=[.8,.95],kt=[.072,.088],
                    load_J=[.75*load,1.25*load],rotor_J=[.75*rotor,1.25*rotor],
                    gravity_Nm=[.8*torque,1.2*torque],drag_Nm=[0.,.05*torque]),
        reference=dict(available=1.,efficiency=.90,kt=.08,load_J=load,
              rotor_J=rotor,gravity_Nm=torque,drag_Nm=0.),
        recorded=float(row['room_at_peak_Nm']))


def thermal(gear,series,hz):
    r=one('rail-choice-commercial',reduction=gear,window=series,hz=hz,ambient_C='40.0')
    f=hot.MODELS['x1']
    x=shop.M['x1']
    path=float(r['phase_path_mohm'])
    v=float(r['full_V'])
    amps=240./gear
    theta=np.arange(360)*math.tau/360.
    _,j,_=hot.common('x1',v,hz,'fan_12v',40.,theta,True,amps,path*.001)
    angle=int(np.argmax(j.max(axis=1)))
    phi=theta[angle:angle+1]
    fixed,sq=hot.distribution('x1',v,hz,amps,phi)
    dg,ds=hot.duty_term('x1',phi,v,.001)
    r0=f['R25']*1000.
    max_c=x['maxJunctionTemp']
    return dict(kind='hot',units='K',gear=gear,s=series,max_C=max_c,angle_deg=angle,
        hz=hz,bus=v,board_W=shop.loss_w('x1',v,hz,amps),alpha=f['alpha'],amps=amps,
        gain=hot.rise('x1').tolist(),fixed=fixed[0].tolist(),sq=sq[0].tolist(),
        fixed_k=(dg[0]*amps**3).tolist(),sq_k=(ds[0]*amps**3).tolist(),
        ranges=dict(ambient_C=[25.,50.],board_K_W=[1.9,3.],path_mohm=[35.,60.],
                    on_mohm=[.9*r0,1.1*r0],loss_factor=[.9,1.1],local_factor=[.8,1.2]),
        reference=dict(ambient_C=40.,board_K_W=x['cooling']['fan_12v'][0],
             path_mohm=path,on_mohm=r0,loss_factor=1.,local_factor=1.),
        recorded=max_c-float(r['hold_hot_C']))


def cases():
    jobs={'control':dict(kind='control',units='1',ranges={k:[-math.pi,math.pi] for k in 'abc'},
                          reference=dict(a=0.,b=0.,c=0.),recorded=0.)}
    for n,g,hz in [(9,12,15000),(10,8,17000)]:
        prefix=f'{n}s_g{g}'
        for cell in sw.SOURCES:
            jobs[f'source_{prefix}_{cell}']=source(n,g,cell)
        for forced in (False,True):
            jobs[f'island_{prefix}_'+('forced' if forced else 'ordinary')]=disconnected(n,g,forced)
        for slow in (False,True):
            jobs[f'joint_g{g}_'+('slow' if slow else 'fast')]=joint(g,slow)
        jobs['x1_'+prefix]=thermal(g,n,hz)
    jobs['x1_9s_g8']=thermal(8,9,15000)
    return jobs


def check_references(jobs):
    errors={}
    for name,c in jobs.items():
        r=c['reference']
        need(set(r)==set(c['ranges']) and all(a<=r[k]<=b and a<b for k,(a,b) in c['ranges'].items()),
             'Ranges and reference '+name)
        value=worker.margins(c,np.array([[r[k] for k in c['ranges']]]))[0]
        err=abs(float(value)-c['recorded'])
        need(err<1.e-5,'Model disagrees with baseline '+name+' '+str(err))
        errors[name]=float(f'{err:.4g}')
        if c['kind']=='island':
            z=worker.extremes(c)
            ref=[]
            for col in z:
                x=dict(zip(c['ranges'],col))
                machine=island.Island(gear=c['gear'],L_scale=x['winding_uH']/16.,K_scale=x['kt']/.08,
                            latency_us=x['delay_us'],ratio=x['rad_s']/12.,override_A=x['phase_A'])
                v=island.envelope(x['trip_V'],machine.emf,x['remaining']*c['nominal_uF']*1.e-6,
                      machine.i,machine.J,machine.dt,x['esr_mohm']*.001/c['count'])
                ref.append(c['max_V']-v)
            need(np.max(abs(worker.margins(c,z)-ref))<1.e-10,'Disconnect corner cross-check')
    return errors


def angular_check(c):
    """Compare the fixed orientation approximation with all 360 steady poses."""
    need(c['kind']=='hot','Temperature comparison')
    phi=np.arange(360)*math.tau/360.
    fixed,sq=hot.distribution('x1',c['bus'],c['hz'],c['amps'],phi)
    corners=worker.extremes(c)
    offsets=[]
    angles=[]
    for row,y in zip(corners,worker.margins(c,corners),strict=True):
        x=dict(zip(c['ranges'],row))
        g,s=hot.duty_term('x1',phi,c['bus'],.001*x['path_mohm'])
        board=x['ambient_C']+c['board_W']*x['board_K_W']*x['loss_factor']
        coeff=(fixed+g*c['amps']**3,(sq+s*c['amps']**3)*x['on_mohm']*.001/hot.MODELS['x1']['R25'])
        js=hot.solve('x1',board,coeff,hot.rise('x1')*x['local_factor'])[0]
        offsets.append(abs(y+js.max()-c['max_C']))
        angles.append(int(js.max(axis=1).argmax()))
    need(max(offsets)<.01,'Critical orientation changed')
    return dict(corners=len(angles),angles_deg=sorted(set(angles)),max_diff_K=round(max(offsets),7))


def control():
    v1=.5*(1.+.1*math.pi**4/5.)**2
    v2=49./8.
    v13=.005*math.pi**8*(1./9.-1./25.)
    return np.array([[v1,v2,0.],[v1+v13,v2,v13]])/(v1+v2+v13)


def run(design):
    tree,info=up.source('SALib')
    WORK.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=WORK,prefix='sobol-') as tmp:
        folder=Path(tmp)
        (folder/'input.json').write_text(canonical(design))
        with up.dependencies('python-packages.txt') as (deps,versions):
            proc=up.isolate(['/usr/bin/python3','-I','-B','/work.py'],folder,
                 {'/tool':tree,'/deps':deps,'/work.py':HERE/'tools/uncertain.py'},timeout=100)
            need(not proc.stdout and not proc.stderr,'Unexpected SALib log '+proc.stdout+proc.stderr)
        reply=json.loads((folder/'response.json').read_text())
    results=reply.pop('results')
    return results,dict(SALib=info,packages=versions,host=reply)

def reduce(jobs,data):
    need(set(jobs)==set(data),'Missing SALib case')
    summary=[]
    indices=[]
    for name,c in sorted(jobs.items()):
        result=data[name]
        names=sorted(c['ranges'])   # Input serialization is canonical.
        need(names==list(c['ranges']),'Noncanonical sensitivity variable order')
        large,small=(result['indices'][str(n)] for n in [N,N//4])
        share,before=(np.array([x['S1'],x['ST']]) for x in (large,small))
        intervals=np.array([large['S1_conf'],large['ST_conf']])
        need(share.shape==intervals.shape==before.shape==(2,len(names)) and
             np.isfinite(share+before+intervals).all() and np.all(intervals>=0),'Invalid sensitivity')
        if name=='control':
            need(np.max(abs(share-control()))<.04,'Ishigami analytic test')
        change=np.max(abs(share-before),axis=0)
        order=np.argsort(-share[1])
        leader,second=order[:2]
        reliable=bool(change.max()<=.03 and intervals.max()<=.10)
        clear=bool(reliable and share[1,leader]-intervals[1,leader]>
                   share[1,second]+intervals[1,second])
        for j in order:
            low,high=c['ranges'][names[j]]
            indices.append(rounded(dict(case=name,variable=names[j],low=low,high=high,
                main=float(share[0,j]),total=float(share[1,j]),
                main_half=float(intervals[0,j]),total_half=float(intervals[1,j]),
                main_small=float(before[0,j]),total_small=float(before[1,j]),max_change=float(change[j]))))
        q1,q2,q3=result['quantiles']
        need(q1<=q2<=q3 and result['count']==N*(len(names)+2),'Study size')
        minimum=np.array([[*result['min_values']]])
        need(abs(worker.margins(c,minimum)[0]-result['minima'])<1e-7,'Corner identity')
        summary.append(rounded(dict(case=name,unit=c['units'],trials=result['count'],
              baseline=c['recorded'],corner_low=result['minima'],p05=q1,p50=q2,p95=q3,
              corner_high=result['maxima'],largest=names[leader],total=float(share[1,leader]),
              second=names[second],next_total=float(share[1,second]),
              maximum_change=float(change.max()),largest_half=float(intervals.max()),
              convergence='check' if not reliable else 'distinct' if clear else 'overlap')))
    return summary,indices


def verify(record=False):
    inputs=[HERE/k for k in ('influence.py','tools/uncertain.py','upstream.py','source_window.py',
          'cell_curves.py','island.py','actuator.py','junction.py','commercial.py','thermal.py')]
    inputs.extend([shop.PROFILES,shop.OUT,hot.NETWORK])
    inputs.extend(EVIDENCE/f for f in ('gearbox-limits.csv','rail-choice-commercial.csv',
         'rail-choice-storage.csv','source-work.csv','cell-curves.csv','cell-curves.json'))
    design=json.loads(canonical(dict(seed=SEED,N=N,resamples=BOOT,jobs=cases())))
    errors=check_references(design['jobs'])
    sweep={k:angular_check(c) for k,c in design['jobs'].items() if c['kind']=='hot'}
    data,versions=run(design)
    summary,indices=reduce(design['jobs'],data)
    doc=dict(design=design,versions=versions,reference_errors=errors,orientation=sweep,
             inputs={str(p.relative_to(ROOT)):digest(p) for p in inputs},tables={},
             lowest_corner={k:dict(zip(sorted(design['jobs'][k]['ranges']),r['min_values'],strict=True))
                            for k,r in data.items()})
    for name,rows in (('influence',summary),('influence-ranks',indices)):
        body=tab(rows)
        save(EVIDENCE/(name+'.csv'),body,record)
        doc['tables'][name]=data_hash(body.encode())
    save(EVIDENCE/'influence.json',canonical(doc),record)
    print('SALib',versions['SALib']['version'],len(summary),'models including analytical control,',
          sum(r['trials'] for r in summary),'evaluations,',sum(r['convergence']=='check' for r in summary),
          'need convergence review')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
