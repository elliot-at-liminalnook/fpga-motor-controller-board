"""Found after scoring, so not blind: does the gap between motor current and the joint's own torque sensor ever jump and stay? SPDX-License-Identifier: MIT
  python3 -B -m independent.commercial.studies.reality.jumps        -> jumps.json"""
import json
import numpy as np
from . import study as S
LIMIT, SPAN = 5., 10.          # N.m; seconds of median on each side. Chosen after seeing the one case


def find(gap, dt=S.DT, limit=LIMIT, span=SPAN):
    """gap: model torque minus sensor torque. -> [(time s, size N.m)] where the 10 s medians on both sides differ by more than the limit, largest first per place."""
    n, h = int(span / dt), int(1 / dt); k = np.arange(n, len(gap) - n, h); m = np.array([np.median(gap[a:a + n]) for a in range(0, len(gap) - n + 1, h)]); a = m[k // h]; b = m[k // h - n // h]; d = a - b; out = []
    while len(d) and np.abs(d).max() > limit: j = int(np.abs(d).argmax()); out.append((float(k[j] * dt), float(d[j]))); d = np.where(np.abs(k - k[j]) < 2 * n, 0, d)
    return sorted(out)


def main():
    out = dict(rule=f"medians of {SPAN:.0f} s before and after differ by over {LIMIT:.0f} N.m", label="published measurement, our analysis", joint_minutes=0., events=[])
    for m in (S.SELECT, *S.CONFIRM):
        f = S.FROZEN / f"moved-{m}.json"
        if not f.exists(): continue
        p = S.opened(f"moved-{m}")[1]; d = S.walk(m); drive = json.loads(f.read_text())["fit"]
        for j, J in enumerate(S.JOINTS):
            out["joint_minutes"] += d["t"][-1] / 60
            for t, size in find(p[f"law/{J}"] - d["T"][:, j]):
                g = S.M.asked(d, j, **drive[J]["drive"]) - d["T"][:, j]; a, b = (d["t"] > t - 12) & (d["t"] < t - 2), (d["t"] > t + 2) & (d["t"] < t + 12); w = S.walking(d, 0)
                out["events"].append(dict(walk=m, joint=J, at_s=round(t, 1), jump_nm=round(size, 1), drive_error_jump_nm=round(float(np.median(g[b]) - np.median(g[a])), 2) if w[a | b].all() else None, speed_after=round(float(np.median(np.abs(d["v"][b, j]))), 3), ends_walking=bool(not w[b].all())))
    out["joint_minutes"] = round(out["joint_minutes"], 1); (S.HERE / "jumps.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=0))


if __name__ == "__main__": main()
