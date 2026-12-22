"""Reject infeasible effort and do not use the 12:1 extrapolation at high speed."""
import itertools
from .test_hot import rows,match,np,unittest
from .test_feed import chosen,number
from ..controller.effort_profile import Joint
from ..lab import quartet as q,quartet_fresh as fresh


class GroupTest(unittest.TestCase):
    def test_signed_request_checks_before_rounding(self):
        for k,g,mode,floor in itertools.product([.001,.08,.92],[1,8,10,12],[1,7],[2000,60000]):
            a=Joint(g,k,mode,floor)
            bound=q.grants.room_mA(floor,mode)
            for sign in (+1.,-1.):
                self.assertEqual(a.request(sign*(bound-.01)*.001*k*g),sign*bound)
                with self.assertRaises(ValueError):a.request(sign*(bound+.01)*.001*k*g)
        for v in [False,0.,-1.,np.nan,np.inf]:
            with self.assertRaises(ValueError):Joint(10,v,1,1000).request(.01)
            with self.assertRaises(ValueError):Joint(v,.08,1,1000).request(.01)
        for v in (True,'zero',np.inf,np.nan,1.e308):
            with self.assertRaises(ValueError):Joint(10,.08,1,1000).request(v)

    def test_frozen_ranking(self):
        match('quartet','quartet_fresh')
        selected=rows('quartet-groups')
        self.assertEqual((len(selected),number(selected,passed=1)),(144,95))
        self.assertEqual(number(selected,fits=0,code=''),24)
        self.assertEqual(number(selected,speed=24.,ratio=12,passed=0,eligible=0),24)
        actual=fresh.leaders()
        for speed,effort in itertools.product(q.SPEEDS,q.AIMS):
            name=(10,.25)if effort==38.4 else (8,-1.)
            self.assertIn(q.Aim(speed,effort,*name),actual)
            for choice in actual:
                cases=chosen(selected,**q.asdict(choice))
                self.assertEqual(number(cases,passed=1),6)

    def test_unknown_motors_vs_installation(self):
        z=rows('quartet_fresh-groups')
        self.assertEqual(len(z),264)
        self.assertEqual(number(z,lot='challenge',slices=100,passed=1),43)
        base=chosen(z,lot='confirmation',speed=24.,effort=38.4,slices=100)
        self.assertEqual(number(base,route='mid',passed=1),8)
        self.assertEqual(number(base,route='joint',passed=1),0)
        self.assertEqual(number(base,route='soft',passed=1),0)
        self.assertLess(min(float(t['minimum']) for t in chosen(base,route='mid')),40.02)
        for r in chosen(base,route='fixed'):
            tag='typical'if float(r['src_resistance'])==.005 else'mid'
            candidate,=chosen(base,device=r['device'],route=tag)
            self.assertGreater(float(r['spread']),float(candidate['spread']))
        for case in ('broken','none','hot_release'):
            self.assertEqual(number(z,route=case,code=8058,passed=0),4)
        self.assertEqual(number(z,route='low_C',physical=1,service=0),4)
        self.assertEqual(number(rows('quartet_fresh-grid'),stable=1,same=1),8)

    def test_no_unscored_success(self):
        for stem in ('quartet','quartet_fresh'):
            fleet=rows(stem+'-groups')
            for r in fleet:
                self.assertEqual(int(r['passed']),int(all(int(r[n])for n in (
                       'eligible','fits','physical','service','effort_ok'))))
                if int(r['passed']):
                    self.assertLessEqual(float(r['mean_error']),.05)
                    self.assertGreaterEqual(float(r['minimum']),40.)
                    self.assertLessEqual(float(r['maximum']),47.)
                    self.assertLess(float(r['branch_amps']),36.)
                    self.assertLessEqual(float(r['source_max']),120.)
                    self.assertLessEqual(float(r['phase']),72.)
                    self.assertLessEqual(float(r['dump_max']),80.)
                    self.assertLessEqual(float(r['highest']),15000.000001)
            devices=rows(stem+'-drives')
            self.assertEqual(len(devices),4*len(fleet))
            for d in devices:
                r=fleet[int(d['id'])]
                if int(r['passed']):
                    for name,requested in [('push',float(r['effort'])),('brake',-19.2)]:
                        self.assertAlmostEqual(abs(float(d[name+'_mean'])/requested-1.),
                                                 float(d[name+'_error']))
