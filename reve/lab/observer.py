"""Bind angular evidence to independent deadline, journal and measured cadence."""
from . import renewal as r
from .renewal import (alternate as a,f,receipt,cc,check,digest,OUT,EVIDENCE,argparse,
                       tempfile,Path,csv,json)
from .split_fit import patch,fit,p
from .crest import tables
NAME='e_observer'
SOURCES=[*a.SOURCES,'rim.sv','indexed.sv','observer.sv']
INPUTS=[*r.INPUTS,r.__file__,__file__,f.RTL/'rim.sv',f.RTL/'observer.sv',
        EVIDENCE/'split.json',EVIDENCE/'split-dates.csv.gz','docs/rev-e/OBSERVER-TEST.md']
FUTURE=list(range(47))
NAMES=['bit']*40+['replay','range','freeze_shaft','freeze_both','skip','freeze_rim','reversed']


def inputs():
    # Preserve the exact older port for a simultaneous negative control.
    folder,keys=a.inputs()
    root=OUT/'observer'
    root.mkdir(exist_ok=True)
    for name in a.SOURCES:(root/name).write_bytes((folder/name).read_bytes())
    for k in ('rim.sv','observer.sv'):(root/k).write_bytes((f.RTL/k).read_bytes())
    text=(root/'rim.sv').read_text()
    text='`default_nettype none\n'+text[text.index('module e_rim_port'):]
    text=p.change(text,[('e_rim_port','e_indexed'),
         ('clk,reset,ss_n','clk,reset,pulse,ss_n'),
         ('wire broken=ss_n==transfer',
          '''// pulse marks tick zero of the new period.
    wire invalid_period=pulse ? (clock_count<399 || clock_count>401) : clock_count>=401;
    wire broken=invalid_period || ss_n==transfer'''),
         ('if(clock_count==399)begin\n                clock_count<=0;',
          'if(pulse)begin\n                clock_count<=1;')])
    (root/'indexed.sv').write_text(text)
    for k in SOURCES:keys[k]=digest(root/k)
    return root,keys


HEADER="""
static std::uint64_t report(unsigned index,unsigned count) {
    unsigned body=(index<<16)|(count<<4)|12;
    unsigned v=195;
    for(int j=31;j>=0;j--)v=((v<<1)^((((body>>j)^(v>>7))&1u)?7u:0u))&255u;
    return (std::uint64_t(body)<<8)|v;
}
"""
PINS="""
                int i=j/3;
                int raw_count=i/3;
                int location=raw_count;
                if(i>=70 && (inject==42 || inject==43))raw_count=69/3;
                if(i>=70 && (inject==43 || inject==45))location=69/3;
                int sequence=i;
                if(i==70 && inject==40)--sequence;
                if(i==70 && inject==41)raw_count=3200;
                if(i==70 && inject==44)raw_count+=4;
                std::uint64_t word=report(sequence,raw_count%3200);
                if(i==70 && inject>=0 && inject<40)word^=std::uint64_t(1)<<inject;
                unsigned quarter=(location*3/25)&3;
                unsigned beams=quarter^(quarter>>1);
                core.beam_a=inject==46 ? beams&1:beams>>1;
                core.beam_b=inject==46 ? beams>>1:beams&1;
                if(j==210)change_at=time;
"""
RUN="""
                    int offset=t>=120 && t<200?(t-120)/2:-1;
                    core.shaft=offset<0?0:(word>>(39-offset))&1;
                    core.offer=int((time+slot)%5!=0);
                    core.rx=int((time+epoch)%3==0);
"""
TRAP="""
                    if(core.legacy_conflict && conflict<0)conflict=time;
                    if(core.angular_fault && failed<0)failed=time;
"""


def program():
    root,keys=inputs()
    original=(f.LAB/r.JOB).read_text()
    src=p.change(original.replace('Ve_renewed','Ve_observer'),[
        ('int main(',HEADER+'int main('),
        ('while(in>>id>>n','int inject;\n    while(in>>inject>>id>>n'),
        ('core.clk=0;core.reset=1;', 'int failed=-1,conflict=-1,change_at=-1; core.clk=0;core.reset=1;'),
        ('int j=60*epoch+slot;', 'int j=60*epoch+slot;'+PINS),
        ('core.clk=0;\n                    core.consent=', 'core.clk=0;'+RUN+'core.consent='),
        ('core.clk=1;core.eval();++levels;', 'core.clk=1;core.eval();++levels;'+TRAP),
        ('<<c<<","<<changed','<<c<<","<<changed<<","<<conflict<<","<<failed<<","<<change_at')])
    path=root/'union.cpp'
    path.write_text(src)
    keys[path.name]=digest(path)
    return f.compile_model(NAME,[root/k for k in SOURCES],path,['-DREVE_TEST','-DE_AUDIT']),keys


def judge(groups,data):
    results=[]
    control=iter(tables('split-dates'))
    for idx,(inject,model)in enumerate(groups):
        records=[]
        for n in range(model.length):
            row=next(data)
            check(row['case']==idx and row['epoch']==n,'mixed trials')
            if inject<0:
                q=next(control)
                check(all(int(q[k])==row[k]for k in r.COLS),('observer mismatch',model,n,row,q))
            records.append(row)
        v=records[-1]
        key=model.name if inject<0 else NAMES[inject]
        if inject<0:r.assess(model,idx,records)
        t0=v['change_at']
        if inject==46:
            check(81*399+200<=v['failed']<=81*401+205 and v['first']==-1,('A/B reversed',v))
        elif inject<0 or inject==43:
            check(v['failed']==-1 and (inject<0 or v['off']==-1),('motion',model,v))
        else:
            check(0<v['first']<t0<v['failed']<=v['off']<=v['failed']+2,('veto timing',key,v))
            if inject in (42,45):
                # Independent total displacement relative to its extrema.
                distances=[]
                for n in range(140):
                    old=min(69,n)//3
                    shaft=old if inject==42 else n//3
                    beam=old if inject==45 else n//3
                    value=3*shaft-25*(beam*3//25)
                    distances.append(value)
                    if max(distances)-min(distances)>44:break
                check(n*1197+200<=v['off']<=n*1203+205,(key,v,n))
            else:check(v['off']<=t0+204,('delayed response',v))
        results.append(dict(case=idx,name=key,inject=inject,ppm=model.ppm,trim=model.trim,
            first=v['first'],off=v['off'],corrections=v['adjusted'],legacy=v['conflict'],
            failed=v['failed'],after=v['off']-t0 if v['failed']>=0 and v['off']>=0 else -1,
            missed=int(inject>=0 and v['failed']<0)))
    check(next(control,None)is None and next(data,None)is None,'trailing data')
    return results


def run(record=False):
    exe,keys=program()
    groups=[(-1,t)for t in r.scenarios(False)]+[(k,r.Case('valid',ppm=-100,trim=1))for k in FUTURE]
    entries=[]
    with tempfile.TemporaryDirectory(dir=OUT)as wd:
        src,dst=Path(wd)/'in',Path(wd)/'out'
        count=0
        with src.open('w')as fd:
            for i,(mode,model)in enumerate(groups):
                fd.write(str(mode)+' ')
                count+=r.emit(fd,i,model)
        levels=int(f.simulate(exe,src,dst,timeout=1200).split()[-1])
        check(levels==count*2+8*len(groups),'clock coverage')
        with dst.open()as output:
            for row in csv.reader(output):
                entries.append(dict(zip([*r.COLS,'conflict','failed','change_at'],map(int,row),strict=True)))
        results=judge(groups,iter(entries))
        out=cc.write('observer',[('tests',results,False),('dates',entries,True)],record)
        receipt('observer',INPUTS,dict(compile=json.loads((exe.parent/'inputs.json').read_text()),
             sources=keys,request=digest(src),answer=digest(dst),levels=levels,trials=len(groups)),record,out)


def routes(record=False):
    loc,hashes=inputs()
    with patch.object(f,'RTL',loc),patch.object(fit,'TOP',NAME),patch.object(fit,'SAFETY',(
          *fit.SAFETY,'selected_n','shift_clock')):
        rows,meta=fit.fit('observer',SOURCES)
    out=cc.write('observer',[('fit',rows,False)],record)
    receipt('observer_fit',INPUTS,dict(built=hashes,routes=meta),record,out)


if __name__=='__main__':
    g=argparse.ArgumentParser(description=__doc__)
    g.add_argument('--record',action='store_true')
    g.add_argument('--routes',action='store_true')
    options=g.parse_args()
    (routes if options.routes else run)(options.record)
