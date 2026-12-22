"""Reject timing faults, including an unchanged number of misaligned conversions."""
import ctypes as ct
from .test_hot import rows,match,unittest
from .test_feed import number,chosen
from ..lab import timer_table as x

U,L=ct.c_uint32,ct.c_uint64


class Domain(ct.Structure):
    _fields_=[('session',L),('epoch',L),('last',U),('marker',U),('interval',U),('denied',U)]


class Latch(ct.Structure):
    _fields_=[('session',L),('epoch',L),('status',U),('bound',U),('edge',U),('start',U)]


class Plan(ct.Structure):
    _fields_=[('units',ct.c_int32),('add',U),('cut',U)]


class Epoch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lib,_=x.executable()
        cls.step=cls.lib.pulse_epoch
        cls.step.argtypes=[ct.POINTER(t) for t in (Domain,Latch,Plan)]

    def test_timing_plan_and_first_error(self):
        origin=2**32-2000
        ok=Plan()
        for delta in range(-1441,1442):
            d=Domain(10,9)
            word=Latch(10,9,7,1200,origin-48000+delta,origin)
            code=self.step(d,word,ok)
            self.assertEqual(code!=0,abs(delta)>1440)
            if code:continue
            expected=min(8,(abs(delta)+8)//16)*(1 if delta>=0 else -1)
            self.assertEqual(expected,ok.units)
            self.assertEqual(d.interval,480000+expected*16)
            self.assertEqual(ok.add.bit_count()-ok.cut.bit_count(),expected)
            self.assertFalse((ok.add|ok.cut)&0b11000000111100000011)
            self.assertEqual(self.step(d,Latch(10,10,7,1200,word.edge+480000,
                                origin+d.interval),ok),0)

    def test_expired_quality_session_discontinuity_and_reset(self):
        base=150000
        for label,value in [('status',6),('bound',1201),('epoch',6),('session',0),
                             ('start',base+480001),('edge',base+432000+1441)]:
            d=Domain(10,4)
            q=Plan()
            self.assertEqual(self.step(d,Latch(10,4,7,100,base-48000,base),q),0)
            w=Latch(10,5,7,500,base+432000,base+480000)
            setattr(w,label,value)
            self.assertGreater(self.step(d,w,q),0)
            self.assertGreater(self.step(d,Latch(10,5,7,100,base+432000,base+480000),q),0)
            self.assertEqual((q.add,q.cut,q.units),(0,0,0))

    def test_checker_catches_a_bad_word_or_stale_page(self):
        match('tempo','timer_table')
        p=x.Page()
        self.assertNotEqual(self.lib.make_page(-9,p),0)
        for n in range(-8,9):
            self.assertEqual(self.lib.make_page(n,p),0)
            self.assertEqual(self.lib.verify_page(p,8,n),0)
            self.assertNotEqual(self.lib.verify_page(p,9,n),0)
            self.assertNotEqual(self.lib.verify_page(p,8,n+1),0)
        self.assertEqual(number(rows('timer_table-bits'),refused=32),1020)
        fetched=rows('timer_table-events')
        self.assertEqual(number(fetched,case='nominal',counts=1500,wrong=0),17)
        self.assertEqual(number(fetched,case='free',plan=-8,counts=1500,wrong=52),1)
        self.assertEqual(number(fetched,case='adc_plus',wrong=60),17)
        self.assertEqual(number(fetched,case='late',plan=-8,counts=1492),1)

    def test_pulse_effects_and_busy_counterexample(self):
        runs=rows('tempo-windings')
        self.assertEqual(number(runs,mode='identical',different=0),128)
        self.assertEqual(number(runs,within=1),1024)
        self.assertLess(max(float(r['peak']) for r in runs),66.5)
        for key,bound in [('short',.02),('long',.005),('compensate',.002)]:
            for x1,y in zip(chosen(runs,mode=key),chosen(runs,mode='identical'),strict=True):
                self.assertEqual(x1['index'],y['index'])
                self.assertLess(abs(float(x1['rms'])-float(y['rms'])),bound)
        clock=rows('tempo-clocks')
        self.assertEqual(number(clock,slot=1,extra=8,stretch=1.2,fits=1),1)
        self.assertEqual(number(clock,slot=1,extra=16,stretch=1.2,fits=0),1)
