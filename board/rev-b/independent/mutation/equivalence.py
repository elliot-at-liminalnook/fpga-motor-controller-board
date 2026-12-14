"""Inductive output equivalence after reset for surviving MCY selectors.

No assumption on the remaining synchronous input pins. The checker permits
the surviving selector to change on every edge. Prove the reference against
the actual MCY-generated module, including the unmodified controls.
"""
from pathlib import Path
import csv
import re
import subprocess


STATE={'session_age':16,'age':16,'elapsed':20,'armed':1,'prepared':1,
       'pending':1,'opened':1,'observed':1,'previous':1,'prior_id':16}
PORTS={'release_request':1,'motion_allowed':1,'trip':1}
INPUTS='clk rst session permit lease_ok torque_ok sample coherent request applied released sample_id sample_age'.split()


def selectors(rows):
    allowed=[0]+[int(row['selector']) for row in rows if row['status'] in ('ORIGINAL','SURVIVED')]
    if len(allowed)!=len(set(allowed)) or not all(0<=i<1024 for i in allowed):
        raise ValueError('Ambiguous mutation selector')
    # Locate the reset-bypass control by RTL operation, not batch order.
    negative,=[int(row['selector']) for row in rows if re.search(
        r'mutate -mode const1 -module support_guard -cell \$logic_and\$support_guard.sv:41\$\d+ -port A -portbit 0 ',
        row['mutation']) and row['status'] in ('NEW','EXISTING')]
    if negative in allowed:
        raise ValueError('Negative control cannot be equivalent')
    return sorted(allowed),negative


def model(allowed):
    lines=['module relation(input clk,rst,session,permit,lease_ok,torque_ok,sample,coherent,request,applied,released,',
           '  input [15:0] sample_id,input [31:0] sample_age,input [9:0] choice,output permitted,output same,output relation_ok);']
    for prefix,cell in [('a','support_guard'),('b','mutated')]:
        pins=['.'+k+'('+k+')' for k in INPUTS]
        for k,n in {**STATE,**PORTS}.items():
            name=prefix+'_'+k
            lines.append(f'wire [{n-1}:0] {name};')
            pins.append(f'.{k}({name})')
        if prefix=='b':
            pins.append('.mutsel(choice)')
        lines.append(cell+' core_'+prefix+'('+','.join(pins)+');')
    same=lambda terms:' && '.join(f'(a_{k}==b_{k})' for k in terms)
    lines.append('assign permitted = '+' || '.join(f"(choice==10'd{x})" for x in allowed)+';')
    lines.append('assign same = '+same(PORTS)+';')
    common=[k for k in STATE if k not in ('age','elapsed')]
    lines.append('assign relation_ok = same && '+same(common)+' &&')
    # The first valid sample replaces age and a new handoff clears elapsed.
    # Neither previous value can influence a pin while its gate is false.
    lines.append('  (!a_observed || (a_age==b_age)) &&')
    lines.append('  (!a_pending || a_opened || (a_elapsed==b_elapsed));')
    return '\n'.join([*lines,'endmodule',''])


def script(negative):
    signals=' '.join(f'{cell}/{key}' for cell in ['support_guard','mutated'] for key in STATE)
    return f"""read_verilog guard.v
rename support_guard mutated
setattr -mod -unset top mutated
read_verilog -sv support_guard.sv
proc
expose {signals}
read_verilog relation.v
hierarchy -check -top relation
flatten
opt_clean
check -assert
# Intentional !rst bypass arms on a reset edge with session low.
# Show an output divergence two clocks later, not merely a private state.
sat -falsify -seq 3 -prove-skip 2 -prove same 1 -set choice {negative} -set-at 1 rst 1 -set-at 1 session 0 -set-at 2 rst 0 -set-at 2 session 1 -set permit 1 -set lease_ok 1 -set torque_ok 1 -set sample 0 -show-inputs -show-outputs
# All initial register values are arbitrary. One common reset edge.
sat -verify -seq 2 -set permitted 1 -set-at 1 rst 1 -prove-skip 1 -prove relation_ok 1
# Given the invariant now, every allowed edge preserves it.
sat -verify -seq 2 -set permitted 1 -set-at 1 relation_ok 1 -prove-skip 1 -prove relation_ok 1
"""


def validate(work):
    with (work/'scores.csv').open() as f:
        allowed,negative=selectors(list(csv.DictReader(f)))
    if (work/'relation.v').read_text()!=model(allowed) or (work/'relation.ys').read_text()!=script(negative):
        raise ValueError('Proof does not cover this exact batch')
    log=(work/'relation.log').read_text()
    if re.findall(r'^SAT proof finished .*$',log,re.M)!=[
            'SAT proof finished - model found: FAIL!',
            'SAT proof finished - no model found: SUCCESS!',
            'SAT proof finished - no model found: SUCCESS!']:
        raise ValueError('Missing output counterexample or inductive equivalence')
    return allowed,negative


def prove(work):
    with (work/'scores.csv').open() as f:
        allowed,negative=selectors(list(csv.DictReader(f)))
    (work/'relation.v').write_text(model(allowed))
    (work/'relation.ys').write_text(script(negative))
    with (work/'relation.log').open('w') as f:
        subprocess.run(['yosys','-Q','-s','relation.ys'],check=True,cwd=work,timeout=75,
                       stdout=f,stderr=subprocess.STDOUT)
    validate(work)


if __name__=='__main__':
    prove(Path('/work'))
