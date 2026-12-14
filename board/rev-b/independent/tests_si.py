"""Bad solver coverage, unreferenced copper and corrupted signal results."""
import tempfile
from pathlib import Path
import unittest
from case_si import impedance,check_void,solved,coupled
from line_inputs import coupon
from provenance import PCB


def section(z=50.):
    return {'len_mm':15.,'layer':'F.Cu','z_ohm_per_line':z}


def line():
    return dict(net='D_P',target=dict(diff=True,ohm=100.),tdr=dict(rise_ps=1000.),
       impedance=dict(mean=99.,min=80.,max=105.,within_5pct=.8),vias=0,delay_ps=175.,
       accuracy=dict(impedance=dict(field_share=1.)),segments=[section(),section(40.)],
       length_mm=30.,path={},warnings=[],
       field_solver_run=dict(planned=2,solved_now=1,failed_now=0,from_cache=1,not_solved=0))


class SignalTests(unittest.TestCase):
    def test_field_coverage(self):
        d=line()
        self.assertTrue(solved(d))
        d['field_solver_run'].update(solved_now=0,not_solved=1)
        self.assertFalse(impedance(d,'D_P',100.)['complete'])
        d['field_solver_run'].update(failed_now=1)
        with self.assertRaises(ValueError):
            solved(d)

    def test_plane(self):
        d=line()
        d['net']='VOID'
        d['segments']=[section(None)]*2
        d['impedance']['mean']=None
        d['warnings']=['sections without a reference plane']
        self.assertTrue(check_void(d))
        d['segments'][1]=section()
        self.assertFalse(check_void(d))

    def test_local_not_average(self):
        d=line()
        x=impedance(d,'D_P',100.)
        self.assertEqual(x['outside_ten_mm'],15.)
        self.assertEqual(x['exceptions'][0]['ohm'],80.)
        self.assertEqual(x['exceptions'][0]['start_mm'],15.)
        d['segments'][0]=section(None)
        self.assertEqual(impedance(d,'D_P',100.)['missing_mm'],15.)

    def test_bad_result(self):
        for key,bad in [('target',{'diff':False,'ohm':100.}),('net','D_N'),('vias',1),
                        ('length_mm',15.),('segments',[section(-2.),section()])]:
            with self.assertRaises(ValueError):
                impedance({**line(),key:bad},'D_P',100.)

    def test_victims(self):
        d=dict(rows_omitted=0,victims=1,threshold=.01,critical=1,rise_ps=1000.,
               rows=[dict(net='D_P',partner='D_N',next=.02,fext=.001,critical=True)])
        self.assertEqual(coupled(d,['D_P','D_N','CLK']),(['CLK'],d['rows']))
        d['rows_omitted']=1
        with self.assertRaises(ValueError):
            coupled(d,['D_P','D_N'])

    def test_coupon(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.kicad_pcb'
            coupon(PCB,path)
            text=path.read_text()
            self.assertEqual(text.count('(type "copper")'),6)
            self.assertEqual(text.count('(segment '),5)
            self.assertIn('(width 0.32)',text)


if __name__=='__main__':
    unittest.main()
