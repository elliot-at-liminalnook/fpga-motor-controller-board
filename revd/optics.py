"""Can a phone tied to one cradle measure the motion we budgeted?

This is a camera simulation only. No access to a camera or real cards.
Coordinates on the target are in mm, image locations in pixels.
"""
from __future__ import annotations
from dataclasses import dataclass,replace
import argparse
import numpy as np
from . import assembly as A,coach as C,diagnosis as D,repair as R,study as T,installed as I

W,H=85.6,53.98
CORNERS=np.array([[-1,-1],[1,-1],[1,1],[-1,1.]])*np.array([W,H])*.5
SEED=173998091


@dataclass(frozen=True)
class View:
    # Standard deviations unless stated. A fixed, front-on stand, static stills.
    px:float=3000.        # effective focal length in pixels
    point:float=.15       # line fit uncertainty in pixels
    angle:float=1.5       # degrees, yaw and pitch
    depth:float=.14       # marker height error above reference plane, mm
    wander:float=.05      # out of plane change during a stroke
    offset:float=0.       # systematic height error, mm
    radial:float=.030     # uncertainty in residual radial coefficient
    print_sd:float=0.     # alternative scale copying error
    jam:float=0.          # second edge raised toward camera, mm
    perspective:bool=True


FREE=View(angle=11.,depth=1.4,wander=.25,offset=1.5)
DECK=View()
CASES={'unrectified':replace(FREE,perspective=False),'rectified':FREE,
       'flat':replace(FREE,depth=.14,wander=.05,offset=0.),
       'cradle':DECK,'small':replace(DECK,px=900.),
       'blur':replace(DECK,point=.30),'small_blur':replace(DECK,point=.30,px=900.),
       'copy':replace(DECK,print_sd=.01),'lens':replace(DECK,radial=.25),
       'wrong_plane':replace(DECK,jam=2.),
       'wrong_view':replace(FREE,jam=2.)}


def transform(u):
    """Inverse planar homography from measured corner intersections only."""
    # Rescale image coordinates for better conditioning.
    a=u/500.
    v=np.broadcast_to(CORNERS*.02,a.shape)
    unit=np.concatenate([a,np.ones_like(a[:,:,:1])],axis=2)
    design=np.concatenate([np.repeat(unit,2,axis=1)*mask for mask in
          (np.tile([1.,0.],4)[None,:,None],np.tile([0.,1.],4)[None,:,None])]+[
           -np.repeat(a,2,axis=1)*v.reshape(len(a),8,1)],axis=2)
    return np.linalg.solve(design,v.reshape(len(a),8,1))[:,:,0]


def rectify(t,p):
    a=p/500.
    row=np.concatenate([a,np.ones_like(a[:,:,:1])],axis=2)
    top=np.einsum('bni,bi->bn',row,t[:,:3])
    bot=1.+np.einsum('bni,bi->bn',a,t[:,6:])
    return 50.*top/bot


def project(points,z,rx,ry,d,f,k):
    """Yaw, pitch, pinhole projection, then radial distortion."""
    x,y=points[:,:,0],points[:,:,1]
    xx=x*np.cos(ry)+z*np.sin(ry)
    zz=z*np.cos(ry)-x*np.sin(ry)
    yy=y*np.cos(rx)-zz*np.sin(rx)
    den=d-(zz*np.cos(rx)+y*np.sin(rx))
    T.require(np.all(den>0),'camera plane crossed')
    u=np.stack([xx/den,yy/den],axis=-1)
    return f*u*(1.+k[:,:,None]*np.sum(u*u,axis=2,keepdims=True))


def edge(seed=284,blur=1.,noise=.035,levels=255,n=5000):
    """Localize a blurred rising edge with noisy, quantized luminance.

    A per-pixel exact integral of a Gaussian-blurred step is used for synthesis.
    The estimator has only pixel values and dark/bright neighborhoods.
    """
    from scipy.special import ndtr
    rng=np.random.default_rng(seed)
    position=rng.uniform(-.5,.5,(n,1))
    x=np.arange(-8.,9.)[None,:]
    def primitive(v):return v*ndtr(v/blur)+blur/np.sqrt(2*np.pi)*np.exp(-.5*(v/blur)**2)
    a=primitive(x-position+.5)-primitive(x-position-.5)
    a=np.round(levels*np.clip(.14+.70*a+noise*rng.normal(size=a.shape),0.,1.))/levels
    half=.5*(np.mean(a[:,:3],axis=1)+np.mean(a[:,-3:],axis=1))
    hits=(a[:,1:]>half[:,None])&(a[:,:-1]<=half[:,None])
    first=hits.argmax(axis=1)
    i=np.arange(n)
    estimate=x[0,first]+(half-a[i,first])/np.maximum(1.e-6,a[i,first+1]-a[i,first])
    err=np.abs(estimate-position[:,0])
    return dict(multiple=int((hits.sum(1)!=1).sum()),rms_px=float(np.mean(err**2)**.5),
                p95_px=float(np.percentile(err,95)))


def station(batch,lengths,view):
    """Return six separations. No ground truth is passed to transform()."""
    n=batch.size
    def z(key,shared=False):
        return batch.values(key,shared=shared,renew=not shared)[:,None]
    k=z(1010,True)*view.radial
    d=np.clip(220.+15.*z(1011,True),175.,265.)
    rx=np.deg2rad(view.angle*z(1012,True))
    ry=np.deg2rad(view.angle*z(1013,True))
    axes=np.column_stack([1.+(-.005+.125*batch.band(1014,1.))/W,
                          1.+(-.005+.055*batch.band(1015,1.))/H])
    axes+=view.print_sd*z(1016,True)
    c=project(CORNERS[None,:,:]*axes[:,None,:],0.,rx,ry,d,view.px,k)
    c+=view.point*np.stack([z(1020+i)[:,0] for i in range(8)],axis=-1).reshape(n,4,2)
    starts=np.array([-4.,-5.,-1.,-2.,-1.,-1.])[None,:]+3.*z(1030)
    y=np.broadcast_to(np.linspace(-18.,18.,6)[None,:],starts.shape)
    left=z(1031)*view.depth+view.offset
    delta=np.column_stack([z(1040+j) for j in range(6)])*view.wander
    # The first two pairs are readings of the same moving marker. The
    # remaining readings except pad travel compare distinct edges.
    delta[:,[2,4,5]]+=view.jam+view.depth*np.column_stack([z(1050+j) for j in range(3)])
    marks=[]
    for side in range(2):
        xy=np.stack([starts+side*lengths,y],axis=-1)
        measured=project(xy,left+side*delta,rx,ry,d,view.px,k)
        # One fixed setup for all six distances. Only edge readout noise
        # is independent. Card corners are inferred intersections of sides.
        measured+=view.point*np.stack([z(1060+12*side+j)[:,0] for j in range(12)],
                                     axis=-1).reshape(n,6,2)
        marks.append(measured)
    if view.perspective:
        t=transform(c)
        return rectify(t,marks[1])-rectify(t,marks[0])
    span=np.mean(c[:,[1,2],0]-c[:,[0,3],0],axis=1)
    return (marks[1][:,:,0]-marks[0][:,:,0])*W/span[:,None]


def image(b,z,m,f,s,w,view):
    o=C.witness(b,z,m,f,s,'physics')
    pressure=3*D.REFERENCE*(1.+z['jig']+z['tool_error'])
    gap=m['face_knee']
    soft=104.01444*m['firmness']
    loaded=gap+np.maximum(0.,pressure-gap*soft)/(soft+m['face_k'])
    fit=np.minimum(z['first'].min(1),z['second'].min(1))+s.register
    real=np.column_stack([m['motion']*.006,m['stop'],m['face_height'],loaded,
                  m['settle'],np.maximum(0.,-fit)+m['settle']])
    reading=.001*station(b,1000.*real,view)
    # Convert measured motion on 6 mm of nominal motor travel into
    # equivalent indicated travel for a true 6 mm excursion.
    o.update(flag=.006**2/np.maximum(.001,reading[:,0]),end=reading[:,1],
             height=reading[:,2],loaded=reading[:,3],
             alignment=reading[:,4],visible_gap=reading[:,5])
    # The stop and strand veto must precede any diagnostic travel.
    decision=C.decide(o,s,'physics')
    return decision,C.score(m,f,decision,w),1.e6*(reading-real)


def judge(*args):
    return image(*args)[:2]


def campaign():
    b=A.shop.Batch(SEED,250)
    results={}
    for name,view in CASES.items():
        trial,(z,m,f),_=R.series(b,A.WIDE,A.World(),view,assessor=judge,modules=C.MODULES)
        _,_,errs=image(b,z,m,f,A.WIDE,A.World(),view)
        q=R.table(trial,b)
        q['sd_um']=errs.std(0).tolist()
        q['abs95_um']=np.percentile(abs(errs),95,axis=0).tolist()
        q['cost_unchanged_station']=I.quote(I.Budget(),q)['installed']
        results[name]=q
    return dict(blur={str(radius):edge(blur=radius) for radius in (.7,1.,1.8,2.5)},
            results=results)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--record',action='store_true')
    stats=campaign()
    for k,q in stats['results'].items():
        print(k,*[q['final'][j] for j in ['good','miss','unsafe','false_hold','system48']],
              np.round(q['sd_um'],1))
    print(stats['blur'])
    T.check_or_save(T.EVIDENCE/'optics.json',T.pack(stats),a.parse_args().record)
