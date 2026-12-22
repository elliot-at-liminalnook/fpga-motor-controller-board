"""Keep the device model disagreement and the cost of a larger bypass visible."""
from collections import Counter
from tempfile import TemporaryDirectory
from pathlib import Path
import json
from .test_hot import rows,match,np,unittest,EVIDENCE
from .test_feed import chosen,number
from ..lab import ktt,interrupt_branch as branch


class Isolation(unittest.TestCase):
    def test_local_source_cannot_be_substituted(self):
        match('ktt')
        with TemporaryDirectory()as folder:
            p=Path(folder)/'sample.zip'
            p.write_bytes(b'not the reviewed archive')
            with self.assertRaises(ValueError):ktt.archive(p)
        data=json.loads((EVIDENCE/'ktt.json').read_text())['results']
        self.assertEqual((data['sha256'],data['member']),(ktt.SHA,ktt.LIB))
        total=sum(data['charge_nC'].values())
        self.assertAlmostEqual(total,187.50135)
        points=rows('ktt-screen')
        self.assertEqual(len(points),12)
        for r in points:
            self.assertLess(abs(float(r['charge_nC'])/total-1.),.002)
            self.assertLess(float(r['charge_nC'])/335.,.57)
            hot=r['temperature']=='125.0'
            self.assertAlmostEqual(float(r['resistance_mohm']),3.654 if hot else 2.077,delta=.002)
            self.assertAlmostEqual(float(r['diode']),.79 if hot else .891,delta=.002)

    def test_lead_matches_energy_integral(self):
        match('lead_check')
        items=rows('lead_check-signed')
        self.assertEqual(len(items),40)
        for r in items:
            for k in ('sink_error','duration_error','wire_error'):
                self.assertLess(float(r[k]),.002)
            self.assertGreater(float(r['sink']),0.)
            self.assertAlmostEqual(float(r['initial'])+float(r['supply']),
                float(r['sink'])+float(r['lead'])+float(r['residual']),places=12)

    def test_pin_low_pass_is_exact_on_a_ramp(self):
        t=np.r_[0.,np.geomspace(1.e-15,150.e-6,1500)]
        x=42.-3.e5*t
        for tau in [1.e-6,1.e-5]:
            y=x-3.e5*tau*np.expm1(-t/tau)
            np.testing.assert_allclose(branch.first_order(t,x,tau),y,rtol=0.,atol=1.e-12)

    def test_two_switch_attempts_are_counted_including_failures(self):
        match('interrupt_branch')
        data=rows('interrupt_branch-runs')
        self.assertEqual(len(data),78)
        self.assertEqual(number(data,storage='supplier',completed=0),4)
        usable=chosen(data,completed=1)
        self.assertEqual(len(usable),69)
        self.assertEqual(number(usable,block_check=0),7)
        self.assertEqual(number(usable,veto_pin=0),17)
        for r in usable:
            self.assertGreater(min(float(r['a_rate']),float(r['b_rate'])),60.)
        self.assertEqual(Counter(r['comparison']for r in rows('interrupt_branch-summary')),
                         {'incomplete':5,'agree':23,'single':22})
        for direction in (-96.,38.):
            for program in ('ngspice','xyce'):
                parts=chosen(usable,solver=program,amps=direction)
                a,=chosen(parts,tag='base')
                b,=chosen(parts,tag='fine')
                self.assertLess(abs(float(a['block'])-float(b['block'])),.1)
                c,=chosen(parts,tag='loop20.0')
                if direction<0:
                    self.assertGreater(float(c['block']),100.)
                    self.assertLess(float(c['x_min']),-58.)
                else:self.assertGreater(float(c['a_max']),111.)

    def test_short_loop_is_not_a_free_cure(self):
        match('bypass')
        data=rows('bypass-cases')
        self.assertEqual((len(data),number(data,completed=1)),(70,70))
        pairs=rows('bypass-pairs')
        self.assertEqual(Counter(r['comparison']for r in pairs),{'agree':16,'single':38})
        for r in data:
            self.assertEqual(r['block_check'],'1')
            self.assertGreater(min(float(r['a_rate']),float(r['b_rate'])),300.)
            self.assertLess(float(r['b_rate_10']),2.5)
            self.assertLess(float(r['residual']),.88)
        bad=chosen(data,comparisons=0)
        self.assertEqual(number(bad,nF=100.,nH=20.),4)
        for cap,count in ((100.,0),(220.,1),(470.,15),(1000.,16)):
            self.assertEqual(sum(float(r['brim'])>100. for r in chosen(data,nF=cap)),count)
        for r in chosen(data,nF=470.):
            self.assertGreater(float(r['x_min']),-19.)
