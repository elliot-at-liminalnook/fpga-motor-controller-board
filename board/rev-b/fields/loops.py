"""Closed-loop copper resistance and magnetostatic energy on the filled PCB."""
import argparse
import json
import time
import numpy as np

from metal import Cache,FOLDER,LEGS,table
from loop_basis import build,Circuit,Process,metal

ROOT=FOLDER/'loops'
ALL=(*LEGS,'D1','D2')


def compute(leg,h=.1,pitch=.125,margin=10.,height=1.,radius=.6,bulk_height=4.,
            *,proc=Process(),bulk=True,extras=True,gates=False,bypass='CG',gate_position=0.,gate_caps=None,read=metal,observer=None):
    # Include the fitted capacitor ports in every driven phase model.
    # An open-capacitor comparison can remove those ports after extraction.
    if gate_caps is None and gates and leg in LEGS:
        gate_caps='GX'
    spec=Circuit(leg,bulk=bulk,extras=extras,gates=gates,bypass=bypass,gate_caps=gate_caps)
    job=build(spec,h,pitch,margin,proc=proc,read=read,observer=observer)
    job.devices(height,radius,bulk_height,gate_position)
    r,horizontal,vertical=job.matrices()
    result=dict(R_mOhm=r,L_nH=horizontal+vertical,horizontal_nH=horizontal,vertical_nH=vertical,
                PCB=Cache().header['sha256'],leg=leg,names=spec.names,
                gate_caps=gate_caps,drive_bypass=bypass if gates else None,gate_position=gate_position,
                bound_mm=job.limits,margin_mm=margin,h_mm=h,pitch_mm=pitch,
                package_height_mm=height,wire_radius_mm=radius,bulk_height_mm=bulk_height,
                temp_C=proc.celsius,wall_mm=proc.wall,foil_mm=proc.foil,
                hole_A=job.maxhole,net_mOhm=job.resistances,contacts_A=job.amps,
                maxResidual_A=job.residual,maxResidual_Amm=np.max(abs(job.field.net())),
                maxResidual_W=job.error)
    return job,result


def encode(obj):
    if isinstance(obj,(np.ndarray,np.generic)):
        return obj.tolist()
    raise TypeError(str(type(obj)))


def dump(path,study):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(study,default=encode,indent=1,sort_keys=True,allow_nan=False)+'\n')


def read_result(folder,leg,sha=None):
    doc=json.loads((folder/(leg+'.json')).read_text())
    if sha is None:
        sha=Cache().header['sha256']
    assert doc['PCB']==sha and doc['leg']==leg
    for k in ('R_mOhm','L_nH'):
        m=np.asarray(doc[k])
        assert m.shape==(len(doc['names']),)*2
        assert np.allclose(m,m.T,rtol=1.e-7,atol=1.e-7)
        assert np.linalg.eigvalsh(m).min()>0.
        doc[k]=m
    return doc


def summary(folder,legs):
    sha=Cache().header['sha256']
    rows=[]
    for leg in legs:
        d=read_result(folder,leg,sha)
        r,l=d['R_mOhm'],d['L_nH']
        for i,n in enumerate(d['names']):
            branch=max(d['hole_A'],key=lambda k:d['hole_A'][k][i])
            rows.append([sha,leg,n,d['h_mm'],d['pitch_mm'],d['margin_mm'],r[i,i],l[i,i],
                         d['horizontal_nH'][i][i],d['vertical_nH'][i][i],
                         branch,d['hole_A'][branch][i],d['maxResidual_A'],d['maxResidual_Amm'],d['maxResidual_W']])
    table(folder/'diagonal.csv','PCB Leg Loop Mesh_mm Pitch_mm Margin_mm R_mOhm L_nH Horizontal_nH '
          'Vertical_nH MaxHoleNet Hole_AperA Residual_A Closure_Amm Power_W',rows)


def run(folder,legs,**kw):
    folder.mkdir(parents=True,exist_ok=True)
    for leg in legs:
        tick=time.monotonic()
        work,d=compute(leg,**kw)
        dump(folder/(leg+'.json'),d)
        print(leg,'s',round(time.monotonic()-tick,2),'grid',work.field.grid.shape,
              'bounds',np.round(work.limits,4),'max closure A mm',d['maxResidual_Amm'])
        print('R mΩ',np.round(d['R_mOhm'].diagonal(),5))
        print('L nH',np.round(d['L_nH'].diagonal(),5),flush=True)
        del work,d
    summary(folder,[k for k in ALL if (folder/(k+'.json')).exists()])


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('study')
    cli.add_argument('--legs',nargs='+',choices=ALL,default=ALL)
    cli.add_argument('--h',type=float,default=.10)
    cli.add_argument('--pitch',type=float,default=.125)
    cli.add_argument('--margin',type=float,default=10.)
    cli.add_argument('--height',type=float,default=1.)
    cli.add_argument('--radius',type=float,default=.60)
    cli.add_argument('--bulk-height',type=float,default=4.)
    cli.add_argument('--gates',action='store_true')
    cli.add_argument('--bypass',choices=['CG','CB'],default='CG')
    cli.add_argument('--gate-position',type=float,default=0.)
    cli.add_argument('--gate-caps',choices=['GS','GX'])
    cli.add_argument('--no-bulk',action='store_true')
    cli.add_argument('--no-extra',action='store_true')
    options=cli.parse_args()
    assert options.study.isidentifier()
    run(ROOT/options.study,options.legs,h=options.h,pitch=options.pitch,margin=options.margin,
        height=options.height,radius=options.radius,bulk_height=options.bulk_height,
        bulk=not options.no_bulk,extras=not options.no_extra,gates=options.gates,
        bypass=options.bypass,gate_position=options.gate_position,gate_caps=options.gate_caps)
