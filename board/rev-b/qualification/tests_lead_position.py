"""Prove the lead study can catch unit, net, pose and readback errors."""
from copy import deepcopy
import math
import unittest

from lead_position import bonus,extremes,envelope,observations,read,LIVE,rows
from lead_pose import PHY,choices,check
from lead_review import frames
from lead_options import wider
from lead_plot import flash,mask,pose


class Contacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.part=read(LIVE/'board.json')['U2401']
        cls.specs=read(LIVE/'ti.json')['devices']
        cls.calls=rows(LIVE/'lead-frames.csv')
        cls.catalog=frames(cls.specs,cls.calls)
        cls.case=next(t for t in rows(LIVE/'lead-worst.csv')
                    if t['ref']=='U2401' and t['pin']=='5' and t['model']=='primary' and t['trial']=='study')

    def test_same_outer_projection_at_narrow_and_full_width(self):
        for a,b,t in ((.15,.25,.10),(.24,.39,.10),(.3048,.508,.254)):
            for width in (a,(a+b)*.5,b):
                self.assertAlmostEqual(bonus(a,b,t,width)+width/2,(b+t)/2)
        self.assertAlmostEqual(bonus(.15,.25,.10,.15),.10)
        self.assertAlmostEqual(choices(.1)['lower_frame'],.075)
        for n in (.14,.26,float('nan')):
            with self.assertRaises(ValueError):
                bonus(.15,.25,.10,n)

    def test_special_contacts_separated(self):
        p=self.catalog[self.part['mpn']]
        self.assertEqual(extremes(p,3,25)[0],'assumed wide contact')
        self.assertEqual(extremes(p,6,25)[0],'assumed recessed corner')
        self.assertEqual(extremes(p,25,25)[0],'assumed exposed contact')
        self.assertAlmostEqual(envelope(PHY,6,25,.05).right,-1.10)
        self.assertAlmostEqual(extremes(self.catalog['TPD4E05U06DQAR'],3,10)[1],.35)

    def test_transposed_frame_or_wrong_unit(self):
        for bad in (dict(position_mm='0.010'),dict(min_width_mm='.25'),dict(drawing='A')):
            d=deepcopy(self.calls)
            next(t for t in d if t['package']=='D0008A').update(bad)
            with self.assertRaises(ValueError):
                frames(self.specs,d)
        with self.assertRaises(ValueError):
            frames(self.specs,self.calls[1:])

    def test_rotated_gap_against_independent_calculation(self):
        found=[r for r in check(self.part,5,PHY,.1) if r['trial']=='study' and r['model']=='primary']
        self.assertEqual(len(found),8)
        p=self.case
        angle=math.radians(.5)
        # The uppermost y of the local lead after turning a left-side end.
        y=(.9-.1+.075)*math.cos(angle)-1.40*math.sin(angle)-.05
        self.assertAlmostEqual(float(p['print_gap_mm']),.9+.03-.10-y,8)
        self.assertGreater(float(p['window_gap_mm']),0.)
        self.assertEqual(float(p['common_mm2']),0.)
        self.assertTrue(all(r['common_mm2']>0 for r in check(self.part,5,PHY,.1)
                            if r['trial']=='local20' or r['trial']=='study' and r['model']=='lower_frame'))

    def test_wider_pads_trade_neighbor_margin_for_contact(self):
        d=deepcopy(self.part)
        pins=[i for i in range(1,25) if i%3]
        variant=wider(self.part,pins,.05)
        self.assertEqual(d,self.part)
        spec=self.catalog[self.part['mpn']]
        def gap(p):
            return min(v['other_gap_mm'] for v in observations(p,spec) if v['trial']=='study')
        self.assertGreater(gap(self.part),0.)
        self.assertLess(gap(variant),0.)
        self.assertTrue(all(r['common_mm2']>0. for r in check(variant,5,PHY,.1)
                       if r['trial']=='study' and r['model']=='primary'))

    def test_plot_independent_of_source_pad_size(self):
        p=self.part
        # Top-board location of U2401.5 independently transformed from
        # local (-1.475,+0.9) and the 90° assembly rotation.
        definition=dict(w_mm=.20,h_mm=.45,radius_mm=.05,shape='ROUNDRECT',
                        x_mm=250.90,y_mm=122.475)
        surface=flash(p,definition,.02)
        printed=flash(p,definition,0.)
        self.assertAlmostEqual(printed.centroid.y,.9)
        window=printed.buffer(.025,quad_segs=96)
        result=pose(p,self.case,surface,window,printed)
        self.assertEqual(result['changes'],0)
        # Shift the paste into the missing interval.
        with self.assertRaises(ValueError):
            pose(p,self.case,surface,window,flash(p,dict(definition,x_mm=250.86),0.))
        with self.assertRaises(ValueError):
            mask(p,'0,0 1,1 1,0 0,1 0,0')
        with self.assertRaises(ValueError):
            flash(dict(p,deg=91),definition,.02)


if __name__=='__main__':
    unittest.main()
