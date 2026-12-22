"""Retain failed fits, counterexamples and the difference between decision and response."""
import json
import unittest
import numpy as np
from ..lab import tap_motion as tm
from ..lab.rating import rows
from ..lab.records import EVIDENCE,manifest


class Listener(unittest.TestCase):
    def test_old_snapshots_advance_across_window(self):
        # The older fixture reused a newer count for ages four and five.
        disc=np.cumsum(np.resize([0,-4,1,2,3,-1],201))
        for age in (3,4,5):
            snap=tm.snapshots(disc,age)
            for i in range(2,len(snap)):
                self.assertEqual(snap[i-int(age>3)],disc[i*3-age]-disc[0])
        with self.assertRaises(ValueError):tm.snapshots(disc,2)

    def test_raw_frames_and_common_failure(self):
        z=rows('tap_motion-events')
        self.assertEqual(len(z),435)
        self.assertEqual(sum(int(x['frame_count']) for x in z),378720)
        history={int(x['index']):x for x in z if x['motor']=='M83' and x['cohort']=='past'}
        self.assertEqual([history[i]['tap'] for i in (6007,6507)],['1203','1206'])
        self.assertTrue(all(i['tap']==i['expected'] for i in z))
        self.assertTrue(all(int(x['first_tick'])==-1 or int(x['first_tick'])%1200==1199 for x in z))
        fresh=[x for x in z if x['cohort']=='fresh']
        danger=[x for x in fresh if int(x['hazard'])>=0]
        hidden=[x for x in danger if x['tap']=='-1']
        self.assertEqual((len(fresh),len(danger),len(hidden)),(432,154,10))
        self.assertTrue(all(x['before']=='0' for x in fresh))
        self.assertTrue(all(x['episode']=='shared_angle' and
                     0<=int(x['original'])<=int(x['hazard']) for x in hidden))
        self.assertEqual(sum(int(x['above']) for x in danger),16)

    def test_active_wire_and_invalid_data(self):
        table=rows('tap-checks')
        self.assertEqual(len(table),2664)
        for i,left in enumerate((42,56,0)):
            signals=[a for a in table if a['reader']==str(i)]
            self.assertFalse(any(x['status']=='0' for x in signals if x['category']=='single'))
            self.assertEqual(sum(x['status']=='0' for x in signals if x['category']=='double'),left)
            for x in rows('listener-pins'):
                if x['profile']!=str(i):continue
                k=int(x['injection'])
                self.assertEqual(x['first'],'19999' if int(x['manual']) else '-1')
                self.assertEqual(int(x['stop'])>=0,k in (2,4,5,6,7,8,9,10,11))

    def test_bounds_and_reserve(self):
        prior=[x for x in rows('listener-fit') if x['chip']=='up5k']
        new=rows('narrow-fit')
        self.assertEqual([int(x['logic']) for x in prior],[4254]*3)
        self.assertEqual([int(x['logic']) for x in new],[4182]*3)
        self.assertEqual(sum(int(x['setup_proxy']) for x in new),2)
        self.assertEqual({x['hold'] for x in new},{'unknown'})
        for tag in ('tap','tap_motion','listener_fit','listener_pins','narrow_fit','narrow_formal'):
            meta=json.loads((EVIDENCE/f'{tag}.json').read_text())
            for key in ('inputs','outputs'):self.assertEqual(manifest(meta[key]),meta[key])

    def test_spi_uses_select_and_clock_paths(self):
        meta=json.loads((EVIDENCE/'listener_edges.json').read_text())
        for k in ('inputs','outputs'):self.assertEqual(meta[k],manifest(meta[k]))
        data=rows('listener-edges')
        self.assertEqual(len(data),12)
        for r in data:
            self.assertEqual((r['verified_hold'],r['setup']),('0','1'))
            self.assertEqual(r['slow_out'],'eligible$sb_io')
            self.assertFalse(r['ss_n_async_ns'] or r['sclk_async_ns'])
            if r['name']=='narrow':
                self.assertTrue(r['eligible_async_ns'])
                self.assertFalse(r['eligible_ns'])
            time=34 if r['source']=='G474' else 27
            self.assertAlmostEqual(float(r['first_ns']),2000/24-4-time-
                    float(r['ss_n_ns'])-float(r['input_ns']),delta=.00051)
        self.assertEqual(min(float(r['select_ns']) for r in data),5.348)
