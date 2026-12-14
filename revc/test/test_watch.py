from dataclasses import replace
import unittest
from revc.watch import Case,Power,Job,TEMPLATE,parse,compare
from revc.held import Mismatch


class WatchTests(unittest.TestCase):
    def setUp(self):
        self.c=Case(Power('x'),Job('j'),span=1,paths=(TEMPLATE,))
        self.wave='H j candidate 64.9 62.1 3 0.632 100 0'
        self.errors=[f'F j candidate 0 {j} {a} {v} 62 71 11 222 10 11 61 70 1 9'
                     for j in (0,434,906,1417) for a in range(2) for v in range(1,7)]
        self.traces='\n'.join([self.wave,*self.errors])

    def test_exact_matrix(self):
        h,f=parse([self.c],self.traces)
        self.assertEqual(len(f['j','candidate']),48)
        self.assertEqual(h['j','candidate']['needed_A'],64.9)
        for x in [self.traces+'\n'+self.wave, self.traces+'\n'+self.errors[0],
                  self.traces.replace(self.errors[-1],''), self.traces.replace('64.9','nan'),
                  self.traces.replace('F j','F wrong'), self.traces.replace(' 6 62 ',' 7 62 ')]:
            with self.assertRaises(Mismatch): parse([self.c],x)

    def test_different_failures(self):
        def run(raw): return compare([self.c],raw)[0][0]
        r=run(self.traces)
        self.assertFalse(r['early_conflict'])
        self.assertEqual(r['above_72'],0)
        self.assertTrue(run(self.traces.replace('64.9','65.1'))['early_conflict'])
        self.assertEqual(run(self.traces.replace(' 71 ',' 73 '))['above_72'],48)
        with self.assertRaises(Mismatch):
            run(self.traces.replace(' 222 10 ',' -1 -1 ',1))
        with self.assertRaises(Mismatch):
            run(self.traces.replace(' 222 10 ',' 55 10 ',1))

    def test_disconnected_detector_must_escape(self):
        c=replace(self.c,paths=(replace(TEMPLATE,missing=True),))
        with self.assertRaises(Mismatch): compare([c],self.traces)
        r=compare([c],self.traces.replace(' 222 10 ',' -1 -1 '))[0][0]
        self.assertEqual(r['missed'],48)
        self.assertEqual(r['early_conflict'],'')

    def test_waveform_match(self):
        from revc.watch import matched
        wave=[];duty=[]
        for v,c,d in [('m2','reference','low_voltage'),('m2','reduced','late_55'),
                      ('m2','charged','late_60'),('m3','charged','late_60'),('m5','charged','late_60')]:
            profile=dict(variant=v,V=50.,kHz=int(v[1])*20)
            wave.append(dict(**profile,job=c,demand_A=60.,L_uH=8.8,healthy_peak_A=62.))
            for a in 'AB':
                duty.append(dict(**profile,case=d,axis=a,result='continued',uH=8.8,target_A=60.,
                                 max_phase_A=62. if a=='B' else 61.))
        self.assertEqual(len(matched(wave,duty)),5)
        for flaw in [dict(max_phase_A=62.1),dict(V=51.),dict(result='stopped'),dict(axis='A')]:
            with self.assertRaises(Mismatch): matched(wave,duty[:-1]+[dict(duty[-1],**flaw)])
