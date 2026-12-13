"""KiCad regression cases for the module interface and communications group."""
import unittest

from layout import Layout,Cell,pt,BOT,TOP,MID
from design import G,V,F,OUT
from power_copper import exit_pin
from tests_routing import findings
import sockets
from place_control import X,Y,module


class Interfaces(unittest.TestCase):
    def test_socket_offset_and_duplicate_stitch(self):
        b=Layout(48,48)
        c=Cell(b,'SOM',24,24)
        c.part('J2',0,-6.985)
        for n,x in [(41,2.04),(47,3.65)]:
            exit_pin(c,'J2:'+str(n),x,-9.46,.18,.5,.22)
        c.via(V,-5.675,11.65,.55,.25)
        c.via(V,-5.975,11.65,.55,.25)
        result=findings(b,'offset-ground')
        self.assertEqual((result['hole_to_hole'],result['clearance']),(1,2))

    def test_module_clearance(self):
        b=Layout()
        module(Cell(b,'SOM',X,Y))
        sockets.clear_module(b)
        b.place('IO.SC',X,Y)
        self.assertEqual(sockets.obstructions(b),['IO.SC'])
        result=findings(b,'module-obstruction')
        self.assertEqual(result['items_not_allowed'],1)


    def test_mdi_breakout(self):
        b=Layout()
        c=Cell(b,'ETH')
        c.part('PHY',250,121,90)
        c.track('MDI_RP',['PHY:8',(252.28,121.5),(252.53,121.25),(263.27,121.25)],.15)
        exit_pin(c,'PHY:9',252.52,121,.23,.46,.2)
        c.track('MDI_TN',[(265.95,120),(266,120.05),(267.28,120.05)],.15)
        c.via(G,266,120.5,.46,.2)
        c.track('MDI_RP',[(270.6,121.2),(271.57,120.23),(272,120.23),(272.28,120.51)],.15)
        c.track('MDI_TN',[(269.03,120.05),(271.97,120.05),(272.78,119.24)],.15)
        result=findings(b,'mdi-ground')
        self.assertEqual((result['shorting_items'],result['clearance']),(2,9))


    def test_strap_bank(self):
        b=Layout()
        c=Cell(b,'ETH')
        for tag,y in zip(['MC','STR0','STR1','STR2','STR3','IDLE','STR4'],
                         [110.975,113.725,116.475,121.975,124.575,128.875,131.575]):
            c.part(tag,239.3,y,90 if y<120 else -90)
        c.part('ANA0',253.65,125.7,-90)
        c.part('LED',252.8,128)
        self.assertEqual(findings(b,'strap-bank')['courtyards_overlap'],5)


    def test_rx_shorts(self):
        b=Layout()
        c=Cell(b,'ETH')
        c.part('STR1',237.4,116.475,90)
        c.part('STR0',239.3,113.725,90)
        c.part('STR2',239.3,121.975,-90)
        c.part('STR3',241.2,124.575,-90)
        exit_pin(c,'STR1:2',238.53,115.65)
        for n,path in [('RX_D1',[(234.15,118.7),(238.3,114.55),(239.3,114.55)]),
                       ('CRS_DV',[(234.7,120.15),(235.7,121.15),(239.3,121.15)]),
                       ('RX_ER',[(227,120.85),(235.35,120.85),(238.25,123.75),(241.2,123.75)])]:
            c.track(n,path,.16)
        v=findings(b,'rx-shorts')
        self.assertEqual((v['shorting_items'],v['solder_mask_bridge']),(5,1))


    def test_mdio_ground(self):
        b=Layout()
        c=Cell(b,'ETH')
        c.part('BIAS',251,116.85,180)
        c.part('PHY',250,121,90)
        exit_pin(c,'BIAS:2',250.175,115.73)
        exit_pin(c,'PHY:15',250,118.22,.18,.48,.22)
        c.track('MDIO',[(250,118.22),(250,113.645)],.16,BOT)
        v=findings(b,'management-ground')
        self.assertEqual((v['shorting_items'],v['hole_clearance']),(1,1))

    def test_magnetic_clearance(self):
        from ethernet import void
        from layout import rect
        b=Layout(80,80)
        void(b,'Ethernet magnetics',rect(32,10,57,48),[MID])
        b.track('MDC',[(12,37),(62,37)],.16,MID)
        self.assertEqual(findings(b,'magnetics')['items_not_allowed'],1)


    def test_clock_return_gap(self):
        from signal_audit import ground
        from layout import rect,drc,k,G1
        b=Layout()
        c=Cell(b,'ETH')
        c.part('PHY',250,121,90)
        c.track('MDC',[(243.3,111.8),(249.5,118),'PHY:16'],.16)
        exit_pin(c,'PHY:15',250,118.22,.18,.48,.22)
        c.via(G,240,108)
        c.via(G,260,125)
        b.zone(G,G1,rect(235,105,266,130))
        path=b.output(OUT/'proof-clock-return')
        drc(path,refill=True,save=True,show=0)
        saved=k.LoadBoard(str(path))
        ref=ground(saved,G1)[0]
        self.assertTrue(ref.Contains(pt(249.5,118.22)))
        self.assertFalse(ref.Contains(pt(249.58,118.22)))


if __name__=='__main__':
    unittest.main()
