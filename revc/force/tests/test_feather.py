"""Verify tiny absolute loads without treating a contact word as proof."""
from dataclasses import replace
import unittest,json
from pathlib import Path
import numpy as np
from revc.held import digest,Mismatch
from .. import EVIDENCE,GF,feather_study as s,wind_drive as z
from .test_wrist_stage import rows

a=s.a


def summary(label):
    return {(x["group"],x["surface"],float(x["target_gf"])):x for x in rows(label+"_summary")}


class Feather(unittest.TestCase):
    def test_metadata_and_momentum(self):
        for name,total in (("feather_touch",1172),("feather_pose",384)):
            m=json.loads((EVIDENCE/(name+".json")).read_text())
            self.assertEqual(m["study"],digest(Path(s.__file__)))
            self.assertEqual(m["inputs"],a.sources())
            self.assertEqual(m["seed"],s.SEED)
            self.assertEqual(len(m["devices"]),len(s.PACK))
            table=rows(name)
            self.assertEqual(len(table),total)
            for k in m["devices"]:
                for log in k["runs"]:
                    self.assertEqual(k["device"],int(table[log["case"]]["device"]))
            for x in table:
                self.assertLess(float(x["impulse_nNs"]),1.e-6)
                self.assertLess(float(x["moment_residual_pNs_m"]),1.e-8)
                self.assertLess(float(x["balance_uJ"]),.020)
                if int(x["strict"]):
                    goal=float(x["target_gf"])
                    self.assertLessEqual(float(x["peak_gf"]),1.5*goal)
                    self.assertGreaterEqual(float(x["raw_min_gf"]),.75*goal)
                    self.assertLessEqual(float(x["raw_max_gf"]),1.25*goal)
                    self.assertGreaterEqual(int(x["declared"]),int(x["touch"]))

    def test_no_special_treatment_for_difficult_surface(self):
        t=summary("feather_touch")
        for mode,expect in (("old",9),("native",12),("mirror",38),("blank",28)):
            self.assertEqual(int(t[mode,"smooth",.025]["strict"]),expect)
        self.assertEqual(int(t["mirror","smooth",.05]["strict"]),40)
        self.assertEqual(int(t["mirror","abrupt",.1]["strict"]),1)
        self.assertGreater(float(t["mirror","abrupt",.1]["peak_gf_100"]),1.)
        self.assertEqual(int(t["old","smooth",.025]["indication_ok"]),40)
        self.assertEqual(int(t["alternate","smooth",.1]["early"]),21)
        v=rows("feather_touch")
        for i in (0,1,2,6,9,17,20,27,36,43):
            picks=[x for x in v if int(x["device"])==i and
                x["group"] in ("mirror","half_dt","quarter_dt") and float(x["target_gf"])==.1]
            self.assertEqual([int(x["steps"]) for x in picks],[48,96,192])
            self.assertEqual(len(set(x["strict"] for x in picks)),1)
            self.assertLess(np.ptp([float(x["peak_gf"]) for x in picks]),.0044)

    def test_gravity(self):
        t=summary("feather_pose")
        for pose in ("35","100"):
            self.assertEqual(int(t["pose"+pose,"smooth",.1]["full"]),40)
        uncorrected=t["carriage100","smooth",.1]
        self.assertEqual((uncorrected["indication_ok"],uncorrected["hold"]),("40","0"))
        self.assertGreater(float(t["none100","abrupt",.1]["peak_gf_100"]),70.)
        x=a.upright(1,s.SEED)[0]
        v=a.incline(x,-.35,-.35)
        assert v.t.head.level<x.t.head.level
        self.assertAlmostEqual(v.sag*v.t.head.skin,v.t.regulator.zeroed)
        with self.assertRaises(Mismatch):a.incline(v,-.35,-.35)

    def test_same_original_servo(self):
        u=a.upright(1,s.SEED)[0]
        x=s.strategy(u,1,"old",.1)
        vals=np.repeat([0.,.1*GF,-1.],[800,11600,1600])
        baseline=a.r.use(a.s.frames(x.t.head,vals),
                  a.r.signature(x.t,x.other,x.pad,x.reader),48)
        y=a.use(x,vals)[0]
        for key in baseline:np.testing.assert_array_equal(y[key],baseline[key])

    def test_fictitious_contact_word_does_not_change_push(self):
        # An unreachable declaration load changes observer status.
        # The same force and all commands must survive bit for bit.
        u=s.strategy(a.upright(1,s.SEED)[0],1,"mirror",.1)
        v=replace(u,t=replace(u.t,regulator=replace(u.t.regulator,arrival=2.*GF)))
        x,y,_=a.absolute(u)
        b,g,_=a.absolute(v)
        self.assertEqual((x["full"],b["full"],b["declared"]),(1,0,-1))
        for k in ("force","estimate","request","voltage","nose"):
            np.testing.assert_array_equal(y[k],g[k])

    def test_winding_runs(self):
        m=json.loads((EVIDENCE/"wind_drive.json").read_text())
        self.assertEqual(m["source"],digest(Path(z.__file__)))
        self.assertEqual(m["catalog"],digest(EVIDENCE/"windings.csv"))
        self.assertEqual(m["inputs"],a.sources())
        self.assertEqual(m["skipped"],[])
        self.assertEqual(len(m["logs"]),36*8)
        self.assertTrue(all(len(x["signals"])==5 for x in m["logs"]))
        t={(x["name"],x["surface"],float(x["amount"])):x for x in rows("wind_drive_summary")}
        for key,qty in (("LVCM",30),("D63_1500",22),("D66_1500",29),
                         ("D63_1500-map",30),("D66_1500-map",30)):
            self.assertEqual(int(t[key,"smooth",.025]["full"]),qty)
            self.assertEqual(int(t[key,"abrupt",.025]["full"]),0)
        self.assertGreater(float(t["D63_1500-map","abrupt",.025]["peak_gf_100"]),12.4)
        for i in (0,1):
            _,_,model,fit,_=next(x for x in z.cases(i+1,z.SEED,["D63_1500-map"]) if x[1]==i)
            self.assertIsNotNone(fit)
            self.assertEqual(len(model.template),25)
            self.assertEqual(len(model.curve),101)
            self.assertNotAlmostEqual(model.template[8],model.curve[40]/model.curve[50],places=5)
            self.assertAlmostEqual(model.template[12],1.)
