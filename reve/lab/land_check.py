"""Check the actual local reflex at 2 kHz, then its shaped reference before every update."""
from dataclasses import dataclass
from . import leg_gain as g
from .leg_gain import fl,l,m,o,s,check,json,np,product,replace,receipt,argparse,EVIDENCE
from .records import ROOT,OUT,digest
from .toe import ct,patch

INPUTS=[*g.INPUTS,g.__file__,__file__,EVIDENCE/'leg_gain_fresh.json',
        EVIDENCE/'leg_gain_fresh-cases.csv.gz','docs/rev-e/LAND-CHECK-TEST.md',
        'reve/lab/land_check.hpp','reve/controller/land_check.h','reve/controller/standing.h',
        'reve/controller/tandem.h','reve/controller/observation.h']
MODES=('normal arrival freeze offset latency compliant shared cache wait '
       'profile feed early shaped quiet missing damaged old late time '
       'stop retag reversed creep power both').split()
FIELDS=('position age word read_um request proposal issued estimate reason match '
        'delta due host sensor previous altered vertical travel load peak').split()
PREFIX='land_check'
SET=None
ORIGINAL=o.extend
MUTATE="""
            permit.sense(i,packet,electric.history[(electric.head-8u)&15u],seen);
            using permit_test::Change;
            using permit_test::change;
            if(change==Change::profile && i>=300)plan.rate=30.f;
"""
COMMAND="""
            if(change==Change::feed && i>=300)act=std::min(31.5,act+2.);
            if(change==Change::early && i>=160 && i<200)act=4.;
            if(change==Change::reversed && i>=300)act=-act;
            if(change==Change::quiet && i>=300 && act>1.)act-=.002;
"""
CHECK="""
        if(permit_test::change==permit_test::Change::shaped && i==4203)output+=1000;
        permit.verify(i,act,output);
"""


def instrument(body):
    # Patch in the scratch folder. Preserve the original controller, tap each
    # actual encoder word on receipt. The ring also retains stationary warm-up.
    work=OUT/'area_drive'
    change=s.f.a.changed
    source=(ROOT/'reve/lab/rotary.hpp').read_text()
    raw=change(source,('int enabled=0;', 'int enabled=0;mutable unsigned history[16]{},head=0;'),
        ('value|=e_odd16','if(permit_test::lose_rotor && id>=settle+300u)value=history[(head-1u)&15u];\n'
         '        history[head++&15u]=value;value|=e_odd16'))
    (work/'rotary.hpp').write_text('namespace permit_test { inline thread_local bool lose_rotor; }\n'+raw)
    bridge=work/'bench.hpp'
    bridge.write_text(change(bridge.read_text(),('"../../lab/rotary.hpp"','"rotary.hpp"')))
    return '#include "../../lab/land_check.hpp"\n'+change(ORIGINAL(body),
        ('EFoot state{};', 'permit_test::Inspect permit(motor.tracker->encoder_sign); EFoot state{};'),
        ('if(e_touchdown(',MUTATE+'            if(e_touchdown('),
        ('act=state.amps;', 'act=state.amps;'+COMMAND),
        ('if(peak_ground>0.', 'permit.physical(i,x.up,x.displacement(),peak_ground,data.peak);\n'
                              '        if(peak_ground>0.'),
        ('force=output*.001;',CHECK+'        force=output*.001;'))


def library():
    global SET
    with patch.object(o,'extend',instrument):
        meta=o.library()
    SET=ct.CDLL(str(OUT/'bin/arrival.so')).set_land_check
    SET.argtypes=[ct.c_int,ct.c_void_p,ct.c_int,ct.c_int]
    SET.restype=ct.c_int
    meta['tap']={k:digest(OUT/'area_drive'/k)for k in ('bench.hpp','rotary.hpp')}
    text=(ROOT/'reve/lab/land_check.hpp').read_text()
    names=text.split('enum class Change {')[1].split('}')[0]
    check([x.strip()for x in names.split(',')]==MODES,'injection identifiers')
    return meta


@dataclass(frozen=True)
class Event(o.Boot):
    variant:str='normal'

    def adapt(self,z,r,law):
        z,r,law=super().adapt(z,r,law)
        if self.variant in ('freeze','shared','both'):law=replace(law,frozen=300)
        if self.variant=='power':law=replace(law,bus=39.6)
        return z,r,law


def run_one(i,mode,lot):
    log=np.full((l.N,len(FIELDS)),np.nan)
    check(not SET(MODES.index(mode),log.ctypes.data,l.N,len(FIELDS)),'setup')
    case={'arrival':'fast','latency':'lying'}.get(mode,'standard')
    config=g.trial(i,10055,lot,case=case)
    guard=Event(**vars(config),variant=mode)
    wire=s.equipment
    def equipment(*args):
        original=wire(*args)
        return replace(original,volts=39.6)if mode=='power'else original
    with patch.object(s,'equipment',equipment):
        rows,_=m.evaluate((i,guard,1.5 if mode=='arrival' else 1.2,0.))
    row=rows[0]
    n=row['n']
    check(n>0 and np.isfinite(log[:n]).all(),'frame count')
    samples={k:(v.astype(np.int32)if j<16 else v)
            for j,(k,v)in enumerate(zip(FIELDS,log[:n].T,strict=True))}
    check(abs(max(samples['load'])-row['ground'])<1.e-6,'load tap')
    return row,samples


def first(mask):
    v=np.flatnonzero(mask)
    return int(v[0])if len(v)else -1


def sustained(v):
    k=first(v)
    check(k<0 or np.all(v[k:]==v[k]),'decision became unlatched')
    return k


def extract(i,mode,lot):
    y,a=run_one(i,mode,lot)
    def onset(k):return sustained(a[k])
    blocked=onset('reason')
    disagree=onset('match')
    last=blocked if blocked>=0 else y['n']
    compare=np.abs(a['request'][:last:10]-a['proposal'][:last:10])
    slip=np.abs(a['issued'][:last]-a['estimate'][:last])
    when=first(a['reason']+a['match'])
    over=first(abs(a['issued'])>31500)
    before=a['issued'][:when if when>=0 else y['n']]
    result=dict(lot=lot,index=i,change=mode,n=y['n'],reason=int(max(a['reason'])),blocked=blocked,
       mismatch=int(max(a['match'])),voted=disagree,first=when,excess=over,
       peak_delta=max(abs(a['altered'])),max_before=max(abs(before),default=0),
       first_displaced=first(a['travel']>.001),first_high=first(a['peak']>42.07350427),
       first_outside=first(a['travel']>.065),max_v=max(abs(a['vertical'])),
       command_delta=max(compare,default=0),applied_delta=max(slip,default=0),
       rejected_by_flat=int(sum(abs(a['issued'])>6.1)),
       **{k:y[k]for k in ('touch','alarm','peak_frame','ground','stroke_mm','end_max_mm_s',
                          'peak_A','low','high','status','impact','stable','clear','effort')})
    return result,a


def produce(job):
    i,mode,lot=job
    row,history=extract(i,mode,lot)
    report=[]
    if i in (13360,13361) or mode in ('normal','both','shared','freeze','arrival','latency','creep'):
        for j in range(row['n']):
            if j>=800 and j%10 and abs(j-row['first'])>6:continue
            report.append(dict(index=i,change=mode,frame=j,**{k:v[j]for k,v in history.items()}))
    return [row],report

def evidence(records):
    out=[]
    for name in MODES:
        rows=[r for r in records if r['change']==name]
        positive=[r['first']for r in rows if r['first']>=0]
        out.append(dict(change=name,n=len(rows),sequences=sum(r['n']for r in rows),
             rejected=sum(bool(r['reason'])for r in rows),
             dual=sum(bool(r['mismatch'])for r in rows),any_alarm=len(positive),
             first_min=min(positive,default=-1),first_max=max(positive,default=-1),
             clear=sum(r['clear']for r in rows),
             no_alarm_failed=sum(not r['clear']and r['first']<0 for r in rows),
             early=sum(r['alarm']>=0 and r['alarm']<=r['touch']for r in rows),
             warning=sum(r['impact']for r in rows),
             movement=max(r['stroke_mm']for r in rows),
             max_command_error=max(r['command_delta']for r in rows),
             max_shaped_error=max(r['applied_delta']for r in rows),
             max_change=max(r['peak_delta']for r in rows),
             above_old=sum(r['rejected_by_flat']for r in rows)))
    return out


def run(record=False,workers=1):
    import gzip,csv
    meta=library()
    # Instrumentation must not change an existing valid trajectory.
    with gzip.open(EVIDENCE/'leg_gain_fresh-cases.csv.gz','rt')as stream:
        prior=[r for r in csv.DictReader(stream)if int(r['device']) in (13160,13180,13200,13223)
            and r['case']=='standard'and int(r['id'])==10055 and float(r['L'])==0.
            and float(r['spring'])==28.]
    check(len(prior)==4,'missing paired records')
    identical=0
    for ref in prior:
        now,detail=run_one(int(ref['device']),'normal','confirmation')
        for key,expected in ref.items():
            check(expected==str(now[key]),('trajectory changed',key,expected,now[key]))
            identical+=1
    jobs=list(product(range(13360,13392),MODES,['confirmation']))
    rows,signals=s.a.collect(jobs,produce,workers)
    summary=evidence(rows)
    files=g.p.cc.write(PREFIX,[('summary',summary,False),('cases',rows,True),
                                ('signals',signals,True)],record)
    receipt(PREFIX,INPUTS,dict(build=meta,n=len(jobs),samples=sum(r['n']for r in rows),
                 verified_against_original=identical),record,files)
    for u in summary:print(*(u[k] for k in 'change rejected dual any_alarm clear early warning'.split()))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
