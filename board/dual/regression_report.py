"""Audit recorded make check results without executing any commands in the bundle."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import re
import shlex


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def report(folder, source):
    plan = json.loads((folder/'plan.json').read_text())
    rev = plan['revision']
    require(re.fullmatch('[a-f0-9]{40}', rev), 'missing commit')
    require(digest(source/'Makefile') == plan['makefile_sha256'], 'different Makefile')
    status = (folder/'make.rc').read_text().strip()
    rows = [json.loads(s) for s in (folder/'results.jsonl').read_text().splitlines()]
    require(len(rows) == len(plan['commands']) and rows, 'incomplete run')
    seen = set()
    lines = []
    counts = Counter()
    stopped = False
    for i, (row, command) in enumerate(zip(rows, plan['commands']), 1):
        name = row['test']
        require(command[-1] == name and command[:-1] in (['python3'], ['python3','-I']), name)
        path = source/name
        require(path.resolve().is_relative_to(source.resolve()) and path.is_file(), name)
        require(name not in seen and re.fullmatch(r'[\w./-]+\.py', name), name)
        seen.add(name)
        log = f"{i:03d}-{name.replace('/', '-')}.txt"
        require(row['log'] == log and digest(folder/log) == row['sha256'], log)
        kind = row['kind']
        require(kind in ('make check','independent'), kind)
        if kind == 'independent':
            stopped = True
        else:
            require(not stopped, 'successive make sessions cannot count as one')
        with (folder/log).open() as stream:
            header = stream.readline().strip()
        require(header.startswith(rev+' ') and header.endswith(' '+kind+' '+shlex.join(command)), log)
        failed = row['rc'] != 0
        require(row['seconds'] >= 0, log)
        if failed:
            stopped = True
        counts[kind, failed] += 1
        lines.append(f"| [{name}]({log}) | {kind} | {row['rc']} | {row['seconds']:.2f} |")
    if status == '0':
        require(not stopped, 'success claimed with missing or failed checks')
        with (folder/'make.txt').open() as stream:
            last = ''
            for line in stream:
                if line.strip():
                    last = line.strip()
        require(last == 'All checks passed.', 'missing final success marker')
    summary = [
        '# Regression record',
        '',
        f"**make check {'passed' if status == '0' else 'incomplete or failed'}** at `{rev}`.",
        'Exit status is recorded in [make.rc](make.rc). See the [complete make output](make.txt).',
        'A zero exit means the script completed its own checks. Some tests deliberately reproduce',
        'unsafe results. Release holds in the owner review remain in force.',
        '',
    ]
    for kind in ('make check','independent'):
        n = counts[kind,False] + counts[kind,True]
        summary.append(f"- {kind} command count {n}, nonzero exits {counts[kind,True]}.")
    summary.extend([
        '',
        'Independent commands after a stop cannot turn a failed run into a pass.',
        'Logs replace local workspace paths with placeholders.',
        'Durations include any wait for the next script banner.',
        '',
        '| Check and output | Invocation | Exit | Seconds |',
        '|---|---|---:|---:|',
    ])
    return '\n'.join(summary+lines)+'\n'


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('folder', type=Path)
    cli.add_argument('source', type=Path)
    a = cli.parse_args()
    print(report(a.folder, a.source), end='')
