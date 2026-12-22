"""A legal wire state need not be true. Keep invisible failures visible."""
import json
import unittest
import numpy as np
from ..lab import hall_check as h
from ..lab.records import EVIDENCE,manifest
from .test_balance import rows


class LearnedSectors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        so,_=h.build('test_edges',[h.C],c=True,shared=True)
        cls.fn=h.connect(so)
        cls.r=h.hr.fixture('development',8102)
        cls.fit=h.hs.predict(cls.r,'development',8102)
        cls.raw=h.capture(cls.r,'clean',np.arange(4000)/h.RATE)[1]

    def test_counter_wrap_and_first_read(self):
        cfg=h.settings(self.fit,'refine')
        stop,reason,x=h.test(self.fn,cfg,self.raw)
        self.assertEqual((stop,reason),(len(self.raw),0))
        self.assertGreater(x[-1,2],0)
        self.assertLess(self.raw[16,1],self.raw[15,1])
        self.assertLess(self.raw[82,2],self.raw[81,2])
        # A different unsigned counter origin cancels exactly. Position
        # adjustments do not enter the speed observation.
        trial=self.raw.copy()
        trial[:,3]=(trial[:,3]+1472)%3200
        y=h.test(self.fn,cfg,trial)[2]
        self.assertTrue(np.array_equal(x,y))
        frozen=h.test(self.fn,h.settings(self.fit,'keep'),self.raw)[2]
        self.assertTrue(np.array_equal(x[:,0],frozen[:,0]))
        self.assertGreater(max(abs(x[:,1]-frozen[:,1])),.001)
        t=self.raw[:8].copy()
        t[:,1]=np.arange(1,9)
        t[:,2]=50*t[:,1]
        self.assertEqual(h.test(self.fn,cfg,t)[1],0)

    def test_bad_frame_persists(self):
        for field,dest,code in [(0,0,4),(1,0,2),(2,500,2),(3,3200,4),(4,7,4)]:
            data=self.raw.copy()
            data[100,field]=dest
            k,why,out=h.test(self.fn,h.settings(self.fit,'refine'),data)
            self.assertEqual((k,why),(100,code))
            self.assertFalse(out[100:,:2].any())
        for bad in ('sign','method','word','prior','center'):
            settings=h.settings(self.fit,'refine')
            if bad=='sign':settings.sign=0
            elif bad=='method':settings.method=3
            elif bad=='prior':settings.prior=np.nan
            elif bad=='word':settings.word[0]=settings.word[1]
            else:settings.center[1]=np.inf
            self.assertEqual(h.test(self.fn,settings,self.raw)[1],1)

    def test_motion_and_freezes(self):
        meta=json.loads((EVIDENCE/'hall_changes.json').read_text())
        for k in ('inputs','outputs'):self.assertEqual(meta[k],manifest(meta[k]))
        data=rows('hall_changes-trials')
        self.assertEqual(len(data),480)
        for x in data:
            fault=x['fault']
            self.assertLess(float(x['slew_deg']),.50001)
            if fault=='drift' and x['method']=='prior':
                self.assertIn(x['reason'],('32','64'))
                self.assertLess(int(x['ticks']),2000)
            elif fault in ('clean','drift','both'):
                self.assertEqual(x['reason'],'0')
                if fault=='both':self.assertGreater(int(x['negative']),0)
                if fault=='clean' and x['method']!='keep':
                    self.assertLess(float(x['after_ms5']),2.44)
            else:
                self.assertGreater(int(x['reason']),0)
                self.assertTrue(3400<=int(x['ticks'])<=3548)
