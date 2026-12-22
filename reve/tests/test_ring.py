import unittest
import ctypes as ct
import math
import numpy as np

from ..lab import rim as h
from .test_balance import rows,json,manifest,EVIDENCE


class Ring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path,_=h.h.build('rim_read',['reve/lab/rim_check.c'],c=True,shared=True)
        fn=ct.CDLL(str(path)).compare_ring
        fn.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_uint,ct.c_void_p]
        fn.restype=ct.c_uint
        cls.run_c=fn

    def read(self,drive,start=None):
        if start is None:start=np.zeros(6,'u4')
        arr=np.ascontiguousarray(drive,dtype='u4')
        out=np.empty(len(arr),'u4')
        end=self.run_c(start.ctypes.data,arr.ctypes.data,len(arr),out.ctypes.data)
        self.assertEqual(end,out[-1])
        return out

    def test_every_possible_rotation_and_sign(self):
        # Motor and coarse sensor have independent origins.
        a=np.sin(np.arange(250000)*.00023)*1.9
        v=np.round(a/(np.pi*2.)*3200+.3)%3200
        w=np.floor(a/(np.pi*2.)*384+.75).astype(int)%4
        data=np.column_stack((np.arange(len(a)),np.ones(len(a)),v,w^(w>>1)))
        self.assertFalse(self.read(data).any())
        for polarity in (-1.,1.):
            u=data.copy()
            u[:,2]=(v*polarity)%3200
            u[:,3]=1
            code=self.read(u)
            self.assertTrue(np.all(code[np.argmax(code):]==16))
            self.assertEqual(np.argmax(code),np.argmax(abs(v-v[0])*(v<1600)>44/3))

    def test_each_corrupt_input_latches(self):
        records=np.array([[i,1,700,1] for i in range(31)])
        for col,new,why in [(0,8,2),(1,2,1),(2,3200,1),(2,710,4),(3,2,8),(3,4,1)]:
            a=records.copy()
            a[14,col]=new
            returned=self.read(a)
            self.assertTrue(np.all(returned[14:]==why))
            self.assertTrue(np.all(returned[:14]==0))
        bad=np.array([0,1000,1,0,2**31-1,3],'u4')
        self.assertEqual(self.read(records,bad)[0],32)

    def test_distance_logic(self):
        width=math.degrees(2.*math.pi/384.)
        installed=math.degrees(2.*(.2/60.+.0008+18.*50.e-6))
        worst=width+installed+360./3200.
        self.assertLess(worst,44*.0375)
        self.assertGreater(worst,43*.0375)
        bound=44*.0375+width+math.degrees(2.*(.2/60.+18.*50.e-6)+18.*.0001)
        self.assertLess(bound,3.176)
        self.assertLess(bound*15.+34.51,83.)
        for i in range(8540,8556):
            _,time,disc=h.layout('confirmation',i,.2)
            self.assertLessEqual(time,1.)
            self.assertLessEqual(abs(disc).max(),.2)
            self.assertGreater(h.SCALE+np.diff(np.r_[disc,disc[0]]).min(),.57)

    def test_exposure_alarm_and_physical_outcomes(self):
        source=json.loads((EVIDENCE/'rim.json').read_text())
        for key in ('inputs','outputs'):self.assertEqual(manifest(source[key]),source[key])
        trials=rows('rim-trials')
        self.assertEqual(len(trials),376)
        stable=[z for z in trials if z['title'] in ('motion','hot_motion','locked','heated')]
        self.assertEqual(len(stable),104)
        self.assertTrue(all(int(t['effect'])==0 for t in stable))
        frozen=[y for y in trials if y['hold']=='both' and y['title']!='lost']
        self.assertEqual(len(frozen),128)
        for y in frozen:
            self.assertTrue(int(y['live'])>int(y['onset']) and int(y['warning']))
            self.assertLessEqual(float(y['excursion']),1.624)
            self.assertLess(float(y['remaining_deg']),31.)
            self.assertFalse(int(y['left']))
        self.assertEqual(sum(int(y['angle_tick'])>=0 for y in frozen),127)
        for t in trials:
            if t['title']=='lost':
                self.assertEqual(int(t['opposite']),int(t['left']))
                self.assertGreater(int(t['left']),0)
            elif t['title']=='beyond':self.assertEqual(t['early'],'1')

    def test_combined_port(self):
        for name in ('rim_link','rim_formal','rim_fit'):
            src=json.loads((EVIDENCE/(name+'.json')).read_text())
            for key in ('inputs','outputs'):self.assertEqual(manifest(src[key]),src[key])
        trials=rows('rim-port')
        self.assertEqual(len(trials),63)
        self.assertEqual(sum(int(t['observations']) for t in trials),396320)
        self.assertEqual({int(t['bit']) for t in trials if t['defect']=='6'},set(range(40)))
        prior={(t['index'],t['title']):t for t in rows('rim-trials')}
        for i,d in enumerate(trials):
            begin,stop,period,tick=map(int,(d['first_permission'],d['last_edge'],d['C_period'],d['port_tick']))
            self.assertEqual(begin,24399)
            if i>=49:
                y=prior[tuple(d['case'].split('-'))]
                self.assertEqual(int(y['proposal']),int(d['C_cause']))
                self.assertEqual(int(y['ticks']),int(d['observations']))
                self.assertEqual((int(y['first'])-1)*3 if int(y['first'])>0 else -1,period)
            if period>=0:
                self.assertIn(stop-period*400,(201,202,203))
                self.assertEqual(stop,tick+1)
            elif d['defect'] in ('8','9'):
                self.assertGreater(stop,0)
                self.assertLess(stop,135*400+326)
            else:self.assertEqual(stop,-1)
        self.assertEqual([r['result'] for r in rows('rim-formal')],['PASS','PASS','FAIL','FAIL'])
        p=rows('rim-fit')
        self.assertEqual(len(p),6)
        self.assertTrue(all(r['screen']=='1' and r['hold']=='unknown' for r in p))
        self.assertTrue(all(float(r['achieved_MHz'])>=29 and float(r['logic'])<=.8*float(r['logic_total'])
                            for r in p))
