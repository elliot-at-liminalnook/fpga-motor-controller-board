"""Frequency response of the local LINK-to-GND reservoirs at a unit AC drive.

The transistor-port current is impressed. The external harness, gate loops
and two drain-source RC branches are open here. Test them in the transient.
"""
from itertools import product
import math
import numpy as np

from loops import ROOT,ALL,LEGS,read_result,table,Cache
from link_caps import components


def split(f,r,l,cap,offset=None):
    """f in MHz, R in mΩ, L in nH, C in nF. Each mode returns 1 A."""
    f=np.atleast_1d(f).astype(float)
    n=len(cap)
    assert min(f)>0 and min(cap)>0 and r.shape==l.shape==(n,n)
    w=2j*np.pi*f[:,None,None]
    z=r+w*l+np.diag(1.e6/cap)/w
    if offset is not None:
        assert offset.shape==z.shape and np.all(np.isfinite(offset))
        z+=offset
    x=np.linalg.solve(z,np.ones((len(f),n,1)))[:,:,0]
    terminal=1./x.sum(axis=1)
    amps=x*terminal[:,None]
    assert np.max(abs(amps.sum(axis=1)-1.))<1.e-10
    assert np.max(abs((z@amps[:,:,None])[:,:,0]-terminal[:,None]))<1.e-7
    # Complex power from the source must equal series dissipation
    # plus net reactive storage. Dielectric and ESR signs differ.
    loss=np.sum((amps.conj()@r)*amps,axis=1).real
    induct=np.sum((amps.conj()@l)*amps,axis=1).real
    potential=np.sum(abs(amps)**2*(1.e6/cap)[None,:],axis=1)
    if offset is not None:
        extra=np.einsum('ni,nij,nj->n',amps.conj(),offset,amps)
        assert min(extra.real)>=-1.e-9
        loss+=extra.real
        induct+=extra.imag/(2*np.pi*f)
    np.testing.assert_allclose(loss,terminal.real,atol=2.e-8,rtol=1.e-9)
    np.testing.assert_allclose(induct*2*np.pi*f-potential/(2*np.pi*f),terminal.imag,atol=3.e-8,rtol=1.e-9)
    assert min(loss)>0.
    return terminal,amps


def response(data,f,v,*,omit=(),mutual=True,induced=True,offset=None,**kw):
    leg=data['leg']
    names=[n for n in data['names'] if n in ('DC0','DC1','DC2','DC3','DAMP','BK','BK2','CHF','CBUS','CL') and n not in omit]
    ids=[data['names'].index(n) for n in names]
    take=np.ix_(ids,ids)
    c,series=components(leg,names,v,**kw)
    r=data['R_mOhm'][take]+np.diag(series)
    l=data['L_nH'][take]
    if offset is None and induced and 'eddy' in data:
        from induction import delta
        offset=delta(data,f)
    if offset is not None:
        assert induced
        offset=offset[:,ids][:,:,ids]
        if not mutual:
            offset=offset*np.eye(len(ids))[None,:,:]
    if not mutual:
        l=np.diag(l.diagonal())
        r=np.diag(r.diagonal())
    z,j=split(f,r,l,c,offset)
    return names,z,j


def point(d,f=10.,v=50.4,**kw):
    names,z,j=response(d,f,v,**kw)
    return np.array([z[0].real,z[0].imag/(2*np.pi*f),*abs(j[0])])


def scenarios(leg):
    yield 'nameplate',50.4,dict(nominal=True)
    yield 'bias',50.4,{}
    yield 'omit_mutual',50.4,dict(mutual=False)
    if leg in LEGS:
        for label,ohms in [('r100',.10),('r680',.68),('r2',2.)]:
            yield label,50.4,dict(damping_ohm=ohms)
        yield 'no_series_RC',50.4,dict(omit=['DAMP'])
        yield 'front_open',50.4,dict(omit=['DC0'])
        yield 'back_open',50.4,dict(omit=['DC3'])
    for i,vals in enumerate(product((24.,50.4,60.3),(.65,1.0,1.2),(.5,2.),(.8,1.2),(10.,44.))):
        v,c,r,b,e=vals
        yield f'sweep{i}',v,dict(factor=c,esr=r,bulk=b,bulk_R=e)


def signatures(d):
    t=[]
    for key in ('DC0','CBUS','DAMP','SNH','SNL','ONH','OFFH','CLH','ONL','OFFL','CLL','GXH','GXL','ON','OFF'):
        if key in d['names']:
            t.append((key,d['names'].index(key)))
    return t


def sensitivity(sha):
    rows=[]
    details=[]
    for leg in ALL:
        base=read_result(ROOT/'nominal',leg,sha)
        for key in ['coarse','nominal','fine','finest','compact','wide','distant','tight','tall',
                    'g_trial','g_nominal','g_fine','g_shift','g_tight','g_tall']:
            path=ROOT/key
            if not (path/(leg+'.json')).is_file():
                continue
            d=read_result(path,leg,sha)
            r=d['R_mOhm']
            l=d['L_nH']
            baseline=len(base['names'])
            w=point(d)
            assert base['names']==d['names'][:baseline]
            deltaL=np.max(abs(l[:baseline,:baseline]-base['L_nH']))
            deltaR=np.max(abs(r[:baseline,:baseline]-base['R_mOhm']))
            rows.append([sha,leg,key,d['h_mm'],d['pitch_mm'],d['margin_mm'],d['package_height_mm'],
                         d['wire_radius_mm'],r[0,0],l[0,0],deltaR,deltaL,*w[:3]])
            for name,k in signatures(d):
                other='SNL' if name.endswith('L') else 'SNH'
                axis=d['names'].index(other) if other in d['names'] else 0
                details.append([sha,leg,key,name,r[k,k],l[k,k],r[0,k],l[0,k],l[axis,k] if axis else ''])
            if leg in ('AU','D1'):
                print(leg,key,'nH first/AC, A/A first, max abs ΔL nH',np.round([l[0,0],*w[1:3],deltaL],5))
    table(ROOT/'geometry.csv','PCB Leg Model Mesh_mm Pitch_mm Margin_mm Height_mm Radius_mm First_mOhm First_nH '
          'Change_mOhm Change_nH Real10MHz_mOhm Imag10MHz_nH First10MHz_AperA',rows)
    table(ROOT/'coupling.csv','PCB Leg Model Path Own_mOhm Own_nH First_mOhm First_nH Snubber_nH',details)


def scan(sha):
    grid=np.unique(np.r_[np.geomspace(.25,40.,1201),1.,2.,5.,10.,20.,25.])
    rows,curve=[],[]
    for leg in ALL:
        d=read_result(ROOT/'fine',leg,sha)
        diag=[]
        for label,v,settings in scenarios(leg):
            names,z,j=response(d,grid,v,**settings)
            if label in ('bias','nameplate','omit_mutual'):
                for ff,u,amps in zip(grid,z,j):
                    q=dict(zip(names,amps))
                    curve.append([sha,leg,label,ff,u.real,u.imag,u.imag/(2*np.pi*ff),*
                                  [abs(q[n]) if n in q else '' for n in
                                   ('DC0','DC1','DC2','DC3','BK','BK2','DAMP','CBUS','CHF','CL')]])
            i=np.searchsorted(grid,10.)
            mask=np.flatnonzero(grid>=2.)
            peak,col=np.unravel_index(abs(j[mask]).argmax(),j[mask].shape)
            k=mask[peak]
            k0,col0=np.unravel_index(abs(j).argmax(),j.shape)
            row=[sha,leg,label,v,settings.get('factor',1.),settings.get('esr',1.),settings.get('bulk',1.),
                 settings.get('bulk_R',22.),z[i].real,z[i].imag/(20*np.pi),abs(j[i,0]),names[0],
                 grid[k],names[col],abs(j[k,col]),grid[k0],names[col0],abs(j[k0,col0])]
            rows.append(row)
            if label.startswith('sweep'):
                diag.append([row[10],row[14],row[17]])
            elif leg in ('AU','D1'):
                print(leg,label,'10 MHz mΩ, nH, A/A',np.round(row[8:11],4),
                      '2–40 MHz peak',names[col],round(grid[k],4),round(row[14],4))
        print(leg,'first share 10 MHz and any peak 2–40 / 0.25–40 MHz',
              np.round([np.min(diag,axis=0),np.max(diag,axis=0)],4))
    table(ROOT/'division.csv','PCB Leg Option Bus_V CeramicFactor ESRFactor BulkFactor Bulk_mOhm Real10MHz_mOhm '
          'Imag10MHz_nH First10MHz_AperA First Peak2MHz_MHz Part2MHz Peak2MHz_AperA Peak_MHz Part Peak_AperA',rows)
    table(ROOT/'frequency.csv','PCB Leg Option MHz Real_mOhm Imag_mOhm Equivalent_nH DC0 DC1 DC2 DC3 BK BK2 DAMP CBUS CHF CL',curve)


if __name__=='__main__':
    sha=Cache().header['sha256']
    sensitivity(sha)
    scan(sha)
