import dataclasses as dc
import unittest
import zlib
from revc import messages as msg,route
from revc.held import Mismatch


class Wire(unittest.TestCase):
    def test_command(self):
        p=msg.Packet(1,32,4,3,0x0807060504030201,0xdeadbeef,0x1020304050607080,
                     (-2**63,2**31-1,-1000000,0,65535))
        wire=p.encode()
        self.assertEqual(len(wire),48)
        self.assertEqual(wire[:24].hex(),'212004030102030405060708efbeadde8070605040302010')
        self.assertEqual(wire[24:32].hex(),'0000000000000080')
        self.assertEqual(msg.decode(wire),p)
        self.assertEqual(zlib.crc32(b'123456789'),0xcbf43926)
        for altered in (wire[:42],wire+b'\0',msg.wrap(bytes([0x11])+wire[1:-4]),b'',b'\x21'):
            with self.assertRaises(Mismatch):msg.decode(altered)
        for kw in (dict(profile=0),dict(axis=255),dict(count=0),dict(count=2**32),dict(session=0),
                   dict(time=2**64),dict(flags=0),dict(flags=5),dict(axis=True),
                   dict(data=(0,0,0,1,65536)),dict(data=(2**63,0,0,0,0))):
            with self.assertRaises(Mismatch):dc.replace(p,**kw).encode()

    def test_sources_and_limits(self):
        report=msg.Packet(2,1,msg.MEASURED,1,25,0,10,(1,2,3,4,5))
        for flags in (0,3,128,msg.TRUSTED):
            with self.assertRaises(Mismatch):dc.replace(report,flags=flags).encode()
        for flags in (msg.MEASURED,msg.ESTIMATE,msg.STOP|msg.MEASURED|msg.LOST):
            y=dc.replace(report,flags=flags)
            self.assertEqual(msg.decode(y.encode()),y)
        for kind in (4,5):
            offer=msg.Packet(kind,1,0,2,25,4,10,(0,4095))
            self.assertEqual(msg.decode(offer.encode()),offer)
            for invalid in ((-1,100),(1,4096)):
                with self.assertRaises(Mismatch):dc.replace(offer,data=invalid).encode()

    def test_discovery(self):
        h=msg.Hello(1,3,23,0x102030405060,0,b'C'*16,b'F'*16)
        self.assertEqual(msg.decode(h.encode()),h)
        for x in (b'a',bytes(16),b'b'*17):
            with self.assertRaises(Mismatch):dc.replace(h,calibration=x).encode()
        with self.assertRaises(Mismatch):dc.replace(h,boot=0).encode()

    def test_receiver(self):
        items=list(route.jobs())
        traces,meta=route.run(items)
        self.assertEqual(meta['samples'],24530)
        route.check(traces)

    def test_jumps_and_stationary_loss(self):
        # A missing stationary point permits one extra stationary
        # interval. Move over the last full interval before the target.
        cases=[]
        for step in (-49,-1,1,49,51):
            job=route.Run('step'+str(step),mode=3)
            job.send(1250,job.frame(0))
            job.send(3250,job.frame(2,data=(step,0,0,31234,2456)))
            cases.append(job)
        runs,_=route.run(cases)
        for job in cases:
            path=runs[job.name]
            step=int(job.name[4:])
            if abs(step)>50:
                self.assertEqual(path[3250].messages,('path',))
                continue
            self.assertEqual(path[3250].messages,('ok',))
            self.assertEqual(path[4000].q,0.)
            self.assertAlmostEqual(path[4500].q,step*.5e-6,13)
            self.assertAlmostEqual(path[4500].w,step*1.5e-3,13)
            self.assertAlmostEqual(path[5000].q,step*1e-6,13)
