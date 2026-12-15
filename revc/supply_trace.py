"""Observe the emulated current regulator's supply pulses without changing its output."""
import argparse
import math
from statistics import fmean

import numpy as np
from . import bus_pulses as bp, m4drive as d, m4run, drive_heat as heat
from .held import HERE, EVIDENCE, digest, canonical, data_hash, need
from .baseline import rounded, save, tab
from .variants import unique

# Keep the controller executable and plant intact. Read charge already
# integrated by the switched plant at fixed intervals in simulated time.
CAPTURE = r"""
                if(sub % oversample == 0) {
                    bins[sub/oversample-1] = (stats.dc-prior_dc)*1800.;
                    prior_dc=stats.dc;
                }
            }
            file << name << ' ' << j;
            for (int step: {1,2,5,10,30}) {
                double sum=0.;
                for(int first=0;first<1800;first+=step){
                    double q=0.;
                    for(int k=first;k<first+step;k++) q+=bins[k];
                    sum+=q*q/(1800.*step);
                }
                file << ' ' << sum;
            }
            file << ' ' << prior_dc << '\n';
            if(j==frames-1){
                last << name;
                for(double amps:bins)last << ' ' << amps;
                last << '\n';
            }
"""


def instrument(source):
    body = unique(source,'#include <iomanip>', '''#include <iomanip>
#include <fstream>''')
    body = unique(body, '        initialize(cpu);', '''        initialize(cpu);
        static std::ofstream file("moments");
        static std::ofstream last("last");
        file << std::setprecision(15);
        last << std::setprecision(15);''')
    body = unique(body, '            Stats stats;', '''            Stats stats;
            double bins[1800]{};
            double prior_dc=0.;''')
    return unique(body, '            }\n            require(edge==events.size()', CAPTURE+'            require(edge==events.size()')


def trials():
    for k, g in bp.PROFILES:
        for v in (23.2,33.6,42.):
            for level, rotation in [('continuous',1),('peak',1),('continuous',-1),
                                    ('continuous',0),('peak',0)]:
                p = bp.job(k,g,v,level,rotation)
                for steps in ((1,2) if k=='H' and v==23.2 else (1,)):
                    n = round(math.tau/(abs(p.speed)*g*7.*50.e-6)) if rotation else 100
                    # The comparison uses exact rated speed. The window is
                    # one electrical revolution rounded to the nearest frame.
                    label = f'{g}_{v}_{level}_{rotation}_{steps}'
                    r = d.Run(k, label, p.current, p.speed, angle=38., feed=2, steps=steps,
                              frames=200+n, tail_n=n)
                    vals = r.line().split()
                    need(len(vals)==38 and float(vals[8])==bp.actuator.PROF[k]['bus'] and
                         float(vals[12])==bp.actuator.PROF[k]['gear'], 'Motor format')
                    for index, value in ((8,v),(12,g),(15,p.lead+heat.TRACE),
                                         (16,heat.SENSE[k]),(17,heat.R_ON[k])):
                        vals[index]=str(value)
                    yield p, r, ' '.join(vals)+'\n'


def torque_bin(rotor, n=360):
    # The plant's U-phase current for pure positive q is -sin(rotor).
    # The independent pulse integral uses cos(angle) as its U phase.
    return round((rotor+90.)*n/360.) % n


def rms(mean, square):
    need(square >= mean*mean-1.e-6, 'Bad charge integration')
    return math.sqrt(max(0.,square-mean*mean))


def verify(record=False):
    todo = list(trials())
    rows, captured = [], []
    with m4run.test_program('live.cpp',d.BASE) as (wd,tool,info):
        src = wd/'m4/live.cpp'
        src.write_text(instrument(src.read_text()))
        info['collector'] = digest(src)
        tool(*m4run.CXX,'m4/live.cpp','-l:libunicorn.so.2','-o','watch')
        inputs = ''.join(x[-1] for x in todo)
        (wd/'cases').write_text(inputs)
        raw = tool('bash','-ec','exec ./simulation <cases')
        tested = tool('bash','-ec','exec ./watch <cases')
        need(raw == tested, 'Pulse recorder changed the drive')
        meta = (wd/'moments').read_text()
        waves = (wd/'last').read_text()
    trace = iter(raw.splitlines())
    extra = iter(meta.splitlines())
    final = iter(waves.splitlines())
    for p,r,_ in todo:
        frames, moments = [], []
        for j in range(r.frames):
            label,*x = next(trace).split()
            name,num,*y = next(extra).split()
            need(name==label==r.name and j==int(num) and len(y)==6, 'Missing frame')
            z = dict(zip(d.KEYS,map(float,x),strict=True))
            need(abs(z['dc']-float(y[-1]))<1e-8 and z['frame']==j, 'Source average changed')
            frames.append(z)
            moments.append(list(map(float,y[:5])))
        title, *last = next(final).split()
        pulse = np.array(list(map(float,last)))
        need(title==r.name and len(last)==1800 and abs(float(pulse.mean())-frames[-1]['dc'])<1e-8,
             'Last waveform changed')
        for q,m in zip((1,2,5,10,30),moments[-1],strict=True):
            need(abs(float(np.mean(pulse.reshape(-1,q).mean(axis=1)**2))-m)<1e-8,
                 'Bin mean-square mismatch')
        if p.volts==23.2 and r.steps==1 and p.gear==8 and p.motor=='H':
            for index,value in enumerate(pulse):
                captured.append(rounded(dict(run=r.name,bin=index,midpoint_us=(index+.5)/36.,
                                      bus_A=float(value),mean_A=frames[-1]['dc'])))
        stopped = next((j for j,z in enumerate(frames) if z['fault'] or z['trip'] or not z['active']),-1)
        steady = frames[-r.tail_n:]
        a = fmean(f['dc'] for f in steady)
        means = np.array(moments[-r.tail_n:]).mean(axis=0)
        x = bp.measure(p)
        # A stationary axis at one angle must be compared to the same angle.
        # Convert from rotor angle to current vector angle before selecting it.
        if not p.speed:
            dc,q2,_ = bp.periodic(p,360)
            idx = torque_bin(r.angle)
            reference = rms(float(dc[idx]),float(q2[idx]))
        else:
            reference = x['capacitor_A']
        values = [rms(a,float(s)) for s in means]
        rows.append(rounded(dict(name=r.name,motor=p.motor,gear=p.gear,rail=p.volts,amps=p.current,
             speed=p.speed,mesh=r.steps,frames=r.frames,sampled=r.tail_n,stop=stopped,
             mean_q_A=fmean(f['q'] for f in steady),supply_A=a,periodic_A=reference,
             rms28_A=values[0],rms56_A=values[1],rms139_A=values[2],
             rms278_A=values[3],rms833_A=values[4],difference_A=values[0]-reference if stopped<0 else '')))
    need(all(next(x,None) is None for x in (trace,extra,final)) and
         len(rows)==70 and len(captured)==9000,'Supply coverage')
    info.update(methods={f:digest(HERE/f) for f in ('supply_trace.py','bus_pulses.py','drive_heat.py',
        'm4drive.py','ranges.py','../revb/profiles.json')},
        stimulus=data_hash(inputs.encode()), exact_pair=data_hash(raw.encode()),
        moments=data_hash(meta.encode()), last=data_hash(waves.encode()),
        tables=[data_hash(tab(t).encode()) for t in (rows,captured)])
    save(EVIDENCE/'supply-pulses.csv',tab(rows),record)
    save(EVIDENCE/'supply-bin.csv',tab(captured),record)
    save(EVIDENCE/'supply-pulses.json',canonical(info),record)
    print(len(rows),'drives, stops',sum(f['stop']>=0 for f in rows),'peak difference',
          max(abs(f['difference_A']) for f in rows if f['stop']<0))


if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
