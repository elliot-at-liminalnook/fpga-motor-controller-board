import csv
import gzip
import json
import unittest
from collections import Counter
import numpy as np
from ..lab import standing_trials as h
from ..lab.records import EVIDENCE,manifest


def rows(name):
    path=EVIDENCE/(name+'.csv')
    with (path.open() if path.exists() else gzip.open(str(path)+'.gz','rt')) as f:
        return list(csv.DictReader(f))


class Upright(unittest.TestCase):
    def test_dynamics_are_stabilizable(self):
        a,b=h.b.linear()
        self.assertGreater(np.linalg.eigvals(a).real.max(),1.)
        for law in h.choose.finalists():
            feedback=law.pack()[:4]
            self.assertLess(np.linalg.eigvals(a+np.outer(b,feedback)).real.max(),-1.)
        self.assertEqual(len(rows('wheel-momenta')),10)
        for x in rows('wheel-momenta'):
            for key in ('distance_m','angle_rad','speed_m_s','rate_rad_s'):
                self.assertLess(abs(float(x[key])),1.e-9)
        self.assertLess(max(float(x['independent_error'])
                        for x in rows('wheel-development')),1.e-12)

    def test_choice_locked_to_earlier_devices(self):
        for name in ('wheel','balance_select','wheel_motion','standing_motion'):
            info=json.loads((EVIDENCE/(name+'.json')).read_text())
            for field in ('inputs','outputs'):self.assertEqual(info[field],manifest(info[field]))
        trials=rows('balance_select-trials')
        self.assertEqual(len(trials),10240)
        self.assertEqual(set(int(x['index']) for x in trials),set(h.choose.INDICES))
        scores={x['code']:[] for x in trials}
        for x in trials:scores[x['code']].append(x)
        self.assertEqual(len(scores),160)
        for group in scores.values():self.assertEqual(len(group),64)
        def key(item):
            code,v=item
            return (-sum(int(x['passed']) for x in v),max(float(x['peak_m']) for x in v),
                max(float(x['peak_deg']) for x in v),
                round(sum(float(x['winding_J']) for x in v)/64.,8),code)
        for choice in h.choose.finalists():
            ours=[(k,v) for k,v in scores.items() if v[0]['estimator']==choice.estimator]
            self.assertEqual(choice.code,min(ours,key=key)[0])
        observed=rows('wheel_motion-scores')
        self.assertEqual(len(observed),4224)
        self.assertFalse(set(int(x['index']) for x in observed).intersection(h.choose.INDICES))
        for r in observed:
            k=r['scenario']
            if k=='base' or k.startswith('sign_'):self.assertEqual(r['outcome'],'pass')
            if k=='grip':self.assertEqual(r['outcome'],'traction')
            if k in ('remote_55','delayed_imu','counts','power','imu'):
                self.assertEqual(r['passed'],'0')
            if k=='pitch' and r['estimator'] in ('offset','rolling'):
                self.assertEqual(r['status'],'16')

    def test_receiver_owns_boundary(self):
        q=rows('standing_motion-authority')
        actions={r['scenario']:int(r['cut']) for r in q}
        self.assertEqual(set(actions),{s.name for s in h.cases()})
        self.assertEqual(actions['always'],-1)
        for ms in [2,12,32]:
            # Last accepted grant was 1 ms before silence. Renewal on
            # the boundary loses to expiry.
            self.assertEqual(actions[f'gap_{ms}_{ms-1}'],h.BEGIN+2*(ms-1))
            if ms>2:self.assertEqual(actions[f'gap_{ms}_{ms-2}'],-1)
        self.assertEqual(actions['power'],h.BEGIN+2)
        self.assertEqual(actions['clock'],h.BEGIN+4)
        self.assertEqual(actions['cutoff'],-1)
        for k in ('late','stale','stamp','badcheck'):self.assertEqual(actions[k],1228)
        trials=rows('standing_motion-reports')
        self.assertEqual(Counter(x['outcome'] for x in trials),{'trip':1088,'pass':640})
        for x in trials:
            stop=actions[x['scenario']]
            self.assertEqual(int(x['cut']),stop)
            if stop>=0:
                self.assertEqual(x['passed'],'0')
                self.assertGreater(float(x['peak_deg']),40.)
        old=rows('wheel_motion-scores')
        self.assertTrue(all(x['cut']=='-1' for x in old if x['scenario']=='gap_2_1'))
        self.assertGreater(actions['gap_2_1'],0)
