"""Can the moteus source files produce what a board maker needs? Export Gerbers, drills and placement from copies with kicad-cli and run DRC.
Writes export.json. Nothing is sent anywhere. Usage (from independent/commercial): bin/light python3 -B -m studies.buildopen.export"""
import collections,json,shutil,subprocess
from .geom import HERE,HW,WORK
def run(*a): return subprocess.run(['kicad-cli','pcb',*map(str,a)],capture_output=True,text=True,check=True)
def main():
    out={'kicad':subprocess.run(['kicad-cli','version'],capture_output=True,text=True).stdout.strip()}
    for b in ('c1','r5','x1'):
        n=f'moteus_{b}'; d=WORK/f'export-{b}'; shutil.rmtree(d,ignore_errors=True); (d/'fab').mkdir(parents=True)
        for e in ('kicad_pcb','kicad_pro'): shutil.copyfile(HW/b/f'{n}.{e}',d/f'{n}.{e}')
        p=d/f'{n}.kicad_pcb'
        run('export','gerbers','-o',f"{d/'fab'}/",p); run('export','drill','-o',f"{d/'fab'}/",p); run('export','pos','--format','csv','--units','mm','-o',d/'fab/pos.csv',p)
        run('drc','--severity-all','--format','json','-o',d/'drc.json',p); r=json.loads((d/'drc.json').read_text())
        err=[v for v in r['violations'] if v['severity']=='error']; kelvin=('SXX_','SPX_')
        out[n]=dict(files=len(list((d/'fab').iterdir())),placement_rows=len((d/'fab/pos.csv').read_text().splitlines())-1,unconnected=len(r['unconnected_items']),
            errors=dict(collections.Counter(v['type'] for v in err)),
            electrical_errors=sum(v['type'] in ('shorting_items','clearance','hole_clearance') for v in err),
            electrical_errors_at_current_sense_ties=sum(v['type'] in ('shorting_items','clearance','hole_clearance') and any(k in i['description'] or ' of NT' in i['description'] for i in v['items'] for k in kelvin) for v in err))
        print(n,out[n])
    (HERE/'export.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__': main()
