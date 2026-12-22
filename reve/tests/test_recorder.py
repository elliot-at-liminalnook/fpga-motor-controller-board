"""Pin, integrity and indication boundaries of the one-way recorder."""
import csv
import json
import unittest

from ..lab import recorder as r
from ..lab.records import EVIDENCE,manifest


class Recorder(unittest.TestCase):
    def test_bit_changes_lose_authority(self):
        for k in range(96):
            damaged=r.command(r.CLEAR,0,7,19,flip=k)
            self.assertEqual(r.decode(damaged,r.SESSION,7,19,301)[0],r.NO)
        command=r.command(r.CLEAR,0,7,19)
        for e in (0,18,20,65535):
            self.assertEqual(r.decode(command,r.SESSION,7,e,301)[0],r.NO)
        self.assertEqual(r.decode(command,r.SESSION,7,19,301)[0],r.CLEAR)
        packet=r.response(r.READ,124,bytes(range(32)))
        for k in range(288):
            damaged=bytearray(packet)
            damaged[k//8]^=1<<(k%8)
            with self.assertRaisesRegex(ValueError,'damaged response'):r.unseal(bytes(damaged))

    def test_cone_detects_feedback_through_state(self):
        safety=r.fit.SAFETY
        ports={name:dict(direction='input' if i<=4 else 'output',bits=[i+1])
               for i,name in enumerate(['clk',*r.fit.DEBUG,*safety,'tx','valid'])}
        def cell(ins,out):
            return dict(type='logic',port_directions=dict(I='input',O='output'),
                  connections=dict(I=ins,O=ports[out]['bits']))
        gate=cell([1],'permit')
        aux=cell([2,3,4,5],'tx')
        design=dict(ports=ports,cells={'guard':gate,'tap':aux})
        self.assertEqual(r.fit.cone(design)['inputs'],['clk'])
        gate['connections']['I'].extend(ports['tx']['bits'])
        with self.assertRaisesRegex(ValueError,'reader drives'):r.fit.cone(design)

    def test_both_rates_complete_after_stall(self):
        with (EVIDENCE/'scope-runs.csv').open() as fp:
            rows=list(csv.DictReader(fp))
        for stride,lost in [(1,546),(30,314)]:
            batch=[z for z in rows if z['stride']==str(stride)]
            self.assertEqual(len(batch),50)
            command,short=batch[:2]
            self.assertEqual([int(command[k]) for k in ['lost','frozen','incident',
                   'events','cleared','rejected','short']],[lost,200,3,2,1,104,0])
            self.assertEqual(short['short'],'1')
            self.assertTrue(all(int(x['active'])>0 for x in batch))
            self.assertTrue(any(z['case'].endswith('stale_rest') and z['first_alarm']=='-1'
                                for z in batch))
        receipt=json.loads((EVIDENCE/'scope.json').read_text())
        self.assertEqual(sum(int(g['slots']) for g in rows),receipt['results']['slots'])
        self.assertEqual(sum(int(g['replies']) for g in rows),receipt['results']['frames'])

    def test_locked_inputs(self):
        for tag in ('scope','scope_fit','reduced_fit'):
            meta=json.loads((EVIDENCE/f'{tag}.json').read_text())
            for k in ('inputs','outputs'):self.assertEqual(manifest(meta[k]),meta[k])
        for name in ('scope','reduced'):
            with (EVIDENCE/f'{name}-fit.csv').open() as fp:
                rows=list(csv.DictReader(fp))
            self.assertEqual(len(rows),6)
            self.assertTrue(all(r['hold']=='unknown' for r in rows))
            self.assertEqual({int(r['io']) for r in rows},{24 if name=='reduced' else 39})
