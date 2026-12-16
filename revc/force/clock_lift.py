"""Score clocked FPGA current control against the two-finger pressure tests."""
import argparse
import csv
import numpy as np

from ..held import need
from ..baseline import save,tab
from . import EVIDENCE
from .reference import rounded
from .clocked import rtl
from .take_precision import report,groups


def compare(old,current):
    need(len(old)==len(current)==12,"incomplete lift group")
    for a,b in zip(old,current,strict=True):
        for k in ("index","seed","pad_N_m","ratio","mu","method","level_N","extra_ms"):
            need(a[k]==str(b[k]),"different paired grip input "+k)
    def diff(k):return np.array([b[k]-float(a[k]) for a,b in zip(old,current)])
    def top(k):return max(abs(diff(k)))
    def changed(k):return np.count_nonzero(diff(k))
    return rounded(dict(level_N=current[0]["level_N"],mu=current[0]["mu"],n=len(current),
        lift_changed=changed("held"),adjust_changed=changed("step"),average_changed=changed("full_mean"),
        both_changed=changed("full_both"),max_effect_gf=top("average_gf"),
        max_estimate_gf=top("estimated_gf"),max_individual_error_change_gf=top("individual_gf"),
        max_pressure_peak_change_gf=top("peak_N")/.00980665,
        max_slip_change_um=top("slip_um"),max_clearance_change_um=1000.*top("minimum_mm"),
        median_settle_delta_ms=np.median(diff("settled_ms"))),8)


def main(record):
    with (EVIDENCE/"take_precision_cases.csv").open() as f:
        base=list(csv.DictReader(f))
    need(len(base)==48,"baseline case count")
    with rtl():
        observations=groups()
    paired=[compare(base[j*12:j*12+12],d) for j,d in enumerate(observations)]
    for r in paired:print(r,flush=True)
    save(EVIDENCE/"clock_lift.csv",tab([report(d) for d in observations]),record)
    save(EVIDENCE/"clock_pairs.csv",tab(paired),record)
    save(EVIDENCE/"clock_lift_cases.csv",tab([r for d in observations for r in d]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
