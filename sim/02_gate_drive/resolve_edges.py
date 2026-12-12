"""Keep all attempts and reconcile nonlinear pulse sweeps on the same geometry."""
import argparse
import csv
import subprocess
from pathlib import Path
from narrow import simulate,read_cases,compare


def key(row):
    return tuple(row[x] for x in ('clocks','current_A','source_A','sink_A'))


def read(folder,digest,cap=None):
    with (folder/'width.csv').open() as f:
        data=list(csv.DictReader(f))
    assert {x['sha256'] for x in data}=={digest}
    if cap is not None:
        data=[row for row in data if row['cap']==cap]
    result={key(x):x for x in data}
    assert len(result)==len(data)
    return result


def acceptable(row):
    return (str(row['same_crossings'])=='True' and float(row['time_error_ns'])<=3 and
            max(float(row[x]) for x in ['phase_error_V','vds_error_V'])<=.2)


def run(folder):
    digest,loops=read_cases([folder/'full-set.csv'])
    loop=max(loops,key=lambda k:loops[k][-1])
    rl=loops[loop]
    nominal=read(folder/'narrow',digest,'charge')
    assert len(nominal)==36
    studies=['nonlinear','nonlinear-gear','nonlinear-iterate']
    cases={name:read(folder/name,digest) for name in studies}
    dest=folder/'edge-resolution'
    dest.mkdir(exist_ok=True)
    # Same trapezoidal circuit. Test smaller noncommensurate step pairs.
    unresolved=[]
    with (dest/'combined.csv').open('w') as f,(dest/'attempts.txt').open('w') as log:
        writer=None
        for k in nominal:
            rows=[(name,r[k]) for name,r in cases.items() if k in r and acceptable(r[k])]
            if not rows:
                clocks,current,source,sink=k
                args=(rl,int(clocks),int(current),float(source),float(sink),'curve')
                for step in (.15,.125,.08):
                    note=f'{k} {step:g} / {step/2:g} ns'
                    print(note,flush=True)
                    try:
                        a=simulate(*args,step*1e-9)
                        b=simulate(*args,step*.5e-9,dest/f'edge-{clocks}-{current}-{source}-{step}.cir')
                    except (RuntimeError,subprocess.TimeoutExpired) as e:
                        print(note,'failed',str(e).splitlines()[:2],file=log,flush=True)
                        continue
                    b.update(loop=loop[0],sha256=digest,
                             time_error_ns=abs(a['high_time_ns']-b['high_time_ns']),
                             phase_error_V=abs(a['phase_peak_V']-b['phase_peak_V']),
                             vds_error_V=abs(a['peak_VDS_V']-b['peak_VDS_V']),
                             same_crossings=a['half_crossings']==b['half_crossings'])
                    print(note,'completed',b,file=log,flush=True)
                    if acceptable(b):
                        rows.append(('refined',b))
                        break
            if not rows:
                unresolved.append(k)
                continue
            study,row=rows[0]
            row=dict(row,source_table=study,matching_pairs=len(rows))
            for label in ['peak_VDS_V','phase_peak_V','high_time_ns']:
                vals=[float(r[label]) for _,r in rows]
                row['range_'+label]=max(vals)-min(vals) if len(vals)>1 else ''
            if writer is None:
                writer=csv.DictWriter(f,fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
            f.flush()
    compare(folder,'curve')
    if unresolved:
        raise SystemExit(f'unresolved {unresolved}')
    print('All 36 paired. Voltage rating HOLD remains.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    run(cli.parse_args().folder)
