import unittest

from ..lab import rating as r


class Rating(unittest.TestCase):
    def test_cycles_and_edges_distinct(self):
        self.assertEqual(r.rpm(50.),6000)
        self.assertEqual(r.limitations('light',50.,0.),(False,False))
        self.assertEqual(r.limitations('poll',50.,0.),(True,False))
        self.assertEqual(r.limitations('poll',30.,250001.),(False,True))
        self.assertEqual(r.limitations('OA',100.,250000.),(False,False))
        self.assertEqual(r.limitations('core',101.,0.),(False,True))

    def test_exclusions_partition(self):
        r.run()
        totals={t['group']:t for t in r.rows('rating-groups') if t['reader']=='all'}
        for group,counts in [('logic-streams',(96,0,2,9,85,0,0)),('travel-drive',(780,17,15,36,712,1,0))]:
            row=totals[group]
            self.assertEqual(tuple(int(row[k]) for k in
                'events premature optical speed inside initial_late late'.split()),counts)
