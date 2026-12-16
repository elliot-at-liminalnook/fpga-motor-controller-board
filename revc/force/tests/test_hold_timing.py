"""Compare identical histories up to an observation-only decision."""
import unittest
import numpy as np

from revc.held import Mismatch
from .test_ruler import rows,receipt
from .. import hold_timing as h


class Dwell(unittest.TestCase):
    def test_use_both_sides(self):
        z=np.full((2,1800),400.)
        self.assertEqual(h.ready(z),0.)
        z[0,900:]+=.020
        z[1,900:]-=.032
        self.assertAlmostEqual(h.ready(z),.032)
        with self.assertRaises(Mismatch):h.ready(z[:,:-1])
        z[0,0]=np.nan
        with self.assertRaises(Mismatch):h.ready(z)

    def test_sensor_history_and_decisions(self):
        before=h.times()
        audit=receipt("hold_timing")
        log=audit.pop("records")
        self.assertEqual(h.source(),audit)
        q=rows("hold_timing")
        self.assertEqual(len(q),144)
        records=iter(zip(q,log,strict=True))
        for part in h.f.base.panel(h.m.SEED):
            first=None
            for delay in h.MOMENTS:
                for x in h.SIZES:
                    row,signals=next(records)
                    self.assertEqual((int(row["index"]),int(row["wait_ms"]),float(row["command_gf"])),
                                 (part.i,delay,x))
                    if not delay:self.assertEqual(signals["series"],before[part.i,x])
                    ok=float(row["drift_gf"])<=h.THRESHOLD
                    self.assertEqual(int(row["quiet"]),int(ok))
                    if first is None and (ok or delay==h.MOMENTS[-1]):first=delay
                    self.assertEqual(int(row["chosen"]),int(first==delay))
                    if x==0.:
                        fixed=signals
                        usable=row["legal"]=="1"
                    else:
                        self.assertEqual(fixed["observations"],signals["observations"])
                        self.assertEqual(fixed["prefix"],signals["prefix"])
                        step=all(float(row[k])<=.25*abs(x) for k in ("true_error_gf","paired_error_gf"))
                        passes=usable and step and float(row["absolute_gf"])<=.25 and all(
                                          row[k]=="1" for k in ("held","valid","legal"))
                        self.assertEqual(int(row["complete"]),int(passes))
        self.assertIsNone(next(records,None))
