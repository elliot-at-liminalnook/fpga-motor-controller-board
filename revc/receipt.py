"""Bind the observed serial check results to a reviewed code and evidence snapshot.

A successful run reproduces outcomes. It never clears an engineering failure.
This tool does not invoke the simulations or claim that a log authenticates itself.
"""
import argparse
import csv
from datetime import datetime
import json
import re
import subprocess as sp

from . import check
from .held import ROOT,WORK,EVIDENCE,need,digest,data_hash,canonical
from .baseline import tab,save

META = EVIDENCE/'study-replay.json'
TABLE = EVIDENCE/'study-replay.csv'
DONE = 'All recorded outcomes reproduced. Unresolved engineering findings remain on hold.'


def parse(content):
    lines = content.splitlines()
    need(lines and re.fullmatch('[a-f0-9]{40}',lines[0]),'No log revision')
    units,rows,count,command,started = [],[],None,None,None
    done = unit_ok = False
    for line in lines[1:]:
        if line.startswith('>> '):
            need(not command and not started and not done,'Unfinished command')
            command = line[3:]
        elif line.startswith('Started '):
            match = re.fullmatch(r'Started (\d+) of (\d+) (\S+)',line)
            need(match and command and not started,'Missing command')
            number,total,started = match.groups()
            when = datetime.fromisoformat(started)
            need(when.utcoffset() is not None and when.utcoffset().total_seconds()==0.,'Missing UTC')
            count = count or int(total)
            need(count==int(total) and int(number)==len(rows)+1,'Skipped or repeated entry')
        elif re.match(r'Reproduced \d+ in ',line):
            match = re.fullmatch(r'Reproduced (\d+) in (\d+(?:\.\d+)?) s',line)
            need(started and command and match and int(match[1])==len(rows)+1,'Missing outcome')
            rows.append((command,started,float(match[2])))
            started = command = None
        elif line.startswith('Ran ') and command==check.COMMANDS[0]:
            match = re.fullmatch(r'Ran (\d+) tests in [\d.]+s',line)
            need(match and int(match[1])>0,'No unit-test total')
            units.append(int(match[1]))
        elif line.startswith('OK') and command==check.COMMANDS[0]:
            need(line=='OK' and units and not unit_ok,'Skipped tests')
            unit_ok = True
        elif line.startswith(('Final exit','Failed ','FAILED','Traceback (most recent call last)')):
            need(line=='Final exit 0','Incomplete check or failed execution')
        elif line==DONE:
            need(not done and not command and count==len(rows),'Premature finish')
            done = True
    need(done and not command and count==len(rows) and len({k[0] for k in rows})==count,
         'No clean completion')
    need(len(units)==int(unit_ok)==int(any(k[0]==check.COMMANDS[0] for k in rows)),'Unit count')
    return lines[0],rows,units


def files():
    def included(p):
        return p.suffix!='.md' and p not in (META,TABLE)
    names = sp.check_output(['git','ls-files','-z','--','revc','docs/rev-c'],cwd=ROOT).decode().split('\0')
    return {name:digest(ROOT/name) for name in names if name and included(ROOT/name)}


def summary(logs):
    need(len(logs)==len(set(logs)),'Repeated logs')
    last = None
    outcome,stages = {},[]
    allowed = set(check.COMMANDS)
    need(len(allowed)==len(check.COMMANDS),'Duplicate command definition')
    for log in logs:
        revision,rows,units = parse(log.read_text())
        for cmd,start,seconds in rows:
            need(cmd in allowed,'Retired or missing command '+cmd)
            when = datetime.fromisoformat(start)
            need(last is None or when>=last,'Run order')
            last = when
            outcome[cmd] = (log.name,revision,start,seconds)
        stages.append(dict(log=log.name,revision=revision,sha256=digest(log),
            start_utc=rows[0][1],tests=units,commands=len(rows),seconds=round(sum(r[2] for r in rows),2)))
    need(allowed==set(outcome),'Missing command results '+str(sorted(allowed-set(outcome))))
    return stages,[dict(index=i,command=cmd,log=outcome[cmd][0],revision=outcome[cmd][1],
               start_utc=outcome[cmd][2],elapsed_s=outcome[cmd][3],outcome='reproduced')
               for i,cmd in enumerate(check.COMMANDS,1)]


def verify(logs=(),record=False):
    if logs:
        paths = [WORK/x for x in logs]
        need(all(p.parent==WORK and p.suffix=='.log' for p in paths),'Use direct log names')
        stages,rows = summary(paths)
        body = tab(rows)
        data = dict(stages=stages,commands=len(rows),table=data_hash(body.encode()),files=files())
        need(all(path.is_file() for path in paths),'Lost replay logs')
        save(TABLE,body,record)
        save(META,canonical(data),record)
    else:
        need(not record,'Supply reviewed logs to record a replay')
    note = json.loads(META.read_text())
    need(note['files']==files() and note['table']==digest(TABLE),'Run inputs or output changed')
    with TABLE.open() as fp:rows = list(csv.DictReader(fp))
    need(note['commands']==len(check.COMMANDS) and [x['command'] for x in rows]==check.COMMANDS
         and all(x['outcome']=='reproduced' for x in rows),'Command coverage changed')
    print(len(rows),'outcomes and',len(note['files']),'repository files match the study receipt')


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('logs',nargs='*')
    verify(**vars(ap.parse_args()))
