import csv
from dataclasses import replace
import gzip
import json
import unittest

import numpy as np
from reve.controller import service,decay,identify
from reve.lab import pulse,learn as lab,decay_search as ds
from reve.lab.records import EVIDENCE,digest


class Assignment(unittest.TestCase):
    def test_preflight_minimum(self):
        # A missing timing grid is a refused test. No numerical runner
        # may execute or use a prefix of that non-existent recording.
        rows=ds.compare_runs(None,174,'MAD','G',False)
        self.assertEqual(len(rows),36)
        for row in rows:
            self.assertTrue(row['preflight'])
            self.assertEqual(row['accepted'],0)
            self.assertEqual(row['estimated'],0)
            self.assertIn('pulse time',row['reason'])
        h,v=lab.external('MAD','G',True)
        self.assertLessEqual(v,h.approved.bus_ceiling)
        self.assertGreater(service.budget(h,1).peak,0.)

    def test_grid_stays_inside_hypothetical_authority(self):
        h,_=lab.external('M83','G',True)
        w=service.budget(h,4)
        self.assertLess(w.peak,h.approved.current_ceiling)
        self.assertGreater(w.samples.min(),w.lengths[-1]+h.release_s)
        for record in [replace(h,min_L=0.),replace(h,max_K=.5),
                       replace(h,release_s=1.),replace(h,decay_s=np.nan)]:
            with self.assertRaises(identify.Refusal):service.budget(record,4)
        for k in [dict(verified_support=False),dict(separate_veto=False),
                  dict(energy_J=w.energy*.999),dict(duration_s=w.duration*.999)]:
            with self.assertRaises(identify.Refusal):
                service.budget(replace(h,approved=replace(h.approved,**k)),4)
        slow,_=lab.external('P','I',True)
        self.assertLess(ds.allowed(slow,32).repeats,32)

    def test_relative_error_is_directional(self):
        b=pulse.Job(ohm=(.025,.03,.035),q_H=32e-6,u_H=14e-6)
        r,l=b.expected()
        # Rotating the inductance by 90 degrees preserves the eigenvalue
        # pair while it gives incorrect response in both principal axes.
        rot=np.array([[0.,1.],[-1.,0.]])
        m=decay.Model(r,rot@l@rot.T,0.,0.,0.,0.,1.,0.,0.)
        a,h=lab.score(m,b)
        self.assertLess(a,1.e-12)
        self.assertAlmostEqual(h,32/14-1)

    def test_search_raw_readback(self):
        stamp=json.loads((EVIDENCE/'decay-search.json').read_text())
        for group in ['inputs','outputs']:
            for p,token in stamp[group].items():self.assertEqual(digest(p),token,p)
        with gzip.open(EVIDENCE/'decay-search-trials.csv.gz','rt') as f:
            records=list(csv.DictReader(f))
        self.assertEqual(len(records),13824)
        keys=set()
        for r in records:
            k=tuple(r[x] for x in ('index','motor','supply','switch','repeats','block','method'))
            self.assertNotIn(k,keys)
            keys.add(k)
            if int(r['estimated']):
                ok=max(float(r['error_R']),float(r['error_L']))<=.05
                self.assertEqual(ok,bool(int(r['credible'])))
                self.assertEqual(not ok and bool(int(r['accepted'])),bool(int(r['false_accept'])))
            else:self.assertEqual(r['accepted'],'0')
            self.assertLessEqual(int(r['used']),int(r['repeats']))
            self.assertLessEqual(float(r['seconds'] or 0.),25.)
