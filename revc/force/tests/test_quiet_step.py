"""A longer grip may not change the earlier lift or relax its test."""
import unittest
from .test_ruler import rows,receipt
from .. import quiet_step as q


class Stationary(unittest.TestCase):
    def test_timing_and_lift(self):
        items=receipt("quiet_step")
        records=items.pop("items")
        self.assertEqual(items,q.source())
        references=q.reference()
        scored=rows("quiet_step")
        self.assertEqual(len(scored),360)
        panel=iter(zip(scored,records,strict=True))
        for key,original in references.items():
            before=None
            for name in q.CASES:
                for amount in q.SIZES:
                    row,proof=next(panel)
                    self.assertEqual(key,(int(row["seed"]),int(row["index"])))
                    self.assertEqual((row["name"],float(row["command_gf"])),(name,amount))
                    if before is None:before=proof["approach"]
                    self.assertEqual(proof["approach"],before)
                    if name!="freeze":self.assertEqual(proof["prior"],original)
                    if name!="wait":self.assertEqual(float(row["ref_um"]),0.)
                    if amount==0.:
                        pre=proof["before"]
                        valid=row["legal"]=="1"
                        self.assertEqual(row["complete"],"")
                        continue
                    self.assertEqual(proof["before"],pre)
                    self.assertEqual(len(proof["series"]),5)
                    measured=max(abs(float(row[w])-amount) for w in ("up_r_gf","down_r_gf","up_l_gf","down_l_gf"))
                    effect=max(measured,float(row["paired_error_gf"]))
                    step=effect<=.25*abs(amount) and row["valid"]=="1"
                    qualified=valid and step and all(row[k]=="1" for k in ("held","legal"))
                    self.assertEqual(step,row["step"]=="1")
                    self.assertEqual(qualified and float(row["absolute_gf"])<=.25,row["complete"]=="1")
        self.assertIsNone(next(panel,None))
