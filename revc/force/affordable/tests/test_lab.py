import unittest
import numpy as np
from .. import lab,prototype as p,electrics as e,jobs
from ... import finger


class Bench(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=jobs.sample(jobs.POP["train"],9)

    def test_original(self):
        for case in (1,5):
            baseline=jobs.original(self.a,case)
            new=lab.engine(lab.reference(self.a),case)
            for key in ("actual","sensed","estimated","peak","finger","q","amps","heat",
                        "source","work","loss","energy","max_amp","digital"):
                np.testing.assert_array_equal(new[key],baseline[key])

    def test_negative(self):
        q=lab.reference(self.a)
        u=self.a.inputs(1)
        u[1,0]=np.nan
        with self.assertRaisesRegex(ValueError,"invalid input"):
            lab.run(q,u)

    def test_pulse(self):
        for motor in ("micro","hpcb"):
            slow=e.validate(self.a,motor,1,.25)
            fast=e.validate(self.a,motor,4,.25,2)
            self.assertGreater(slow["peak_A"],fast["peak_A"])
            self.assertGreater(slow["copper_W"],fast["copper_W"])
            self.assertAlmostEqual(slow["mean_A"],fast["mean_A"])

    def test_moving(self):
        for motor in ("micro","hpcb","gm28"):
            b=p.configuration(self.a,motor)
            y=p.pulse(b,.2)
            self.assertGreater(abs(y.x[-1]),.00001)
            self.assertLess(np.max(abs(finger.balance(y))),2e-7)
            finer=p.pulse(b.modify(world=dict(refine=3)),.2)
            self.assertLess(abs(y.x[-1]-finer.x[-1]),.000003)

    def test_current_cut(self):
        b=p.configuration(self.a,"hpcb").modify(rig={"threshold":.22})
        y=p.pulse(b,.7)
        self.assertEqual(y.digital[-1],1)
        self.assertAlmostEqual(y.q[-1],0.,places=5)
