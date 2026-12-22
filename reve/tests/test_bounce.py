"""A vertical servo is an additional actuator. Keep the earlier latch and limits."""
import unittest
from dataclasses import replace
import numpy as np

from .test_balance import EVIDENCE,manifest,json,rows
from ..lab import rebound as r


class Vertical(unittest.TestCase):
    def test_replay(self):
        for stage,attempts,experiments in [('challenge',41,1189),('confirmation',312,936)]:
            file='bounce_'+stage
            meta=json.loads((EVIDENCE/(file+'.json')).read_text())
            for k in ('inputs','outputs'):self.assertEqual(manifest(meta[k]),meta[k])
            self.assertEqual(len(rows(file+'-roster')),attempts)
            data=rows(file+'-tests')
            self.assertEqual(len(data),experiments)
            receipt=rows(file+'-audit')
            flags=0
            for t in receipt:
                issue=int(t['changed']) or float(t['um'])>1. or float(t['mms'])>.01 or float(t['mN'])>1.
                self.assertEqual(bool(int(t['flag'])),issue)
                self.assertEqual(t['original'],t['post'])
                flags+=issue
            self.assertEqual(flags,4)
            for t in data:
                self.assertLess(float(t['unbalanced']),1.e-9)
                ok=all(int(t[k]) for k in ('success','moved','detected'))
                self.assertEqual(ok,bool(int(t['physical'])))
                self.assertEqual(ok and not int(t['refused']),bool(int(t['survives'])))
                if t['mode'] in ('withdraw','invalid','telemetry','malformed'):
                    self.assertTrue(int(t['refused']))
                    self.assertFalse(int(t['survives']))
                if t['mode']=='passive':
                    self.assertEqual(float(t['peak_um']),0.)
                if int(t['survives']):
                    self.assertLessEqual(float(t['peak_um']),150.)
                    self.assertGreaterEqual(float(t['height']),18.)

    def test_alarms(self):
        controls={}
        for t in rows('bounce_confirmation-tests'):
            key=t['page'],t['pair']
            controls.setdefault(key,{})[t['mode']]=int(t['survives'])
        self.assertEqual(len(controls),312)
        for m in ('pads','wrist'):
            self.assertEqual(sum(q[m]-q['passive'] for q in controls.values()),65)
            self.assertFalse(any(q['passive']>q[m] for q in controls.values()))
        a=[t for t in rows('bounce_confirmation-audit') if int(t['extra']) and not int(t['post'])]
        self.assertEqual(len(a),25)
        self.assertTrue(all(float(t['speed_at_start'])< -35. and
                       float(t['minimum_before_mm'])>18. and float(t['clearance_ms'])>43. for t in a))

    def test_integrate_exact_no_contact(self):
        # A hidden loss cannot be anticipated by the base controller.
        fn,_=r.load()
        record=np.zeros((56000,5))
        for mode in (r.BASELINE,replace(r.BASELINE,parts=8)):
            w=r.run(fn,record,r.base.seed('development',0),0,mode)
            for k in ('height','speed','shear','energy','work','position','command'):
                self.assertFalse(w[k].any())
        invalid=record.copy()
        invalid[:2,3]=1
        w=r.run(fn,invalid,r.base.seed('development',0),0,r.BASELINE)
        self.assertTrue(np.all(w['status']==16))
        self.assertFalse(w['command'].any())
