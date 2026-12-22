"""One million command periods, every 50 us trajectory point and both application types."""
import argparse
import csv
import struct
import subprocess
import zlib
from . import cohort,regions as g,compile as tool
from .regions import check,EVIDENCE,cc,receipt
from .records import ROOT,digest,OUT
from ..controller import status
from revc import messages

INPUTS=[*g.INPUTS,cohort.__file__,cohort.PATH,g.__file__,status.__file__,__file__,tool.__file__,
        'reve/lab/array_run.cpp','reve/controller/standing.h','reve/controller/stamp.h',
        'reve/controller/rhythm.h','reve/controller/pace_table.h','revc/network/route.hpp',
        'revc/network/message.hpp',EVIDENCE/'timer_table.json',EVIDENCE/'regions.json',
        EVIDENCE/'slip_clock.json']
ORIGIN=4294966000
SESSION=0xe032a801ff2910aa
POLICIES=('paced','opposed','alternating','undetected')
FIELDS='epoch pulse_window aperture first_pwm local_half half_pwm any_frame any_pwm'.split()
QUANTILES='min_ps p50_ps p99_ps p999_ps max_ps peak_at over'.split()
DEVICE='axis standing accepted_us wraps queue ready_us worst_ps clamped corrections snapshots messages reviews applied last outside'.split()
PACKETS='epoch axis ppm marker_ns finished_us phase_ps command state active'.split()


def generation(axes,test,quick):
    k=POLICIES.index(test)
    rng=cohort.rng('confirmation' if not k else 'challenge',10400+axes,'link',150+k)
    path='star1000' if k in (0,3) else 'pipe1'
    settings=g.TIMES[-2] if path=='star1000' else g.BASE
    row,slots=g.arrangement(path,axes,4,'raw',settings)
    check(row['fits'] and (settings.name=='cascade' or path=='pipe1'),'regional time')
    periods=40 if quick else (1000000 if k==0 else (20000 if k!=3 else 1000))
    def seed():return int(rng.integers(1,2**32))
    spec=f'{axes} {periods} {k} {seed()}\n'
    for i,port in enumerate(slots):
        if i%4==0:group=int(rng.integers(-750,751))
        if i<8:
            group=750 if i<4 else -750
        ppm=(100 if i%2 else -100) if (k or i<8) else int(rng.integers(-95,96))
        spec+=f"{group} {ppm} {port['finish_ns']} {seed()}\n"
    return spec,periods,path,settings.name


def unpack(filename,keys):
    with filename.open() as fp:
        for line in csv.reader(fp):
            yield {k:(v if k in ('command','state')else int(v))for k,v in zip(keys,line,strict=True)}


def confirm(r):
    k=r['axis'];j=r['epoch']
    profile=k%6+1
    data=bytes.fromhex(r['command'])
    date=ORIGIN+j*1000
    session=SESSION+k
    if k%2:
        body=struct.pack('<BBBBQIQ20x',0x31,k,5,profile,session,j+1,date+1000)
        check(data==body+struct.pack('<I',zlib.crc32(body)),'status renewal')
    else:
        amp=2000*min(j%250,250-j%250)*(-1 if (j//250)%2 else 1)*(-1 if k%4==0 else 1)
        check(messages.decode(data)==messages.Packet(1,k,1,profile,session,j+1,date+2000,
                    (0,0,amp,0,0)),'segment')
    s=status.decode(bytes.fromhex(r['state']),axis=k,session=session,epoch=j+1,profile=profile)
    prev=max(0,j-2+k%2)
    check(s.applied==prev and s.active==bool(prev) and r['active']==max(0,j-1+k%2) and
        s.q_mA==(j*11+k)%60001-30000 and s.supply_mV==42000 and s.shaft14==j*k%16384 and
        s.measurement==(j%1700-850 if k%4 else None) and s.channel==status.OBSERVATIONS[k%4] and
        s.measurement_age_us==(k*3 if k%4 else None),'reported state')
    true_t=date*1000+r['phase_ps']/1000-1000/3
    check(abs(s.aperture_ns-true_t+r['marker_ns'])<18,'reported time error')
    return dict(when=s.aperture_ns,claimed=s.error_ns,reported=s.applied)


def run(record=False,quick=False):
    check(not (quick and record),'partial trial')
    exe,compiler=tool.build('array_run',['reve/lab/array_run.cpp'])
    root=OUT/'arrays'
    root.mkdir(exist_ok=True)
    data=[];devices=[];samples=[];config=[];signatures={}
    for t in (*POLICIES[1:],POLICIES[0]):
        for axes in (24,48):
            label=f'{t}_{axes}'
            spec,n,protocol,scenario=generation(axes,t,quick)
            def path(key):return root/(label+'.'+key)
            path('in').write_text(spec)
            for suffix in ('dist','counts','log'):path(suffix).unlink(missing_ok=True)
            subprocess.run([exe,root,label],cwd=ROOT,check=True,timeout=1400)
            base=dict(test=t,axes=axes,protocol=protocol,load=scenario,epochs=n)
            points=[dict(**base,event=key,**rec)for key,rec in
                    zip(FIELDS,unpack(path('dist'),QUANTILES),strict=True)]
            counts=[dict(**base,**v) for v in unpack(path('counts'),DEVICE)]
            review=[dict(**base,**v,**confirm(v))for v in unpack(path('log'),PACKETS)]
            for axis,u in enumerate(counts,1):
                check(u['axis']==axis and u['messages']==n+2-axis%2 and u['snapshots']==n+2 and
                    u['applied']==n*(2 if axis%2 else 20) and u['last']==n+axis%2 and
                    u['accepted_us']<=945 and 97<=u['ready_us']<=103 and
                    u['queue']==(0 if axis%2 else 2),'axis generation')
            check(len(counts)==axes and len(review)==5*axes,'packet checks')
            if not quick:
                check(all(bool(r['over'])==(t=='undetected')for r in points),'spread failure')
                check(all(bool(r['outside'])==(t=='undetected')for r in counts),'clock failure')
            print(label,n,sum(u['applied']for u in counts),max(u['max_ps']for u in points),
                    sum(w['outside']for w in counts),flush=True)
            for i,row in enumerate(spec.splitlines()[1:],1):
                config.append(dict(**base,axis=i,**dict(zip(
                        ('shift','ppm','ready_ns','seed'),map(int,row.split()),strict=True))))
            signatures[label]={key:digest(path(key)) for key in ('in','dist','counts','log')}
            data.extend(points);devices.extend(counts);samples.extend(review)
    if quick:return
    files=cc.write('array',[('spread',data,False),('units',devices,False),('messages',samples,True),
                           ('options',config,False)],record)
    receipt('array',INPUTS,dict(compiler=compiler,runs=signatures),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--quick',action='store_true')
    run(**vars(cli.parse_args()))
