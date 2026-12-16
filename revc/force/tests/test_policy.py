"""Retention tests for independent motion intent and its failure envelope."""
import csv
import ctypes as ct
import json
import math
from pathlib import Path
import subprocess
import tempfile
import unittest

from revc.held import Mismatch,digest
from ..policy import WATCH,Check,routed_arm
from ..policy_gate import stimulus
from .. import EVIDENCE


U,I,F=ct.c_uint,ct.c_int,ct.c_float


def fields(*groups):
    return [(k,t) for keys,t in groups for k in keys.split()]


class Plan(ct.Structure):
    _fields_=fields(("session key length duration cruise reaction progress contact",U),
              ("distance retreat frequency limit a b d gh ge",F))


class Delivery(ct.Structure):
    _fields_=fields(("session key slot expires presence joint hand h e force",U))


class History(ct.Structure):
    _fields_=fields(("slot cause at cursor",U),("h e hold_h hold_e",I),("vh ve",F),
                    ("past",I*8),("goal",F*8))


class Result(ct.Structure):
    _fields_=fields(("stop retreat through",U),("h e",I),("qh qe ih ie",F))


def rules(contact=2):
    return Plan(784,342,390,300,0,contact,0,40,.0536,.003,12.,40.,
             .349968752,.064635392,.031246336,9.50827678976,1.5885203936)


def reading(k,h=0,e=0,force=0):
    return Delivery(784,342,k,min(390,k+2),31,k,k+1,h%65536,e%65536,force)


def evidence(name):
    return list(csv.DictReader((EVIDENCE/name).read_text().splitlines()))


class TestPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        obj=Path(cls.tmp.name)/"test.so"
        subprocess.run(["gcc","-O2","-std=c11","-Wall","-Wextra","-Werror","-fPIC","-shared",
            "-ffp-contract=off",str(WATCH/"policy.c"),"-o",str(obj)],check=True)
        cls.eval=ct.CDLL(str(obj)).evaluate_policy
        cls.eval.argtypes=[ct.POINTER(item) for item in (Plan,Delivery,History,Result)]
        cls.eval.restype=None

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_first_lift_and_analytic_delta(self):
        p=rules()
        m=History()
        y=Result()
        self.eval(p,reading(0),m,y)
        self.assertEqual((y.h,y.e,y.through),(0,0,10))
        self.eval(p,reading(1),m,y)
        self.assertEqual((y.h,y.e,y.through),(101,81,20))
        unit=math.tau/65536.
        self.assertAlmostEqual(y.ih,9.50827678976/(.08*12*16),places=6)
        self.eval(p,reading(2,1),m,y)
        # A one-code joint change produces both apparent speed and position.
        w=math.tau*12
        dv=unit*(1.-math.exp(-math.tau*75*.0005))/.0005
        extra=unit*w*w+1.8*w*dv
        torque=9.50827678976-extra*.349968752
        self.assertGreater(torque,0.)
        amps=torque*(1.-.1*unit/.001)/(.08*12*8.)
        self.assertAlmostEqual(y.ih,amps,places=6)

    def test_latched_retreat_on_boundary_and_no_lookahead(self):
        p=rules()
        a=History()
        first=Result()
        for k in range(80):self.eval(p,reading(k,min(135,4*k),min(61,2*k)),a,first)
        b=History.from_buffer_copy(a)
        late=Result()
        self.eval(p,reading(80,135,61,40),a,first)
        self.eval(p,reading(80,135,61,39),b,late)
        self.assertEqual((first.retreat,late.retreat),(81,0))
        self.assertNotEqual(first.h,late.h)
        self.assertAlmostEqual(first.qh,135*math.tau/65536.-.003/.48,places=7)
        self.eval(p,reading(81,140,61,0),a,first)
        self.assertEqual(first.retreat,81)
        self.assertAlmostEqual(first.qh,135*math.tau/65536.-.003/.48,places=7)

    def test_lost_session_cannot_be_reopened_by_a_good_command(self):
        for key,value in [("session",785),("key",123),("presence",23),("slot",2),
                          ("joint",3),("hand",0),("expires",1),("expires",6),
                          ("h",65536),("e",1650),("force",1001)]:
            p,m,y=rules(),History(),Result()
            self.eval(p,reading(0),m,y)
            damaged=reading(1)
            setattr(damaged,key,value)
            self.eval(p,damaged,m,y)
            self.assertTrue(y.stop)
            self.eval(p,reading(1),m,y)
            self.assertTrue(y.stop)
            self.assertEqual((y.through,y.h,y.e,m.slot),(0,0,0,1))

    def test_unsupported_paths_and_invalid_motion(self):
        for t in [routed_arm.Run("off",law=1),routed_arm.Run("other",band=.003)]:
            with self.assertRaises(Mismatch):Check(t).contract()
        for key,v in [("limit",61.),("frequency",float("nan")),("d",-1.),("cruise",75),
                      ("distance",1.5),("retreat",float("inf"))]:
            p,m,y=rules(),History(),Result()
            setattr(p,key,v)
            self.eval(p,reading(0),m,y)
            self.assertEqual(y.stop,1)

    def test_replay_never_hides_an_earlier_stop(self):
        receipt=json.loads((EVIDENCE/"policy_replay.json").read_text())
        self.assertEqual([receipt["total"][k] for k in ("full_ms","incompatible_ms","event")],
                         [22626,20849,46])
        rows=evidence("policy_replay.csv")
        self.assertEqual(sum(int(d["command_disagreements"]) for d in rows),7110)
        for d in rows:
            first=int(d["first_disagreement"])
            if first>=0:self.assertGreater(first,int(d["veto_at"]))
        self.assertEqual(len(list(stimulus())),21958)
        check=json.loads((EVIDENCE/"policy_exec.json").read_text())
        self.assertEqual(check["design"]["files"]["policy.c"],digest(WATCH/"policy.c"))

    def test_the_same_withdrawal_needs_an_observation(self):
        rows={d["case"]:d for d in evidence("policy_fault.csv")}
        clear=rows["air_retreat_2790_1"]
        genuine=rows["wall_ok_2790_1"]
        for key in ("H_code","arm_code","commanded_h","commanded_e"):
            self.assertEqual(clear[key],genuine[key])
        self.assertEqual((clear["bad"],genuine["bad"]),("2790","-1"))
        self.assertEqual(clear["cause"],str(64+64*256))
        self.assertEqual(rows["air_copy_2790_1"]["bad"],"-1")
        self.assertEqual(rows["air_low_2790_1"]["bad"],"-1")
        self.assertEqual(rows["air_reverse_2790_1"]["bad"],"2790")
        self.assertEqual(rows["air_shared_fake_2790_1"]["bad"],"-1")
        self.assertEqual(rows["wall_both_blind_2790_1"]["bad"],"-1")
        self.assertEqual(rows["air_bad_crc_2790_1"]["cause"],"8")
        self.assertGreater(float(rows["wall_blind_2790_1"]["peak_N"]),float(genuine["peak_N"]))

    def test_compatibility_up_to_joint_cut(self):
        source=evidence("policy_replay.csv")
        self.assertEqual(len(source),82)
        by_name={d["case"]:int(d["veto_at"]) if int(d["veto_at"])>=0 else int(d["frames"])
                 for d in source}
        total=events=one=0
        for d in evidence("policy_words.csv"):
            count=min(10,by_name[d["case"]]-10*int(d["slot"]))
            if count<=0:continue
            self.assertEqual((d["bad_h"],d["bad_e"],d["denied"]),("0","0","0"))
            for k in "he":
                signed=int(d["actual_"+k])
                diff=abs(int(d["code_"+k])-signed)
                self.assertLessEqual(diff,1)
                one+=diff*count
                if int(d["slot"])+1==int(d["retreat"]):
                    self.assertEqual(prev["case"],d["case"])
                    self.assertLess(int(prev["actual_"+k])*signed,0)
                    events+=1
            prev=d
            total+=2*count
        self.assertEqual((events,total,one),(46,438196,321))

    def test_observation_continues_after_disabled(self):
        tail={(d["case"],int(d["duration_ms"])):d for d in evidence("policy_rest.csv")}
        self.assertEqual(len(tail),48)
        def drop(model,t=500):
            return float(tail[model+"_retreat_2790_1",t]["drop_mm"])
        self.assertLess(abs(drop("air")-drop("refine")),.003)
        self.assertGreater(drop("commute"),2*drop("air"))
        self.assertGreater(drop("slow",300)-drop("slow",120),32.)
        self.assertGreater(drop("none"),400.)
        self.assertEqual(float(tail["none_retreat_2790_1",500]["brake_J"]),0.)
        self.assertLess(max(float(d["balance_J"]) for d in tail.values()),1.e-9)
