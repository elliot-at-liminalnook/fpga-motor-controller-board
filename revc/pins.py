"""Bind the trial FPGA to physical ball numbers and derive the board side separately."""
import re
from .held import HERE,EVIDENCE,LEGS,canonical,need,read
from .paths import binding,compare_contacts,check_path,SCAN_NAMES

TOP = HERE/'rtl/machine.sv'
HEADER = HERE/'plant/pins.hpp'
INFO = EVIDENCE/'pins.json'
GATES = [leg+'_PWM'+side for axis in 'AB' for side in 'LH' for leg in LEGS if leg[0]==axis]
DATA = [leg+'_SD' for leg in LEGS]
DEFS = {
    'por':['POR_OK'],'both_ok':['BOTH_OK'],'waiting':['WAITING'],'granted':['GRANTED'],
    'closed':['A_CLOSED','B_CLOSED'],'push':['A_PUSH','B_PUSH'],
    **{'enc_'+s.lower():['A_ENC_'+s,'B_ENC_'+s] for s in 'ABZD'},
    'sd':DATA,'scan_in':['SCAN_IN'],'scan_load':['SCAN_LOAD_SRC'],
    'scan_clk':['SCAN_CLK_SRC'],'sample_clk':['SAMPLE_CLK'],'ssi':['A_SSI','B_SSI'],
    'heartbeat':['A_LIVE','B_LIVE'],'request':['ARM_REQ'],'gates':GATES}
UNUSED = dict(A_REL_CMD=0, B_REL_CMD=0, MON_CLK_SRC=0, MON_DATA_SRC=0, A_ADC_N=1, B_ADC_N=1,
              MDC_SRC=0,CAL_N=1,TX_D0_SRC=0,TX_D1_SRC=0,TX_EN_SRC=0,CAN_TX=1)

TEMPLATE = """`default_nettype none
// Software harness only. Bits correspond to sorted electrical ball names.
// HELD_HASH
module machine #(parameter integer COMPENSATE=0)(
    input wire clk, reset,
    input wire [63:0] pin_in, output wire [63:0] pin_out,
    input wire [31:0] command,
    input wire [1:0] command_write, selected,
    output wire [191:0] observation,
    output wire [39:0] diag,
    output wire [31:0] pos,
    output wire [1:0] live, feedback_ok, lease,
    output wire [5:0] rail, excess,
    output wire [1:0] frame_error, disagree, illegal, index_error,
    output wire sample, scan_ready, pair_fault,
    output wire [3:0] stage, output wire [10:0] epoch
);
PINS
    motor_node #(.COMPENSATE(COMPENSATE)) node(
        .clk(clk),.reset(reset),.command(command),.command_write(command_write),
        .selected(selected),.observation(observation),.diag(diag),.pos(pos),
        .live(live),.feedback_ok(feedback_ok),.rail(rail),.excess(excess),
        .frame_error(frame_error),.disagree(disagree),.illegal(illegal),
        .index_error(index_error),.lease(lease),.sample(sample),
        .scan_ready(scan_ready),.pair_fault(pair_fault),.stage(stage),.epoch(epoch),
CONNECT);
endmodule
`default_nettype wire
"""


def generate(a):
    plan=binding()
    compare_contacts(a,plan)
    check_path(a)
    # At the logic end trust only the independently assigned terminal list.
    active=[p for signals in DEFS.values() for p in signals]
    need(len(active)==len(set(active)) and set(active)<plan.keys(),'Logical port assignment')
    balls=sorted(x.ball for x in plan.values())
    assign=[]
    for k,p in sorted(plan.items(),key=lambda item:item[1].ball):
        n=balls.index(p.ball)
        assign.append(f'    // {p.ball} {p.contact} {k}')
        if p.direction=='o':
            if k in active:
                assign.extend([f'    wire {k};',f'    assign pin_out[{n}]={k};'])
            else:
                assign.append(f"    assign pin_out[{n}]=1'b{UNUSED[k]};")
        else:
            if k in active:
                assign.append(f'    wire {k}=pin_in[{n}];')
            assign.append(f"    assign pin_out[{n}]=1'b0;")
    conn=['        .'+k+'({'+','.join(reversed(v))+'})' for k,v in DEFS.items()]
    source=(TEMPLATE.replace('HELD_HASH',a.revision['board_sha256'])
            .replace('PINS','\n'.join(assign)).replace('CONNECT',',\n'.join(conn)))

    # At the plant end use *physical* carrier nets, connector and manufacturer
    # ball records. Sort by the electrical ball, never by intended function.
    mapping={}
    for (ref,pin),row in a.contacts.items():
        if row['ball'] not in balls:
            continue
        net=a.pin(ref,pin)
        need(re.fullmatch('[A-Z][A-Z0-9_]*',net) and net not in mapping, 'Pin alias')
        mapping[net]=dict(ball=row['ball'],contact=ref+'.'+pin,bit=balls.index(row['ball']))
    need(sorted(row['bit'] for row in mapping.values())==list(range(64)), 'Board signal count')
    h=['#pragma once','#include <cstdint>','// Board-side masks. '+a.revision['board_sha256'],
       'namespace pins {']
    for k,p in sorted(mapping.items()):
        h.append(f'constexpr uint64_t {k}=UINT64_C(1)<<{p["bit"]}; // {p["ball"]} {p["contact"]}')
    h.append('constexpr uint64_t sensor[6]={'+','.join(DATA)+'};')
    h.append('constexpr uint64_t pwm[12]={'+','.join(n+'_SRC' for n in GATES)+'};')
    h.append('} // namespace pins')
    h.append('')
    names = [row['Net'] for row in sorted(a.scan,key=lambda p:int(p['Bit']))]
    need(names==SCAN_NAMES,'Diagnostic register order')
    info=dict(board=a.revision['board_sha256'],contacts=mapping,order=balls,used=sorted(active),
              bypassed=sorted(plan.keys()-set(active)),static_outputs=UNUSED,scan=names)
    return source,'\n'.join(h),canonical(info)


def verify(record=False):
    values=generate(read())
    for path,s in zip((TOP,HEADER,INFO),values):
        if record:
            path.write_text(s)
        else:
            need(path.read_text()==s,'Physical binding changed '+path.name)
    return len([x for x in values[1].splitlines() if '<<' in x])


if __name__=='__main__':
    import sys
    need(sys.argv[1:] in ([],['--record']),'Use optional --record only')
    print(verify(bool(sys.argv[1:])), 'ball-level associations')
