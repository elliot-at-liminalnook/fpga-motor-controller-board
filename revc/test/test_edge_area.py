import math
import unittest
from dataclasses import asdict
import numpy as np
from revc import edge_map as em,edge_check as ec,edge_probe,heat_map as hm
from revc.held import Mismatch


class Resolution(unittest.TestCase):
    def test_narrow_spike(self):
        t=np.array([0.,1.,1.0001,1.0002,2.,4.])
        v=np.array([0.,0.,1.,0.,0.,0.])
        data,points=edge_probe.diagnostics({'t':t*1e-9,'pole':v})
        self.assertAlmostEqual(abs(data['native_V_ns']),10000.)
        self.assertAlmostEqual(data['max_10_ps'],100.)
        self.assertAlmostEqual(data['max_500_ps'],2.)
        self.assertEqual(len(points),6)
        t[3]=t[2]
        self.assertRaises(Mismatch,edge_probe.diagnostics,{'t':t*1e-9,'pole':v})

    def test_disagreement_is_retained(self):
        d=dict(quality='',warnings='',over_1A=0,**{k:0. for k in ec.LIMIT})
        block=[d.copy() for _ in range(4)]
        self.assertEqual(ec.assess(d,block)[1],'')
        self.assertIn('solver',ec.assess(d,block[:-1])[1])
        block[1]['quality']='tail'
        block[2]['warnings']='pin'
        block[3]['drain_V']=.26
        answer=ec.assess(d,block)[1]
        for key in ('device screen','solver','drain_V'):self.assertIn(key,answer)
        self.assertRaises(Mismatch,hm.approved,[dict(quality='warning',profile='warm',eligible=0)])

    @unittest.skipUnless(em.transistor.device_model.MODEL.exists(),'Local transistor model')
    def test_starting_point_is_just_a_hint(self):
        for i in (-60.,0.,60.):
            mode=em.modes()[1]
            def equations(body):return [r for r in body.splitlines() if not r.startswith('.nodeset')]
            a,b=mode.task(i),ec.with_hint(mode).task(i)
            self.assertEqual(asdict(a),asdict(b))
            self.assertEqual(equations(a.body()),equations(b.body()))
            self.assertNotIn('.ic ',b.body())
            lo,hi=ec.reference(a)
            if i:self.assertGreater(-lo*i,0.)
            self.assertLess(abs(hi+lo-a.rail+a.series*i),.24)


class Thermal(unittest.TestCase):
    def fake(self):
        # A pure quadratic resistance and constant edge event. A dense
        # angular table must approach 1.5 I^2 R and 3 f E.
        readings=[]
        for i in np.arange(-60.,60.01,.25):
            x={k:0. for k in hm.FIELDS}
            x.update(profile='artificial',rail=48.,current=i,lo_lower_W=.001*i*i,
                     hi_upper_W=.001*i*i,lower_uJ=6.,upper_uJ=4.)
            readings.append(x)
        return hm.Axis(readings)

    def test_total_and_hotspot(self):
        loads=self.fake()
        for speed in (None,-12.,0.,12.):
            r=hm.losses(loads,60000.,30.,speed)
            self.assertAlmostEqual(r['steady_W'],1.35,places=6)
            self.assertAlmostEqual(r['switch_W'],1.8,places=9)
            self.assertAlmostEqual(r['bridge_W'],3.15+hm.IDLE*3,places=6)
            self.assertAlmostEqual(r['high_phase_W'],1.5+hm.IDLE,places=6)
            self.assertAlmostEqual(r['windings_W'],52.65,places=7)
            self.assertAlmostEqual(r['shunt_W'],.675,places=7)
        self.assertRaises(Mismatch,hm.losses,loads,40000.,60.5)
        self.assertRaises(Mismatch,hm.current_duty,60.,95.)

    def test_kinematics_and_saturation(self):
        for speed in (None,0.,12.,-12.):
            i,duty=hm.current_duty(60.,speed)
            self.assertLess(np.max(abs(i.sum(axis=1))),1.e-10)
            self.assertAlmostEqual(duty.min()+duty.max(),1.)
            self.assertAlmostEqual(np.mean(i*i),1800.)
        i,duty=hm.current_duty(30.,12.)
        shaft=30.*.08*8*12.
        line_loss=1.5*30.**2*(hm.R+hm.SHUNT+hm.LEADS)
        self.assertAlmostEqual(48.*np.mean((i*duty).sum(axis=1)),shaft+line_loss,places=8)
