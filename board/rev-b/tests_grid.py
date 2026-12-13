"""Check the shared fixed-copper map against the reference implementation."""
import unittest
from layout import Layout,Cell,TOP,BOT,MID,rect
from design import V,G,A,P
from paths import engine
from route_grid import Mask
import numpy as np


class MapCheck(unittest.TestCase):
    def test_equivalence(self):
        b=Layout(80,62)
        c=Cell(b,'PROOF')
        c.part('RST',24,23)
        c.part('WD'+'B',17,28)
        c.part('PU',27,27)
        b.track(P,[(14.75,17.2),(20.11,17.2),(24,21.09)],.52,BOT)
        b.track('POR_OK',[(22.7,22.05),(22.7,21.1),(20.1,18.5)],.17)
        b.via('POR_OK',20.1,18.5,.5,.22)
        b.via(G,20.2,19.25,.55,.25)
        b.via(V,35,27.2,.55,.25)
        b.zone(A,MID,rect(24,8,72,12))
        b.holes([(41,25)])
        box=(6.05,8.05,71.05,44.05)
        layers=(TOP,BOT,MID)
        neg=engine(b.pcb,'grid-test',layers=layers,blocks=[(45,15,50,40)],pitch=.1,
                   window=box,track=.16,slack=.018,via=.5,drill=.22)
        mask=Mask()
        for name in ['POR_OK','B_LIVE','B_WD_OK','SCAN_LOAD','B_TIME_R']:
            for w in (.16,.15):
                neg.net_width[name]=w
                t,v=mask(neg,name)
                raw,holes=neg._maps_numpy(name)
                self.assertEqual((np.count_nonzero(raw!=t),np.count_nonzero(holes!=v)),(0,0))
        self.assertEqual((neg.nx,neg.ny),(651,361))
        i,j=neg.g.cell(20.15,18.55)
        self.assertTrue(mask(neg,'POR_OK')[0][0,j,i])
        self.assertFalse(mask(neg,'B_LIVE')[0][0,j,i])
        self.assertFalse(mask(neg,'B_LIVE')[1][j,i])

    def test_lower_right_entry(self):
        # First control search put four launch points inside the cable mask.
        from centre import boundaries
        b=Layout()
        entry={(net,x,y) for net,pts in boundaries(b,False).items() for x,y,layer in pts
               if x>275 and y>=135}
        self.assertEqual(entry,{('ALLOW_A',284.75,167.05),('BLOCK_B',282.95,167.05),
                                ('BU_PWMH',280.65,167.05),('BU_SD',277.55,167.05)})
        self.assertFalse(any(x>275 and y>=135 for pts in boundaries(b).values() for x,y,l in pts))

    def test_middle_lane(self):
        # Both common enables used up the last horizontal row at the BW entry.
        from centre import boundaries
        b=Layout()
        self.assertEqual(boundaries(b,False)['BW_PWMH'],[(128.65,167.05,TOP)])
        self.assertEqual(boundaries(b)['BW_PWMH'],[(128.65,164.85,TOP)])

    def test_contact_view(self):
        # The first net can see only its own terminals. A later same-net
        # via still has to clear all real masks *and* existing holes.
        from centre import View
        b=Layout(66,48)
        b.place('PROOF.PU',24,22)
        pad=b.pad('PROOF.PU',1)
        name=pad.GetNetname()
        from layout import xy
        p=xy(pad.GetPosition())
        b.via(name,35.26,21.94,.50,.22)
        mask=Mask()
        neg=engine(b.pcb,'contact-view',layers=(TOP,BOT),via=.50,drill=.22,
                   window=(5.05,8.05,54.05,33.05),mapmaker=mask)
        neg.shapes=[s for s in neg.shapes if s[1] or s[3]=='hole']
        neg.board=View(b,{},{'OTHER'})
        holes=neg.fixed_maps(name)[1]
        def landing(x,y):
            i,j=neg.g.cell(x,y)
            return bool(holes[j,i])
        self.assertTrue(landing(33.55,21.95))
        with self.subTest("via-on-via"):
            self.assertFalse(landing(35.25,21.95))
        # Put the candidate drill just clear of the pad, but too close
        # to its solder mask opening.
        self.assertFalse(landing(p[0]-.585,p[1]))

    def test_inner_neck(self):
        # Trial 3 had eight warnings between plane cutouts. Reduce the
        # failure to a deliberate 0.10 mm fill and one pair of drills.
        from layout import drc,P2
        from design import OUT
        def poke(fill):
            b=Layout(90,60)
            b.via(G,5,6,.5,.22)
            b.via(G,6.005,6,.5,.22)
            for i in [1,2]:
                x,y=20*i,3
                b.via(V,x,y,.50,.22)
                f=b.land('X'+str(i),V,'TestPoint:TestPoint_Pad_D1.0mm',x+2,y,0)
                f.FindPadByNumber('1').SetNet(b.net(V))
                b.track(V,[(x+2,y),(x,y)],.21)
            b.zone(V,P2,rect(0,0,90,60),minimum=fill)
            r=drc(b.output(OUT/'proof-inner-neck'),refill=True,save=True,show=0)
            return [v['description'] for v in r['violations'] if v['type']=='connection_width']
        bad=poke(.10)
        self.assertEqual(len(bad),1)
        self.assertIn('0.1040 mm',bad[0])
        from copper import PLANE_WEB
        self.assertEqual(poke(PLANE_WEB),[])

    def test_permission_clearance(self):
        # The first reserved data line trapped both shutdown signals
        # between y = 165.45 and the bottom boundary of the search area.
        from backbone import CORNER
        def fits(path):
            return all(path[0][1]<=CORNER[n][1][-1][1]-1.8 for n in ('ALLOW_A','BLOCK_B'))
        self.assertFalse(fits([(233.15,165.45),(274.55,165.45)]))
        from backbone import BU_LANE
        self.assertTrue(fits(BU_LANE))

    def test_tab_and_branch(self):
        from design import OUT
        from layout import drc
        b=Layout()
        b.place('SENSB.ROTOR',235.5,160.5,180)
        b.track('BU_SD',[(231.15,163.45),(272.55,163.45)],.16)
        b.track('A_DRV_OK',[(196.25,74.95),(194.85,76.35)],.16)
        b.track('A_DRV_OK',[(195.95,76.35),(195.45,75.85),(195.45,75.75)],.16)
        v=drc(b.output(OUT/'proof-tab-branch'),show=0)['violations']
        self.assertEqual(len([i for i in v if i['type']=='clearance' and '0.0700' in i['description']]),1)
        self.assertEqual(len([i for i in v if i['type']=='track_dangling' and
                              '0.1000' in i['items'][0]['description']]),1)

    def test_signal_spacing(self):
        from sockets import north
        from layout import xy,k
        b=Layout()
        from place_control import X,Y,module
        c=Cell(b,'SOM',X,Y)
        module(c)
        north(c)
        via={v.GetNetname():xy(v.GetPosition()) for v in b.pcb.GetTracks() if isinstance(v,k.PCB_VIA)}
        # AV_SD passes on the back between the AU_SD and AV_PWML_SRC
        # holes. Their original 1.10 mm pitch left a 0.20 mm waist.
        self.assertGreaterEqual(round(via['AV_PWML_SRC'][0]-via['AU_SD'][0]-.9,4),.35)

    def test_right_overlap(self):
        from tests_routing import findings
        b=Layout()
        b.track('BU_SD',[(231.55,163.85),(272.95,163.85)],.16)
        b.track('BU_PWMH',[(266.55,163.85),(268.85,163.85)],.16)
        with self.assertRaisesRegex(ValueError,'PCB net rewrite on 1 tracks'):
            findings(b,'same-row')


    def test_replay_partition(self):
        # The original 402 pairs predate the branch reference and
        # the six independent thermal filters. Route each exactly once.
        import json
        from paths import CACHE
        from centre import FROZEN
        manual={'BR_ZERO','BR_I','BR_V'}
        adc={f'SENS{axis}_ADC{j}' for axis in 'AB' for j in range(3)}
        routed={p[0] for p in json.loads((CACHE/'centre.json').read_text())}
        self.assertEqual(FROZEN,manual)
        self.assertFalse(manual & routed)
        self.assertTrue(adc <= routed)
        self.assertEqual(len(manual | routed),208)


if __name__=='__main__':
    unittest.main()
