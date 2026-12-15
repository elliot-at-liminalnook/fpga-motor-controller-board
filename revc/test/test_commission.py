import unittest
import struct
from revc import commission as c


class IdentityTests(unittest.TestCase):
    def test_layout(self):
        self.assertEqual(c.BODY.size,120)
        for path in c.CASES:
            a=c.Attempt.trial(path)
            self.assertEqual(a.new[:5],b'CCAL\x01')
            self.assertEqual(a.new[8:16],c.NEXT.to_bytes(8,'little'))
            self.assertEqual(a.new[16:68],a.installed)
            self.assertEqual(a.installed[:8],a.broadcast[4:12])
            self.assertEqual(a.installed[40:48],a.broadcast[20:28])
            self.assertEqual(a.broadcast[28:44],c.sha256(a.new[:120]).digest()[:16])
            self.assertEqual(c.crc32(a.new[:120]),int.from_bytes(a.new[120:124],'little'))
            self.assertEqual(a.new[124:],bytes.fromhex('1e0b17c1'))

    def test_tags_do_not_identify_calibration(self):
        a=c.Attempt.trial('H6')
        self.assertEqual(a.old[16:68],a.new[16:68])
        self.assertNotEqual(a.old[100:104],a.new[100:104])
        self.assertNotEqual(c.hello(a.old),c.hello(a.new))
        self.assertEqual(struct.unpack_from('<i',a.old,100)[0],-200000)
        self.assertEqual(struct.unpack_from('<i',a.new,100)[0],35000)

    def test_rollback_requires_surviving_evidence(self):
        pair=[(want,t) for case,want,t in c.trials('arm')
              if case in ('rolled_back_host','all_references_rolled_back')]
        self.assertEqual([k for k,_ in pair],['block','escape'])
        a,b=[t.packet() for k,t in pair]
        self.assertEqual(a[:-128],b[:-128])
        self.assertNotEqual(a[-128:],b[-128:])
        self.assertEqual(b[-32:],c.receipt(pair[1][1].approved,c.COLD))

    def test_current_record_damage_changes_only_one_bit(self):
        a=c.Attempt.trial('P')
        for bit in range(1024):
            self.assertEqual(c.flip(c.flip(a.new,bit),bit),a.new)
