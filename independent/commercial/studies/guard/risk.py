"""Is "0.2 to 0.6 false stops" the right pass mark, and what would it take to show it? SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.guard.risk        from the repository root; writes results/risk.json

ESTIMATE. Uses the fault-tree program and inputs exactly as they stood at 2026-12-22 07:12 UTC (copies in snap/, hashes in snap/SHA256SUMS).
Most of its inputs are judgment. We change none of them; we ask what the pass mark depends on, and what it leaves out.
"""
import json, math, sys
import numpy as np
from scipy.stats import chi2
from independent.commercial.studies.guard import sim as S
sys.path.insert(0, str(S.HERE / 'snap'))
import faulttree_tree as T      # noqa: E402
SHAPES = dict(one=T.ONE, r24=T.R24, r48=T.R48)


def limits(p, d):
    out = {}
    for o in ('bought+reset', 'bought+cut'):
        for s, shape in SHAPES.items():
            x = T.false_stop_limit(d, shape, o, **T.CHEAP); a, b = (T.harms({**p, 'nuisance': 0.}, z, shape, **T.CHEAP)[1] for z in ('bought', o))
            out[f'{o} {s}'] = dict(likely=T.false_stop_limit(p, shape, o, **T.CHEAP), draws_p5_p25_p50_p75_p95=np.percentile(x, [5, 25, 50, 75, 95]).tolist(), share_of_draws_where_watching_never_helps=float(np.mean(x < 0)), harm_saved_per_branch_500h=(a - b) / shape['b'])
    return out


def clean_hours(target, k=0, conf=.95): return 500 * chi2.ppf(conf, 2 * (k + 1)) / 2 / target
def hand_limit(p):
    """The same mark by hand: harms saved per branch, divided by the chance that the brake fails when it is needed."""
    a = T.tree({**p, 'nuisance': 0.}, 'bought', **T.R24, **T.CHEAP); b = T.tree({**p, 'nuisance': 0.}, 'bought+reset', **T.R24, **T.CHEAP); saved = sum(a['runaway'].values()) + sum(a['drop'].values()) - sum(b['runaway'].values()) - sum(b['drop'].values()); return saved / 6 / .01


def judge(name, budget, brake_dead):
    """Harm from false stops, counted the way the tree counts harm: the joint moves more than 10 degrees too far, or torque goes and the brake is dead and the load falls."""
    d = S.load(name)['arrangements']; out = {}
    for a, x in d.items():
        h = {k: x['moved_over_10deg_with_good_brakes'][k] + brake_dead * x['falls_if_brakes_dead'][k] for k in ('per_500h', 'upper_95')}
        out[a] = dict(false_removals=x['torque_removed'], harm_per_500h=h['per_500h'], harm_upper=h['upper_95'], budget=budget, harm_as_share_of_budget=h['per_500h'] / budget, upper_as_share_of_budget=h['upper_95'] / budget)
    return out


def main():
    p = T.LIKELY; d = T.draw(20000); L = limits(p, d); R = T.R24; f = lambda q: T.false_stop_limit(q, R, 'bought+reset', **T.CHEAP); saved = L['bought+reset r24']['harm_saved_per_branch_500h']
    marks = dict(reset_lead=L['bought+reset r24']['likely'], supply_card=L['bought+cut r24']['likely'], reset_lead_pessimistic_5pc=L['bought+reset r24']['draws_p5_p25_p50_p75_p95'][0])
    out = dict(label='estimate, from the fault-tree program and its inputs', limits=L, hand_limit=hand_limit(p),
        limit_if_one_input_changes={k: [f({**p, k: T.P[k][i]}) for i in (0, 2)] for k in ('brake_dead', 'watch', 'defaults', 'proc_set', 'slip_harm', 'flaw_card', 'overstress')},
        # The tree switches the drive's own error limits on for the bare drive but charges it no false trips. WATCHER.md (07:34 UTC version) counted 266 per 500 arm-hours at 0.12 motor turns.
        bare_drive_self_trips=dict(per_500h_quoted_from_WATCHER=266, harm_per_branch=266 * p['brake_dead'], times_what_watching_saves=266 * p['brake_dead'] / saved, self_trips_that_cancel_the_whole_benefit=saved / p['brake_dead']),
        clean_hours={k: {str(n): clean_hours(v, n) for n in (0, 1, 2, 5)} for k, v in marks.items()}, chance_of_a_clean_run=dict(hours=clean_hours(marks['reset_lead']), **{f'true rate {r:g}': math.exp(-r * clean_hours(marks['reset_lead']) / 500) for r in (.05, .1, .2, .6)}),
        pushes_needed=dict(per_hour_assumed=20, clean_pushes=20 * clean_hours(marks['reset_lead']), hours_at_one_every_5_s=20 * clean_hours(marks['reset_lead']) * 5 / 3600), robot_hours_with_6_branches=clean_hours(marks['reset_lead']) / 6,
        # hours count only if every machine is alike. If instead a few machines are badly matched and remove torque c times an hour, the mark limits their share, and only MACHINES count
        clean_machines={k: {str(c): dict(share_allowed=v / 500 / c, clean_machines_needed=-math.log(.05) / (v / 500 / c)) for c in (1, 3.3, 8)} for k, v in marks.items()},
        arm_hour_to_branch_hour=dict(watched_joints=24 / 6 / 3, loaded_joints=16 / 6 / 3))
    for n in ('third_all', 'third_joint', 'third_sum'):
        if (S.RES / f'{n}.json').exists(): out[f'judge_{n}'] = judge(n, saved, p['brake_dead'])
    S.save('risk', out); return out


if __name__ == '__main__': print(json.dumps(main(), indent=1))
