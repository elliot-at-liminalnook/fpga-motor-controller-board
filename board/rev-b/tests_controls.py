"""Keep independent reproductions of rejected control layouts."""
import unittest
from design import OUT,G,V,F,A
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

    def test_measurement_cut_both_supplies(self):
        # A minimum-width reference trace passed every spacing rule but
        # severed the 15 V driver feed and the independent 12 V monitor.
        from layout import drc
        for layer,expected in [(MID,2),(BOT,0)]:
            b=Layout(92,40)
            def land(name,x,y):
                f=b.land('X'+str(x)+'_'+str(y),name,'TestPoint:TestPoint_Pad_D1.0mm',x,y,0)
                f.SetBoardOnly(True)
                f.FindPadByNumber('1').SetNet(b.net(name))
                b.via(name,x,y)
            for name,x in [(A,57),('SAFE12',64)]:
                b.zone(name,MID,rect(x-1.4,6,x+1.4,34),5,.22)
                for y in (8,32):
                    land(name,x,y)
            for x in (53,72):
                land('BR_ZERO',x,20)
            b.track('BR_ZERO',[(53,20),(72,20)],.17,layer)
            r=drc(b.output(OUT/('proof-zero-'+layer)),refill=True,save=True,show=0)
            self.assertFalse(r['violations'])
            self.assertEqual(len(r['unconnected_items']),expected)

    def test_battery_sense(self):
        c=Cell(Layout(),'LIMIT',50,96)
        c.part('IF',7.1,23.7,180)
        exit_pin(c,'IF:2',6.325,24.76,.26,.5,.22)
        c.l.track('BR_V',[(54.32,120.02),(59.72,120.02)],.21)
        c.l.via(G,166.525,118.99,.5,.22)
        c.l.track('BR_V',[(110.87,118.49),(205.56,118.49)],.21,MID)
        c.l.place('IN.TV',54.32,120.02)
        v=findings(c.l,'battery-sense')
        self.assertEqual((v['solder_mask_bridge'],v['tracks_crossing'],v['clearance']),(2,1,1))

    def test_reloaded_rules(self):
        from layout import k,drc
        import project,json
        b=Layout(55,45)
        b.zone(G,TOP,rect(6,6,44,40))
        for x in (12,38):
            b.via(G,x,25)
        fp=b.land('X1','test','TestPoint:TestPoint_Pad_D1.0mm',24,20,0)
        fp.FindPadByNumber('1').SetNet(b.net(G))
        base=b.output(OUT/'proof-initial')
        drc(base,refill=True,save=True,show=0)
        copy=OUT/'proof-reload'
        copy.mkdir(exist_ok=True)
        target=copy/base.name
        import shutil,lands
        lands.write(b.c,copy)
        parent=OUT/'proof-bare'
        parent.mkdir(exist_ok=True)
        shutil.copyfile(base,parent/base.name)
        fresh=k.LoadBoard(str(parent/base.name))
        b.pcb=fresh
        if not fresh.FindNet('BR_I'):
            fresh.Add(k.NETINFO_ITEM(fresh,'BR_I'))
        b.track('BR_I',[(14,15),(29,15)],.16)
        project.save(copy)
        k.SaveBoard(str(target),fresh)
        r=drc(target,show=0)
        seen={v['type'] for v in r['violations']}
        self.assertIn('clearance',seen)
        self.assertIn('track_width',seen)
        project.save(copy)
        r=drc(target,refill=True,save=True,show=0)
        self.assertEqual({v['type'] for v in r['violations']},{'via_dangling','track_dangling'})


if __name__=='__main__':
    unittest.main()

