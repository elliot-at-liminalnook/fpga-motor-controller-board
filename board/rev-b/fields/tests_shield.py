"""Test the induced currents independently of the switching circuit."""
from types import SimpleNamespace
import unittest
import numpy as np

from shield import Foils,stream_index,reduce
from magnetics import Windings
from mapping import Grid
from mesh import Mesh
from sheets import Process,Sheet
from metal import Z
from tests_magnetics import direct


class Explicit:
    def __init__(self,r,l):
        self.r,self.l=r,l
        self.size=len(r)
    def solve(self,x):
        return np.linalg.solve(self.r,x)
    def apply(self,x):
        return self.l@x


class Screening(unittest.TestCase):
    def test_short_secondary(self):
        # A 5 mΩ, 3 nH shorted turn shares 2 nH with the source.
        m=reduce(Explicit(np.array([[5.]]),np.array([[3.]])),np.array([[2.]]),[1])
        for f in (.01,1.,10.,100.):
            x=2*np.pi*f
            z,e=m.delta(f)
            self.assertAlmostEqual(z[0,0],4*x*x/(5+3j*x),places=9)
            self.assertLess(max(e),1.e-10)
        # At high frequency the turn reflects R*(M/L)^2 and -M²/L.
        v=m.delta(1.e4)[0][0,0]
        self.assertAlmostEqual(v.real,5.*(2/3)**2,places=6)
        self.assertAlmostEqual(v.imag/(2.e4*np.pi),-4./3.,places=6)

    def test_multiport_residual(self):
        # Compare against a dense complex solve, including a deliberate
        # two-step truncation. Test residual in the inverse-R norm.
        rng=np.random.default_rng(144)
        def mat():
            a=rng.normal(size=(12,12))
            return a@a.T+np.eye(12)
        r,l,m=mat(),mat(),rng.normal(size=(12,3))
        for steps in (2,4):
            c,q=reduce(Explicit(r,l),m,[steps],return_basis=True)
            for f in (.1,2.,100.):
                w=2j*np.pi*f
                a=r+w*l
                z,e=c.delta(f)
                sol=q@c.current(f)
                residual=m+a@sol/w
                def norm(g):
                    return np.sqrt(np.diag(g.conj().T@np.linalg.solve(r,g)).real)
                np.testing.assert_allclose(e,norm(residual)/norm(m),atol=1.e-9)
                if steps==4:
                    self.assertLess(max(e),1.e-9)
                    exact=-w*w*m.T@np.linalg.solve(a,m)
                    np.testing.assert_allclose(z,exact,rtol=1.e-10,atol=1.e-9)
                else:
                    self.assertGreater(max(e),1.e-2)

    def test_intact_hole(self):
        # Outer perimeter and clockwise inner perimeter of a square ring.
        p=np.array([[0,0],[4,0],[4,4],[0,4],[1,1],[3,1],[3,3],[1,3]],float)
        tri=np.array([t for i in range(4) for j in [(i+1)%4] for t in ([i,j,j+4],[i,j+4,i+4])])
        index=stream_index(SimpleNamespace(pts=p,tri=tri,area=12.,error=0.))
        np.testing.assert_array_equal(index,[-1]*4+[0]*4)

    def test_integrated_mutual(self):
        # One stream degree of freedom on a square plate. Four equal
        # triangles, |grad|=1/mm. One amp around the center dissipates
        # four squares of sheet resistance. Add an identical second plane.
        xy=np.array([[1,1],[3,1],[3,3],[1,3],[2,2]],float)
        tri=np.array([[i,(i+1)%4,4] for i in range(4)])
        grid=Grid(0,0,4,4,.25)
        proc=Process()
        parts=Foils()
        field=Windings(grid,1)
        pts=[]
        y,x=np.indices(grid.shape)
        coords=np.column_stack((x.ravel(),y.ravel()))*grid.pitch
        for i in (0,1):
            mesh=Mesh(i,xy,tri,np.full(5,-1),4.,0.,0.,.25)
            sheet=Sheet(mesh,np.arange(5))
            inspect=parts.record(sheet,grid.weights(sheet),proc)
            inspect(np.tile([2.,3.],(4,1)))
            field.plane(Z[i],.08)
        self.assertLess(parts.cross,1.e-12)
        f=parts.assemble(field)
        u=np.eye(2)
        np.testing.assert_allclose(f.r.toarray(),4.*proc.rho/proc.foil*u)
        arrays=(f.g@u).T.reshape((2,*f.shape))
        for i,(z,r) in enumerate(f.levels):
            field.plane(z,r)[0]=arrays[i,i]
            pts.append((coords,z,r,arrays[:,i].reshape(2,2,-1)))
        reference=direct(pts)
        np.testing.assert_allclose(f.apply(u),reference,atol=1.e-10)
        np.testing.assert_allclose(f.coupling(field).ravel(),reference.sum(axis=1),atol=1.e-10)


    def test_loaded_ports(self):
        from induction import effective,delta
        from division import split
        # Two 1 uF paths, common energy in 8 nH. A single shorted
        # 5 mΩ and 3 nH turn has 2 nH mutual with each path.
        r=np.eye(2)*4.
        l=np.eye(2)*2.+8.
        raw=dict(eddy=dict(mutual=np.array([[2.,2.]])/np.sqrt(5.),time_us=[3./5.]),
                 R_mOhm=r,L_nH=l)
        f=np.array([1.,5.,10.,20.])
        w=2j*np.pi*f
        block=delta(raw,f)
        np.testing.assert_allclose(block[:,0,1],-4*w*w/(5.+3.*w))
        c=np.full(2,1000.)
        z,j=split(f,r,l,c,block)
        np.testing.assert_allclose(j,.5,atol=1.e-10)
        np.testing.assert_allclose(z,2.+w*9.+500./w-4*w*w/(5.+3.*w))
        for k,v in enumerate(f):
            d=effective(raw,v)
            self.assertNotIn('eddy',d)
            fixed,_=split(v,d['R_mOhm'],d['L_nH'],c)
            np.testing.assert_allclose(fixed,z[k],atol=1.e-9)
        with self.assertRaises(AssertionError):
            split(f,r,l,c,-block)


if __name__=='__main__':
    unittest.main()
