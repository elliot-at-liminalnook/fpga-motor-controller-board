"""A good steady reading must not conceal an abrupt first impact."""
import unittest
from pathlib import Path
from dataclasses import replace
import numpy as np
from revc.held import digest,Mismatch
from .. import gel_trials as t,span,facearea as f,replay_film as replay,GF
from .test_wrist_stage import rows
from .test_drift import collect

a,k=t.a,t.k


def group(name,**args):
    return [x for x in rows(name) if all(x[key]==str(v) for key,v in args.items())]


def vec(r,key):return np.array([float(x[key]) for x in r])


class Gel(unittest.TestCase):
    def test_builds_and_balance(self):
        for name,size in (("gel",686),("span",1152),("facearea",408)):
            allrows=rows(name)
            self.assertEqual(len(allrows),size)
            meta=collect(name)
            if name=="gel":
                self.assertEqual(meta["analysis"],digest(Path(t.__file__)))
                self.assertEqual(meta["plant"],k.sources())
                logs=[v for x in meta["devices"] for v in x["traces"]]
                self.assertEqual(sum("uncovered" in z for z in logs),288)
                self.assertLess(max(vec(allrows,"profile_nJ")),1.e-11)
            if name=="span":
                self.assertEqual(meta["study"],digest(Path(span.__file__)))
                self.assertEqual(meta["inputs"],span.b.sources())
                logs=meta["trials"]
            if name=="facearea":
                self.assertEqual(meta["inputs"],f.sources())
                logs=meta["signals"]
            self.assertEqual([x["case"] for x in logs],list(range(size)))
            self.assertLess(max(vec(allrows,"impulse_nNs")),1.e-6)
            self.assertLess(max(vec(allrows,"moment_residual_pNs_m")),1.e-8)
            self.assertLess(max(vec(allrows,"balance_uJ")),.017)

    def test_same_coating(self):
        for label,before,after in (("ordinary",39,48),("fast",30,48),("rush",21,47)):
            r=group("gel",group=label,target_gf=.05)
            self.assertEqual(len(r),48)
            self.assertEqual(sum(vec(r,"reference_full")),before)
            self.assertEqual(sum(vec(r,"ready")),after)
            self.assertLess(max(vec(r,"depth_h")),.1)
        u=group("gel",group="independent",target_gf=.05)
        self.assertEqual((sum(vec(u,"indication_ok")),sum(vec(u,"ready"))),(48,30))
        for i in (0,1,6,15,29,36,47):
            cases=[z for z in group("gel",target_gf=.05,device=i) if z["group"] in ("ordinary","fine")]
            self.assertEqual(list(vec(cases,"step_count")),[48,96,192])
            self.assertLess(np.ptp(vec(cases,"peak_gf")),.00006)
            self.assertLess(np.ptp(vec(cases,"settle_ms")),.16)
        s=k.material(31,t.SEED)
        with self.assertRaises(Mismatch):k.energy(s,np.array([s.unit*k.pad.DEPTHS[-1]]))

    def test_reference_does_not_supply_damping(self):
        _,m,s,v,_,alpha,N=next(t.trials(0))
        alt=replace(m,t=replace(m.t,head=replace(m.t.head,onset=.0001)))
        _,y,_=k.run(m,s,alpha,v,steps=N)
        _,r,_=k.run(alt,s,alpha,v,steps=N)
        for key in ("force","peak","recess","voltage"):np.testing.assert_array_equal(y[key],r[key])

    def test_reference_masses_and_range(self):
        b=span.b
        old=a.h.unit(0,"warm",span.SEED+1)
        self.assertEqual(old.calibrate(),b.ShortScale(**vars(old)).calibrate())
        first,p,_=b.build(0,1)
        second,q,_=b.build(0,8)
        self.assertAlmostEqual(first.t.head.skin/second.t.head.skin,8.)
        self.assertAlmostEqual(q["reference_mg"],p["reference_mg"])
        self.assertAlmostEqual(second.other.calibrate().loads[-1],.2*GF)
        self.assertGreater(q["period_ms"],p["period_ms"])
        self.assertGreater(second.t.head.disk,first.t.head.disk)
        self.assertAlmostEqual(first.t.beam.threshold,second.t.beam.threshold)
        for g,d,v,z in (("ordinary",1,.025,10),("ordinary",4,.025,46),("ordinary",8,.025,48),
                 ("ordinary",8,.01,38),("ordinary",8,.005,18),("compact",8,.025,48),
                 ("reach",8,.025,48),("turn",8,.025,42),("single",8,.025,47)):
            t0=group("span",group=g,ratio=d,target_gf=v)
            self.assertEqual((len(t0),sum(vec(t0,"accepted"))),(48,z))
        self.assertEqual(sum(vec(group("span",group="turn"),"early")),6)

    def test_frames_and_substeps(self):
        for name,n in (("rounded",48),("crown",48),("point",28),("bond_point",0),
                      ("whole",0),("bond_whole",0)):
            q=group("facearea",group=name)
            self.assertEqual((sum(vec(q,"strict")),sum(vec(q,"strict_hold"))),(n,48))
        u=group("facearea",group="bond_whole")
        self.assertGreater(max(vec(u,"peak_gf")),1.)
        self.assertLessEqual(max(vec(u,"feed_ms")),.05)
        for i in (0,1,4,21,29,36,41,47):
            r=group("facearea",device=i)
            for names,bound in ((("bond_whole","bond_fine"),.013),
                                   (("whole","whole96","whole192"),.00072)):
                z=[x for x in r if x["group"] in names]
                self.assertEqual(len(z),len(names))
                self.assertLess(np.ptp(vec(z,"peak_gf")),bound)

    def test_first_wave_units(self):
        u=.0016
        h=.0002
        r=.008
        for c in (957.,1007.):
            t1,p0,p1=f.front(u,h,r,c,12.,False)
            self.assertAlmostEqual(p0,4.*np.pi*h*r*f.DENSITY*u*u,places=14)
            self.assertAlmostEqual(t1*c,2.*h)
            self.assertLess(p1,p0)
        _,p0,p1=f.front(u,h,.0005,1007.,12.,True)
        self.assertAlmostEqual(p0,np.pi*.0005**2*1100.*1007.*u)
        self.assertGreater(p1/GF,.1)

    def test_reintegration(self):
        data=rows("replay_film")
        meta=collect("replay_film")
        self.assertEqual(meta["plant"],replay.sources())
        self.assertEqual((len(data),len(meta["signals"])),(48,48))
        self.assertLess(max(vec(data,"error_gf")),.000022)
        self.assertLess(max(vec(data,"position_nm")),.55)
        self.assertLess(max(abs(vec(data,"peak_diff_gf"))),.0000062)
        self.assertTrue(all(x["accepted"]=="1" for x in data))
