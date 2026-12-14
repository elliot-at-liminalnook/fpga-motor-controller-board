"""Manual examples and bad placements for the per-use electrical audit."""
import json
import math
import unittest
from chip_circuits import OUT,assess,rating,review,targets


class ChipCircuits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.board,cls.sheets=[json.loads((OUT/'live'/(tag+'.json')).read_text())
                              for tag in ('board','chip-sources')]
        cls.parts={f['function']:f for f in cls.board.values()}
        cls.targets=targets()

    def point(self,k,**changes):
        f={**self.parts[k],**changes}
        return assess(self.targets[k],f,self.sheets[f['mpn']])

    def test_manual(self):
        # Two 10 kΩ arms at 24 V each when the tap sits at 2.4 V.
        for k in ('IN.V1','IN.V2'):
            r=self.point(k)
            self.assertAlmostEqual(r['trial_V'],24.,places=10)
            self.assertAlmostEqual(r['trial_W'],.0576,places=10)
            self.assertAlmostEqual(r['limit100_W'],.1*55/85,places=10)
            self.assertTrue(105<r['trial_max_ambient_C']<106)
            self.assertIn('check event duration',r['flags'])
        q=self.point('BU.AUXH')
        self.assertAlmostEqual(q['event_W'],289/3900.)
        self.assertEqual(q['limit70_W'],.125)
        self.assertIsNone(self.point('BU.ONH')['trial_W'])
        z=self.point('ETH.SH')
        self.assertIsNone(z['event_V'])
        self.assertEqual(z['stress'],'unverified')
        self.assertAlmostEqual(self.point('CLK.LINE0')['trial_W'],30.e-12*20.e6*3.3**2)

    def test_temperature(self):
        rc=self.sheets[self.parts['SENSA.LIM0']['mpn']]
        self.assertEqual(rating(rc,60),.0625)
        self.assertEqual(rating(rc,70),.0625)
        self.assertAlmostEqual(rating(rc,112.5),.03125)
        self.assertEqual(rating(rc,155),0.)
        with self.assertRaises(ValueError):
            rating(dict(rc,temperature_C=[-55,125]),20)

    def test_wrong_connection(self):
        # A matched part number alone cannot establish circuit function.
        k='BU.AUXL'
        bad=self.point(k,pads=self.parts['BU.AUXH']['pads'])
        self.assertEqual(bad['configuration'],'discrepancy')
        self.assertIn('pin assignment',bad['errors'])
        self.assertEqual(bad['stress'],'unverified')
        wrong=self.point('IN.V3',mpn=self.parts['IN.V1']['mpn'])
        self.assertIn('nominal',wrong['errors'])
        self.assertIn('dielectric',self.point('AU.GXH',mpn=self.parts['DRV.RIP']['mpn'])['errors'])
        self.assertIn('DC class',self.point('DRV.IN0',mpn=self.parts['AU.CDH']['mpn'])['errors'])
        self.assertIn('exclusion',self.point('BU.CFB',dnp=True)['errors'])

    def test_no_silent_skip(self):
        absent={**self.board}
        absent.pop(self.parts['BU.CFB']['ref'])
        with self.assertRaisesRegex(ValueError,'BU.CFB'):
            review(absent,self.sheets)
        with self.assertRaisesRegex(ValueError,'BU.CFB'):
            review({**self.board,'C9999':self.parts['BU.CFB']},self.sheets)

    def test_all(self):
        results=review(self.board,self.sheets)
        self.assertEqual(len(results),854)
        self.assertFalse([(r['ref'],r['errors']) for r in results if r['errors']])


if __name__=='__main__':
    unittest.main()
