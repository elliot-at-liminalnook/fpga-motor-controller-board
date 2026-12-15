"""Check the observation window independently of the emulated timing code."""
from dataclasses import replace
import math
import unittest

import numpy as np

from revc import count_drive as d, pulse_carry as pc
from revc.held import Mismatch


def synthetic():
    ref = d.ref.Run(request=0.,speed=0.,n=6,frames=200,tail_n=60)
    r = d.Run(ref,12,26.1)
    t = {k:np.zeros(ref.frames) for k in d.KEYS}
    t['active'][:] = 1.
    for k in ('a','b','c','a2','b2','c2'):t[k][:] = 700.
    t['frame'] = np.arange(ref.frames)
    return r,t


class Drive(unittest.TestCase):
    def test_aligned_trajectory(self):
        cases = list(d.examples())
        self.assertEqual(270,len(cases))
        self.assertEqual(len(cases),len({r.name for r in cases}))
        for i,(defn,p,k,angle) in enumerate(pc.points()):
            triple = cases[i*3:(i+1)*3]
            self.assertEqual(d.SLOTS,tuple(r.mode for r in triple))
            self.assertEqual(len({r.case for r in triple}),1)
            run = triple[0]
            self.assertEqual(run.case.n,defn.groups)
            self.assertAlmostEqual(run.case.request,p.amps*k)
            # Integrate the imposed speed to the center of frame 600.
            elapsed = sum(min(1.,max(0.,(j+.5-27.)/60.)) for j in range(600))+.5
            phase = math.degrees(run.case.speed*run.gear*7.*50.e-6)
            self.assertAlmostEqual(math.remainder(run.case.angle+phase*elapsed-angle-600.*phase,360.),0.)
            raw = run.line().split()
            self.assertEqual(len(raw),40)
            self.assertAlmostEqual(sum(float(raw[j]) for j in (9,15,16,17)),p.axis.Rs)
            self.assertAlmostEqual(float(raw[10]),p.inductance*1.e6)
            self.assertEqual(int(raw[12]),p.axis.G)
            self.assertEqual(run.case.slack,1992 if defn.groups==6 else 1892)

    def test_sliding_not_blocked(self):
        r,w = synthetic()
        w['q'][:140] = 5.
        w['q'][151:171] = .06
        data = d.evaluate(r,w)
        self.assertAlmostEqual(data['max_1ms_mA'],60.)
        self.assertAlmostEqual(data['mean_error_mA'],20.)
        self.assertEqual(data['scored'],60)
        self.assertEqual(data['assessment'],'inside')
        w['q'][180] = .0001
        self.assertEqual(d.evaluate(r,w)['assessment'],'outside')

    def test_trip_has_precedence(self):
        r,w = synthetic()
        w['trip'][166:] = 1.
        w['fault'][167:] = 1.
        w['active'][168:] = 0.
        for k in ('a','b','c','a2','b2','c2'):w[k][167:] = 0.
        result = d.evaluate(r,w)
        self.assertEqual((result['assessment'],result['first_stop'],result['analog']),('stopped',167,166))
        w['rc'][-1] = 1.
        with self.assertRaises(Mismatch):d.evaluate(r,w)
        w['rc'][-1] = 0.
        w['active'][-1] = 1.
        with self.assertRaises(Mismatch):d.evaluate(r,w)

    def test_remainder_and_count_bounds(self):
        r,w = synthetic()
        w['b2'][-12] += 1.
        with self.assertRaises(Mismatch):d.evaluate(r,w)
        mid = replace(r,mode='middle')
        self.assertEqual(d.evaluate(mid,w)['different'],1)
        w['b2'][-12] += 1.
        with self.assertRaises(Mismatch):d.evaluate(mid,w)
        for key,value in [('a',111.),('a',1289.),('rb',2048.),('ra',-2049.)]:
            r,w = synthetic()
            w[key][4] = value
            with self.assertRaises(Mismatch):d.evaluate(r,w)

    def test_parameters(self):
        r,_ = synthetic()
        for k,x in [('gear',11),('span',60.),('wire',-1.e-9),('mode','unknown'),('lead',1.6),
                    ('inductance',0.),('supply',float('nan')),('case',replace(r.case,carrier=5))]:
            with self.assertRaises(Mismatch):replace(r,**{k:x}).line()

    def test_comparison_enrollment(self):
        cases = list(d.anchors())
        self.assertEqual(len(cases),75)
        self.assertEqual({r.case.label for r in cases if r.case.motor=='H'},
                         {'normal','maximum','gentle_still','back_still','zero','step','half','common',
                          'invert','repeat','lost','disable','rail'})
        self.assertEqual(sum(r.mode=='plain' for r in cases),25)

    def test_malformed_output(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        r,_ = synthetic()
        with TemporaryDirectory() as temp:
            with self.assertRaises(Mismatch):
                d.packet(lambda *args:'10 20 other 0',Path(temp),[r])

    def test_selected_sampling(self):
        examples = list(d.examples())
        self.assertEqual(len(list(d.challenges(examples))),48)
        for item in examples:
            new = d.schedule(item)
            r = new.case
            self.assertEqual(item.case.shift,1344)
            self.assertIn(r.n,(6,7))
            final = round(8400*(r.n-.5)/r.n)-r.shift
            self.assertEqual(final,5632 if r.motor=='H' else 6120)
            self.assertAlmostEqual(r.lag,144.6863119017)
            self.assertEqual(r.slack,8400-final-52)
            self.assertEqual(d.schedule(item,1).case.shift,r.shift-4)
            self.assertEqual(d.schedule(item,-1).case.shift,r.shift+4)
            self.assertEqual(replace(new,case=replace(r,shift=item.case.shift,lag=item.case.lag)),item)
        with self.assertRaises(Mismatch):d.schedule(examples[0],ticks=15)
        with self.assertRaises(Mismatch):d.schedule(examples[0],lag=0.)
