"""Project-level needs with executable checks on their lineage and scope."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import re

from .records import ROOT, DOCS, check, compare, receipt, canonical

NEEDS = ROOT/'reve/reference/needs.tsv'
SCOPE = {
 'base':'Every drive needs these behaviors',
 'stage':'The stage determines voltage, current range and number of switching legs',
 'loaded':'Loaded joints need independent support and bounded retreat',
 'option':'Fit extra sensing only for jobs that use it',
 'system':'Coordinate what individual motors cannot decide alone',
}
COLUMNS = ('id topic scope requirements evidence finding direct local outside counterexample').split()


def obligations(text):
    section = text.split('\n## Trace register\n',1)[1].split('\n## ',1)[0]
    rows = {}
    for line in section.splitlines():
        if not re.match(r'^\| [A-Z]{3}\d+ ',line):
            continue
        key,kind,goal,cost,gates = [x.strip() for x in line.strip().strip('|').split('|')]
        check(len(kind)==1 and kind in 'OEGPDSMFH' and key not in rows,key)
        refs = gates.split(', ')
        check(all(re.fullmatch('V([1-9]|10)',r) for r in refs),gates)
        rows[key]=dict(kind=kind,goal=goal,cost=cost,gates=refs)
    check(len(rows)==21,'review the original requirement count')
    return rows


def validate(rows,register):
    reqs=set()
    gates=set()
    for i,r in enumerate(rows,1):
        check(list(r)==COLUMNS and all(x and x==x.strip() for x in r.values()),r)
        check(r['id']==f'E{i:02}' and r['scope'] in SCOPE, r['topic'])
        for key in r['requirements'].split():
            check(key in register, 'unknown requirement '+key)
            reqs.add(key)
            gates.update(register[key]['gates'])
        check(len(set(r['evidence'].split()))>=2,'source pair '+r['topic'])
        for ref in r['evidence'].split():
            path=(ROOT/ref).resolve()
            check(path.is_relative_to(ROOT) and str(path.relative_to(ROOT))==ref and
                  path.suffix=='.md' and path.is_file(), 'source '+ref)
        for key in COLUMNS[-5:]:
            check(len(r[key])>30 and r[key].endswith('.'),key+' '+r['topic'])
    check(reqs==set(register) and gates=={f'V{k}' for k in range(1,11)},'coverage')
    check(len(rows)>=29,'missing challenges')
    return rows


def load():
    reg=obligations((ROOT/'REQUIREMENTS.md').read_text())
    with NEEDS.open() as f:
        rows = list(csv.DictReader(f,delimiter='\t'))
    return validate(rows,reg),reg


def render(rows,reg):
    lines=['# What each job asks of the controller','',
        '**Build the timing, permission and measurement interfaces into the core. Let the mechanism choose the sensors.** A controller should explain what it can observe before offering a mode. A finger with a load cell can ask for pad force. A wheel with only a shaft encoder and winding current can ask for velocity or estimated motor torque. Both should get the same clock, limits, diagnostics and restart rules.','',
        '[Owner requirements and proposals](../../REQUIREMENTS.md#trace-register) · [Release gates](../../VERIFICATION.md#acceptance-matrix-for-the-next-run-and-later-qualification) · [Machine-readable map](../../reve/reference/needs.tsv) · [Consistency check](../../reve/lab/trace.py)','',
        'Read the findings as prior simulations or design inspections. Each action below is a Revision E proposal. The codes preserve the original requirements, including deferred items. A mapped test remains open until evidence meets the gate. No physical results appear here.','',
        'A gram-force (gf) equals 9.80665 millinewtons. A millisecond (ms) is one thousandth of a second. A microsecond (µs) is one millionth. The host is the robot computer. A veto is an independent way to remove permission. A stage is the circuit switching power to the motor. A lease is permission with an expiry time.','',
        '| Where | Questions |','|---|---|']
    for scope,title in SCOPE.items():
        links=', '.join('['+r['topic']+'](#'+r['id'].lower()+')' for r in rows if r['scope']==scope)
        lines.append(f'| {scope.capitalize()} | {links} |')
    for scope,title in SCOPE.items():
        lines.extend(['',f'## {title}'])
        for r in rows:
            if r['scope']!=scope:
                continue
            keys=r['requirements'].split()
            gate_ids=sorted({v for k in keys for v in reg[k]['gates']},key=lambda v:int(v[1:]))
            refs=r['evidence'].split()
            linked=' · '.join(f'[{Path(p).stem.replace("-"," ").replace("_"," ").title()}](../../{p})'
                              for p in refs)
            lines.extend(['',f'<a id="{r["id"].lower()}"></a>', '',
                f'### {r["id"]} · {r["topic"]}', '', r['finding'], '',
                '- **Observe.** '+r['direct'], '- **On the drive.** '+r['local'],
                '- **Elsewhere.** '+r['outside'], '- **Try to break it.** '+r['counterexample'],'',
                ' · '.join([', '.join(keys),', '.join(gate_ids),linked])])
    return '\n'.join(lines)+'\n'


def run(record=False):
    rows,registry=load()
    source_paths={p for r in rows for p in r['evidence'].split()}
    rendered=DOCS/'TRACE.md'
    compare(rendered, render(rows,registry),record)
    result=dict(challenges=len(rows), requirements=len(registry),
                original_register_sha256=sha256(canonical(registry).encode()).hexdigest(),
                documents=len(source_paths), scope={s:sum(r['scope']==s for r in rows) for s in SCOPE},
                status='mapping only, all release gates open')
    receipt('trace',[__file__, NEEDS, *source_paths],result,record,[rendered])
    print(len(rows),'challenges',len(source_paths),'sources',len(registry),'requirements')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(ap.parse_args().record)
