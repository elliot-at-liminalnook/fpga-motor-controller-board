from dataclasses import replace
import itertools
import unittest
from revc import transport as t,fleet
from revc.held import Mismatch


class Packets(unittest.TestCase):
    def test_raw_length(self):
        self.assertEqual(t.udp(0),84)
        self.assertEqual(t.udp(1472),1542)
        self.assertEqual(t.udp(16+4*48),278)
        self.assertEqual(t.serial(48,t.STRESS[0]),42620)
        self.assertEqual(t.wire(1542,100),123360)
        self.assertEqual(list(t.datagrams(12,192)),[1396,1012])
        self.assertEqual(list(t.datagrams(2,1486)),[1538,1538])
        self.assertEqual(list(t.datagrams(0,96)),[])
        with self.assertRaises(Mismatch):list(t.datagrams(1,1487))
        with self.assertRaises(Mismatch):t.udp(1473)
        with self.assertRaises(Mismatch):t.diag_count(3,2)
        with self.assertRaises(Mismatch):t.direct(47,2,1,5,t.STRESS[0])

    def test_process_transfer(self):
        # Three aligned chunks. Two initial register transfers, three
        # status reads, one final check, three 3-byte commands, 9 gaps.
        self.assertEqual(t.process(192,t.STRESS[0]),(192+6*7+9)*400+9000)
        self.assertGreater(t.process(68,t.STRESS[0])-t.process(64,t.STRESS[0]),1600)
        with self.assertRaises(Mismatch):t.process(65,t.STRESS[0])

    def test_estimate_counts(self):
        self.assertEqual(len(list(fleet.jobs())),594)
        self.assertEqual(len(list(fleet.motion())),1200)
        self.assertEqual(len(list(fleet.stock())),32)


class Queue(unittest.TestCase):
    def test_no_preemption(self):
        x=t.merge([(1,1,0,278),(2,0,1,134),(2,1,2,182)],100,t.STRESS[0])
        self.assertEqual(x[0,1],1+(278+134)*80)
        self.assertEqual(x[1,2],1+(278+134+182)*80)
        self.assertGreater(x[0,1],2+134*80)
        with self.assertRaises(Mismatch):t.merge([(1,0,1,134),(2,0,1,134)],100,t.STRESS[0])

    def test_busy_interval(self):
        jobs=[(60_000,10_000),(15_000,50_000),(100,800)]
        self.assertEqual(t.drain(jobs,0),75_000)
        self.assertEqual(t.drain(jobs,8_000),83_000)
        for release in itertools.product((0,1,11999,22000,28000),repeat=3):
            items=[(a,i%2,i,100*(i+1)) for i,a in enumerate(release)]
            expected=t.merge(items,100,t.STRESS[0])
            latest=[(a,t.wire(n,100)) for a,_,_,n in items]
            self.assertEqual(t.drain(latest,0),max(expected.values()))

    def test_diagnostics_and_late_host(self):
        free,occupied,retry,slow,burst,serial=t.STRESS
        x=t.cover(48,4,1,1000,'serial',free)
        self.assertEqual(x.command,281096)
        self.assertEqual(x.diag,491696)
        self.assertGreater(t.cover(48,4,1,1000,'serial',occupied).slack(),0)
        self.assertLess(t.cover(48,4,1,1000,'serial',burst).slack(),0)
        self.assertLess(t.cover(48,4,1,100,'serial',occupied).slack(),0)
        self.assertLess(t.cover(48,4,1,1000,'can5',retry).slack(),0)
        self.assertGreater(t.cover(48,4,2,1000,'can5',retry).slack(),0)
        for scenario in t.STRESS:
            for mode in ('serial','logic','can5'):
                with_log=t.cover(48,4,1,1000,mode,scenario)
                without=t.cover(48,4,0,1000,mode,scenario)
                self.assertEqual(with_log.command,without.command)
        delayed=replace(free,release=970_000)
        self.assertLess(t.cover(48,4,0,1000,'serial',delayed).slack(),0)
        self.assertLess(t.chain(48,4,0,1,'serial',delayed).slack(),0)

    def test_overlap(self):
        default=t.STRESS[0]
        before=t.chain(48,4,1,1,'serial',default)
        after=t.chain(48,4,1,1,'overlap',default)
        self.assertEqual(after.command,before.command)
        self.assertLess(before.slack(),0)
        self.assertGreater(after.slack(),0)
        self.assertEqual(before.diag-after.diag,8*t.serial(48,default))
        self.assertLess(t.chain(48,4,1,1,'overlap',t.STRESS[-1]).slack(),0)
        self.assertEqual(t.chain(24,4,1,4,'overlap',default),t.chain(8,4,1,1,'overlap',default))

    def test_power_without_intent(self):
        with_retry=t.STRESS[2]
        self.assertLess(t.power(48,4,2,5,with_retry)['slack_ns'],0)
        packed=t.power(48,4,2,5,with_retry,'combined')
        unprotected=t.power(48,4,2,5,with_retry,'none')
        self.assertGreater(packed['slack_ns'],0)
        self.assertEqual(unprotected['signed_ready_ns'],0)
        self.assertEqual(packed['packets'],1)
        self.assertGreater(packed['signed_ready_ns'],0)
        with self.assertRaises(Mismatch):t.power(48,4,3,5,with_retry)
        self.assertLess(t.native(48,4,4,t.STRESS[0])['room_per_reply_ns'],0)
