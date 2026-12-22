"""Check timer equality over all cycles and unqualified input loss independent of frames."""
import argparse
from . import split_fit as m
from .monitor_proof import f,FORM,Check,change
from .records import receipt
from . import coast_compare as cc

INPUTS=[*m.INPUTS,m.__file__,__file__,FORM/'absolute.svh',FORM/'renewal.svh',
        'reve/lab/monitor_proof.py']


def cases():
    for key,test,old,new in [('renewal','renewal','if(!qualified)expired<=1;',
                  'if(!qualified)expired<=0;'),('split','absolute',"lower<=8'd120","lower<=8'd121")]:
        top='e_'+key
        code=f.plant([key+'.sv'])
        insert=code.index('endmodule')
        logic=code[:insert]+(FORM/(test+'.svh')).read_text()+'\n'+code[insert:]
        yield Check('bad_'+key,change(logic,old,new),top,'bmc',6,'FAIL','smtbmc z3')
        yield Check(key,logic,top,'prove',7,'PASS','smtbmc z3')


def run(record=False):
    rows,info=f.proof(list(cases()),'renewal')
    results=cc.write('renewal',[('proof',rows,False)],record)
    receipt('renewal_proof',INPUTS,dict(tools=info),record,results)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
