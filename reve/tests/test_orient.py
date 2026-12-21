from dataclasses import replace
import unittest

import numpy as np

from ..controller import handoff as h
from ..lab import pickup as p,orient as o,orient_check as oc,couple as c,emf


class Spin(unittest.TestCase):
    def test_law_for_short(self):
        for key in c.DUTY:
            q,u,v=p.example(key,1.e-11)
            w=c.learn.winding(key)
            self.assertLess(abs(q*w.Lq/(-v*1.e-11)-1.),.000001)
            self.assertLess(abs(u),1.e-11)

    def test_windings_and_frozen(self):
        for s in (-1,1):
            for rate in (-.09,.13):
                n=8
                m=c.s.coast.Map(7*s,1,0.,(),0.,.045,(0j,.032j,.011,0.,.018),'detail')
                t=np.arange(-n,0)
                axis=.89+rate*t
                phi=s*axis
                peak=rate*m.K/(1.5*m.pairs*h.STEP)
                vector=np.exp(1j*phi)*m.waveform(phi)
                phases=peak*np.real(vector[:,None]*np.exp(-2j*np.pi*np.arange(3)/3))
                line=phases-np.roll(phases,-1,axis=1)
                r=h.Snapshot(t,line,axis-.015,np.full(n,rate*.97),30.,36.,.002,True,True)
                z=h.fit(r,m,n)
                self.assertTrue(z.valid,z.warning)
                np.testing.assert_allclose([z.turn,z.angle,z.acceleration],[rate,.89,0.],atol=1.e-10)
                for x in (replace(r,current_clear=False),replace(r,isolated=False),
                          replace(r,line=-line),replace(r,encoder_turn=np.zeros(n))):
                    self.assertFalse(h.fit(x,m,n).valid)
                with self.assertRaises(ValueError):h.fit(replace(r,tick=t-1),m,n)
                with self.assertRaises(ValueError):h.fit(replace(r,tick=t*0),m,n)


class Reentry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not all((c.OUT/f'bin/{name}.so').exists() for name in ('wire','orient','track')):
            raise unittest.SkipTest('Run orient_check first')
        cls.fn=c.wire.connect()
        cls.tracker=c.s.attach()
        cls.lib=o.connect()

    def test_first_negative_and_epoch(self):
        x=c.prepare(self.fn,'challenge',2850,c.Spec(motor='M83',case='positive',reader='poll'))
        aligned=o.project(self.tracker,x,'local',6)
        self.assertTrue(aligned.valid)
        before=oc.guided()
        now=before.start(x.b,aligned)
        z0=o.measure(self.lib,x,'before',before)
        z1=o.measure(self.lib,x,'after',now)
        self.assertEqual(z0['first_wrong'],0.)
        self.assertEqual(z1['first_wrong'],-1.)
        self.assertGreater(z1['early_q_min'],0.)
        bad=replace(now,epoch=now.epoch-50)
        end,w,trace=emf.simulate(self.lib,x,bad)
        self.assertEqual(end['at'],0.)
        self.assertNotEqual(end['fault'],0.)
        self.assertFalse(any(w['accepted']))

    def test_no_substitution_when_stationary(self):
        x=c.prepare(self.fn,'development',170,c.Spec(motor='D63',case='rest'))
        fit=o.project(self.tracker,x,'local',6)
        self.assertFalse(fit.valid)
        with self.assertRaises(ValueError):
            oc.guided().start(x.b,fit)

    def test_blind_direction(self):
        x=c.prepare(self.fn,'development',142,c.Spec(motor='D50',case='negative',reader='light'))
        lone=o.project(self.tracker,x,'local',6,'reverse')
        joint=o.project(self.tracker,x,'local',6,'together')
        self.assertFalse(lone.valid)
        self.assertTrue(joint.valid)
        self.assertGreater(p.compare(x,joint)['initial_deg'],179.)
