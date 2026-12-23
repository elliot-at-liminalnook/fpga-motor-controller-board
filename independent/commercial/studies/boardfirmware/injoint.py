"""The compiled program against the virtual joint's own stop board, same machines, same moments, same faults. OUR SIMULATION, reproduced drive algorithm. SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.boardfirmware.injoint piece STREAM UNIT      one machine, both boards, all CASES -> build/boardfirmware/pieces
    ... injoint leg T        three joints on one branch, the middle drive freezes
    ... injoint gather       everything -> results/injoint.json"""
import hashlib, json, sys, time
from dataclasses import replace
from ...joint import core, leg
from ...joint.cases import faults, play, report, scoring, work
from . import board
from .board import HERE, WORK, bm
CASES = ('drive program frozen', 'strong wrong voltage', 'motor angle sensor slipped', 'robot computer silent', 'health wire stuck healthy', 'watcher program frozen', 'joint angle sensor dead', 'drive answers nothing', 'output stage ignores off', 'drive repeats its last answer')
KEEP = 'case machine job state phase outcome first_text noticed_ms moved_mm beyond_healthy_mm wrong_mm off_path_mm held peak_v why'.split(); PIECES = WORK / 'pieces'; N = dict(development=3, confirmation=7); FIRST = dict(development=0, confirmation=9100)      # confirmation: machines nobody had opened, drawn after the last change of a rule. The six of the version before (0 to 5 of another draw) are not used again


class Bay(play.Bay):
    """play.Bay whose rig may carry the program instead of the modelled board."""
    program = False
    def go(self, faults=(), **k):
        import copy
        with play.Rig(work.JOBS[self.s.job], [copy.deepcopy(self.m)], drive=self.drive, near=self.near, faults=[*self.always, *faults], **k) as r:
            if self.program: board.fit(r)
            try: a = r.run(self.s.t + play.AFTER)
            except RuntimeError as e: e.rig = r; raise
            if a.stopped_t is not None and a.stopped_t + play.SETTLE > r.t: a = r.run(a.stopped_t + play.SETTLE)
            return a


def piece(stream, unit):
    s = play.strikes(stream, N[stream])[unit]; s = replace(s, unit=FIRST[stream] + unit); rows = []
    for program in (False, True):
        b = Bay(stream, s); b.program = program; free = b.free(); plan = b.stop(s.t); z = scoring.score(plan, None, t0=s.t)
        rows.append(dict(board='program' if program else 'model', case='nothing wrong', machine=s.unit, job=s.job, state=s.state, stopped=free.stopped_t is not None, planned_stop_mm=z['moved_mm']))
        for c in CASES: r = b.play(faults.CASES[c]); rows.append(dict(board=rows[-1]['board'], **{k: r.get(k) for k in KEEP})); print(rows[-1], flush=True)
    PIECES.mkdir(parents=True, exist_ok=True); rows.insert(0, dict(program_sha256=board.source())); (PIECES / f'{stream}-{unit}.json').write_text(json.dumps(report.tidy(json.loads(json.dumps(rows, default=float)))))


MOMENTS = (.65, .75, .85)
def legs(moment):
    rows = []
    for t in (moment,):
        for name in ('model', 'program', 'program, later cut'):
            def go(**k):
                r = core.Rig(leg.THREE, machines=leg.machines({}), **k)
                if name != 'model': board.fit(r, defines=('SB_LATE_CUT',) if 'later' in name else ())
                try: return r.run(t + .45)
                finally: r.close()
            good = go(stop_at=t); r = go(faults=[replace(leg.FROZEN, t=t, joint=1)]); z = [scoring.score(r, good, joint=i, t0=t) for i in range(3)]
            rows.append(dict(board=name, t=t, frozen_beyond_mm=z[1]['beyond_healthy_mm'], healthy_beyond_mm=max(z[0]['beyond_healthy_mm'], z[2]['beyond_healthy_mm']), cut_ms=next((1e3 * (a - t) for a, _, w in r.log if a >= t and 'cut' in w), None), peak_v=r.peak_v, all_held=all(bool(x['held']) for x in z))); print(rows[-1], flush=True)
    PIECES.mkdir(parents=True, exist_ok=True); rows.insert(0, dict(program_sha256=board.source())); (PIECES / f'leg-{moment}.json').write_text(json.dumps(report.tidy(json.loads(json.dumps(rows, default=float)))))


def fresh(n):
    r = json.loads((PIECES / f'{n}.json').read_text()); assert r[0].get('program_sha256') == board.source(), f'{n}: made with another program'; return r[1:]


def gather():
    d = dict(what='compiled stop board program against the modelled board in the virtual joint', label='our simulation; drive: reproduced algorithm; board: our program compiled for this computer', joint_final=(bm.TOP / 'build/JOINT_READY').exists(), made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), cases=CASES,
             joint_sha256={str(p.relative_to(bm.TOP)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((bm.TOP / 'joint').rglob('*.py'))}, program_sha256=board.source())
    for s in N: d[s] = [r for u in range(N[s]) if (PIECES / f'{s}-{u}.json').exists() for r in fresh(f'{s}-{u}')]
    d['leg'] = [r for t in MOMENTS for r in fresh(f'leg-{t}')]; (HERE / 'results/injoint.json').write_text(json.dumps(d, indent=1) + '\n'); return d


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'piece': piece(a[1], int(a[2]))
    elif a[0] == 'leg': legs(float(a[1]))
    else: gather()
