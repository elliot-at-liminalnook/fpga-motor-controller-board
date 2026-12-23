"""Why did Revision E's monitor stop healthy machines? Each such run again with one thing changed. SPDX-License-Identifier: MIT

    RTIMEOUT=300 independent/commercial/bin/light python3 -B -m independent.commercial.studies.reveinjoint.why       from the repository root, about 2 minutes. Writes results/why.json

Looked at after the scoring, on the scoring machines: an explanation, no score. No rule was changed."""
import json, time
from ...joint.cases import play, work
from . import adapter, run, table
CHANGES = ('as it was', 'resistance right', 'torque constant right', 'no reading noise')


def again(unit, job, state, change):
    make = run.equal('best')
    def d(m):
        c = m['joint']['config']
        if change == 'resistance right': c['r_err'] = 0.
        if change == 'torque constant right': c['kt_err'] = 0.
        return make(m) if change != 'no reading noise' else run.drive.best(m, noise=0.)
    w = run.Watch(d); play.run(work.JOBS[job], [play.machine('confirmation', unit, state)], drive=w, near=work.NEAR.get(state)); return w.said[-1]['alarm'] if w.said else []


def main():
    out = []
    for r in table.load('healthy')['rows']:
        if r['drive'] == 'best' and r['spoke']:
            j = play.machine('confirmation', r['machine'], r['state'])['joint']; out.append(dict(machine=r['machine'], job=r['job'], state=r['state'], winding_c=j['winding_c'], believed_r_error=j['config']['r_err'], alarms={c: again(r['machine'], r['job'], r['state'], c) for c in CHANGES})); print(out[-1], flush=True)
    (adapter.HERE / 'results/why.json').write_text(json.dumps(dict(made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), files=run.files(), rows=out), indent=1) + '\n')


if __name__ == '__main__': main()
