"""Energy-conserving thermal solution with a separate shared cooling body.

Solve each board-to-plate coupling exactly via a scalar Schur complement.
The external plate temperature is uniform in this screen, never prescribed.
"""
import time
import argparse
import gc
import resource
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import LinearOperator, cg, splu
from plate import OUT, AIR, H, PAD, MASS, surface, heat, Cache, digest
from heat_load import Grid, fraction, contacts, store
from metal import LEGS, LAYERS
from loads import ref

POINTS={**{k+'.Q'+side:ref(k+'.Q'+side,9) for k in LEGS for side in 'HL'},
        **{k+'.TEMP':ref(k+'.TEMP') for k in LEGS},
        **{k+'.SH':ref(k+'.SH') for k in LEGS},
        'DRV.REG':ref('DRV.REG'),'SOM.J2':ref('SOM.J2')}


def multilevel(A,shape):
    """Symmetric 2×2 lateral aggregation. Leave the six planes separate."""
    layers,ny,nx=shape
    if A.shape[0] <= 14000:
        return splu(A.tocsc(),permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.).solve
    # Piecewise constant interpolation and its transpose keep the coarse
    # system symmetric. The true fine equations determine acceptance.
    ids=np.arange(A.shape[0],dtype=np.int32)
    sy,sx=(ny+1)//2,(nx+1)//2
    parent=ids//(ny*nx)*(sy*sx)+(ids//nx%ny//2)*sx+ids%nx//2
    inject=sparse.csr_matrix((np.ones(len(ids)),parent,np.arange(len(ids)+1,dtype=np.int32)),
                             shape=(len(ids),layers*sy*sx))
    restrict=inject.T.tocsr()
    coarse=multilevel((restrict@A@inject).tocsr(),(layers,sy,sx))
    scale=.72/A.diagonal()

    def apply(rhs):
        x=scale*rhs
        x+=scale*(rhs-A@x)
        x+=inject@coarse(restrict@(rhs-A@x))
        for _ in range(2):
            x+=scale*(rhs-A@x)
        return x
    return apply


def solver(A,shape):
    if A.shape[0]<50000:
        return splu(A,permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.,options={'SymmetricMode':True}).solve
    A=A.tocsr()
    M=LinearOperator(A.shape,matvec=multilevel(A,shape),dtype=float)

    def solve(b):
        x,info=cg(A,b,M=M,rtol=1.e-11,atol=1.e-13,maxiter=500)
        if info or np.max(abs(A@x-b))>5.e-10:
            raise ArithmeticError(f'Plate PCG did not converge ({info})')
        return x
    return solve


class Plate:
    def __init__(self,gx,gy,gz,cap,mask,cell_m,*,air=H,pad=PAD,mass=MASS):
        self.shape=cap.shape
        layers,ny,nx=cap.shape
        assert gx.shape==(layers,ny,nx-1) and gy.shape==(layers,ny-1,nx)
        assert gz.shape==(layers-1,ny,nx) and mask.shape==(ny,nx)
        assert cell_m>0 and air>=0 and pad>=0 and mass>=0
        self.mass=mass
        self.c=cap.ravel()
        self.g=np.zeros_like(cap)
        self.g[-1]=mask*(cell_m**2*pad)
        self.g=self.g.ravel()
        self.air=np.zeros_like(cap)
        self.air[0]+=cell_m**2*air
        self.air[-1]+=(~mask)*cell_m**2*air
        self.air=self.air.ravel()
        assert np.all(self.c>0)
        diag=self.g+self.air
        bands={}
        for axis,delta,bonds in [(2,1,gx),(1,nx,gy),(0,ny*nx,gz)]:
            if not bonds.size:
                continue
            assert np.all(bonds>=0)
            view=np.zeros_like(cap)
            sl=[slice(None)]*3
            sl[axis]=slice(0,-1)
            view[tuple(sl)]=bonds
            part=view.ravel()[:-delta]
            bands[delta]=-part
            bands[-delta]=bands[delta]
            diag[:-delta]+=part
            diag[delta:]+=part
        bands[0]=diag
        self.A=sparse.diags(list(bands.values()),list(bands),format='csc')
        assert np.max(abs(self.A@np.ones_like(self.g)-self.air-self.g))<2.e-13

    def factor(self,coeff=0.):
        assert coeff>=0.
        A=self.A if not coeff else (self.A+sparse.diags(coeff*self.c,format='csc'))
        before=time.monotonic()
        invert=solver(A,self.shape)
        z=invert(self.g)
        base=self.g.sum()+self.mass*coeff-self.g@z
        print('Factor',self.shape,round(coeff,5),round(time.monotonic()-before,3),'s',
              round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024),'MiB',flush=True)
        last_rhs=last_answer=None
        def solve(q,cooling,history=None):
            nonlocal last_rhs,last_answer
            assert cooling>0 and np.all(np.isfinite(q)) and q.shape==self.shape
            rhs=q.ravel()
            plate_rhs=0.
            if history is not None:
                last,sp=history
                rhs=rhs+self.c*last.ravel()
                plate_rhs+=self.mass*sp
            if last_rhs is not None and np.array_equal(rhs,last_rhs):
                x=last_answer.copy()
            else:
                x=invert(rhs)
                if history is None:
                    last_rhs,last_answer=rhs.copy(),x.copy()
            body=(plate_rhs+self.g@x)/(base+1/cooling)
            x+=z*body
            assert np.all(np.isfinite(x))
            err=np.max(abs(A@x-rhs-self.g*body))
            assert err<1.e-9,err
            leakage=(self.air@x+body/cooling)
            storage=((coeff*x)@self.c+body*self.mass*coeff-(rhs-q.ravel()).sum()-plate_rhs)
            assert abs(q.sum()-leakage-storage)<2.e-7*max(1.,abs(q.sum()))
            return x.reshape(q.shape),body
        return solve

    def stationary(self,q,paths):
        solve=self.factor()
        for name,rth in paths.items():
            yield name,solve(q,rth)

    def transient(self,q,paths,schedule):
        # First step of each segment is implicit Euler. Subsequent equal
        # steps use the second-order backward differentiation formula.
        start=(np.zeros_like(q),0.)
        now={name:start for name in paths}
        old=now.copy()
        elapsed=0.
        for dt,count in schedule:
            assert dt>0 and int(count)==count>=2
            for i in range(count):
                coeff=(1 if i==0 else 1.5)/dt
                if i<=1:
                    if i:
                        del solve
                    solve=self.factor(coeff)
                for name,rth in paths.items():
                    hist=tuple(z/dt if i==0 else (2*z-.5*w)/dt
                               for z,w in zip(now[name],old[name]))
                    updated=solve(q,rth,history=hist)
                    old[name],now[name]=now[name],updated
                elapsed+=dt
            del solve
            yield elapsed,now.copy()


def observe(cells,body,weights,h):
    i,y,x=np.unravel_index(cells.argmax(),cells.shape)
    result=dict(max_C=cells[i,y,x]+AIR,hot_layer=LAYERS[i],xy_mm=[(x+.5)*h,(y+.5)*h],
                body_C=body+AIR, probes_C={})
    for name,(region,w) in weights.items():
        result['probes_C'][name]=AIR+np.sum(cells[0][region]*w)
    result['banks_C']=[float(cells[:,:round(80/h)].max()+AIR),
                       float(cells[:,-round(80/h):].max()+AIR)]
    return result


def probes(h):
    pads=contacts(Cache())
    return {k:fraction(Grid(pitch=h),pads[name.rsplit('.',1)[0]]) for k,name in POINTS.items()}


def model(p):
    h=float(p['h'])
    return Plate(*(p[key] for key in ('gx','gy','gz','cap')),surface(h),h*.001)


def run(folder,h,amp,paths,steps=None,*,tag='main'):
    with np.load(folder/f'primary_{h:g}.npz') as data:
        assert str(data['pcb'])==digest()
        net=model(data)
    q=heat(folder,amp,h)
    weights=probes(h)
    stem=f'{tag}_{amp}_{h:g}'
    doc=dict(board=digest(),pitch_mm=h,phase_A=amp,total_W=q.sum(),paths_K_W=paths,
             steady={},transient={})
    for key,temps in net.stationary(q,paths):
        result=observe(*temps,weights,h)
        result['air_W']=net.air@temps[0].ravel()
        result['body_W']=temps[1]/paths[key]
        doc['steady'][key]=result
        print('steady',key,round(result['max_C'],3),result['hot_layer'],result['xy_mm'],
              round(result['body_C'],3),flush=True)
        np.savez_compressed(folder/f'{stem}_{key}.npz',celsius=temps[0]+AIR)
    if steps:
        for t,temps in net.transient(q,paths,steps):
            doc['transient'][round(t,6)]={key:observe(*v,weights,h) for key,v in temps.items()}
            print('time',t,{key:round(v[0].max()+AIR,4) for key,v in temps.items()},flush=True)
    store(folder/f'{stem}.json',doc)
    return doc


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--h',nargs='+',type=float,default=[2.,1.])
    p.add_argument('--amp',type=int,choices=(30,60),default=30)
    p.add_argument('--transient',action='store_true')
    p.add_argument('--out',type=type(OUT),default=OUT)
    args=p.parse_args()
    for h in args.h:
        run(args.out,h,args.amp,dict(frame=2.,sink=1.),
            [(0.05,20),(.5,18),(2.5,20)] if args.transient else None)
        gc.collect()
