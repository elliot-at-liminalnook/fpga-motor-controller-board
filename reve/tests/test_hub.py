"""Gross sink permission must survive load removal and branch faults."""
from collections import Counter
from .test_hot import match,EVIDENCE,json,np,unittest,rows
from .test_feed import number,chosen
from ..lab import hub


class Shared(unittest.TestCase):
    def test_boundary_conditions(self):
        for w in [hub.Source(),hub.Source(resistance=-1.),hub.Source(brake=-.05),
                  hub.Source(resistance=0.),hub.Source(delay=-1.),hub.Source(capacity=np.nan)]:
            with self.assertRaises(ValueError):hub.evaluate(w,[])
        for s in [0,1.5,True,1501]:
            with self.assertRaises(ValueError):hub.evaluate(hub.Source(),[None],s)
        for w in [hub.Source(resistance=-1.),hub.Source(brake=-.05),hub.Source(accept=-1),
                  hub.Source(resistance=0.),hub.Source(delay=-1.),hub.Source(capacity=np.nan)]:
            with self.assertRaises(ValueError):hub.evaluate(w,[None])

    def test_prescribed_currents_and_parallel_circuits(self):
        match('hub')
        samples=rows('hub-exact')
        self.assertEqual(len(samples),72)
        self.assertEqual(number(samples,ok=0),1)
        self.assertEqual(number(samples,ok=0,R=.005,I=80.,step_us=1.),1)
        for sample in samples:
            if float(sample['step_us'])<=.5:
                self.assertLess(float(sample['V']),.0002)
                self.assertLess(float(sample['source']),.000007)
        a=rows('hub-clones')
        self.assertEqual(len(a),6)
        for t in a:
            self.assertEqual(int(t['ticks']),1720)
            self.assertAlmostEqual(float(t['input']),int(t['identical'])*float(t['nominal']),places=9)
        result=json.loads((EVIDENCE/'hub.json').read_text())['results']['verification']
        self.assertGreater(result['common'],23.)
        self.assertEqual(result['mirror'],result['common'])

    def test_coefficients_balance_and_grid(self):
        r=rows('hub-cases')
        a=rows('hub-axes')
        self.assertEqual(Counter(t['code'] for t in r),{'0':178,'8058':50})
        by_id={t['id']:[] for t in r}
        for item in a:by_id[item['id']].append(item)
        for row in r:
            members=by_id[row['id']]
            self.assertEqual(len(members),int(row['axes']))
            value=lambda k:float(row[k])
            if value('code'):
                self.assertEqual(value('physical'),0)
                self.assertEqual(value('service'),0)
                self.assertGreater(value('high'),58.)
                self.assertFalse(row['returned'])
                continue
            total=sum(float(t['input'])for t in members)
            self.assertAlmostEqual(total,value('branches'),places=7)
            self.assertAlmostEqual(value('positive')-value('negative'),total,places=7)
            self.assertAlmostEqual(value('deficit')+value('coupling_J'),0.,places=7)
            self.assertLess(abs(value('coupling_J')),5.e-8)
            self.assertLess(value('max_difference'),.0004)
            if value('bus_accept')==0:self.assertEqual(value('backward'),0.)
            if not value('bus_brake'):self.assertEqual(value('dump'),0.)
        grids=rows('hub-grid')
        self.assertEqual(number(grids,stable=1,same_end=1,physical=1,service=1),24)
        for row in grids:self.assertLess(float(row['high']),.016)

    def test_do_not_rely_on_a_neighbor_to_take_the_brake_energy(self):
        r=chosen(rows('hub-cases'),index=10110,kind='H',slices=100)
        def field(tag,supply,key):
            a,=chosen(r,run=tag,source=supply)
            return float(a[key])
        self.assertLess(field('opposed','single','maximum'),42.34)
        self.assertEqual(field('opposed','single','dump'),0.)
        self.assertGreater(field('vanish','single','maximum'),48.75)
        self.assertLess(field('vanish','bank','maximum'),44.66)
        self.assertLess(field('vanish','absent','cut_us'),1000.)
        self.assertGreater(field('four','single','maximum'),56.)
        self.assertLess(field('four','bank','minimum'),39.4)
        self.assertLess(field('four','battery','minimum'),39.4)
        self.assertGreater(field('four','three','highest'),15000.)
        self.assertEqual(field('four','hot','code'),8058.)
        self.assertEqual(field('two','single','physical'),1.)
        self.assertAlmostEqual(field('two','single','dump'),23.21,delta=.01)
