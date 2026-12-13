"""Post-route logic and independent multiplier accounting. No board-level timing claim."""
import json,subprocess,tempfile
from pathlib import Path
from cases import ROOT,check
import sys

def inspect(folder,i):
    with tempfile.TemporaryDirectory() as tmp:
        for name,src in [('timing.json','timing'),('tang25k_pnr.json','placed')]:
            Path(tmp,name).symlink_to((folder/f'{src}{i}.json').resolve())
        cmd=[Path.home()/'.local/opt/fpga-tools/venv/bin/python',ROOT.parent/'fpga/dual/pnr_facts.py',
             tmp,'GW5A-25A','MBGA121N','C1/I0','50','900']
        facts=json.loads(subprocess.check_output(cmd))
    t=facts['table']
    c=facts['calib']
    check(c['pieces']>=10 and not c['differ'] and not c['unfollowed'],'wire calibration')
    dsp=[]
    for d in facts['dsp'].values():
        check(d['inputs']==d['outputs']==45 and not d['odd'],'path topology')
        check(all(v=='BYPASS' for k,v in d['params'].items() if k.endswith('_CLK')),'mult config')
        dsp.append((t['clk_q_ps']+d['in_ps']+t['mult_ps']+d['out_ps']+t['setup_ps'])/1000)
    check(len(dsp)==2 and max(dsp)*43.2<1000,'multiplier delay')
    raw=json.loads((folder/f'timing{i}.json').read_text())
    clk,=raw['fmax'].values()
    check(clk['achieved']>=43.2,'logic clock')
    util={k:v for k,v in raw['utilization'].items() if v['used']}
    warnings=[s for s in (folder/f'route{i}.log').read_text().splitlines() if s.startswith('Warning:')]
    return dict(achieved_MHz=clk['achieved'],multiplier_ns=dsp,calibrated_routes=c['pieces'],
                utilization=util,warnings=warnings)

if __name__=='__main__':
    variants={'--wide':(1,),'--precision':(0,),'--both':(0,1)}
    selected=variants[sys.argv[2] if len(sys.argv)>2 else '--both']
    print(json.dumps({('P','H')[i]:inspect(Path(sys.argv[1]),i) for i in selected},indent=2))
