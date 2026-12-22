"""Period tracking without a common electrical veto or a new restart path."""
from .test_hot import rows,match,np,unittest
from .test_feed import chosen,number
from ..lab import slip_clock as sim
from ..lab import pacing


class Pacing(unittest.TestCase):
    def test_against_integer_edges(self):
        match('pacing_fit','slip_clock','pace_verify')
        allrows=rows('slip_clock-cases')
        for kind in ('fixed','track'):
            found=chosen(allrows,mode=kind)
            tests=list(sim.tests(kind))
            self.assertEqual(len(found),len(tests))
            for run,t in zip(found,tests,strict=True):
                self.assertEqual(t.group,run['group'])
                if t.group!='fixed_rate':continue
                # Time to lose a count window. No repeated rounding.
                relative=400*(t.oscillator-t.motor)/(1000000+t.motor)
                if kind=='fixed' and relative:
                    k=next(j for j in range(420) if abs(round(j*relative))>6)
                    self.assertEqual(int(run['off']),k)
                else:self.assertEqual(int(run['off']),-1)
        self.assertEqual(number(allrows,group='sweep',off=-1),24)
        self.assertEqual(number(allrows,histories=200),2)
        self.assertEqual(number(allrows,group='excess',why=32768),4)

    def test_timeout_does_not_wait_for_a_late_frame(self):
        items=rows('slip_clock-cases')
        self.assertEqual(number(items,bad='twice',delay=17),2)
        self.assertEqual(number(items,bad='lost',delay=19),2)
        self.assertEqual(number(items,bad='packet',delay=318),2)
        self.assertEqual(number(items,bad='stop',delay=0),2)
        self.assertEqual(number(items,bad='hard',delay=193),2)
        gap=[int(x['delay'])-32 for x in items if x['bad'] in ('end','high')]
        self.assertEqual(len(gap),5)
        self.assertEqual(max(gap),47992)
        self.assertLess(max(gap)/23.9976,2000.)

    def test_no_duplicated_edits_or_muted_recorder_check(self):
        with self.assertRaises(ValueError):pacing.change('xx',[('x','y')])
        with self.assertRaises(ValueError):pacing.change('z',[('x','y')])
        with self.assertRaises(ValueError):sim.model(sim.Track('bad',0,0,trim=100),'track')
        fits=rows('pacing-fit')
        self.assertEqual(number(fits,chip='up5k',screen=1),3)
        self.assertEqual(number(fits,chip='up5k',setup_proxy=0),2)
        self.assertEqual(number(rows('pace_verify-pins'),setup=1,verified_hold=0),6)
        self.assertEqual(number(rows('pace_verify-proof'),result='FAIL',expected='FAIL'),2)
        self.assertEqual(number(rows('pace_verify-proof'),result='PASS',expected='PASS'),2)
