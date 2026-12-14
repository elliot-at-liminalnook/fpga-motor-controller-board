"""Challenge the complete module check using bad copies of the live board."""
import copy
import json
import unittest
from inventory import OUT,ELEC,rows
import module_audit as mod


class CheckModule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.observed=json.loads((OUT/'live'/'board.json').read_text())
        cls.expected=mod.read_sources()
        cls.export=rows(ELEC/'module-pins.csv')
        cls.cst=(ELEC/'module-locations.cst').read_text()

    def setUp(self):
        self.pins=copy.deepcopy(self.export)
        self.ports=mod.constraint(self.cst)
        self.board={k:copy.deepcopy(v) for k,v in self.observed.items()
                    if v['maker']=='Hirose' or v['board_only']}

    def pad(self,n):
        return next(p for p in self.board['J2501']['pads'] if p['pin']==str(n))

    def problems(self):
        return mod.check(self.board,self.ports,self.pins,self.expected)[1]

    def detect(self,phrase):
        self.assertTrue(any(phrase in e for e in self.problems()))

    def test_read(self):
        self.assertEqual(self.problems(),[])
        self.assertEqual(self.expected[2],(19.05,13.97,1.7))

    def test_direction(self):
        self.pad(6)['kind']='input'
        self.detect('direction mismatch')

    def test_power_domain(self):
        self.pad(50)['net']='3V3'
        self.detect('expected MOD_3V3')

    def test_mirror(self):
        self.pad(1)['x']+=11.6
        self.detect('position differs')

    def test_wrong_pitch(self):
        self.board['J2501']['y']-=.03
        self.detect('incorrect socket spacing')

    def test_missing_hole(self):
        del self.board['H4']
        self.detect('1.70 mm hole')

    def test_startup_pin(self):
        self.pad(13)['net']='3V3'
        self.detect('expected NC')

    def test_swapped_transistor_signals(self):
        # The same mistake in the constraint and exported pin list still
        # disagrees with the independently traced path to copper.
        self.ports['L2'],self.ports['L1']=self.ports['L1'],self.ports['L2']
        for rec in self.pins:
            if rec['Ball'] in ('L1','L2'):
                rec['Port']=self.ports[rec['Ball']]
                rec['Net']=rec['Port']+'_SRC'
        self.detect('PCB AU_PWM')

    def test_bad_bank(self):
        self.pad(6)['signal']='L2_B7'
        self.detect('wrong ball or bank')

    def test_duplicate_ball(self):
        with self.assertRaisesRegex(ValueError,'distinct'):
            mod.constraint(self.cst.replace(' L2;', ' L1;'))

    def test_swapped_clock(self):
        self.ports['E2'],self.ports['C11']=self.ports['C11'],self.ports['E2']
        self.assertNotEqual(self.ports['E2'],'CLK_SOM')
        with self.assertRaisesRegex(ValueError,'Unrecognized FPGA role'):
            self.problems()
