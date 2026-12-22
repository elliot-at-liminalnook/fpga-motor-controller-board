# SPDX-License-Identifier: MIT
"""Shared pieces: safe loading, friction features, scoring.

Nothing here simulates a motor. The functions turn recorded current into
"current-derived output torque" and score it against a reference torque.
"""
import json, pickle, zipfile
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "mechanics"


class NumpyOnlyUnpickler(pickle.Unpickler):
    """Pickles can run code. Allow only plain numpy array reconstruction."""
    ALLOWED = {("numpy.core.multiarray", "_reconstruct"),
               ("numpy._core.multiarray", "_reconstruct"),
               ("numpy", "ndarray"), ("numpy", "dtype")}

    def find_class(self, module, name):
        if (module, name) not in self.ALLOWED:
            raise pickle.UnpicklingError(f"refused {module}.{name}")
        if name == "_reconstruct":
            from numpy._core.multiarray import _reconstruct
            return _reconstruct
        return getattr(np, name)


def safe_unpickle(path):
    with open(path, "rb") as f:
        return NumpyOnlyUnpickler(f).load()


def dahl(q, delta, z0=0.0):
    """Causal friction memory in [-1, 1]: which way are the teeth loaded?

    delta is the travel (rad at the joint) needed to rebuild friction after a
    reversal. Exact update for each position step, so the sample rate does not
    matter. This is Dahl's 1968 presliding model with exponent 1.
    """
    dq = np.diff(q, prepend=q[0])
    s = np.sign(dq); a = np.exp(-np.abs(dq) / delta)
    z = np.empty_like(q); zz = z0
    for k in range(len(q)):
        zz = s[k] + (zz - s[k]) * a[k] if dq[k] else zz
        z[k] = zz
    return z


def dahl_sections(q, delta, starts):
    """Reset the memory where the recording was cut."""
    z = np.empty_like(q); edges = list(starts) + [len(q)]
    for a, b in zip(edges[:-1], edges[1:]):
        z[a:b] = dahl(q[a:b], delta)
    return z


def score(err, ref, scale_nm_per_a):
    """Error statistics in output N.m, percent, and equivalent motor amperes."""
    err = np.asarray(err); ref = np.asarray(ref)
    mae = float(np.mean(np.abs(err))); rmse = float(np.sqrt(np.mean(err**2)))
    p95 = float(np.quantile(np.abs(err), 0.95)); mref = float(np.mean(np.abs(ref)))
    return {"n": int(len(err)), "mae_nm": mae, "rmse_nm": rmse, "p95_nm": p95,
            "bias_nm": float(np.mean(err)), "mean_abs_ref_nm": mref,
            "mae_pct_of_mean_ref": 100 * mae / mref if mref > 0 else None,
            "mae_equiv_ma": 1e3 * mae / scale_nm_per_a,
            "p95_equiv_ma": 1e3 * p95 / scale_nm_per_a}


def dump(path, obj):
    def r(x):
        if isinstance(x, dict): return {str(k): r(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)): return [r(v) for v in x]
        if isinstance(x, (float, np.floating)): return float(f"{float(x):.6g}")
        if isinstance(x, np.integer): return int(x)
        return x
    Path(path).write_text(json.dumps(r(obj), indent=1) + "\n")
