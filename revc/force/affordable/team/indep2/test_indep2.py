"""Hand calculations versus indep2's copy of the independent model (python3 -B -m unittest).

Run from the repository root (each test is light, < 60 s single thread):
  PYTHONPATH=. python3 -B -m unittest revc.force.affordable.team.indep2.test_indep2
Every test states its hand calculation and its tolerance.
"""
import unittest
from dataclasses import replace
import numpy as np
from . import model as M
from . import study as S

DT = 25e-6
GF = M.GF
RX_GRID = .02 * 250. ** (np.arange(12) / 11.)


def settle_run(drive, objs, law_kw, seconds=1.04, record=False, plant_over=None):
    """Ramp 1 gf -> 4.5 N (settles at 0.59 s) and hold until `seconds`."""
    P, L, _ = S.build(drive, objs, arms={"a": law_kw}, plant_over=plant_over)
    sched = M.ramp_schedule(4.5, seconds - .59, DT)
    b = M.Batch(P, L, DT, seed=0)
    F, peak, rec = b.run(sched, record=record)
    return b, F, rec


def obj(g, tau, pad=1e-3, power=.5, wall=5e-4, law="exp"):
    return dict(pad=pad, power=power, wall=wall, g=g, t_relax=tau, gk=(0.,) * 7, tk=(1.,) * 7, law=law)


class Identity(unittest.TestCase):
    def test_copy_matches_simaudit_model(self):
        """With every indep2 addition off (no relax, creep, hysteresis, unit gain, one branch,
        no slip) the copy must reproduce simaudit's indep.py bit for bit (tolerance 0)."""
        from ..simaudit import indep as I
        sched = I.ramp_schedule(4.5, .25, DT)[:8000]
        out = []
        for mod in (I, M):
            pl = mod.population(mod.GM28, objects=mod.OBJECTS[:2])
            laws = [mod.nominal_law(p, **mod.GM28_LAW) for p in pl]
            F, _, _ = mod.Batch(pl, laws, DT).run(sched)
            out.append(F)
        self.assertEqual(float(np.max(np.abs(out[0] - out[1]))), 0.)


class Constants(unittest.TestCase):
    def test_n20_constants(self):
        """motors/drives.py n20_10x10 by hand: NA = kt*n/r = 15/eta = 19.99 N/A; dry = 0.15*NA*0.52
        = 1.559 N; gear band at 4.5 N = dry + per_load*4.5 = 3.06 N (motors BULLETIN 17:44).
        Tolerance 1 %."""
        p = M.Plant(**S.N20)
        self.assertAlmostEqual(p.NA / (15. / (.79 * .95)), 1., delta=.01)
        self.assertAlmostEqual((p.dry + p.per_load * 4.5) / 3.06, 1., delta=.01)
        # dither 3 N at the contact = 0.15 A
        self.assertAlmostEqual(3. / p.NA, .150, delta=.0015)

    def test_power_law_prony(self):
        """The 8-branch Prony series must reproduce the power-law relaxed fraction
        gsum*(1-(1+t/t0)^-n)/(1-(1+30/t0)^-n) within 0.03 (absolute) for 10 ms <= t <= 10 s."""
        n, t0, gs = .25, .005, .5
        g, tau = S.power_prony(n, t0, gs)
        t = np.geomspace(.01, 10., 50)
        approx = (np.array(g)[None] * (1 - np.exp(-t[:, None] / np.array(tau)[None]))).sum(1)
        exact = gs * (1 - (1 + t / t0) ** -n) / (1 - (1 + 30. / t0) ** -n)
        self.assertLess(float(np.max(np.abs(approx - exact))), .03)


class RelaxationFit(unittest.TestCase):
    def test_fitted_tau_matches_object_creep_time(self):
        """Hand: at constant contact force F a single-exponential object (F = fo - g q,
        dq/dt = (fo - q)/tau) creeps with time constant tau' = tau/(1-g), so the commanded
        velocity the predictor fits decays with tau'. Objects with tau' = 0.15, 0.41, 1.1 s
        (on or next to grid points). Tolerance: fitted tau within a factor 1.7 (one grid step,
        ratio 1.65) of tau'. GM2804-like drive."""
        taus_p = np.array([.149, .407, 1.11])
        objs = [obj(.5, tp * .5) for tp in taus_p]
        b, F, _ = settle_run("gm28", objs, dict(relax=1.))
        ratio = b.trace_tau / taus_p
        for r in ratio:
            self.assertTrue(1 / 1.7 <= r <= 1.7, ratio)

    def test_no_relaxation_gives_no_feed_forward(self):
        """Hand: a purely elastic object needs no motion at constant force, so the feed-forward
        at the first scored window (t - t0 = 0.1775 s) should be negligible. Bound: 0.01 mm/s
        (0.016 gf of lag by e = v/(omega*comp), omega 95/s, comp 6.8e-4 m/N). Both drives.
        FIRST VERSION FAILED (preserved): it bounded |A| itself at 0.05 mm/s, but the fit picks up
        the post-ramp settling transient (A = 0.19 mm/s on gm28) with tau on the shortest grid
        point (0.02 s), which has decayed by e^-8.9 at the window."""
        for drive in ("gm28", "n20"):
            b, F, _ = settle_run(drive, [obj(0., .1), obj(0., .1, pad=2e-4, power=.8)], dict(relax=1.))
            ff = b.trace_A * np.exp(-.1775 / b.trace_tau)
            self.assertLess(float(np.max(np.abs(ff))), 1e-5, drive)

    def test_lag_error_formula(self):
        """Learn's T10 mechanism in this model. Hand: mode 4 turns error into velocity, so a
        relaxing object needing velocity v keeps a lag e = v/(omega*comp(4.5 N)). Over the first
        scored window (0.795-0.84 s) compare the simulated mean error of the bare arm with
        v_fit(t)/(omega*comp) using the predictor's own fit (computed in the bare arm too).
        Tolerance: 0.15 gf or 30 %, whichever is larger. GM2804-like drive, 3 exp objects.
        The controller holds the READING (gain beta = 1.005) at 4.5 N, so the error is taken on
        the reading, beta*F. FIRST VERSION FAILED (preserved): it used the true force and so
        included the 4.5*0.005 N = 2.3 gf gain offset."""
        objs = [obj(.5, .1), obj(.4, .2), obj(.6, .3, pad=1.5e-3)]
        P, L, _ = S.build("gm28", objs, arms={"none": {}, "relax": dict(relax=1.)})
        sched = M.ramp_schedule(4.5, .25, DT)
        b = M.Batch(P, L, DT, seed=0, noise_groups=2)
        F, _, _ = b.run(sched)
        n = len(objs)
        W = M.steps(.045, DT)
        err = 4.5 - S.CELL["beta"] * F[-W:, :n].mean(0)
        law = L[0]
        comp = np.interp(4.5, b.fgrid, b.cgrid)
        t_mid = .84 - .0225 - .59 - law.relax_t0
        v = b.trace_A[:n] * np.exp(-t_mid / b.trace_tau[:n])
        hand = v / (law.omega * comp)
        for e, h in zip(err / GF, hand / GF):
            self.assertLess(abs(e - h), max(.15, .3 * abs(h)), (err / GF, hand / GF))

    def test_feed_forward_removes_lag(self):
        """Same objects. Hand: once A*exp(-t/tau) is fed forward the loop no longer needs the
        error, so the relax arm's W1 lag (on the reading) should be below 40 % of the bare arm's on
        every object. Simulated residual 0.24-0.37 gf against bare 1.3-3.0 gf (the single
        exponential fit is not exact). FIRST VERSION FAILED (preserved): it also demanded < 0.25 gf
        on the true force, which includes the 2.3 gf cell gain offset."""
        objs = [obj(.5, .1), obj(.4, .2), obj(.6, .3, pad=1.5e-3)]
        P, L, _ = S.build("gm28", objs, arms={"none": {}, "relax": dict(relax=1.)})
        b = M.Batch(P, L, DT, seed=0, noise_groups=2)
        F, _, _ = b.run(M.ramp_schedule(4.5, .25, DT))
        W = M.steps(.045, DT); n = len(objs)
        e = np.abs(4.5 - S.CELL["beta"] * F[-W:].mean(0)) / GF
        for k in range(n):
            self.assertLess(e[n + k], .4 * e[k], e)


class FeedForwardOnset(unittest.TestCase):
    def test_onset_transient_in_first_window(self):
        """The fit ends 0.20 s after the request settles (0.79 s), 5 ms before the first scored
        One-gram window (0.795-0.84 s), and the feed-forward then switches on as a velocity step
        dv = A exp(-T/tau). Hand: the mode-4 loop removes the matching lag dv/(omega*comp) with
        time constant 1/omega, so inside the window the force moves by
        dv/(omega*comp) * (exp(-0.005*omega) - exp(-0.050*omega)) (= 0.61 dv/(omega comp) at
        omega = 95/s). Object: held-out k=22 (fast relaxer). Compare the window ptp increase of the
        relax arm over the bare arm with the hand value. Tolerance 50 %. GM2804-like drive."""
        o = dict(S.objects(S.SEED_HELD, 12)[22], idx=22)
        P, L, _ = S.build("gm28", [o], arms={"none": {}, "relax": dict(relax=1.)})
        b = M.Batch(P, L, DT, seed=0, noise_groups=2)
        F, _, _ = b.run(M.ramp_schedule(4.5, .25, DT))
        W = M.steps(.045, DT)
        ptp = np.ptp(F[-W:], axis=0) / GF
        law = L[1]
        dv = b.trace_A[1] * np.exp(-law.relax_T / b.trace_tau[1])
        dv = min(dv, law.relax_max)
        comp = float(np.interp(4.5, b.fgrid, b.cgrid))
        w = law.omega
        hand = dv / (w * comp) * (np.exp(-.005 * w) - np.exp(-.050 * w)) / GF
        self.assertLess(abs((ptp[1] - ptp[0]) - hand), .5 * hand, (ptp, hand))


class Slip(unittest.TestCase):
    def test_slip_reads_as_relaxation(self):
        """Support of an elastic object moves away by delta = 100 um in 5 ms at 0.70 s, inside the
        fit window (0.64-0.79 s). Hand: the loop must re-advance by about delta, so the commanded
        velocity integrates to ~delta over the 0.15 s window; the best exponential is then nearly
        flat (tau at the 5 s grid top) with A ~ delta/0.15 s = 0.67 mm/s. Tolerance: A within
        35 % of the hand value and tau = 5 s. N20-like drive, elastic object (pad 1 mm, power 0.5)."""
        o = obj(0., .1)
        b, F, _ = settle_run("n20", [o], dict(relax=1.), seconds=.84,
                             plant_over=dict(slip_d=1e-4, slip_t=.70, slip_T=.005))
        hand = 1e-4 / .15
        self.assertAlmostEqual(b.trace_A[0] / hand, 1., delta=.35)
        self.assertAlmostEqual(b.trace_tau[0], 5., delta=1e-9)


class WrongSign(unittest.TestCase):
    def test_wrong_sign_mirrors_right_sign(self):
        """Hand (linear lag model e = (v - ff)/(omega*comp)): bare lag e0 = v/(omega comp),
        correct sign e1 = (v - ff)/(omega comp), wrong sign e2 = (v + ff)/(omega comp), so
        (e1 + e2)/2 = e0. Window W1 lag on the reading, GM2804-like, 3 exp objects.
        Tolerance 0.15 gf or 20 % of e0."""
        objs = [obj(.5, .1), obj(.4, .2), obj(.6, .3, pad=1.5e-3)]
        P, L, _ = S.build("gm28", objs, arms={"none": {}, "relax": dict(relax=1.),
                                              "wrong": dict(relax=1., relax_sign=-1.)})
        b = M.Batch(P, L, DT, seed=0, noise_groups=3)
        F, _, _ = b.run(M.ramp_schedule(4.5, .25, DT))
        W = M.steps(.045, DT); n = len(objs)
        e = (4.5 - S.CELL["beta"] * F[-W:].mean(0)) / GF
        for k in range(n):
            e0, e1, e2 = e[k], e[n + k], e[2 * n + k]
            self.assertLess(abs((e1 + e2) / 2 - e0), max(.15, .2 * abs(e0)), e)


class Guard(unittest.TestCase):
    def test_residual_guard_separates_slip_from_relaxation(self):
        """indep2 PROPOSAL (relax_guard = 0.10, chosen on development data). Hand: an
        exponential fitted to a 5 ms re-approach pulse inside a 150 ms window leaves most of
        sum(v^2) unexplained. A re-approach pulse of area delta and effective width w against
        the flat best fit A = delta/T: integral v^2 = delta^2/w, explained T*A^2 = delta^2/T, so
        residual fraction = 1 - w/T. The loop spreads the pulse over w ~ 2/omega = 26 ms
        (omega 78/s), giving 0.83 (simulated development elastic cases 0.77-0.83). A clean
        single-exponential creep leaves almost none. Tolerance: slip case residual > 0.3 and its
        A discarded (0); clean relaxing case residual < 0.05 and A kept (> 0.1 mm/s). N20-like."""
        P, L, _ = S.build("n20", [obj(0., .1)], arms={"g": dict(relax=1., relax_guard=.1)},
                          plant_over=dict(slip_d=1e-4, slip_t=.70, slip_T=.005))
        b = M.Batch(P, L, DT, seed=0)
        b.run(M.ramp_schedule(4.5, .25, DT))
        self.assertGreater(b.trace_r[0], .3)
        self.assertEqual(b.trace_A[0], 0.)
        b2, _, _ = settle_run("n20", [obj(.5, .2)], dict(relax=1., relax_guard=.1), seconds=.84)
        self.assertLess(b2.trace_r[0], .05)
        self.assertGreater(b2.trace_A[0], 1e-4)


class Creep(unittest.TestCase):
    def test_creep_clamp_and_rate(self):
        """Hand: the creep term integrates ki*comp*err while gated and is clamped at creep_max.
        On a strongly relaxing soft object (g 0.6, tau 0.3 s) the lag is several gf, so the term
        should be positive and at most 1 mm/s after 0.45 s. Tolerance: 0 < creep <= 1 mm/s + 1e-12."""
        b, F, _ = settle_run("gm28", [obj(.6, .3, pad=2e-3)], S.ARMS["creep"])
        self.assertGreater(b.state["cr"][0], 0.)
        self.assertLessEqual(b.state["cr"][0], .001 + 1e-12)


class Hysteresis(unittest.TestCase):
    def test_saturated_loop_width(self):
        """Prandtl-Ishlinskii operator, 8 plays, weights w_k = h/(8 r_k). Hand: after a large
        excursion every play saturates and the reading offset is sum(w_k r_k) = h exactly, with
        sign of the last motion. Drive model.hyst_step (the function Batch uses) with a 0 -> 2 N -> 1 N history;
        tolerance 1e-12 N."""
        h = .00195
        r = np.geomspace(1e-3, .5, 8); w = h / 8 / r
        st = np.zeros((1, 8))
        for f in np.concatenate([np.linspace(0, 2, 400), np.linspace(2, 1, 400)]):
            st, out = M.hyst_step(st, np.array([f]), r, w[None])
        self.assertAlmostEqual(float(out[0]) - 1., -h, delta=1e-12)


if __name__ == "__main__":
    unittest.main()
