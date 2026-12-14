"""Solve the matched 10 MHz A-U reaction field with PyPEEC Green integrals.

Current basis and open contacts from peec_grid. On each foil project the
reaction field onto the space of divergence-free face currents. Unlike an
unconstrained 3D voxel mesh, this keeps the via currents fixed within each
of the seven branch shapes, like the primary calculation. Package and via
heights need not be integer multiples of the foil thickness.
"""
import json
import math
from pathlib import Path
import time
import argparse
import numpy as np
from scipy import constants,fft,sparse
from scipy.sparse.linalg import LinearOperator,gmres
from pypeec.lib_matrix import green_function
from pypeec.lib_solver import system_tensor,system_matrix
from peec_grid import CAP_NF,ESR,PORTS,N,RHO,T,Grid,laplace

# Input units are mm and output is nH for a unit loop current.
MU=constants.mu_0*1.e6


def voxel(h,x,y,z,cutoff):
    """PyPEEC's volume-averaged Green function, per A mm of face current."""
    dims=np.array([h,h,T])
    idx=np.column_stack([x.ravel(),y.ravel(),np.full(x.size,z/T)])
    near=(x*x+y*y+(z/h)**2<=cutoff**2).ravel()
    g=np.empty(len(idx))
    g[near]=green_function.get_green_ana(dims,idx[near],'6D')
    g[~near]=green_function.get_green_num(dims,idx[~near],'6D')
    return (MU/np.prod(dims)**2)*g.reshape(x.shape)


def basis_control():
    # Uniform current cube of side 1 mm. The mean inverse separation
    # for two independent uniform points is 1.882312645 per mm.
    dcube=np.full(3,.001)
    cube=constants.mu_0*system_tensor.get_green_self(dcube)*1.e9/.001**4
    expect=MU/(4*np.pi)*1.882312645
    if abs(cube/expect-1.)>1.e-7:
        raise ValueError('Unit error in cube self term')
    # Compare the official dense operator on the x faces of two adjacent
    # layers with a direct sum of our extracted coefficients.
    h=.250
    size=(5,2,2)
    d=np.array([h,h,T])*1.e-3
    g=system_tensor.get_green_tensor(size,d,100.)
    idx=np.r_[0:4,10:14]
    _,op=system_matrix.get_inductance_matrix(size,d,idx,system_tensor.get_green_self(d),g,
                                      dict(method='dense',split=False,fft_options={}))
    loop=np.array([1.]*4+[-1.]*4,dtype=complex)
    val=float((loop@op(loop)).real*1.e9)
    x=np.abs(np.subtract.outer(np.arange(4),np.arange(4)))
    y=np.zeros_like(x)
    direct=2*h**2*(voxel(h,x,y,0.,8.)-voxel(h,x,y,T,8.)).sum()
    if val<=0 or abs(val/direct-1.)>1.e-7:
        raise ValueError(f'Parallel faces {val} nH vs direct {direct} nH')
    # Far-field approximation and sign of the mutual term.
    f=np.array([9.,12.,18.,25.])
    a=voxel(h,f,np.zeros_like(f),0.,32)
    b=voxel(h,f,np.zeros_like(f),0.,0.)
    if max(abs(a/b-1.))>.002:
        raise ValueError('Far-field threshold')
    bad=loop.copy()
    bad[4:]=1.
    wrong=float((bad@op(bad)).real*1.e9)
    if wrong<val*2.:
        raise ValueError('Return polarity control')
    return dict(cube_nH=float(cube),hand_nH=expect,differential_nH=val,
                direct_nH=float(direct),aiding_nH=wrong,far_error=float(max(abs(a/b-1.))))


def z_matrix(posts,order):
    """Gauss quadrature on two vertical axes with the chosen effective radii."""
    data=np.array(posts)
    x,w=np.polynomial.legendre.leggauss(order)
    mid=(data[:,3]+data[:,2])/2
    half=(data[:,3]-data[:,2])/2
    z=mid[:,None]+half[:,None]*x
    dist=np.subtract.outer(data[:,0],data[:,0])**2+np.subtract.outer(data[:,1],data[:,1])**2
    dist+=.5*np.add.outer(data[:,4]**2,data[:,4]**2)
    # Integrate the second segment exactly to avoid a four-dimensional array.
    s=np.sqrt(dist)
    k=np.zeros_like(s)
    for j in range(order):
        start=data[None,:,2]-z[:,j,None]
        stop=data[None,:,3]-z[:,j,None]
        k+=w[j]*(np.arcsinh(stop/s)-np.arcsinh(start/s))
    k*=half[:,None]*MU/(4*np.pi)
    raw=data[:,5:].T@k@data[:,5:]
    return (raw+raw.T)*.5


class Sheets:
    def __init__(self,grid,cutoff=10.):
        ny,nx=grid.shape
        self.terms=len(grid.z)
        self.shape=(ny,nx)
        self.size=(fft.next_fast_len(ny*2,real=True),fft.next_fast_len(nx*2,real=True))
        dy,dx=self.size
        ay,ax=np.arange(dy),np.arange(dx)
        y,x=np.meshgrid(np.minimum(ay,dy-ay),np.minimum(ax,dx-ax),indexing='ij')
        # For rows within the same foil the upstream tensor includes the
        # analytical self and mutual terms. Nonuniform layer separations
        # are evaluated at their actual offsets.
        distinct={}
        matrix=np.zeros((self.terms,self.terms,dy,dx//2+1))
        for i in range(self.terms):
            for j in range(i+1):
                z=math.hypot(grid.z[i]-grid.z[j],grid.r[i]/math.sqrt(2.),grid.r[j]/math.sqrt(2.))
                key=round(z,12)
                if key not in distinct:
                    g=voxel(grid.h,x,y,z,cutoff)
                    if not np.all(np.isfinite(g)) or not np.all(g>0):
                        raise ValueError('Nonphysical kernel')
                    distinct[key]=fft.rfft2(g).real
                matrix[i,j]=matrix[j,i]=distinct[key]
        self.kernel=matrix

    def apply(self,v):
        """Separated x and y directions on their staggered grids."""
        u=np.asarray(v)
        if np.iscomplexobj(u):
            # The real kernel is linear. Process the two quadratures in
            # sequence to keep transient FFT storage below the workstation cap.
            return self.apply(u.real)+1j*self.apply(u.imag)
        x=u
        z=x.shape[1]
        y=fft.rfft2(x,s=self.size)
        t=np.einsum('ijkm,ljkm->likm',self.kernel[:z,:z],y,optimize=False)
        a=fft.irfft2(t,s=self.size)[...,:self.shape[0],:self.shape[1]]
        return a


class Circulation:
    def __init__(self,grid):
        # Make a separate KCL constraint at every loose voxel on each
        # conducting sheet. Distinct nets have disjoint occupied centers.
        u,v,idx=map(np.concatenate,zip(*grid.loops))
        if len(idx)!=len(np.unique(idx)):
            raise ValueError('Overlapping faces')
        nodes,a=np.unique(np.r_[u,v],return_inverse=True)
        ids=np.arange(len(idx))
        self.b=sparse.csr_matrix((np.repeat([1.,-1.],len(idx)),(a,np.tile(ids,2))),
                                  shape=(len(nodes),len(idx)))
        self.factor,ncomp,_=laplace(len(nodes),*np.split(a,2),np.ones(len(ids)))
        self.modes=len(idx)-len(nodes)+ncomp
        self.idx=idx
        self.shape=(2,6,*grid.shape)
        self.where=np.ravel_multi_index(np.unravel_index(idx,grid.field.shape[1:]),self.shape)
        self.h=grid.h

    def project(self,t):
        return t-self.b.T@self.factor(self.b@t)

    def energy(self,lens,y):
        field=np.zeros(self.shape,dtype=y.dtype)
        field.ravel()[self.where]=y*self.h
        return lens.apply(field).ravel()[self.where]*self.h


def response(res,induct,cross,current,field,f=10.,tol=2.e-5):
    """Impress one amp. Solve all seven loaded returns and the induced currents."""
    w=2*np.pi*f
    z=res+1j*w*induct+np.diag(ESR-1j*1.e6/(w*CAP_NF))
    inv=np.linalg.inv(z)
    y=inv.sum(axis=1)
    term=1./y.sum()
    x0=y*term
    # X = X0 - D C^T Ieddy. D removes the response along the impressed current.
    d=1j*w*(inv-np.outer(x0,y))

    def metrics(v,amps,extra=0.):
        if abs(amps.sum()-1.)>1.e-7:
            raise ValueError('Unclosed capacitor currents')
        power=amps.conj()@(res+np.diag(ESR))@amps
        loss=float(power.real+extra)
        if abs(v.real-loss)>max(.003,loss*.0005):
            raise ValueError(f'Loss imbalance {loss} vs {v.real} mΩ')
        return dict(mohm=float(v.real),nH=float(v.imag/w),power_mohm=loss,
                    share=dict(zip(PORTS,map(float,abs(amps)))))

    fixed=metrics(term,x0)
    c=current.project(cross)
    rhs=-c@x0
    s=-1j*RHO/(T*w)

    def op(a):
        return s*a+current.project(current.energy(field,a))-c@(d@(c.T@a))
    hist=[]
    a,code=gmres(LinearOperator((len(rhs),len(rhs)),matvec=op,dtype=np.complex128),
           rhs,rtol=tol,atol=0.,restart=23,maxiter=22,callback=hist.append,callback_type='pr_norm')
    a=current.project(a)
    residual=np.linalg.norm(op(a)-rhs)/np.linalg.norm(rhs)
    if code or residual>tol*1.01:
        raise ValueError(f'GMRES {code}, residual {residual}, cycles {len(hist)}')
    induced=c.T@a
    share=x0-d@induced
    volts=z@share+1j*w*induced
    if np.ptp(abs(volts))>1.e-7 or np.max(abs(current.b@a))>1.e-8:
        raise ValueError('Branch voltages or KCL do not agree')
    delta=RHO/T*np.vdot(a,a).real
    reaction=metrics(volts.mean(),share,delta)
    return fixed,reaction,dict(iterations=len(hist),relative=float(residual),circulation=current.modes,
                         eddy_mohm=float(delta),max_div_A=float(np.max(abs(current.b@a))))


def study(source,spec,h,offset=(0.,0.),cutoff=10.,tol=2.e-5):
    t=time.monotonic()
    grid=Grid(source,spec,h,offset)
    print('Graph',h,offset,grid.shape,'DC0 mΩ',grid.res[0,0],round(time.monotonic()-t,1),flush=True)
    field=Sheets(grid,cutoff)
    current=Circulation(grid)
    print('Free currents',current.modes,'time',round(time.monotonic()-t,1),flush=True)
    vz=z_matrix(grid.posts,16)
    err=float(np.abs(vz-z_matrix(grid.posts,8)).max())
    v=grid.field.reshape(N,-1)
    horiz=np.empty((N,N))
    coupling=np.empty((len(current.idx),N))
    for j in range(N):
        result=field.apply(grid.field[j]).ravel()
        horiz[:,j]=v@result
        coupling[:,j]=result[current.idx]*h
    np.testing.assert_allclose(horiz,horiz.T,atol=1.e-9)
    assert np.linalg.eigvalsh(horiz+vz).min()>0. and err<.005
    print('Fixed DC0 nH',float((horiz+vz)[0,0]),round(time.monotonic()-t,1),flush=True)
    # Only the six physical foils carry the free reaction currents.
    # The fitted 7-port matrices retain all post and package interactions.
    del result,v,grid.field
    field.kernel=field.kernel[:6,:6].copy()
    a,b,stats=response(grid.res,horiz+vz,coupling,current,field,tol=tol)
    print('Solved',a['nH'],b['nH'],b['mohm'],stats,round(time.monotonic()-t,1),flush=True)
    return dict(h=h,shift=offset,cutoff=cutoff,tol=tol,closure_Amm=grid.closure,info=grid.info,
                notes=grid.fallback,r_mohm=grid.res.tolist(),horiz_nH=horiz.tolist(),
                vertical_nH=vz.tolist(),vertical_error_nH=err,fixed=a,induced=b,solver=stats)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('spec',type=Path)
    parser.add_argument('--mesh',type=float,nargs='+',default=[.25])
    parser.add_argument('--offset',type=float,nargs=2,default=[0.,0.])
    parser.add_argument('--cutoff',type=float,default=10.)
    parser.add_argument('--tol',type=float,default=2.e-5)
    opt=parser.parse_args()
    import resource
    limit=5500*1024**2
    resource.setrlimit(resource.RLIMIT_AS,(limit,limit))
    check=basis_control()
    print('Checks',check,flush=True)
    Path('controls.json').write_text(json.dumps(check,allow_nan=False)+'\n')
    doc=json.loads(opt.spec.read_text())
    for h in opt.mesh:
        r=study('/input/metal.zip',doc,h,opt.offset,opt.cutoff,opt.tol)
        r.update(pcb=doc['pcb'],frequency_MHz=10.,capacitors_nF=CAP_NF.tolist(),
                 losses_mohm=ESR.tolist(),height=doc['height'],radius=doc['radius'],
                 bulk_height=doc['bulk_height'],window=doc['window'],
                 peak_RSS_MiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024.)
        Path(f'peec-{h:g}.json').write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
