"""Solve the induced foil currents and export their reciprocal port model."""
import argparse
import time
import numpy as np

from loops import ALL,compute,read_result,dump,ROOT,table
from shield import Foils,Modes,reduce
from division import response


def snapshot(path,doc,system,modes,q,ff):
    """Reconstruct both driven and induced current at the loaded ports."""
    f=system.field
    names,z,j=response(doc,ff,50.4)
    weights=np.zeros(f.count,complex)
    for key,i in zip(names,j[0]):
        weights[doc['names'].index(key)]=i
    a=modes.current(ff)@weights
    stream=q@a
    heat=(stream.conj()@(system.r@stream)).real
    np.testing.assert_allclose(heat,np.vdot(a,a).real,rtol=1.e-6,atol=1.e-8)
    assert 0.<heat<z[0].real
    eddy=(system.g@stream).reshape(system.shape)
    # Solenoidal currents cannot contribute net transport in either direction.
    assert abs(eddy.sum(axis=(2,3))).max()<1.e-7
    base=np.array([np.einsum('i,ijkl->jkl',weights,f.planes[v]) for v in system.levels])
    density=np.linalg.norm(eddy+base,axis=1)/f.grid.pitch**2
    first=np.linalg.norm(base,axis=1)/f.grid.pitch**2
    np.savez_compressed(path/(doc['leg']+'-'+str(ff)+'MHz.npz'),PCB=doc['PCB'],
                        MHz=ff,weights=weights,pitch=f.grid.pitch,extent=f.grid.extent,
                        active=first,total=density,mW=heat,levels=system.levels)
    print(doc['leg'],ff,'MHz, first share, extra mΩ',round(abs(weights[0]),4),round(heat,4))


def study(path,leg,h,pitch,margin,steps,gates,images=False,**kw):
    tick=time.monotonic()
    foils=Foils()
    job,doc=compute(leg,h=h,pitch=pitch,margin=margin,gates=gates,observer=foils.record,**kw)
    system=foils.assemble(job.field)
    mutual=system.coupling(job.field)
    r,l=doc['R_mOhm'],doc['L_nH']
    print(leg,'basis size',system.size,'levels',len(system.levels),'max cross mΩ',foils.cross,
          'seconds',round(time.monotonic()-tick,2),flush=True)
    print('DC R mΩ and L nH',np.round(r.diagonal(),4),np.round(l.diagonal(),4),flush=True)
    rows=[]
    def report(i,modes,elapsed):
        for f in (1.,3.6,5.,10.,20.,40.,80.):
            dz,e=modes.delta(f)
            rt=r+dz.real
            lt=l+dz.imag/(2*np.pi*f)
            assert min(np.linalg.eigvalsh(rt))>0. and min(np.linalg.eigvalsh(lt))>0.
            rows.append([doc['PCB'],leg,i,len(modes.time),f,max(e),rt[0,0],lt[0,0],
                         *([lt[0,-1],lt[-1,-1]] if gates else ['',''])])
            if f in (10.,40.):
                print(i,round(elapsed,1),'s',f,'MHz worst residual',round(max(e),6),
                      'R mΩ and L nH',np.round([rt[0,0],lt[0,0]],5),flush=True)
    result=reduce(system,mutual,steps,report,return_basis=images)
    modes=result[0] if images else result
    doc['eddy']=dict(nodes=system.size,steps=max(steps),max_cross_mOhm=foils.cross,
                     time_us=modes.time,mutual=modes.mutual,history=rows)
    dump(path/(leg+'.json'),doc)
    table(path/(leg+'-steps.csv'),'PCB Leg Blocks Modes MHz RelativeResidual Real_mOhm Inductance_nH '
          'GateMutual_nH GateSelf_nH',rows)
    if images:
        for ff in [3.6,10.,22.]:
            snapshot(path,doc,system,modes,result[1],ff)
    print('Finished',leg,'in',round(time.monotonic()-tick,2),'s',flush=True)


def delta(data,f):
    """Vectorized transform. Modes normalized to 1 mΩ eddy resistance."""
    ed=data['eddy']
    w=2.*np.pi*np.atleast_1d(f)
    m=np.asarray(ed['mutual'])
    n=m.shape[1]
    gram=(m[:,:,None]*m[:,None,:]).reshape(len(m),-1)
    s=w[:,None]
    values=(s*s)/(1.+1j*s*np.array(ed['time_us']))
    return (values@gram).reshape(len(w),n,n)


def effective(data,f):
    z,=delta(data,f)
    result=dict(data,R_mOhm=data['R_mOhm']+z.real,L_nH=data['L_nH']+z.imag/(2.*np.pi*f))
    result.pop('eddy')
    result['frozen_MHz']=f
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('study')
    p.add_argument('--legs',nargs='+',choices=ALL,default=['AU','D1'])
    p.add_argument('--h',type=float,default=.16)
    p.add_argument('--pitch',type=float,default=.25)
    p.add_argument('--margin',type=float,default=10.)
    p.add_argument('--steps',nargs='+',type=int,default=[8,16,32,48,60])
    p.add_argument('--images',action='store_true')
    p.add_argument('--gate-caps',choices=['GS','GX'])
    p.add_argument('--power-only',action='store_true')
    p.add_argument('--height',type=float,default=1.)
    p.add_argument('--radius',type=float,default=.60)
    p.add_argument('--bulk-height',type=float,default=4.)
    opts=p.parse_args()
    assert opts.study.isidentifier()
    for leg in opts.legs:
        study(ROOT/opts.study,leg,opts.h,opts.pitch,opts.margin,opts.steps,
              not opts.power_only,opts.images,gate_caps=opts.gate_caps,height=opts.height,radius=opts.radius,bulk_height=opts.bulk_height)
