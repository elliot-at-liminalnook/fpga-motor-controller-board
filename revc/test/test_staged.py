from collections import Counter
import csv
from dataclasses import replace
import itertools
import unittest
from revc import staged as s,monitor_mux as pins,capture_budget as timer
from revc.held import EVIDENCE,Mismatch


class SplitCheck(unittest.TestCase):
    def test_stimuli(self):
        items=list(s.trials())
        self.assertEqual(len(items),161)
        for t in items:
            self.assertTrue(t.line().startswith(t.trial.run.name+' '))
            self.assertEqual(t.line().split()[-4:],[t.fault,str(t.jitter),str(t.change),t.issue])
        with self.assertRaises(Mismatch):replace(items[0],change=99999).line()

    def test_prearm_and_step(self):
        job=replace(next(s.trials()),phase=.5,interval=3800.,jitter=0.,change=10000)
        self.assertEqual(s.select(job,-32),-32*3800)
        self.assertEqual(s.select(job,1200),1200*3800)
        self.assertEqual(s.select(job,1201)-s.select(job,1200),3838)
        self.assertEqual(s.select(job,1232)-s.select(job,1200),32*3838)
        for v in (3733.01,4000.99):
            j=replace(job,interval=v,change=0,jitter=100.)
            self.assertFalse(3733<=s.select(j,0)-s.select(j,-1)<=4001 and
                             3733*32<=s.select(j,0)-s.select(j,-32)<=4001*32)

    def test_word_crc(self):
        def advance(x):
            for _ in range(8):
                x=((x<<1)^(0x3d65 if x&32768 else 0))&65535
            return x
        low=[advance(j<<8) for j in range(256)]
        high=list(map(advance,low))
        # Linearity reduces a 16-bit report word and running state
        # to their 16-bit XOR. Exhaust this whole input space.
        for v in range(65536):
            self.assertEqual(high[v>>8]^low[v&255],advance(advance(v)))

    def test_biased_unsigned_difference(self):
        # Test inclusivity and wraparound near both timing thresholds.
        for limit in (32*23100,32*8400*32):
            for target in (1,214*3733*32,2566*4001*32,2810*4001*32):
                for gap in (-limit-1,-limit,-1,0,1,limit,limit+1):
                    wrapped=(target+gap+limit-target)&0xffffffff
                    self.assertEqual(wrapped<=2*limit,abs(gap)<=limit)
        self.assertLess(2*1334*8400*32+32*8400*32,2**32)

    def test_capture_overrun_is_separate(self):
        clock=list(s.al.conditions())[9]
        work=[(2068,[(k,853,455,333,939) for k in range(500)])]
        a=timer.schedule(clock,6,work,626,422,4.,32)
        self.assertGreater(min(a[k+'_left'] for k in ('rise','fall','reuse','pulse','current')),0)
        late=timer.schedule(clock,7,[(1680,work[0][1])],626,422,6.,32)
        self.assertGreater(late['fall_late'],0)
        self.assertEqual(late['pulse_late'],0)
        excess=timer.schedule(clock,6,work,626,422,4.,64)
        self.assertGreater(excess['pulse_late'],0)
        self.assertGreater(excess['current_late'],0)

    def test_replay_preserves_overwrite_case(self):
        with (EVIDENCE/'quick-budget.csv').open() as f:checks=list(csv.DictReader(f))
        for delay,late in (('4.0',0),('6.0',4647)):
            rows=[r for r in checks if r['reads']=='64' and r['delay_us']==delay]
            self.assertEqual(sum(int(r['active']) for r in rows),111720)
            for field in ('rise_late','fall_late'):
                self.assertEqual(sum(int(r[field]) for r in rows),late)
            self.assertTrue(all(int(r['pulse_left'])>0 and int(r['current_left'])>0 for r in rows))

    def test_trials_and_edges(self):
        with (EVIDENCE/'staged.csv').open() as f:
            scores=list(csv.DictReader(f))
        self.assertEqual(Counter(x['status'] for x in scores[:112]),Counter(ran=46,caught=66))
        tests={r['issue']:r for r in scores[112:129]}
        self.assertEqual(set(tests),set(s.CHANGES))
        self.assertEqual(tests['first']['first'],'0')
        self.assertEqual(tests['six']['status'],'escaped')
        self.assertEqual(float(tests['shifted']['reason']),4096)
        for name in ('earliest','latest'):
            self.assertEqual(tests[name]['status'],'ran')
        self.assertEqual(sum(r['case']=='reference' and r['status']=='ran' for r in scores),18)

    def test_mux(self):
        small={'CS':(1,3),'CLK':(1,2),'A':(1,2),'B':(3,4)}
        for blocked in (set(),{1},{3}):
            found=list(pins.resolve(small,list(small),blocked))
            direct=[dict(zip(small,row)) for row in itertools.product(*small.values())
                    if len(set(row))==4 and not set(row)&blocked]
            self.assertCountEqual(found,direct)
        with self.assertRaises(Mismatch):list(pins.resolve(small,['CS','CS']))
        with self.assertRaises(Mismatch):list(pins.resolve(small,['CS'],locked={'CS':2}))
        rows=list(pins.cases())
        self.assertEqual(len(rows),18)
        for r in rows:
            if r['setup']=='avoid_boot':
                if r['oscillator']!='internal':self.assertEqual(r['possible'],0)
                elif r['reference']=='A1_0':
                    self.assertEqual(r['possible'],1)
                    self.assertEqual(r['boot_shared'],0)
        self.assertEqual(len(pins.CORE),19)
