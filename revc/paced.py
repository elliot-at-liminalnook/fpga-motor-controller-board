"""Replay clock corrections through switched current, capture and monitor paths."""
import argparse
from statistics import fmean
from math import sqrt
from . import request_report as rr
from .baseline import rounded,save,tab
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .variants import unique

d=rr.d
MODES=('fixed','long','short','zigzag','slow','fast')
FAULTS=('none','legacy','bit','other','slip','empty','miss')
FILES=('m4/clock_drive.hpp','network/discipline.hpp','m4/pacing.h')
CODES={0:0x5aa55aa5,-4:0x3cc33cc3,4:0xc33cc33c}
FIELDS='order elapsed_trim prior total codeword slip tracker observed_step observed_span'.split()
need(not set(FIELDS).intersection(rr.EXTRA+d.rf.FIELDS+d.sentry.BITS+d.FIELDS),'Column overlap')


def patch(root):
    def edit(file,*changes):
        path=root/'m4'/file
        body=path.read_text()
        for a,b in changes:body=unique(body,a,b)
        path.write_text(body)
    # The expected interval is separate from the actual counter. Reject
    # an invalid sequence before using it to partition the capture queue.
    edit('edges.h',('used,confirmed;', 'used,confirmed,spacing;'),
         ('in->now-h->last_time!=EDGE_TICKS','!in->spacing || in->now-h->last_time!=in->spacing'))
    edit('pairing.h',('#include "edges.h"','#include "edges.h"\n#include "pacing.h"'),
         ('snapshot,good;', 'snapshot,good,scheduled;'),
         ('unsigned checked=x->snapshot;','''f->spacing=decode_spacing(x->scheduled);
    if(!f->spacing)return SIGNAL;
    unsigned checked=x->snapshot;'''))
    path=root/'m4/pairing.h'
    need(path.read_text().count('EDGE_TICKS')==8,'Capture partition changed')
    path.write_text(path.read_text().replace('EDGE_TICKS','f->spacing'))
    edit('collector.hpp',('sizeof(FrameEdges)==208','sizeof(FrameEdges)==212'))

    # Shift only the final carrier end, and the ADC groups at negative
    # offsets relative to the next boundary. Keep all absolute timestamps.
    edit('live.cpp',('struct Controller {','#include "clock_drive.hpp"\nstruct Controller {'),
         ('    Coupling* coupling=nullptr;', '''    Correction pace;
    double length() const {return (ticks+pace.actual)*tick;}
    Coupling* coupling=nullptr;'''),
         ('unsigned end=start+2*c.cfg.half;','unsigned end=start+2*c.cfg.half+(j+1==carrier?pace.actual:0);'),
         ('if(at<0)at+=ticks;', 'if(at<0)at+=ticks+pace.actual;'),
         ('events.back().t<frame_s','events.back().t<length()'),
         ('double f=duration/frame_s;', 'double f=duration/length();'),
         ('        const double dt=frame_s/(1800.*oversample);\n',''),
         ('            if(coupling)coupling->begin(*this,j);','''            pace.step(j);
            const double dt=length()/(1800.*oversample);
            if(coupling)coupling->begin(*this,j);'''))
    path=root/'m4/live.cpp'
    need(path.read_text().count('ticks*frame+')==4,'Absolute tick count changed')
    path.write_text(path.read_text().replace('ticks*frame+','ticks*frame+pace.total+'))
    edit('stream.hpp',('frame*ticks+midpoint','frame*ticks+c.pace.total+midpoint+c.pace.cut_error'),
         ('adc==frame*ticks+last_conversion','adc==frame*ticks+c.pace.total+last_conversion'),
         ('x.now=cut+start;', 'x.now=cut+start;\n        x.scheduled=c.pace.expected;'),
         ('double duration=(c.frames-27)*frame_s;', 'double duration=c.frames*frame_s+(c.pace.total+c.pace.actual)*tick-27.*frame_s;'))
    edit('front.hpp',('time=frame*frame_s;','time=frame*frame_s+c.pace.total*tick;'))
    edit('sampled.hpp',('now==stamp[index]+ticks,',
         'now==stamp[index]+ticks+(index?c.pace.prior:c.pace.actual),'))
    edit('referee.cpp',
         ('angle_time=first+(timing+.5)*frame_s-filter;',
          'angle_time=first+(timing+.5)*frame_s-filter+(c.pace.total+c.pace.actual)*tick;'),
         ('s.time-due<=frame_s/', 's.time-due<=c.length()/'),
         ('++w.samples;\n            ++serial;\n            due=first+(serial+.5)*period;',
          '''++w.samples;
            ++serial;
            int following=serial/(2*pairs)>int(this->frame) ? c.pace.actual:0;
            due=first+(serial+.5)*period+(c.pace.total+following)*tick;'''))

    # Preserve the 32-period oscillator estimate using actual marker
    # history, including counter wrap. No inferred or fitted period.
    edit('check_request.hpp',
         ('    int previous=0;', '    int previous=0;\n    Correction* schedule=nullptr;'),
         ('        auto& s=c.ctrl.cfg;', '        c.pace.setup();schedule=&c.pace;\n        auto& s=c.ctrl.cfg;'),
         ('packet.now=0xfff00000u+3875u*unsigned(k+1);', 'packet.now=c.pace.at(k+1);'),
         ('packet.previous=packet.now-3875u;', 'packet.previous=c.pace.at(k);'),
         ('packet.older=packet.now-32u*3875u;', 'packet.older=c.pace.at(k-31);'),
         ('        for(auto w:packet.word)std::cout<<" "<<w;', '''        for(auto w:packet.word)std::cout<<" "<<w;
        auto& j=*schedule;
        std::cout<<" "<<j.order<<" "<<j.actual<<" "<<j.prior<<" "<<j.total
                 <<" "<<j.expected<<" "<<j.cut_error<<" "<<this->reader.tracker.fault
                 <<" "<<(packet.now-packet.previous)<<" "<<(packet.now-packet.older);'''))


def encode(t,f):
    mode,fault=f.split('_')
    return d.trial_text(t,f).rstrip()+f' {MODES.index(mode)} {FAULTS.index(fault)}\n'


def decode(t,lines):
    base=[]
    extra=[]
    for _ in range(d.LEN):
        row=next(lines).rsplit(' ',len(FIELDS))
        extra.append(dict(zip(FIELDS,map(int,row[1:]),strict=True)))
        base.append(row[0])
    rows=rr.extract(t,iter(base))
    for r,more in zip(rows,extra,strict=True):r.update(more)
    return rows


def run(jobs):
    return rr.run(jobs,variant=patch,extra=FILES,encode=encode,decode=decode)

def marker(clocks):
    # Round half upwards at positive times, exactly as a 155/336 ratio.
    return (clocks*155+168)//336


def planned(mode,j,total):
    if mode=='fixed':return 0
    if mode in ('long','short','zigzag'):
        return 16 if mode=='long' or mode=='zigzag' and j%2 else -16
    delta=(16 if mode=='slow' else -16)*j+((73*j+17)%403-201)-total
    return min(16,(abs(delta)+2)//4)*(-1 if delta<0 else 1)


def timeline(rows,mode,fault):
    total=prior=order=0
    history=[j*8400 for j in range(-31,1)]
    for k,r in enumerate(rows):
        j=k%20
        if j==0:
            units=planned(mode,k//20,total)
            if k>=260 and fault=='miss' and mode in ('slow','fast'):units=0
        code=CODES[0 if fault=='legacy' else order]
        if k==245:
            if fault=='empty':code=0
            if fault=='other':code=CODES[4 if order!=4 else -4]
            if fault=='bit':code^=1<<24
        scheduled=lambda j:(max(0,min(16,j-2))*abs(units)+8)//16
        order=(scheduled(j+1)-scheduled(j))*(-4 if units<0 else 4)
        elapsed=order
        if k==244 and fault=='miss':elapsed=0 if order==4 else 4
        slip=int(fault=='slip' and k==245)
        actual=[r[x] for x in FIELDS[:6]]
        need(actual==[order,elapsed,prior,total,code,slip],f'Schedule mismatch {mode} {fault} {k}')
        prior=elapsed
        total+=elapsed
        history.append((k+1)*8400+total)
        if r['rx']:
            delta=marker(history[-1])-marker(history[-2])
            span=marker(history[-1])-marker(history[-33])
            need((delta,span)==(r['observed_step'],r['observed_span']),'Marker conversion')
    return total


def assess(t,f,rows):
    base=d.audit(t,f,rows)
    mode,fault=f.split('_')
    total=timeline(rows,mode,fault)
    first=next((r['frame'] for r in rows if r['tracker']),-1)
    failed_at=-1
    if fault=='legacy':failed_at=next(r['frame']+1 for r in rows if r['order'])
    elif fault!='none':failed_at=245
    need(first==failed_at,'Capture failure not at predicted interval '+t.name)
    if first>=0:
        need(all(r['tracker']==4 for r in rows[first:]),'Capture rearmed unexpectedly')
        need(rows[first]['stop'] and base['off']==first+1,'Missed inhibit '+t.name)
    else:need(base['off']==-1,'False shutdown '+t.name)
    worst=max(rr.independent(t,f,r) for r in rows)
    need(worst<=1 and not any(r['report_bad'] for r in rows),'Monitor demand')
    def available(r):
        return rr.earlier.margin(r['middle'],r['captured'],r['tx'],64,r['latest'])+r['elapsed_trim']
    live=[r for r in rows if r['active']]
    margins=[available(r) for r in live]
    received=[r for r in rows if r['rx']]
    need(min(margins)>=0 and received,'Drive deadline or empty interval')
    amps=t.run.request
    rms=drift=maximum=''
    if first<0:
        errors=[r['winding']-sign*amps for sign,start in ((1,180),(-1,550)) for r in rows[start:start+70]]
        rms=sqrt(fmean(x*x for x in errors))
        drift=fmean(errors)
        maximum=max(map(abs,errors))
    return rounded(dict(name=t.name,path=t.path,A=amps,speed_rad_s=t.run.speed,mode=mode,problem=fault,
        first_bad=first,inhibited=base['off'],accepted=base['commands'],reported=len(received),
        altered=sum(bool(r['elapsed_trim']) for r in rows),sum_ticks=total,
        span_min=min(r['observed_span'] for r in received),span_max=max(r['observed_span'] for r in received),
        peak_A=base['peak_A'],positive_A=base['full_pos_A'],negative_A=base['full_neg_A'],
        plateau_rms_A=rms,plateau_bias_A=drift,plateau_peak_A=maximum,margin_ticks=min(margins),
        tx_ticks=max(r['tx'] for r in live),capture_ticks=max(r['captured'] for r in live),
        decoder_ticks=max(r['rx'] for r in live),sampling_lag_ns=max(r['jitter'] for r in live)))

def jobs():
    for path in d.rf.CONFIGS:
        motor='H' if path.startswith('H') else path
        for speed in (0.,-.25,.25):
            for request in ('zero',d.ranges.TINY[motor],'work','peak'):
                for mode in MODES:yield d.case(path,mode+'_none',request,speed)
        for fault in FAULTS[1:]:
            for mode in ('long','short','slow'):
                yield d.case(path,mode+'_'+fault)


def verify(record=False):
    import csv
    controls={}
    with (EVIDENCE/'request-report.csv').open() as s:
        for r in csv.DictReader(s):
            if r['issue']=='ok':
                controls[r['motor'],float(r['request_A']),float(r['speed_rad_s'])]=r
    baseline={}
    scores=[]
    examples=[]
    items=list(jobs())
    need(len({t.name for t,_ in items})==len(items)==360,'Trial inventory')
    for t,f,rows,info in run(items):
        mark=assess(t,f,rows)
        key=t.path,mark['A'],mark['speed_rad_s']
        if f=='fixed_none':
            before=controls[key]
            for key_new,key_old in (('positive_A','full_pos_A'),('negative_A','full_neg_A'),
                                    ('peak_A','peak_A'),('reported','received'),('inhibited','off')):
                need(float(before[key_old])==mark[key_new],'Reference changed '+key_new)
            baseline[key]=mark
        if mark['problem']=='none':
            mark['change_rms_mA']=1000*(mark['plateau_rms_A']-baseline[key]['plateau_rms_A'])
            mark['change_peak_mA']=1000*(mark['peak_A']-baseline[key]['peak_A'])
        else:mark['change_rms_mA']=mark['change_peak_mA']=''
        scores.append(rounded(mark))
        if len(scores)%24==0:print('Checked',len(scores),'drives',flush=True)
        if t.path=='H6' and t.run.speed>0 and t.run.request==30. and f in (
                'fixed_none','slow_none','long_legacy','short_miss','long_slip','slow_bit'):
            for r in rows:
                if r['frame']<24 or 219<=r['frame']<=264:
                    examples.append(dict(case=f,**{k:r[k] for k in
                        ('frame','active','stop','winding','grant','a','b','c',*FIELDS)}))
    need(len(scores)==len(items) and set(baseline)==set(controls),'Missing clock or control trial')
    info.update(trials=len(scores),frames=d.LEN*len(scores),
                sources={f:digest(HERE/f) for f in ('paced.py','request_report.py','dual_input.py',
                  'earlier.py','exchange.py','evidence/request-report.json','evidence/request-report.csv')},
                tables=[data_hash(tab(rows).encode()) for rows in (scores,examples)])
    save(EVIDENCE/'paced.csv',tab(scores),record)
    save(EVIDENCE/'paced-example.csv',tab(examples),record)
    save(EVIDENCE/'paced.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
