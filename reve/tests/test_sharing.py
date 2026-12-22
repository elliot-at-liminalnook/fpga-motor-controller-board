"""Heating is a secondary objective. Preserve width differences and lost deadlines."""
import ctypes as ct
import subprocess as sp
from tempfile import TemporaryDirectory
from pathlib import Path
from .test_hot import match,rows,unittest,np
from ..lab.idle_cost import assess


class Sharing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=TemporaryDirectory()
        cls.addClassCleanup(cls.d.cleanup)
        path=Path(cls.d.name)/'rule.so'
        sp.run(['/usr/bin/cc','-std=c17','-O2','-Wall','-Wextra','-Werror','-shared','-fPIC',
                '-x','c','-','-o',path,'-lm'],check=True,text=True,input="""
#define EP_CLOCK_480
#include "reve/controller/idle.h"
int delta(int d,unsigned *w){return ei_shift(d,w);}
int sample(unsigned *z,unsigned angle,unsigned fault,unsigned ok,float demand,float x) {
    EIHeat k={z[0],z[1],0};
    EPHistory h={0};
    EPIssue p={0};
    h.control.shaft.input.last.turn=(unsigned short)angle;
    h.command=demand;h.fault=fault;p.valid=ok;p.stat=e_xy(x,0.f);
    ei_slow(&k,&h,&p);
    z[0]=k.last;z[1]=k.seen;
    return k.offset;
}
""")
        cls.lib=ct.CDLL(str(path))
        cls.lib.delta.argtypes=[ct.c_int,ct.POINTER(ct.c_uint)]
        cls.lib.sample.argtypes=[ct.POINTER(ct.c_uint),ct.c_uint,ct.c_uint,ct.c_uint,ct.c_float,ct.c_float]

    def test_allowed_widths_equal_difference_and_extreme_requests(self):
        gen=np.random.default_rng(315)
        for d in (-2**31,*range(-721,722),2**31-1):
            for point in ([320,2000,3680],[2250,1440,1020],gen.integers(320,3681,3).tolist()):
                v=(ct.c_uint*3)(*point)
                expected=d if -720<=d<=720 and min(point)+d>=320 and max(point)+d<=3680 else 0
                self.assertEqual(self.lib.delta(d,v),expected)
                self.assertEqual(list(v),[x+expected for x in point])

    def test_position_wrap_and_failure(self):
        z=(ct.c_uint*2)(0,0)
        def run(angle=48,fault=0,ok=1,demand=60.,x=60.):
            return self.lib.sample(z,angle,fault,ok,demand,x)
        self.assertEqual([run(a)for a in (65520,16,48,81,49,17)],[0,0,-720,0,0,-720])
        self.assertEqual(run(),-720)
        self.assertEqual(run(x=-60.),720)
        for k in (dict(fault=7),dict(ok=0),dict(ok=2),dict(demand=31.99),dict(x=float('inf')),
                    dict(demand=float('nan'))):
            self.assertEqual(run(**k),0)

    def test_preserve_worse_current_and_rare_thermal_conditions(self):
        match('sharing','park','idle')
        self.assertEqual(len(rows('sharing-units')),144)
        self.assertEqual(len(rows('park-trials')),408)
        runs=rows('idle-response')
        self.assertEqual(len(runs),272)
        base={t['id']:t for t in runs if t['method']=='0'}
        self.assertEqual(sum(int(t['verify'])for t in base.values()),136)
        cases=[(t,base[t['id']])for t in runs if t['method']=='5']
        self.assertTrue(all(r['bad']==s['bad']=='0'for r,s in cases))
        self.assertEqual(sum(int(r['steps']) for r,s in cases),272414)
        parked=[(r,s)for r,s in cases if not float(r['speed'])]
        self.assertEqual(len(parked),40)
        for r,s in parked:
            self.assertLess(float(r['average']),float(s['average']))
            self.assertLess(float(r['slow_K']),float(s['slow_K']))
            self.assertGreater(float(r['peak']),float(s['peak']))
        self.assertEqual(sum(float(r['local'])>float(s['local'])for r,s in cases
                             if r['mode']=='forced'),3)
        for r,s in cases:
            if float(r['speed']) and r['mode']!='forced':
                self.assertEqual(r['steps'],'0')
                for field in ('peak','push_err','average','gate'):
                    self.assertEqual(r[field],s[field])

    def test_extended_scheduling_pressure(self):
        match('idle_cpu')
        calls=rows('idle_cpu-calls')
        self.assertEqual(len(calls),4580)
        self.assertEqual(sum(int(r['slow']) for r in calls)%10,0)
        data=rows('idle_cpu-tasks')
        self.assertTrue(all(int(r['cycles'])==max(int(r['old']),int(r['new']))for r in data))
        for r in data:
            for k in ('slot','cycles'):r[k]=int(r[k])
        outcomes=assess(data)
        table=[r for r in outcomes if r['kind']=='table']
        self.assertEqual([r['passing'] for r in table],[1843,24,412,0,69,0])
        self.assertFalse(any(r['screen'] for r in outcomes if r['kind']=='busy'))
