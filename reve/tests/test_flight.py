"""Contact timing, reflected inertia and electrical feasibility are separate questions."""
from .test_hot import rows,match,np,unittest
from .test_feed import number,chosen
from ..lab import flight as f


class Flight(unittest.TestCase):
    def test_mass_projection(self):
        for k in [6,8,12,14,16]:
            r=f.l.Body(gear=k)
            m,y=f.direct(r)
            J=r.rotor*(k/r.reach)**2
            mobility=np.linalg.inv([[r.mass+J,-J],[-J,r.foot+J]])[1,1]
            self.assertAlmostEqual(m,1./mobility)
            self.assertAlmostEqual(.5*y*y/r.ground,.5*m*r.speed**2+
                 m*f.l.G*(r.clearance+y/r.ground),places=10)

    def test_electrical_and_touch_checks(self):
        match('flight')
        trials=rows('flight-cases')
        self.assertEqual(len(trials),256)
        self.assertLess(max(abs(float(r['balance_J']))for r in trials),1.e-8)
        self.assertLess(max(abs(float(r['bridge_abs_J']))for r in trials),.001)
        self.assertEqual(number(trials,profile='same',stable=1),0)
        for k in ['short','long','tall']:
            self.assertEqual(number(trials,profile=k,stable=1),64)
        fast=chosen(trials,speed='1.2',profile='long')
        self.assertEqual((number(fast,good=1),number(fast,clear=1),number(fast,pre=1)),(28,2,19))
        slow=chosen(trials,speed='0.6',profile='long')
        self.assertEqual([sum(float(r['pre_N'])>4*8.35*f.l.G for r in sub)
                          for sub in [fast,slow]],[28,2])
        self.assertEqual(number(trials,speed='1.2',profile='short',good=1),0)
        for t in fast:
            self.assertLess(abs(float(t['total_J'])),1.e-7)
            self.assertEqual(int(t['impact']),int(float(t['ground'])>4*8.35*f.l.G))

    def test_search_does_not_always_pick_a_success(self):
        match('touchdown','arrival')
        from ..lab import touchdown as t
        self.assertEqual(len(t.choices()),3649)
        self.assertTrue(set(t.CONFIRMATION).isdisjoint(t.SELECTION))
        quick=rows('touchdown-rank')
        self.assertEqual((len(quick),quick[0]['id'],quick[0]['clear']),(3649,'340','4'))
        results=rows('arrival-cases')
        self.assertEqual(len(results),176)
        self.assertEqual((number(results,id=340,clear=1),number(results,id=340,bad=1)),(4,4))
        self.assertEqual((number(results,id=229,clear=1),number(results,id=229,good=1)),(0,16))
        self.assertGreater(sum(r['estimated_settle']!=r['good']for r in results),0)
        self.assertTrue(all(r['early']==''for r in results if r['scheduled']=='1'))
