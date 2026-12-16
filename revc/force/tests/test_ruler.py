"""Check fine contact in the presence of quantized travel and shaft vibration."""
from dataclasses import replace
from pathlib import Path
import json
import subprocess as sp
import unittest
import numpy as np
from revc import native
from revc.held import digest,data_hash,Mismatch
from .. import EVIDENCE,HERE,GF,probe_arm as q,ruler as r,quieten as h,cross_trials as t
from .test_wrist_stage import rows

x=t.x


def receipt(name):
    return json.loads((EVIDENCE/(name+".json")).read_text())


def choose(label,**criteria):
    return [row for row in rows(label) if all(row[k]==str(v) for k,v in criteria.items())]


def signal_check(test,items,title,count):
    meta=receipt(title)
    test.assertEqual(meta["adapter"],digest(Path(q.__file__)))
    test.assertEqual(meta["generation"],q.b.sources())
    test.assertEqual(len(meta["cases"]),count)
    # Check all saved signals for a consistent inventory. Failed trials
    # must never earn contact credit from the separate gauge or controller.
    for (label,i,(job,model,panel,kit)),run,row in zip(items,meta["cases"],rows(title),strict=True):
        test.assertEqual((label,i),(run["group"],run["device"]))
        test.assertEqual(label,row["group"])
        test.assertEqual(run["stimulus"],data_hash(job.line().encode()))
        test.assertTrue(set(("twist_h","twist_e","request_h","request_e","nose",
                         "force","target","estimate","decision"))<=set(run["signals"]))
        test.assertLess(float(row["inventory_nJ"]),.01)
        test.assertLess(float(row["profile_nJ"]),1.e-7)
        test.assertLess(float(row["impulse_nNs"]),.002)
        test.assertEqual(row["accepted"]=="1",row["strict"]=="1" and
             row["independent_trip"]=="-1" and row["retreat"]=="-1" and
             row["outside"]=="0" and float(row["top_gf"])<=float(row["full_scale"]))
        if row["accepted"]=="1":
            goal=float(row["target_gf"])
            test.assertGreaterEqual(float(row["raw_min_gf"]),.75*goal)
            test.assertLessEqual(float(row["raw_max_gf"]),1.25*goal)
            test.assertLessEqual(float(row["peak_gf"]),1.5*goal)
            test.assertEqual((row["early"],row["trip"]),("0","-1"))
    return meta


class Scale(unittest.TestCase):
    def test_units_faults_and_gating(self):
        wrist=HERE/"wrist"
        files=[wrist/k for k in ("direction.hpp","seek.def","ruler.hpp","inertial.hpp",
              "crossover.hpp","stylus.hpp","readout.def","stylus.def","witness.hpp",
              "sight.hpp","difference.hpp","shadow.hpp")]+[HERE.parent/"plant/loadcell.hpp"]
        exe,_=native.compile_native("fine_motion",HERE/"tests/ruler.cpp",files)
        sp.run([str(exe)],cwd=exe.parent,timeout=10,check=True)

    def test_motion_scale(self):
        self.assertAlmostEqual(r.COARSE*1.e6,3.175,12)
        s=receipt("ruler")
        self.assertEqual(s["model"],q.b.sources())
        self.assertEqual(s["source"],digest(Path(r.__file__)))
        self.assertEqual(s["rulercode"],digest(HERE/"wrist/ruler.hpp"))
        self.assertEqual(len(s["runs"]),492)
        for v,score in (("early",48),("late",48),("equal",48),("half",43),
                      ("quarter",27),("eighth",3),("serial",48)):
            g=choose("ruler",scale=v,steps=24,count_jump=0)
            self.assertEqual(len(g),48)
            self.assertEqual(sum(int(y["accepted"]) for y in g),score)
        for y in choose("ruler",steps=48):
            z,=choose("ruler",scale=y["scale"],steps=24,count_jump=0,device=y["device"])
            self.assertEqual(y["accepted"],z["accepted"])
            self.assertLess(abs(float(y["peak_gf"])-float(z["peak_gf"])),.0001)

    def test_guard_and_shift(self):
        idx=receipt("crossover")
        self.assertEqual(idx["bench"],digest(Path(t.__file__)))
        self.assertEqual(idx["controller"],digest(Path(x.__file__)))
        self.assertEqual(idx["ruler"],digest(Path(r.__file__)))
        self.assertEqual(idx["sources"],q.b.sources())
        self.assertEqual(len(idx["cases"]),882)
        parts={Path(k).name:v for k,v in idx["build"]["sources"].items()}
        for part in ("crossover.hpp","ruler.hpp"):
            self.assertEqual(digest(HERE/"wrist"/part),parts[part])
        for g,success in (("raw",23),("bounded",23),("blend",48),
                           ("raw_skew",17),("blend_skew",32)):
            times=choose("crossover",group=g)
            self.assertEqual(sum(int(r["accepted"]) for r in times if abs(int(r["shift"]))==1),success)
            self.assertTrue(all(int(r["accepted"]) for r in times if r["shift"]=="0"))
            if g in ("bounded","blend"):
                for row in times:
                    if abs(int(row["shift"]))>=4:
                        self.assertTrue(int(row["mask"])&262144)
                        self.assertEqual(row["accepted"],"0")
        # Two pressure channels can still mislead the travel control.
        for inv in (2,3):
            bad=choose("crossover",group="blend_pressure",fault=inv)
            self.assertEqual(len(bad),16)
            self.assertTrue(all(row["trip"]=="-1" and row["accepted"]=="0" for row in bad))
            self.assertGreater(max(float(row["peak_gf"]) for row in bad),.12)

    def test_exact_no_change_and_held_out_response(self):
        for jump in (-1,0,4):
            raw,p,_=r.bench(2,"equal",seed=t.NEW,shift=24600 if jump else -1,missed=jump)
            same,s,_=x.run(2,jump,t.RAW,seed=t.NEW)
            self.assertEqual(same["accepted"],raw["accepted"])
            for k,val in p.items():np.testing.assert_array_equal(val,s[k])
            idx,=choose("crossover",group="blend",device=2,shift=jump)
            response,y,log=x.run(2,jump,t.BLEND,seed=t.NEW)
            self.assertEqual(receipt("crossover")["cases"][int(idx["case"])],log)
            self.assertEqual(response["accepted"],int(idx["accepted"]))
            # A change of reader cannot change the approach before the blend.
            k=int(y["arrived"][-1])+400
            self.assertGreater(k,400)
            np.testing.assert_array_equal(p["force"][:k],y["force"][:k])
        with self.assertRaises(Mismatch):x.run(0,0,replace(t.BLEND,relative=9.))
        with self.assertRaises(Mismatch):r.bench(0,"equal",missed=99)


class Reach(unittest.TestCase):
    def test_mechanical_change(self):
        signal_check(self,q.study(),"probe_arm",40)
        for label,success in (("soft",0),("damped",4),("stiff",2),("both",4),
                             ("gentle",1),("quick",0),("precise",0)):
            z=choose("probe_arm",group=label)
            self.assertEqual(len(z),4)
            self.assertEqual(sum(int(o["accepted"]) for o in z),success)
        x,y=[rows("probe_arm")[k] for k in (4,12)]
        self.assertGreater(float(x["drag_sd_mgf"]),float(x["flex_sd_mgf"]))
        self.assertGreater(float(x["true_sd_mgf"]),5.*float(y["true_sd_mgf"]))
        self.assertGreater(float(x["base_range_um"]),5.*float(y["base_range_um"]))
        t,*_=q.setup(0)
        with self.assertRaises(Mismatch):replace(t,spec=replace(t.spec,load=.001)).line()

    def test_accelerometer(self):
        meta=signal_check(self,h.develop(),"quieten",42)
        self.assertEqual(meta["acceleration"],digest(Path(h.a.__file__)))
        self.assertEqual(meta["development"],digest(Path(h.__file__)))
        self.assertEqual(meta["kit"]["inertial.hpp"],digest(HERE/"wrist/inertial.hpp"))
        for first,second in zip(receipt("probe_arm")["cases"][4:8],meta["cases"][:4],strict=True):
            # Observing a position adds zero to the reading. Its sign at
            # zero can differ. The rest of the arrays must be bit identical.
            for k,v in first["signals"].items():
                if k!="position":self.assertEqual(second["signals"][k],v)
        z=rows("quieten")
        self.assertTrue(all(x["accepted"]=="0" for x in z[4:8]))
        self.assertEqual((z[-1]["trip"],z[-1]["mask"]),("12401","131072"))
        self.assertLess(float(z[-1]["coil_A"]),.82)
