"""Bind the observed serial check results to a reviewed code and evidence snapshot.

A successful run reproduces outcomes. It never clears an engineering failure.
This tool does not invoke the simulations or claim that a log authenticates itself.
"""
import argparse
import ast
import csv
from datetime import datetime
import json
import math
import re
import subprocess as sp

from . import check
from .held import ROOT,WORK,EVIDENCE,need,digest,data_hash,canonical
from .baseline import tab,save

META = EVIDENCE/'study-replay.json'
TABLE = EVIDENCE/'study-replay.csv'
TRANSCRIPT = EVIDENCE/'study-output.txt'
FROZEN = '85b6ae50ac738fc63d0069875225cc1e16c5317b'
HELD_PATHS = ('board','fpga','revb','docs/rev-b')
MARKER = '==== Check log '
DONE = 'All recorded outcomes reproduced. Unresolved engineering findings remain on hold.'


def parse(content):
    lines = content.splitlines()
    need(lines and re.fullmatch('[a-f0-9]{40}',lines[0]),'No log revision')
    units,rows,count,command,started = [],[],None,None,None
    done = unit_ok = False
    for line in lines[1:]:
        need(not done or not line.strip() or line=='Final exit 0','Extra output after summary')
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
            need(math.isfinite(float(match[2])),'Non-finite duration')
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


def runner(text):
    """Separate append-only command inventory from the code that ran each command."""
    doc=ast.parse(text)
    key,=[k for k in doc.body if isinstance(k,ast.Assign) and len(k.targets)==1 and
          isinstance(k.targets[0],ast.Name) and k.targets[0].id=='COMMANDS']
    lines=ast.literal_eval(key.value)
    need(type(lines) is list and len(lines)==len(set(lines)) and all(type(v) is str for v in lines),
         'Invalid replay inventory')
    doc.body.remove(key)
    return lines,ast.dump(doc)


def compatibility(old,now,ran):
    before,body=runner(old)
    after,current=runner(now)
    need(body==current and before==after[:len(before)],'Runner changed beyond an append')
    need(set(ran)<=set(before),'Command absent from declared source')
    return len(before)


def history(logs,rows):
    return revision_history(((p.name,digest(p),p.read_text()) for p in logs),rows)


def late_changes(names):
    """Only the receipt and its two entry documents can follow the final check."""
    exempt={str(p.relative_to(ROOT)) for p in (META,TABLE,TRANSCRIPT)}
    exempt.update(('revc/README.md','revc/HANDOVER.md'))
    return sorted(set(names)-exempt)


def revision_history(entries,rows):
    """Catch changes to old simulation inputs when using incremental logs.

    Documentation, reviewer code, receipts and the append-only runner have
    their own rechecks. Refuse to carry other changed sources or data across.
    A new dependency or dynamically selected file still needs manual review.
    """
    current=(ROOT/'revc/check.py').read_text()
    tracked=(
        ('revc/assessment.py','revc.assessment'),
        ('revc/evidence/assessment.json','revc.assessment'),
        ('revc/view_probe.py','revc.view_probe'),
        ('revc/view/','revc.review --require-traces'),
        ('revc/evidence/review.json','revc.review --require-traces'),
        ('docs/rev-c/review.html','revc.review --require-traces'),
        ('revc/studio/','revc.studio'),
        ('revc/studio.py','revc.studio'),
        ('revc/studio_probe.py','revc.studio_probe'),
        ('revc/evidence/studio.json','revc.studio'),
        ('docs/rev-c/decision.html','revc.studio'),
        ('revc/book/','revc.book'),
        ('revc/book.py','revc.book'),
        ('revc/book_probe.py','revc.book_probe'),
        ('revc/evidence/book.json','revc.book'),
        ('docs/rev-c/index.html','revc.book'),
        ('revc/test/test_book.py',check.COMMANDS[0]),
        ('revc/test/test_studio.py',check.COMMANDS[0]),
        ('revc/test/test_receipt.py',check.COMMANDS[0]))
    owners={k['command']:k['revision'] for k in rows}
    def git(*args):
        return sp.check_output(['git',*args],cwd=ROOT,text=True)
    def changed(rev):
        return {p for p in git('diff','--name-only','--no-renames','--diff-filter=MDT',rev,
              '--','revc','docs/rev-c').splitlines() if not p.endswith('.md') and
              p not in ('revc/check.py','revc/receipt.py','revc/evidence/study-replay.csv',
                        'revc/evidence/study-replay.json','revc/evidence/study-output.txt')}
    stages=[]
    altered={}
    previous=FROZEN
    for name,_,content in entries:
        revision,commands,_=parse(content)
        git('merge-base','--is-ancestor',previous,revision)
        previous=revision
        need(not git('diff','--name-only',FROZEN,revision,'--',*HELD_PATHS),'Frozen design changed at '+revision)
        count=compatibility(git('show',revision+':revc/check.py'),current,[k[0] for k in commands])
        altered[revision]=changed(revision)
        stages.append(dict(log=name,revision=revision,commands_at_revision=count,
                           reviewer_changes=sorted(altered[revision])))
    git('merge-base','--is-ancestor',previous,'HEAD')
    need(not git('diff','--name-only',FROZEN,'--',*HELD_PATHS),'Held files differ from the checkpoint')
    changes=git('diff','--name-only','--no-renames',previous,'--','revc','docs/rev-c').splitlines()
    changes.extend(git('ls-files','--others','--exclude-standard','--','revc','docs/rev-c').splitlines())
    later=late_changes(changes)
    need(not later,'Changes after last replay '+repr(later[:3]))
    # A later addition to the test suite or chapter inventory must also run.
    for cmd,scope in ((check.COMMANDS[0],('revc/test','revc/receipt.py')),
                      ('revc.book',('docs/rev-c','revc/book','revc/book.py','revc/book_probe.py')),
                      ('revc.assessment',('revc/assessment.py','docs/rev-c/COVERAGE.md'))):
        need(not git('diff','--name-only','--no-renames',owners[cmd],'--',*scope),
             'Rerun after final source changes '+cmd)
    for rev,changes in altered.items():
        for name in changes:
            links=[cmd for path,cmd in tracked if name==path or path.endswith('/') and name.startswith(path)]
            need(len(links)==1 and links[0] in owners,'Changed simulation or unrecognized dependency '+name)
            last=owners[links[0]]
            need(name not in altered[last] and git('ls-tree','-r','--name-only',last,'--',name).strip()==name,
                 'Missing final replay after changing '+name)
    return stages


def files():
    def included(p):
        return p not in (META,TABLE,TRANSCRIPT,ROOT/'revc/README.md',ROOT/'revc/HANDOVER.md')
    names = sp.check_output(['git','ls-files','-z','--','revc','docs/rev-c'],cwd=ROOT).decode().split('\0')
    return {name:digest(ROOT/name) for name in names if name and included(ROOT/name)}


def clean(content):
    """Remove local output directories and trailing spaces only."""
    text='\n'.join(s.rstrip() for s in content.replace(str(WORK)+'/','revc/out/').splitlines())+'\n'
    need(MARKER not in text and not re.search(r'/(home|tmp|var|root|usr)/',text),
         'Review path or reserved marker in transcript')
    return text


def transcript(logs):
    pieces=[]
    for log in logs:
        need(re.fullmatch(r'[A-Za-z0-9_.-]+\.log',log.name),'Unexpected log name')
        text=log.read_text()
        sanitized=clean(text)
        need(parse(text)==parse(sanitized),'Cleaning changed result')
        pieces.append(MARKER+log.name+' '+digest(log)+'\n'+sanitized)
    return ''.join(pieces)


def unpack(text):
    header,*parts=text.split(MARKER)
    need(not header and parts,'Invalid transcript')
    for item in parts:
        key,_,body=item.partition('\n')
        match=re.fullmatch(r'([A-Za-z0-9_.-]+\.log) ([a-f0-9]{64})',key)
        need(match and body==clean(body),'Invalid transcript header or bytes')
        yield match[1],match[2],body


def summary(logs):
    return report((path.name,digest(path),path.read_text()) for path in logs)


def report(entries):
    names=set()
    last = None
    outcome,stages = {},[]
    allowed = set(check.COMMANDS)
    need(len(allowed)==len(check.COMMANDS),'Duplicate command definition')
    for name,fingerprint,content in entries:
        need(name not in names,'Repeated logs')
        names.add(name)
        revision,rows,units = parse(content)
        for cmd,start,seconds in rows:
            need(cmd in allowed,'Retired or missing command '+cmd)
            when = datetime.fromisoformat(start)
            # Starts omit fractional seconds. Durations round to 0.01 s.
            if last is not None:
                prior,elapsed=last
                need(when>=prior and (when-prior).total_seconds()+1.005>=elapsed,'Run order or overlap')
            last = (when,seconds)
            outcome[cmd] = (name,revision,start,seconds)
        stages.append(dict(log=name,revision=revision,sha256=fingerprint,
            start_utc=rows[0][1],tests=units,commands=len(rows),seconds=round(sum(r[2] for r in rows),2)))
    need(allowed==set(outcome),'Missing command results '+str(sorted(allowed-set(outcome))))
    return stages,[dict(index=i,command=cmd,log=outcome[cmd][0],revision=outcome[cmd][1],
               start_utc=outcome[cmd][2],elapsed_s=outcome[cmd][3],outcome='reproduced')
               for i,cmd in enumerate(check.COMMANDS,1)]


def verify(logs=(),record=False,check_history=False):
    if logs:
        paths = [WORK/x for x in logs]
        need(all(p.parent==WORK and p.suffix=='.log' for p in paths),'Use direct log names')
        stages,rows = summary(paths)
        body = tab(rows)
        text = transcript(paths)
        need(report(unpack(text))==(stages,rows),'Transcript changed before save')
        data = dict(stages=stages,history=history(paths,rows),commands=len(rows),
                    transcript=data_hash(text.encode()),
                    table=data_hash(body.encode()),files=files())
        need(all(path.is_file() for path in paths),'Lost replay logs')
        save(TRANSCRIPT,text,record)
        save(TABLE,body,record)
        save(META,canonical(data),record)
    else:
        need(not record,'Supply reviewed logs to record a replay')
    note = json.loads(META.read_text())
    need(note['files']==files() and note['table']==digest(TABLE),'Run inputs or output changed')
    need(note['transcript']==digest(TRANSCRIPT),'Recorded transcript changed')
    observed,results=report(unpack(TRANSCRIPT.read_text()))
    order=[(x['log'],x['revision']) for x in observed]
    need(observed==note['stages'] and tab(results)==TABLE.read_text() and
         order==[(x['log'],x['revision']) for x in note['history']],'Transcript disagrees with summary')
    if check_history:
        derived=revision_history(unpack(TRANSCRIPT.read_text()),results)
        need(derived==note['history'],'Repository history disagrees with the transcript')
        print(len(derived),'log revisions checked against Git and the frozen designs at',FROZEN[:7])
    with TABLE.open() as fp:rows = list(csv.DictReader(fp))
    need(note['commands']==len(check.COMMANDS) and [x['command'] for x in rows]==check.COMMANDS
         and all(x['outcome']=='reproduced' for x in rows),'Command coverage changed')
    print(len(rows),'outcomes and',len(note['files']),'repository files match the study receipt')


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--history',dest='check_history',action='store_true',
                    help='Recheck the committed transcript against full Git history without the original logs.')
    ap.add_argument('logs',nargs='*')
    verify(**vars(ap.parse_args()))
