"""Which frequencies of current noise hurt? moteus at 10 and 21 mA RMS per phase with the slow noise's corner moved, settings unchanged.
SPDX-License-Identifier: MIT. Exploratory, on development units: the settings were searched for a 100 Hz corner only. From the repository root, PYTHONPATH=. :
bin/light python3 -B -m independent.commercial.studies.showdown.corner"""
import json
from independent.commercial.studies.showdown import show as S, tune as U

if __name__ == '__main__':
    c = U.load(); rows = []
    for code in (1., 2.1):
        for hz in (3, 30, 100, 300, 1000, 3000):
            n = ok = 0
            for f in S.FINGERS:
                for j in U.BARE:
                    law = c[json.dumps(['moteus', ['slow', code], .25, f, j + '@bare'])]['law']
                    for i in range(100, 115): job, k = U.bare(j + '@bare', i); ok += S.trial('moteus', f, 'development', k, job, law, .25, dict(slow=code), slow_hz=hz)[0]; n += 1
            rows.append(dict(ma=round(1e3 * code * S.APC['moteus'], 1), corner_hz=hz, passed=int(ok), of=n)); print(rows[-1], flush=True)
    (S.HERE / 'corner.json').write_text(json.dumps(dict(label='vendor code executed on our simulated fingers; development units; bare wall, 0.25 ms loop', rows=rows), indent=1) + '\n')
