"""Analytic circuit checks and deliberate connector defects, independent of the mesh."""
import unittest
import numpy as np
from socket_power import (balance,checked_pins,initial,contacts,grouping,variations,resistors,
                          calculate,OUT,read,RAILS,actual,stages,feedback)
from guard_screen import shifted


class MeshFree:
    """Ideal planes. Retain the voltage of each regulator at its feedback point."""
    case='high'
    name='flat'
    def __init__(self):
        self.pin={k:{p:self.get(k,None) for p in contacts(k)} for k in RAILS}

    def gnd(self,key,n):
        return 7.

    def get(self,k,node):
        return 7. if k=='GND' else stages[k].absolute(7.,7.)


class ContactSharing(unittest.TestCase):
    def test_inverse_series_resistance(self):
        # Open circuit 100 mV, loaded with .6 A. Two independent paths
        # (3+7) and (8+12) milliohms in parallel.
        z=np.diag([3.,8.])
        for b in (np.array([.6,0.]),np.array([.1,.5])):
            amps,v=balance(z,100.-z@b,b,[[1],[1]],[7,12])
            np.testing.assert_allclose(amps,[.4,.2],atol=1.e-10)
            self.assertAlmostEqual(v[0],96.)

    def test_open_and_divert(self):
        # Retain demand from both contacts with a common trace of 5 mΩ.
        z=np.array([[8.,5.],[5.,7.]])
        b=np.array([.45,.15])
        args=(z,100.-z@b,b,[[1],[1]])
        amps,v=balance(*args,[np.inf,8.])
        np.testing.assert_allclose(amps,[0.,.6],atol=1.e-10)
        self.assertAlmostEqual(v[0],91.)
        for r in ([np.inf,np.inf],[0.,1.],[np.nan,1.],[-1.,1.]):
            with self.assertRaises(ValueError):
                balance(*args,r)

    def test_one_low_contact_threshold_and_sign(self):
        from socket_limits import response,crossing
        # Five paths, 45 mΩ each, no trace drop. The changed path carries
        # .3 A and the other four share the remaining .7 A.
        z=np.zeros((5,5))
        m=np.ones((5,1))
        for sign in (-1,1):
            h=response(z,m,45.)
            limit=crossing(.2*sign,h[0,0],45.)
            self.assertAlmostEqual(limit,45.*.7/(4.*.3))
            a,_=balance(z,[0.]*5,[.2*sign]*5,m,[limit]+[45.]*4)
            self.assertAlmostEqual(a[0],.3*sign)
            self.assertAlmostEqual(a[-1],.175*sign)
            # Split the same series resistance into copper and a contact.
            h=response(z,m,45.+20.)
            self.assertAlmostEqual(crossing(.2*sign,h[0,0],45.),65.*.7/(4.*.3)-20.)
        with self.assertRaises(ValueError):
            crossing(.2,0.,20.)

    def test_balance_resistors_and_open_ends(self):
        from socket_options import peers,patterns
        self.assertEqual(len(set(patterns(False))),32)
        self.assertEqual(len(set(patterns(True))),80)
        r,p=peers('LLHHX',100.,5.)
        self.assertEqual(r.tolist(),[108.,108.,197.,197.,np.inf])
        self.assertEqual(p.tolist(),[98.,98.,102.,102.,0.])
        for bad in ('HHHH','HHLLXQ','HLLXY','HHHXX'):
            with self.assertRaises(ValueError):
                peers(bad,100.,0.)

    def test_ground_circulates_in_both_directions(self):
        # A 10 mV difference pushes .5 A round a 20 mΩ return loop.
        # Adding a common reference offset changes only the common point.
        for gauge in (-3200.,0.,5300.):
            amps,v=balance(np.diag([1.,1.]),np.array([10.,0.])+gauge,[0.,0.],[[1],[1]],[9.,9.])
            np.testing.assert_allclose(amps,[.5,-.5],atol=1.e-11)
            self.assertAlmostEqual(v[0],5.+gauge)

    def test_bank_loads_stay_separate(self):
        b=[.02,.04,.02,.08,.07,.01]
        r=[10.,10.,np.inf,10.,10.,30.]
        amps,v=balance(np.zeros((6,6)),np.full(6,3300.),b,grouping('3V3'),r)
        np.testing.assert_allclose(amps,[.03,.03,0.,.1,.06,.02],atol=1.e-10)
        np.testing.assert_allclose(v,[3299.7,3299.,3299.4],atol=1.e-10)
        r[3]=np.inf
        with self.assertRaises(ValueError):
            balance(np.zeros((6,6)),np.full(6,3300.),b,grouping('3V3'),r)

    def test_assignment_and_disconnection(self):
        board=read(OUT/'live'/'board.json')
        checked_pins(board)
        next(p for p in board['J2501']['pads'] if p['pin']=='54')['net']='GND'
        with self.assertRaises(ValueError):
            checked_pins(board)
        self.assertEqual(len(set(variations())),152)
        self.assertAlmostEqual(initial(True)['5V'].sum(),1.)
        self.assertAlmostEqual(initial(False)['GND'].sum(),-.56)
        for net in RAILS:
            for i,p in enumerate(contacts(net)):
                r=resistors(net,p,20.,None)
                self.assertEqual(np.where(np.isinf(r))[0].tolist(),[i])

    def test_supply_and_return_both_cost_voltage(self):
        op=MeshFree()
        cfg=actual()
        paths={k:{'r_mOhm':np.zeros((len(contacts(k)),)*2)} for k in RAILS}
        paths['GND']['ground_feedback_mOhm']=np.zeros((4,17))
        a,p=calculate(op,paths,('equal',None,20.,20.,0.),cfg)
        self.assertEqual(len(p),28)
        self.assertEqual(a['excess_contacts'],0)
        self.assertAlmostEqual(a['ground_A'],1.18/17)
        self.assertAlmostEqual(a['total_contact_mW'],20.*(.2+6*.03**2+1.18**2/17))
        for rail,tag,drop in [('5V','core_low_mV',4.),('3V3','bank_min_mV',.6)]:
            terminal=op.get(rail,None)-7.+shifted(op,cfg,rail,-1)
            self.assertAlmostEqual(a[tag],terminal-drop-20.*1.18/17)
        b,_=calculate(op,paths,('low','J2501.54',45.,5.,0.),cfg)
        self.assertAlmostEqual(b['input_A'],9./13.)
        self.assertEqual(b['excess_contacts'],1)


if __name__=='__main__':
    unittest.main()
