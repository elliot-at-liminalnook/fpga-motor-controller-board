"""Check the sideways stroke implied by the normal deflection fit.

For a conservative section the two deflections are derivatives of the
same complementary energy. Use pure shear to set the missing term and
predict how one load affects displacement along the other axis.
"""
import argparse
from functools import lru_cache

import numpy as np
from ..baseline import save,tab
from ..held import need
from . import EVIDENCE
from .reduce_beam import train,verify,validation_series,regression
from .reference import rounded


def reference(m,f,x,q,arm=7.):
    result=m.apply(np.column_stack((q,f)),x,arm)
    tx,ty,a=result.ref.T
    c=-2.*np.sin(.5*a)**2
    s=np.sin(a)
    d=(ty+x*s+arm*c)*1.e-3
    z=(tx+x*c-arm*s)*1.e-3
    return d,z,result.strain_energy*.001


def columns(q,x):
    return np.column_stack((q,q*x,q*x*x,q*q,x*q*q,q**3))


@lru_cache(maxsize=3)
def along(number):
    m,_,_,_,_=train(number)
    x,q=np.meshgrid([-3.,-1.,0.,1.,3.],[-8.,-5.,-2.,2.,5.,8.])
    x=x.ravel()
    q=q.ravel()
    _,z,_=reference(m,q*0.,x,q)
    return regression(columns(q,x),z)


def terms(number,x,q):
    _,_,k,b,d=train(number)
    side=along(number)
    C=(1.+x*(b[0]+x*b[1])+q*(b[2]+x*(b[3]+x*b[4])+q*b[5]))/k
    G=(b[2]+x*(b[3]+x*b[4])+2.*q*b[5])/k
    h=q*((d[0]+x*d[1])+q*(d[2]+x*d[3]))
    j=(d[0]+x*d[1])+2.*q*(d[2]+x*d[3])
    K=side[0]+x*(side[1]+x*side[2])
    l=side[3]+x*side[4]
    z0=q*(K+q*(l+q*side[5]))
    H=q*q*(.5*K+q*(l/3.+q*side[5]/4.))
    return C,G,h,j,z0,H


def both(number,f,x,q):
    C,G,h,j,z0,H=terms(number,x,q)
    normal=C*f+h
    z=.5*G*f*f+j*f+z0
    energy=.5*C*f*f+q*z-H
    return normal,z,energy


def shear(number,d,x,q):
    C,G,h,j,z0,_=terms(number,x,q)
    f=(d-h)/C
    return z0+f*(.5*G*f+j)


def check(number):
    f,x,q=validation_series().known()
    d,z,u=both(number,f,x,q)
    m,_,_,_,_=train(number)
    fine,_=verify(number)
    same=reference(m,f,x,q)
    other=reference(fine,f,x,q)
    positive=[]
    # Differential compliance matrix must remain positive definite.
    # After constraining normal motion, the Schur complement is the
    # lateral displacement derivative with fixed normal depth.
    for x0 in np.arange(-3.,3.1,.25):
        a,b=np.meshgrid(np.arange(-1.,12.1,.25),np.arange(-8.,8.1,.25))
        depth=both(number,a,x0,b)[0]
        dz=shear(number,depth,x0,b+.0001)-shear(number,depth,x0,b-.0001)
        positive.append(np.min(dz/.0002))
    need(min(positive)>0. and min(u)>0.,"negative energy or stiffness")
    row=dict(size=number,points=len(f),compliance_nm_N=1.e9*min(positive),
        travel_um=1.e6*max(abs(d)),shear_um=1.e6*max(abs(z)),stored_uJ=1.e6*max(abs(u)))
    for name,ref in (("same",same),("finer",other)):
        row[name+"_normal_nm"]=max(abs(d-ref[0]))*1.e9
        row[name+"_shear_nm"]=max(abs(z-ref[1]))*1.e9
        row[name+"_energy_nJ"]=max(abs(u-ref[2]))*1.e9
    return rounded(row,8)


def main(record):
    rows=[check(i) for i in range(3)]
    print(tab(rows))
    save(EVIDENCE/"reciprocal.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
