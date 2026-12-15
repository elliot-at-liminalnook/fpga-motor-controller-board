"""Check allowed passive/behavioral arithmetic and public bias conditions."""
import math
import unittest
from revc import device_model as d,transistor
from revc.held import Mismatch


class Device(unittest.TestCase):
    def test_scoped_parser(self):
        val=d.walk(d.parse('if(v(gate,source)>1, exp(x)-1, 1/0)'),dict(x=1.).get,
                   dict(gate=1.6,source=.3))
        self.assertAlmostEqual(val,math.e-1.)
        self.assertRaises(Mismatch,d.walk,d.parse('write(1)'),{}.get)
        self.assertRaises(Mismatch,d.walk,d.parse('v(gate,another)'),{}.get,dict(gate=2.))
        self.assertRaises(Mismatch,d.checked,b'.end\n')
        self.assertRaises(ValueError,d.walk,d.parse('x.value'),{}.get)

    @unittest.skipUnless(d.MODEL.is_file(),'EPC model unavailable')
    def test_temperature(self):
        cold=transistor.data(d.Model(25.))
        hot=transistor.data(d.Model(125.))
        self.assertTrue(.7<cold['on_mohm']<1.)
        self.assertGreater(hot['on_mohm'],cold['on_mohm'])
        self.assertLess(hot['threshold_V'],cold['threshold_V'])
        self.assertLess(cold['energy_uJ'],.001*50*cold['charge_nC'])
        self.assertTrue(80<cold['charge_nC']<110)
        self.assertEqual(cold['charge_nC'],hot['charge_nC'])

    @unittest.skipUnless(d.MODEL.is_file(),'EPC model unavailable')
    def test_corruption(self):
        data=d.MODEL.read_bytes()
        self.assertRaises(Mismatch,d.checked,data.replace(b'25',b'35',1))
        self.assertRaises(Mismatch,d.checked,data+b'.control\n')
        self.assertEqual(d.checked(data),d.checked(data.replace(b'\n',b'\r\n')))
        self.assertRaises(Mismatch,d.Model,-100.)
        for xy in (True,False):
            model=d.Model().deck(xy)
            self.assertEqual(model.count(' Q='),3)
            self.assertEqual(model.count(' I='),3)
            self.assertNotIn('.include',model)
            self.assertNotIn('.control',model)
