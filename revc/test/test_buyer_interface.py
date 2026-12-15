from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from revc import buyer_interface as mod
from revc.held import Mismatch


class BuyerInputs(unittest.TestCase):
    def test_slots(self):
        # 2 slots of 1.5 us per half-period of 33 1/3 us.
        self.assertAlmostEqual(mod.limit('x1')['fraction'], .91)
        self.assertAlmostEqual(mod.limit('n1')['fraction'], .88)
        self.assertAlmostEqual(mod.limit('c1')['fraction'], .82)
        self.assertAlmostEqual(mod.limit('x1', 60000)['fraction'], .64)
        self.assertEqual(mod.limit('x1', 30002)['interrupt_Hz'], 15001)
        self.assertEqual(mod.limit('x1', 30000)['interrupt_Hz'], 30000)

    def test_conversion(self):
        # 1 A drops 0.5 mV on the x1 resistor and gives 10 mV at the converter.
        self.assertAlmostEqual(mod.limit('x1')['mA_per_code'], 1000 / (.010 * 4096/3.3))
        self.assertAlmostEqual(mod.limit('c1')['mA_per_code'], 1000 / (.040 * 4096/3.3))
        self.assertAlmostEqual(mod.limit('x1', gain=40)['max_A'], 66.5)
        self.assertAlmostEqual(mod.limit('c1', gain=40)['max_A'], 16.625)
        for hz, g in [(15001, 20), (14998, 20), (60002, 20), (30000, 15)]:
            with self.assertRaises(Mismatch):
                mod.limit('x1', hz, g)

    def test_properties_and_legacy(self):
        example = ('(kicad_pcb (footprint "x" (property "Reference" "U2") '
                   '(property "Value" "test (part)") (pad "1" smd rect (net 3 "on") '
                   '(pinfunction "drv"))) (footprint "y" (fp_text reference "C5") '
                   '(fp_text value "cap") (pad "3" smd rect (net 3 "on"))))')
        v, nets = mod.copper(example)
        self.assertEqual(v['U2'][0], 'test (part)')
        self.assertEqual(nets['on'], [('U2', '1', 'drv'), ('C5', '3', '')])
        with self.assertRaises(Mismatch):
            mod.copper(example[:-1])

    def test_missing_snapshot(self):
        with TemporaryDirectory() as root:
            with self.assertRaises(FileNotFoundError):
                mod.inputs(Path(root))


@unittest.skipUnless((mod.LOC / 'moteus-tree.json').exists(), 'Original snapshot required')
class BuyerFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = mod.inputs()

    def setUp(self):
        self.values, self.nets = mod.copper(self.files[mod.BOARDS['x1']])

    def test_direct_shutdown_contact(self):
        self.nets['/Gate Driver/MOTOR_HIZ'].append(('J6', '1', ''))
        with self.assertRaisesRegex(Mismatch, 'MOTOR_HIZ'):
            mod.wiring('x1', self.values, self.nets)

    def test_swapped_control(self):
        a, b = ['/Gate Driver/MOTOR' + str(k) for k in (1, 2)]
        self.nets[a], self.nets[b] = self.nets[b], self.nets[a]
        with self.assertRaisesRegex(Mismatch, 'MOTOR1'):
            mod.wiring('x1', self.values, self.nets)

    def test_shunt_value(self):
        self.values['R14'] = ('2mOhm', 'CSSH0805FT2L00')
        with self.assertRaisesRegex(Mismatch, 'Shunt A'):
            mod.wiring('x1', self.values, self.nets)

    def test_swapped_feedback(self):
        a, b = '/Current Sense/CUR1', '/Current Sense/CUR3'
        self.nets[a], self.nets[b] = self.nets[b], self.nets[a]
        with self.assertRaisesRegex(Mismatch, 'CUR3'):
            mod.wiring('x1', self.values, self.nets)

    def test_wrong_sample_interval(self):
        changed = self.files.copy()
        k = 'fw/drv8323.h'
        changed[k] = changed[k].replace('1.50e-6f', '0.60e-6f')
        with self.assertRaisesRegex(Mismatch, 'timing'):
            mod.firmware(changed)
