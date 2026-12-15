import unittest
from revc import forensics as f
from revc.held import Mismatch


class ReconstructionTests(unittest.TestCase):
    def test_reassemble_even_odd_and_misaligned(self):
        for n in (1,31,32,33,4111,65535):
            data=(bytes(range(255,0,-1))*258)[:n]
            chunks=f.frames(data,2,5)
            self.assertEqual(len(chunks),(n+31)//32)
            self.assertEqual({len(x) for x in chunks},{48})
            self.assertEqual(f.recover(chunks,2,5,n),data)
        for payload,s,i in [(b'',2,1),(b'k',0,1),(b'b',3,0),(bytes(65536),1,1)]:
            with self.assertRaises(Mismatch):f.frames(payload,s,i)

    def test_gaps_swaps_bad_tail_and_session(self):
        data=bytes(range(129))
        self.assertEqual(f.challenge(data,4),data)
        chunks=f.frames(data,2,5)
        end=bytearray(chunks[-1][:-4])
        end[-1]^=64
        padded=bytes(end)+f.struct.pack('<I',f.crc32(end))
        for damaged in (chunks[:-1]+[padded],chunks[:2]+chunks[3:],chunks[::-1],chunks*2):
            with self.assertRaises(Mismatch):f.recover(damaged,2,5,129)
        with self.assertRaises(Mismatch):f.recover(chunks,2,5,136)

    def test_detect_simultaneous_switches_on_either_half(self):
        on=lambda mask,index=0:f.GATE.pack(index,0.,mask)
        rows=[dict(active=1),dict(active=0)]
        for mask in (0,7,56,14,21,42):
            f.verify_gates(on(mask)+on(0,1),rows)
        for data in (on(0)+on(32,1),on(0),on(0,1),on(64),on(9),on(18),on(36)):
            with self.assertRaises(Mismatch):f.verify_gates(data,rows)

    def test_trial_parameters_remain_local(self):
        default=f.d.shape
        with self.assertRaises(ValueError):
            with f.extended():
                self.assertEqual(f.d.LEN,2480)
                self.assertEqual(f.d.shape(89),1.)
                self.assertEqual(f.d.shape(108),-1.)
                raise ValueError('stopped')
        self.assertIs(f.d.shape,default)
        self.assertEqual(f.d.LEN,840)
