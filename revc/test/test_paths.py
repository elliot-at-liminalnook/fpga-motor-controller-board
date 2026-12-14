"""Only in-memory mutations. Never edit either held design."""
import copy
from pathlib import Path
import tempfile
import unittest

from revc.held import (ARCHIVE, LOCATIONS, Mismatch, PCB, canonical, checkpoint,
                       locations, read)
from revc.paths import (MAP, EVIDENCE, SCAN_NAMES, binding, compare_contacts,
                        check_path, report)


class Paths(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = read()

    def setUp(self):
        a = self.reference
        self.article = copy.copy(a)
        self.article.loc, self.article.mpn, self.article.nets = a.loc.copy(), a.mpn.copy(), a.nets.copy()
        self.article.scan = copy.deepcopy(a.scan)
        self.article.contacts = copy.deepcopy(a.contacts)

    def test_immutable_reference(self):
        self.assertEqual(self.article.revision['board_sha256'], PCB)
        self.assertEqual(self.article.revision['contacts'],4053)
        self.assertEqual(self.article.revision['named_pads'],4054)
        self.assertEqual(self.article.revision['parts_and_lands'],1157)
        self.assertEqual((EVIDENCE/'article.json').read_text(), canonical(report()))

    def test_different_zip(self):
        with tempfile.TemporaryDirectory() as d:
            wrong = Path(d)/ARCHIVE.name
            wrong.write_bytes(b'not the archive')
            with self.assertRaisesRegex(Mismatch, 'Wrong checkpoint'):
                checkpoint(wrong)

    def test_no_alias(self):
        sample = LOCATIONS.read_bytes().replace(b'"AU_PWMH" L2;',b'"AU_PWMH" L1;')
        with self.assertRaisesRegex(Mismatch, 'population'):
            locations(sample)

    def test_port_inventory(self):
        matched = compare_contacts(self.article, binding())
        self.assertEqual(len(matched),64)
        self.assertEqual(len(set(SCAN_NAMES)),40)
        self.assertEqual(len(check_path(self.article)),1192)

    def test_cross_ball_even_with_same_direction(self):
        p = self.article.loc
        p['AU_PWMH'], p['BU_PWMH'] = p['BU_PWMH'],p['AU_PWMH']
        with self.assertRaisesRegex(Mismatch, 'FPGA pin'):
            compare_contacts(self.article, binding())

    def test_reverse_phases_in_implementation(self):
        text = MAP.read_text().replace('o BU_PWMH','o BT_PWMH').replace('o BW_PWMH','o BU_PWMH')
        plan = binding(text.replace('BT_PWMH','BW_PWMH'))
        with self.assertRaisesRegex(Mismatch, 'FPGA pin'):
            compare_contacts(self.article, plan)

    def test_wrong_direction(self):
        plan = binding(MAP.read_text().replace('i BW_SD','o BW_SD'))
        with self.assertRaisesRegex(Mismatch, 'Port direction'):
            compare_contacts(self.article,plan)

    def test_independent_contact(self):
        self.article.contacts['J2501','6']['bank']='99'
        with self.assertRaisesRegex(Mismatch, 'Bank or function'):
            compare_contacts(self.article,binding())

    def test_reversed_and_disconnected_paths(self):
        # A swapped pair preserves the contact count and the set of nets.
        for left,right in [
                (('J101','1'),('J201','1')),   # motor phase
                (('R101','3'),('R101','4')),   # Kelvin contacts
                (('U505','2'),('U505','3')),   # current polarity
                (('U602','10'),('U602','11')), # gate inhibit
                (('U1909','1'),('U1909','2')), # encoder A polarity
                (('U2009','3'),('U2009','5')), # encoder direction
                (('U2101','2'),('U2101','3')), # encoder clock differential pair
                (('U2201','5'),('U2201','7')), # sample-clock fanout
                (('U1801','9'),('U1801','10')),
                (('U2803','11'),('U2803','12'))]:
            with self.subTest(left=left,right=right):
                v = self.article.nets = self.reference.nets.copy()
                v[left],v[right] = v[right],v[left]
                with self.assertRaisesRegex(Mismatch,'Path'):
                    check_path(self.article)

    def test_mutate_every_checked_pin(self):
        # This protects against tests that only check the number of rows.
        a = self.article
        for ref,pin in check_path(a):
            key = ref,str(pin)
            original = a.nets[key]
            try:
                a.nets[key] = 'SEVERED'
                with self.assertRaisesRegex(Mismatch,'Path',msg=str(key)):
                    check_path(a)
            finally:
                a.nets[key] = original

    def test_change_gate_capacitor(self):
        self.article.mpn['C503']='wrong capacitor'
        with self.assertRaisesRegex(Mismatch,'Part changed C503'):
            check_path(self.article)

    def test_scan_order(self):
        self.article.scan[3],self.article.scan[4]=self.article.scan[4],self.article.scan[3]
        with self.assertRaisesRegex(Mismatch,'Diagnostic scan'):
            check_path(self.article)


if __name__=='__main__':
    unittest.main()
