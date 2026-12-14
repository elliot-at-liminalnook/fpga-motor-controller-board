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

    def test_first_input_resistors(self):
        from layout import H
        # Three local signal clashes and one pair of overlapping
        # footprints in the first populated 16-channel filter trial.
        b=Layout()
        a=Cell(b,'SENSA')
        d=Cell(b,'SENSB',480,H,180)
        c=Cell(b,'SENS')
        can=Cell(b,'CAN')
        can.part('PULL',269.75,149.9)
        d.part('RT1',212.29,92.32)
        d.part('DRV6',212.29,100.31)
        d.part('DRV5',212.29,98.31)
        c.track('VB_BUF',[(269.04,138.99),(269.04,143.305),d.coord(*d.pin('DRV5'))],.19)
        a.part('DRV6',212.29,100.31)
        a.part('DRV5',212.29,98.31)
        a.track('BR_ZERO',[(212.98,105.72),(212.98,99.825),'DRV5'],.20)
        a.part('LIM3',252.66,94.7,180)
        a.part('LOAD1',255.4,96.7)
        a.track('A_LOAD_IN',[(252.9,88.55),(252.9,95.025),'LOAD1'],.22)
        errs=findings(b,'first-input-stops')
        self.assertEqual(errs['courtyards_overlap'],1)
        self.assertEqual((errs['shorting_items'],errs['clearance']),(5,1))

    def test_load_path_vs_differential(self):
        b=Layout()
        c=Cell(b,'SENSA')
        c.part('TD',249.45,92.4,180)
        c.part('LOAD1',255.4,96.7)
        c.track('A_LOAD_IN',[(251.45,90.80),(251.45,95.00),(253.15,96.7),'LOAD1'],.22)
        self.assertEqual(findings(b,'load-vs-data')['shorting_items'],1)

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


    def test_measure_tuning_at_endpoints(self):
        # The RMQ24 footprint correction changed one set of pad centers
        # by 0.0625 mm. A table of old lengths left TX_D0 and RX_D0 short.
        from place_ports import ethernet
        from ethernet import rmii
        from layout import xy
        import math
        for delta in (0.,.0625):
            board=Layout()
            module(Cell(board,'SOM',X,Y))
            c=Cell(board,'ETH')
            ethernet(c)
            pad=board.pad('ETH.PHY',23)
            x,y=xy(pad.GetPosition())
            pad.SetPosition(pt(x+delta,y))
            rmii(c)
            for nets in (('TX_D0','TX_D1','TX_EN'),('CLK50','RX_D0','RX_D1','RX_ER','CRS_DV')):
                lengths=[]
                for k in nets:
                    total=sum(t.GetLength() for t in board.pcb.GetTracks()
                              if t.GetNetname() in (k,k+'_SRC'))/1.e6
                    if k.startswith('TX'):
                        total+=math.dist(c.pin(k,1),c.pin(k,2))
                    lengths.append(total)
                self.assertLess(max(lengths)-min(lengths),.01,lengths)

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


    def test_encoder_return(self):
        b=Layout()
        c=Cell(b,'SENSA')
        c.part('RX',242.9,96.3)
        c.part('LPB',236.3,97.3,180)
        c.part('TA',236,92.4)
        c.part('CRX',245.05,92.2,180)
        c.track('A_RX_AP',[(235.1975,94.05),(238.375,94.05),(239,94.675),'RX:2'],.16)
        c.track('A_RX_AN',['TA:2',(237.4625,92.86),(238.6275,94.025),'RX'],.16)
        c.track('A_RX_BP',[(238.145,98),(235.45,98),(234.5375,98.9125)],.16)
        for n,x,y in [('A_RX_ZP',245.25,90.47),('A_RX_ZN',246.55,90.32)]:
            c.track(n,[(x,y),(x-1.9,y+1.9)],.16,BOT)
            c.via(n,x,y,.5,.22)
        c.part('ESZ',245.9,87.75,90)
        for j in range(2):
            c.track('A_RX_Z'+'PN'[j],['ESZ:'+str(j+1),(245.25+1.3*j,[90.47,90.32][j])],.16)
        exit_pin(c,'CRX',245.825,91.1)
        exit_pin(c,'CRX:2',244.275,91.1)
        v=findings(b,'encoder-return')
        self.assertEqual((v['diff_pair_gap_out_of_range'],v['shorting_items'],v['clearance']),(1,2,7))


    def test_load_input(self):
        b=Layout()
        a=Cell(b,'SENSA')
        a.part('TVS',254.2,87.6)
        a.part('ESD',264,87.75,90)
        exit_pin(a,'ESD',263.35,89.93,.16,.5,.22)
        exit_pin(a,'TVS:3',252.9,89.69,.24)
        a.track('A_LOAD_IN',[(255.61,85.65),(252.9,88.36),(252.9,89.69)],.22,BOT)
        a.track('A_RX_DP',[(263.35,89.93),(251.9825,89.93)],.16,BOT)
        v=findings(b,'load-input')
        self.assertEqual((v['shorting_items'],v['clearance']),(1,1))


    def test_clock_crossings(self):
        b=Layout()
        a=Cell(b,'SENSA')
        c=Cell(b,'SENS')
        c.part('IDLEB',237.4,107.4)
        c.track('B_SSI',[(235,107.8),(236.05,106.75),(237.67,106.75),
                         (238.225,107.305),'IDLEB:2'],.19)
        exit_pin(c,'IDLEB',235.43,107.4)
        for tag,x in [('ESJ',260.2),('ESD',264.)]:
            a.part(tag,x,87.75,90)
        for key,x in [('ESJ:1',259.55),('ESJ:2',260.85),('ESD:1',263.35)]:
            exit_pin(a,key,x,89.93,.16,.5,.22)
        a.track('A_RX_DP',[(263.35,89.93),(251.9825,89.93)],.21,MID)
        v=findings(b,'clock-pair')
        self.assertEqual((v['shorting_items'],v['clearance']),(4,1))

    def test_sense_cable(self):
        b=Layout()
        c=Cell(b,'SENSA')
        s=Cell(b,'SENS')
        c.part('CS',227.5,94.05)
        exit_pin(c,'CS:2',228.325,95.08,.2,.50,.22)
        c.track('A_MOTOR_TEMP',[(254.54,95.46),(222.3,95.46)],.21,MID)
        c.part('LOAD_C',255.4,100.7)
        c.track('A_J_CKN',[(237.765,101.4),(254.49,101.4),(260.85,95.04)],.16,BOT)
        exit_pin(c,'LOAD_C',254.625,101.8,.21,.50,.22)
        s.part('TX',228.8,106.75,-90)
        exit_pin(s,'TX:8',225.18,103.85)
        s.track('A_LOAD_DIV',[(219,109.6),(225.1,103.5),(252.925,103.5),(254.625,101.8)],.21,MID)
        d=Cell(b,'SENSB',480,242,180)
        d.part('LOAD_C',255.4,100.7)
        exit_pin(d,'LOAD_C:2',257.25,100.7)
        s.track('B_LOAD_DIV',[(216.48,141.3),d.coord(*d.pin('LOAD_C'))],.21)
        v=findings(b,'sense-cable')
        self.assertEqual((v['shorting_items'],v['clearance'],v['tracks_crossing']),(4,3,1))

    def test_buffer_lanes(self):
        b=Layout()
        s=Cell(b,'SENS')
        s.track('A_LOAD_BUF',[(214.68,107.4),(211.09,103.81)],.21,BOT)
        s.track('VB_BUF',[(212.98,105.55),(212.98,112.4),(215.2,114.62),(215.2,135.60)],.19,BOT)
        s.via('VB_BUF',212.98,105.55,.5,.22)
        s.via('VB_BUF',215.2,135.6,.5,.22)
        s.track('IB_BUF',[(214.03,134.43),(216.35,136.75)],.19,BOT)
        s.track('B_LOAD_DIV',[(216.48,114.55),(216.48,140.03)],.21,BOT)
        s.via('IB_BUF',216.35,136.75,.5,.22)
        s.track('CLK50',[(212.26,127.65),(219.237227,134.627227),
                (233.522773,134.627227),(236.75,131.4)],.16)
        s.track('B_LOAD_BUF',[(217.7,134.45),(265.23,134.45)],.19)
        s.via(V,238.55,95.975,.5,.22)
        s.track('A_MOTOR_TEMP',[(254.25,95.75),(227.8,95.75)],.21,MID)
        # Unanchored crossing nets get merged during the partial export.
        with self.assertRaisesRegex(ValueError,'net rewrite'):
            b.output(OUT/'proof-buffer-lanes')

    def test_ee_buffer(self):
        b=Layout()
        c=Cell(b,'SENS')
        c.part('CEE',213.1,136.75,180)
        exit_pin(c,'CEE',214.91,136.75)
        c.track('VB_BUF',[(215.2,114.62),(215.2,137.35)],.19,BOT)
        c.via('VB_BUF',215.2,137.35,.5,.22)
        with self.assertRaisesRegex(ValueError,'net rewrite'):
            b.output(OUT/'proof-buffer-ee')

    def test_supply_feedback_gap(self):
        b=Layout()
        c=Cell(b,'SENS')
        c.via(G,215.75,114.55,.5,.22)
        c.track('VB_BUF',[(212.98,112.4),(215.64,115.06)],.19,BOT)
        v=findings(b,'supply-feedback')
        self.assertEqual((v['clearance'],v['hole_clearance']),(1,1))

    def test_jtag_escapes(self):
        b=Layout()
        c=Cell(b,'JTAG')
        c.part('J',197.25,81.6)
        c.part('ES',197.8,87.4)
        c.part('CLK',191.5,96.1)
        c.part('MODE',191.5,98.3)
        exit_pin(c,'ES:6',198.0,86.45,.2,.50,.22)
        c.track('JT_TDI',['J:5',(199.125,84.77),(197.43,86.465),(197.43,88.09)],.17)
        exit_pin(c,'CLK:2',192.325,97.2,.25,.5,.22)
        c.track('.TMS',[(195.6,94.3),(192.325,97.575),'MODE:2'],.19)
        v=findings(b,'jtag-escapes')
        self.assertEqual((v['clearance'],v['shorting_items']),(3,1))

    def test_clock_fanout(self):
        b=Layout()
        c=Cell(b,'SOM',X,Y)
        c.part('B5B',6.5,-13.3,180)
        c.track(G,['B5B:2',(4.35,-13.3)],.55)
        c.via(G,4.35,-13.3)
        q=Cell(b,'CLK')
        q.part('CLK',202.8,99.75,180)
        q.track('SAMPLE_CLK',['CLK:15',(202.8,99.425),(202.8,103.375)],.19)
        q.via('SAMPLE_CLK',202.8,103.375,.50,.22)
        q.track('SAMPLE_CLK',[(193.52,110.62),(198.42,105.72),
                  (199.62,105.72),(201.965,103.375),(202.8,103.375)],.16,BOT)
        v=findings(b,'clock-fanout')
        self.assertEqual((v['shorting_items'],v['hole_clearance']),(1,1))

    def test_header_envelope(self):
        b=Layout()
        c=Cell(b,'CAN')
        c.part('JA',287.3,139)
        c.part('C2',282.05,142.55,180)
        self.assertEqual(findings(b,'header-overlap')['courtyards_overlap'],1)


    def test_filter_stitch(self):
        b=Layout()
        c=Cell(b,'SENSA')
        c.part('DRV5',212.29,98.31)
        c.via(G,213.3,97.6,.5,.22)
        with self.assertRaisesRegex(ValueError,'net rewrite'):
            b.output(OUT/'proof-filter-return')

    def test_filter_crossings(self):
        b=Layout()
        c=Cell(b,'SENSA')
        c.part('DRV5',212.29,98.31)
        c.part('LIM6',217.89,101.12)
        c.via('BU_MCLK',212.55,97.65,.5,.22)
        c.track('BU_MCLK',[(212.55,97.65),(210.35,97.65)],.16)
        c.track('A_ENC_D',[(217.25,102.95),(219.55,100.65)],.16)
        c.via(G,217.,86.81,.48,.21)
        c.track('AW_TEMP',[(220.95,83.45),(215.45,88.95)],.16,BOT)
        v=findings(b,'filter-crossings')
        self.assertEqual((v['clearance'],v['hole_clearance']),(4,3))
        from layout import track_assignments,k
        from design import BASE
        groups=[]
        last=track_assignments(b.pcb)
        c.via('MON_CLK',221.15,94.05,.5,.22)
        c.track('.ADC7',[(224.67,91),(220.6,95.07)],.18,BOT)
        groups.append(set(track_assignments(b.pcb))-set(last))
        last=track_assignments(b.pcb)
        c.track('MON_CLK',[(211.65,95.05),(210.15,96.55),(210.15,105)],.16,BOT)
        c.track('MON_DATA',[(211.55,94.65),(209.35,96.85)],.16,BOT)
        c.via('A_LOAD_BUF',210.3,96.31,.5,.22)
        c.track('A_LOAD_BUF',[(210.30,103.02),(210.30,96.31)],.21,BOT)
        groups.append(set(track_assignments(b.pcb))-set(last))
        last=track_assignments(b.pcb)
        d=Cell(b,'SENSB',480,242,180)
        d.track('B_LOAD_IN',[(252.18,90.07),(252.18,92.91),(251.45,93.64),(251.45,95.00),
                             (253.15,96.7)],.22)
        for tag,x,y in [('A',252.35,92.35),('D',252.15,95.85),('Z',253.35,96.25)]:
            d.via('B_ENC_'+tag,x,y,.5,.22)
        # With no pad to choose the correct name, the surviving net
        # varies with KiCad's UUID order. Detect every shorted group.
        before=track_assignments(b.pcb)
        groups.append(set(before)-set(last))
        folder=OUT/'proof-filter-spurs'
        with self.assertRaisesRegex(ValueError,'net rewrite'):
            b.output(folder)
        after=track_assignments(k.LoadBoard(str(folder/(BASE+'.kicad_pcb'))))
        self.assertEqual(set(before),set(after))
        for targets in groups:
            self.assertGreater(len({before[i] for i in targets}),1)
            self.assertTrue(any(before[i]!=after[i] for i in targets))
            self.assertLess(len({after[i] for i in targets}),len({before[i] for i in targets}))


    def test_load_clearance(self):
        b=Layout()
        c=Cell(b,'SENSB',480,242,180)
        c.part('LIM3',252.86,94.7,180)
        exit_pin(c,'LIM3:2',252.35,93.83,.2,.5,.22)
        c.part('LOAD1',255.4,96.7)
        c.track('B_LOAD_IN',[(252.9,92.79),(251.53,94.16),(251.53,94.64),(252.54,95.65),
                             (253.70,95.65),(254.575,96.525),'LOAD1'],.22)
        c.via('B_ENC_D',252.15,95.85,.5,.22)
        c.track('B_ENC_D',[(252.15,95.85),(251.05,95.85)],.16)
        v=findings(b,'load-clearance')
        self.assertEqual((v['shorting_items'],v['clearance'],v['hole_clearance']),(1,4,3))
        a=Cell(b,'SENSA')
        a.part('CA',220.55,100.6,-90)
        exit_pin(a,'CA:2',219.585,101.375,.3,.5,.22)
        a.track('A_ENC_D',[(217.55,102.95),(219.85,100.65)],.16)
        with self.assertRaisesRegex(ValueError,'net rewrite on 1 tracks'):
            b.output(OUT/'proof-filter-ground')


    def test_reference_filter_space(self):
        b=Layout()
        c=Cell(b,'SENSA')
        c.part('LP6',215.39,100.31)
        c.part('LIM6',217.6,101.12)
        self.assertEqual(findings(b,'filter-space')['courtyards_overlap'],1)


    def test_select_vs_filter_return(self):
        b=Layout()
        c=Cell(b,'SENSA')
        c.part('CA',220.55,100.6,-90)
        exit_pin(c,'CA:2',219.74,101.375,.3,.5,.22)
        c.track('A_ADC_N',[(218.95,102.75),(222.55,99.15)],.16,BOT)
        v=findings(b,'filter-select')
        self.assertEqual((v['clearance'],v['hole_clearance']),(1,1))


if __name__=='__main__':
    unittest.main()
