"""Measure small-signal bias at fixed electrical angles with both readers."""
import argparse
from dataclasses import replace
import numpy as np
from . import joined as j,magnetic as m,earlier
from .held import HERE,WORK,EVIDENCE,digest,data_hash,canonical,need
from .baseline import tab,rounded,save

ANGLES=(0.,30.,60.,90.,120.,150.)
RATE=20000
WINDOW=1000
FRAMES=WINDOW+260


def cases(method):
    for angle in ANGLES:
        for hot in (False,True):
            for k in ('zero','neg','pos'):
                tag=('hot' if hot else 'trim')+k
                # Identical readout noise sequence between matched signs
                # to isolate a small change. Change the seed with pose.
                seed=239913+int(angle)*13
                if method.startswith('hall'):
                    key,model=method.split('_')[1:]
                    t=m.setup(key,model,k,0.,angle,tag,offset=.060 if hot else 0.,
                              delta=.003 if hot else 0.,seed=seed)
                else:
                    motor='P' if method=='finger' else 'H'
                    t=j.Trial(j.setup(motor,3,'spread' if motor=='P' else 8,k,0.,angle,tag,
                                  state='drift60' if hot else 'trimmed',seed=seed))
                y=replace(t.analog.run,frames=FRAMES,tail_n=WINDOW)
                yield replace(t,analog=replace(t.analog,run=y))


def bandwidth(y):
    # One-sided rectangular DFT at 20 Hz/bin. DC is handled separately.
    need(len(y)==WINDOW and np.all(np.isfinite(y)),'Sampling interval')
    c=np.abs(np.fft.rfft(np.asarray(y)-np.mean(y))/WINDOW)**2
    px=np.r_[c[0],2*c[1:-1],c[-1]]
    f=np.fft.rfftfreq(WINDOW,1./RATE)
    need(abs(np.sum(px)-np.var(y))<1.e-12,'Parseval check')
    return float(np.sqrt(px[(f>0.)&(f<=100.)].sum()))


def measure(group,magnetic,name):
    if magnetic:rows,meta=m.run(group,name,('still.py',))
    else:rows,meta=j.execute(group,name,recipe=('still.py','joined.py'))
    for j0 in range(0,len(group),48):
        text=(WORK/f'{name}-{j0}.txt').read_text()
        it=iter(text.splitlines())
        for item,z in zip(group[j0:j0+48],rows[j0:j0+48],strict=True):
            y=[]
            for k in range(FRAMES):
                label,*fields=next(it).split()
                need(label==item.name and int(fields[0])==k,'Window identity')
                y.append(float(fields[earlier.COLUMNS.index('q')]))
            for _ in range(2 if magnetic else 1):
                need(next(it).split()[0]==item.name,'Report identity')
            actual=y[-WINDOW:]
            need(abs(z['mean_A']-np.mean(actual))<1.e-7 and
                 abs(z['ripple_A']-np.std(actual))<1.e-7,'Readback')
            z.update(angle=int(item.analog.run.angle),hot=int(z['label'].startswith('hot')),
                     band_mA=rounded(dict(x=bandwidth(actual)*1000.))['x'])
        need(next(it,None) is None,'Trailing frame')
    return rows,meta


def compare(rows):
    for name in sorted({r['detector'] for r in rows}):
        for hot in (0,1):
            part=[r for r in rows if r['detector']==name and r['hot']==hot]
            need(len(part)==18,'Stationary set')
            clean=[r for r in part if r['stop']<0 and r['grade']!='range']
            offsets=[abs(r['mean_A']) for r in clean if r['command_A']==0.]
            gain=[]
            for a in ANGLES:
                v=sorted([r for r in clean if r['angle']==a],key=lambda r:r['command_A'])
                if len(v)!=3:continue
                for w,z in zip(v,v[1:]):
                    gain.append((z['mean_A']-w['mean_A'])/(z['command_A']-w['command_A']))
            def peak(key):return max((abs(r[key]) for r in clean),default=0.)
            yield rounded(dict(sensor=name,hot=hot,misses=sum(r['grade']!='mean-in' for r in part),
                  stopped=sum(r['stop']>=0 for r in part),outside=sum(r['grade']=='range' for r in part),
                  wrong=sum(r['wrong_direction'] for r in part),
                  zero_mA=1000*max(offsets) if offsets else '',max_error_mA=1000*peak('error_A') if clean else '',
                  max_rms_mA=1000*peak('ripple_A') if clean else '',max_low_mA=peak('band_mA') if clean else '',
                  min_change=min(gain) if gain else '',max_change=max(gain) if gain else ''))


def verify(record=False):
    blocks=[['finger','shunt'],['hall_7_tone','hall_7_step','hall_20early_tone','hall_20early_step']]
    result=[]
    records={}
    for group in blocks:
        tests=[(name,t) for name in group for t in cases(name)]
        key='still-'+group[0]
        rows,details=measure([t for _,t in tests],len(group)>2,key)
        for (name,_),r in zip(tests,rows,strict=True):r['detector']=name
        result.extend(rows)
        records[key]=details
    # Standardize column order and explicitly mark fields from other
    # sensor types as absent.
    keys=list(dict.fromkeys(k for r in result for k in r))
    result=[{k:r.get(k,'') for k in keys} for r in result]
    short=list(compare(result))
    print(tab(short))
    need(len(result)==216 and len(short)==12,'Still coverage')
    need(all(not (r['stopped'] or r['outside'] or r['wrong']) for r in short),'Stand disturbances')
    need(sum(r['misses'] for r in short if r['hot'] and r['sensor'].startswith('hall'))==54 and
         sum(r['misses'] for r in short)==54 and
         all(.97<r['min_change']<=r['max_change']<1.03 for r in short),
         'Absolute and incremental current results changed')
    tables={'still':result,'still-groups':short}
    records['reports']={k:data_hash(tab(v).encode()) for k,v in tables.items()}
    for name,rows in tables.items():save(EVIDENCE/(name+'.csv'),tab(rows),record)
    save(EVIDENCE/'still.json',canonical(records),record)


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--record',action='store_true')
    verify(args.parse_args().record)
