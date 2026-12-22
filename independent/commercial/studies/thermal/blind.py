"""Blind check on two boards never used to choose anything: fit one air coefficient to the maker's idle number, then
compare each switch's rise over the thermistor with the maker's measured network. Writes blind.json.
  bin/light python3 -m studies.thermal.blind      SPDX-License-Identifier: Apache-2.0"""
import json, re
import numpy as np
from . import conduct, parts, drive

# Section starts in vendor/moteus/fw/moteus_hw.cc and idle resistance from vendor/moteus/docs/mpat.html.
WHERE = {"x1": ("// FDMT80080DC, a Dual Cool", 8.1), "r5": ("// TPH2R506PL (as the moteus-r4)", 10.7), "c1": ("// TPN19008QM", 11.3)}


def network(name):
    """Steady rise per watt from the maker's constants, no spreader: (6 junctions + thermistor) x 6."""
    t = (drive.ROOT / "vendor/moteus/fw/moteus_hw.cc").read_text(); t = t[t.index(WHERE[name][0]):]
    def v(k):
        x = re.search(k + r"\s*=\s*([^;]+);", t).group(1).replace("f", ""); return [float(q) for q in x.strip(" {}\n").split(",")]
    G = np.zeros((8, 8))
    def link(i, j, g):
        G[i, i] += g
        if j is not None: G[j, j] += g; G[i, j] -= g; G[j, i] -= g
    for i in range(6): link(i, 6, v("g_pad_thermistor_W_per_K")[i]); link(i, None, v("g_pad_ambient_W_per_K")[i])
    for a, b, g in zip(v("coupling_a"), v("coupling_b"), v("coupling_W_per_K")): link(int(a), int(b), g)
    link(6, 7, v("g_thermistor_board_W_per_K")[0]); link(6, None, v("g_thermistor_ambient_W_per_K")[0]); link(7, None, v("g_board_ambient_W_per_K")[0])
    R = np.linalg.inv(G)[:7, :6]; R[:6] += np.diag(v("r_junction_pad_C_per_W")); return R


if __name__ == "__main__":
    out = {}
    # The r5 and c1 files carry 0.035 / 0.1 / 1.24 mm, which look like KiCad's untouched defaults, so 0.07 mm copper is tried too.
    for n, (_, idle), cu in [(n, w, None) for n, w in WHERE.items()] + [("r5", WHERE["r5"], .07), ("c1", WHERE["c1"], .07)]:
        if cu: parts.OTHER[n]["cu"] = [cu] * 4
        kw = dict(cell=.5, other=None if n == "x1" else n)
        lh = parts.fit_h(idle, **{**kw, "cell": 1.}); s = parts.build(h_front=np.exp(lh), **kw); y = (s.L @ s.steady())[:7, :6]; m = network(n)
        f = lambda R: [round(float(R[i, i] - R[6, i]), 1) for i in range(6)]
        key = n + (" with 0.07 mm copper" if cu else ""); out[key] = dict(h=round(float(np.exp(lh)), 1), idle_K_per_W=round(parts.r_lab(s), 2), ours=f(y), maker=f(m)); print(key, out[key], flush=True)
    json.dump(out, open(conduct.HERE / "blind.json", "w"), indent=1)
