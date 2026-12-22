"""Refresh our copy of the patched-firmware results. Run it again whenever firmware/results changes.

From independent/commercial:  bin/light python3 -B -m studies.needs.copy_patched
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROM = [HERE.parents[1] / f'firmware/results/{n}.jsonl' for n in ('function', 'more')]
NOTE = {'copied_from': 'firmware/results/function.jsonl, then more.jsonl', 'note': 'vendor firmware with our patches, executed in the vendor emulator'}


def fresh():
    return json.dumps(NOTE) + '\n' + ''.join(p.read_text() for p in FROM)


if __name__ == '__main__':
    (HERE / 'patched.jsonl').write_text(fresh())
