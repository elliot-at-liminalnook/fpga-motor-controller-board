"""Analytic waveforms and adverse component combinations."""
import unittest
import numpy as np
from bank_spectrum import components,bands,lifetime


class Frequency(unittest.TestCase):
    def test_orientation_and_suffix(self):
        import copy
        from bank_choices import CAN,TALL,orientation,specs,documents
        from part_evidence import LIVE,read,ROOT
        documents(ROOT/'docs/datasheets/tdk_b40910.pdf')
        data=read(LIVE/'board.json')
        for ref,side,ccw in [('C1101','left',90.),('C1201','right',270.)]:
            p=copy.deepcopy(data[ref])
            r=orientation(p)
            self.assertEqual(r['voltage_mark'],'K')
            self.assertEqual(r['negative_mark'],side)
            self.assertEqual(r['drawing_ccw_deg'],ccw)
            with self.assertRaises(ValueError):
                orientation(dict(p,deg=p['deg']+180.))
            with self.assertRaises(ValueError):
                orientation(dict(p,mpn=CAN[:-3]+'000'))
            p['pads'][0]['net']='GND'
            with self.assertRaises(ValueError):
                orientation(p)
        self.assertFalse(specs(TALL)['installed'])
        self.assertAlmostEqual(specs(TALL)['approximate_mass_g']-specs(CAN)['approximate_mass_g'],8.)
        self.assertAlmostEqual(specs(TALL)['nominal_bank_uF']/specs(CAN)['nominal_bank_uF'],1.10)

    def test_nyquist_and_dc(self):
        x=np.arange(200)
        y=np.column_stack([3.*(-1.)**x+2.,np.full(200,1.5)])
        f,p=components(y,1.)
        np.testing.assert_allclose(p[0],[4.,2.25])
        np.testing.assert_allclose(p[-1],[9.,0.],atol=1.e-15)
        np.testing.assert_allclose(bands(f,p),[[0.,0.],[0.,0.],[9.,0.]],atol=1.e-14)

    def test_known_band_powers(self):
        for n in [1001,1000]:
            k=np.arange(n)*2*np.pi/n
            y=7.+np.sin(5*k)+2.*np.cos(42*k)-3.*np.sin(201*k)
            f,p=components(y[:,None],1.)
            np.testing.assert_allclose(bands(f,p)[:,0],[.5,2.,4.5],atol=1.e-12)
        np.testing.assert_allclose(bands(np.array([0.,9999.,10000.,100000.]),np.array([4.,3.,2.,1.])),[3.,2.,1.])

    def test_bad_samples_and_mismatched_ages(self):
        with self.assertRaises(ValueError):
            components(np.full((16,2),np.nan),.1)
        with self.assertRaises(ValueError):
            bands(np.array([0.,100.,99.]),np.array([0.,0.,1.]))
        c,r=lifetime()[1][0].caps()
        self.assertEqual(sorted(c),15*[56.]+[120.])
        self.assertEqual(sorted(r),[.022]+15*[.044])


if __name__=='__main__':
    unittest.main()
