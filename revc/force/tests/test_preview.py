"""An early correction has to meet the original preload as well."""
import unittest
from .test_ruler import rows,receipt
from .. import preview as v


class Earlier(unittest.TestCase):
    def test_preload_is_part_of_the_score(self):
        meta=receipt("preview")
        records=meta.pop("results")
        self.assertEqual(meta.pop("build")["prefix"],v.source()["method"])
        self.assertEqual(meta,v.source())
        self.assertEqual(len(records),14)
        table=iter(rows("preview"))
        source=v.controls()
        for record in records:
            grid=record["grid"]
            self.assertEqual(record["denied"],-35)
            shared,independent=record["attacks"]
            self.assertEqual((shared["trip"],independent["trip"]),(-1,60))
            self.assertGreater(shared["addition_gf"],0.)
            self.assertEqual(independent["addition_gf"],0.)
            self.assertNotEqual(shared["series"],independent["series"])
            cases=[(-1,q) for q in ((1.,) if grid!=1 else (1.,.8,1.25))]
            cases.extend((k,1.) for k in range(v.m.ROUNDS))
            cases.extend((v.m.ROUNDS,q) for q in ((1.,) if grid!=1 else (1.,.8,1.25)))
            signals=iter(record["history"])
            original={}
            for k,factor in cases:
                for sign in (1,-1):
                    row=next(table)
                    signal=next(signals)
                    self.assertEqual((int(row["i"]),int(row["sign"]),int(row["round"]),
                        float(row["scale"]),int(row["refine"])),(record["i"],sign,k,factor,grid))
                    if k==-1:
                        older,prior=source[record["i"],sign,grid,factor]
                        self.assertEqual(signal["series"],prior["history"])
                        self.assertEqual(row["first_gf"],older["first_gf"])
                        original[factor]=signal["before"]
                    if k==v.m.ROUNDS:self.assertEqual(signal["before"],original[factor])
                    peak,pre,one,combo=[float(row[x]) for x in
                         ("before_peak_gf","before_rms_gf","first_gf","combined_gf")]
                    self.assertLessEqual(pre,peak)
                    self.assertAlmostEqual((60*pre**2+400*one**2)/460,combo**2,places=7)
                    self.assertEqual(row["prepared"]=="1",
                        row["first_pass"]=="1" and peak<=.25 and combo<=.25)
                    self.assertLessEqual(float(row["prefix_gf"])*v.GF,.0350001)
                    self.assertLess(float(row["balance_nJ"]),1000.)
            self.assertIsNone(next(signals,None))
        self.assertIsNone(next(table,None))
