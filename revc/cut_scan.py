"""Which instant of a loaded move needs the most room after a cut?"""
import argparse
import csv
from dataclasses import dataclass,replace
from functools import lru_cache
import math
import subprocess as sp
from . import flex_arm as f,arm_loss as loss,native
from .held import HERE,EVIDENCE,need,digest,data_hash
from .baseline import rounded

FIELDS=('at_ms step_us window_ms hand_motion_mm peak_after_ms hand_drop_mm hand_rise_mm '
        'H_motion_deg arm_motion_deg work_J late_rad_s balance_J stored_J crack_J').split()
FIELDS+=[name+'_'+key for name in f.BRANCHES for key in ('Nm','rpm','heat_J')]
STATE=[name+'_'+key for name in (*f.arm.AXES,*f.BRANCHES) for key in ('q','w')]
STIMULI=('standard','standard_light')
MODES=dict(both={},late=dict(feed_delay=11.),failed=dict(failed=3),
           severed=dict(snapped=3),severed_late=dict(snapped=3,feed_delay=11.),
           spare_failed=dict(failed=12),slow=dict(timing='slow'))


def native_tool():
    return native.compile_native('cut_scan',HERE/'plant/cut_scan.cpp',
                [HERE/k for k in ('plant/flex_arm.hpp',*f.arm.MECHANICS)],extra=('-ffp-contract=off',))


def read(stem):
    def num(v):
        try:return float(v)
        except ValueError:return v
    with (EVIDENCE/(stem+'.csv')).open() as fi:
        return [{k:num(v) for k,v in r.items()} for r in csv.DictReader(fi)]


@lru_cache(maxsize=128)
def geometry(item):
    # Start the clock over on the cut. Keep the original motion, springs
    # and rotor moment of inertia. Neither command nor sensors run here.
    code=item.line().split()
    data=code[1:8]+['0',str(item.snapped)]+[str(x) for j in range(4) for x in item.shaft(j)]
    return ' '.join(data)


@dataclass(frozen=True)
class Sample:
    design:f.Run
    state:dict
    step:int=4
    window:int=120

    def line(self):
        t=self.design
        must=(self.step in (1,2,4,5,10) and 1<=self.window<=300 and t.cut>=240 and
              12.<=self.state['ms']<=400. and self.state['case'].split()[0]==self.state['case']
              and all(math.isfinite(self.state[k]) for k in STATE))
        need(must,'Unsupported cut state')
        coords=' '.join(str(self.state[k]) for k in STATE)
        return f'{t.label} {self.state["ms"]} {self.step} {self.window} {geometry(t)} {coords}\n'


def solve(exe,samples):
    deck=''.join(s.line() for s in samples)
    raw=sp.check_output(['nice','-n','12',str(exe)],input=deck,text=True)
    rows=[]
    for trial,text in zip(samples,raw.splitlines(),strict=True):
        label,*numbers=text.split()
        cells=dict(zip(FIELDS,map(float,numbers),strict=True))
        need(label==trial.design.label and cells['step_us']==trial.step and
             cells['window_ms']==trial.window and abs(cells['at_ms']-trial.state['ms'])<1.e-9
             and abs(cells['stored_J']-trial.state['stored_J'])<5.e-7
             and all(math.isfinite(x) for x in cells.values()),'Stage identity or stored energy')
        max_rpm,max_work=0.,0.
        for j,name in enumerate(f.BRANCHES):
            part=f.catch.BRAKES[trial.design.units()[j][0]]
            max_rpm=max(max_rpm,cells[name+'_rpm']/part['first_rpm'])
            max_work=max(max_work,cells[name+'_heat_J']/part['work_J'])
            if trial.design.failed&(1<<j):need(cells[name+'_heat_J']==0.,'Work on failed brake')
        rows.append(rounded(dict(case=label,source=trial.state['case'],**cells,
                         speed_fraction=max_rpm,work_fraction=max_work)))
    return rows,dict(cases=len(rows),inputs=data_hash(deck.encode()),results=data_hash(raw.encode()))


def align(exe,notes):
    # First compare the entire set of cut instants with their actual
    # branch electrical transients and the smaller integration step.
    before=read('arm-loss-states')
    after=read('arm-loss-results')
    items=[]
    for t,pre,post in zip(loss.cases(),before,after,strict=True):
        need(t.label==pre['case']==post['case'] and .05*t.cut==pre['ms'] and
             post['force_N']==0.,'Full trial mismatch')
        for step in (4,1):
            items.append(Sample(t,pre,step,int(post['window_ms'])))
    runs,entry=solve(exe,items)
    notes.append(entry)
    for row,coarse,fine in zip(after,runs[::2],runs[1::2],strict=True):
        fields=('hand_motion_mm','H_motion_deg','arm_motion_deg','work_J','hand_drop_mm')
        yield rounded(dict(case=row['case'],window_ms=row['window_ms'],live=row['enabled'],
                  **{k:row[k] for k in fields},**{'coarse_'+k:coarse[k] for k in fields},
                  **{'fine_'+k:fine[k] for k in fields},coarse_J=coarse['balance_J'],
                  fine_J=fine['balance_J'],error_mm=abs(row['hand_motion_mm']-coarse['hand_motion_mm']),
                  mesh_mm=abs(coarse['hand_motion_mm']-fine['hand_motion_mm'])))


def states():
    selected={k:[] for k in STIMULI}
    for item in read('flex-arm-traces'):
        key=item['case']
        if key in selected and item['ms']>=12. and round(item['ms']*20)%5==1:
            need(item['H_active']==item['arm_active']==1. and
                 item['H_stop']==item['arm_stop']==0.,'Unpowered reference')
            selected[key].append(item)
    for k,v in selected.items():
        need(len(v)==1068 and all(abs(r['ms']-(i*.25+12.05))<1.e-9 for i,r in enumerate(v)),
             'Incomplete motion phase coverage '+k)
    return selected


def motion_grid():
    traces=states()
    for label,key in zip(('base','light'),STIMULI,strict=True):
        for kind,overrides in MODES.items():
            item=loss.test(label+'_'+kind,backup=f.LIGHT if label=='light' else f.BASE,**overrides)
            yield [Sample(item,x) for x in traces[key]]


def extremum(exe,batch,rows,notes):
    tags=('hand_motion_mm','hand_drop_mm','hand_rise_mm','H_motion_deg','arm_motion_deg',
          'work_J','speed_fraction','work_fraction','balance_J','late_rad_s',
          *(name+'_Nm' for name in f.BRANCHES))
    indices=[max(range(len(rows)),key=lambda i:rows[i][col]) for col in tags]
    anchors=sorted(set(indices))
    selections=[replace(batch[j],step=1) for j in anchors]
    fine,entry=solve(exe,selections)
    notes.append(entry)
    second=dict(zip(anchors,fine,strict=True))
    for j,key in zip(indices,tags,strict=True):
        row,ref=rows[j],second[j]
        yield rounded(dict(case=row['case'],metric=key,time_ms=row['at_ms'],
              maximum=row[key],refined=ref[key],change=abs(row[key]-ref[key]),
              hand_mm=row['hand_motion_mm'],hand_change_mm=abs(ref['hand_motion_mm']-row['hand_motion_mm']),
              refined_balance_J=ref['balance_J']))


def check(match,grid,worst):
    groups=[p+'_'+k for p in ('base','light') for k in MODES]
    need(len(match)==len(list(loss.cases())) and len(grid)==len(groups)*1068 and
         len(worst)==len(groups)*14,'Cut study extent')
    for index,name in enumerate(groups):
        portion=grid[index*1068:(index+1)*1068]
        lookup=worst[index*14:(index+1)*14]
        need(all(r['case']==name and abs(r['at_ms']-12.05-i*.25)<1.e-6
                 for i,r in enumerate(portion)),'Time grid or label')
        need(len({r['metric'] for r in lookup})==14,'Extremum metrics')
        for r in lookup:
            peak=max(portion,key=lambda x:x[r['metric']])
            need(r['case']==name and peak['at_ms']==r['time_ms'] and
                 peak[r['metric']]==r['maximum'],'Wrong cut time')
    need(max(r['speed_fraction'] for r in grid)<1. and max(r['work_fraction'] for r in grid)<1.,
         'Brake model band invalid')
    need(max(r['error_mm'] for r in match)<1. and max(r['mesh_mm'] for r in match)<.5 and
         max(r['hand_change_mm'] for r in worst)<.5,'Simplification or numerical precision')


def verify(record=False):
    exe,compiler=native_tool()
    notes=dict(compiler=compiler,inputs={k:digest(HERE/k) for k in
          ('flex_arm.py','arm_loss.py','cut_scan.py','evidence/arm-loss-states.csv',
           'evidence/arm-loss-results.csv','evidence/flex-arm-traces.csv','reference/brakes.csv')},
          reference=f.analytic(),packets=[])
    pairs=list(align(exe,notes['packets']))
    print('calibration max hand error, refinement mm',
          max(i['error_mm'] for i in pairs),max(i['mesh_mm'] for i in pairs),flush=True)
    allrows,peak=[],[]
    for trials in motion_grid():
        group,entry=solve(exe,trials)
        notes['packets'].append(entry)
        summary=list(extremum(exe,trials,group,notes['packets']))
        allrows.extend(group)
        peak.extend(summary)
        print(trials[0].design.label,summary[0]['time_ms'],summary[0]['maximum'],
              max(p['hand_change_mm'] for p in summary),
              max(r['balance_J'] for r in group),flush=True)
    check(pairs,allrows,peak)
    notes.update(cases=sum(p['cases'] for p in notes['packets']),calls=0)
    f.write('cut-scan',record,notes,agreement=pairs,grid=allrows,peaks=peak)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
