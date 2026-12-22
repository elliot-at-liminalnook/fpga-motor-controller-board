"""Turns one bench recording of a geared joint into numbers for joints.toml, each with a range, and says where the file is wrong.
SPDX-License-Identifier: MIT

The drive cannot see its own wrong gear ratio, play or slip. So every recording needs an outside reference: an output angle
sensor and a known torque (weight times arm length, or a force gauge). Columns:
  seg        turn: one slow move, steady load      push: drive holds still, output pushed both ways      lift: steady speed, known load
  drive_rad  output angle the drive reports        ref_rad  output angle from the outside sensor
  torque_nm  known outside torque on the output, positive along ref_rad                                   i_a  torque current the drive reports
Header: ratio_conf (what the drive was told), kt_nm_a, ref_err_rad (outside sensor), torque_err (share), drive, date_utc, synthetic."""
import csv, hashlib, io
from pathlib import Path
import numpy as np
COLS = "seg t_s drive_rad ref_rad torque_nm i_a".split(); HEAD = "ratio_conf kt_nm_a ref_err_rad torque_err drive date_utc synthetic".split()
TOL = dict(ratio=.005, backlash_rad=.25, fric_nm=.25, k_nm_rad=.35, torque_scale=.05)          # design choices, as share of the file's value


class BadRecording(Exception): "Refused, never scored."


def write(path, head, rows):
    s = io.StringIO(); s.writelines(f"# {k}: {v}\n" for k, v in head.items()); w = csv.writer(s, lineterminator="\n"); w.writerow(COLS); w.writerows([[r[0], *(f"{x:.7g}" for x in r[1:])] for r in rows]); Path(path).write_text(s.getvalue())


def read(path):
    L = Path(path).read_text().splitlines(); head = dict(l[2:].split(": ", 1) for l in L if l.startswith("# ")); rows = list(csv.DictReader(l for l in L if not l.startswith("#")))
    miss = [k for k in HEAD if k not in head] + [k for k in COLS if not rows or k not in rows[0]]
    if miss: raise BadRecording(f"{path}: missing {', '.join(miss)}")
    d = {k: np.array([r[k] if k == "seg" else float(r[k]) for r in rows]) for k in COLS}
    for k in COLS[1:]:
        if not np.isfinite(d[k]).all(): raise BadRecording(f"{path}: {k} has gaps")
    for k in HEAD[:4]: head[k] = float(head[k])
    if head["ref_err_rad"] <= 0 or head["torque_err"] <= 0: raise BadRecording("state the errors of the outside sensor and torque; zero is not believable")
    if np.array_equal(d["drive_rad"], d["ref_rad"]): raise BadRecording("ref_rad is a copy of drive_rad. It must come from a separate sensor on the output")
    return head, d


def line(A, y):
    """Least squares with 95 % half-ranges. Neighbouring samples are alike, so each run of 20 counts as one."""
    x, *_ = np.linalg.lstsq(A, y, rcond=None); r = y - A @ x; n = max(1, len(y) // 20 - A.shape[1]) if len(y) > 100 else max(1, len(y) - A.shape[1]); C = np.linalg.pinv(A.T @ A) * len(y) * (r @ r / len(y)) / n
    return x, 2 * np.sqrt(np.diag(C))


def fit(head, d):
    """-> {name: (value, low, high)}"""
    N, e, te = head["ratio_conf"], head["ref_err_rad"], head["torque_err"]; s = d["seg"]; out = {}
    a = s == "turn"; one = np.ones(a.sum()); span = np.ptp(d["ref_rad"][a]) if a.any() else 0
    if span < .5: raise BadRecording("turn the output by at least 0.5 rad")
    (g, _), (dg, _) = line(np.c_[d["ref_rad"][a], one], d["drive_rad"][a]); off = float(np.abs(d["drive_rad"][a] - g * d["ref_rad"][a] - np.median(d["drive_rad"][a] - g * d["ref_rad"][a])).max())
    if off > 6 * e: raise BadRecording(f"drive and outside sensor part by {off:.4f} rad during a steady turn: a slipping coupling, a loose magnet or a bad sensor")
    w = abs(N) * (dg + 2 * e / span * abs(g)); out["ratio"] = (N * g, N * g - w, N * g + w)
    a = s == "push"; T = d["torque_nm"][a]; x = d["ref_rad"][a] - d["drive_rad"][a] / g; ok = np.abs(T) > .2 * np.abs(T).max() if a.any() else a
    if not (T[ok] > 0).any() or not (T[ok] < 0).any() or len(set(np.round(np.abs(T[ok]), 3))) < 2: raise BadRecording("push both ways with at least two sizes of torque")
    (c, b, _), (dc, db, _) = line(np.c_[T, np.sign(T), np.ones(len(T))][ok], x[ok]); out["backlash_rad"] = (2 * b, 2 * (b - db - e), 2 * (b + db + e))
    dc += 2 * e / np.abs(T).max() + te * abs(c); out["k_nm_rad"] = (1 / c, 1 / (c + dc), 1 / (c - dc) if c > dc else np.inf) if c > 0 else (np.inf, 1 / (c + dc) if c + dc > 0 else 0, np.inf)
    a = s == "lift"; T, M = -d["torque_nm"][a], d["i_a"][a] * head["kt_nm_a"] * out["ratio"][0]; v = np.sign(np.gradient(d["ref_rad"][a], d["t_s"][a])); up = v * np.sign(T) > 0      # up: against the load. T is what the drive must give
    if up.all() or not up.any() or len(set(np.round(np.abs(T), 3))) < 2: raise BadRecording("lift and lower at least two loads at steady speed")
    # drive torque = scale * (load + direction * (fixed + share * |load|)), so the average of up and down gives the scale and half the difference the friction
    (k, f, h), (dk, df, dh) = line(np.c_[T, v, v * np.abs(T)], M); out["torque_scale"] = (k, k - dk - te * k, k + dk + te * k); L = float(np.median(np.abs(T))); q = (f + h * L) / k; dq = (df + dh * L) / k + te * abs(q); out["fric_nm"] = (q, q - dq, q + dq); out["_parts"] = (f / k, h / k, L)
    return out


def check(f, joint):
    """Compare with the robot file. -> {name: (verdict, sentence)}. 'cannot tell' when the range is wider than the tolerance."""
    g = joint["gear"]; L = f["_parts"][2]; want = dict(ratio=g["ratio"], backlash_rad=g["backlash_rad"], k_nm_rad=g["k_nm_rad"], fric_nm=g["fric_fixed_nm"] + g["fric_load"] * L, torque_scale=1.); out = {}
    for k, w in want.items():
        v, lo, hi = f[k]; t = TOL[k] * abs(w) + (1e-3 if k == "backlash_rad" else 0); far = lo > w + t or hi < w - t; sure = lo >= w - t and hi <= w + t
        out[k] = ("fail" if far else "pass" if sure else "cannot tell", f"{k}: file says {w:.5g}, measured {v:.5g} ({lo:.5g} to {hi:.5g})")
    return out


def toml(name, f, path, head):
    """The lines to paste into joints.toml. A simulated recording is never called measured."""
    if head["synthetic"].lower() not in ("no", "false"): word = "estimate, from a SIMULATED recording"
    else: word = "measured"
    src = f"{Path(path).name} sha256 {hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]}, {head['date_utc']}"; ff, fl, _ = f["_parts"]; v = {k: f[k] for k in ("ratio", "k_nm_rad", "backlash_rad")}; q = f["fric_nm"]; rel = (q[2] - q[1]) / 2 / abs(q[0]); v |= dict(fric_fixed_nm=(ff, ff * (1 - rel), ff * (1 + rel)), fric_load=(fl, fl * (1 - rel), fl * (1 + rel)))
    if not all(np.isfinite(x[0]) and x[0] >= 0 for x in v.values()): raise BadRecording("a fitted number is negative or endless: do not paste it. Repeat the recording")
    return "\n".join([f"[joint.{name}.set]"] + [f"{k} = {x[0]:.6g}" for k, x in v.items()] + [f"[joint.{name}.basis]"] + [f'{k} = "{word}: {src}, range {x[1]:.4g} to {x[2]:.4g}"' for k, x in v.items()]) + "\n"


def rehearse(joint, *, true=None, load=2.4, ref_err=5e-4, torque_err=.01, seed=1):
    """A made-up recording from openstack/twin, level 2. `true` holds what the gear really is; the header keeps what the file claims."""
    from ..twin import arm
    j = dict(joint, gear={**joint["gear"], **(true or {})}, limits={**joint["limits"], "timeout_s": .1}); N, claim = j["gear"]["ratio"], joint["gear"]["ratio"]; g = np.random.default_rng(seed); rows = []
    def go(seg, ref, T, loads, keep):
        r = arm.run(j, arm.link(j=.05, damp=.05, gravity=0.), arm.stream(ref, T, tmax=8.), T, events=[(t, "load", 1, x) for t, x in loads], every=20); t = r["t"]; sel = keep(t); lo = np.array([x for _, x in loads])[np.searchsorted([a for a, _ in loads], t, "right") - 1]
        for k in np.flatnonzero(sel): rows.append((seg, t[k], r["rotor_rad"][k] / claim, r["q"][k] + ref_err * .5 * g.normal(), lo[k] * (1 + scale), r["told_iq_a"][k]))
    scale = torque_err * .5 * g.normal(); go("turn", lambda t: ((min(max(t - .2, 0), 2.) * .5), .5 * (.2 < t < 2.2), 0.), 2.6, [(0., 0.), (.1, load / 2)], lambda t: (t > .5) & (t < 2.1))
    L = [x * load for x in (1/3, 2/3, 1, -1/3, -2/3, -1)]; go("push", lambda t: (0., 0., 0.), 2.0, [(0., 0.), *[(.15 + .3 * i, x) for i, x in enumerate(L)]], lambda t: (t > .2) & (((t - .15) % .3) > .22) & (t < 1.95))
    for x in (load / 3, load): go("lift", lambda t: (.5 * min(max(t - .2, 0), .8) - .5 * min(max(t - 1.2, 0), .8), .5 * (.2 < t < 1.) - .5 * (1.2 < t < 2.), 0.), 2.1, [(0., 0.), (.1, -x)], lambda t: ((t > .5) & (t < .95)) | ((t > 1.5) & (t < 1.95)))
    return dict(ratio_conf=claim, kt_nm_a=joint["motor"]["kt_nm_a"], ref_err_rad=ref_err, torque_err=torque_err, drive="simulated", date_utc="none", synthetic="yes, openstack/twin level 2"), rows
