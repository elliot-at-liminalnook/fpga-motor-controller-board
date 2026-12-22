"""The image from the vendor build system against the development image used for the study. SPDX-License-Identifier: Apache-2.0

  python3 -B studies/watchdog/clean_check.py      (from independent/commercial) -> results/clean_check.json
"""
import json,subprocess,pathlib,sys
B=pathlib.Path('build/watchdog'); W=str(B/'emu-target/release/wd'); R=pathlib.Path('studies/watchdog/results')
img={'quick':(B/'watchdog.elf',json.load(open(R/'build.json'))['g_ext_watchdog']),'clean':(B/'clean.elf',json.load(open(R/'clean_30ms.json'))['g_ext_watchdog'])}
jobs=[('c1','stuck',c,.5,0,.004,1,4) for c in ('main loop, interrupts off','control interrupt','core lockup','hard fault','assertion','clock')]+[('c1','stuck','control interrupt disabled',.5,0,.15,1,1),('c1','restart'),('c1','update'),('c1','save',1,24.47),('x1','save',0,24.47),('c1','nuisance',2),('c1','nuisance',4),('x1','timing')]
out={'command':'python3 -B studies/watchdog/clean_check.py','rows':[]}
for j in jobs:
    r={}
    for n,(e,a) in img.items():
        p=subprocess.run(['bin/light',W,str(e),j[0],'30000',f'{a:x}',*map(str,j[1:])],text=True,capture_output=True); r[n]=[json.loads(l) for l in p.stdout.splitlines()] if p.returncode==0 else p.stderr[-300:]
    out['rows'].append({'job':j,**r})
    if j[1]=='stuck': print(j[2],[[x['off_us'] for x in r[n]] for n in img])
    elif j[1]=='timing': print([[x['isr_cycles']['max'] for x in r[n] if 'isr_cycles' in x] for n in img])
    else: print(j,*(json.dumps(r[n][0]) for n in img),sep='\n')
(R/'clean_check.json').write_text(json.dumps(out)+'\n')
