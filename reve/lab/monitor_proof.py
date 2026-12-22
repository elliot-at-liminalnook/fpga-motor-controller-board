"""Check selected temporal properties of the actual permission and observation logic."""
import argparse
from . import fabric as f
from .records import receipt,check,EVIDENCE,compare,csv_text
Check=f.fr.Check
change=f.fr.change
FORM=f.LAB/'formal'
NAMES=['restart','lease','compare']
INPUTS=[*f.INPUTS,*(FORM/(k+'.svh') for k in NAMES),
        f.RTL/'rearm.sv',f.RTL/'checker.sv',__file__]


def inline(key):
    n=NAMES.index(key)
    body=f.plant(['checker.sv' if key=='compare' else 'rearm.sv'])
    topic=['e_rearm','e_age','e_compare'][n]
    extra=(FORM/(key+'.svh')).read_text()
    index=body.index('endmodule',body.index('module '+topic))
    return body[:index]+extra+'\n'+body[index:],topic


def lease():
    body,top=inline('lease')
    small=change(body,"LIMIT=7'd120","LIMIT=7'd4")
    yield Check('age_reachable',small,top,'cover',9)
    for key,old,new in [
            ('held','renew && low && consent','renew && consent'),
            ('extra','&& !(finish && remaining==1 && !update)',''),
            ('time',"remaining-1'b1","remaining-1'b0")]:
        yield Check('age_'+key,change(small,old,new),top,'bmc',10,'FAIL')
    yield Check('age_120',body,top,'prove')


def restart():
    body,top=inline('restart')
    small=change(body,"FILL=6'd49","FILL=6'd3")
    yield Check('restart_reachable',small,top,'cover',29)
    # The original single deletion survived. A second eligibility check
    # still requires the proof. Verify the outputs and challenge both copies.
    deleted=change(small,'if(grant && saw_test_low)','if(grant)')
    bypass=change(deleted,'!test_start && saw_test_low &&','!test_start &&')
    yield Check('restart_proof',bypass,top,'bmc',17,'FAIL')
    for key,old,new in [
        ('held','else if(saw_open)','else if(ack)'),
        ('cause','reason==0 && |now','|now'),
        ('phase','if(finish && pending)','if(pending)'),
        ('advance','history_ok=good==FILL','history_ok=good>=1'),
        ('clear','if(!clean || invalid ||','if(!clean ||'),
        ('retest','saw_test_low<=!proof && start_low && good!=0;','saw_test_low<=1;'),
        ('host','if(grant && saw_test_low)','if(saw_test_low)')]:
        yield Check('restart_'+key,change(small,old,new),top,'bmc',17,'FAIL')
    yield Check('restart_49',body,top,'prove')


def redundant():
    # Compare every reachable exposed output of the single deletion,
    # using the full history length and common unconstrained inputs.
    a=f.plant(['rearm.sv']).split('endmodule',1)[0]+'endmodule\n'
    b=change(change(a,'e_rearm','e_other'),'if(grant && saw_test_low)','if(grant)')
    compare="""module equivalent(input wire clk,reset,hard_ok,command_ok,proof,ack,grant,
      test_start,finish,observation,broken,input wire [11:0] alarm);
    wire [17:0] left,right;
    e_rearm a(clk,reset,hard_ok,command_ok,proof,ack,grant,test_start,finish,
              observation,alarm,broken,left[0],left[1],left[17:2]);
    e_other b(clk,reset,hard_ok,command_ok,proof,ack,grant,test_start,finish,
              observation,alarm,broken,right[0],right[1],right[17:2]);
    reg active=0;
    always @(posedge clk)begin
        if(!active)assume(reset);
        if(active)assert(left==right);
        active<=1;
    end
endmodule
"""
    yield Check('restart_single_deletion',a+b+compare,'equivalent','prove')


def arithmetic():
    body,top=inline('compare')
    yield Check('packet_reachable',body,top,'cover',9)
    for key,old,new in [('sum','{{2{last[15]}},last}',"{2'b0,last}"),
                         ('scale',"16'd3055","16'd3054"),
                         ('angle',"16'd4608","16'd4609"),
                         ('lead','pair2<=v-dv','pair2<=v-du')]:
        yield Check('packet_'+key,change(body,old,new),top,'bmc',9,'FAIL')
    yield Check('packet_all',body,top,'prove',12,'PASS','smtbmc z3')


def run(record=False,which='all'):
    groups=dict(lease=lease,restart=restart,arithmetic=arithmetic,redundant=redundant)
    tests=[x for name,j in groups.items() if which in ('all',name) for x in j()]
    check(len(tests)>0 and len(set(t.key for t in tests))==len(tests),'unknown proof group')
    rows,info=f.proof(tests,'period')
    if which!='all':
        check(not record,'partial proof set')
        return
    path=EVIDENCE/'logic-proof.csv'
    compare(path,csv_text(rows),record)
    receipt('logic_proof',INPUTS,info,record,[path])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--which',default='all')
    run(**vars(ap.parse_args()))
