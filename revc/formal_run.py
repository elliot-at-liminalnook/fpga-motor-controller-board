"""Revision C formal evidence from authenticated sources in an offline namespace."""
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import argparse
import os
import re
import sys
import tempfile
from .upstream import source,dependencies,isolate,IMPORT
from .held import HERE,WORK,EVIDENCE,ROOT,need,digest,canonical,data_hash
from .baseline import save

FORM=HERE/'formal'
ABC=IMPORT/'formal/abc'
ABC_HASH='e55dd942a9fb66a847c52709cbc94c6e65d0d2ba4beccf876086d060cd6bbd40'


@dataclass(frozen=True)
class Check:
    key:str
    test:str
    top:str
    mode:str
    depth:int=15
    expected:str='PASS'
    engine:str=''

    @property
    def task(self):
        backend=self.engine or ('abc pdr' if self.mode=='prove' else 'smtbmc z3')
        return f'''[options]
mode {self.mode}
depth {self.depth}
timeout 100

[engines]
{backend}

[script]
read -formal -sv case.sv
prep -top {self.top} -flatten{'; memory_map; opt_clean' if self.top=='digits_proof' else ''}

[files]
case.sv
'''


def change(s,old,new):
    need(s.count(old)==1,'Changed mutation boundary '+old[:64])
    return s.replace(old,new)


def clarke():
    from .clarke import CORE,HDL,wide
    proof=(FORM/'clarke.svh').read_text()
    def instrument(path,width,mutate=False):
        # Bind only to the actual multiplier input at stage 5. The sine
        # table is uninitialized for this proof. It cannot affect the result.
        s=change(path.read_text(),'initial $readmemh("sin1024.hex", rom);','')
        port='{{'+str(27-width)+'{ma_n['+str(width-1)+']}}, ma_n}'
        s=change(s,'.a('+port+')','.a(dsp_a)')
        if mutate:
            port="{10'd0,ma_n}"
        s=change(s,'mul_dsp mul (','wire signed [26:0] dsp_a='+port+';\n    mul_dsp mul (')
        return change(s,'endmodule',proof+'\nendmodule')+'\n'+HDL[6].read_text()
    yield Check('clarke_s16',instrument(CORE,16),'foc_core2','bmc',12,'FAIL')
    yield Check('clarke_unsigned',instrument(wide(),17,True),'foc_core2','bmc',12,'FAIL')
    body=instrument(wide(),17)
    yield Check('clarke_reach',body,'foc_core2','cover',18)
    yield Check('clarke_inputs',body,'foc_core2','prove',10,'PASS','smtbmc z3')


def witness():
    body=(HERE/'rtl/witness.sv').read_text()+'\n'+(FORM/'witness.sv').read_text()
    for key,top,old,new in (
        ('width','compare_proof','wire signed [16:0] delta','wire signed [15:0] delta'),
        ('sign','sum_proof','+$signed(current[2])','-$signed(current[2])'),
        ('clear','witness_proof','fault<=fault|observed','fault<=observed'),
        ('valid','witness_proof','!valid || (primed','(primed')):
        yield Check('witness_'+key,change(body,old,new),top,'bmc',7,'FAIL')
    yield Check('witness_reach',body,'witness_proof','cover',8)
    yield Check('witness_distance',body,'compare_proof','prove',4,'PASS','smtbmc z3')
    # Partition by three current sign bits. Every 48-bit word falls in
    # exactly one bin. Negative fixtures retain the unrestricted top.
    for k in range(8):
        ports="input wire [47:0] primary);"
        parts=[]
        for j in (2,1,0):
            parts.extend([f"1'b{(k>>j)&1}",f"bits[{j*15+14}:{j*15}]"])
        top="input wire [44:0] bits);\n    wire [47:0] primary={"+','.join(parts)+"};"
        yield Check('witness_sum'+str(k),change(body,ports,top),'sum_proof','prove',3)
    yield Check('witness_latch',body,'witness_proof','prove',6)


def lane():
    body=(HERE/'rtl/allowance.sv').read_text()+'\n'+(FORM/'lane.sv').read_text()
    yield Check('lane_reset_conflict',change(body,'blocked<=revoke;','blocked<=0;'),
                'lane_check','bmc',5,'FAIL')
    yield Check('lane_check',body,'lane_check','prove',5,'PASS','smtbmc z3')


def speedmath():
    from .compute import quick_limit,quick_scale,DIGITS,drive
    current=(HERE/'rtl/acquisition.sv').read_text()
    first=current.index('    wire signed [22:0] delta =')
    stop=current.index('    assign ready =',first)
    original=current[first:stop]
    alt=quick_limit(original)
    actual=alt[alt.index('    assign excess ='):]
    table="""module trip_proof(input wire [21:0] filtered,input wire [8:0] fill);
    wire excess,fast;
"""+original+change(actual,'assign excess','assign fast')+"""
    always @* assert(excess==fast);
endmodule
"""
    for label,src,dst in [('lower','393226','393225'),('upper','1703926','1703927')]:
        yield Check('trip_'+label,change(table,src,dst),'trip_proof','bmc',2,'FAIL')
    yield Check('trip_match',table,'trip_proof','prove',2,'PASS','smtbmc z3')
    for rate,divider in DIGITS.items():
        source=quick_scale(drive.CARRIER.read_text(),rate)
        constants=source[source.index('    localparam integer HALF='):source.index('    generate if')]
        clamp=source[source.index('        wire [10:0] limited='):source.index('        wire [2:0] remainder;')]
        use=next(s for s in source.splitlines() if 'scale(.total(' in s)
        need('residual<=remainder;' in source,'Remainder capture')
        use=change(change(use,'total[9:0]','selected'),'remainder','residue')
        top=change((FORM/'digits.sv').read_text(),'MULT=3,',f'MULT={rate},')
        for name,code in [('carrier constants',constants),('clamp and carry',clamp),('divider',use)]:
            top=change(top,'// Insert the actual '+name+' here.',code)
        body=divider.read_text()+'\n'+top
        key=f'scale{rate}_'
        corrupt=("9'd256","9'd255") if rate==3 else ("8'd153","8'd154")
        for label,src,dst in [('top',*corrupt),('carry',' ? residual :',' ? 0 :')]:
            yield Check(key+label,change(body,src,dst),'digits_proof','bmc',2,'FAIL')
        yield Check(key+'match',body,'digits_proof','prove',2,'PASS','smtbmc z3')


def window():
    p=(HERE/'rtl/pulse_window.sv').read_text()
    assertions=(FORM/'window.svh').read_text()
    def instrument(text):return change(text,'endmodule',assertions+'\nendmodule')
    for label,old,new in (
        ('timeout','late || (change!=0','(change!=0'),
        ('reverse','!step || turnover || early','!step || early'),
        ('sticky','fault<=1;', 'fault<=1; else fault<=0;'),
        ('bound','span<=15360','span<15360'),
        ('width','{2\'b0,c};',"15'd0;")):
        yield Check('window_'+label,instrument(change(p,old,new)),'pulse_window','bmc',4,'FAIL')
    yield Check('window_transition',instrument(p),'pulse_window','prove',4,'PASS','smtbmc z3')


def guard():
    body=(HERE/'rtl/pulse_guard.sv').read_text()+'\n'+(FORM/'guard.sv').read_text()
    for key,old,new in (
        ('stale','!changed && silent>=FAST_LIMIT',"1'b0"),
        ('one_axis','still_b && same_b>=PATTERN_LIMIT',"1'b0"),
        ('held_key','!restart && second==0','second==0'),
        ('conflict','{conflict,stalled_b',"{1'b0,stalled_b"),
        ('unproved','restart && qualified && proof_valid &&','restart && qualified &&'),
    ):
        yield Check('guard_'+key,change(body,old,new),'guard_check','bmc',26,'FAIL')
    yield Check('guard_cover',body,'guard_check','cover',32)
    yield Check('guard_prove',body,'guard_check','prove')
    full=(HERE/'rtl/pulse_guard.sv').read_text()+'\n'+(FORM/'guard_width.sv').read_text()
    yield Check('guard_width',full,'guard_width','prove',12,'PASS','smtbmc z3')


def relock():
    src=(HERE/'rtl/repeat_clock.sv').read_text()
    ref=(FORM/'relock.sv').read_text()
    bad=change(src,'(age<2 || age>=6)','age<2')
    yield Check('relock_old',bad+ref,'relock','bmc',82,'FAIL')
    yield Check('relock_qualified',src+ref,'relock','cover',85)
    yield Check('relock_match',src+ref,'relock','prove')


def repeat():
    main=(HERE/'rtl/repeat_guard.sv').read_text()
    slow=main.split('`ifndef COMPACT\n')[1].split('`endif')[0]
    other=(HERE/'rtl/repeat_short.sv').read_text()
    def exposed(src,name,state):
        raw=change(src,'    output reg fault',
              '    output reg fault, output wire [10:0] age, output wire [1:0] records')
        raw=change(raw,'endmodule',f'    assign age={state};assign records=seen;\nendmodule')
        return change(raw,'module repeat_edge','module '+name)
    equality=exposed(slow,'ordinary','gap')+exposed(other,'offset','phase')+(FORM/'repeat.sv').read_text()
    for k,a,b in [('bias',"11'd446","11'd445"),('marker','seen!=3 || arrival',"1'b0")]:
        first=exposed(slow,'ordinary','gap')
        mixed=first+change(exposed(other,'offset','phase'),a,b)+(FORM/'repeat.sv').read_text()
        yield Check('repeat_'+k,mixed,'repeat_proof','bmc',8,'FAIL')
    yield Check('repeat_cover',equality,'repeat_proof','cover',9)
    yield Check('repeat_equivalence',equality,'repeat_proof','prove',7,'PASS','smtbmc z3')
    auth=(FORM/'repeat_auth.svh').read_text()
    top=(HERE/'rtl/repeat_clock.sv').read_text()+other+'\n`define COMPACT\n'+main
    top=change(top,'    assign reason={fail,|pair_error,|edge_error};',
                    auth+'\n    assign reason={fail,|pair_error,|edge_error};')
    yield Check('repeat_auth',top,'repeat_guard','prove',9,'PASS','smtbmc z3')


def effort():
    body=(HERE/'rtl/effort_check.sv').read_text()+'\n'+(FORM/'effort.sv').read_text()
    for key,old,new in (
        ('sign','correct_sign && weighted','weighted'),
        ('wrap','wire [18:0] weighted','wire [17:0] weighted'),
        ('foreign','command_id!=target_id || !sane','!sane'),
        ('stale','!fresh || command_id','command_id'),
        ('uncap','y<=limit_word &&',"1'b1 &&"),
        ('reset','if(reset)latched<=0;', "if(reset || fresh)latched<=0;"),
    ):
        yield Check('effort_'+key,change(body,old,new),'effort_proof','bmc',5,'FAIL')
    yield Check('effort_reach',body,'effort_proof','cover',6)
    yield Check('effort_valid',body,'effort_proof','prove',5,'PASS','smtbmc z3')


def ratio():
    body=(HERE/'rtl/ratio.sv').read_text()+'\n'+(FORM/'ratio.sv').read_text()
    for key,old,new in (('wrong','position[13:0],2\'b0','position[14:0],1\'b0'),
                        ('boundary','> 16\'sd364','>= 16\'sd364'),
                        ('invalid','assign apart=(ten && twelve) ||','assign apart=')):
        yield Check('ratio_'+key,change(body,old,new),'ratio_proof','bmc',2,'FAIL')
    yield Check('ratio_reach',body,'ratio_proof','cover',2)
    yield Check('ratio_all',body,'ratio_proof','prove',2,'PASS','smtbmc z3')


def allowances():
    body=(HERE/'rtl/allowance.sv').read_text()+'\n'+(FORM/'allowance.sv').read_text()
    # Mutations exist only inside the temporary subject passed to the solver.
    for key,old,new in (
        ('reuse','amount>reserved ? amount : reserved','amount'),
        ('assume_settled','receipt==ticket && current_verified','receipt==ticket'),
        ('stale_receipt','receipt==ticket && current_verified','current_verified'),
        ('wrong_epoch','delivery && same_session','delivery'),
        ('spend_twice','TOTAL-spent[1-k]','TOTAL'),
    ):
        yield Check('grant_'+key,change(body,old,new),'handoff','bmc',15,'FAIL')
    yield Check('grant_cover',body,'handoff','cover',20)
    yield Check('grant_prove',body,'handoff','prove')


@contextmanager
def suite():
    tree,info=source('sby')
    need(digest(ABC)==ABC_HASH,'ABC launcher')
    with dependencies('logic-packages.txt') as (logic,li), \
            dependencies('python-packages.txt',{'python-click'}) as (lib,py):
        mounts={'/tool':tree,'/packages':logic,'/python':lib,'/bridge':ABC.parent}
        ver=f'{sys.version_info.major}.{sys.version_info.minor}'
        env=dict(PATH='/packages/usr/bin:/usr/bin',LD_LIBRARY_PATH='/packages/usr/lib',
            PYTHONPATH=f'/python/usr/lib/python{ver}/site-packages',ABC='/bridge/abc',
            PYTHONDONTWRITEBYTECODE='1')
        yield mounts,env,dict(sby=info,packages=li+py,adapter=ABC_HASH)


def run_case(ctx,x,root):
    mounts,env,_=ctx
    folder=root/x.key
    folder.mkdir(parents=True)
    (folder/'case.sv').write_text(x.test)
    (folder/'job.sby').write_text(x.task)
    # Capture separate engine status, exit status and solver counterexample.
    command=['bash','-c','python3 -B /tool/sbysrc/sby.py -j 1 job.sby >run.log 2>&1; echo $? >rc']
    isolate(command,folder,mounts,timeout=125,env=env)
    log=(folder/'run.log').read_text()
    status=folder/'job/status'
    got=status.read_text().split()[0] if status.is_file() else 'MISSING'
    rc=int((folder/'rc').read_text())
    traces=list((folder/'job').rglob('*.vcd'))
    if got!=x.expected or (got=='PASS')!=(rc==0) or (x.mode!='prove' and not traces):
        raise RuntimeError(f'{folder.name} returned {rc} and {got}, expected {x.expected}.\n{log[-1650:]}')
    need(got=='PASS' or re.search(r'Assert failed|assertion .*failed|failed assertion',log,re.I),
         'No failed assertion in deliberately broken case')
    print(x.key,x.mode,got,'expected',x.expected,len(traces),'waveforms',flush=True)
    return dict(name=x.key,result=got,expected=x.expected,mode=x.mode,
        depth=x.depth if x.mode!='prove' else None,witnesses=len(traces),
        subject=digest(folder/'case.sv'),settings=digest(folder/'job.sby'))


def verify(record=False,group='allowances',only=''):
    cases=list(globals()[group]())
    root=WORK/'proofs'
    root.mkdir(parents=True,exist_ok=True)
    with suite() as ctx:
        wd=Path(tempfile.mkdtemp(dir=root,prefix=group+'-'))
        print('Local formal logs',wd,flush=True)
        tools=ctx[2]
        tools['versions']=isolate(['bash','-ec','yosys -V; abc -c version; z3 --version'],
                              wd,ctx[0],env=ctx[1]).stdout.splitlines()
        results=[run_case(ctx,x,wd) for x in cases if only in x.key]
    need(results,'No matched case')
    if not only:
        save(EVIDENCE/('formal-'+group+'.json'),canonical(dict(tools=tools,proofs=results)),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('group',choices=['allowances','lane','guard','clarke','witness','window','speedmath','effort','repeat','relock','ratio'],nargs='?',default='allowances')
    ap.add_argument('--only',default='')
    a=ap.parse_args()
    verify(a.record,a.group,a.only)
