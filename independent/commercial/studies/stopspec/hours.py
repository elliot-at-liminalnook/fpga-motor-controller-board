"""Hours for the stop board, added up from its blocks. ESTIMATE by judgment, for a beginner. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.stopspec.hours     (from independent/commercial. Reads hours.csv, writes hours.json)

One replacement costs 45% of the hours again (judgment) and happens with the chances in studies/schedule/params.csv: 0.3, 0.5, 0.8 for the logic board, 0.3, 0.55, 0.8 for the branch board.
Low, likely and high are plain sums. Real totals are unlikely to hit every low or every high at once.
"""
import csv, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; AGAIN = .45; CHANCE = {'logic': (.3, .5, .8), 'branch': (.3, .55, .8)}


def total():
    out = {}
    rows = list(csv.DictReader((HERE / 'hours.csv').read_text().splitlines()))
    for b in CHANCE:
        once = [sum(float(r[f'{k}_{x}']) for r in rows if r['board'] == b for k in ('design', 'bringup', 'test')) for x in ('low', 'likely', 'high')]
        out[b] = dict(blocks=sum(r['board'] == b for r in rows), first_board=once, with_expected_replacement=[round(h * (1 + AGAIN * q)) for h, q in zip(once, CHANCE[b])], average_with_replacement=round(sum(once) / 3 * (1 + AGAIN * sum(CHANCE[b]) / 3)))
    out['both'] = {k: [a + b for a, b in zip(out['logic'][k], out['branch'][k])] for k in ('first_board', 'with_expected_replacement')} | dict(average_with_replacement=sum(out[b]['average_with_replacement'] for b in CHANCE))
    return dict(label='estimate', **out)


if __name__ == '__main__': d = total(); (HERE / 'hours.json').write_text(json.dumps(d, indent=1) + '\n'); print(json.dumps(d))
