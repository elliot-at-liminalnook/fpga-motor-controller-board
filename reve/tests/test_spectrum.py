"""Physical units in harmonic extraction and externally supplied current spectra."""
from .test_hot import rows,unittest,np,match
from .test_feed import chosen,number
from ..lab import spectrum as s


class Frequency(unittest.TestCase):
    def test_voltage_drop_and_stored_charge_follow_the_actual_variant(self):
        for name,uF,resistance in [('ZU4',480.,.0035),('ZL4',704.,.004)]:
            test=s.equipment(name,'base','typ',8)
            self.assertAlmostEqual(test.cap*1.e6,uF)
            self.assertAlmostEqual(test.esr,resistance)
            self.assertAlmostEqual(test.R-s.equipment('old','base','typ',8).R,.008)

    def test_known_sidebands(self):
        # Test exact boundaries at 200 Hz and at 100 kHz. Changing a
        # window edge or dropping either site would change this result.
        t=np.arange(120000)/600000.
        x=np.sin(2*np.pi*200*t)+2*np.cos(2*np.pi*100000*t)
        a,g=s.bands(x,2.75,600000)
        self.assertAlmostEqual(g[2],.5)
        self.assertAlmostEqual(g[15],2.)
        self.assertAlmostEqual(a['corrected']**2,.5/.25**2+2.+.25)
        with self.assertRaises(ValueError):s.bands(x,1.,600000)

    def test_joint_velocity_is_already_in_radians(self):
        t=np.arange(4000)*s.DT
        # 10 mechanical rev/s, 20 rotor pole pairs gives 1200 Hz ripple.
        sample=8.+.8*np.cos(2*np.pi*1200*t+.21)
        value=s.amplitude(sample,2*np.pi*10/8,8,20)
        self.assertAlmostEqual(value,10.,places=8)
        self.assertLess(s.amplitude(sample,2*np.pi*10/8,8,20,2*np.pi),.1)

    def test_charge_and_convergence(self):
        match('spectrum','replacement')
        raw=rows('spectrum-duty')
        self.assertEqual(len(raw),134)
        for j in (1,4):
            q=chosen(raw,stage='numerics',case=j)
            self.assertEqual(len(q),4)
            self.assertEqual(number(q,refine=4),1)
            for field,budget in [('corrected',.005),('peak',.02),('line',.02)]:
                self.assertLess(np.ptp([float(x[field])for x in q]),budget)
        for z in [*raw,*rows('replacement-long')]:
            self.assertLess(float(z['charge_C']),5e-11)
            self.assertLess(float(z['energy_W']),1e-8)
            self.assertGreaterEqual(float(z['corrected']),float(z['ripple'])-.000001)

    def test_damaged_bank_can_track_while_overheated(self):
        jobs=rows('replacement-long')
        group=chosen(jobs,task='one_out')
        self.assertEqual(number(group,normal=1),24)
        self.assertEqual(sum(float(r['use'])>1 for r in group),12)
        self.assertEqual(number(jobs,task='endurance_cold',normal=0),8)
        trials=rows('replacement-motions')
        self.assertEqual(len(trials),1872)
        self.assertEqual(number(trials,allowed=1),1872)
        stopped=rows('replacement-faults')
        self.assertEqual(number(stopped,bench=1),96)
        self.assertGreater(max(abs(float(z['cut_A']))for z in stopped),99.65)
