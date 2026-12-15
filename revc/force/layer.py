"""Axisymmetric frictionless indentation of a thin elastic layer.

Independent radial collocation. Uses the transformed Green functions in
F. Forsbach, Machines 11:474 (2023), equations 27, 29 and 31. The original
published 2D FFT solutions only enter the final comparison, never the
pressure solve. See docs/rev-c/force/SOURCES.md for attribution.
"""
from functools import lru_cache

import numpy as np
from scipy.special import j0,j1,ellipk,ellipe,roots_legendre

from ..held import need

# Lengths are scaled by the punch radius or sqrt(R * depth) for the
# parabolic contact. Normalize pressure by E* * depth / length.


def disk(radius,edge):
    """Half-space compliance for a unit pressure over a solid circle.

    Integrate 1 / (pi * distance) in polar coordinates centered at
    the observation point. The radial integral is just the chord length.
    Both inside and outside limits give 4 * radius / pi at the rim.
    """
    r,a=np.broadcast_arrays(np.asarray(radius,float),np.asarray(edge,float))
    need(np.min(r)>=0. and np.min(a)>=0.,"disk argument")
    result=np.zeros_like(r)
    inside=(r<=a)&(a>0.)
    result[inside]=a[inside]*ellipe((r[inside]/a[inside])**2)
    outside=r>a
    q=(a[outside]/r[outside])**2
    result[outside]=r[outside]*(ellipe(q)-(1.-q)*ellipk(q))
    return 4./np.pi*result


def psi(u,nu):
    """Non-dimensional compliance, w(k) = 2 psi(kh) p(k) / (E* k)."""
    need(np.min(u)>0. and np.max(u)<=100.,"layer kernel domain")
    if nu is None: return 2.*np.sinh(u)**2/(2.*u+np.sinh(2.*u))
    need(0.<=nu<=.5,"isotropic Poisson ratio")
    k=3.-4.*nu
    return (2.*k*np.sinh(2.*u)-4.*u)/(1.+4.*u**2+k**2+2.*k*np.cosh(2.*u))


@lru_cache(maxsize=96)
def quadrature(order):
    # Integrate the difference from an infinite thickness. At qh=26,
    # discarded modes are exponentially small for both backing choices.
    x,w=roots_legendre(order)
    return 13.*(x+1.),13.*w


@lru_cache(maxsize=8)
def geometry(n,rmax):
    edge=np.linspace(0.,rmax,n+1)
    radius=.5*(edge[:-1]+edge[1:])
    area=np.pi*np.diff(edge**2)
    base=np.diff(disk(radius[:,None],edge[None,:]),axis=1)
    return edge,radius,area,base


def operator(n,rmax,ratio,nu=.5,order=None):
    """Ring pressure to displacement for scale / thickness = ratio."""
    need(8<=n<=2048 and 0.<rmax<=5. and 0.<=ratio<=32.,"grid")
    edge,r,area,k=geometry(n,rmax)
    if ratio:
        # Hankel transform of a unit-loaded disk is a*J1(ka)/k.
        # Its limit is finite at zero. Integrate the smooth correction
        # only, leaving the singular half-space response analytical.
        u,weight=quadrature(order or (64+int(np.ceil(18.*ratio*rmax))))
        freq=ratio*u
        shape=2.*ratio*weight*(psi(u,nu)-1.)/freq
        disks=(edge[None,:]*j1(freq[:,None]*edge[None,:]))
        k=k+(j0(r[:,None]*freq[None,:])*shape)@np.diff(disks,axis=1)
    return r,area,k


def flat(ratio,nu=.5,n=192,order=None):
    r,area,k=operator(n,1.,ratio,nu,order)
    p=np.linalg.solve(k,np.ones_like(r))
    need(np.min(p)>0. and np.max(abs(k@p-1.))<5.e-9,"flat contact")
    return float(.5*area@p)


def parabola(ratio,nu=.5,n=176,order=None,rmax=2.3):
    """Obtain pressure with a free boundary and no adhesion.

    At a loaded point the surface follows the paraboloid. Elsewhere
    normal pressure vanishes and a nonnegative gap remains.
    """
    r,area,k=operator(n,rmax,ratio,nu,order)
    target=1.-.5*r**2
    # Bisect the edge of a connected compression region. Reject rather
    # than accepting a tensile solution or a second remote contact.
    lo=0
    hi=n
    while lo+1<hi:
        m=(lo+hi)//2
        p=np.linalg.solve(k[:m,:m],target[:m])
        if p[-1]>=0.:
            lo=m
        else:
            hi=m
    need(0<lo<n-1,"insufficient contact domain")
    p=np.linalg.solve(k[:lo,:lo],target[:lo])
    gap=k[:,:lo]@p-target
    need(np.min(p)>=-1.e-10 and np.min(gap[lo:])>=-1.e-9 and
         np.max(abs(gap[:lo]))<1.e-8,"nonphysical pressure")
    # Report load relative to Hertz, radius relative to sqrt(R * depth)
    # and central pressure relative to E* * sqrt(depth / R).
    return float(.75*area[:lo]@p),float(lo*rmax/n),float(p[0])
