import csv
import json
import unittest
from unittest import mock

import numpy as np

from reve.controller import density,identify,ladder,station
from reve.lab import shapes,voltage,voltage_search as s,voltage_check as vc
from reve.lab.records import EVIDENCE,digest


class Voltage(unittest.TestCase):
    def test_same_observation_different_physics(self):
        out=voltage.collision()
        self.assertGreater(out['unit_step_error'],2.)
        self.assertLess(out['interval_error_up'],1.e-8)
        self.assertGreater(out['examples'][-1]['third_rms_mA'],10.)
        word=density.X
        x=np.arange(0.,1.,.0013)
        ref=np.searchsorted(word,x)
        altered=np.searchsorted(voltage.m(word,1.002),voltage.m(x,1.002))
        np.testing.assert_array_equal(ref,altered)

    def test_ladder_works_with_mismatched_resistors(self):
        choice=voltage.Bank(tolerance=.05,on_ohm=0.,channel_ohm=0.,rail_ohm=0.,
                            leakage_nA=0.,common=0.,offset=0.)
        v=voltage.voltages('development',615,choice)
        residual=ladder.subtract_linear(v)
        self.assertLess(max(abs(residual)),1.e-9)
        drift=voltage.voltages('development',615,voltage.Bank(fraction=.002))
        self.assertGreater(max(abs(ladder.subtract_linear(drift))),.5)

    def test_linear_time_inverse(self):
        x=np.clip(density.X,.01,.99)
        n=2**25
        clock=np.log(99.)
        # Quantize transition times to the nearest sample. Independent
        # rounding per bin creates and destroys samples within the sweep.
        rise=np.r_[0.,np.log(.99/(1-x))/clock,1.]
        fall=np.r_[0.,1.-np.log(.99/x)/clock,1.]
        h=np.diff(np.rint(np.stack([rise,fall])*n),axis=1)
        np.testing.assert_array_equal(h.sum(axis=1),[n,n])
        result=density.learn(h)
        self.assertLess(result.largest,.0002)
        with self.assertRaises(identify.Refusal):
            density.learn(h[:,::-1])
        with self.assertRaises(identify.Refusal):
            density.learn(np.zeros_like(h))

    def test_station_rejects_wiring_and_clips(self):
        d=shapes.source('H','smooth',505,'development')
        bad=voltage.scale_data(d,'development',505,25,wrong=True)
        with self.assertRaises(identify.Refusal):
            station.scale(voltage.neutral(),[bad],d.code)
        clip=np.zeros((3,4096))
        clip[:,0]=512
        with self.assertRaises(identify.Refusal):
            density.tables(voltage.neutral(),clip,np.ones(3))
        with self.assertRaises(identify.Refusal):
            density.bridge(voltage.neutral(),*bad,0.)

    def test_candidate_binding(self):
        stamp=json.loads((EVIDENCE/'voltage-search.json').read_text())
        for k in ['inputs','outputs']:
            for path,token in stamp[k].items():self.assertEqual(digest(path),token,path)
        self.assertEqual(stamp['results']['prioritized']['key'],vc.RECIPE.key())
        with open(EVIDENCE/'voltage-search.csv') as f:
            grid=list(csv.DictReader(f))
        self.assertEqual(len(grid),144)
        self.assertEqual([int(r['misses']) for r in grid if r['key']=='both/16/2/1'],[18])

    def test_merchant_motor_gets_heavy_threshold_and_single_speed(self):
        def missing(fn,capture,path,seed):
            self.assertTrue(np.isfinite(capture.motion))
            return {'stop':-10}
        dummy=[(25,{'initial':None})]
        with mock.patch.object(vc,'attempt',return_value=None),\
             mock.patch.object(vc,'setups',return_value=dummy),\
             mock.patch.object(vc.meter,'simulate',side_effect=missing):
            rows=vc.block((None,1605,'M83'))
        self.assertEqual(len(rows),20)
        self.assertEqual({abs(r['request_A']) for r in rows},{.05})
        self.assertEqual(len({r['Hz'] for r in rows}),2)
        self.assertEqual(sum(r['mean_miss'] for r in rows),20)
