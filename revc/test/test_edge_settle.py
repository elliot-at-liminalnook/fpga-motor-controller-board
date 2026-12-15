import unittest
from dataclasses import replace
from revc import edge_settle as es,edge_map as em,edge_dc as ed,gate_result
from revc.held import Mismatch


class Qualification(unittest.TestCase):
    def test_spike_requires_every_record(self):
        data=gate_result.read('edge-probe')
        self.assertTrue(es.clean_slope(310,data))
        self.assertTrue(es.clean_slope(346,data))
        self.assertFalse(es.clean_slope(310,data[1:]))
        self.assertFalse(es.clean_slope(310,[dict(d,warnings=1) for d in data]))
        self.assertFalse(es.clean_slope(310,[dict(d,native_V_ns=305.) for d in data]))
        self.assertFalse(es.clean_slope(310,[dict(d,max_10_ps=305.) for d in data]))
        # A repeated sample cannot stand in for the missing simulation.
        self.assertFalse(es.clean_slope(310,[data[1]]+data[1:]))

    @unittest.skipUnless(em.transistor.device_model.MODEL.exists(),'Local transistor model')
    def test_dual_solve(self):
        data=gate_result.read('edge-map')
        jobs=list(em.workload())
        for j in (0,30,59,87,149,229,310,346,416,486):
            mode,amps=jobs[j]
            a=es.analyze_dc(mode,amps,data[j])
            self.assertLess(max(abs(a[k]) for k in ('bottom_uV','top_uV')),2.)
            self.assertLess(a['residual_nA'],20.)
            def net(body):return [line for line in body.splitlines() if not
                         line.startswith(('.nodeset','.options'))]
            for up in (True,False):
                x=replace(mode.task(amps),up=up).body()
                y=replace(ed.seeded(mode).task(amps),up=up).body()
                self.assertEqual(net(x),net(y))
                self.assertNotIn('.ic ',y)
                self.assertIn('gminsteps=2',y)
                self.assertNotIn('gminsteps=2',replace(ed.seeded(mode).task(amps),solver='xyce').body())
