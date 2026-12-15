from dataclasses import replace
import math
import unittest
from revc import arearun as ar,edge_map as em,heat_map as hm
from revc.held import Mismatch


class ClosedExperiment(unittest.TestCase):
    def test_immutable_controller_input(self):
        events=list(ar.tasks())
        self.assertEqual(len(events),154)
        self.assertEqual(len(events),len({x.name for x in events}))
        for t in events:
            name,bit,body=t.encode().split(' ',2)
            self.assertEqual(name,t.table)
            self.assertEqual(bit,'0')
            self.assertEqual(body.split('_',1)[1],t.run.line())
        self.assertRaises(Mismatch,ar.contract,4)
        self.assertRaises(Mismatch,ar.Job('base',ar.md.Run(motor='P')).encode)

    def test_linearization_units(self):
        data=[]
        for i in em.GRID:
            x={k:0. for k in hm.FIELDS}
            x.update(profile='fixture',current=i,rail=48.,quality='',up_ns=70.+i*.1,down_ns=62.-i*.2,
                     lo_lower_W=i*i*.002,hi_upper_W=i*i*.003,lower_uJ=3.,upper_uJ=4.,driver_uJ=.25)
            data.append(x)
        first,meta,*body=ar.grids(data,{'base','fixture'}).splitlines()
        self.assertEqual(first,'1')
        self.assertEqual(meta,'fixture 57')
        for i,line in zip(em.GRID,body,strict=True):
            for observed,expected in zip(map(float,line.split()),(i,70.+i*.1,62.-i*.2,.002*i*i,
                                                           .003*i*i,7.25e-6),strict=True):
                self.assertAlmostEqual(observed,expected)
        self.assertRaises(Mismatch,ar.grids,data[:-1],{'fixture'})
        data[2]['quality']='warning'
        self.assertRaises(Mismatch,ar.grids,data,{'fixture'})

    def test_estimated_voltage_delay(self):
        # An earlier up-step and a late down-step both add positive
        # pole area. One ns at 48 V and 60 kHz gives 2.88 mV.
        r=em.modes()[0].task(10.)
        import numpy as np
        def step(a,b,latency):
            times=[0.,r.before+latency-.2,r.before+latency+.2,r.end]
            q={'t':np.array(times)*1e-9,'pole':np.array([a,a,b,b])}
            return em.energy_delay(r,q,a,b)
        up,x,_=step(0.,48.,35.)
        down,y,_=step(48.,0.,36.)
        self.assertAlmostEqual(down-up,1.)
        self.assertAlmostEqual((x+y)*.06,2.88)
