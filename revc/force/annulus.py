"""Bound a proposed vented elastomer suspension by solving membrane equilibrium."""
from dataclasses import dataclass,replace
import argparse
import numpy as np
from scipy.integrate import solve_bvp
from scipy.special import i0e,i1e,k0e,k1e
from scipy.optimize import least_squares

from ..baseline import tab,save
from ..held import need
from . import GF,EVIDENCE
from .reference import rounded


@dataclass(frozen=True)
class Sheet:
    outside:float=.006       # radius of outer ring
    inside:float=.0035       # radius of flat disk
    E:float=1.5e6            # assumed initial Young modulus
    film:float=.00005        # before stretching
    p:float=.012             # biaxial strain before load
    density:float=1100.
    @property
    def shear(self):return self.E/3.
    @property
    def weight(self):
        return np.pi*(self.outside**2-self.inside**2)*self.film*self.density/(1.+self.p)**2
    @property
    def small(self):
        # Radial tension in force per current length, uniform in the flat state.
        n=self.shear*self.film*(1.-(1.+self.p)**(-6))
        return 2.*np.pi*n/np.log(self.outside/self.inside)
    @property
    def volume_area(self):
        # Change in enclosed volume with piston travel at zero displacement.
        return np.pi*(self.outside**2-self.inside**2)/(2.*np.log(self.outside/self.inside))

    def clamped(self):
        # Tangent of a clamped annular plate with pre-tension, including
        # bending. Shape = A + B ln(r) + C I0(alpha*r) + D K0(alpha*r).
        n=self.shear*self.film*(1.-(1.+self.p)**-6)
        t=self.film/(1.+self.p)**2
        D=self.E*t**3/(12.*(1.-.5**2))
        a,b=np.array([self.inside,self.outside])*np.sqrt(n/D)
        v=[]
        for r in (a,b):
            v.append([1.,np.log(r/a),i0e(r)*np.exp(r-b),k0e(r)*np.exp(a-r)])
            v.append([0.,1./r,i1e(r)*np.exp(r-b),-k1e(r)*np.exp(a-r)])
        A,B,C,D=np.linalg.solve(np.array(v),[1.,0.,0.,0.])
        return -2.*np.pi*n*B

    def trace(self,zs,n=17,tol=3.e-7):
        # Scale radii by outer clamped radius and force by mu*h*R.
        # u is radius in the relaxed sheet. Two force components are
        # per radian of azimuth. Their magnitude equals u * nominal stress.
        a=self.inside/self.outside
        l=1.+self.p
        need(.1<a<1. and self.p>0.,"positive membrane tension")
        u=np.linspace(a/l,1./l,n)
        init=np.stack((l*u,u*0.,(l-l**-5)*u,u*0.))
        def strains(u,v):
            hoop=v[0]/u
            p=np.hypot(v[2],v[3])/u
            # Recover positive radial stretch solving s - 1/(s³t²) = p.
            s=np.maximum(p,hoop**(-.5))
            for j in range(7):
                f=s**-3*hoop**-2
                s+=(p+f-s)/(1.+3.*f/s)
            return s,hoop,p
        def rhs(u,v):
            s,t,q=strains(u,v)
            tension=t-1./(t**3*s*s)
            return np.stack((s*v[2]/(q*u),s*v[3]/(q*u),tension,np.zeros_like(u)))
        for z in zs:
            def bc(i,o):return np.array([i[0]-a,i[1]+z/self.outside,o[0]-1.,o[1]])
            sol=solve_bvp(rhs,bc,u,init,tol=tol,max_nodes=2400)
            need(sol.success,"membrane equilibrium")
            u,v=sol.x,sol.y
            init=v.copy()
            s,t,q=strains(u,v)
            hoop=t-1./(t**3*s*s)
            need(max(abs(q-s+s**-3/t**2))<1.e-10,"membrane tension inversion")
            # Integrate stored energy and displaced volume independently.
            pt,wt=np.polynomial.legendre.leggauss(48)
            pos=(u[0]+u[-1]+pt*(u[-1]-u[0]))*.5
            wt*=.5*(u[-1]-u[0])
            V=sol.sol(pos)
            radial,theta,_=strains(pos,V)
            energy=(radial**2+theta**2+(radial*theta)**-2-2.*l*l-l**-4)@(
                     pos*wt)*np.pi*self.outside**2*self.shear*self.film
            volume=np.pi*(z*self.inside**2-2.*self.outside**3*
                           (V[1]*V[0]*sol.sol(pos,1)[0])@wt)
            yield dict(displacement_mm=z*1.e3,membrane_mN=v[3,0]*2.*np.pi*self.outside*
                       self.shear*self.film*1.e3,
                       peak_pct=100.*(max(s)-1.),hoop_N_m=min(hoop)*self.shear*self.film,
                       mJ=energy*1.e3,mm3=volume*1.e9,nodes=len(u))


SHEET=Sheet()


def fit(sheet=SHEET,**kw):
    z=np.r_[.00001,np.arange(1,33)*.00005]
    rows=list(sheet.trace(z,**kw))
    force=np.array([r["membrane_mN"] for r in rows])*.001
    need(min(r["hoop_N_m"] for r in rows)>0.,"hoop compression could wrinkle")
    def proxy(d,v):
        b,h=v
        L=b*1.e-3
        return d*(sheet.small+2.*h*1.e8*L*L*(1.-L/np.hypot(L,d)))
    target=least_squares(lambda p:np.log(proxy(z,p)/force),[1.5,1.],
                         bounds=([.1,.005],[10.,30.]),ftol=1.e-13,xtol=1.e-13)
    need(target.success,"contact membrane fit")
    span,cubic=target.x
    linear=sheet.small
    p=proxy(z,target.x)
    for r,pred in zip(rows,p):
        r.update(proxy_mN=pred*1000.,error_pct=100.*(pred*1000./r["membrane_mN"]-1.),
             film_um=sheet.film*1.e6,E_MPa=sheet.E*1.e-6,pre_pct=100.*sheet.p,
             linear=linear,cubic=cubic*1.e8,span_mm=span,mg=sheet.weight*1.e6,
             sweep_mm2=sheet.volume_area*1.e6)
    return [rounded(r,10) for r in rows]


def report(record):
    rows=[]
    for p in (.006,.012,.024):
        g=fit(replace(SHEET,p=p))
        print(p,*(g[-1][k] for k in ("linear","cubic","span_mm","peak_pct","hoop_N_m","membrane_mN")),
               max(abs(v["error_pct"]) for v in g))
        rows.extend(g)
    save(EVIDENCE/"annulus.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    report(p.parse_args().record)
