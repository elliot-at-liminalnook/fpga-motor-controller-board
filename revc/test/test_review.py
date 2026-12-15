import copy
import json
import unittest
from unittest.mock import patch

from revc import review as v


class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = v.DEST.read_text()
        cls.obj = v.readback(cls.html)

    def test_page_is_local_and_bound(self):
        self.assertEqual(v.page(self.obj), self.html)
        self.assertEqual(v.sha(self.html.encode()), json.loads(v.MANIFEST.read_text())['html_sha256'])
        self.assertFalse(any(token in self.html for token in ['<script src=', 'fetch(', '://']))
        self.assertEqual(self.html.count(v.START), 1)
        self.assertEqual(len(self.obj['motion']), 29)
        self.assertEqual(len(self.obj['power']), 13)
        self.assertEqual(sum(len(rows) for rows in self.obj['installation'].values()), 552)

    def test_case_identity(self):
        for name, (_, _, cases) in v.MOTIONS.items():
            index = v.motion_index(json.loads((v.EVIDENCE / (name+'.json')).read_text()))
            for key in cases:
                item = self.obj['motion'][key]
                self.assertEqual((item['case'], item['digest']), index[key][:2])
                self.assertEqual(item['source'], name)
                self.assertEqual(item['data'][0][0], 1)
                self.assertEqual(item['data'][-1][0], item['case']['periods'])

    def test_peak_and_time(self):
        headers = list(v.MOTION)
        cases = self.obj['motion']
        for clip in cases.values():
            for a, score in zip('ab', clip['score'], strict=True):
                k = headers.index(a+'_phase')
                self.assertAlmostEqual(max(r[k] for r in clip['data']) / 10000.,
                                       score['winding_peak_A'], delta=.000051)
                if score['off_ms'] is not None:
                    pos = next(i for i, r in enumerate(clip['data'])
                               if not r[headers.index('live')] & (1 if a == 'a' else 2))
                    self.assertLessEqual(abs(clip['data'][pos][0]/20-score['off_ms']), .050001)
                    self.assertEqual(clip['data'][pos-1][0]+1, clip['data'][pos][0])
        i = next(r for r in cases['g12_hard']['data'] if r[0] == 1073)
        self.assertEqual(i[headers.index('live')], 2)
        self.assertGreaterEqual(i[headers.index('failed')], 0)
        self.assertEqual(cases['g12_tiny_wrong']['data'][-1][headers.index('live')], 3)
        self.assertEqual(cases['g12_wrong']['data'][-1][headers.index('live')], 0)

    def test_power_frozen_state(self):
        item = self.obj['power']['stopped_clock']
        h = list(v.POWER)
        stopped = next(r for r in item['data'] if not r[h.index('grant')])
        self.assertAlmostEqual(stopped[0]/1000, 140.028, places=3)
        self.assertEqual(stopped[h.index('live')], 3)
        self.assertEqual(item['data'][-1][h.index('gates')], 0)
        self.assertGreater(item['score']['peak_phase_A'], 51)

    def test_cost_and_failure_fixtures(self):
        rows = self.obj['installation']['robots']
        values = {r['name']: r for r in rows if [r[k] for k in ('axes','gear','cells','robots')] == [24,8,8,1]}
        ref, buy = values['region'], values['buy']
        self.assertAlmostEqual((ref['installed_USD']-buy['installed_USD']+buy['adapter_USD'])/24,
                               84.53, places=2)
        groups = self.obj['installation']['groups']
        self.assertEqual([r['single_masks_both'] for r in groups
                          if r['axes']==24 and r['name']=='region' and r['needed']=='torque'], [3,1,4,0])

    def test_broken_series(self):
        with self.assertRaisesRegex(ValueError, 'reversed'):
            v.check_series([[1,2],[1,5]], ['time','value'], 'bad')
        with self.assertRaisesRegex(ValueError, 'malformed'):
            v.check_series([[1,2],[2,float('inf')]], ['time','value'], 'bad')
        with self.assertRaisesRegex(ValueError, 'Non-finite'):
            v.packed({'time': 'nan'}, {'time':1})
        with self.assertRaisesRegex(ValueError, 'Duplicate headings'):
            list(v.read_csv(b'frame,frame\n1,2\n'))
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            v.packed({'live':'0.5'}, {'live':1})

    def test_stale_raw_capture(self):
        original = v.Path.read_bytes
        def changed(p):
            return b'bad' if p.name == 'g12_free.csv' else original(p)
        with patch.object(v.Path, 'read_bytes', changed), patch.object(v.Path, 'exists', return_value=True):
            with self.assertRaisesRegex(ValueError, 'raw digest'):
                v.build_data()

    def test_missing_raw_capture(self):
        with patch.object(v.Path, 'exists', return_value=False):
            with self.assertRaisesRegex(ValueError, 'Missing .*g12_free.csv'):
                v.build_data()

    def test_gap_in_supply(self):
        scores = list(v.read_csv((v.EVIDENCE/'reject.csv').read_bytes()))
        passive = [r for r in scores if r['name']=='passive']
        r = v.read_csv((v.EVIDENCE/'reject-trace.csv').read_bytes())
        samples = [next(r) for _ in range(2950)]
        self.assertEqual(len(v.supply(passive, samples)['passive']['data']),2950)
        del samples[300]
        with self.assertRaisesRegex(ValueError,'missing rail data'):
            v.supply(passive, samples)

    def test_change_to_rendered_sample_is_visible(self):
        data = dict(self.obj)
        data['motion'] = dict(data['motion'])
        clip = data['motion']['g12_hard'] = copy.deepcopy(data['motion']['g12_hard'])
        clip['data'][-1][list(v.MOTION).index('live')] ^= 1
        hashed = v.sha(v.encode(data).encode())
        self.assertNotEqual(hashed,json.loads(v.MANIFEST.read_text())['data_sha256'])
        self.assertNotEqual(v.page(data),self.html)

    def test_untrusted_markup_cannot_escape(self):
        body = v.START + v.encode({'name':'</script><script>1</script>'}) + v.END
        self.assertEqual(body.count(v.END), 1)
        self.assertEqual(v.readback(body)['name'], '</script><script>1</script>')
        with self.assertRaisesRegex(ValueError, 'Expected one'):
            v.readback(body + body)
        with self.assertRaisesRegex(ValueError, 'Broken review link'):
            v.links('<a href="https://invalid.test/fixture">x</a>')
