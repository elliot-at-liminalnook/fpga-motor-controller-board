"""Match updates, waveform, phase, sign and scoring windows independently."""
import math
from pathlib import Path
import unittest
import numpy as np

from revc.held import digest,Mismatch
from .. import GF,common_command as c
from .test_ruler import receipt,choose,rows


class HeldCommand(unittest.TestCase):
    def setUp(self):
        self.wave=np.tile(np.repeat(.020*np.sin(2*np.pi*np.arange(40)/40.),10),37)
        self.request=4.+self.wave
        # Mean square difference of two equal 50 Hz tones separated by
        # each of the ten delays, averaged over all 40 command phases.
        self.error=.020/GF*math.sqrt(1.-sum(
            math.cos((2*n+1)*math.pi/400.) for n in range(10))/10.)

    def test_ideal_held_and_moving_average(self):
        self.assertEqual(c.TASK.window,slice(13200,14800))
        np.testing.assert_allclose(c.TASK.draw(14800),self.wave,rtol=0,atol=2.e-15)
        q=c.evaluate(self.request,self.request,self.request)
        self.assertAlmostEqual(q["smooth_gf"],self.error,11)
        self.assertAlmostEqual(q["rms_gf"],0.,12)
        self.assertAlmostEqual(q["gain"],1.,12)
        self.assertAlmostEqual(q["lag_deg"],0.,12)
        # 500 microseconds is 9 degrees at this test frequency.
        signal=4.+GF+.6*np.roll(self.wave,10)
        other=c.evaluate(signal,self.request,self.request)
        self.assertAlmostEqual(other["lag_deg"],9.,9)
        self.assertAlmostEqual(other["bias_gf"],1.,9)
        self.assertAlmostEqual(other["gain"],.6,9)
        self.assertAlmostEqual(other["apparent"],1.,9)
        wrong=4.+c.TONE.draw(14800)
        with self.assertRaises(Mismatch):c.evaluate(wrong,wrong,wrong)
        with self.assertRaises(Mismatch):c.evaluate(self.request,self.request[:-1],self.request)

    def test_a_false_sensor_cannot_raise_delivered_response(self):
        # A matching 50 Hz background appears in all runs. The paired
        # response must vanish even though the positive trace looks ideal.
        def signals(sign):
            return self.request,4.+sign*self.wave,4.+sign*self.wave,np.full(14800,.4)
        group={s:signals(s) for s in (1,-1,0)}
        r,_=c.scored("arm","fixture",100,group)
        self.assertAlmostEqual(r["pair_gain"],0.,12)
        self.assertIsNone(r["pair_lag_deg"])
        self.assertAlmostEqual(r["gain"],1.,12)
        self.assertGreater(r["null_gain"],.998)
        self.assertGreater(r["negative_gf"],2.8)
        group[-1]=group[1]
        with self.assertRaises(Mismatch):c.scored("arm","fixture",100,group)

    def test_all_tasks(self):
        info=receipt("common_command")
        self.assertEqual(info["algorithm"],digest(Path(c.__file__)))
        self.assertEqual(info["inputs"],{Path(v.__file__).name:digest(Path(v.__file__))
                           for v in (c.old,c.h,c.agitation)})
        self.assertEqual(info["raw"],{k:v["trace"] for k,v in receipt("settling")["runs"].items()})
        self.assertEqual(set(info["builds"]),{"fpga","arm"})
        self.assertNotEqual(info["builds"]["fpga"],info["builds"]["arm"])
        collection=rows("common_command")
        self.assertEqual(len(collection),130)
        self.assertEqual(len({r["name"] for r in collection}),len(collection))
        for row,entry in zip(collection,info["series"],strict=True):
            self.assertEqual(entry["name"],row["name"])
            self.assertEqual(set(entry["signals"]),{f"{n}_{feature}" for n in (1,0,-1)
                               for feature in ("requested","delivered","sensed","motor")})
            self.assertAlmostEqual(float(row["input_gf"]),self.error,6)
            worst=max(float(row["rms_gf"]),float(row["negative_gf"]))
            self.assertEqual(int(row["met"]),int(worst<=.25 and row["uninterrupted"]=="1"))
            self.assertLessEqual(abs(float(row["rms_gf"])-float(row["smooth_gf"])),self.error+1.e-7)
            self.assertLessEqual(float(row["rms_gf"]),float(row["peak_gf"])+1.e-7)
        for cpu in ("arm","fpga"):
            locked,=choose("common_command",cpu=cpu,setting="clamp")
            older,=choose("reference",controller=cpu,axis=0,mode="raw",fixture="P",from_ms=720.)
            self.assertAlmostEqual(float(locked["smooth_gf"]),float(older["tracking_rms_gf"]),6)
            self.assertLess(float(locked["pair_gain"]),.001)
            for name in c.STAGES:
                cases=choose("common_command",cpu=cpu,setting=name,refine=1)
                self.assertEqual(sorted(int(row["i"]) for row in cases),list(range(15)))
            fine=choose("common_command",cpu=cpu,setting="calibrated",refine=4)
            self.assertEqual({int(r["i"]) for r in fine},{0,4,8,c.DISPLAY})

    def test_relative_improvements_do_not_prove_processor_ranking(self):
        def get(cpu,mode,grid=1):
            return {int(r["i"]):r for r in choose("common_command",cpu=cpu,setting=mode,refine=grid)}
        fine_shift=[]
        gap=[]
        for cpu in c.JOINTS:
            early=get(cpu,"direct")
            final=get(cpu,"calibrated")
            for k,total in zip(c.STAGES,(0,0,13,15),strict=True):
                self.assertEqual(sum(int(t["met"]) for t in get(cpu,k).values()),total)
            for i,trial in final.items():
                self.assertGreater(float(early[i]["rms_gf"]),5.*float(trial["rms_gf"]))
                self.assertTrue(.9858<float(trial["pair_gain"])<1.0018)
                self.assertLess(float(trial["peak_gf"]),.502)
                self.assertGreater(float(trial["first_gf"]),float(trial["rms_gf"]))
            for i,trial in get(cpu,"calibrated",4).items():
                self.assertEqual(trial["met"],"1")
                fine_shift.append(abs(float(trial["rms_gf"])-float(final[i]["rms_gf"])))
        for i,r in get("arm","calibrated").items():
            gap.append(abs(float(r["rms_gf"])-float(get("fpga","calibrated")[i]["rms_gf"])))
        self.assertLess(max(gap),.00183)
        self.assertLess(max(gap),max(fine_shift))
        self.assertLess(max(fine_shift),.00197)
