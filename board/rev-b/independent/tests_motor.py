"""Controller input contract, trace corruption and result classification."""
import unittest
from case_motor import RTL,TRACES,observe,setup,compare_replay,response_ok,validate


class Trace(unittest.TestCase):
    def test_source_preserved(self):
        old=(RTL/'plant.cpp').read_text()
        adapted=observe(old)
        for piece in ('#include "motor_observer.hpp"\n','    observer[i].record(i,u);\n','    ++segment;\n'):
            self.assertEqual(adapted.count(piece),1)
            adapted=adapted.replace(piece,'')
        self.assertEqual(adapted,old)
        for corrupt in (old+old,old.replace('void tick(){','void other(){')):
            with self.assertRaises(ValueError):
                observe(corrupt)

    def test_primary(self):
        samples=setup()['linear']
        self.assertEqual(len(samples),18)
        self.assertEqual({trial[0] for trial in TRACES},{'P','H'})
        self.assertEqual(len(set(TRACES)),len(TRACES))
        slow=[s for s in samples if s['delay']==2]
        self.assertTrue(any(s['primary_pct']>15. for s in slow))
        self.assertTrue(any(s['primary_pm_deg']<45. for s in slow))



    def test_latency_bounds(self):
        r=dict(primary_bw_Hz=1000.,primary_pm_deg=45.,motulator_pct=15.,motulator_residual_A=1.e-8)
        self.assertTrue(response_ok(r))
        for k,x in [('primary_bw_Hz',999.),('primary_pm_deg',44.9),('motulator_pct',15.1),
                    ('motulator_residual_A',1.e-6)]:
            self.assertFalse(response_ok({**r,k:x}))

    def test_trace_coverage(self):
        rows=[]
        for p,l,angle in TRACES:
            for axis in 'AB':
                for k,sign in enumerate([1.,-1.,0.]):
                    x=sign*(1 if axis=='A' else -1)*(.005 if p=='P' else .05)
                    rows.append(dict(profile=p,L_ratio=l,angle_deg=30*angle,window=k,axis=axis,
                       ticks=288000,intervals=500,request_A=x,primary_mean_A=x,observed_mean_A=x,
                       primary_rms_A=abs(x),observed_rms_A=abs(x),primary_peak_A=abs(x),
                       observed_peak_A=abs(x),error_A=0.,peak_phase_error_A=0.,torque_identity_Nm=0.))
        t=dict(replay=rows,refine_A=0.)
        self.assertTrue(compare_replay(t)['ok'])
        for bad in [dict(ticks=287999),dict(request_A=-.005),dict(observed_mean_A=0.),dict(axis='B')]:
            with self.assertRaises(ValueError):
                compare_replay(dict(t,replay=[{**rows[0],**bad},*rows[1:]]))
        rows[0].update(observed_mean_A=0.,error_A=.005)
        self.assertFalse(compare_replay(t)['ok'])
        with self.assertRaises(ValueError):
            validate(dict(files={}))


if __name__=='__main__':
    unittest.main()
