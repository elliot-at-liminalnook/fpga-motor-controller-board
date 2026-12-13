"""Keep independent reproductions of rejected control layouts."""
import unittest
from design import OUT,G,V,F
from layout import Layout,Cell,rect,TOP,MID,BOT
from power_copper import exit_pin
from tests_routing import findings


class ControlTrials(unittest.TestCase):
    def test_manual_key(self):
        b=Layout()
        c=Cell(b,'PERMITA',103,76)
        c.part('ES2',11.55,10.65)
        c.track('A_KEY_SRC',[(11.88,10.01),(11.88,11.65),(14.075,13.845)],.19)
        self.assertEqual(findings(b,'manual-key')['clearance'],1)

    def test_unfed_plane(self):
        from layout import drc
        b=Layout()
        b.zone(F,MID,rect(165,78,226,164))
        b.zone('SAFE12',MID,rect(60,92,82,145))
        path=b.output(OUT/'proof-unfed')
        self.assertEqual([i['type'] for i in drc(path,refill=True,save=True,show=0)['violations']],
                         ['isolated_copper']*2)

    def test_external_feed(self):
        b=Layout()
        c=Cell(b,'PERMITA',103,76)
        c.part('CFILTER',11.8,23.45,180)
        c.part('FILTER',8.9,27.5)
        exit_pin(c,'CFILTER',13.595,23.45,.32,.55,.25)
        c.track('A_EXTERNAL',[(13.22,22.545),(14.1,23.425),(14.1,26.69),
                (13.29,27.5),'FILTER:11'],.2)
        v=findings(b,'external-feed')
        self.assertEqual((v['shorting_items'],v['clearance']),(1,2))

    def test_support_channel(self):
        b=Layout()
        c=Cell(b,'HOLD')
        c.part('ES',110,118)
        c.track('B_REL_OUT',[(108.125,115.49),(109.84,117.205)],.18)
        self.assertEqual(findings(b,'support-lines')['clearance'],1)

    def test_supervisor_input(self):
        b=Layout()
        c=Cell(b,'PROOF')
        d=Cell(b,'HOLD')
        c.part('T0',123.45,130)
        d.part('SAFEA',116.5,130.2)
        exit_pin(c,'T0',121.665,130,.25,.5,.22)
        exit_pin(d,'SAFEA:2',118.32,130.2)
        c.track('SAFE12',[(84.0,130),(121.665,130)],.4,MID)
        v=findings(b,'supervisor-input')
        self.assertEqual((v['shorting_items'],v['hole_clearance']),(1,1))


if __name__=='__main__':
    unittest.main()

