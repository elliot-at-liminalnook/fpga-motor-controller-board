"""Timing arithmetic and separation of stress, fault and scored motion."""
from dataclasses import replace
import unittest
from revc import joined as j,earlier,reach
from revc.held import Mismatch


class Combined(unittest.TestCase):
    def test_identity(self):
        group=list(j.trials())
        challenge=list(reach.cases())
        names=[t.line().split()[0] for t in group+challenge]
        self.assertEqual(len(set(names)),len(group)+len(challenge))
        self.assertEqual(len(group),244)
        self.assertEqual(len(challenge),212)
        self.assertEqual({t.stream.last for t in group},{5632,5916,6120})
        self.assertEqual({t.last for t in earlier.cases()},{6120})

    def test_time_margin(self):
        # First conversion at processor clock 32, then four more at
        # intervals of 1400 clocks. One group was in the previous frame.
        t=j.Trial(j.setup('H',3,8,'zero',1.,38.,'example'))
        self.assertEqual(t.stream.last,32+4*1400)
        self.assertEqual(earlier.margin(2108,1250,1100,last=t.stream.last),
                         8400-300-5632-256-1100)
        self.assertEqual(earlier.margin(2108,3700,1100,100,t.stream.last),
                         8400-300-2108-256-3700-1100-100)
        with self.assertRaises(Mismatch):replace(t,counts=241).line()
        with self.assertRaises(Mismatch):replace(t,event='silently accept').line()
        with self.assertRaises(Mismatch):replace(t,acceleration=-.1).line()

    def test_hold_is_the_only_change(self):
        trials=[x for x in reach.cases() if x.analog.run.label.endswith('_zero_4.0_45.0_trimmed')]
        for k in (3,5):
            one={x.analog.run.label.split('_')[0]:x for x in trials if x.analog.run.carrier==k}
            first=one['base'].analog
            control=one['live'].analog
            self.assertEqual(replace(first,run=replace(first.run,label=control.run.label),mode=0),control)
            self.assertEqual(first.run.frames,247)
            self.assertEqual(first.run.tail_n,47)
            self.assertAlmostEqual(first.run.speed,47.744569,places=5)

    def test_constant_reference(self):
        # The fresh trial's ADC midpoint should be aligned with the held
        # sensor schedule. Test gain/offset and shifted windows separately.
        for n,d,y in [(3,8,2108),(5,9,2112),(3,'spread',2496)]:
            t=j.setup('H',n,d,'neg',1.,45.,'sample')
            r=t.run
            self.assertEqual(round(4200-r.shift-r.lag*.168),y)
            self.assertAlmostEqual(t.scale,.0165)
            self.assertEqual(t.offset,0.)
            self.assertEqual(t.other_offset,0.)
