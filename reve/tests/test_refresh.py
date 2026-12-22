"""Independent guard, magnetic proposal and supply failure checks."""
from dataclasses import replace
from .test_hot import rows,match,np,unittest
from ..controller import refresh as r
from ..lab import slew
from collections import Counter


class Proposal(unittest.TestCase):
    def test_sign_scale_noisy_position_and_partial_turn(self):
        k=.082
        travel=165.
        n=560
        t=np.arange(n)
        m=np.rint(travel*50.e-6*t*16384/(2.*np.pi)).astype(int)
        current=t*0.+.050
        volts=current*.03+k*travel/1.5
        u=r.LowLoad(t,(16310+m)%16384,volts,current,t*0.,current,np.zeros(n),True)
        v=replace(u,position=(16310-m)%16384,voltage=current*.03-k*travel/1.5)
        first=r.estimate(u,1,20,.03)
        last=r.estimate(v,1,20,.03)
        self.assertAlmostEqual(first[0],k,places=5)
        self.assertEqual(r.suggest(k,first,last),k)
        self.assertAlmostEqual(r.suggest(.08,first,last),k,places=5)
        for x in (replace(u,fresh=False),replace(u,command=current*50),
                  replace(u,serial=t*2),replace(u,limited=current),
                  replace(u,position=u.position//4),replace(u,voltage=np.full(n,np.nan))):
            with self.assertRaises(ValueError):r.estimate(x,1,20,.03)
        for x in (first,(.09,-1.),(.06,-1.),(np.nan,-1.),(-k,-1.)):
            with self.assertRaises(ValueError):r.suggest(k,first,x)

    def test_refuse_unknown_retain_fading_and_reversed_outcomes(self):
        match('rebase')
        v=rows('rebase-comparison')
        self.assertEqual(len(v),434)
        self.assertEqual(len(rows('rebase-sources')),146)
        self.assertTrue(all(float(t['reviewed_limit'])<=float(t['original_limit']) for t in v))
        self.assertTrue(all(int(t['allowed'])<=int(t['eligible'])for t in v))
        self.assertEqual([(t['first_failed'],t['after_failed'])for t in v[:2]],
                           [('1','0'),('1','0')])
        for y in v[2:]:
            if y['mode']=='outside':
                self.assertEqual((y['proposal'],y['after_failed'],y['allowed']),('','','0'))
            if y['mode']=='nominal':self.assertEqual(y['decision'],'keep')
        paired=[t for t in v[2:]if t['mode']=='warm' and t['allowed']=='1']
        self.assertEqual(len(paired),60)
        for t in paired:self.assertLess(float(t['after_small']),float(t['first_small']))
        self.assertEqual(sum(float(t['after_push'])>float(t['first_push'])for t in paired),28)
        self.assertEqual(sum(t['mode']=='restored' and t['after_failed']=='1' and
                 t['allowed']=='1' for t in v),2)

    def test_lost_calibration_and_reversible_voltage(self):
        # A common supply scale can pass both directions unchanged.
        for level in (.80,1.07):
            with self.assertRaises(ValueError):r.suggest(.1,(.1*level,10.),(.1*level,-9.))
        self.assertAlmostEqual(r.suggest(.1,(.103,10.),(.103,-9.)),.103)

    def test_finite_slope_sensor_delay(self):
        self.assertAlmostEqual(slew.voltage(-1.,0.,8.),42.)
        self.assertAlmostEqual(slew.voltage(1.,0.,8.),8.)
        self.assertAlmostEqual(slew.voltage(25.,50.,8.),25.)
        self.assertEqual(slew.stops(0.,0.,25.2)['sampled'],100.)
        self.assertEqual(slew.stops(0.,5000.,25.2)['sampled'],200.)
        self.assertEqual(slew.stops(10.,5000.,25.2)['sampled'],200.)
        self.assertAlmostEqual(slew.stops(10.,250.,8.)['fast'],12.+250./17.)

    def test_captured_faults_preserve_short_pulses_and_capacitor(self):
        match('sag')
        episodes=rows('sag-episodes')
        trials=rows('sag-states')
        self.assertEqual((len(episodes),len(trials)),(860,5260))
        self.assertEqual(sum(int(t['admit']) for t in episodes),528)
        self.assertTrue(all(t['early']=='0'for t in episodes if t['admit']=='1'))
        quick=[x for x in trials if x['mode']=='isolated' and float(x['step_ns'])==100. and x['us']=='0']
        high=Counter((t['original']=='-1',int(t['stop'])) for t in quick if t['over']=='1')
        self.assertEqual([high[v,36] for v in (False,True)],[14,10])
        self.assertEqual([high[v,6] for v in (False,True)],[0,1])
        self.assertTrue(all(t['over']=='0' for t in quick if int(t['stop'])<=5))
        self.assertTrue(all(float(t['residual_J'])<1.e-9 for t in trials))
        base={(u['id'],u['stop'],u['mode']):u for u in trials if float(u['step_ns'])==100.}
        for t in trials:
            x=base[t['id'],t['stop'],t['mode']]
            self.assertLess(abs(float(t['terminal_V'])-float(x['terminal_V'])),.005)
            self.assertAlmostEqual(float(t['total_peak']),float(x['total_peak']),places=5)

    def test_phase_shifted_supply_drops(self):
        match('slew')
        samples=rows('slew-responses')
        self.assertEqual(len(samples),1900)
        prior={}
        for row in samples:
            self.assertLess(float(row['fed_residual']),1.e-9)
            self.assertLess(float(row['open_residual']),1.e-9)
            key=(row['id'],row['policy'])
            if row['mesh']=='1':
                self.assertNotIn(key,prior)
                prior[key]=row
            else:
                old=prior[key]
                for k in ('open_over','fed_over'):self.assertEqual(row[k],old[k])
                for k in ('open_peak','fed_peak'):
                    self.assertLess(abs(float(row[k])-float(old[k])),.06)
                self.assertLess(abs(float(row['open_bus'])-float(old['open_bus'])),.02)
        self.assertEqual(len(prior),1800)
        def count(policy,rail,us):
            relevant=[a for a in prior.values() if a['policy']==policy and
                a['admit']=='1' and float(a['floor'])==rail and float(a['fall'])==us]
            self.assertEqual(len(relevant),28)
            return tuple(sum(int(r[k])for r in relevant)for k in ('open_over','fed_over'))
        self.assertEqual(count('sampled',25.2,100.),(1,1))
        self.assertEqual(count('sampled',25.2,250.),(0,0))
        self.assertEqual(count('sampled',8.,0.),(26,28))
        self.assertEqual(count('mid',8.,0.),(3,22))
        for t in (0.,250.,1000.):
            self.assertEqual(count('fast',8.,t),(0,22))
            self.assertEqual(count('fast',8.,t),count('early',8.,t))
