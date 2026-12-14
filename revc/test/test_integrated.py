import tempfile
import unittest
from pathlib import Path
from revc import compute as c,integrated as i
from revc.held import Mismatch


class Combined(unittest.TestCase):
    def test_exact_trace(self):
        with tempfile.TemporaryDirectory() as root:
            a,b=Path(root)/'a',Path(root)/'b'
            payload=bytes(i.ROW*2)
            a.write_bytes(payload)
            b.write_bytes(payload)
            self.assertEqual(i.compare(a,b),2)
            b.write_bytes(payload[:-1]+b'1')
            with self.assertRaisesRegex(AssertionError,'tick 1, byte 39'):
                i.compare(a,b)
            b.write_bytes(payload[:-2])
            with self.assertRaises(Mismatch):i.compare(a,b)

    def test_compare_reaches_timeout(self):
        jobs=list(i.cases())
        self.assertEqual(len(jobs),30)
        self.assertEqual(len(set(x.label for x in jobs)),len(jobs))
        for case in jobs:
            self.assertEqual(len(case.line().splitlines()),case.frames+1)
            if case.event=='expire':
                self.assertGreater(case.frames*1800-case.origin,180000)

    def test_tree(self):
        for rate in (3,5):
            spec=i.drive.Power('integration',rate)
            simulation={p.name:p.read_text() for p in i.logic(True,spec)}
            timed=c.Design(quick=True,rate=rate,scale=True).source()
            for name,src in simulation.items():
                if name not in ('machine.sv','node.sv'):self.assertEqual(src,timed[name],name)
            self.assertIn('witness_failure[4*i+:4]) && !pulse_bad[i]',simulation['node.sv'])
            self.assertIn('witness_failure[4*i+:4]) && !pulse_bad[i]',timed['node.sv'])
            self.assertIn(f'scale{rate} scale(',timed['frame_pwm.sv'])
        with self.assertRaises(Mismatch):
            c.Design(rate=2,quick=True,scale=True).source()

    def test_reject_missing_time(self):
        report={'fmax':{'clk':{'achieved':40,'constraint':36}},'critical_paths':[]}
        d=c.Design(device='gw5a')
        with self.assertRaises(Mismatch):c.paths(d,report)
        route=dict(delay=12.5,**{'from':dict(cell='a'),'to':dict(cell='b')})
        report['critical_paths']=[{'from':'posedge clk','to':'posedge clk','path':[route,route]}]
        self.assertEqual(c.paths(d,report)['reg_to_reg_ns'],25.)
        with self.assertRaises(Mismatch):c.paths(c.Design(),report)
        route['delay']=12.49
        with self.assertRaises(Mismatch):c.paths(d,report)
