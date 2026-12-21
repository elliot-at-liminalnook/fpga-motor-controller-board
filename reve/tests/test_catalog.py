import unittest
from reve.lab import catalog as c


class Sourcing(unittest.TestCase):
    def test_winding_clarity(self):
        self.assertEqual(c.winding('M83').K,.083)
        self.assertAlmostEqual(c.winding('D50').Ld,16e-6)
        self.assertAlmostEqual(c.winding('C80').R,.165)
        self.assertAlmostEqual(c.winding('C100').Ld,183.35e-6)
        self.assertIsNone(c.winding('C100').K)
        for k in ('C115','C85','GB','GBM'):
            with self.assertRaises(ValueError):
                c.winding(k)
            self.assertAlmostEqual(c.winding(k,'if lead').R*2,c.winding(k,'if phase').R)
        self.assertAlmostEqual(c.winding('RE').R,7.73)
        self.assertIsNone(c.winding('N20').R)

    def test_distinct_bridges(self):
        self.assertEqual(c.winding('S17').kind,'stepper')
        self.assertAlmostEqual(c.winding('S8').R,6.5)
        self.assertAlmostEqual(c.winding('S8').Ld,.0017)
        for k in ['AK','XM']:
            with self.assertRaises(ValueError):
                c.winding(k)
        with self.assertRaises(ValueError):
            _=c.winding('S8').lambda_m

    def test_conflicting_label(self):
        profile=c.winding('GBM','MPAT')
        self.assertAlmostEqual(profile.R,7.545)
        self.assertAlmostEqual(c.data()['GBM']['rpm_per_V']*profile.K/c.TORQUE,80/25.5)
        self.assertIn('conflict',c.normalize(c.data()['GBM'])['flags'])
        for m in ('C85','C115'):
            self.assertGreater(c.normalize(c.data()[m])['computed_over_printed'],1000)
        self.assertEqual('none',c.normalize(c.data()['D53'])['permission'])

    @unittest.skipUnless((c.sources.CACHED/'odmotor.html').exists(),'original manufacturer document')
    def test_unit_corruption(self):
        src=(c.sources.CACHED/'odmotor.html').read_text()
        c.odrive(src,c.data())
        for old,new in [('phase amplitude','phase rms'),('>1.7<','>1700<'),
                         ('3-second','1-second'),('>mH<','>uH<'),('>9.9<','>9.8<')]:
            with self.assertRaises(ValueError):
                c.odrive(src.replace(old,new),c.data())
