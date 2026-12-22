"""Normal peaks must clear nuisance shutoff and forced vectors must still stop."""
import math
from .test_hot import rows,unittest,np,match
from .test_feed import chosen,number
from ..lab import crest as c,forced as f


class TripWindow(unittest.TestCase):
    def test_charge_and_count(self):
        match('fifth')
        a=rows('fifth-duty')
        self.assertEqual(number(a,normal=1),96)
        for k,above in ((4,24),(5,16)):
            v=chosen(a,count=k)
            self.assertEqual(len(v),48)
            self.assertEqual(sum(float(x['hot_use'])>1 for x in v),above)
            self.assertTrue(all(float(x['use'])<=1 for x in v))

    def test_crossings(self):
        match('crest_noise','crest')
        for row in rows('crest_noise-tests'):
            self.assertLess(abs(float(row['observed_A'])/float(row['expected_A'])-1.),.01)
            if float(row['level'])<2:self.assertLess(abs(float(row['ratio'])-1.),.05)
        for n in (0,85,200,340):
            v=c.n.statistics(n)
            self.assertAlmostEqual(v['hour'],.01)
            self.assertGreater(v['k'],7.5)
            self.assertGreater(v['at6'],v['hour'])
            self.assertGreater(v['k'],c.n.statistics(n,axes=1)['k'])
        self.assertLess(c.n.statistics(68)['reserve_A'],c.n.statistics(0)['reserve_A'])

    def test_threshold_network(self):
        # KCL at the comparator. Reproduce with node currents in SI and all
        # signed corners, independently of both resistor-network fitters.
        import itertools
        for part,uA in [('standard',.005),('fast',5.)]:
            data=c.levels(c.replace(c.NORMAL,part=part))
            for top,btm,a,b,d,e in data.T[::9]:
                for first,last,upper,lower in [(a,b,btm,top),(d,e,top,btm)]:
                    values=[]
                    for v,i,r,u in itertools.product((4.99,5.01),(-1,1),(.997,1.003),(.997,1.003)):
                        a1=1000*upper*r
                        a2=1000*lower*u
                        val=(v/a1+uA*1e-6*i)/(1/a1+1/a2)
                        values.append(abs(val-2.5)*1000)
                    self.assertLessEqual(first,min(values)+1.e-8)
                    self.assertGreaterEqual(last,max(values)-1.e-8)
                    self.assertLess(abs(min(values)-first),.0001)
                    self.assertLess(abs(max(values)-last),.0001)
        self.assertAlmostEqual(c.crosscheck()['first'],63.08112013)

    def test_slope_actual_step_and_energy(self):
        # Without rotation, one pole against two is a 2/3 supply step on
        # the energized lead. The other two winds take equal opposite return.
        dt=1e-7
        d=dict(q=-72.,u=0.,K=.0996,angle=0.,bus=55.,omega=0.,pole=20,
               Lq=5.445e-6,Lu=5.445e-6)
        wave,g=f.windings(d,np.arange(11)*dt,1,.070)
        self.assertAlmostEqual(g[0,0]*1.e-6,c.slope('M83',8,0.,.55))
        _,opposed=f.windings(dict(d,omega=-256.),np.array([0.]),1,.070)
        self.assertAlmostEqual(opposed[0,0]*1.e-6,f.STAMP)
        self.assertAlmostEqual(wave[-1,0],(55*2/3/.07+72)*(-math.expm1(-.07*10*dt/d['Lq']))-72)
        self.assertTrue(np.allclose(wave[:,1:],-wave[:,:1]/2.))
        d.update(omega=-192.,angle=-1.23,h5=.08,p5=2.,q=30.,u=-21.)
        v,t=f.windings(d,np.array([0.,dt,2*dt]),6,.070)
        np.testing.assert_allclose((v[2]-v[0])/(2*dt),t[1],rtol=2.e-6)
        with self.assertRaises(ValueError):f.windings(d,np.array([0.]),7,.070)

    def test_fixed_and_selective_disagreement(self):
        jobs=chosen(rows('crest-jobs'),evidence='push-fixtures')
        self.assertEqual(len(jobs),270)
        self.assertEqual(number(jobs,shared=1),112)
        self.assertEqual(number(jobs,separate=1),190)
        q=f.balanced()
        self.assertGreater(q['first'],56.8)
        self.assertGreater(q['spare_ns'],128.)
        self.assertLess(q['last'],71.)
        self.assertGreater(f.threshold('lag')[-1]['last'],72.)

    def test_forced_vectors_and_second_calculation(self):
        match('forced','crossing')
        data=rows('forced-cuts')
        jobs=rows('forced-jobs')
        self.assertEqual(number(jobs,code=0),32)
        self.assertEqual(sum(float(z['margin'])<0 for z in jobs),4)
        exact=rows('crossing-roots')
        self.assertEqual(len(exact),1920)
        varied=0
        for z,w in zip(data,exact,strict=True):
            self.assertEqual((z['device'],z['mask'],z['case']),(w['device'],w['mask'],w['case']))
            self.assertAlmostEqual(float(w['rounded']),float(z['peak']),places=7)
            self.assertTrue(-.002<float(w['age_ns'])<5.002)
            if z['case']=='expected':
                self.assertTrue(float(w['crest'])<=float(z['late'])<72.)
                self.assertEqual((z['covered'],z['crest_allowed']),('1','1'))
            if z['case']!='thin':
                self.assertLess(float(z['passive_V']),58.)
                self.assertLess(float(z['passive_last_A']),.001)
                if z['fine_passive_A']:
                    varied+=1
                    self.assertLess(abs(float(z['fine_passive_V'])-float(z['passive_V'])),.012)
        self.assertEqual(varied,256)
        self.assertEqual(number(exact,changed=1),4)
        self.assertEqual(number(exact,case='lag',over=1),27)
        self.assertEqual(number(exact,case='thin',over=1),58)
        normal=chosen(exact,case='expected')
        self.assertEqual(number(normal,over=1),0)
        self.assertEqual(sum(float(z['late_A'])>72 for z in normal),163)
        self.assertEqual(sum(float(z['edge_A'])>72 for z in normal),0)
