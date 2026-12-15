"""Protect the independent measurements and force conventions."""
import hashlib
import unittest
import zlib

import numpy as np
from revc.held import Mismatch
from ..way_source import unpack
from ..human import repetition, headroom
from ..surface_data import trials


class PublicTest(unittest.TestCase):
    def test_deflated_only_member(self):
        raw=b"force-sensor"*36
        co=zlib.compressobj(wbits=-15)
        data=co.compress(raw)+co.flush()
        row=dict(method="8",compressed=len(data),bytes=len(raw),
                 crc32=f"{zlib.crc32(raw):08x}",sha256=hashlib.sha256(raw).hexdigest())
        self.assertEqual(unpack(data,row),raw)
        for k,v in (("bytes",15),("compressed",len(data)-1),("sha256","0"*64),
                    ("method",0),("crc32","12345678")):
            with self.assertRaises(Mismatch):
                unpack(data,row|{k:v})
        with self.assertRaises(Mismatch):
            unpack(data+b"x",row|dict(compressed=len(data)+1))

    def test_peak_is_separate_from_steady_pressure(self):
        x=np.rec.fromarrays([[3.,4.,8.],[2.,2.,4.]],names=["GF_Max","GF_Hold"])
        r=headroom(x)
        self.assertEqual(r[0],dict(ceiling_N=4.,n=3,over_peak=1,over_hold=0))
        self.assertEqual(r[2]["over_peak"],1)
        self.assertEqual(r[3]["over_peak"],0)

    def test_repetition_cannot_cross_runs(self):
        # Drop within each pair. Do not use the last higher level of a
        # run as the predecessor to the first lift in a different run.
        rows=[]
        for code in (1,2):
            for series in range(2):
                prev=np.nan
                for j,k in enumerate((1,2,2,2,1,1,2),1):
                    mass,surface=(k,3) if code==1 else (2,k)
                    rows.append((1,series+code*2,j,code,mass,surface,prev,prev,
                                 0.,(2. if j==7 else 1.-.01*j),.5*k,k,k))
                    prev=k
        names="Part Run Lift BlockType CurW CurS PrevW PrevS tBothDigitTouch tLiftOff GF_Hold GF_Max dGF_Max"
        x=np.rec.fromrecords(rows,names=names.split())
        records=repetition(x)
        self.assertEqual(len(records),6)
        for r in records:
            self.assertEqual(r["n"],2)
            self.assertAlmostEqual(r["paired_time_change_ms"],-10.)

    def test_validity_and_material(self):
        q=dict(Material_num=np.array([[2.,1.]]),Material_str=np.array([["rainoff","glass"]]),
               isInvalid=np.array([[0,8]]),TargetNF=np.array([4.]),fwdIdx=np.array([[[10,30],[0,20]]]),
               uStatFwdIdx=np.array([[22,12]]),Direction_str=np.array([["D","R"]]))
        q.update({k:np.array([[.6,.7]]) for k in ("uStatFwd","uStatBwd","uDynFwd","uDynBwd")})
        r=trials(q,"rainoff")
        np.testing.assert_array_equal(r["full_ms"],[12])
        np.testing.assert_array_equal(r["normal_N"],[4.])
        q["Material_str"][0,0]="glass"
        with self.assertRaises(Mismatch):
            trials(q,"rainoff")
