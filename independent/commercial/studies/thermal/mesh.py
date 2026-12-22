"""Cell-size check with fixed heat, and material sensitivity. Writes mesh.json.
  bin/light python3 -m studies.thermal.mesh        SPDX-License-Identifier: Apache-2.0"""
import json, time
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import cg
from . import conduct, parts

if __name__ == "__main__":
    geo = parts.load("x1"); out = dict(cells=[], sensitivity=[])
    u = np.r_[3.4, .9, .4, .7, .4, .7, .2, .06, .06, .5, 0.]          # a 30 A stall, watts held fixed
    far = np.r_[.4, .7, .4, .7, .9, 3.4, .06, .06, .2, .5, 0.]        # the same at the far end of the row
    for cell in (1., .5, .25):
        t = time.time(); s = parts.build(cell=cell, h_front=96.3, geo=geo); d = s.G.diagonal() ** -.5
        A = sp.diags(d) @ s.G @ sp.diags(d); res = []
        for w in (u, far):
            x, info = cg(A, d * (s.B @ w), rtol=1e-9, maxiter=20000); assert info == 0; y = s.L @ (d * x); res.append([round(float(y[:6].max()), 2), round(float(y[6]), 2)])
        out["cells"].append(dict(cell_mm=cell, nodes=s.G.shape[0], near_hot_and_thermistor_K=res[0], far_hot_and_thermistor_K=res[1])); print(out["cells"][-1], round(time.time() - t, 1), "s", flush=True)
    for name, mat in (("base", {}), ("laminate 0.2 W/mK through", dict(k_z=.2)), ("laminate 0.5", dict(k_z=.5)), ("20 um hole plating", dict(plating=.02)),
                      ("copper 350 W/mK", dict(k_cu=350.))):
        s = parts.build(cell=1., h_front=96.3, geo=geo, mat=mat); lu = s.solve(); y = [s.L @ lu.solve(s.B @ w) for w in (u, far)]
        out["sensitivity"].append(dict(case=name, near_hot_K=round(float(y[0][:6].max()), 1), far_hot_K=round(float(y[1][:6].max()), 1))); print(out["sensitivity"][-1])
    json.dump(out, open(conduct.HERE / "mesh.json", "w"), indent=1)
