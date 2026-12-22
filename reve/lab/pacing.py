"""Isolate the pacing experiment. Preserve the compiled fixed monitor and recorder."""
import argparse
import json
from unittest.mock import patch
from . import recorder as rec
from .recorder import f,check,OUT,fit,receipt,EVIDENCE,digest,cc

SOURCES=[*fit.SOURCES,'reduced.sv','pace.sv']
INPUTS=[*rec.INPUTS,rec.__file__,__file__,f.RTL/'pace.sv',f.RTL/'reduced.sv',
        'docs/rev-e/PACING-TEST.md']


def change(text,replacements):
    for src,new in replacements:
        check(text.count(src)==1,src)
        text=text.replace(src,new)
    return text


def build():
    dst=OUT/'pace'
    dst.mkdir(exist_ok=True)
    files={name:(f.RTL/name).read_text() for name in SOURCES}
    # Arrival, all wire decisions, the startup sequence and trigger stay in place.
    files['monitor.sv']=change(files['monitor.sv'],[
        ('output reg trigger','output reg trigger, output wire extend,shorten'),
        ('wire finish=tick==399;', '''wire finish=tick==399;
    wire drift,alive;'''),
        ("tick<=finish ? 9'd0 : tick+1'b1;",
         "tick<=finish ? 9'd0 : extend ? tick : shorten ? 9'd392 : tick+1'b1;"),
        ('wire [11:0] violations;', '''e_pace phase(.clk(clk),.reset(reset),.marker(arrival),
         .tick(tick),.extend(extend),.shorten(shorten),.drift(drift));
    wire [11:0] violations;'''),
        ('wire broken=', 'wire broken=drift || '),
        ('e_rearm guard(','''e_deadline absolute(.clk(clk),.reset(reset),.consent(consent),
            .accepted(update),.within_time(alive));
    e_rearm guard('''),
        ('.command_ok(fresh)', '.command_ok(fresh && alive)')])
    files['capture.sv']=change(files['capture.sv'],[
        ('input wire cs_n,bclk,','input wire extend,shorten,cs_n,bclk,'),
        ("end else tick<=tick+1'b1;","end else tick<=extend ? tick : shorten ? 9'd392 : tick+1'b1;")])
    files['scope.sv']=change(files['scope.sv'],[
        ('wire [11:0] violations;', 'wire extend,shorten;\n    wire [11:0] violations;'),
        ('e_monitor guard(', 'e_monitor guard(.extend(extend),.shorten(shorten),'),
        ('journal(.clk', 'journal(.extend(extend),.shorten(shorten),.clk'),
        ('e_monitor other(', 'e_monitor other(.extend(),.shorten(),')])
    # Apply identical pins to both generated voters. Stop each window on
    # the returned trigger. A separate event model checks every observed length.
    files['paced.cpp']=change((f.LAB/'scope.cpp').read_text(),[
        ('hard,echo;','hard,echo,second,mode;'),
        ('>>hard>>echo)', '>>hard>>echo>>second>>mode)'),
        ('for(int t=0;t<400;t++) {','''int t=0,denied=-1;
        for(;t<405;t++) {'''),
        ('core.marker=echo>=0 && t>=echo && t<echo+3;',
         'core.marker=(echo>=0 && t>=echo && t<echo+3) || (second>=0 && t==second);'),
        ('core.renew=renew && t==32;', 'core.renew=(renew && t==32) || (mode==1 && t>=32) || mode==2;'),
        ('core.clk=1;check();observed+=core.permit;',
         '''core.clk=1;check();observed+=core.permit;
            if(start && !core.permit && denied<0)denied=t;
            if(core.trigger)break;'''),
        ('record<<start', 'need(t>=398 && t<=400,"missing or extra trigger");\n        record<<t+1<<" "<<denied<<" "<<start')])
    out={}
    for name,text in files.items():
        p=dst/name
        p.write_text(text)
        out[name]=digest(p)
    return dst,out


def compile_both():
    dest,out=build()
    programs={}
    for kind in ['fixed','track']:
        sources=fit.SOURCES if kind=='fixed' else [dest/name for name in SOURCES[:-2]+['pace.sv']]
        programs[kind]=f.compile_model('e_scope',sources,dest/'paced.cpp',['-DREVE_TEST','-DE_TWIN'])
    return programs,out


def place(record=False):
    path,keys=build()
    with patch.object(f,'RTL',path),patch.object(fit,'TOP','e_reduced'):
        rows,data=fit.fit('paced',SOURCES)
    out=cc.write('pacing',[('fit',rows,False)],record)
    receipt('pacing_fit',INPUTS,dict(rtl=keys,data=data),record,out)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--fit',action='store_true')
    q=cli.parse_args()
    if q.fit:place(q.record)
    else:print(compile_both())
