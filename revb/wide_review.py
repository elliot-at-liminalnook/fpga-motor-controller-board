"""Review all attempted seeds. Preserve failed calibration as an explicit hold."""
import csv,json,sys
from pathlib import Path
from timing import inspect
from cases import check

def run(base,axis):
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('seed achieved_MHz calibration_segments warnings result'.split())
    for seed in (2,1,3,4,5):
        folder=base if seed==2 else base/f'seed{seed}'
        log=(folder/f'route{axis}.log').read_text()
        warnings=sum(r.startswith('Warning:') for r in log.splitlines())
        if 'Program finished normally' not in log:
            w.writerow([seed,'','',warnings,'route failed'])
            continue
        raw=json.loads((folder/f'timing{axis}.json').read_text())
        count=sum(seg['type']=='routing' for p in raw['critical_paths'] for seg in p['path'])
        clk,=raw['fmax'].values()
        try:
            report=inspect(folder,axis)
        except AssertionError as exc:
            status=str(exc)
        else:
            check(count==report['calibrated_routes'],'coverage')
            status='passed'
        w.writerow([seed,clk['achieved'],count,warnings,status])

if __name__=='__main__':run(Path(sys.argv[1]),0 if sys.argv[2:]==['--precision'] else 1)
