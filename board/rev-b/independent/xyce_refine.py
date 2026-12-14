"""Resolve fast detector current reversals on identical, successively finer decks."""
from dataclasses import replace
import subprocess
from case_xyce import batch,load_csv,verdict,PCB,sha
from xyce_joint import cases,compare,limits,translate_joint

STUDY='Detector charge time resolution'
# Selected a priori from the preceding PCB, bffa57f7. Fixed numerical floors
# reproduce the successful coarse ngspice configuration for each circuit.
TARGETS=(('joint','p_sharp','coupling',12,3.e-6,1.e-6),
         ('junction','p_loose','cold',12,1.e-7,1.e-7),
         ('junction','p_loose','late',4,1.e-7,1.e-7))
STEPS=(100,50,25)  # picoseconds
SOLVERS=('ngspice','xyce')


def name(target,ps):
    return '_'.join(['r',*map(str,target[:4]),str(ps)+'ps'])


def integrated(t,i):
    """Independent integral of the signed and rectified terminal currents.

    Time in s, positive terminal current in A. Integrate across a reversal
    with a triangle on each side of the interpolated zero. Retain the original
    sample-wise charge metrics for every acceptance check.
    """
    import numpy as np
    dt=np.diff(t)*1.e9
    change=(i[1:]*i[:-1])<0.
    a,b=abs(i[:-1][change]),abs(i[1:][change])
    area=.5*float(dt[change]@(a*b/(a+b)))
    return dict(samples=len(t),reversals=int(sum(change)),longest_ps=float(max(dt)*1.e3),
                signed_nC=float(np.trapezoid(i,t)*1.e9),overcount_nC=area,
                rectified_nC=float(np.trapezoid(abs(i),t)*1.e9)-2.*area)


def details(stats,wave,cols):
    import numpy as np
    for tag in 'HL':
        d=integrated(wave[0],-wave[1+list(cols).index(tag+'detector')])
        if not np.isclose(stats[tag+'forward_nC']-stats[tag+'back_nC'],d['signed_nC'],
                          rtol=1.e-8,atol=1.e-8):
            raise ValueError('Detector charge bookkeeping')
        stats[tag+'charge']=d
    return stats


def outcome(rows):
    """Screen both solvers and both refinements, with no imputation."""
    expected={name(t,ps) for t in TARGETS for ps in STEPS}
    if set(rows)!=expected:
        raise ValueError('Incomplete detector time grid')
    failed=[]
    difference={}
    flags={}
    for t in TARGETS:
        last=None
        for ps in STEPS:
            k=name(t,ps)
            row=rows[k]
            if row['max_ps']!=ps or row['ng_atol_A']!=t[-2] or row['ng_vtol_V']!=t[-1]:
                raise ValueError('Incorrect time grid settings')
            for solver in SOLVERS:
                r=row[solver]
                if r is None:
                    if not row.get(solver+'_failure'):
                        raise ValueError('Unexplained missing transient')
                    failed.append(k+' '+solver)
                    continue
                for tag in 'HL':
                    if r[tag+'charge']['longest_ps']>ps*1.0001:
                        raise ValueError('Solver exceeded time step bound')
                warnings=limits(r,row['bias'])
                if warnings:
                    flags[k+' '+solver]=warnings
                if last and last[solver] is not None:
                    e=compare(r,last[solver],row['bias'])
                    if e:
                        difference[k+' vs coarser '+solver]=e
            if all(row[s] is not None for s in SOLVERS):
                e=compare(row['ngspice'],row['xyce'],row['bias'])
                if e:
                    difference[k+' solver pair']=e
            last=row
    return dict(status='failed execution' if failed else verdict(not difference and not flags),
                failed=failed,different=difference,flags=flags)


def validate(record):
    case,=[x for x in record['cases'] if x['name']==STUDY]
    for k,v in outcome(case['rows']).items():
        if case.get(k)!=v:
            raise ValueError('Incorrect detector time grid result')


def refine(job,env):
    import detect_joint as j
    import numpy as np
    parts=j.check_parts()
    presets=dict(cases())
    rows={}
    for target in TARGETS:
        model,label,corner,lead,atol,vtol=target
        junction=model=='junction'
        c=j.actual(corner,parts)
        for ps in STEPS:
            key=name(target,ps)
            folder=job.work/key
            folder.mkdir()
            p=replace(presets[label,corner,lead],pin_pf=5.,step=ps/1000.,scale=8.,
                      reltol=1.e-5,backend='sparse',method='gear')
            raw,cols,cap=j.deck(p,c,lead,junction)
            if sha(PCB) not in raw:
                raise ValueError('Changed board during detector refinement')
            code,labels=translate_joint(raw,cols,p)
            (folder/'input.cir').write_text(raw)
            (folder/'xyce.cir').write_text(code)
            print('Matched detector charge',key,flush=True)
            row=rows[key]=dict(max_ps=ps,bias=p.bias,ng_atol_A=atol,ng_vtol_V=vtol,
                               ngspice=None,xyce=None)
            dest=folder/'ngspice'
            try:
                stats=j.run(p,c,lead,dest,junction,atol,vtol)
                wave=np.loadtxt(dest/'wave.dat',ndmin=2).T
                row['ngspice']=details(stats,wave,cols)
                del wave
            except (RuntimeError,ValueError,subprocess.TimeoutExpired) as exc:
                row['ngspice_failure']=str(exc)[-360:]
                if isinstance(exc,subprocess.TimeoutExpired):
                    (dest/'run.log').write_text(str(exc)+'\n')
            job.retain(*[v for v in (dest/'input.cir',dest/'wave.dat',dest/'run.log') if v.is_file()])
            try:
                batch(job,env,[key],separate=True)
                wave=load_csv(folder,labels,p.stop*1.e-9)
                row['xyce']=details(j.evaluate(p,c,cols,cap,wave),wave,cols)
                del wave
            except (RuntimeError,ValueError,subprocess.TimeoutExpired) as exc:
                row['xyce_failure']=str(exc)[-360:]
                job.retain(*[v for v in folder.iterdir() if v.is_file()])
    result=outcome(rows)
    pairs=[r for r in rows.values() if r['max_ps']==STEPS[-1] and all(r[s] is not None for s in SOLVERS)]
    def gap(metric):
        return max(abs(r['ngspice'][tag+'charge'][metric]-r['xyce'][tag+'charge'][metric])
                   for r in pairs for tag in 'HL')
    fine=(f"At 25 ps, {len(pairs)} valid pairs. Largest net difference {gap('signed_nC'):.4f} nC "
          f"and absolute charge difference {gap('rectified_nC'):.4f} nC." if pairs else 'No complete 25 ps pairs.')
    job.case(STUDY,result.pop('status'),
             f"Three detector cases, 100, 50 and 25 ps. {len(result['failed'])} missing solver runs. "
             f"{len(result['different'])} solver or refinement differences. {len(result['flags'])} limits flagged. "
             +fine,rows=rows,**result)
