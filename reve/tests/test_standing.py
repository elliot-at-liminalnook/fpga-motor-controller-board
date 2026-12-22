"""Reject silence-boundary renewal, corrupt bytes and missing consent."""
import json
import tempfile
from pathlib import Path
import unittest
import numpy as np

from ..lab import standing as g,standing_trials as t
from ..lab.records import EVIDENCE,ROOT,OUT,manifest
from ..lab.compile import build


class Standing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path,_=g.library()

    def test_ties_hardware_and_late_arrivals(self):
        fn=g.connect(self.path)
        outcomes={x.name:t.signals(fn,x) for x in t.cases()}
        for n in (2,12,32):
            edge=1204+2*n
            self.assertEqual(outcomes[f'gap_{n}_{n-1}']['cut'],edge)
            self.assertEqual(outcomes[f'gap_{n}_forever']['cut'],edge)
        self.assertEqual(outcomes['gap_12_10']['cut'],-1)
        self.assertEqual(outcomes['gap_32_11']['cut'],-1)
        self.assertEqual(outcomes['stale']['returning_error'],g.REPLAY)
        self.assertEqual(outcomes['cutoff']['returning'],1)
        self.assertEqual(outcomes['late']['returning_error'],g.LATE)
        self.assertEqual(outcomes['power']['first_reason'],g.SOURCE_LOST)
        self.assertEqual(outcomes['clock']['first_reason'],g.CLOCK)

    def test_first_packet_lost_even_after_reconnect(self):
        s=g.Role()
        events=[g.exchange(s,k) for k in range(12)]
        events[0]=g.exchange(s,0,raw=b'')
        received=g.verify(g.connect(self.path),s,events)
        self.assertTrue(np.all(received[:,3]==g.FIRST))
        self.assertFalse(received[:,:2].any())

    def test_mutant_extends_at_expiry(self):
        # Identical data and clocks. Weaken just the tie rule in a disposable copy.
        text=(ROOT/g.HEADER).read_text()
        self.assertEqual(text.count('>=s->id.duration'),2)
        damaged=text.replace('>=s->id.duration','>s->id.duration')
        with tempfile.TemporaryDirectory(dir=OUT) as d:
            folder=Path(d)
            (folder/'standing.h').write_text(damaged)
            source=folder/'wrong.c'
            source.write_text((ROOT/g.SOURCE).read_text().replace('../controller/standing.h','standing.h'))
            path,_=build('guard_extended',[source],c=True,shared=True)
            role=g.Role(duration=2000)
            sequence=[g.exchange(role,j) for j in range(12)]
            sequence[2]=g.exchange(role,2,raw=b'')
            with self.assertRaisesRegex(ValueError,'authority mismatch'):
                g.verify(g.connect(path),role,sequence)

    def test_actual_wire_matches_oracle(self):
        g.run()
        info=json.loads((EVIDENCE/'standing.json').read_text())
        self.assertEqual(info['results']['cases'],652)
        self.assertEqual(info['results']['packet'],48)
        for key in ('inputs','outputs'):self.assertEqual(manifest(info[key]),info[key])
