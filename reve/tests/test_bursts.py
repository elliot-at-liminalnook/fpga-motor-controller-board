"""Reproduction of thermal boundaries, losses, controller state and failure conditions."""
from .test_hot import rows,match,unittest,np
from ..lab import bursts as b,thermometer as t
from tempfile import TemporaryDirectory
from pathlib import Path
import ctypes as ct
import subprocess as sp


class Thermal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder=TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        root=Path(cls.folder.name)
        ff=root/'bin'
        ff.mkdir()
        for k,name in ((t.SRC,'thermometer'),(b.CPP,'periodic')):
            sp.run(['/usr/bin/cc','-std=c17','-Werror','-Wall','-Wextra','-Wpedantic','-shared',
                  '-fPIC','-O2','-ffp-contract=off',k,'-o',ff/(name+'.so'),'-lm'],check=True)
        for k in (b,t):
            prev=k.OUT
            k.OUT=root
            try:k.connect()
            finally:k.OUT=prev

    def test_step_steady_and_arbitrary_period(self):
        proof=b.analytic()
        self.assertEqual(len(proof),12)
        self.assertLess(max(abs(t['delta'])for t in proof),1.e-9)
        gen=np.random.default_rng(0)
        x=b.z.Cycle(gen.uniform(size=(50,3)),gen.uniform(size=(50,3)),20,.01).verify()
        modes=[(.3,.001),(1.,.05),(4.,12.),(1.6,0.)]
        for n in (0,1,7,115):
            result=b.response(x,(n+1)*.5,modes,range(3))
            # Independent finite series for past samples at each point
            # in a period. No assumption about the initial temperature.
            duty=np.vstack([x.high,*([x.low]*n)])
            for tick in (0,2,31,49,50 if n else 0,len(duty)-1):
                j=(tick-np.arange(len(duty)))%len(duty)
                v=np.zeros(3)
                for r,tau in modes:
                    if not tau:v+=duty[tick]*r
                    else:
                        weights=np.exp(-x.dt*np.arange(len(duty))/tau)
                        v+=r*np.average(duty[j],axis=0,weights=weights)
                off=tick if tick<100 else 149
                np.testing.assert_allclose(result[off],v,rtol=2.e-12)
            if n:
                self.assertTrue(np.all(result[150:]+1.e-10>=result[50:100]))
                self.assertTrue(np.all(result[150:]+1.e-10>=result[100:150]))
        with self.assertRaises(ValueError):b.response(x,1.1,modes,[0,1])

    def test_ratings(self):
        match('hot_cycle','bursts')
        ys=rows('hot_cycle-levels')
        self.assertEqual(len(ys),44)
        for r in ys:
            self.assertAlmostEqual(float(r['hi_torque']),34.56,delta=.14)
            self.assertAlmostEqual(float(r['lo_torque']),17.28,delta=.16)
            self.assertAlmostEqual(float(r['boost_motor']),1.5*.039*(480./float(r['gear']))**2,delta=.6)
            self.assertAlmostEqual(float(r['boost_bank']),
                   2*float(r['boost_card'])+float(r['neighbor']),places=8)
        runs=rows('bursts-units')
        self.assertEqual(len(runs),1080)
        def index(r):return (r['id'],r['period'],r['mount'],r['surface'])
        first={index(z):z for z in runs if z['terms']=='32' and z['bin']=='1'}
        for y in runs:
            base=first[index(y)]
            self.assertLess(abs(float(y['peak_C_50'])-float(base['peak_C_50'])),
                 .0003 if y['terms']=='64' else .24)
            self.assertAlmostEqual(float(y['peak_C_40'])+10.,float(y['peak_C_50']))
            self.assertEqual(y['pass50'],str(int(float(y['peak_C_50'])<=125.)))
            self.assertGreaterEqual(float(y['envelope_K']),0.)
        self.assertEqual(len(first),1008)
        # Confirm the earlier decision that case cooling alone is suspect.
        self.assertFalse(any(int(r['pass50']) for r in first.values() if r['surface']=='TGP20-slab'
           and ys[int(r['id'])]['gear']=='8' and ys[int(r['id'])]['on']=='0.24'))

    def test_thermal_filter_wrap_withdrawal_and_bad_config(self):
        for gear in (8,12):
            s=t.State()
            self.assertEqual(t.query(s,0xffffffff,50.,gear,True)[0],2)
            self.assertEqual(t.query(s,0,104.,gear,True)[0],1)
            self.assertEqual(t.query(s,2,50.,gear,True)[0],0)
            self.assertEqual(t.query(s,3,50.,gear,True)[0],0)
        for y in (dict(temp=float('nan')),dict(age_ms=101),dict(gear=9),dict(valid=False),
                  dict(shared=2),dict(qualified=0),dict(temp=134.)):
            self.assertEqual(t.query(t.State(),0,**{**dict(temp=50.,gear=8,shared=True),**y})[0],0)

    def test_physical_plate_sensor_response(self):
        steady=np.full((30000,1),22.)
        x=t.state_table(steady,(3.,10.,0),.2)
        for j,k in enumerate((.4,.5)):
            expected=66.*(1.-np.exp(-k/30.))
            sensed=66.*(1.-(30.*np.exp(-k/30.)-.2*np.exp(-k/.2))/29.8)
            self.assertAlmostEqual(x['input'][round(k/b.T)-1],expected,places=9)
            self.assertAlmostEqual(x['reading'][j],sensed,places=9)
        # Disable heat extraction. Check against stored joules.
        hot=t.state_table(steady,(1.e8,10.,0),.2)
        self.assertAlmostEqual(hot['input'][-1],1.1,places=7)

    def test_energy_screen_keeps_false_permission(self):
        match('thermometer')
        proof=rows('thermometer-comparison')
        self.assertEqual(len(proof),16)
        for y in proof:self.assertTrue(-1.e-8<=float(y['delta'])<=float(y['width'])+1.e-7)
        self.assertEqual({v['logic']for v in rows('thermometer-screen')},{'1'})
        cases=rows('thermometer-cases')
        self.assertEqual(len(cases),1632)
        def scenario(name):return [r for r in cases if r['scenario']==name and r['law']=='meter']
        self.assertFalse(any(int(r['above']) for r in scenario('ok')+scenario('blocked')))
        self.assertEqual(sum(int(r['first_stop'])==40 for r in scenario('missing')),64)
        self.assertEqual(sum(int(r['above'])>0 for r in scenario('quiet')),64)
        self.assertEqual(sum(int(r['false_high'])>0 for r in scenario('contact')),16)
        self.assertEqual(sum(int(r['above'])>0 for r in scenario('slow')),26)
        self.assertTrue(all(int(r['boosts'])==3 for r in cases if r['scenario']=='ok'
                       and r['law']=='timer'))
