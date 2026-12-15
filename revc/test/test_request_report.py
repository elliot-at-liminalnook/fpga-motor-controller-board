import random
import unittest
from revc import request_report as r,request_budget as cost,intent_budget as i


class TraceCheck(unittest.TestCase):
    def test_error_detection(self):
        result=r.geometry()
        self.assertEqual((result['single_and_pair'],result['triples']),(8256,341376))
        alias=int(result['alias'],16)
        self.assertEqual(r.syndrome(alias),0)
        self.assertEqual(alias.bit_count(),6)
        secondary=int(result['secondary'],16)
        self.assertEqual(secondary.bit_count(),6)
        self.assertEqual(r.syndrome(secondary),0)
        self.assertEqual((secondary>>32)&4095,4)
        self.assertEqual((secondary>>44)&4095,1)
        for j in result['flips']:self.assertNotEqual(r.syndrome(alias^(1<<j)),0)
        self.assertEqual((alias>>56)&((1<<56)-1),0)
        self.assertNotEqual((alias>>32)&4095,0)

    def test_quantization(self):
        # Independent endpoint rounding, step interpolation and conversion
        # to microamps can disagree by one eighth-code unit.
        rng=random.Random(0x3216)
        for motor in r.d.SPACING:
            step=r.d.SPACING[motor]
            scale=r.d.SCALE[motor]
            largest=0
            for _ in range(5000):
                a=rng.uniform(-9000.,9000.)
                b=a+rng.uniform(-2000.,2000.)
                k=rng.randrange(20)
                ax=round(a*step*scale*1.e6)
                bx=round(b*step*scale*1.e6)
                demand=round((ax+(bx-ax)*k/20)/scale)
                reported=round(demand/(step*1.e6))
                expected=r.d.io.interpolate(round(a),round(b))[k]
                largest=max(largest,abs(reported-expected))
            self.assertEqual(largest,1)

    def test_report_timing(self):
        w=i.Work(548,608,382,1131,62,2912,224)
        s=cost.t.STRESS[2]
        self.assertEqual(cost.allowed(),(949,963))
        nominal=cost.calculate(w,s,96,True,4.,0)
        self.assertEqual(nominal['arrival'],51)
        self.assertEqual(nominal['decoder'],47)
        self.assertGreaterEqual(nominal['tightest'],0)
        self.assertTrue(cost.calculate(w,s,96,True,4.,47)['fits'])
        self.assertFalse(cost.calculate(w,s,96,True,4.,48)['fits'])
        self.assertFalse(cost.calculate(w,s,96,True,6.,0)['fits'])
        self.assertFalse(cost.calculate(w,s,96,False,4.,0)['fits'])
        self.assertFalse(cost.calculate(w,s,192,True,4.,0)['fits'])
        self.assertTrue(cost.calculate(w,s,128,True,4.,0)['fits'])
