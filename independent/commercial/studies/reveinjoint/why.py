"""Why did Revision E's monitor stop healthy machines? Each such run again with one thing changed. SPDX-License-Identifier: MIT

    RTIMEOUT=600 independent/commercial/bin/light python3 -B -m independent.commercial.studies.reveinjoint.why       from the repository root, some minutes. Writes results/why.json

Looked at after the scoring, on the scoring machines: an explanation, no score. No rule was changed."""
import json, time
from ...joint.cases import play, work
from . import adapter, run, table
CHANGES = ('as it was', 'resistance right', 'torque constant right', 'no reading noise')


def again(r, kind, change):
    make = run.equal('best')
    def d(m):
        c = m['joint']['config']
        if change == 'resistance right': c['r_err'] = 0.
        if change == 'torque constant right': c['kt_err'] = 0.
        return make(m) if change != 'no reading noise' else run.drive.best(m, noise=0.)
    w = run.Watch(d)
    if kind == 'stops': run.planned('confirmation', r['machine'], r['k'], w)
    else: play.run(work.JOBS[r['job']], [play.machine('confirmation', r['machine'], r['state'])], drive=w, near=work.NEAR.get(r['state']))
    return w.said[-1]['alarm'] if w.said else []


def main():
    out = []
    for kind in ('healthy', 'stops'):
        for r in table.load(kind)['rows']:
            if r['drive'] == 'best' and r['spoke']:
                j = play.machine('confirmation', r['machine'], r['state'])['joint']; out.append(dict(list=kind, machine=r['machine'], job=r['job'], state=r['state'], winding_c=j['winding_c'], believed_r_error=j['config']['r_err'], alarms={c: again(r, kind, c) for c in CHANGES})); print(out[-1], flush=True)
    (adapter.HERE / 'results/why.json').write_text(json.dumps(dict(made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), files=run.files(), rows=out), indent=1) + '\n')


if __name__ == '__main__': main()
