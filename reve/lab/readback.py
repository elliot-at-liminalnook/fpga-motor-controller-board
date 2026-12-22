"""Read the frozen baseline, local documents, source metadata and every E experiment receipt."""
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
import argparse
import io
import json
import re
from urllib.parse import unquote
from .records import BASE, DOCS, ROOT, EVIDENCE, check, digest
from . import sources,history_log
from .. import baseline


def files(receipts):
    declared={}
    outputs={}
    for name,r in receipts.items():
        check(r['baseline']==BASE and r['inputs'] and isinstance(r['outputs'],dict),name)
        for side in ('inputs','outputs'):
            for p,v in r[side].items():
                path=(ROOT/p).resolve()
                check(path.is_relative_to(ROOT) and str(path.relative_to(ROOT))==p,p)
                check(v==declared.setdefault(p,v),f'Conflicting hashes for {p} in {name}')
                if side=='outputs':
                    check(path.is_relative_to(EVIDENCE)or path.is_relative_to(DOCS),p)
                    outputs.setdefault(p,[]).append(name)
    mismatches=[k for k,v in sorted(declared.items())
                if not (ROOT/k).is_file() or digest(ROOT/k)!=v]
    check(not mismatches,'Changed evidence '+str(mismatches))
    return declared,outputs


def check_notes(folder=DOCS):
    count=0
    errors=[]
    for f in sorted(folder.glob('*.md')):
        for m in re.finditer(r'\[[^\]\n]*\]\(([^()\s]+)\)',f.read_text()):
            url=m[1].split('#',1)[0]
            if not url or '://'in url or url.startswith('mailto:'):continue
            target=(f.parent/unquote(url)).resolve()
            if not (target.is_relative_to(ROOT)and target.exists()):
                errors.append((f.name,url))
            count+=1
    check(not errors,'Missing note destinations '+str(errors))
    return count


def inventory(base=EVIDENCE):
    # Bind the receipt set itself, including sources and the earlier history.
    # A missing receipt and all of its files must not silently reduce coverage.
    return ''.join(f'{digest(p)}  reve/evidence/{p.name}\n' for p in sorted(base.glob('*.json')))


def validate(local=False,record_index=False):
    baseline.verify()
    docs={f.name:json.loads(f.read_bytes())for f in EVIDENCE.glob('*.json')}
    receipts={k:r for k,r in docs.items()if 'inputs'in r}
    history_log.validate(docs['past.json'])
    declared,out=files(receipts)
    snapshots={'anchor-stock.json','brush-stock.json','brake-config.json'}
    check(all(f'reve/evidence/{name}' in declared for name in snapshots),'Unreferenced snapshot')
    missing={p.name for p in EVIDENCE.iterdir() if str(p.relative_to(ROOT))not in out
             and p.name not in receipts and p.name not in snapshots and not p.name.endswith('-sources.json') and p.name!='past.json'}
    check(not missing,'Uncovered local evidence '+str(missing))
    counts=Counter()
    for k in sorted(docs):
        if k.endswith('-sources.json'):
            with redirect_stdout(io.StringIO()):
                records=sources.verify(k.removesuffix('-sources.json'),local=local)
            counts.update(z['type']for z in records['sources'].values())
    n=sum(counts.values())
    pinned=n-counts['web']
    index=EVIDENCE.parent/'receipts.sha256'
    expected=inventory()
    if record_index:
        index.write_text(expected)
    check(index.read_text()==expected,'Changed or missing receipt. Compare with the versioned index.')
    links=check_notes()
    print(len(receipts),'receipts,',len(declared),'distinct hashed inputs and outputs,',
          len(out),'declared outputs,',links,'local Markdown destinations')
    print(n,'source records,',counts['web'],'web entries without a file,',
          pinned,'pinned byte checks' if local else 'pinned files skipped (use --local)')
    print('Integrity and presence only. No simulation, engineering or release pass follows.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--local',action='store_true',help='verify all cached source hashes')
    cli.add_argument('--record-index',action='store_true',
                     help='update the versioned list after a reviewed change to coverage')
    validate(**vars(cli.parse_args()))
