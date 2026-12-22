"""Tie the heavy test back to independent work, winding and motion checks."""
from dataclasses import replace
from .test_balance import rows,json,manifest,EVIDENCE,np,unittest
from ..lab import land_trials as t,push_trials as u


class Pulses(unittest.TestCase):
    def test_request_contract(self):
        b=u.grants.binary32
        ma=u.grants.room_mA
        self.assertEqual(ma(60000,7),49999)
        self.assertEqual(ma(60000,1),60000)
        for invalid in [(60000.,1),(True,1),(1,7),(-2,1),(500001,7),(7000,2)]:
            with self.assertRaises(ValueError):ma(*invalid)
        for m in range(5,500001,37):
            room=ma(m,7)
            self.assertLessEqual(room*6,m*5)
            self.assertLessEqual(b(room/1000.),b(b(m/1000.)/b(1.2)))
            self.assertGreaterEqual(room,(m*5)//6-1)

    def test_motion_observability(self):
        z=u.Load(gear=8,velocity=24.,sag=16.8,slew=4.)
        parts,y=u.p.command(z)
        a,b=parts['push']
        self.assertAlmostEqual(y[a,5],42.)
        self.assertAlmostEqual(y[a,4],25.2)
        self.assertEqual(y[b-1,5],y[b-1,4])
        self.assertAlmostEqual(y[b,5],25.2)
        self.assertAlmostEqual(y[b,4],42.)
        self.assertLessEqual(max(abs(np.diff(y[:,3]))),.200000001)
        self.assertLess(max(abs(np.gradient(y[:,0],u.DT)[1:-1]-y[1:-1,1])),.0004)
        with self.assertRaises(ValueError):u.p.command(replace(z,slew=.01))

    def test_wave_accounting(self):
        info=json.loads((EVIDENCE/'push.json').read_text())
        for k in ['inputs','outputs']:self.assertEqual(info[k],manifest(info[k]))
        parts=rows('push-segments')
        history=rows('push-fixtures')
        self.assertEqual(len(history),486)
        counts=np.zeros(len(history),int)
        for a in parts:
            k=int(a['trial'])
            self.assertEqual(counts[k],int(a['start']))
            counts[k]+=int(a['samples'])
            self.assertLess(float(a['residual']),1.e-8)
            self.assertAlmostEqual(float(a['rail_J']),sum(float(a[p]) for p in
                ('winding_J','path_J','shaft_J')),delta=.20)
        self.assertEqual(counts.sum(),3982800)
        for i,h in enumerate(history):
            self.assertEqual(int(h['applied']),counts[i])
            self.assertLess(float(h['peak_A']),72.)
            self.assertEqual(int(h['reason']),128 if h['scenario'] in ('unsafe_grant','round') else 0)
            self.assertEqual(h['attempted']==h['applied'],h['correct']=='1')
        self.assertEqual(sum(a['correct']=='1' for a in history),470)
        for seg in parts:
            z=history[int(seg['trial'])]
            if z['scenario']=='original' and z['velocity']=='24.0' and z['factor_L']=='0.55':
                if seg['part']=='push':
                    self.assertAlmostEqual(float(seg['peak_A']),63.24,delta=.10)
                    self.assertAlmostEqual(float(seg['winding_W']),1.5*.039*60**2,delta=1.)
                if seg['part']=='brake':
                    self.assertAlmostEqual(float(seg['regen_J']),12.,delta=.10)
            if z['scenario']=='loss' and seg['part']=='push':
                self.assertLess(float(seg['mean_A']),55.)
                self.assertGreater(int(seg['clipped']),10000)


class Land(unittest.TestCase):
    def test_selection_not_scored_on_tuning_lot(self):
        used=set()
        for name,n in [('selection',432),('confirmation',240),('challenge',372)]:
            prefix='land_'+name
            meta=json.loads((EVIDENCE/(prefix+'.json')).read_text())
            for k in ['inputs','outputs']:self.assertEqual(meta[k],manifest(meta[k]))
            records=rows(prefix+'-runs')
            self.assertEqual(len(records),n)
            ids={r['device'] for r in records}
            self.assertFalse(used.intersection(ids))
            used|=ids
            if name=='selection':
                data=rows(prefix+'-groups')
                choices=meta['results']['winners']
                for r in data:
                    for key in ('gear','option','count','bad','good'):r[key]=int(r[key])
                    for key in ('worst','copper'):r[key]=float(r[key])
                self.assertEqual(t.selection(data),choices)
            else:
                for r in records:self.assertEqual(int(r['option']),choices[r['motor']][r['gear']])

    def test_failures_and_balance(self):
        z=rows('land_confirmation-runs')
        self.assertEqual(sum(int(r['good']) for r in z),158)
        self.assertEqual(sum(int(r['impact']) for r in z),55)
        self.assertEqual(sum(r['good']=='1' and r['impact']=='0' for r in z),107)
        for a in z:
            self.assertLess(abs(float(a['total_J'])),1.e-7)
            self.assertLess(float(a['peak_A']),62.1)
            self.assertLess(float(a['bridge_abs_J']),.0021)
            self.assertAlmostEqual(float(a['reflected']),float(a['inertia'])*
                (float(a['gear'])/float(a['lever']))**2)
        for line in rows('land_selection-limits'):
            self.assertGreater(float(line['short_J']),13.)
        c=[a for a in rows('land_challenge-runs') if a['speed']=='1.2']
        cases={name:[a for a in c if a['case']==name] for name in t.STRESS}
        self.assertTrue(all(len(v)==12 for v in cases.values()))
        self.assertEqual(sum(a['status']=='travel' for a in cases['stuck']),12)
        self.assertFalse(any(int(a['good']) for a in cases['ten']))
        for a,b in zip(cases['base'],cases['finest'],strict=True):
            self.assertEqual(a['status'],b['status'])
            for key in ('ground','reaction','copper_J','peak_A','stroke_mm'):
                self.assertAlmostEqual(float(a[key])/float(b[key]),1.,delta=.001)
