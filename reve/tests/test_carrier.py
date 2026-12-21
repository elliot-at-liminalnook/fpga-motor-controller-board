import csv
from dataclasses import replace
import unittest
import numpy as np

from ..lab import carrier as b,carrier_fit as fit,slots as s,slot_search as search
from ..lab import couple as c,terminal as t,wire
from ..lab.records import EVIDENCE


class Deadlines(unittest.TestCase):
    def test_matrix_matches_both_loop_cuts(self):
        f=np.array([41.,392.,812.,1812.,5190.,12150.,28880.])
        for name,v in fit.methods().items():
            for x in (b.rp.Cell('MAD',1.24,.79,1.01,.017),b.rp.Cell('M83',.73,1.34,.99,.028),
                      b.rp.Cell('GBM',wait=.021,axis='u')):
                L,G,mean,end,read,*_=b.freq(x,v,f)
                M,N,Y,Z=b.realization(x,v)
                a=np.stack([Y@np.linalg.solve(np.eye(len(M))*np.exp(2j*np.pi*b.TS*freq)-M,N)+Z
                             for freq in f])
                np.testing.assert_allclose(a[:,[0,1,3],0],np.stack([mean,end,read],axis=1),
                    rtol=1.e-11,atol=2.e-11,err_msg=name)
                np.testing.assert_allclose(a[:,2,1],-L/(1.+L),rtol=1.e-11,atol=2.e-11)
                np.testing.assert_allclose(a[:,2,2],-G/(1.+G),rtol=1.e-11,atol=2.e-11)

    def test_known_bad_plain_response(self):
        x=b.rp.Cell('M83',wait=b.SHIFT)
        for n,hz in ((0,3150.),(1,1900.)):
            p=b.profile(x,b.Fit(n,hz,(1.,)))
            self.assertGreater(p['issue_margin'],60.)
            self.assertLess(p['stage_margin'],45.)
            self.assertFalse(p['good'])

    def test_selected_profiles(self):
        with (EVIDENCE/'carrier-refine.csv').open() as f:
            entries=list(csv.DictReader(f))
        self.assertGreater(len(entries),200)
        for row in entries:self.assertEqual(row['first'],row['after'])
        for p in fit.methods().values():
            if any(p.taps):
                self.assertAlmostEqual(sum(p.taps),1.,places=6)
                self.assertLess(np.linalg.norm(p.taps),np.sqrt(10.))


class TimingHistory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not all((c.OUT/f'bin/{name}.so').exists() for name in ('slots','wire')):
            raise unittest.SkipTest('build slot_search first')
        cls.fn=wire.connect()
        cls.lib=s.connect()
        cls.method=fit.methods()
        cls.slow=s.rc.code_to_set('rapid1')

    def execute(self,key,idx=3462,case='positive',k='D50',n=200,sensor='none',**options):
        x=c.prepare(self.fn,'development',idx,c.Spec(motor=k,n=n,reader='core',
                       sensor=sensor,case=case))
        return s.run(self.lib,x,t.power('G','development',idx),t.Capture(),self.method[key],
                     self.slow,**options)

    def test_slot_order(self):
        for key in ('fast_mid','late_mid'):
            out,w,extra=self.execute(key)
            self.assertFalse(out['fault'])
            actual=extra['sample'].ravel()
            np.testing.assert_array_equal(actual,np.arange(len(actual))-1-self.method[key].lag)
            np.testing.assert_allclose(extra['q'].mean(axis=1),w['q'],atol=2.e-11,rtol=2.e-11)
            np.testing.assert_allclose(extra['torque'].mean(axis=1),w['torque'],atol=2.e-11,rtol=2.e-11)
            self.assertLess(max(abs(w['balance'])),1.e-11)

    def test_clipped_works_only_on_arrival(self):
        for key in ('fast_mid','late_mid'):
            out,w,obs=self.execute(key,sensor='rail',begin=85)
            self.assertEqual(out['at'],85)
            self.assertNotEqual(out['fault'],0.)
            self.assertTrue(w['accepted'][:85].all())
            self.assertFalse(w['accepted'][85:].any())
            n=1+self.method[key].lag
            self.assertTrue((obs['peak'][85,:n]>0).all())
            self.assertTrue((obs['peak'][85,n:]==0).all())

    def test_permission(self):
        cmd=c.request(c.Spec(motor='D50',n=200))
        cmd[90,3]=0.
        for name in ('fast_mid','late_mid'):
            z,w,a=self.execute(name,cmd=cmd)
            self.assertEqual((z['fault'],z['at']),(1.,90.))
            self.assertFalse(a['peak'][90:].any())
            self.assertFalse(w['accepted'][90:].any())

    def test_short_windows_are_causal(self):
        for n in (1,2,5,8,17,24):
            z,w,samples=self.execute('fast_full',samples=n)
            self.assertEqual(z['fault'],0.)
            self.assertLess(max(abs(w['balance'])),1.e-11)
            self.assertTrue((w['accepted']==1.).all())
            np.testing.assert_array_equal(samples['sample'].ravel(),np.arange(600)-1)
            tripped,w,_=self.execute('fast_full',samples=n,sensor='rail',begin=80)
            self.assertEqual((tripped['at'],tripped['fault']),(80.,4.))
        for n in (0,26,-1):
            with self.assertRaises(ValueError):self.execute('fast_mid',samples=n)

    def test_previous_command_only(self):
        cmd=c.request(c.Spec(motor='D50',n=200))
        other=cmd.copy()
        other[88:,0]=-3.
        for k in ('fast_mid','late_mid'):
            z,a,r=self.execute(k,cmd=cmd)
            zz,v,q=self.execute(k,cmd=other)
            self.assertFalse(z['fault'] or zz['fault'])
            for field in r:
                np.testing.assert_array_equal(r[field][:88],q[field][:88])
            self.assertNotEqual(r['issued'][88,0],q['issued'][88,0])
            # Same record for the first slot and for one more if queued.
            n=self.method[k].lag+1
            np.testing.assert_array_equal(r['amps'][88,:n],q['amps'][88,:n])
            self.assertNotEqual(r['amps'][88,n],q['amps'][88,n])
