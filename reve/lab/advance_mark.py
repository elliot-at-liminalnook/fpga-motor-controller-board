"""Replay the network with a 150 us early marker and unchanged local clock law."""
from . import array_test as a
from .array_test import ROOT, OUT, check, receipt, cc, EVIDENCE, subprocess, argparse

INPUTS=[*a.INPUTS,a.__file__,__file__,EVIDENCE/'array.json','docs/rev-e/ADVANCE-TEST.md']


def normalized():
    # Same relative includes from reve/out and reve/lab. Shift the physical
    # instant, then add an integer offset only to the captured word.
    text=(ROOT/'reve/lab/array_run.cpp').read_text()
    for old,new in [('last 100 us','last 150 us'),('drift-100*usec','drift-150*usec'),
                    ('u32(local)+u32(offset),','u32(local)+u32(offset)+24000u,'),
                    ('-offset-48000','-offset-72000')]:
        check(text.count(old)==1,'stale marker variant')
        text=text.replace(old,new)
    return text


def run(record=False,quick=False):
    check(not(record and quick),'partial')
    root=OUT/'advanced'
    root.mkdir(exist_ok=True,parents=True)
    unit=OUT/'advanced_mark.cpp'
    unit.write_text(normalized())
    exe,compiler=a.tool.build('advanced_mark',[unit])
    stats=[];units=[];logs=[];sign={}
    for t in (*a.POLICIES[1:],a.POLICIES[0]):
        for axes in (24,48):
            spec,n,protocol,scenario=a.generation(axes,t,quick)
            label=f'{t}_{axes}'
            def path(s):return root/(label+'.'+s)
            path('in').write_text(spec)
            for key in ('dist','counts','log'):path(key).unlink(missing_ok=True)
            subprocess.run([exe,root,label],cwd=ROOT,check=True,timeout=1700)
            base=dict(test=t,axes=axes,protocol=protocol,load=scenario,epochs=n)
            points=[dict(**base,event=key,**rec)for key,rec in
                    zip(a.FIELDS,a.unpack(path('dist'),a.QUANTILES),strict=True)]
            count=[dict(**base,**v)for v in a.unpack(path('counts'),a.DEVICE)]
            log=[]
            for v in a.unpack(path('log'),a.PACKETS):
                # Reuse the stricter 18 ns parser contract after measuring
                # the changed residual directly with the independent model.
                state=a.status.decode(bytes.fromhex(v['state']),axis=v['axis'],
                                session=a.SESSION+v['axis'],epoch=v['epoch']+1,profile=v['axis']%6+1)
                truth=(a.ORIGIN+v['epoch']*1000)*1000000+v['phase_ps']-333333
                residual=state.aperture_ns*1000-truth+v['marker_ns']*1000
                check(abs(residual)<23000,'marker residual')
                report=a.confirm(dict(v,phase_ps=v['phase_ps']+residual))
                log.append(dict(**base,**v,residual_ps=residual,**report))
            check(len(count)==axes and len(log)==5*axes,'all endpoints')
            for axis,u in enumerate(count,1):
                check(u['axis']==axis and u['messages']==n+2-axis%2 and u['snapshots']==n+2 and
                    u['applied']==n*(2 if axis%2 else 20) and u['last']==n+axis%2 and
                    u['accepted_us']<=945 and 147<=u['ready_us']<=153 and
                    u['queue']==(0 if axis%2 else 2),'axis generation')
            if not quick:
                check(all(bool(r['over'])==(t=='undetected')for r in points),'spread failure')
                check(all(bool(r['outside'])==(t=='undetected')for r in count),'clock failure')
            sign[label]={key:a.digest(path(key))for key in ('in','dist','counts','log')}
            print(label,max(i['max_ps']for i in points),min(i['ready_us']for i in count),
                  max(abs(r['residual_ps'])for r in log),flush=True)
            stats.extend(points);units.extend(count);logs.extend(log)
    if quick:return
    out=cc.write('advance_mark',[('spread',stats,False),('units',units,False),
                           ('messages',logs,True)],record)
    receipt('advance_mark',INPUTS,dict(compiler=compiler,runs=sign,source=a.digest(unit)),record,out)


if __name__=='__main__':
    opts=argparse.ArgumentParser(description=__doc__)
    opts.add_argument('--record',action='store_true')
    opts.add_argument('--quick',action='store_true')
    run(**vars(opts.parse_args()))
