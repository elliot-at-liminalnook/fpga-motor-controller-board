"""Independent hand checks and adversarial copies of real component positions."""
from copy import deepcopy
from math import radians,cos,sin
from types import SimpleNamespace
import unittest

from adjacent import Box,TRIAL,distances,lead
from adjacent_other import lands
from adjacent_pose import ADC,PHY,DWN,TVS,BUCK,pose
from adjacent_review import bind,compare
from part_evidence import LIVE,read,rows


class Projections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.board=read(LIVE/'board.json')

    def test_all_codes_and_each_named_pad(self):
        x=SimpleNamespace(parts={r:p for r,p in self.board.items() if not p['board_only'] and
                          p['mpn'] and p['mpn'] not in ('WIRE_6MM2','TEST_PAD')},folder=LIVE)
        a=compare(x)
        self.assertEqual((len(x.spacing),len({p['mpn'] for p in x.parts.values()})),(1131,145))
        self.assertEqual(a['contact_groups'],4014)
        self.assertEqual(a['named_pads'],4028)
        self.assertEqual(x.spacing['R2304']['center'][0]['layer'],'copper')
        self.assertEqual(len(x.spacing['J2401']['center']),14)
        self.assertEqual(len(x.spacing['R101']['center']),2)
        self.assertFalse(a['per_trial']['tight'] or a['per_trial']['local20'])
        self.assertEqual(a['per_trial']['study'],4)
        self.assertIn('U2401',a['simultaneous'])
        self.assertNotIn('U1910',a['simultaneous'])

    def test_missing_pad_or_stale_net(self):
        p={'U2401':self.board['U2401']}
        a=[r for r in rows(LIVE/'adjacent-pins.csv') if r['ref']=='U2401']
        self.assertEqual(len(bind(p,a,[])),1)
        for wrong in (a[:-1],a+[a[-1]],a[:-1]+[dict(a[-1],net='5V')],a[:-1]+[dict(a[-1],gap_mm='nan')]):
            with self.assertRaises(ValueError):
                bind(p,wrong,[])

    def test_wrong_stencil(self):
        p=deepcopy(self.board['Q101'])
        i=next(i for i,q in enumerate(p['pads']) if 'F.Paste' in q['layers'])
        p['pads'].pop(i)
        with self.assertRaises(ValueError):
            lands(p)
        p=deepcopy(self.board['U902'])
        p['pads'][1]['paste_margin_mm']=[.075,.075]
        with self.assertRaises(ValueError):
            list(distances('U902',p,BUCK,None))

    def test_detection_of_shorter_pitch(self):
        p=deepcopy(self.board['U902'])
        initial=list(distances('U902',p,BUCK,None))
        self.assertFalse(any(v['flag'] and v['trial']=='center' for v in initial))
        # Extend the SW opening into the GND foot in this disposable copy.
        p['pads'][6]['xywh'][0]=.18
        revised=list(distances('U902',p,BUCK,None))
        a,=[v for v in revised if v['pin']==2 and v['trial']=='center']
        self.assertTrue(a['flag'])
        self.assertEqual(a['other_net'],'DC_SW33')

    def test_rotation_enclosure_including_asymmetric_leads(self):
        for pack,k,n in ((PHY,24,25),(ADC,3,17),(BUCK,4,8),(DWN,36,36),(TVS,8,10)):
            r,_=lead(pack,k,n,None)
            bound=r.spin(1.)
            for t in range(-100,101):
                s,c=sin(radians(t/100)),cos(radians(t/100))
                for x in (r.left,r.right):
                    for y in (r.top,r.bottom):
                        self.assertTrue(bound.left-1.e-12<=x*c-y*s<=bound.right+1.e-12)
                        self.assertTrue(bound.top-1.e-12<=x*s+y*c<=bound.bottom+1.e-12)
        self.assertAlmostEqual(Box(0.,0.,1.,1.).distance(Box(4.,5.,6.,7.)),5.)

    def test_actual_corner_and_both_interpretations(self):
        def example(which,extra):
            return list(pose(self.board['U2401'],PHY,6,5,TRIAL['study'],1,which,extra))[-1]
        self.assertGreater(example('edge',True)['gap_common_mm'],.017)
        self.assertGreater(example('metal',False)['gap_common_mm'],.017)
        result=example('metal',True)
        self.assertGreater(result['own_common_mm2'],.007)
        self.assertGreater(result['other_common_mm2'],.004)
        self.assertEqual((result['net'],result['other_net']),('PHY_3V3','POR_OK'))

    def test_branch_supply_and_adc_are_different_hazards(self):
        p=self.board['U103']
        t=list(pose(p,DWN,6,5,TRIAL['loose'],1,'edge',True))[-1]
        self.assertGreater(t['other_common_mm2'],.020)
        self.assertGreater(t['own_common_mm2'],.080)
        self.assertEqual(t['other_net'],'GND')
        p=self.board['U1910']
        t=next(pose(p,ADC,7,17,TRIAL['loose'],1,'edge',False))
        self.assertGreater(t['other_land_mm2'],.0018)
        self.assertEqual(t['other_paste_mm2'],0.)

    def test_shunt_pickups_and_mask_count(self):
        p=deepcopy(self.board['R101'])
        # Adding paste over a Kelvin takeoff changes the predicted contact.
        p['pads'][2]['layers'].append('F.Paste')
        p['pads'][2]['paste_margin_mm']=[0.,0.]
        with self.assertRaises(ValueError):
            lands(p)


if __name__=='__main__':
    unittest.main()
