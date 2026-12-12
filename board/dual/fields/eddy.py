"""Frequency sensitivity of one commutation loop with a conducting return plane.

The DC solution is one admissible unit-current pattern. Add independent
closed currents around four adjacent metal cells on In1 GND. Those currents
preserve all port and via currents. Solve the projected RL equations for
their complex amplitudes. This omits skin effect within foil thickness,
other eddy modes, dielectric currents, capacitor impedance and radiation.
"""
import argparse
import csv
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.fft import next_fast_len, fft2, ifft2, rfft2, irfft2
from scipy.sparse.linalg import LinearOperator, gmres

from dc import FOIL, Z, RHO
from loops import choices, source


def lengths(shape):
    return tuple(next_fast_len(2*n, real=True) for n in shape)


def squared(shape, h):
    y,x=(np.minimum(np.arange(n),n-np.arange(n))*h for n in shape)
    return y[:,None]**2+x**2


def curl(a,h):
    """Flux linkage in nH per unit terminal current. Four clockwise edges."""
    x,y=a
    return h/2*((x[:-1,:-1]+x[:-1,1:])-(x[1:,:-1]+x[1:,1:])+
                (y[:-1,1:]+y[1:,1:])-(y[:-1,:-1]+y[1:,:-1]))


def mutual(field,z,r):
    """Neumann kernel shared with magnetic.py. Vertical elements are orthogonal."""
    dims=lengths(field.shape)
    q=squared(dims,field.h)
    a=0
    for (height,radius),grid in field.xy.items():
        kernel=.1/np.sqrt(q+(height-z)**2+(r*r+radius*radius)/2)
        a=a+rfft2(grid,s=dims)*rfft2(kernel)
    ny,nx=field.shape
    return curl(irfft2(a,s=dims)[:,:ny,:nx],field.h)


class Loops:
    """Every unit loop uses one square of sheet resistance per side.

    The matrices are translation invariant before restricting them to
    metal. In frequency space the edge difference has modulus 2 sin(k/2),
    the two-endpoint average has modulus cos(k/2). Project on both sides.
    """
    def __init__(self,active,h,r,sheet):
        self.active=active
        self.size=int(active.sum())
        self.dims=dims=lengths(np.array(active.shape)+1)
        y,x=(np.sin(np.pi*np.fft.fftfreq(n))**2 for n in dims)
        y=y[:,None]
        self.R=4*sheet*(x+y)
        kernel=.1/np.sqrt(squared(dims,h)+r*r)
        self.L=4*h*h*((1-x)*y+(1-y)*x)*fft2(kernel).real
        self.take=np.flatnonzero(np.pad(active,((0,dims[0]-active.shape[0]),
                                                (0,dims[1]-active.shape[1]))))
        assert self.size>0 and self.L.min()>-1e-10

    def op(self,symbol):
        def apply(vector):
            extended=np.zeros(self.dims,complex)
            extended.flat[self.take]=vector
            return ifft2(fft2(extended)*symbol).ravel()[self.take]
        return LinearOperator((self.size,self.size),matvec=apply,dtype=complex)

    def solve(self,m,f):
        # MHz x nH -> milliohm. Induced EMF is -j omega M.
        jw=2j*np.pi*f
        Zm=self.R+jw*self.L
        floor=np.abs(Zm[0,1])
        pre=self.op(1/(Zm+.05*floor))
        system=self.op(Zm)
        b=-jw*m[self.active]
        hist=[]
        x,code=gmres(system,b,rtol=1e-7,M=pre,maxiter=12,restart=40,
                     callback=hist.append,callback_type='pr_norm')
        err=np.linalg.norm(system@x-b)/np.linalg.norm(b)
        if code or err>1e-6:
            raise ArithmeticError((code,err))
        dz=jw*np.dot(m[self.active],x)
        loss=np.vdot(x,self.op(self.R)@x).real
        stored=np.vdot(x,self.op(self.L)@x).real
        assert np.isclose(loss,dz.real,rtol=1e-4,atol=1e-8)
        assert np.isclose(stored,-dz.imag/jw.imag,rtol=1e-5,atol=1e-8)
        return dz,len(hist),err,x


def analyze(data,choice,h,split,margin,window,frequencies,receivers=None,weights=None,network=None):
    inside={}
    def monitor(net,mesh):
        if net=='GND':
            # The solver numbers contact and barrel electrodes first.
            # Exclude all of them. Never cross a void or change a via current.
            a=mesh.label[1]>mesh.vb.max()
            inside[net]=a[1:,1:]&a[:-1,1:]&a[1:,:-1]&a[:-1,:-1]
    field,resist,residual,_=source(data,choice,h,split,margin,1.,.6,monitor,weights,network)
    assert max(residual)<1e-6
    baseline=sum(field.inductance())
    active=inside['GND']
    r=np.hypot(h/2.9732,FOIL[1]/3)
    m=mutual(field,Z[1],r)
    # Keep a window around the loop for whole-board forcing.
    origin=field.origin
    if window:
        from loops import pad,paths
        circuits,_=network if network is not None else paths(choice,split)
        coords=np.array([pad(data[net],key) for net,pins in circuits for key in pins])
        lo=np.maximum(np.floor((coords.min(0)-window-field.origin)/h).astype(int),0)
        hi=np.ceil((coords.max(0)+window-field.origin)/h).astype(int)
        box=np.s_[lo[1]:hi[1],lo[0]:hi[0]]
        origin=field.origin+lo*h
        active=active[box]
        m=m[box]
    if receivers:
        from coupling import mutual as transfer, pickups
        signals = {name:(transfer(field,target),
                         pickups(target,active.shape,origin,Z[1],r)[active])
                   for name,target in receivers.items()}
    modes=Loops(active,h,r,RHO/FOIL[1])
    for f in frequencies:
        dz,n,err,x=modes.solve(m,f)
        result=baseline+dz.imag/(2*np.pi*f)
        assert 0<result<=baseline
        row=dict(loop=choice[0],split=int(split),h_mm=h,margin_mm=margin,window_mm=window,
                   f_MHz=f,modes=modes.size,DC_mOhm=sum(resist),DC_nH=baseline,
                   R_mOhm=sum(resist)+dz.real,L_nH=result,iterations=n,residual=err)
        if receivers:
            for name,(dc,flux) in signals.items():
                value=dc+np.dot(flux,x)
                yield dict(row,target=name,dc_transfer_nH=dc,real_nH=value.real,
                           imag_nH=value.imag,mV_at_100_A_us=100*abs(value))
        else:
            yield row


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('geometry',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--loop',default='M1B')
    p.add_argument('--grid',default='.25,.20')
    p.add_argument('--mhz',default='.02,.2,2,10')
    p.add_argument('--margin',type=float,default=12.)
    p.add_argument('--window',type=float,default=0.)
    p.add_argument('--split',action='store_true')
    args=p.parse_args()
    doc=json.load(gzip.open(args.geometry))
    choice,=[c for c in choices() if c[0]==args.loop]
    with args.output.open('w') as f:
        writer=None
        for h in map(float,args.grid.split(',')):
            for row in analyze(doc['nets'],choice,h,args.split,args.margin,args.window,
                               list(map(float,args.mhz.split(',')))):
                row['sha256']=doc['sha256']
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=list(row))
                    writer.writeheader()
                writer.writerow(row)
                f.flush()
                print(h,row['f_MHz'],'MHz',row['iterations'],round(row['DC_nH'],3),'->',
                      round(row['L_nH'],3),'nH',round(row['R_mOhm'],3),'mOhm',flush=True)


if __name__=='__main__':
    main()
