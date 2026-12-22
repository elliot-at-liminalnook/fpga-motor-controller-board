"""Independent passive poles, integrator checks and a one-tick counterexample."""
import unittest
import numpy as np
from ..lab import settle as a
from .test_balance import rows,EVIDENCE,json,manifest


class Settling(unittest.TestCase):
    def test_free_frequency(self):
        # Gain zero disconnects shear. The object should retain its own
        # damped frequency for any command lag and any carried sensor mass.
        b=4.
        for m in a.MASS:
            for k in a.STIFFNESS:
                for sensor in (a.HEADS['pads'][0],a.HEADS['heavy'][1]):
                    state=a.dynamics(m,k,b,1.5,4,sensor,np.array([[0.,20.]]))[0]
                    expected=np.exp(a.T*(-b/(2*m)+1j*np.sqrt(k/m-(b/(2*m))**2)))
                    self.assertLess(min(abs(np.linalg.eigvals(state)-expected)),1.e-11)

    def test_one_millisecond(self):
        values=[]
        for n in (2,3):
            g,h=a.spectrum(.1,15770.,4.,1.5,n,a.HEADS['pads'][0],np.array([[.009,20.]]))
            values.append(g[0])
        self.assertAlmostEqual(values[0],18.68491,places=4)
        self.assertAlmostEqual(values[1],-5.97902,places=4)

    def test_cancel_simultaneous(self):
        ref=a.dynamics(.36,8000.,4.,2.,1,a.Reading(0.,0.,0))
        removed=a.dynamics(.36,8000.,4.,2.,1,a.Reading(.43,1.,0))
        self.assertTrue(np.allclose(ref,removed,rtol=0.,atol=1.e-12))
        delayed=a.dynamics(.36,8000.,4.,2.,1,a.Reading(.43,1.,1))
        self.assertGreater(abs(delayed[:,5,4]).max(),100.)

    def test_require_real_ratings(self):
        z=json.loads((EVIDENCE/'settling.json').read_text())
        for k in ('inputs','outputs'):self.assertEqual(manifest(z[k]),z[k])
        self.assertEqual(z['results']['tests'],113400)
        samples=rows('settling-grid')
        for name,values in z['results']['decisions'].items():
            sub=[{k:float(x[k]) for k in ('center','minimum','gain')} for x in samples
                 if x['path']==name and x['grid']=='ordinary']
            best=a.winner(sub)
            self.assertGreater(best['minimum'],0.)
            self.assertEqual((best['gain'],best['center']),(values['gain'],values['center']))
        trials=rows('settling-integration')
        self.assertEqual(len(trials),6)
        self.assertLess(max(float(t['relative']) for t in trials),1.e-8)
