import csv
import json
import unittest

import numpy as np

from reve.lab import fit_search as fs,matched,relative,sar
from reve.lab.records import digest,EVIDENCE
from reve.controller import shape,identify


class Shape(unittest.TestCase):
    def test_evidence(self):
        for study in ['matched','fit-search','sar']:
            m=json.loads((EVIDENCE/(study+'.json')).read_text())
            for box in ['inputs','outputs']:
                for k,sha in m[box].items():
                    self.assertEqual(digest(k),sha,k)
        self.assertEqual(m['results']['points'],2492496)
        self.assertEqual(m['results']['rounding'],0)

    def test_sparse_and_dense_bases_agree(self):
        x=np.array([[-100,-7,12],[10.,0.,18.],[31.5,.5,-2.9]])
        knots=np.arange(-30,31,5)
        i,w=shape.design(x,knots)
        z=np.zeros((len(x),3*len(knots)))
        np.add.at(z,(np.arange(len(x))[:,None],i),w)
        np.testing.assert_allclose(z,identify.hats(x,knots).reshape(len(x),-1))
        np.testing.assert_allclose(w.sum(axis=1),3.)

    def test_rank_region_and_held_extra_errors(self):
        d=relative.draw('H','fast','development',9142)
        p=fs.Policy(1200,.25,16,.8)
        quiet,m,a,r=fs.recording(d,'development',9142,p)
        base=identify.zero(quiet,d.code,inhibited=True,still=True,supported=True,witness=True)
        fit=shape.inverse(base,m,pitch=p.pitch)
        np.testing.assert_allclose(fit.convert([base.zero]),0.)
        self.assertLess(fit.residual,1.5)
        self.assertFalse(fit.absolute)
        self.assertTrue(fit.anchored(a,r).absolute)
        held=m.copy()
        held[::5]+=2
        line=np.linspace(-400.,400.,900)[:,None]*np.array([[1,-.5,-.5]])+base.zero
        for corrupt in [m[:175],m*.1,held,line]:
            with self.assertRaises(identify.Refusal):
                shape.inverse(base,corrupt)
        with self.assertRaises(identify.Refusal):
            shape.inverse(fit,m)

    def test_matching_speeds_and_hidden_band(self):
        for k in matched.MOTORS:
            w=matched.motion(k,20.)
            t=matched.closed.mt.ap.machine(k,w)
            self.assertAlmostEqual(t.speed*t.pairs,40*np.pi)
        with open(EVIDENCE/'matched.csv') as f:
            rows={(r['drive'],int(float(r['electrical_Hz']))):r for r in csv.DictReader(f)
                   if r['study']=='factory'}
        a,b=[rows['M83',n] for n in (100,120)]
        self.assertGreater(float(a['median_band_mA']),10.)
        self.assertLess(float(b['median_band_mA']),2.)
        self.assertLess(abs(float(a['median_variation_mA'])-float(b['median_variation_mA'])),1.)

    def test_binary_carry_can_hide_a_code(self):
        w=sar.BITS.copy()
        edge=sar.ladder(w)
        np.testing.assert_array_equal(edge,np.arange(-2047.5,2047.))
        v=np.array([-3000.,-2047.5,-.5,.5,3000.])
        np.testing.assert_array_equal(sar.decisions(v,w),[-2048,-2047,0,1,2047])
        w[-1]-=1.75
        edge=sar.ladder(w)
        self.assertEqual(edge[2046],edge[2047])
        trial=np.linspace(-3.,.75,655)
        word=sar.decisions(trial,w)
        np.testing.assert_array_equal(word,np.searchsorted(edge,trial,side='right')-2048)
        self.assertNotIn(-1,word)
        w[-1]+=4.
        self.assertGreater(np.diff(sar.ladder(w)).max(),3.)

    def test_equal_budget_preserves_misses(self):
        with open(EVIDENCE/'fit-search.csv') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),244)
        self.assertEqual(rows[0]['name'],'1200/0.25/16/0.8')
        self.assertTrue(all((fs.SHOTS%int(r['trials']))==0 for r in rows))
        self.assertEqual(next(r['missed'] for r in rows if r['name']=='600/0.00/24/prior'),'66')
