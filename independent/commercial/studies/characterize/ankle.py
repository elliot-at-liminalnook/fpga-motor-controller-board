# SPDX-License-Identifier: MIT
"""ergoCub standing on force plates: motor current against MEASURED ankle torque.

Each foot has two six-axis force sensors between ankle and ground. The makers'
offset-free wrenches are given at the sole. We move their sum to the ankle axes
with the published robot geometry. This is a force reference in real contact.
"""
import sys
from pathlib import Path
import numpy as np
C = Path(__file__).resolve().parents[2]
RAW = C / "data/raw/characterize/actuator_net"; CACHE = C / "build/characterize"

# From the makers' URDF: sole origin seen from each axis, in metres.
#  pitch axis -> roll axis (-0.05275, 0, -0.035); roll axis -> sole (0.01600+0.05963, 0, -0.0479-0.0243)
SOLE_FROM_ROLL = np.array([0.07563, 0.0, -0.0722])
SOLE_FROM_PITCH = SOLE_FROM_ROLL + np.array([-0.05275, 0.0, -0.035])


def ankle_torque(F, M):
    """Moment of the ground wrench (at the sole) about each ankle axis; joint torque opposes it."""
    r = SOLE_FROM_PITCH; pitch = M[:, 1] + r[2] * F[:, 0] - r[0] * F[:, 2]
    r = SOLE_FROM_ROLL; roll = M[:, 0] + r[1] * F[:, 2] - r[2] * F[:, 1]
    return -pitch, -roll


def files():
    return sorted(RAW.glob("robot_logger_device_*.mat"))


def read(path):
    """One recording as plain arrays, cached so later runs need no HDF5 reader."""
    out = CACHE / (path.stem + ".npz")
    if out.exists(): return dict(np.load(out))
    sys.path.insert(0, str(CACHE / "root/usr/lib/python3.14/site-packages"))
    import h5py
    f = h5py.File(path); r = f["robot_logger_device"]
    g = lambda p: r[p + "/data"][()][:, 0, :]
    ts = lambda p: r[p + "/timestamps"][()].ravel()
    names = ["".join(chr(c) for c in np.ravel(f[x][()])) for x in np.ravel(r["joints_state/positions/elements_names"][()])]
    t = ts("joints_state/positions"); d = {"t": t - t[0]}
    for s, side in (("l", "left"), ("r", "right")):
        w = g(f"cartesian_wrenches/{side}_front_wrench_client") + g(f"cartesian_wrenches/{side}_rear_wrench_client")
        d[f"{s}_F"], d[f"{s}_M"] = w[:, :3], w[:, 3:]
        for j in ("pitch", "roll"):
            k = names.index(f"{s}_ankle_{j}")
            for n, p in (("q", "joints_state/positions"), ("est", "joints_state/torques"), ("i", "motors_state/currents"), ("qm", "motors_state/positions")):
                d[f"{s}_{j}_{n}"] = g(p)[:, k]
        zt = ts(f"balancing/zmp/measured/local/{side}"); z = g(f"balancing/zmp/measured/local/{side}")
        d[f"{s}_zmp"] = np.c_[zt - t[0], z[:, :2]]
    P = [r[f"force_platforms/ForcePlate{n}"] for n in range(1, 7)]
    d["plate_t"] = P[0]["Force/Raw/complete/timestamps"][()].ravel() - t[0]
    d["plate_fz"] = np.array([p["Force/Raw/complete/data"][()][:, 0, 2] for p in P])
    CACHE.mkdir(parents=True, exist_ok=True); np.savez_compressed(out, **d)
    return d


def reference_check():
    """Two independent looks at the reference: the makers' own pressure centre, and the force plates under the feet."""
    cop, fz, est = [], [], []
    for p in files():
        d = read(p)
        for s in "lr":
            z = d[s + "_zmp"]; cop.append(np.sqrt(np.mean((np.interp(z[:, 0], d["t"], -d[s + "_M"][:, 1] / d[s + "_F"][:, 2]) - z[:, 1]) ** 2)))
            est.append(np.sqrt(np.mean((ankle_torque(d[s + "_F"], d[s + "_M"])[0] - d[s + "_pitch_est"]) ** 2)))
        m = (d["plate_t"] > 0) & (d["plate_t"] < d["t"][-1]); plate = -d["plate_fz"].sum(0)[m]
        foot = np.interp(d["plate_t"][m], d["t"], d["l_F"][:, 2] + d["r_F"][:, 2]); fz.append((foot - plate).mean() / plate.mean() * 100)
    return {"pressure_centre_rms_gap_m_max": max(cop), "foot_minus_plate_force_pct_min_max": [min(fz), max(fz)], "pitch_torque_rms_gap_to_makers_estimate_nm_min_max": [min(est), max(est)], "recordings": len(fz)}


if __name__ == "__main__":
    from accuracy import save
    r = reference_check(); save("reference", "ankle", r); print(r)
