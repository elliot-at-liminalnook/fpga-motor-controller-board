"""Safety invariants and non-vacuity checks for the actual B control sources."""
import subprocess
from arch_runtime import LOGIC,PYTHON,mounts,environment,inputs as dep
from provenance import HERE, DESIGN, sha
from isolate import launch

RTL=DESIGN.parents[1]/'revb'/'rtl'
PWM=DESIGN.parents[1]/'fpga'/'trial'/'rtl'/'pwm3.v'
HARNESS=HERE/'formal'
METHOD=('SymbiYosys from YosysHQ. The ABC launch adapter drops an unsupported -l switch. '
        'ABC PDR tests invariants for every clock after '
        'initial synchronous reset. Z3 checks reachability and a planted read-path fault. '
        'Prove the real PWM and deadtime separately. Replace arithmetic and carrier outputs in '
        'the controller with arbitrary samples, constrained only for proven non-overlap. '
        'These proofs cover synchronous internal interfaces. They omit physical timing, '
        'clock loss, pin mappings, sensor correctness and mechanical support.')

SOURCES=['pair.sv','event.sv','support_guard.sv']


def inputs():
    return [PWM,*[RTL/p for p in SOURCES],HARNESS/'abc',*sorted(HARNESS.glob('*.sv*')),*dep(LOGIC),*dep(PYTHON)]


def once(s,a,b):
    if s.count(a)!=1:
        raise ValueError('RTL instrumentation target changed '+a[:50])
    return s.replace(a,b)


def append(text,obligations):
    return once(text,'endmodule',(HARNESS/obligations).read_text()+'\nendmodule')


def abstract_pair():
    original=(RTL/'pair.sv').read_text()
    if not all(t in original for t in [
            'pwm3 #(.DEAD(24),.MIN_CMD(24)) carrier(',
            '.inh(high[3*m+:3]),.inl(low[3*m+:3])',
            '.done(done[m]),.mul_checked(checked[m]),.mul_bad(bad[m])',
            '.sample(samples[m]),.valley(valley[m]))']):
        raise ValueError('Arithmetic or PWM boundary changed')
    s=once(original,' input wire clk, rst, permit, clear, arm,',
        """ input wire [1:0] f_bad,f_checked,f_done,f_samples,f_valley,
 input wire [5:0] f_high,f_low, input wire [31:0] f_actual,
 input wire clk, rst, permit, clear, arm,""")
    begin=s.index('   foc_core2 core(')
    end=s.index('   assign gates[6*m+:6]',begin)
    if s[begin:end].count(');')!=2:
        raise ValueError('Unexpected logic at the abstraction boundary')
    return s[:begin]+"""   assign bad[m]=f_bad[m];
   assign checked[m]=f_checked[m];
   assign actual[m]=f_actual[16*m+:16];
   assign done[m]=f_done[m];
   assign high[3*m+:3]=f_high[3*m+:3];
   assign low[3*m+:3]=f_low[3*m+:3];
   assign samples[m]=f_samples[m];
   assign valley[m]=f_valley[m];
"""+s[end:]


def designs():
    pwm=PWM.read_text()+'\n'+(HARNESS/'pwm.sv').read_text()
    system=abstract_pair()
    miter=system+'\n'+(HARNESS/'isolation.sv').read_text()
    return dict(
        pwm=('pwm_check',pwm),
        deadtime=('dead_check',pwm),
        restart=('pair',append(system,'pair.svh')),
        support=('support_guard',append((RTL/'support_guard.sv').read_text(),'guard.svh')),
        recorder=('event_store',append((RTL/'event.sv').read_text(),'recorder.svh')),
        isolation=('isolation',miter),
        defective=('isolation',once(miter,'assign fault=veto || timeout || rejected;',
                                'assign fault=veto || timeout || rejected || read_trace;')))


def config(top,mode,depth):
    engine='abc pdr' if mode=='prove' else 'smtbmc z3'
    return f"""[options]
mode {mode}
depth {depth}
timeout 130

[engines]
{engine}

[script]
read -formal -sv -D REVB_SUPPORT subject.sv
prep -top {top} -flatten

[files]
subject.sv
"""


def check_one(job,packages,key,top,subject,mode,depth):
    name=key+'_'+mode
    folder=job.work/name
    folder.mkdir()
    if mode=='cover' and key in ('restart','isolation'):
        if key=='isolation':
            abstract,check=subject.split('module isolation(',1)
            subject=abstract+append('module isolation('+check,'write_sequence.svh')
        else:
            subject=append(subject,'write_sequence.svh')
    (folder/'subject.sv').write_text(subject)
    (folder/'check.sby').write_text(config(top,mode,depth))
    expected='FAIL' if key=='defective' else 'PASS'
    print('SBY',name,'expect',expected,flush=True)
    with (folder/'run.log').open('w') as f:
        try:
            launch(job.tool,['python3','-B','/tool/sbysrc/sby.py','-j','1','check.sby'],folder,
                   mounts=packages,env=dict(environment(),ABC='/adapter/formal/abc'),directory='/work',run_python=False,
                   output=f,timeout=170)
            rc=0
        except subprocess.CalledProcessError as exc:
            rc=exc.returncode
    output=folder/'check'
    status=output/'status'
    words=status.read_text().split() if status.exists() else []
    outcome=words[0] if words else 'MISSING'
    attempts=(folder/'run.log').read_text()
    job.retain(folder/'subject.sv',folder/'check.sby',folder/'run.log')
    if status.exists():
        job.retain(status)
    traces=sorted(output.rglob('*.vcd')) if output.is_dir() else []
    job.retain(*traces)
    if outcome not in ('PASS','FAIL') or (outcome=='PASS' and rc!=0):
        print(attempts[-800:])
        job.case(name,'failed execution',f'SBY {outcome} returned {rc}. See the engine log.')
        return
    ok=(outcome==expected)
    if mode in ('cover','bmc') and not traces:
        ok=False
    note=dict(prove='Unbounded ABC PDR under the harness assumptions.',
              cover=f'Reachability within {depth} clocks. {len(traces)} witnesses.',
              bmc=f'Planted recorder-to-fault connection. {len(traces)} counterexamples.')[mode]
    print(name,outcome,len(traces),'traces',flush=True)
    job.case(name,'pass' if ok else 'disagreement',
             f'SBY {outcome} expected {expected}. '+note,depth=depth if mode!='prove' else None,
             witnesses=len(traces),source_sha256=sha(folder/'subject.sv'),engine_status=outcome)


def run(job):
    designs_by_name=designs()
    with mounts(LOGIC,PYTHON) as packages:
        versions=job.work/'versions.txt'
        with versions.open('w') as f:
            launch(job.tool,['/usr/bin/bash','-ec','yosys -V; abc -c version; z3 --version'],
                   job.work,mounts=packages,env=environment(),directory='/work',
                   run_python=False,output=f,timeout=10)
        job.retain(versions)
        job.data['backends']=versions.read_text().splitlines()
        steps=[('defective','bmc',5)]
        for k in ('deadtime','pwm','support','recorder','restart','isolation'):
            steps.append((k,'prove',25))
            if k!='pwm':
                steps.append((k,'cover',60 if k=='deadtime' else 26))
        for name,mode,depth in steps:
            check_one(job,packages,name,*designs_by_name[name],mode,depth)
