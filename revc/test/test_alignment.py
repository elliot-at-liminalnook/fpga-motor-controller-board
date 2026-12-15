import math
import unittest
from revc import alignment as a,epoch


class FrameClocks(unittest.TestCase):
    def test_strobe_windows(self):
        for s in a.conditions():
            self.assertGreater(s.gap(),1.4)
            self.assertGreaterEqual(s.elapsed,a.EARLIEST)
            self.assertLessEqual(s.elapsed,a.THRESHOLD)
            self.assertLess((a.THRESHOLD+2)/s.hz,8.)
            self.assertGreater(642/s.hz,8.)
            self.assertLess(s.hz,80.)
            self.assertLessEqual(s.hz/2,40.)
            for shift in (1680,2068):
                start,delay=s.delay(shift)
                actual=delay/s.f-start+25*s.interval
                self.assertAlmostEqual(25+s.center(shift),actual)
                self.assertLess(abs(s.center(shift)),.8 if s.marker=='wire' else 2.1)
        self.assertLess(a.Sync(-.03,.0001,76,'wire').gap(),.2)
        self.assertLess(a.Sync(-.03,.0001,78,'wire').gap(),0.)

    def test_interval_and_age(self):
        cases=list(a.clock_table())
        self.assertEqual(len(cases),40)
        self.assertEqual(min(t['min_ticks'] for t in cases),a.MINIMUM)
        self.assertEqual(max(t['max_ticks'] for t in cases),a.MAXIMUM)
        # Independent counter prediction from enumerating nominal windows.
        for s in a.conditions():
            triggered=next((k for k in range(1,5001) if
                  abs(k*50*a.NOMINAL/s.f-k*50)>2.),'')
            saved=next(x for x in cases if x['profile']==s.title())
            self.assertEqual(saved['first_frame_beyond_2us'],triggered)
            bits=72/(10.5*(1+s.main))
            self.assertGreater(math.floor(bits*s.hz)-2,a.EARLIEST-1)
        for row in epoch.evidence():
            self.assertEqual(bool(row['authorized']),row['case']=='ok')

    def test_rollover(self):
        q=epoch.Window(65500,0)
        q.complete(65500+512,0)
        q.next_mark(65500+4001)
        q.complete(65500+4001+598,1)
        q.restart(q.mark+600,True,True)
        self.assertTrue(q.on)
        q.next_mark(q.mark+65536+3800)
        self.assertFalse(q.on)
        self.assertEqual(q.stopped,65500+4001+4002)

    def test_boundary_and_duplicate(self):
        for arrival in (511,512,598,599,65536+512):
            q=epoch.Window(0,0)
            q.complete(arrival,0)
            self.assertEqual(q.valid,int(arrival in (512,598)))
            q.complete(arrival+1,0)
            self.assertTrue(q.reason)
            self.assertFalse(q.on)

    def test_backlog(self):
        # A task can meet its own first deadline yet monopolize more
        # than one frame and starve the next task.
        s=a.Sync(-.03,.0001,74,'select')
        t=next(a.scenarios(s,'P',False))
        x=dict(elapsed=532,slow=1418,busy=937,decode_busy=329,decode_slow=524,
               standard_busy=938,standard_slow=1519,reduce_busy=853,reduce_slow=1301,total_data=456)
        self.assertGreater(a.schedule(t,s,[x],'original')[0],0)
        self.assertLess(a.schedule(t,s,[x]*200,'original')[0],0)
        self.assertLess(a.schedule(t,s,[x]*200,2)[2],0)
        for cost in (0,1,'sram'):
            left,late,reuse,_,_=a.schedule(t,s,[x]*200,cost)
            self.assertGreater(min(left,reuse),0)
            self.assertEqual(late,0)

    def test_unobservable_common_rate(self):
        fast=round(48.5*a.NOMINAL)
        self.assertTrue(epoch.exercise(5,fast,'ok').on)
        self.assertTrue(epoch.exercise(19,round(50*a.NOMINAL),'ok').on)
