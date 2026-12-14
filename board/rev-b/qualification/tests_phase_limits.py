"""Independent corner arithmetic and corrupted feedback fixtures."""
import unittest

from phase_limits import DIRECTIONS,MPN,trip,evaluate,solve_reference,feasibility,LEGS


class Window(unittest.TestCase):
    def test_inverse(self):
        for sign in DIRECTIONS:
            row=dict(direction=sign,return_shift_mV=-.065,added_uOhm=31.,assumed_rise_C=100.)
            for late in (False,True):
                r=solve_reference(row,60.,late)
                self.assertAlmostEqual(trip(sign,-.065,31.,r=r,edge=1 if late else -1),60.)

    def test_one_resistor_cannot_span_reference_cases(self):
        data=[dict(direction=sign,leg=leg,group=group,path='upper',trial='test',r_ohm=300.,
                 earliest_A=trip(sign,0.,30.,edge=-1),latest_A=trip(sign,0.,30.,edge=1),
                 return_shift_mV=0.,added_uOhm=30.,assumed_rise_C=100.)
              for sign in DIRECTIONS for leg in LEGS for group in ('ideal','nominal_contact')]
        v=next(t for t in feasibility(data) if t['assembly']=='reference' and t['direction']=='both')
        self.assertFalse(v['overlap'])
        self.assertGreater(v['symmetric_error_mV'],0.)
        self.assertLess(v['symmetric_error_mV'],3.)
        for sign in DIRECTIONS:
            case=next(t for t in data if t['direction']==sign)
            for late,q in [(False,60.),(True,72.)]:
                r=solve_reference(case,q,late,v['symmetric_error_mV'])
                if late:
                    self.assertGreaterEqual(r+1.e-7,v['crossing_ohm'])
                else:
                    self.assertLessEqual(r-1.e-7,v['crossing_ohm'])
        data[0]['latest_A']+=.15
        with self.assertRaisesRegex(ValueError,'Inverse'):
            list(feasibility(data))

    def test_nominal(self):
        for k in DIRECTIONS:
            self.assertAlmostEqual(trip(k,0.,0.),(100.e-6*300.+.004)/.0005)
            self.assertAlmostEqual(trip(k,0.,10.),.034/.00051)

    def test_polarities(self):
        # At zero temperature rise the two settings share the resistor,
        # reference and shunt. The negative-going comparison has 1 mV
        # more uncertainty. Positive motor current makes IN negative.
        low=trip('into_motor',0.,0.,delta_C=0.,edge=-1)
        other=trip('from_motor',0.,0.,delta_C=0.,edge=-1)
        self.assertAlmostEqual(low,(.000099*299.7+.004-.003)/.000505)
        self.assertAlmostEqual(other-low,.001/.000505)

    def test_hot(self):
        a=trip('into_motor',-.065,0.,edge=-1)
        self.assertLess(a,60.)
        self.assertGreater(a,59.)
        b=trip('into_motor',-.065,0.,edge=1)
        self.assertGreater(b,72.)
        self.assertGreater(trip('into_motor',-.065,0.,r=316.,edge=-1),a)
        self.assertGreater(trip('into_motor',-.065,0.,r=316.,edge=1),b)

    def test_corrupted(self):
        with self.assertRaises(ValueError):
            trip('from_motor',0.,-550.)
        with self.assertRaises(ValueError):
            trip('into_motor',0.,0.,r=100.)
        self.assertRaises(ValueError,trip,'wrong',0.,0.)
        data=dict(key='AU',ref='R101',mpn=MPN,trial='reference',foil_C=100.,path='upper',added_uOhm=0.,
                  positive_A=68.,negative_A=-67.)
        q=dict(Positive_A=68.,Negative_A=-67.)
        rows=evaluate('AU',[data],q,dict(SH='R101'))
        self.assertEqual(len(rows),20)
        self.assertRaises(ValueError,evaluate,'AU',[dict(data,negative_A=-68.)],q,dict(SH='R101'))
        self.assertRaises(ValueError,evaluate,'BU',[data],q,dict(SH='R101'))


if __name__=='__main__':
    unittest.main()
