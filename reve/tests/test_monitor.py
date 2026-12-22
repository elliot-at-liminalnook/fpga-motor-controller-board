import unittest
import numpy as np

from ..lab import monitor_wire as w,inspect_budget as cpu,emit_budget as send,link_pins as pins
from ..controller.checks import Signals,SCALE


def streams(n=210):
    rng=np.random.default_rng(6201)
    angle=(np.arange(n)*1071+47317)%65536
    other=angle.copy()
    other[68:]=angle[67]
    raw=rng.integers(-450,450,(n,25,3),dtype=np.int32)
    raw[2,:,1]=0
    raw[4,12,0]=-2048
    raw[8:13]=0
    prior=np.zeros((n,12,3),np.int32)
    prior[1:]=raw[:-1,7:19]
    mean=prior.sum(axis=1)
    second=mean.copy()
    second[15:25,0]+=145
    backup_bad=np.zeros((n,3),bool)
    backup_bad[44:47,1]=True
    bad=((prior<=-2048)|(prior>=2047)).any(axis=(1,2))
    latest=angle.copy()
    latest[110:175]=latest[109]
    s=Signals(mean,second,np.zeros(n,bool),bad,backup_bad,angle,np.zeros(n,int),
              other,latest,np.zeros(n))
    return s,raw


def remainder(s,packet):
    for v in packet:
        for k in range(7,-1,-1):
            high=(int(v)>>k)^(s>>7)
            s=((s<<1)&255)^(7 if high&1 else 0)
    return s


class Frames(unittest.TestCase):
    def test_edges(self):
        x,t=streams()
        m,p=w.assemble(x,t)
        self.assertEqual(len(p),2+26*len(m))
        self.assertEqual(int.from_bytes(p[:2],'big'),len(m))
        self.assertTrue(m[5]&w.a.PRIMARY)
        self.assertTrue(m[10]&w.a.STUCK)
        self.assertTrue(m[15]&w.a.CURRENT)
        self.assertTrue(m[45]&w.a.BACKUP)
        self.assertTrue(m[85]&w.a.ANG12)
        self.assertTrue(m[127]&w.a.RATES)
        for i,row in enumerate(np.frombuffer(p[2:],np.uint8).reshape(-1,26)):
            for k,seed in ((0,90),(12,165)):
                self.assertEqual(remainder(seed,row[k:k+12]),0)
                self.assertNotEqual(remainder(seed^255,row[k:k+12]),0)
                self.assertEqual(int.from_bytes(row[k:k+2],'big'),i)
            self.assertEqual(int.from_bytes(row[-2:],'big'),m[i])

    def test_invalid_transfer(self):
        x,t=streams()
        x.lead[2,1]=65535
        with self.assertRaises(ValueError):w.assemble(x,t)
        x,t=streams()
        x.angle[7]=65536
        with self.assertRaises(ValueError):w.assemble(x,t)

    def test_setup(self):
        for chip in pins.SLAVES:
            for start in (2.,7.,12.):
                full=pins.acquisition(chip,(start,3.),30.,2)
                short=pins.acquisition(chip,(start,3.),30.,1)
                self.assertAlmostEqual(full['first_ns']-short['first_ns'],1000/24,places=2)
                self.assertFalse(short['setup'])
                self.assertEqual(full['verified_hold'],0)


class Delivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.read=staticmethod(cpu.software()[0])
        cls.send=staticmethod(send.capture()[0])

    def test_gain_and_reordering(self):
        x,t=streams()
        reference=np.full(len(t),3103)
        reference[[1,5,22,36]]=[3054,3055,3151,3152]
        mask,raw=w.assemble(x,t,reference)
        p=np.frombuffer(raw,np.uint8,offset=2).reshape(-1,26).copy()
        self.assertEqual(list(mask[[1,5,22,36]]&1024),[1024,0,0,1024])
        np.testing.assert_array_equal(cpu.observe(self.read,p),mask)
        p[[8,9]]=p[[9,8]]
        p[33,2]^=1
        hints=cpu.observe(self.read,p)
        np.testing.assert_array_equal(np.flatnonzero(hints&2048),[8,9,33])

    def test_drive_packet(self):
        x,t=streams()
        _,raw=w.assemble(x,t)
        packets=np.frombuffer(raw,np.uint8,offset=2).reshape(-1,26)
        inp=np.zeros(len(x.raw),send.SOURCE)
        inp['x']=w.a.a.take(t).transpose(0,2,1)+2048
        inp['tag']=np.arange(len(t))
        inp['packet']=x.raw
        inp['center']=x.angle/SCALE
        inp['displacement']=x.motion
        out=self.send(inp,[])
        np.testing.assert_array_equal(out,packets[:,:12])
        for name,value in (('center',np.nan),('displacement',np.inf),('tag',66)):
            bad=inp.copy()
            bad[name][65]=value
            fault=self.send(bad,[])
            self.assertFalse(fault[65:,10].any())
        bad=inp.copy()
        bad['x'][44,1,2]=65535
        self.assertTrue(self.send(bad,[])[44,10]&1)
