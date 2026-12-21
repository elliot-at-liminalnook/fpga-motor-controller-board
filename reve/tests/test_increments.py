import csv
import gzip
import hashlib
import json
import unittest

import numpy as np

from reve.lab import increments as lab,voltage
from reve.lab.records import digest,EVIDENCE,csv_text


class Increment(unittest.TestCase):
    def test_paired_failures(self):
        n=lab.N
        self.assertEqual(n,30)
        cases=[([.05]*n,1),([.05]*(n-1)+[0.],1),
               ([.05]*(n-2)+[0.]*2,0),([.05]*(n-1)+[None],0),
               ([.0399]*n,0),([.061]*n,0),([-.05]*n,0),
               ([.001]*(n-1)+[1.471],0)]
        for signs,expected in cases:
            self.assertEqual(lab.pair_summary(signs,.05)['pair_pass'],expected)
            rev=[None if a is None else -a for a in signs]
            self.assertEqual(lab.pair_summary(rev,-.05)['pair_pass'],expected)

    def test_second_stationary_estimate(self):
        for i in range(800,803):
            d,path,_=lab.setup('H',i,60)
            a=np.array([12.5,-.12,-12.38])
            mu,variance,bad=lab.quiet_stats(d,path,60,a)
            codes,w=voltage.expected(d,60,a[None])
            alt=voltage.transfer(codes,w,path.correction,path.code)
            np.testing.assert_allclose(mu,alt[0],atol=1.e-11,rtol=0.)
            self.assertGreater(variance.min(),0.)
            self.assertEqual(bad,0.)

    def test_frozen_inputs(self):
        for k,n in [('grid',31104),('increment',155520)]:
            m=json.loads((EVIDENCE/(k+'.json')).read_text())
            self.assertEqual(m['results']['episodes'],n)
            for box in ['inputs','outputs']:
                for p,sha in m[box].items():self.assertEqual(digest(p),sha,p)

    def test_recompute_every_condition_from_pairs(self):
        import math
        from itertools import islice
        from statistics import mean,stdev
        with gzip.open(EVIDENCE/'increment-trials.csv.gz','rt') as stream:
            conditions=list(csv.DictReader(stream))
        bad=[]
        with gzip.open(EVIDENCE/'increment-pairs.csv.gz','rt') as stream:
            runs=csv.DictReader(stream)
            for n,r in enumerate(conditions):
                batch=list(islice(runs,60))
                self.assertEqual({int(row.pop('condition')) for row in batch},{n})
                self.assertEqual(hashlib.sha256(csv_text(batch).encode()).hexdigest(),
                                 r['episodes_sha256'])
                deltas=[]
                recorded=[]
                for k in range(30):
                    first,last=batch[2*k:2*k+2]
                    self.assertEqual({first['changed'],last['changed']},{'0','1'})
                    self.assertEqual(first['repeat'],last['repeat'])
                    y=lambda a:float(a['bias'])*1000+int(a['changed'])*float(r['desired_mA'])
                    deltas.append((y(last)-y(first))*(1 if first['changed']=='0' else -1))
                    recorded.append((float(last['mean'])-float(first['mean']))*
                                    (1000 if first['changed']=='0' else -1000))
                logged=mean(recorded)
                span=2.0452296421*stdev(recorded)/math.sqrt(30)
                avg=mean(deltas)
                half=2.0452296421*stdev(deltas)/math.sqrt(30)
                for measured,want in [(logged,'change_mA'),(logged-span,'low_mA'),(logged+span,'high_mA')]:
                    self.assertLess(abs(measured-float(r[want])),.000001)
                # Independent bias fields preserve unrounded episode means.
                # The published nine-digit 10 A inputs round by <=50 nA each.
                self.assertLessEqual(max(abs(x-y) for x,y in zip(deltas,recorded)),.0001001)
                demand=float(r['desired_mA'])
                self.assertTrue(all(x*demand>0 for x in deltas))
                if abs(avg-demand)>.20*abs(demand) or abs(avg)<=half:
                    bad.append(n)
        self.assertEqual(len(conditions),2592)
        self.assertEqual(bad,[1740,1777])
        self.assertEqual([i for i,r in enumerate(conditions) if r['pair_pass']=='0'],bad)
