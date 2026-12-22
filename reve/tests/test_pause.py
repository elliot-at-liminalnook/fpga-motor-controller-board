"""Preserve problems masked by the original assumption about timing."""
from .test_hot import match,rows,unittest
from .test_feed import chosen,number
from ..lab import skew as s


class Pause(unittest.TestCase):
    def test_every_case(self):
        match('pause','skew')
        self.assertEqual(len(rows('pause-grid')),216)
        self.assertEqual(number(rows('pause-costs'),ok=1),3)
        self.assertEqual(number(rows('pause-costs'),target=1),0)
        self.assertEqual(number(rows('pause-stress'),step=50.0,inside=1),84)
        self.assertEqual(len(list(s.study())),304)
        self.assertEqual(number(rows('skew-attempts'),completed=1),304)

    def test_timing_changes_the_winner(self):
        x=chosen(rows('skew-grid'),step=50.0)
        self.assertEqual(len(x),288)
        for v in x:
            self.assertAlmostEqual(float(v['gap']),int(v['cycles'])/.48+float(v['skew_ns']),places=4)
        early=chosen(x,cycles=29)
        self.assertEqual(number(early,issues='output'),65)
        self.assertEqual(number(early,label='nominal',issues='output'),17)
        late=chosen(x,cycles=36)
        self.assertEqual(number(late,inside=1),144)
        self.assertAlmostEqual(min(float(t['pin_min_V']) for t in late),-.272792,places=5)

    def test_more_than_one_solver(self):
        for key,n in [('pause',42),('skew',16)]:
            pairs=rows(key+'-pairs')
            self.assertEqual(number(pairs,violations=''),n)
            self.assertLess(max(float(t['pin_min_V'])for t in pairs),.00012)
