"""Independent measurement, time and no-contact gates for the sensor expansion."""
from .test_hot import rows, match, unittest, np
from .test_feed import chosen,number
from ..lab import observations as obs,port
from ..controller import zero_reference as zero
from ..controller.identify import Refusal
import subprocess
import tempfile
from pathlib import Path


class SensorLink(unittest.TestCase):
    def test_native_receiver_and_independent_silence(self):
        match('observations','port')
        tests=list(obs.frames())
        self.assertEqual(len(tests),300)
        obs.native(tests)
        # ev_watch runs even if no frame was delivered. Test the final tick,
        # sticky fault and a full tick wrap without relying on a simulator.
        with tempfile.TemporaryDirectory()as work:
            path=Path(work)/'silence'
            code=r"""
#include "reve/controller/observation.h"
#include <assert.h>
int main(void){
    EVStream stream={0x100000000ULL-150,1,1,1,125,220,230,0,0};
    uint64_t end=stream.when+232u;
    assert(ev_watch(&stream,end)==0u);
    assert(ev_watch(&stream,end+1u)==EV_COMPLETE);
    assert(ev_watch(&stream,end)==EV_COMPLETE);
    EVSample output;
    EVFrame packet={0};
    assert(ev_take(&stream,&packet,&output)==EV_COMPLETE);
    assert(output.age==0u && output.value[0]==0);
    assert(ev_watch(0,1)==EV_BIND);
    return 0;
}"""
            subprocess.run(['/usr/bin/cc','-Wall','-Werror','-std=c17','-I.','-xc','-','-o',path],
                        input=code,text=True,cwd=port.EVIDENCE.parents[1],check=True,timeout=30)
            subprocess.run([path],check=True,timeout=10)
        costs=rows('observations-costs')
        for cpu,limit in [('m4',815),('m7',808)]:
            results=chosen(costs,cpu=cpu)
            self.assertEqual(len(results),300)
            self.assertEqual(max(int(r['busy'])for r in results),limit)
            self.assertEqual(sum(r['test'].startswith('damage_')for r in results),256)

    def test_delayed_fir_reproduces_interpolated_physics_and_noise(self):
        x=np.random.default_rng(75471).normal(0,.2,36)
        for rate in (2000,4000,8000):
            w=port.average(rate)
            n=int(port.CLOCK/rate)
            corr=[w[j:]@w[:-j]/(w@w)for j in range(n,len(w),n)]
            taps=np.array([.9880690906950905,.154011272356854] if rate==2000
                          else [.90361518,.42801688,.01676766])
            self.assertAlmostEqual(taps@taps,1,delta=2e-8)
            for j,expected in enumerate(corr,1):
                self.assertAlmostEqual(taps[:-j]@taps[j:],expected,delta=2.e-6)
            for amplified in (False,True):
                for past,coeff in zip((0.,25.),port.weights(rate,amplified),strict=True):
                    t=port.times(rate,amplified)+past
                    reference=w@np.interp(-t,np.arange(-35,1)*50.,x)
                    self.assertAlmostEqual(coeff@x[::-1],reference,places=13)
        data=rows('port-ranges')
        self.assertEqual(number(data,hz=4000,amplified=1,wait_ms=2.),1)
        self.assertEqual(number(data,hz=4000,amplified=0,wait_ms=40.25),1)

    def test_holdout_assembly_and_independent_outcomes(self):
        match('port_hand','search_contact')
        data=rows('port_hand-all')
        self.assertEqual(len(data),6720)
        self.assertEqual(sum(int(v['records']) for v in data if v['task']=='1'),45998392)
        for score in rows('port_hand-scores'):
            these=chosen(data,mode=score['mode'],task=score['task'])
            self.assertEqual(len(these),96)
            self.assertEqual(number(these,won=1),int(score['wins']))
            self.assertEqual(number(these,refused=1),1)
        for mode,ok in [('far',95),('direct',88),('direct8',80),('fast',95),('warm',0)]:
            self.assertEqual(number(data,mode=mode,task=8,won=1),ok)
        table=rows('search_contact-scores')
        warm=chosen(table,lot='confirmation',scene='warm')
        self.assertEqual(number(warm,policy=60,wins=0,touch=92,free=0),1)
        self.assertEqual(number(warm,policy=100,wins=86,false=9),1)
        self.assertEqual(number(warm,policy=0,wins=94,refused=2,false=0),1)
        challenge=chosen(table,lot='challenge',policy=0)
        self.assertEqual(number(challenge,scene='shift',wins=0),1)
        self.assertEqual(number(challenge,scene='loaded',wins=24,refused=0),1)
        self.assertEqual(number(challenge,refused=24),2)

    def test_zero_requires_separate_truth_and_stability(self):
        t=np.arange(400)*.00025
        z=np.full(400,.004)
        def use(t,y,u=True,s=True):
            return zero.proposed_zero(t,y,.006,.8,unloaded=u,stationary=s)
        self.assertAlmostEqual(use(t,z),.011)
        for args in [(t,z,False),(t,z,True,False),(t[:-1],z[:-1]),(t,z*2),
                     (t*1.1,z),(t,z*float('nan')),(t,z+np.linspace(-.002,.002,400))]:
            with self.assertRaises(Refusal):use(*args)
