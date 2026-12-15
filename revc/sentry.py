"""Run a separate fixed point current observer beside the emulated control CPU."""
from dataclasses import replace
from statistics import fmean
import argparse
import math
from . import referee as rf, earlier, m4run, acquired, arm_tools, ranges, magnetic
from .held import WORK,HERE,EVIDENCE,need,digest,data_hash,canonical
from .baseline import tab,rounded,save

EXTRA=(*rf.m.EXTRA,'m4/referee.cpp','m4/referee.hpp','m0/watch.c','m0/processor.hpp')
M0=('clang-23','--target=thumbv6m-none-eabi','-mcpu=cortex-m0plus','-mthumb',
    '-mfloat-abi=soft',*arm_tools.THUMB[6:])
BITS='soft trip off u8 v8 d8 q8 amplitude2 op words literals jumps ordinary busy slow'.split()


BUILDS={'small':('-Oz',0),'original':('-O3',0),'direct':('-O3',1),
        'paired':('-O3',2),'compact':('-Oz',2),'rounded':('-O3',2)}


def compile_code(tool,wd,opt):
    option,which=BUILDS[opt]
    cmd=tuple(option if k=='-O3' else k for k in M0)+(f'-DIMPLEMENTATION={which}',)
    tool(*cmd,'m0/watch.c','-o','monitor.o')
    names=tool('nm','-S','monitor.o').split()
    need(names[0]=='00000000' and names[2:]==['T','observe'],'Not standalone')
    need('R_ARM_' not in tool('objdump','-r','-j','.text','monitor.o'),'Unexpected relocation')
    tool('objcopy','-j','.text','-O','binary','monitor.o','monitor.text')
    code=wd/'monitor.text'
    assembly=tool('objdump','-d','monitor.o')
    (WORK/f'sentry{opt}.txt').write_text(assembly)
    need(code.stat().st_size>=int(names[1],16),'Bad observer extraction')
    return dict(args=cmd,bytes=code.stat().st_size,code=digest(code),assembly=data_hash(assembly.encode()))


def cases():
    for p in rf.CONFIGS:
        for i,kind in enumerate(('zero','pos','work','peak')):
            for speed in (0.,-.5):
                t=rf.setup(p,'rapid' if speed else 'still',kind,speed,17.+65.*i,'ok',i,360,180,
                           enabled=7,midpoint=1)
                yield t
                if speed and i<2:
                    z=rf.setup(p,'ramp',kind,speed,17.+65.*i,'ok',i,1500,1320,
                                enabled=7,midpoint=1)
                    yield replace(z,drive=replace(z.drive,acceleration=ranges.PROF[z.run.motor]['accel']))
        for speed in (0.,-1.):
            for fault in ('once','zero','common','shared','observer','wrong','sector','angle',
                          'attenuate','half','timeout','double','backward','both'):
                yield rf.setup(p,'damage','work',speed,38.,fault,104,360,180,enabled=7,midpoint=1)
        for shift in (-1.,1.):
            for mode in (1,2,3):
                yield rf.setup(p,'drift','work',-1.,38.,'ok',101+int(shift),360,180,
                    enabled=7,midpoint=mode,jump=int(shift*64) if mode!=3 else 0,
                    reference=1.+shift*.02,skew=shift*2.)


def audit(t,lines,opt):
    n=len(rf.FIELDS)
    span=ranges.PROF[t.run.motor]['span']
    quantum=3.3/4096./t.drive.analog.scale
    history=[0.]*5
    seen=marker=prior=0
    first=ideal=drop=closed=hard=primary=-1
    warnings=0
    max_abs=max_rotated=max_radial=0.
    expected_active=1
    clocks=dict.fromkeys(BITS[8:],0)
    peak=before=0.
    tail=[]
    for i in range(t.run.frames):
        parts=next(lines).split()
        z=rf.read(t.name,i,' '.join(parts[:n]))
        w=dict(zip(BITS,map(int,parts[n:]),strict=True))
        need(z['active']==expected_active,'Incorrect output permission')
        need(w['ordinary']==w['op']+w['words']+2*w['jumps'] and
             w['busy']==w['op']+2*w['words']+3*w['jumps'] and
             w['slow']==w['busy']+w['op']+w['literals'],'Clock accounting')
        for key in clocks:clocks[key]=max(clocks[key],w[key])
        a,b=rf.reference(z,history,span)
        marker|=b|(a&prior)
        prior=a
        need((a,b,marker)==(z['warning'],z['immediate'],z['latched']),'Wrong reference')
        if not seen:
            if w['soft']!=a or w['trip']!=b:warnings+=1
            if w['trip']!=8:
                need(z['valid'],'Missed invalid sample')
                max_abs=max(max_abs,abs(w['u8']*quantum/8.-z['x']),
                                   abs(w['v8']*quantum/8.-z['y']))
                max_rotated=max(max_rotated,abs(w['d8']*quantum/8.-z['d']),
                                      abs(w['q8']*quantum/8.-z['q']))
                max_radial=max(max_radial,abs(math.sqrt(w['amplitude2'])*quantum/8.-z['amplitude']))
        else:need(seen==w['off'] and not (w['soft'] or w['trip']),'Lost stop or double count')
        if marker and ideal<0:ideal=i
        if w['off'] and first<0:first=i
        seen=w['off']
        disable=first>=0 and i>=first+t.lag
        need(bool(z['applied'])==disable,'Veto not from processor')
        if z['active'] and z['stop'] and primary<0:primary=i
        if z['hard'] and hard<0:hard=i
        if disable and drop<0:drop=i
        if not z['active'] and closed<0:closed=i
        if z['hard'] or z['stop'] or disable:expected_active=0
        if i>=t.run.origin:peak=max(peak,z['peak'])
        else:before=max(before,z['peak'])
        if i>=t.run.frames-50:tail.append(z['winding'])
    return rounded(dict(name=t.name,compiler=opt,path=t.path,group=t.group,fault=t.fault,
           target_A=t.run.request,speed_rad_s=t.run.speed,frames=t.run.frames,
           origin=t.run.origin,first=first,ideal=ideal,word=seen,primary=primary,hardware=hard,
           veto=drop,first_off=closed,peak_before_A=before,peak_after_A=peak,tail_A=fmean(tail),
           threshold_variants=warnings,adc_mA=max_abs*1000.,rotation_mA=max_rotated*1000.,
           length_mA=max_radial*1000.,reference=t.reference,jump=t.jump,mode=t.midpoint,
           **clocks))


def run(batch,opts=tuple(BUILDS)):
    need(len({t.name for t in batch})==len(batch),'Duplicate test')
    rows=[]
    binaries={}
    costs={}
    logs=[]
    with m4run.test_program('sentry.cpp',EXTRA) as (wd,tool,info):
        info['reader']=acquired.compile_collector(wd,tool,'m4/assemble.c')
        for name in ('step','collect'):
            costs[name]=earlier.table(tool('objdump','-d',name+'.o'))
            (wd/(name+'.cost')).write_text(costs[name])
        for opt in opts:
            binaries[opt]=compile_code(tool,wd,opt)
            for j in range(0,len(batch),36):
                group=batch[j:j+36]
                stimulus=('0' if opt=='rounded' else '1')+'\n'+''.join(t.line() for t in group)
                (wd/'jobs').write_text(stimulus)
                text=tool('bash','-ec','exec ./simulation <jobs')
                (WORK/f'sentry{opt}-{j}.log').write_text(text)
                stream=iter(text.splitlines())
                faults=next(stream)
                need(faults.split()[:3]==['faults','319','150'],'Incomplete damage injection')
                for t in group:rows.append(audit(t,stream,opt))
                need(next(stream,None) is None,'Trailing frames')
                logs.append(dict(opt=opt,start=j,count=len(group),negative=faults,
                          inputs=data_hash(stimulus.encode()),outputs=data_hash(text.encode())))
                (WORK/'sentry.csv').write_text(tab(rows))
                print(opt,j+len(group),len(rows),max(r['busy'] for r in rows),flush=True)
    info.update(monitor=binaries,logs=logs,labels=rf.FIELDS+BITS,
       timing={k:data_hash(v.encode()) for k,v in costs.items()},magnetic=digest(magnetic.SOURCE),
       setup={k:digest(HERE/k) for k in ('sentry.py','referee.py','joined.py','magnetic.py','frontend.py',
              'earlier.py','sensing.py','m4drive.py','m4run.py','arm_tools.py','ranges.py','acquired.py',
              'service.py','quiet.py','stage.py')},profiles=digest(ranges.stage.PROFILES))
    return rows,info

def summary(rows,info):
    for opt,meta in info['monitor'].items():
        block=[t for t in rows if t['compiler']==opt]
        worst={k:max(r[k] for r in block) for k in ('op','words','jumps','ordinary','busy','slow')}
        yield dict(build=opt,size=meta['bytes'],runs=len(block),frames=sum(t['frames'] for t in block),
                   changed=sum(t['first']!=t['ideal'] for t in block),
                   disagreements=sum(t['threshold_variants'] for t in block),
                   rotation_mA=max(t['rotation_mA'] for t in block),**worst,
                   busy_left=4000-worst['busy'],slow_left=4000-worst['slow'])


def verify(record=False):
    rows,info=run(list(cases()))
    stats=list(summary(rows,info))
    print(tab(stats),flush=True)
    need(len(rows)==1056 and all(r['frames']==72480 and r['runs']==176 for r in stats),'Replay coverage')
    variants=[r for r in rows if r['first']!=r['ideal']]
    need(len(variants)==1 and variants[0]['compiler']=='rounded' and
         variants[0]['fault']=='attenuate' and variants[0]['path']=='arm'
         and variants[0]['first']==182 and variants[0]['ideal']==181,'Threshold corner')
    corrected=[r for r in rows if r['compiler']!='rounded']
    need(not any(r['threshold_variants'] for r in corrected)
         and max(r['rotation_mA'] for r in rows)<13.,'Monitor rounding')
    for r in corrected:
        if r['group']=='rapid':
            flagged=r['path'].startswith('H') and r['target_A']<=.05
            need(r['first']==(40 if flagged else -1),'Review imposed acceleration trip')
        if r['group'] in ('still','ramp') or (r['group']=='drift' and r['mode']!=3):
            need(r['first']==r['first_off']==-1,'Unwanted veto')
        elif r['fault'] in ('both','backward') and r['speed_rad_s']==0.:
            need(r['first']==-1,'Shared error coverage changed')
        elif r['fault'] in ('once','common','zero','observer','timeout') or r['mode']==3:
            need(r['first']==r['origin'] and r['first_off']==r['origin']+2,'Incorrect veto delay')
    for key in ('ordinary','busy','slow'):
        d={r['build']:r[key] for r in stats}
        need(d['paired']<d['direct']<d['original'],'Review implementation cost')
    need(next(r for r in stats if r['build']=='paired')['slow']<3200,'Memory cost')
    tables={'sentry':rows,'sentry-summary':stats}
    info.update(reports={k:data_hash(tab(v).encode()) for k,v in tables.items()})
    for name,data in tables.items():save(EVIDENCE/(name+'.csv'),tab(data),record)
    save(EVIDENCE/'sentry.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
