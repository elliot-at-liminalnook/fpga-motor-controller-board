"""Unchanged trial, independent readback and smaller mechanical steps."""
import unittest

from .test_ruler import receipt,rows
from .. import step_resolution as s


class SmallSteps(unittest.TestCase):
    def test_sensitivity(self):
        record=receipt("step_resolution")
        identity=record.pop("items")
        self.assertEqual(record,s.source())
        old=s.controls()
        table=iter(zip(rows("step_resolution"),identity,strict=True))
        for example in s.EXAMPLES:
            seed,i,law,x=example
            for grid in s.GRID:
                row,pair=next(table)
                self.assertEqual(example+(grid,),(int(row["seed"]),int(row["index"]),
                                 row["law"],float(row["command_gf"]),int(row["refine"])))
                self.assertEqual(pair[0]["before"],pair[1]["before"])
                self.assertNotEqual(pair[0]["series"],pair[1]["series"])
                if grid in (1,4):
                    self.assertEqual(pair[0],old[seed,i,law,0.,grid][1])
                    ref,signals=old[example+(grid,)]
                    self.assertEqual(pair[1],signals)
                    self.assertTrue(all(row[key]==ref[key] for key in row))
                self.assertEqual(row["causal"]=="1",float(row["paired_error_gf"])<=.25*abs(x))
                self.assertEqual(row["visible"]=="1",float(row["indicated_error_gf"])<=.25*abs(x))
                if row["complete"]=="1":
                    self.assertEqual(row["step"],"1")
                    self.assertLessEqual(float(row["true_error_gf"]),.25*abs(x))
                    self.assertLessEqual(float(row["absolute_gf"]),.25)
        self.assertIsNone(next(table,None))
