"""Keep a stopped rotor distinct from a stopped robot."""
from .test_balance import rows,manifest,EVIDENCE,json,unittest,np
from ..lab import holding as b,after


class Holding(unittest.TestCase):
    def test_sourced_ratings(self):
        series=b.sizes()
        self.assertEqual(len(series),7)
        for k,row in enumerate(series):
            self.assertEqual(row['size'],40.+10*k)
            self.assertLess(row['t11_ms'],row['t1_ms'])
            self.assertLess(row['rpm_full'],row['rpm_mid'])
            self.assertLess(row['rpm_mid'],row['max_rpm'])
            # Same coil at 24 V and 8 V. Each power entry is printed
            # to the nearest 0.1 W, including the one we multiply by 9.
            self.assertLessEqual(abs(row['over_W']-9.*row['hold_W']),.05+9.*.05+1.e-10)
        sample=series[4]
        self.assertEqual(sample['nominal_Nm'],4.)
        self.assertEqual(sample['inertia_micro'],25.609)
        self.assertEqual(sample['hold_W'],6.7)
        self.assertEqual(sample['t1_ms'],20.)

    def test_fixed_trajectory_and_variations(self):
        records=rows('holding-results')
        starts=rows('holding-starts')
        self.assertEqual(len(records),1452)
        self.assertEqual(len(starts),784)
        parts={int(x['size']):x for x in b.sizes()}
        for r in records:
            initial=starts[int(r['id'])]
            self.assertEqual(initial['case'],r['case'])
            size=parts[int(r['size'])]
            self.assertAlmostEqual(float(initial['total']),8.+size['kg'])
            self.assertAlmostEqual(float(initial['static_Nm']),float(r['load_Nm']))
            self.assertEqual(r['speed_ok'],'1')
            self.assertLess(float(r['residual_J']),1.e-9)
            self.assertLess(float(r['electric_J']),1.e-12)
            self.assertLess(float(r['work_J']),size['single_J'])
            self.assertGreaterEqual(float(r['work_J']),-1.e-9)
            self.assertLess(float(r['RPM']),size['max_rpm'])
            self.assertTrue(0.<=float(r['brake_Nm'])<=
                  b.VARIANTS[r['condition']][0]*size['nominal_Nm']+1.e-10)
            if r['condition']=='normal' and float(r['first_ms'])>=0.:
                self.assertAlmostEqual(float(r['first_ms']),size['t11_ms'],delta=.001)
        cases=[z for z in records if z['case']=='power' and z['group']=='new']
        trial=[r for r in cases if r['condition']=='normal']
        self.assertEqual(len(trial),112)
        self.assertEqual(sum(int(r['pure']) for r in trial),73)
        self.assertEqual(sum(int(r['held']) for r in trial),20)
        self.assertEqual(sum(int(r['qualified']) for r in cases),0)
        self.assertEqual(sum(int(r['held']) for r in cases if r['condition']=='combo'),0)

    def test_refinement(self):
        records=rows('holding-results')
        fine={r['id']:r for r in records if r['condition']=='fine'}
        self.assertEqual(len(fine),84)
        for base in records:
            if base['condition']!='normal' or base['id'] not in fine:continue
            alt=fine[base['id']]
            for k in ('limit','held','qualified'):self.assertEqual(base[k],alt[k])
            for k,limit in [('worst_mm',.003),('ground_N',.015),('work_J',.00015),('v_end',.09)]:
                self.assertAlmostEqual(float(base[k]),float(alt[k]),delta=limit)

    def test_damped_halfcycle_analytical_peaks(self):
        r=np.random.default_rng(36)
        for _ in range(80):
            spring=r.uniform(15000.,180000.)
            m=r.uniform(7.,10.)
            start=r.uniform(.001,.01)
            u=r.uniform(-2.,2.)
            p=after.Part(0.,start,u,m,spring,0. if u<=0. else r.uniform(10.,230.),False)
            length,z,q,mode=p.next()
            observed=p.at(length)
            self.assertAlmostEqual(z,observed[0],delta=1.e-10)
            self.assertAlmostEqual(q,observed[1],delta=1.e-10)
            values=np.array([p.at(s) for s in np.linspace(0.,length,1001)])
            speed,force=p.bounds(0.,length)
            self.assertGreaterEqual(speed+1.e-8,np.max(abs(values[:,1])))
            self.assertGreaterEqual(force+1.e-8,np.max(values[:,2]))
            self.assertAlmostEqual(speed,max(abs(values[:,1])),delta=1.e-5)
            self.assertAlmostEqual(force,max(values[:,2]),delta=.005)
            self.assertGreaterEqual(np.min(values[:,0]),-1.e-8)
            if mode=='flight':self.assertLess(q,0.)

    def test_comoving_and_flight(self):
        kg=8.35
        z=kg*after.G/60000.
        x=after.solve(b.l.Body(),z,0.)
        self.assertTrue(all(r['rest'] for r in x))
        self.assertLess(max(r['rate'] for r in x),1.e-9)
        self.assertAlmostEqual(x[-1]['lock_Nm'],8.*after.G*.14/8.)
        free=after.Part(.36,-.01,-.2,kg,60000.,0.,True)
        first,position,velocity,mode=free.next()
        self.assertEqual(mode,'compress')
        self.assertAlmostEqual(.5*velocity**2,.5*.2**2+.01*after.G)
        self.assertAlmostEqual(free.at(first)[0],position)

    def test_recorded_outcomes_and_receipts(self):
        for name in ('transfer','arrest','holding','after'):
            meta=json.loads((EVIDENCE/(name+'.json')).read_text())
            for field in ('outputs','inputs'):self.assertEqual(manifest(meta[field]),meta[field])
        records=rows('after-solution')
        self.assertEqual(len(records),132*4*5)
        base=[i for i in records if float(i['deadline'])==.4 and float(i['damping'])==1.]
        self.assertEqual(len(base),132)
        self.assertLess(max(abs(float(i['relative'])) for i in base),1.e-12)
        self.assertLess(max(float(i['delta_z']) for i in base),4.2e-8)
        self.assertLess(max(float(i['delta_v']) for i in base),7.1e-7)
        early=[i for i in base if i['case']=='power']
        self.assertEqual(sum(i['contact']=='0' for i in early),27)
        for c,counts in [('standing',[3,13,57,88,100]),('power',[0,0,6,20,28])]:
            data=[i for i in rows('after-groups') if i['case']==c and float(i['damping'])==1.]
            self.assertEqual([int(i['complete']) for i in data],counts)
