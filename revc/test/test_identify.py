import math
import unittest
import numpy as np
from revc import identify as z
from revc import tuned as t
from revc.held import Mismatch


class ElectricalIdentificationTests(unittest.TestCase):
    def test_reconstruct_external_series_path(self):
        # Use a closed-form R-L load. No bridge or fitted error table.
        for path in z.PROFILES:
            p=z.Trial(path).target()
            r=p['R']+p['wire']+p['shunt']
            l=p['L']*1e-6
            at=0.
            data=[]
            a=math.exp(-r/l/z.FREQ)
            for block,v in enumerate((.3,-.2,.25,.1,-.1,-.3,-.12,.24,.18,-.14)):
                for _ in range(p['hold']):
                    after=a*at+(1.-a)*v/r
                    mean=v/r+(at-v/r)*(1.-a)*l*z.FREQ/r
                    data.append((block,v,at,after,mean,v))
                    at=after
            result=z.fit(p,np.asarray(data),0,'internal',z.BLOCK[path])
            for key in ['R_pct','L_pct','holdout_pct']:
                self.assertLess(abs(result[key]),1e-8)

    def test_table_and_stated_conditions_do_not_learn_every_truth(self):
        for path in z.PROFILES:
            a=z.Trial(path).target()
            b=z.Trial(path,'unreported').target()
            self.assertNotEqual(a['blank'],b['blank'])
            self.assertEqual(a['stated_blank'],b['stated_blank'])
            self.assertEqual(a['dc'],b['dc'])
            self.assertNotEqual(a['cap'],z.Trial(path,'smallcap').target()['cap'])
            self.assertNotEqual(a['L'],z.Trial(path,calibration=True).target()['L'])
            self.assertNotEqual(a['R'],z.Trial(path,calibration=True).target()['R'])
            with self.assertRaises(Mismatch):z.Trial(path,'warm',calibration=True).target()

    def test_fits_change_settings_only(self):
        jobs=list(t.trials(t.load_fits(),['H6'],['warm']))
        self.assertEqual(len(jobs),2*len(t.CHOICES))
        self.assertEqual(len({j[-1].split()[-2] for j in jobs}),len(t.CHOICES)-1)
        self.assertEqual(len({tuple(j[-1].split()[:6]) for j in jobs}),1)
        self.assertEqual(len({j[5] for j in jobs}),1)
        self.assertEqual(jobs[0][4],jobs[0][5])
        self.assertNotEqual(jobs[1][4],jobs[1][5])
