"""Check scoring from unsynchronized load readings and from an independent oracle."""
from dataclasses import replace
import unittest
import numpy as np

from .test_balance import rows,json,EVIDENCE,manifest
from ..controller import verify_effort as verify
from ..controller.identify import Refusal
from ..lab import qualify_effort as q


def capture(sign,frequency):
    t=np.arange(3200)/20000.
    a=np.floor((t-.00002)*7200.)/7200.-189.5/921600.
    profile=verify.Tone(sign*1.6,sign*.008,frequency)
    load=profile.bias+profile.amplitude*np.sin(2.*np.pi*frequency*(a-.06))
    data=verify.Sweep(t,load,load,load,t-a,np.zeros_like(t),True,True,True)
    return data,profile


class TorqueGrade(unittest.TestCase):
    def test_timing_and_true_mean(self):
        for f in (37.5,62.5):
            for sign in (-1,1):
                sample,tone=capture(sign,f)
                result=verify.assess(sample,tone)
                self.assertAlmostEqual(result.score(),0.,places=7)
                self.assertAlmostEqual(result.gain,1.)
                self.assertAlmostEqual(result.delay_deg,0.)
                added=replace(sample,feedback=sample.feedback+.0005)
                score=verify.assess(added,tone)
                self.assertAlmostEqual(score.score(),.0005/.008*np.sqrt(2.)*100.)
                self.assertAlmostEqual(score.gain,1.)
                self.assertAlmostEqual(score.offset,.0005)
                flat=replace(sample,feedback=sample.feedback*0+tone.bias)
                self.assertAlmostEqual(verify.assess(flat,tone).score(),100.)
                drift=replace(sample,indicated=sample.indicated*.85)
                self.assertGreater(verify.assess(drift,tone).score(),500.)

    def test_wrong_experiment_refused(self):
        sample,tone=capture(1,37.5)
        late=sample.age.copy()
        late[-80:]+=.00012
        future=sample.age.copy()
        future[339]=-.00005
        jump=sample.clock.copy()
        jump[500:]+=.000004
        for obj in (replace(sample,age=late),replace(sample,age=future),replace(sample,clock=jump),
                    replace(sample,movement=np.linspace(0.,.002,3200)),replace(sample,clear=False),
                    replace(sample,restrained=False),replace(sample,scale_checked=False),
                    replace(sample,indicated=sample.indicated[:-1])):
            with self.assertRaises(Refusal):verify.assess(obj,tone)
        with self.assertRaises(Refusal):verify.assess(sample,replace(tone,Hz=50.))

    def test_selection_locked(self):
        kept=rows('fine_selection-score')
        for k,expect in [('small',.55),('preloaded',1.)]:
            subset=[r for r in kept if r['condition']==k]
            self.assertEqual(len(subset),4)
            first=min(subset,key=lambda r:(int(r['incorrect']),-int(r['correct']),float(r['margin'])))
            self.assertEqual(float(first['margin']),expect)

    def audit(self,lot,size):
        stem='fine_'+lot
        source=json.loads((EVIDENCE/(stem+'.json')).read_text())
        for k in ('inputs','outputs'):self.assertEqual(manifest(source[k]),source[k])
        self.assertEqual(source['results']['chosen'],{'preloaded':1.,'small':.55})
        actual=rows(stem+'-tests')
        decisions=rows(stem+'-grades')
        probes=rows(stem+'-probes')
        self.assertEqual(len(decisions),size)
        def key(d):
            return tuple(d[col] for col in ('index','spec','condition','stress'))
        self.assertEqual(len({key(d) for d in decisions}),len(decisions))
        response={}
        for e in actual:
            self.assertEqual(float(e['Hz']),50.)
            ok=(int(e['accepted']) and float(e['peak_load_Nm'])<=1.2*(float(e['bias'])+float(e['tone_Nm']))
                     and float(e['total_pct'])<=(50 if e['condition']=='small' else 20))
            self.assertEqual(bool(int(e['within'])),bool(ok))
            self.assertNotIn(e['option'],response.get(key(e),{}))
            response.setdefault(key(e),{})[e['option']]=int(e['within'])
        observe={}
        for p in probes:
            self.assertIn(float(p['Hz']),(37.5,62.5))
            observe.setdefault(key(p),[]).append(p)
        self.assertEqual(set(map(key,decisions)),set(response))
        for d in decisions:
            items=observe.get(key(d),[])
            choices=response[key(d)]
            self.assertEqual(int(d['opportunity']),max(choices.values()))
            self.assertEqual(int(d['qualified_truth']),choices.get(d['winner'],0))
            if d['stress'] in ('free','lost_scale'):
                self.assertEqual(len(items),0)
                self.assertEqual(int(d['admit']),0)
            early=[(float(z['score']),z['option']) for z in items if float(z['Hz'])==37.5]
            picked=min(early,key=lambda p:p[0],default=(1000.,''))
            self.assertEqual(d['winner'],picked[1] if picked[0]<1000. else '')
            review=[z for z in items if float(z['Hz'])==62.5]
            self.assertLessEqual(len(review),1)
            allowed=bool(review and not any(int(z['stopped']) for z in items) and
                     max(picked[0],float(review[0]['score']))<=(27.5 if d['condition']=='small' else 20.))
            self.assertEqual(allowed,bool(int(d['admit'])))
            if review:self.assertEqual(review[0]['option'],d['winner'])

    def test_selection_screen(self):self.audit('selection',156)

    def test_challenge(self):self.audit('challenge',400)

    def test_confirmation(self):
        self.audit('confirmation',312)
        picks=[a for a in rows('fine_confirmation-grades') if int(a['admit'])]
        failures=[a for a in picks if not int(a['qualified_truth'])]
        self.assertEqual([(a['index'],a['spec'],a['condition']) for a in failures],
                         [('8705','2','small')])
        self.assertEqual(sum(a['condition']=='preloaded' for a in picks),135)
        self.assertEqual(sum(a['condition']=='small' for a in picks),19)
