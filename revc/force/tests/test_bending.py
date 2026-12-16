"""Independent static and nonlinear tests of forces at the bridge."""
import unittest
from dataclasses import replace

import numpy as np

from .. import GF
from ..beam import SMALL,MID,compatible,elastic,flexibility,quadrature,rating
from ..section import solve,grid,matrix
from ..corotate import Model
from ..eccentric import guide,lever,wrench
from ..opposition import Reduced,equilibrate,outputs,mirrors,sweep
from ..compliant import Strip,blades,solve_links
from ..bending import score


class PlaneTests(unittest.TestCase):
    def test_uniform_rail_against_analytic_end_moment(self):
        b=MID
        x,w=quadrature(b,30)
        gap=.5
        C=flexibility(b,x,w,1,aperture=gap)
        EI=b.E*b.width*(.5*b.depth-gap)**3/12.
        # End rotation from a pure moment is M*L/EI.
        self.assertAlmostEqual(C[2,2]*EI,2*b.half)
        self.assertAlmostEqual(C[1,2]/C[2,2],b.lever)

    def test_constant_strain_patch(self):
        b=MID
        # Uniaxial displacement with Poisson contraction and rigid motion.
        mesh=grid(b,4)
        x,y=mesh.xy.T
        inc=.0002
        a=np.column_stack((x*inc-y*.002+.02,y*(-b.nu*inc)+x*.002+.03)).ravel()
        K=matrix(b,mesh)
        u=mesh.xy[mesh.elements]
        v=np.roll(u,-1,axis=1)
        area=.5*np.sum(u[:,:,0]*v[:,:,1]-u[:,:,1]*v[:,:,0])
        self.assertAlmostEqual((a@(K@a))/(b.width*b.E*area),inc*inc,places=12)
        # Independent symmetry check and rigid translations.
        self.assertLess(np.max(abs(K-K.T)),1.e-7)
        self.assertLess(np.max(abs(K@np.ones_like(a))),1.e-6)

    def test_compliance_and_reaction(self):
        for b in (SMALL,MID):
            fitted=compatible(b)
            self.assertAlmostEqual(rating(fitted),b.signal,places=10)
            analytical=elastic(fitted)
            finite=solve(fitted,n=7)
            self.assertLess(finite.residual,1.e-7)
            C=finite.compliance
            np.testing.assert_allclose(C,C.T,rtol=0.,atol=1.e-11)
            self.assertGreater(min(np.linalg.eigvalsh(C)),0.)
            self.assertLess(abs(analytical.stiffness/finite.state().stiffness-1.),.10)
            self.assertLess(abs(finite.state().response([0.,b.span,0.])[0]*1000./b.signal-1.),.06)

    def test_force_divider_and_guide(self):
        forces=wrench(4.,np.array([-1.,0.,1.]),.0)
        np.testing.assert_allclose(lever(forces),[1.8,2.,2.2])
        p=guide()
        val=p.read(forces)/p.projection[1]
        np.testing.assert_allclose(val,4.,atol=1.e-14,rtol=0.)
        self.assertLess(p.projection[1],1.)

    def test_large_rotation_is_not_strain(self):
        m=Model(compatible(SMALL),3)
        x,y=m.mesh.xy.T
        c,s=np.cos(.065),np.sin(.065)
        d=np.column_stack(((c-1)*x-s*y,s*x+(c-1)*y)).reshape(-1,1)
        f,W=m.response(d,True)
        self.assertLess(np.max(abs(f)),1.e-7)
        self.assertLess(abs(W[0]),1.e-17)

    def test_virtual_work(self):
        m=Model(compatible(MID),3)
        rng=np.random.default_rng(148)
        x=rng.normal(0.,1.e-5,(m.k.shape[0],1))
        d=rng.normal(0.,1.,x.shape)
        step=1.e-8
        plus=m.response(x+step*d,True)[1]
        minus=m.response(x-step*d,True)[1]
        analytical=d.T@m.response(x)
        self.assertLess(abs((plus-minus)/(2.*step)/analytical[0,0]-1.).item(),1.e-7)

    def test_rank_update_against_direct_solve(self):
        from scipy.sparse.linalg import spsolve
        m=Model(compatible(SMALL),3)
        rhs=np.zeros((m.T.shape[1],2))
        rhs[-3:]=[[.4,1.],[5.,4.],[6.,2.]]
        c,s=np.cos([-.001,.002]),np.sin([-.001,.002])
        got=m.correct(rhs,c,s)
        for j in range(2):
            T=m.T.tolil()
            T[m.dx,-1]=-m.y*c[j]-m.x*s[j]
            T[m.dy,-1]=m.x*c[j]-m.y*s[j]
            T=T.tocsr()
            expected=spsolve((T.T@m.k@T).tocsc(),rhs[:,j])
            self.assertLess(max(abs(expected-got[:,j])),1.e-9)

    def test_nonlinear_force_requires_shear(self):
        a=list(score(MID,898,n=4,read_noise=False,scatter=0.,gain=0.,stress=0.))[-1]
        self.assertGreater(a["diff"],1.3)
        self.assertLess(a["side"],.04)
        self.assertGreater(a["reversed"],2.6)

    def test_static_condensation_and_orientation(self):
        b=replace(compatible(SMALL),lever=0.)
        p=Reduced(b,3,1)
        x=np.array([-.3,.2,3.])
        f=[[0.,4.],[1.,2.],[-2.,5.]]
        a=equilibrate([p],f,x)
        b=p.model.apply(f,x)
        np.testing.assert_allclose(a.ref,b.ref,rtol=0.,atol=2.e-11)
        np.testing.assert_allclose(a.strain_energy,b.strain_energy,rtol=0.,atol=1.e-10)
        np.testing.assert_allclose(a.forces[0,:,:2],f,rtol=0.,atol=2.e-7)
        np.testing.assert_allclose(a.details[0],p.model.profiles(b),rtol=0.,atol=1.e-12)

    def test_strip_force_and_tangent_by_differentiation(self):
        blade=next(blades(Strip(),0,1))
        u=np.array([.012,.002,.0001,-.003,-.001,-.0003])
        z=np.zeros(6)
        h=1.e-7*np.eye(6)
        def a(x):
            return blade.state(x[None,:3],x[None,3:])
        def diff(x,index):
            return np.stack([(a(x+k)[index][0]-a(x-k)[index][0])/2.e-7 for k in h])
        self.assertLess(max(abs(diff(u,0)-a(u)[1][0])),1.e-6)
        np.testing.assert_allclose(diff(z,1),blade.tangent(),rtol=1.e-7,atol=2.e-5)
        self.assertLess(abs(sum(a(u)[1][0][::3])),1.e-14)

    def test_reversed_beams_and_expansion(self):
        p=mirrors(n=3)
        a=sweep(p,10.5)
        y=outputs(p,a)[:,:,0].sum(0)
        np.testing.assert_allclose(y,y[::-1],atol=1.e-12,rtol=0.)
        self.assertLess(max(abs(y/y[4]-1.))*10.5/GF,.035)
        x=np.array([[0.,10.5],[0.,10.5],[.5,4.]])
        misfit=np.array([0.,.001,0.])
        rigid=equilibrate(p,x,misfit=misfit)
        v=outputs(p,rigid)[:,:,0].sum(0)
        self.assertGreater(abs((v[1]/v[0]-1.)*10.5/GF),20.)
        flex,summary=solve_links(p,x,misfit=misfit)
        s=outputs(p,flex)[:,:,0].sum(0)
        self.assertLess(abs((s[1]/s[0]-1.)*10.5/GF),.12)
        np.testing.assert_allclose(flex.forces[:,:,:2].sum(0),x,rtol=0.,atol=1.e-7)
        self.assertLess(max(summary["slope"]),.01)
