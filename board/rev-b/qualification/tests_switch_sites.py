"""Broken case, terminal and time resolution controls for the six-site study."""
from collections import Counter
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest

import switch_sites as s


class Sites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts={t['function']:t for t in json.loads((s.OUT/'live/board.json').read_text()).values()}

    def test_six_sites(self):
        pins=set()
        for leg in s.LEGS:
            main=dict(s.stimuli(leg,'fine',omit=True))
            late=dict(s.tests(leg,80.))
            choice=list(s.select(main,late))
            self.assertEqual(len(set(choice)),26)
            self.assertEqual(Counter(s.group(v) for v in choice),dict(routine=4,boost=2,
                             corner=4,omission=10,late=4,rise=2))
            for direction in 'pn':
                self.assertIn(direction+'_loose_drive_absent_fine',choice)
                self.assertIn('late_'+direction+'_stress_step',choice)
                self.assertIn(direction+'30_step',choice)
                self.assertNotIn(direction+'_loose_drive_absent_step',choice)
            for side in 'HL':
                part=self.parts[leg+'.DRV'+side]
                s.verify_driver(part,leg,side)
                pins.add(part['ref'])
                bad=deepcopy(part)
                next(v for v in bad['pads'] if v['pin']=='4')['net']=leg+'_OFF'+side
                with self.assertRaisesRegex(ValueError,'secondary'):
                    s.verify_driver(bad,leg,side)
            for name,p in [*main.items(),*late.items()]:
                for dev in s.fitted(leg,p):
                    s.verify(self.parts[leg+'.'+dev.key],dev,leg)
        self.assertEqual(len(pins),12)

    def test_missing_or_wrong_retry_record(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        p=dict(s.stimuli('BW','fine'))['p30_coupled']
        plan=list(s.attempts(p))
        stats={'backend':plan[1][0],'step_ns':plan[1][1],'retries':1}
        with TemporaryDirectory() as temp:
            path=Path(temp)
            tag=f'failed-{plan[0][0]}-{plan[0][1]:g}ns'
            (path/(tag+'.cir')).write_text('trial')
            log=path/(tag+'.log')
            log.write_text('Timestep too small')
            self.assertEqual(len(s.retries(path,p,stats)),2)
            with self.assertRaisesRegex(ValueError,'count'):
                s.retries(path,p,dict(stats,retries=0))
            log.write_text('unrelated failure')
            with self.assertRaisesRegex(ValueError,'time-step'):
                s.retries(path,p,stats)

    def test_different_omission(self):
        main=dict(s.stimuli('BW','fine',omit=True))
        late=dict(s.tests('BW',80.))
        with self.assertRaisesRegex(ValueError,'Incomplete'):
            list(s.select(main,{}))
        key='n_sharp_drive_absent'
        main[key]=replace(main[key],missing='H')
        with self.assertRaisesRegex(ValueError,'omission'):
            list(s.select(main,late))

    def test_single_fault_has_no_periodic_loss(self):
        p=dict(s.tests('AV',80.))['p_stress']
        dev=next(d for d in s.fitted('AV',p) if d.key=='BK')
        stats={'BK_I2us':1000.,'BK_peakA':55.,'BK_uJ':22.,'BK_peakV':81.,'BK_minV':-.1}
        r=s.device_dose(dev,p,stats,{'BK':(100000.,.022)},'late')
        self.assertIn('polarity',r['flags'])
        self.assertIn('voltage',r['flags'])
        self.assertNotIn('ripple',r['flags'])
        self.assertAlmostEqual(r['energy_uJ'],22.)
        for k in ('rate_Hz','rms_A','repeat_W','comparison_Hz'):
            self.assertIsNone(r[k])

    def test_late_summary_uses_actual_retry_step(self):
        event=dict(leg='BU',event='late_n_stress_step',backend='sparse',retries=2,phase_A=-80.,
                   requested_ns=.25,step_ns=.125,bus_V=60.3,**dict.fromkeys(s.MEASURE,1.))
        row=dict(event,event='n_stress_step',amp_A='-80.0')
        s.compare_late([row],[event])
        for bad in [dict(row,step_ns=.25),dict(row,retries='0'),dict(row,backend='klu'),dict(row,maxV=200.)]:
            self.assertRaisesRegex(ValueError,'Different late',s.compare_late,[bad],[event])
        self.assertRaises(ValueError,s.compare_late,[],[event])

    def test_thresholds_and_unresolved_event(self):
        a={k:100. for k in s.METRICS}
        a['peakIdleA']=0.
        self.assertTrue(s.difference(a,dict(a,peakIdleA=.149))['within'])
        for bad in [dict(a,peakIdleA=.15),dict(a,to1V_ns=-1.),dict(a,stepExcess_uJ=0.),
                    dict(a,maxV=101.02)]:
            self.assertFalse(s.difference(a,bad)['within'])
        a=dict(maxV=200.,idleGateV=19.9,onGateV=19.5,minGateV=-20.,peakIdleA=1.01)
        self.assertEqual(s.disposition(a,{'ONL':(0.,16.,120.,False)}),'drain gate idle ONL')

    def test_reject_wrong_mesh_or_tampered_table(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            out=root/'tab.csv'
            out.write_text('V\n10\n')
            log=root/'proof.json'
            s.write(log,dict(PCB='r',meshes=['fine'],inputs={},outputs={'tab.csv':s.digest(out)}))
            def check(mesh):
                s.load_proof('r',log,set(),[],['tab.csv'],meshes=[mesh])
            check('fine')
            self.assertRaises(ValueError,check,'coarse')
            out.write_text('V\n20\n')
            self.assertRaises(ValueError,check,'fine')


if __name__=='__main__':
    unittest.main()
