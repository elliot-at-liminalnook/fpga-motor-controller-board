"""Part selection and manufacturer evidence regressions for the six bridges."""
import tempfile
from pathlib import Path
from unittest.mock import patch
import unittest
from design import circuit,LEGS
import references


class Selection(unittest.TestCase):
    def test_damping(self):
        # Both 330 mΩ and a usable end termination are required. The old
        # order string requested 6.6 times the WSLP1206 1% range maximum.
        c=circuit()
        for label in LEGS:
            p=c.parts[label+'.RDC']
            self.assertEqual(p.value,'0R33')
            if p.mpn.startswith('WSLP1206') and p.mpn.endswith('FEA'):
                self.assertLessEqual(.33,.05)
            self.assertEqual(p.mpn,'D1WEL1206MR330F-T5')
            self.assertEqual(p.land,'bh:TFT_WEL1206')
            self.assertEqual([p.net(1),p.net(2)],['LINK',label+'_DAMP'])

    def test_wel_copper(self):
        import lands
        fp=next(z for z in lands.custom_lands() if '"TFT_WEL1206"' in z[0])
        for pin,x in [(1,-1.5),(2,1.5)]:
            self.assertIn(lands.smt(pin,x,0,1.80,1.84),fp)

    def test_bypass_part(self):
        group=[p for p in circuit().parts.values() if p.value=='2u2 25V']
        self.assertEqual(len(group),14)
        self.assertEqual({p.mpn for p in group},{'CC0805KKX7R8BB225'})

    def test_adc_only_small_resistors(self):
        from dataclasses import replace
        from passive_check import read,verify,HERE
        small=[p for p in circuit().parts.values() if '_0402_' in p.land]
        self.assertEqual(len(small),16)
        data=read('RC0402FR-07470RL',(HERE/'passives.md').read_text())
        for p in small:
            verify(p,data)
        for field in ({'volt':25},{'watt':.04}):
            with self.assertRaises(AssertionError):
                verify(small[0],replace(data,**field))
        with self.assertRaises(AssertionError):
            verify(replace(small[0],key='LIMIT.IS'),data)

    def test_preserve_register(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'index.md'
            notes='\n## Other records\n\nKeep these even when the table changes.\n'
            path.write_text('# Devices\n\n## TI downloads\n\nStale\n'+notes)
            with patch.object(references,'DOC',path), patch.object(references,'CACHE',Path(folder)):
                references.register()
                first=path.read_text()
                references.register()
                self.assertTrue(first.endswith(notes))
                self.assertNotIn('Stale',first)
                self.assertEqual(first,path.read_text())

    def test_value_change(self):
        from passive_check import parse, verify
        from dataclasses import replace
        p=circuit().parts['AU.SCH']
        s=(p.mpn+' Case Code (EIA / mm) 1206 / 3216 Capacitance 2,200 pF '
           'Voltage DC 250 VDC Tolerance 5% Temp. Coefficient C0G')
        checks=parse(p.mpn,s)
        verify(p,checks)
        for prop in [dict(val=2.2e-6),dict(tol='10%'),dict(temp='X7R'),
                     dict(volt=100),dict(size='0805')]:
            with self.assertRaises(AssertionError):
                verify(p,replace(checks,**prop))
        with self.assertRaises(AssertionError):
            parse('C1206C222JAGACTU-NONEXISTENT',s)

    def test_series_choice(self):
        from adc_edges import wave_stats
        # Rise and transit in ns. Fast edge, light load, high line
        # impedance from geometry sensitivity. Match the failing AU case.
        cases=[[.99*r,5.,4.,.4,55.6564,1.36] for r in [33.,40.2]]
        peaks=wave_stats(cases,144)
        self.assertGreater(peaks[0,0],3.8)
        self.assertLess(peaks[1,0],3.75)
        self.assertEqual(peaks[1,-1],1.)
        c=circuit()
        for ix,n in enumerate(LEGS):
            self.assertEqual(c.parts['CLK.LINE'+str(ix)].mpn,'RC0603FR-0740R2L')
            self.assertEqual(c.parts[n+'.SD'].mpn,'RC0603FR-0733RL')


if __name__=='__main__':
    unittest.main()
