"""Test a separate signed interface before interpreting light contact."""
import unittest
from math import pi
from pathlib import Path
import numpy as np
from .. import adhesion as j,tack as t,tack_mesh as m,GF
from revc.held import digest
from .test_drift import collect
from .test_gel import rows,group,vec


class Bond(unittest.TestCase):
    def test_halfspace(self):
        for value in (1.e-4,.01,.2):
            x=j.Joint(adhesion=value,bulk=True)
            d,a,b=x.endpoints()
            self.assertAlmostEqual(-x.state(b)[1]*x.load,1.5*pi*x.radius*value,places=12)
            self.assertAlmostEqual((x.h*d)**3*8.*x.modulus/(pi*x.radius**2*value),1.,places=6)
            self.assertAlmostEqual(x.state(a)[0],0.,places=9)
            self.assertLess(x.energy(a),0.)
            self.assertGreater(x.energy(d),0.)
            self.assertTrue(d<b<a)

    def test_work(self):
        x=j.Joint()
        for v in (.18,.42,1.,1.87,2.9):
            dp=1.e-4
            f=x.state(v)[1]
            delta=x.state(v+dp)[0]-x.state(v-dp)[0]
            U=x.energy(v+dp)-x.energy(v-dp)
            self.assertLess(abs(U-delta*f),1.e-8*max(1.,abs(f)))
        tab,join,err=j.curve(x)
        self.assertLess(abs(err),1.e-13)
        self.assertGreater(join,0.)
        self.assertGreaterEqual(min(tab[:,2]-tab[:,1]),-1.e-14)
        np.testing.assert_allclose(np.diff(tab[:,3]),
            .5*(tab[:-1,1]+tab[1:,1])*np.diff(tab[:,0]),rtol=2.e-9,atol=1.e-20)

    def test_own_mesh_for_net_load(self):
        r=rows("tack_mesh")
        self.assertEqual(len(r),120)
        self.assertEqual(collect("tack_mesh"),m.inputs())
        self.assertLess(max(abs(vec(r,"force_gf")-.025)),1.e-7)
        self.assertLess(max(abs(vec(group("tack_mesh",W_mJ_m2=0.),"alternative_gf")-.025)),6.e-7)
        c=group("tack_mesh",n=256)
        f=group("tack_mesh",n=1024)
        for key in ("mm","W_mJ_m2"):np.testing.assert_array_equal(vec(c,key),vec(f,key))
        for key,threshold in (("pull_gf",.00067),("positive_gf",.00057),("centre_kPa",.015)):
            self.assertLess(max(abs(vec(c,key)-vec(f,key))),threshold)
        z=rows("tack_static")
        self.assertEqual(len(z),30)
        self.assertGreater(max(abs(vec(z,"residual_gf"))),.003)
        self.assertGreater(max(vec(f,"centre_kPa")),100.)

    def test_tension_is_visible(self):
        contract=collect("tack")
        self.assertEqual(contract["source"],digest(Path(t.__file__)))
        self.assertEqual(contract["inputs"],t.s.sources())
        self.assertEqual([r["case"] for r in contract["cases"]],list(range(558)))
        data=rows("tack")
        self.assertEqual(len(data),558)
        self.assertLess(max(vec(data,"balance_uJ")),.023)
        self.assertLess(max(vec(data,"impulse_nNs")),1.e-6)
        self.assertLess(max(vec(data,"moment_residual_pNs_m")),1.e-8)
        self.assertLess(max(abs(vec(data,"table_error_pJ"))),.15)
        self.assertLess(max(vec(data,"energy_error_pJ")),1.e-6)
        self.assertEqual(max(vec(data,"joins")),1)
        self.assertEqual(min(vec(data,"separations")),1)
        self.assertTrue(np.all(vec(data,"mean_push_gf")>=vec(data,"delivered_gf")-1.e-8))
        for size,w,net,limited in ((8.,0.,24,24),(8.,1.,24,5),(8.,20.,0,0),
                                    (1.,20.,24,0),(.5,5.,24,22),(.25,20.,24,15)):
            q=group("tack",group="primary",w_mJ_m2=w,radius_mm=size)
            self.assertEqual((len(q),sum(vec(q,"net")),sum(vec(q,"limited"))),(24,net,limited))
        for x in group("tack",group="primary",radius_mm=8.,w_mJ_m2=20.):
            self.assertEqual(x["strict_hold"],"1")
            self.assertGreater(float(x["mean_push_gf"]),.10)
            self.assertGreater(float(x["open_pull_gf"]),.09)

    def test_grid_and_time(self):
        pick=lambda row:tuple(row[k] for k in ("device","radius_mm","w_mJ_m2"))
        records={pick(row):row for row in group("tack",group="primary")}
        fine=group("tack",group="fine")
        self.assertEqual(len(fine),30)
        for x in fine:
            y=records[pick(x)]
            self.assertEqual((int(x["steps"]),int(x["grid"])),(192,2048))
            for k2 in ("net","valid","limited"):self.assertEqual(x[k2],y[k2])
            for k2 in ("peak_gf","peak_push_gf","mean_push_gf"):
                self.assertLess(abs(float(x[k2])-float(y[k2])),.000115)
