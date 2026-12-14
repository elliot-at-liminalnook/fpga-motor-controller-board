"""Independent checks for line units, finite ramps and faulty routes."""
import copy
from types import SimpleNamespace
import unittest

import shapely as sh

from temp_noise import confirm,read,LIVE,duration,match,np,Trial,tests
from coupled_line import LC,spans,route,modes,Strip,Paths,DATA,SENSOR


class Coupling(unittest.TestCase):
    def test_tline(self):
        value=LC(.3,.12)
        self.assertEqual(value.line(),(50.,6.))
        self.assertRaises(ValueError,LC,.3,.1,.32,.03)
        fine=match([1.25])[0]
        self.assertLess(fine['max_error_mV'],2.)
        self.assertLess(fine['rms_error_mV'],.15)

    def test_modal_sign(self):
        strong=modes(.26,5.)
        weak=modes(.6,5.)
        self.assertGreater(strong.lm,weak.lm)
        self.assertGreater(strong.cm,weak.cm)
        self.assertGreater(strong.line(1)[0],strong.line(-1)[0])
        self.assertAlmostEqual(strong.line(-1)[0]*2.,Strip(160.,260.).evaluate(5.)[-2],8)

    def test_reverse_clipping_and_layer(self):
        wire=[[5,.16,0.,0.,5.,0.]]
        for start,end,same in [(2.,9.,True),(9.,2.,False)]:
            row,=spans(wire,[[5,.16,start,.5,end,.5]])
            self.assertEqual(row.same,same)
            self.assertAlmostEqual(row.gap,.34)
            self.assertAlmostEqual(row.length,3.)
            self.assertEqual(row.start_v,2.)
            self.assertEqual(row.start_d,0. if same else 4.)
        self.assertFalse(list(spans(wire,[[0,.16,0.,.5,2.,.5]])))
        with self.assertRaises(ValueError):
            list(spans(wire,[[5,.16,0.,.05,2.,.05]]))

    def test_threshold_both_polarities(self):
        self.assertAlmostEqual(duration(np.array([0.,1.,2.]),np.array([0.,-10.,10.]),5.),1.)

    def test_actual_inputs(self):
        board=read(LIVE/'board.json')
        confirm(board)
        for ref in ('C1403','TH101','R121','U105','U1401','J2501','R1920'):
            part=copy.deepcopy(board[ref])
            part['dnp']=True
            self.assertRaises(ValueError,confirm,{**board,ref:part})
        p=Paths()
        self.assertEqual(len(p.near),9)
        self.assertAlmostEqual(sum(r.length for r in p.near),46.063457,5)
        self.assertEqual(len(p.arcs[SENSOR][1]),15)
        self.assertEqual(len(p.arcs[DATA][1]),2)
        alltests=list(tests())
        self.assertEqual(len({t.name for t in alltests}),54)

    def test_floating_segment(self):
        a=SimpleNamespace(net='fixture',tracks=[[0,.16,0.,0.,1.,0.],[0,.16,1.,0.,2.,0.]],
            pads={'p':sh.Point(0.,0.).buffer(.2),'q':sh.Point(2.,0.).buffer(.2)},barrels=[])
        route(a,{'p':'left','q':'right'})
        a.tracks[1][2]+=.01
        with self.assertRaises(ValueError):
            route(a,{'p':'left','q':'right'})


if __name__=='__main__':
    unittest.main()
