"""Independent archive, instrumentation, physics and failure checks. Build first."""
from dataclasses import replace
import csv, gzip, unittest
import numpy as np
from .. import audit as A, integrate as I, station as S, installed as C, rescue as R
from ..team.final2 import evaluate as E


class Joint(unittest.TestCase):
    def test_archive(self):
        results=A.archive()
        self.assertAlmostEqual(results["mean"],.9619972247566909)
        self.assertEqual(results["tasks"][2]["matched"],117)
        with gzip.open(A.HERE/"team/final2/evidence/rows.csv.gz","rt") as f:
            expected={(int(x["device"]),int(x["family"])):x for x in csv.DictReader(f)
                      if x["design"]=="V2_priced" and x["condition"]=="bench"}
        for i in (0,5,17):
            for x in E.score_device((211201216,i,i,"V2_priced","bench")):
                y=expected[i,x["family"]]
                self.assertFalse(x["exception"])
                self.assertEqual(x["success"],int(y["success"]))
                self.assertAlmostEqual(x["peak_N"],float(y["peak_N"]),places=10)

    def test_pairing(self):
        rows=A.read("late")
        for bad in [rows+[rows[0]],[dict(rows[0],exception="error")],
                    [dict(rows[0],trip=1,success=1)],[dict(rows[0],pair=10)],
                    [dict(rows[0],success=float("nan"))]]:
            with self.assertRaises(ValueError):
                A.summarize(bad,[1])
        with self.assertRaises(KeyError):
            A.summarize(rows[1:],[1])
        r=A.comparison(rows,R.H.LATE)
        self.assertEqual(r["protocol"]["status"],"unresolved")
        self.assertEqual(r["protocol"]["tasks"][6]["alternative"],0)
        self.assertEqual(r["survival"]["tasks"][6]["alternative"],82)

    def test_station(self):
        a=I.J.sample(I.J.POP["development"],0)
        b=replace(a,gap=.00167,world=a.world|I.C.STATION_OBJECT|dict(pad=.0012))
        p,info=S.own(a)
        q,other=S.own(b)
        self.assertEqual(info,other)
        self.assertEqual(p.law,q.law)
        self.assertNotEqual(S.own(I.J.sample(I.SEED,0))[1],info)
        for val in [0.,np.nan,-2.,1e6]:
            with self.assertRaises(ValueError):
                S.gain(0.,val)

    def test_corrupt_fit(self):
        p=I.unit(0,I.J.POP["development"])[0][1]
        self.assertGreater(abs(I.B.engine(p,3).rx_ff).max(),1.e-5)
        for fault in [2,4]:
            y=I.B.engine(p.modify(law=dict(rx_fault=fault,rx_fault_k=1.)),3)
            self.assertEqual(y.rx_off.max(),1.)
            self.assertEqual(abs(y.rx_ff).max(),0.)
            self.assertTrue(np.isfinite(y.actual).all())

    def test_force_balance_and_travel(self):
        x=R.diagnostic(1)[0]
        self.assertLess(x["impulse_Ns"],1.e-10)
        self.assertLess(x["balance_J"],1.e-9)
        self.assertLess(abs(x["slide_mm"]-x["refined_slide_mm"]),.001)
        self.assertGreater(x["travel_mm"],8.)
        self.assertFalse(R.P.valid(x))
        self.assertEqual(x["no_shear_height_mm"],0.)

    def test_mesh_counterexample(self):
        p=R.reconstitute(85)
        def distance(n):
            return R.P.health(R.event(p,85,refine=n))["slide_mm"]
        coarse,fine,finer=[distance(i) for i in (1,4,16)]
        self.assertGreater(coarse-fine,.60)
        self.assertLess(abs(fine-finer),.04)

    def test_installed(self):
        d=C.prices()
        self.assertEqual(d["gain"],13.8125)
        self.assertAlmostEqual(d["dynamic"]["parts"]["station"],6650/80)
        self.assertAlmostEqual(d["static"]["parts"]["station"],265.06/80)
        self.assertGreater(d["static"]["total"],d["pressure"]["total"])
        self.assertGreater(d["pressure"]["total"],150.)

    def test_span_and_cost_boundaries(self):
        # Make the reference fixture unusable. The no-gain branch must
        # make the entire selection using only its own instrument.
        from unittest.mock import patch
        with patch.object(S,"observations",side_effect=ValueError("fixture unavailable")):
            p,info=S.own(I.J.sample(I.SEED,1),unscaled=True)
            self.assertEqual(info["gain"],1.)
            self.assertEqual(p.law["load_scale"],1.)
        self.assertAlmostEqual(C.personal(2)["checkout"],698.2703)
        self.assertGreater(C.personal(8)["each"],C.prices()["shared_parts"]["total"])

    def test_span_completeness(self):
        for s in ("tight","mounted","wide"):
            d=A.contrasts("span","personal",s)
            self.assertEqual(set(d),{"personal","network","nominal"})
            for k in (3,5):
                for arm in d.values():
                    r=arm[k]
                    self.assertEqual(r["success"]-d["personal"][k]["success"],r["wins"]-r["losses"])
