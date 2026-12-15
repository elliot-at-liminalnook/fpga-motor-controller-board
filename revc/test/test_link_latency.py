"""Hand cases for the timing readback, independent of the packet decoder."""
import unittest
from revc import link_latency as link
from revc.held import Mismatch


def traces():
    return [dict(ms=(j+1)*.05,latch=10 if j>=10 else -1,H_active=1,
                 H_request_uA=(1000000 if j<10 else -2000000 if j<20 else -1000000))
            for j in (0,5,10,15,20,24)]


class Timing(unittest.TestCase):
    def test_coarse_grid(self):
        self.assertEqual([link.on_grid(v) for v in (0,1,999,1000,1001)],[0,1000,1000,1000,2000])
        # A command arriving one us after the last legal instant needs a new target.
        self.assertEqual(link.on_grid(10950+1050),12000)
        self.assertEqual(link.on_grid(10951+1050),13000)

    def test_queue_lead(self):
        settings=dict(state_us=324,command_us=282,monitor_us=879)
        trials={r.name:d for r,d in link.scenarios(settings)}
        self.assertEqual(len(trials),60)
        self.assertEqual(trials['instant_950']['endpoint_us'],1050)
        self.assertEqual(trials['host_500']['endpoint_us'],2500)
        self.assertEqual(trials['state_500']['endpoint_us'],3500)
        self.assertEqual(trials['state_0']['endpoint_us'],3000)
        self.assertEqual(trials['state_50']['endpoint_us'],3950)
        with self.assertRaises(Mismatch):list(link.scenarios(dict(settings,monitor_us=951)))

    def test_clock_and_request(self):
        f=link.frames(traces(),25,10)
        self.assertEqual(f[10]['ms'],.55)
        values=link.asks(f,'H')
        self.assertEqual(values,[1000000,-2000000,-1000000])
        self.assertEqual(link.residuals(values),
           dict(updates=3,midpoints=1,changes=1,max_hold_error_A=3.,bracketed=1,max_linear_error_A=2.))
        self.assertEqual(link.residuals([0,0,1])['max_linear_error_A'],.0000005)

    def test_missing_or_mistimed_frame(self):
        a=traces()
        for data in (a[1:],a[:-1],a+[a[0]],a[:1]+a[2:]):
            with self.assertRaises(Mismatch):link.frames(data,25,10)
        for field,value in [('latch',-1),('ms',.56),('ms',.5)]:
            a=traces()
            a[2][field]=value
            with self.assertRaises(Mismatch):link.frames(a,25,10)
        with self.assertRaises(Mismatch):link.frames(traces(),25,11)

    def test_bad_recording(self):
        for field,value in [('H_request_uA',0),('H_request_uA',1.5),('H_active',0)]:
            a=traces()
            a[1][field]=value
            with self.assertRaises(Mismatch):link.asks(link.frames(a,25,10),'H')

    def test_invalid_wire(self):
        fleet=[dict(axes=48,topology='switched',group=4,links=1,Mbps=1000,backend='serial',
                    stream_div=1,stress='isolated',window='fits',command_bound_ns=281096,
                    state_bound_ns=323440,cycle_bound_ns=491696)]
        intent=[dict(stress='retry',group=4,rate=5,preempt_cost=96,slots=2,delay_us=4,
                     valid=1,fits=1,finish_bound_ns=878200,service_margin_ns=66800)]
        op=[dict(move='normal',layout='region',steps=1,completed=1,H_spare=378,arm_spare=374)]*6
        self.assertEqual(link.budget(fleet,intent,op)['command_us'],282)
        with self.assertRaises(Mismatch):
            link.budget([dict(fleet[0],cycle_bound_ns=1000001)],intent,op)
        with self.assertRaises(Mismatch):
            link.budget(fleet,[dict(intent[0],service_margin_ns=66801)],op)
        with self.assertRaises(Mismatch):
            link.budget(fleet,intent,op[:-1])
