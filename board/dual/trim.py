"""Remove only KiCad-reported dangling router items on a clean routed copy.

Run python3 trim.py from board/dual in a scratch regeneration, after
layout.py and schematic.py. The original file is replaced only after
refill, DRC and schematic parity pass in the staging directory.
"""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import re


def dangling(board, refill):
    report = board.with_suffix('.json')
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--schematic-parity', '--severity-all',
                    *(['--refill-zones', '--save-board'] if refill else []),
                    '--format', 'json', '-o', str(report), str(board)], check=True)
    checks = json.loads(report.read_text())
    if checks['unconnected_items'] or checks['schematic_parity']:
        raise ValueError('connections or schematic differences, aborting cleanup')
    ids = set()
    for warning in checks['violations']:
        if (warning['type'] not in ('track_dangling', 'via_dangling')
                or warning['severity'] != 'warning' or len(warning['items']) != 1):
            raise ValueError(warning)
        item = warning['items'][0]
        print('dangling', item['description'], item['pos'])
        ids.add(item['uuid'])
    return ids


def trim(source):
    with tempfile.TemporaryDirectory(dir=source.parent.parent) as td:
        dest = Path(td) / source.name
        shutil.copy2(source.parent / "fp-lib-table", Path(td) / "fp-lib-table")
        for suffix in ('.kicad_pcb', '.kicad_sch', '.kicad_dru', '.kicad_pro'):
            shutil.copy2(source.with_suffix(suffix), dest.with_suffix(suffix))
        total = 0
        for _ in range(10):
            ids = dangling(dest, total>0)
            if not ids:
                if total:
                    dest.replace(source)
                return total
            # Restrict edits to complete top-level items in KiCad 10's
            # saved syntax. The CLI reparses and refills on every pass.
            removed = set()
            def prune(match):
                item = match[0]
                found = re.findall(r'\(uuid "([a-f0-9-]+)"\)', item)
                if len(found) != 1 or found[0] not in ids:
                    return item
                uid = found[0]
                if '(locked yes)' in item or uid in removed:
                    raise ValueError('locked or duplicate item ' + uid)
                removed.add(uid)
                return ''
            new = re.sub(r'^\t\((?:segment|via)\n(?:\t\t[^\n]*\n)+\t\)\n',
                         prune, dest.read_text(), flags=re.M)
            if ids != removed:
                raise ValueError('unmatched DRC item')
            total += len(removed)
            dest.write_text(new)
        raise ValueError('dangling chain too long')


if __name__ == '__main__':
    print('Removed', trim(Path(__file__).resolve().parent / 'kicad/dual.kicad_pcb'))
