"""Moving finger comparison, signal matching, cost and failed cases."""
import math
from pathlib import Path
import subprocess
import unittest
from revc import native
from revc.held import digest, Mismatch
from .. import HERE,level_study as s,level_cost as cost,leveling as stage
from .test_ruler import rows,receipt,choose
from .test_turning import data_check


class Balance(unittest.TestCase):
    def test_independent_signs_and_work(self):
        exe,_=native.compile_native("tilt",HERE/"tests/leveling.cpp",[stage.HEADER])
        subprocess.run([str(exe)],timeout=10,check=True)
        for o in (stage.Option(observation="wrong"),stage.Option(delay=101),
                  stage.Option(polarity=0),stage.Option(error=-.2)):
            with self.assertRaises(Mismatch):stage.generate(None,None,o)

    def test_same_budget_scope(self):
        proof=receipt("level_cost")
        self.assertEqual(proof["inputs"]["script"],digest(Path(cost.__file__)))
        self.assertEqual(proof["kits"],cost.KITS)
        parts=rows("level_bill")
        table=rows("level_cost")
        self.assertEqual(len(table),6*len(cost.KITS))
        for row in table:
            count=int(row["pairs"])
            kit=cost.KITS[row["case"]]
            chosen=[line for line in parts if line["kit"] in kit]
            money=mass=work=0.
            for line in chosen:
                scale={"budget":float(row["budget_scale"]),"proxy":float(row["budget_scale"]),
                        "yen":1./150.}.get(line["source"],1.)
                money+=float(line["pack_amount"])*scale*math.ceil(float(line["use"])*count/float(line["lot"]))/count
                work+=float(line["minutes"])*float(row["rate_USD_h"])/60.
                mass+=float(line["grams"])
            self.assertAlmostEqual(money,float(row["materials_USD"]),4)
            self.assertAlmostEqual(work,float(row["work_USD"]),4)
            self.assertAlmostEqual(money+work+float(row["pair_USD"]),float(row["allocated_USD"]),4)
            self.assertAlmostEqual(mass+float(row["pair_g"]),float(row["total_g"]),4)
        with self.assertRaises(Mismatch):cost.estimate("marked",cost.shop.Rates(lot=3))

    def test_matched_pairs_and_veto(self):
        ref=s.frames()
        report=receipt("level")
        results=rows("level")
        logs=report.pop("items")
        self.assertEqual(report,s.sources())
        k=0
        for part,pose,grid,place,choices in s.plans():
            key=s.case_key(part,pose,grid,place)
            previous,signals=ref[key]
            prefix=logs[k]["prefix"]
            self.assertEqual(signals,logs[k]["signals"][:8])
            self.assertEqual(previous["individual_gf"],results[k]["individual_gf"])
            for name in choices:
                row,log=results[k],logs[k]
                self.assertEqual(name,row["law"])
                self.assertEqual(key,(*s.f.index_of(row),int(row["refine"]),row["body"]))
                self.assertEqual(len(log["parameters"]["values"]),len(stage.SPEC))
                if row["failure"]:
                    self.assertEqual(row["failure"],"angle outside study")
                    self.assertEqual(log["failure"],row["failure"])
                    self.assertEqual(name,"backwards")
                    self.assertEqual((row["domain"],row["complete"],row["individual_gf"]),("0","0",""))
                    self.assertNotIn("signals",log)
                    k+=1
                    continue
                self.assertEqual(log["prefix"],prefix)
                self.assertEqual(len(log["signals"]),10)
                self.assertEqual(bool(int(row["reason"])),int(row["stop"])>=0)
                self.assertLess(float(row["error_pJ"]),10.)
                if int(row["stop"])>=0:
                    self.assertEqual(row["ok"],"0")
                    self.assertGreaterEqual(int(row["stop"]),int(row["unlock"]))
                if row["complete"]=="1":
                    self.assertLess(float(row["peak_A"]),.62)
                    self.assertLess(float(row["slide_mm"]),1.12)
                    self.assertLess(float(row["rate_mm_s"]),35.)
                data_check(self,row)
                k+=1
        self.assertEqual((k,len(results),len(logs)),(656,656,656))
        self.assertEqual(len(choose("level",law="locked")),104)
        for row in choose("level",law="blackout"):
            self.assertEqual((row["powered"],row["complete"]),("0","0"))
        blind,=choose("level",law="blind_flow",seed=6479483,index=34)
        self.assertEqual((blind["stop"],blind["step"],blind["complete"]),("-1","1","0"))
        self.assertGreater(float(blind["individual_gf"]),.25)
        bad,=choose("level",law="backwards",seed=6479483,index=34)
        self.assertEqual(bad["reason"],"8")
        self.assertGreater(float(bad["peak_A"]),.62)

    def test_refinement_and_regressions(self):
        results=rows("level")
        key=lambda q:tuple(q[k] for k in ("seed","index","strategy","body","law"))
        coarse={key(q):q for q in results if q["refine"]=="1"}
        fine={key(q):q for q in results if q["refine"]=="4"}
        self.assertEqual(len(fine.keys() & coarse.keys()),32)
        self.assertEqual(len(fine.keys()-coarse.keys()),8)
        for k in fine.keys()&coarse.keys():
            for field in ("step","complete","held","ok","domain"):
                self.assertEqual(coarse[k][field],fine[k][field])
            self.assertLess(abs(float(coarse[k]["individual_gf"])-float(fine[k]["individual_gf"])),.015)
        for k in fine.keys()-coarse.keys():
            self.assertEqual(k[-2],"right")
            self.assertIn(k[-1],("live","copper"))
        for tag in ("lost","confused","blackout","backwards","missed","original"):
            q=choose("level",law=tag)
            self.assertEqual(len(q),4)
            self.assertEqual({z["complete"] for z in q},{"0"})
        for q in choose("level",law="lost"):
            self.assertTrue(int(q["reason"]) & 2)
        for q in choose("level",law="blind_flow"):
            self.assertEqual(q["reason"],"0")
        self.assertEqual(sum(q["domain"]=="0" for q in results),2)
        self.assertEqual(sum(bool(q["failure"]) for q in results),1)
