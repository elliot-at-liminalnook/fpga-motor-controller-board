"""Small-motion stiffness of the annular pad for piston motion and rocking."""
from functools import lru_cache
import numpy as np
from numpy.polynomial.legendre import leggauss,legval,legder
from ..held import need


@lru_cache(maxsize=256)
def stiffness(sheet,tilt=True,bond=1.,order=18):
    """Minimize the membrane plus isotropic plate energy for a unit motion.

    The deflection is f(r) or f(r) cos(theta). The latter reaches 1 at
    the near edge. Multiplication by the square of the radius converts
    the resulting spring rate into moment per radian.
    """
    a,b=sheet.inside,sheet.outside
    nu=.5
    width=b-a
    need(a>0. and width>0. and 0.<=bond<=1. and order>=1,"plate geometry")
    tension=sheet.shear*sheet.film*(1.-(1.+sheet.p)**-6)
    D=sheet.E*(sheet.film/(1.+sheet.p)**2)**3/(12.*(1.-nu**2))
    # Use Gauss integration of polynomials in the radial coordinate
    # and exact angular integrals for normal translation or rigid tilt.
    xi,w=leggauss(2*order+12)
    t=(xi+1.)*.5
    r=a+t*width
    dr=width/2.
    fix=width*bond/a if tilt else 0.
    y=1.-t
    g0=y**2*(1.+(2.+fix)*t)
    g1=(-6.*t*y+fix*y*(1.-3.*t))/width
    g2=(12.*t-6.+fix*(6.*t-4.))/width**2
    polys=np.eye(order)
    z,z1,z2=[legval(xi,legder(polys,m=k)) for k in (0,1,2)]
    m=(1.-xi**2)**2
    u=-4.*xi*(1.-xi**2)
    v=12.*xi**2-4.
    f=np.vstack((g0,m*z))
    f1=np.vstack((g1,(u*z+m*z1)/dr))
    f2=np.vstack((g2,(v*z+2.*u*z1+m*z2)/dr**2))
    # Principal curvatures along polar axes and their twist. Plane
    # stress uses only the two in-plane Poisson cross terms.
    q=(f1-int(tilt)*f/r)/r
    weight=w*r*dr*np.pi*(1. if tilt else 2.)
    modes=[np.sqrt(tension*weight)*f1,np.sqrt(D*weight)*(f2+nu*q),
           np.sqrt(D*weight*(1.-nu*nu))*q]
    if tilt:
        modes.extend([np.sqrt(tension*weight)*f/r,np.sqrt(2.*(1.-nu)*D*weight)*q])
    A=np.hstack(modes).T
    ans,_,rank,_=np.linalg.lstsq(A[:,1:],-A[:,0],rcond=None)
    need(rank==order,"independent radial functions")
    rest=A[:,0]+A[:,1:]@ans
    return float(rest@rest)


def ratio(sheet):
    return 2.*stiffness(sheet)/sheet.clamped()
