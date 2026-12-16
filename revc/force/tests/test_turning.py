"""Cross-check rotation, load decomposition and the preserved lift cohorts."""
from pathlib import Path
import subprocess
import tempfile
import unittest
import numpy as np

from revc import native
from revc.held import Mismatch
from .. import HERE,GF,free_lift as f,turning as t
from .test_ruler import rows,receipt


def data_check(test,row):
    number=lambda k:float(row[k])
    total=lambda keys:sum(number(k) for k in keys.split())
    # Each side error is the signed common error plus or minus the
    # difference. Verify all terms even for the failing cases.
    for key,parts in (("half_gf","tilt_gf support_gf accel_gf"),
                      ("common_gf","geometric_gf observation_gf following_gf")):
        test.assertAlmostEqual(number(key),total(parts),7)
    test.assertAlmostEqual(number("individual_gf"),
        abs(number("common_gf"))+abs(number("half_gf")),6)
    if number("full_both"):
        test.assertTrue(number("step") and number("held"))
        test.assertLessEqual(number("individual_gf"),.25)
    if number("held"):
        test.assertLess(number("slip_um"),100.)
        test.assertGreaterEqual(number("minimum_mm"),18.)
        test.assertLessEqual(number("travel_mm"),8.)
    if number("domain"):
        test.assertGreater(number("edge_mm"),5.)
        if int(row["release"])>=0:test.assertGreater(number("floor_mm"),0.)
    for k,limit in (("error_pNm",1.e3),("force_nN",10.),("rotational_pJ",100.),
                    ("lever_pm",100.)):
        test.assertLess(number(k),limit)
    ok=all(int(row.get(k,1)) for k in ("full_both","domain","scan","ok","powered"))
    test.assertEqual(number("complete"),int(ok))


class Rotation(unittest.TestCase):
    def test_dual_frames_and_work(self):
        exe,_=native.compile_native("turning",HERE/"tests/turning.cpp",[t.HEADER])
        subprocess.run([str(exe)],timeout=15,check=True)
        self.assertAlmostEqual(t.Body().inertia(.36),.0003,13)
        for fields in (dict(side=.003),dict(shift=.014),dict(above=.037),
                       dict(release=.00001),dict(radius=2.)):
            with self.assertRaises(Mismatch):t.Body(**fields).setup(.36)
        with tempfile.TemporaryDirectory() as temp:
            name=Path(temp)/"test.hpp"
            name.write_text("no twice twice")
            with self.assertRaises(Mismatch):t.change(name,("twice","bad"))
            with self.assertRaises(Mismatch):t.change(name,("absent","bad"))
            self.assertEqual(name.read_text(),"no twice twice")

    def test_gravity_difference(self):
        # On parallel faces, equal vertical support W/2 and equal horizontal
        # closure, each finger gets half the weight component along its normal.
        from types import SimpleNamespace as Bag
        from unittest.mock import patch
        n=3*900
        a=np.deg2rad(1.)
        d=Bag(block=dict(tilt_a=a,tilt_b=-a),commands=[np.full((n,1),4.5)],
              moves=[{},dict(at=900,count=900)],rule={})
        X=4.5/np.cos(a)
        Y=.180*9.80665
        def samples(x):return np.full(n,x)
        F=X*np.cos(a)
        L,R=F+Y*np.sin(a),F-Y*np.sin(a)
        z=Bag(horizontal_a=samples(X),horizontal_b=samples(X),shear_a=samples(Y),shear_b=samples(Y))
        r=Bag(mid=samples(0.))
        y=(Bag(actual=samples(L)),Bag(actual=samples(R)),z)
        with patch.object(f.p,"readings",return_value=(samples(X),samples(X))):
            pieces=f.split(d,y,r)
            self.assertAlmostEqual(pieces["tilt_gf"],180*np.sin(a))
            self.assertAlmostEqual(pieces["common_gf"],0.)
            self.assertAlmostEqual(pieces["observation_gf"],0.)
            self.assertAlmostEqual(pieces["geometric_gf"],(4.5-X)/GF)
            z.horizontal_a[0]+=.01
            with self.assertRaises(Mismatch):f.split(d,y,r)

    def test_case_integrity(self):
        data=rows("turning")
        manifest=receipt("turning")
        logs=manifest.pop("signals")
        self.assertEqual(manifest,f.fingerprint())
        self.assertEqual(len(logs),324)
        previous=f.anchor()
        names=[(a.seed,a.i,pose,g,k) for a,pose,g,options in f.schedule() for k in options]
        self.assertEqual(len(names),len(set(names)))
        for key,row,signals in zip(names,data,logs,strict=True):
            self.assertEqual(key,(*f.index_of(row),int(row["refine"]),row["body"]))
            self.assertEqual(len(signals),8)
            for blob in signals:self.assertRegex(blob,r"^[0-9a-f]{64}$")
            data_check(self,row)
            if row["body"]=="guide":
                self.assertEqual(int(row["release"]),-1)
                self.assertEqual(float(row["swing_deg"]),0.)
                before,old=previous[f.index_of(row)]
                self.assertEqual([signals[i] for i in (0,2,4,1,3,5)],old)
                for k in ("held","step","complete","full_mean","full_both","individual_gf"):
                    self.assertAlmostEqual(float(before[k]),float(row[k]),7)
            else:
                self.assertGreater(int(row["release"]),0)
                self.assertGreater(float(row["swing_deg"]),0.)
