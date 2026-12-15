"""Join the limited clock plan, fine motor timer, monitored request and captured edges."""
import argparse
from statistics import fmean
import math
from . import paced as p
from .baseline import rounded,save,tab
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical
from .variants import unique

rr=p.rr
d=p.d
FILES=(*p.FILES,'network/limited.hpp','m0/quick_edge.c','m4/observed.hpp')
EXTRA='pulse_bad pulse_cost pulse_seq pulse_status rise0 rise1 rise2 fall0 fall1 fall2'.split()
FAULTS=('clean','wide','small','third','swap','last','ago','missing','shift','old')
CASES={'still':(0,0),'plus':(1,1),'minus':(2,-1),'alternate':(3,1),'lag':(4,1),'lead':(5,-1)}
DEN=8400*32


def patch(root):
    p.patch(root)
    def edit(name,*steps):
        path=root/'m4'/name
        s=path.read_text()
        for a,b in steps:s=unique(s,a,b)
        path.write_text(s)
    edit('clock_drive.hpp',
        ('network/discipline.hpp','network/limited.hpp'),
        ('sync_test::Discipline','sync_test::Limited'),
        ('mode==1?64:mode==2?-64:mode==3?(epoch%2?64:-64):0',
         'mode==1?32:mode==2?-32:mode==3?(epoch%2?32:-32):0'),
        ('''    static unsigned stamp(int clocks) {
        return 0xfff00000u+unsigned(std::lround(clocks*(77.5/168.)));
    }''','''    double rate=0.,jitter=0.,edge_ns=0.;
    int issue=0,at_frame=0,trial=-1;
    double move(int k) const {return (k%2?-jitter:jitter);}
    unsigned stamp(int clocks,int index) const {
        return 0xfff00000u+2u+unsigned(std::int64_t(std::floor((clocks/168.+move(index))*rate)));
    }'''),
        ('        for(int j=-31;j<=0;++j)history[j+32]=stamp(8400*j);','''        int skew;
        require(bool(std::cin>>skew>>issue>>at_frame) && skew>=-1 && skew<=1 &&
             issue>=0 && issue<=9 && at_frame>=20 && !fault,"bounded drive");
        rate=77.5*(1.+skew*.0001)/(1.-skew*.0001);
        jitter=skew*.1;
        edge_ns=skew?6.:0.;
        for(int j=-31;j<=0;++j)history[j+32]=stamp(8400*j,j);'''),
        ('stamp((k+1)*8400+total+actual)','stamp((k+1)*8400+total+actual,k+1)'))
    edit('check_request.hpp',
         ('    PulsePacket packet{};', '    PulsePacket packet{};\n    Anticipated target{};'),
         ('            result=received.bad;', '            result=received.bad;\n            target=received;'))
    edit('paired_input.cpp',
         ('#include "check_request.hpp"','#include "observed.hpp"'),
         ('Checked<Magnetic>', 'Observed<Magnetic>'), ('Checked<Joined>', 'Observed<Joined>'))
    edit('step.c',*((f'out->v{k}*s->half+.5f',f'out->v{k}*(s->half*16u)+.5f') for k in 'uvw'))
    edit('share_request.h',*((f'2u*out->pulse[{k}]',f'((out->pulse[{k}]+4u)>>3)') for k in range(3)),
         ('The actual timer in this trial is integer.', 'The timer has sixteen subdivisions per processor clock.'))
    edit('live.cpp',('for(auto& v:c.pending)v=s.half/2;', 'for(auto& v:c.pending)v=s.half*8u;'),
         ('unsigned t=c.pending[k];','''double t=c.pending[k]/16.;
                    if(pace.trial==pace.at_frame && k==1) {
                        if(pace.issue==1 || (pace.issue==3 && j==2))t+=t>700.?-8.:8.;
                        if(pace.issue==2)t+=t>700.?-.5:.5;
                    }'''))


def encode(t,f):
    timing,damage,at=f.split('_')
    plan,osc=CASES[timing]
    return d.trial_text(t,f).rstrip()+f' {plan} 0 {osc} {FAULTS.index(damage)} {at}\n'


def decode(t,lines):
    base=[]
    extras=[]
    for _ in range(d.LEN):
        row=next(lines).rsplit(' ',len(EXTRA))
        extras.append(dict(zip(EXTRA,map(int,row[1:]),strict=True)))
        base.append(row[0])
    rows=p.decode(t,iter(base))
    for r,x in zip(rows,extras,strict=True):r.update(x)
    return rows


def run(items):
    with rr.build(variant=patch,extra=FILES) as (wd,tool,info):
        info['edge_program']=rr.ex.single(wd,tool,'quick','m0/quick_edge.c','edge_stage',rr.sentry.M0)
        info['runs']=[]
        for i in range(0,len(items),8):
            group=items[i:i+8]
            text=''.join(encode(t,e) for t,e in group)
            wire=b''.join(d.traffic(t,e) for t,e in group)
            (wd/'jobs').write_text(text)
            (wd/'traffic').write_bytes(wire)
            result=tool('bash','-ec','exec ./simulation <jobs')
            info['runs'].append(dict(stimuli=data_hash(text.encode()),traffic=data_hash(wire),
                                    response=data_hash(result.encode())))
            lines=iter(result.splitlines())
            for t,f in group:yield t,f,decode(t,lines),info
            need(next(lines,None) is None,'Excess monitor output')


def clock(rows,timing):
    variant,skew=CASES[timing]
    mode=p.MODES[variant]
    rate=77.5*(1.+skew*.0001)/(1.-skew*.0001)
    def stamp(k,total):
        time=(8400*k+total)/168.+(.1 if k%2==0 else -.1)*skew
        return math.floor(time*rate)
    marks=[stamp(k,0) for k in range(-31,1)]
    total=old=0
    for k,r in enumerate(rows):
        j=k%20
        if not j:
            change=max(-8,min(8,p.planned(mode,k//20,total)))
            count=8
        elapsed=0
        if 2<=j<18:
            count+=abs(change)
            if count>=16:
                elapsed=4 if change>0 else -4
                count-=16
        need(r['order']==r['elapsed_trim']==elapsed and r['total']==total and
             r['codeword']==p.CODES[old] and not r['tracker'],'Clock tracking')
        old=elapsed
        total+=elapsed
        marks.append(stamp(k+1,total))
        if r['rx']:
            need((r['observed_step'],r['observed_span'])==
                 (marks[-1]-marks[-2],marks[-1]-marks[-33]),'Counter reference')


def check_capture(before,r):
    # This reference unpacks the word independently of the monitor's
    # decoder. The integer comparisons avoid rounding at the threshold.
    if r['pulse_status']!=63 or r['pulse_seq']!=r['frame']:return 64,0,0
    bits=sum(before[f'w{j}']<<(16*j) for j in range(8))
    period=before['observed_span']
    bad=widest=farthest=0
    for j in range(3):
        left,right=r[f'rise{j}'],r[f'fall{j}']
        if not 0<=left<right<1335:return 128,0,0
        code=bits>>(56+12*j)&4095
        error=abs((right-left)*DEN-(2790-code)*period)
        center=abs((left+right)*DEN-2810*period)
        widest=max(widest,error)
        farthest=max(farthest,center)
        if 4*error>11*DEN:bad|=256<<j
        if center>32*DEN:bad|=2048<<j
    return bad,widest/DEN,farthest/DEN

def assess(t,f,rows):
    timing,damage,start=f.split('_')
    at=int(start)
    stats=d.audit(t,f,rows)
    clock(rows,timing)
    seen=0
    widest=farthest=0
    bad=-1
    margin=99999
    for k,r in enumerate(rows):
        # Independent conversion of the measured 1/16 timer positions
        # to nearest half-tick reports. The packet decoder checks the
        # remainder of the command and report contract unchanged.
        encoded={c:math.floor(r[c]/8.+.5)/2. for c in 'abc'}
        need(rr.independent(t,f,{**r,**encoded})<=1,'Wrong demand report')
        if r['active']:
            left=rr.earlier.margin(r['middle'],r['captured'],r['tx'],64,r['latest'])
            margin=min(margin,left+r['elapsed_trim'])
        if not k or not r['active']:
            need(not r['pulse_cost'] and not r['pulse_bad'],'Missing precondition')
            continue
        need(r['pulse_cost']>0,'No evaluation on active output')
        seen+=1
        verdict,width,center=check_capture(rows[k-1],r)
        need(verdict==r['pulse_bad'],'Receiver disagreement')
        if verdict:
            need(k==at and bad<0,'Unexpected pulse veto')
            bad=k
        widest=max(widest,width)
        farthest=max(farthest,center)
    off=stats['off']
    if bad>=0:need(off==at+1,'Veto timing')
    if damage in ('wide','missing','shift','old'):need(bad==at,'Mandatory detection')
    if damage=='third':need(bad<0,'Third cycle affected first-cycle verdict')
    need(margin>=0 and seen>0,'Compute allowance')
    if damage=='clean':
        need(off<0 and bad<0 and widest<=2.75 and farthest<=32,'False shutdown')
    rms=peak=''
    if off<0:
        errors=[r['winding']-sign*t.run.request for sign,start in ((1,180),(-1,550))
                for r in rows[start:start+70]]
        rms=sqrtmean(errors)
        peak=max(map(abs,errors))
    return rounded(dict(name=t.name,path=t.path,A=t.run.request,speed_rad_s=t.run.speed,
        clock=timing,fault=damage,at=at,seen=seen,veto=bad,off=off,after=off-at if off>=0 else '',
        max_width_ticks=widest,max_sum_ticks=farthest,margin_ticks=margin,
        peak_A=stats['peak_A'],positive_A=stats['full_pos_A'],negative_A=stats['full_neg_A'],
        plateau_rms_A=rms,plateau_peak_A=peak,monitor_cost=max(r['pulse_cost'] for r in rows),
        report_cost=max(r['rx'] for r in rows),motor_cost=max(r['tx'] for r in rows)))


def sqrtmean(x):
    return math.sqrt(fmean(y*y for y in x))


def jobs():
    for path in d.rf.CONFIGS:
        motor='H' if path.startswith('H') else path
        for speed in (0.,-.25,.25):
            for amps in ('zero',d.ranges.TINY[motor],'work','peak'):
                for key in CASES:yield d.case(path,key+'_clean_240',amps,speed)
        for key in ('still','lag','lead'):
            for at in (240,360):
                for fault in FAULTS[1:]:yield d.case(path,f'{key}_{fault}_{at}')


def verify(record=False):
    import csv
    with (EVIDENCE/'paced.csv').open() as f:
        old={(r['path'],float(r['A']),float(r['speed_rad_s'])):float(r['plateau_rms_A'])
             for r in csv.DictReader(f) if r['problem']=='none' and r['mode']=='fixed'}
    controls={}
    records=[]
    points=[]
    items=list(jobs())
    need(len({t.name for t,_ in items})==len(items)==504,'Inventory')
    for t,f,rows,info in run(items):
        score=assess(t,f,rows)
        key=t.path,score['A'],score['speed_rad_s']
        before=old[key]
        matched=key+(score['clock'],)
        if score['fault']=='clean':
            controls[matched]=[r['winding'] for r in rows]
        at=score['at']
        stop=min(at+20,score['off'] if score['off']>=0 else len(rows))
        change=[abs(rows[k]['winding']-controls[matched][k]) for k in range(at,stop)]
        need(rows[at-1]['winding']==controls[matched][at-1],'Mismatched control')
        score.update(fixed_rms_A=before,peak_change_A=max(change),first_change_A=change[0],
                     compared=stop-at)
        records.append(rounded(score))
        if len(records)%24==0:print('Cases',len(records),flush=True)
        if t.path=='H6' and t.run.speed>0 and t.run.request in (30.,.05) and score['clock']=='lag' and at==240:
            for r in rows:
                if score['fault']!='clean' and not at-4<=r['frame']<=at+20:continue
                points.append(dict(case=f,A=t.run.request,**{k:r[k] for k in
                   ('frame','active','winding','estimate','grant','peak','a','b','c','order','total',
                    'observed_span','tracker','off','closed','report_bad',*EXTRA)}))
    need(len(records)==len(items) and len(controls)==288,'Missing drives')
    info.update(trials=len(items),frames=d.LEN*len(items),
         sources={name:digest(HERE/name) for name in ('observed.py','paced.py','request_report.py',
                   'dual_input.py','earlier.py','exchange.py','evidence/paced.csv','evidence/correction.json')},
         tables=[data_hash(tab(x).encode()) for x in (records,points)])
    save(EVIDENCE/'observed.csv',tab(records),record)
    save(EVIDENCE/'observed-traces.csv',tab(points),record)
    save(EVIDENCE/'observed.json',canonical(info),record)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
