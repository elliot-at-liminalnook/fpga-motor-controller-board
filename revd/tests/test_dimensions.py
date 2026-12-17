import unittest
import json
import numpy as np
from revd import dimensions as d


class Inputs(unittest.TestCase):
    def test_columns_and_duplicate_site(self):
        xy,sites=d.measurements()
        self.assertEqual(xy.shape,(12,30,2))
        np.testing.assert_allclose(xy[0,0],[-.15,-.23],atol=1e-12)
        np.testing.assert_allclose(xy[0,1],[-.04,-.15],atol=1e-12)
        np.testing.assert_allclose(sites[0],xy[0].mean(axis=1),atol=1e-12)
        self.assertAlmostEqual(sites[1,0],.02)
        self.assertAlmostEqual(np.ptp(xy[0,0]),.08)

    def test_standard_error(self):
        mean,sd=d.dimensions('PLA')
        np.testing.assert_allclose(mean[0],[.08,-.07,.04],atol=1e-12)
        self.assertAlmostEqual(sd[0,0],.044*10**.5)

    def test_known_fit(self):
        e=np.array([[-.10,-.10],[-.20,-.05],[-.31,-.10]])
        # At +0.22 mm the first two have clearances 0.12 and 0.02 to 0.17.
        np.testing.assert_array_equal(d.window(e,.22),[True,True,False])
        self.assertEqual(d.window(e,d.fit(e)).sum(),2)
        # Averaging the two dimensions would incorrectly admit this section.
        self.assertFalse(d.window(e[2],.32))

    def test_saved_assessment(self):
        s=d.assess()
        self.assertEqual(json.loads((d.EVIDENCE/'dimensions.json').read_text()),s)
        cases=s['cases']
        self.assertEqual(sum(cases['register']['even']),70)
        self.assertEqual(sum(cases['relieved']['even']),180)
        self.assertEqual(cases['register']['impossible'],17)
        self.assertEqual(sum(cases['register']['best_each_print']),117)
