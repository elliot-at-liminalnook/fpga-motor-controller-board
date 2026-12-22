"""False stops of the whole set of checks at once, on healthy arms of the recommended package. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.guardpack.counting run STREAM FIRST ARMS HOURS     (raw files go to build/guardpack)
    independent/commercial/bin/light python3 -B -m independent.commercial.studies.guardpack.counting total

OUR SIMULATION. The arm that works for hours is studies/falsestop/duty.cpp with the changes in CHANGES. It runs the unchanged card (guard.c) and the unchanged
jump check at 15 kHz. The winding check, the three currents and the supply are then laid over the SAME arm's minutes with one set of motors of its own,
by the formulas of studies/falsestop/rates.py. One arm is one draw of everything, so arms are independent and hours on one arm are not.
"""
import json, math, os, subprocess as sp, sys
from pathlib import Path
import numpy as np
RATIO = 15; HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; WORK = TOP / 'build/guardpack'; RES = HERE / 'results'
CHANGES = [
    ('static double N = 8;', f'static double N = {RATIO};'), ('N = 14; PP[0] = 20;', f'N = {RATIO}; PP[0] = 20;'),
    ('F0 = .4057, F1 = .0965, LASH = .00576;', 'F0 = .60855, F1 = .1188686, LASH = .00576;'),                                # two gear stages, studies/legratio/parts.py
    ('w.K[i] = Z->K[i] * g.u(.5, 1.5);', 'w.K[i] = Z->K[i] * g.u(C["k_lo"], 1.5); w.K0[i] = w.K[i] * (1 + C["k_err"] * g.g());'),      # softest gears rejected, and each measured within 10 % (ROBOTPACK.md)
    ('double fr[3], lash[3], K[3],', 'double fr[3], lash[3], K[3], K0[3],'),
    ('{"over_scale", 1}, {"pack", 0}};', '{"over_scale", 1}, {"pack", 0}, {"k_lo", .7}, {"k_err", .1}, {"twist", 1}, {"law0", 8}, {"law1", 4}, {"law2", 4}, {"gear_lag", 1}};'),
    ('(double)A[GRADED].G.j[i].seen[r]', '(double)A[COMBINED].G.j[i].seen[r]'),      # report how close THIS arrangement came to its limits. The original reports arrangement d, which only=32 never runs, so it printed zeros
    # the fast model lets a gear untwist within one millisecond. The rotor cannot: its own inertia allows (motor torque + load) / (rotor inertia x ratio^2). The jump check now sees the
    # motor turn no faster than that. gear_lag=0 gives back the flaw, which stopped arm 181 of stream 71
    ('double hold[3] = {}; Env env;', 'double hold[3] = {}, lagx[3] = {}, lagv[3] = {}; Env env;'),
    ('const double x1 = (q[i] + wind[i]) * N,', 'if (C["gear_lag"] > 0) { const double am = 2 * tmax[i] / (z_.jm[i] * N * N), e_ = wind[i] - lagx[i], want = std::copysign(std::min(std::sqrt(2 * am * std::fabs(e_)), std::fabs(e_) / DT), e_); lagv[i] += std::clamp(want - lagv[i], -am * DT, am * DT); lagx[i] += lagv[i] * DT; } else lagx[i] = wind[i]; const double x1 = (q[i] + lagx[i]) * N,'),
    # the card is told each gear's own stiffness, and the law limits of this arm
    ('Arr A[NARR]; double block[NARR]; for (int k = 0; k < NARR; ++k) { A[k].init(k); block[k] = -1; }', 'Arr A[NARR]; double block[NARR]; for (int i = 0; i < 3; ++i) KN[i] = w.K0[i]; for (int k = 0; k < NARR; ++k) { A[k].init(k); block[k] = -1; }'),
    ('struct Arr { int type;', 'static double KN[3] = {1614, 1614, 1614};\nstruct Arr { int type;'),
    ('(float)(1 / Z->K[i]), tm};', '(float)(C["twist"] / KN[i]), tm}; if (C["pack"] > 0) { static const char *lk[3] = {"law0", "law1", "law2"}; g.j[i].law = (float)C[lk[i]]; g.j[i].cross = (float)((i ? .018 : .020) * cs); }'),
]


def run(stream, first, arms, hours, *more):
    d = where(stream); d.mkdir(parents=True, exist_ok=True); per = 5; first, arms = int(first), int(arms)
    for i in range(first, first + arms, per):
        f = d / f'card.{i}.jsonl'
        if f.exists(): continue
        p = sp.run([str(WORK / 'hours'), 'arm=1', 'pack=1', f'stream={stream}', f'unit0={i}', f'units={per}', f'hours={hours}', 'only=32', 'env=1', *more], capture_output=True, text=True, env={**os.environ, 'ENVDIR': str(d)}); assert p.returncode == 0, p.stderr
        t = f.with_suffix(f'.{os.getpid()}'); t.write_text(p.stdout); t.replace(f)



def where(stream): return WORK / f'hours{stream}.lag'      # .lag: with the gear that cannot untwist faster than the rotor can turn. Folders without it hold the first count
def cards(stream):
    """stream: one, or several joined by +. Arms of two streams share nothing."""
    return [r for s in str(stream).split('+') for r in sorted((dict(json.loads(l), stream=int(s)) for f in where(s).glob('card.*.jsonl') for l in f.read_text().splitlines()), key=lambda r: r['unit'])]
def env(stream, hours):
    """arm x hour x 10-minute block x joint x current level, in the order of `cards`."""
    from independent.commercial.studies.falsestop import rates as Q
    a = np.concatenate([np.fromfile(where(s) / f'env.3.{int(f.name.split(".")[1]):05d}.bin', Q.ENV) for s in str(stream).split('+') for f in sorted(where(s).glob('card.*.jsonl'), key=lambda f: int(f.name.split('.')[1]))]).reshape(-1, hours, 6, 10)
    return dict(hi=a['hi'].max(3), lo=a['lo'].min(3), rail=a['rail'].max((2, 3)))


def lay(D, n, g, H, Q, angle=.05, limit=None, l_sd=None):
    """n sets of motors, amplifiers and voltmeters for each arm. True where a check would stop it: arm x set x hour, one column per check."""
    A, h = D['hi'].shape[:2]; arm = np.repeat(np.arange(A), n); N = A * n; se = g.integers(0, len(H), N); T = np.empty((N, h, 6, 3))
    for a in range(N): x = H[se[a]]; k = g.integers(0, len(x), h); T[a] = x[np.minimum(k[:, None] + np.arange(6), len(x) - 1)][:, :, g.integers(0, 12, 3)]
    pick = (np.repeat(arm[:, None], h, 1), np.repeat(np.arange(h)[None], N, 0)); w = Q.share(D, Q.motors(g, 'own', N, ang=angle), T, 'own', limit or Q.volts(Q.CHOSEN), pick)
    # three currents: gains 3 % and shunts 1 %, zeroed again when warm so 0 to 15 K away; typical drift 10 uV/K as one sd. The current is each hour's own highest
    i = (np.where(np.abs(D['hi']) < 1e8, 1, 0) * (np.arange(30) + 1)).max((2, 4))[arm] / 30 * Q.IMAX; G = g.uniform(-.03, .03, (N, 3, 3)) + g.uniform(-.01, .01, (N, 3, 3)); o = np.abs((g.normal(0, 10e-6, (N, 3, 3)) * g.uniform(0, 15, (N, 1, 1)) / Q.SHUNT[:, None]).sum(2)); s = np.abs(G @ np.exp(2j * np.pi * np.arange(3) / 3))[:, None] * i + o[:, None]
    v = D['rail'][arm, :, 4] + .01 * (Q.V + 8) * g.standard_normal((N, 1))
    return arm, dict(winding=(w > 1).any(2), three_currents=(s > 6).any(2), supply=v > 8), dict(winding=float(w.max()), three_currents_a=float(s.max()), supply_v=float(v.max())), w


def exact(k, bad, arms, hours, branch, mark=.632):
    """k stops on `bad` of the arms. range: two-sided 95 % from the exact Poisson law, stops per branch in 500 h. by_arm: one-sided 95 % limit that counts arms and not hours, right however
    unlike the arms are as long as a bad arm stops about as often as these did. A redraw of two events, which the first version used, gives 15 and means nothing."""
    from scipy.stats import beta, chi2, poisson
    f = 500 / (arms * hours) * branch; e = mark / f; return dict(range_95=[f * chi2.ppf(.025, 2 * k) / 2 if k else 0., f * chi2.ppf(.975, 2 * k + 2) / 2], by_arm_upper_95=float(beta.ppf(.95, bad + 1, arms - bad) * arms * max(1, k / max(1, bad)) * f), stops_expected_at_the_mark=e, chance_of_this_many_at_the_mark=float(1 - poisson.cdf(k - 1, e)))


def total(stream='71+72', hours=2, sets=40):
    os.environ['KIT'] = 'package'; from independent.commercial.studies.falsestop import rates as Q
    R = cards(stream); D = env(stream, int(hours)); A = len(R); H = Q.heat(); assert D['hi'].shape[0] == A and all(r['hours'] == int(hours) for r in R)
    c = np.zeros((A, int(hours)), bool); why = {}
    for a, r in enumerate(R):
        for x in r['incidents']['f']: c[a, min(int(x[0] // 3600), int(hours) - 1)] = True; why[str(x[2])] = why.get(str(x[2]), 0) + 1
    out = dict(label='our simulation', arms=A, hours_each=int(hours), arm_hours=A * int(hours), ratio=RATIO, limits=dict(volts=Q.CHOSEN, speed_share=.10, sum_a=6, supply_v=8, card='sim.py'), angle_calibration_electrical_rad_sd=.05, card_stops_by_reason=why, card_highest=np.max([r['top'] for r in R], 0).tolist(), joints_per_branch_over_ours=Q.BRANCH)
    # by hand: one burst of noise on each fault wire an hour, 1 + floor(x) ms long, x of mean .3 ms (both GUESSES in studies/guard/count.cpp). The card needs n ms in a row
    wire = lambda n: math.exp(-(n - 1) / .3); jh = 3 * A * int(hours); out['fault_wire_by_hand'] = dict(joint_hours=jh, stops_expected_here=jh * wire(3), per_branch_500h={n: 500 * 4 * wire(n) for n in (3, 4, 5)})
    out['card_stops'] = [dict(stream=r['stream'], arm=r['unit'], at_s=x[0], reason=x[2], joint=x[3], torque_removed=bool(x[4])) for r in R for x in r['incidents']['f']]
    def tell(c, Y, arm, w):
        y = {**Y, 'card and jump': c[arm]}; al = np.any(list(y.values()), 0); bad = al.any(1); by = np.bincount(arm, bad, A) > 0; k = int(al.sum()); N = len(arm)
        return dict(sets=N, stops=k, sets_with_a_stop=int(bad.sum()), arms_with_a_stop=int(by.sum()), per_branch_500h=500 * k / (N * int(hours)) * Q.BRANCH, by_check={a: int(b.sum()) for a, b in y.items()}, share_of_arms_limit_95=Q.share_limit(int(by.sum()), A), **(exact(k, int(by.sum()), A, int(hours), Q.BRANCH) if N == A else {}))
    g = np.random.default_rng(71001); arm, Y, top, w = lay(D, 1, g, H, Q); out['one set of motors each'] = dict(tell(c, Y, arm, w), highest=top)
    arm, Y, top, w = lay(D, int(sets), g, H, Q); out[f'{sets} sets of motors each'] = dict(tell(c, Y, arm, w), highest=top)
    for ang in (.1, .15, .2, .3): arm, Y, top, w = lay(D, int(sets), g, H, Q, ang); out[f'angle {ang}'] = dict(tell(c, Y, arm, w), highest=top)
    arm, Y, top, w = lay(D, 1, g, H, Q, limit=Q.WIDE); out['old winding limit'] = dict(tell(c, Y, arm, w), highest=top)
    if A > 20 and str(stream) == '71+72': RES.mkdir(exist_ok=True); t = RES / 'counting.tmp'; t.write_text(json.dumps(out, indent=0, default=float) + '\n'); t.replace(RES / 'counting.json')
    print(json.dumps(out, indent=0, default=float))


if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
