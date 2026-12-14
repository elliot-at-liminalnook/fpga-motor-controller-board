"""Pairing, negative controls and omission identity for six switching sites."""
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

from site_switch import TRIALS,check_pair,stimuli,values


class PulseComparison(unittest.TestCase):
    def test_pairing_and_omissions(self):
        for leg in ('AU','AV','AW','BU','BV','BW'):
            for mesh,count in [('coarse',20),('mid',20),('fine',40)]:
                cases=dict(stimuli(leg,mesh,omit=True))
                self.assertEqual(len(cases),count)
                for r in cases.values():
                    self.assertEqual(r.leg,leg)
                    self.assertEqual(r.freeze,0.)
                for key in TRIALS:
                    p=cases[key+'_fixed']
                    q=cases[key+'_coupled']
                    check_pair(p,q)
                    self.assertEqual(q.first,'H' if key.startswith('p') else 'L')
                    self.assertEqual(q.bus,60.3 if '_' in key else 50.4)
                    self.assertEqual(abs(q.amp),72. if 'loose' in key else 60. if 'sharp' in key else float(key[1:]))
                if mesh=='fine':
                    for sign,active,idle in [('p','H','L'),('n','L','H')]:
                        for k in ('loose','normal','sharp'):
                            self.assertEqual(cases[f'{sign}_{k}_drive_absent'].missing,active)
                        self.assertEqual(cases[sign+'_loose_idle_absent'].missing,idle)
                        for key in ('loose_drive','sharp_drive'):
                            ref=cases[sign+'_'+key+'_absent']
                            self.assertEqual(ref.gate_components(active),(ref.extra_nf,1.e8))
                            self.assertEqual(ref.gate_components(idle),(ref.extra_nf,.06))
                            for tag in (['_step','_fine'] if key=='loose_drive' else ['_step']):
                                f=cases[sign+'_'+key+'_absent'+tag]
                                self.assertLess(f.step,ref.step)
                                self.assertEqual(replace(f,step=ref.step,reltol=ref.reltol),ref)
                        for k in (sign+'30',sign+'_loose'):
                            q=cases[k+'_coupled']
                            fine=cases[k+'_step']
                            self.assertLess(fine.step,q.step)
                            self.assertEqual(replace(fine,step=q.step,reltol=q.reltol),q)

    def test_late_trip(self):
        from late_trips import rated,tests
        rows=[dict(leg='AV',fitted='True',direction=sign,group=g,latest_A=v)
              for sign,v in [('into_motor',76.),('from_motor',74.)]
              for g in ('cool','nominal_contact','alternate_contact','ideal')]
        rows.append(dict(rows[0],latest_A=90.,fitted='False'))
        values,amp=rated('AV',rows)
        self.assertEqual(amp,80.)
        self.assertEqual(values['n'],74.)
        self.assertRaises(ValueError,rated,'AU',rows)
        self.assertRaises(ValueError,rated,'AV',rows[1:])
        cases=dict(tests('AV',amp))
        self.assertEqual(len(cases),8)
        for i,s in [('p',1),('n',-1)]:
            a=cases[i+'_stress']
            b=cases[i+'_stress_rise']
            self.assertEqual(a.amp,s*80.)
            self.assertEqual(b.amp,s*100.)
            self.assertEqual(a,replace(b,amp=a.amp))

    def test_reject_unequal_conditions(self):
        p=dict(stimuli('BU','fine'))
        a,b=p['p30_fixed'],p['p30_coupled']
        for other in (a,replace(b,leg='AU'),replace(b,amp=60.),replace(b,bus=60.3),
                      replace(b,freeze=10.),replace(b,on=b.on+1.),p['n30_coupled']):
            with self.assertRaises(ValueError):
                check_pair(a,other)

    def test_missing_waveforms_are_not_zero_peaks(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'site'
            path.with_suffix('.csv').write_text('name,status\np30_fixed,computed\n')
            with self.assertRaisesRegex(ValueError,'Missing site waveform'):
                values(path,dict(stimuli('BW','coarse')))


if __name__=='__main__':
    unittest.main()
