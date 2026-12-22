"""Exercise the saved, offline page in a disposable single-core Chromium profile."""
import argparse
import html
import json
import os
import re
import subprocess
import tempfile
import math
from ..controller import profile
from pathlib import Path
from .records import ROOT, DOCS, check

MARK='\nstartRevisionE();\n'
CLIENT=ROOT/'reve/review/check.js'


def exercise(page, width):
    check(page.count(MARK)==1,'report startup')
    after=MARK+CLIENT.read_text()+'\n'
    with tempfile.TemporaryDirectory() as tmp:
        fp=Path(tmp)/'page.html'
        # Chromium's window can clamp small requested widths. Use an exact CSS viewport.
        inner=html.escape(page.replace(MARK,after),quote=True)
        fp.write_text(f'<!doctype html><meta charset="utf-8"><body><pre id="outcome"></pre>'
                      f'<iframe width="{int(width)}" height="944" srcdoc="{inner}"></iframe>')
        cpu=max(os.sched_getaffinity(0))
        cmd=['taskset','-c',str(cpu),'chromium','--headless','--no-first-run',
             '--no-default-browser-check','--disable-background-networking','--disable-gpu',
             '--disable-component-update','--disable-extensions','--disable-sync',
             '--host-resolver-rules=MAP * ~NOTFOUND','--user-data-dir='+tmp+'/profile',
             f'--window-size={width},944','--dump-dom',fp.as_uri()]
        result=subprocess.run(cmd,capture_output=True,text=True,timeout=110)
        match=re.search(r'<pre id="outcome">(.*?)</pre>',result.stdout,re.S)
        check(result.returncode==0 and match,'browser check failed '+result.stderr[-650:])
        data=json.loads(html.unescape(match[1]))
        refs=data.pop('links')
        missing=[]
        for key in refs:
            target=(DOCS/key).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                missing.append(key)
        print(width,'px',len(data['pages']),'screens',data['views'],'views',
              data['graphs'],'graphs',data['points'],'calculator cases',len(refs),'local references')
        check(data['width']==width and not data['errors']and len(data['pages'])==13 and
              data['views']>400 and len(refs)>300, str(data))
        check(not missing,'missing links '+str(missing))
        # Check user-input round trips with the deployed standard-library reader.
        parsed=[]
        for entry in data.pop('personal'):
            motor=profile.read_custom(entry['raw'])
            parsed.append(motor)
            duty=profile.Duty(**entry['demand'])
            tokens=entry['command'].split()
            check(tokens[:7]==['python3','-Bm','reve.controller.review','--custom','motor.json','--task',entry['job']]
                  and tokens[7]=='--point' and tokens[-1]=='--json' and len(tokens)==14
                  and profile.Duty(*map(float,tokens[8:13]))==duty,'planner handoff')
            reference=profile.demand(motor,duty)
            result=entry['z']
            check(result.keys()==reference.keys() and
                  all(math.isclose(v,result[k],rel_tol=2e-12,abs_tol=1e-11)
                      for k,v in reference.items()),'custom calculation diverges')
        check(len(parsed)==7 and {q.drive for q in parsed}==set(profile.PORTS)
              and parsed[4].phase and parsed[4].Nm_A and parsed[4].L_uH
              and parsed[5].Nm_A and parsed[5].L_uH is None and
              not parsed[6].phase and parsed[6].Nm_A is None,'custom motor type or range')
        print('Custom inputs matched across',len(parsed),'round trips')
        return data


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width',type=int,nargs='+',default=(390,1376))
    page=(DOCS/'index.html').read_text()
    for x in p.parse_args().width:
        exercise(page,x)


if __name__=='__main__':
    main()
