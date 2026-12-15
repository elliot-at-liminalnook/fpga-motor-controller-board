import unittest
from revc import trade_mix as tm, trade_retry as tr
from revc.held import Mismatch


class Costs(unittest.TestCase):
    def test_off_time(self):
        stopped=tm.Job(0.,0.,0.,False)
        on=tm.Job(0.,1.,1.5)
        high=tm.Job(60.,14.,13.5)
        first,high_cost=tm.bound([on,high],30.)
        self.assertAlmostEqual(first['high_weight'],.25)
        self.assertAlmostEqual(first['RC_minus_gate_W'],.25)
        off,other=tm.bound([stopped,on,high],30.)
        self.assertAlmostEqual(off['RC_minus_gate_W'],-.125)
        self.assertEqual(off['enabled_low'],0)
        self.assertEqual(other['RC_minus_gate_W'],high_cost['RC_minus_gate_W'])

    def test_discrete_mixtures(self):
        jobs=[tm.Job(0.,1.,1.3),tm.Job(20.,3.,2.95),tm.Job(40.,7.,6.8)]
        bounds=list(tm.bound(jobs,30.))
        for a in range(21):
            for b in range(21-a):
                weights=[a/20.,b/20.,(20-a-b)/20.]
                if sum(q.copper*w for q,w in zip(jobs,weights))>900:continue
                y=sum(q.cost*w for q,w in zip(jobs,weights))
                self.assertLessEqual(bounds[0]['RC_minus_gate_W'],y+1.e-9)
                self.assertGreaterEqual(bounds[1]['RC_minus_gate_W'],y-1.e-9)
        self.assertRaises(Mismatch,list,tm.bound(jobs[1:],10.))

    def test_solver_failure(self):
        def key(i,solver,ps):return dict(index=i,solver=solver,step_ps=ps)
        first=dict(key(9,'ngspice',25.),quality='')
        failed=key(9,'ngspice',12.5)
        warning=dict(key(9,'xyce',12.5),quality='warning')
        later=[dict(failed,quality=''),dict(warning,quality='')]
        rows,lost=tr.reconcile([first,warning],[failed],later)
        self.assertFalse(lost)
        self.assertEqual(rows,[first,*later])
        self.assertRaises(Mismatch,tr.reconcile,[first],[failed],[first])
        self.assertRaises(Mismatch,tr.reconcile,[first,warning],[failed],[warning])
