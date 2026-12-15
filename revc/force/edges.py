"""Can the original, bounded outer command move across the stick region?"""
import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .. import dyno
from ..held import need, digest, canonical
from ..baseline import save, tab
from . import HERE, OUT, EVIDENCE, GF
from .reference import score, rounded
from .current import Trial
from .emulate import edit, rig


@dataclass(frozen=True)
class Edge(Trial):
    actual_eta: float = .7
    policy: int = 0

    def task(self, axis):
        return super().task(axis).rstrip() + f" {self.policy} {self.actual_eta}\n"


def instrument(wd):
    dst = wd / "plant"
    (dst / "edge_control.hpp").write_bytes((HERE / "edge_control.hpp").read_bytes())
    edit(dst / "effort.hpp", "namespace effort {", '#include "edge_control.hpp"\nnamespace effort {')
    edit(dst / "effort.hpp", "int method=0,bits=12;", "int method=0,bits=12,edge_policy=0;")
    edit(dst / "effort.hpp", "struct Drive {", "struct Drive {\n    precision::Edges edge;")
    edit(dst / "effort.hpp", "request=target+s.kp*error+integral-check;",
         "request=target+s.kp*error+integral-check;\n"
         "                request=edge.adjust(s.edge_policy,target,sensed,request,limits.lo,limits.hi);")
    edit(dst / "dynamometer.hpp", "s.efficiency=loss ? p.efficiency:1.;",
         """s.efficiency=loss ? p.efficiency:1.;
        if(!(in>>s.edge_policy>>s.efficiency) || !loss || guard!=7)
            throw std::logic_error("invalid independent plant setting");""")


def trials(k, eta, size=.0007, weight=.5, noise=0., frames=8000):
    for policy in range(4):
        c = Edge(motor="P", label=f"edge{k}_{policy}", polarity=1, frames=frames, weight=weight,
                 actual_eta=eta, policy=policy, half_codes=noise)
        yield Edge(**{**vars(c), "amplitude": size/c.rating})


def performance(c, a, trace):
    sign = 1 - 2*a
    lever = .035 * GF
    def tail(f):
        return sign*np.array([r[f] for r in trace[-1600:]])
    size, dc = c.amplitude*c.rating/lever, c.weight*c.rating/lever
    off = next((j for j, r in enumerate(trace) if r["task_stop"] >= 0 or r["fault"] or
               (j > 100 and not r["active"])), None)
    active = off is None
    z = score(tail("load_Nm")/lever, c.frames-1600, dc, size)
    top = max(r["load_max_Nm"] for r in trace)/lever
    step = np.diff([r["wire_A"] for r in trace[:off]])
    dose = trace[-1]["winding_J"] - trace[-1601]["winding_J"]
    return rounded(dict(case=c.key, axis=a, actual_eta=c.actual_eta, mode=c.policy,
                half_codes=c.half_codes, preload_gf=dc, amplitude_gf=size,
                end_ms=.05*c.frames, halt_ms="" if active else .05*off,
                outer_code=int(trace[-1]["reason"]), motor_flags=int(trace[-1]["fault"]),
                peak_load_gf=top, excess_gf=top-dc-size,
                mean_error_gf=z["bias"] if active else "", rms_gf=z["rms"] if active else "",
                ac_gain=z["gain"] if active else "", degrees=z["phase"] if active else "",
                residual_gf=z["other"] if active else "", peak_jump_A=max(abs(step), default=0.),
                copper_W=dose/.08 if active else "", worst_check=trace[-1]["score"],
                peak_current_A=max(r["peak_A"] for r in trace)))


def run(record=False):
    rows, groups = [], []
    with rig(instrument) as (execute, info):
        for i, eta in enumerate((.7, .69, .71, .73, .67, .9)):
            batch = list(trials(i, eta))
            raw, meta = execute(batch)
            if i == 0:
                # Look through the new host adapter all the way to the
                # unchanged control flags, currents, voltages and energy.
                baseline = batch[0].key
                with (OUT / "arm-long.txt").open() as f:
                    prev = [r.split(" ", 1)[1] for r in f if r.startswith("P_small ")
                            and int(r.split(" ", 3)[2]) < batch[0].frames]
                now = [r.split(" ",1)[1] for r in raw.splitlines(True) if r.startswith(baseline+" ")]
                need(now == prev and len(now) == batch[0].frames*2, "changed C control")
            groups.append(meta)
            for c, a, trace in dyno.trace(batch, raw, True):
                r = performance(c, a, trace)
                if not a:
                    print(*(r[k] for k in ("case", "actual_eta", "halt_ms", "rms_gf",
                                            "ac_gain", "excess_gf", "peak_jump_A")), flush=True)
                rows.append(r)
    save(EVIDENCE / "edges.csv", tab(rows), record)
    save(EVIDENCE / "edges.json", canonical(dict(groups=groups, code=info, method=digest(Path(__file__)),
         control=digest(HERE/"edge_control.hpp"), fixture=digest(HERE/"emulate.py"))), record)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    run(ap.parse_args().record)
