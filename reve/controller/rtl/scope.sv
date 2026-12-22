// Monitor plus a purely observational copy of its input and output pins.
`default_nettype none
module e_scope #(
    parameter [5:0] STRIDE=30
)(
    input wire clk,reset,hard_ok,consent,renew,proof,ack,test_start,
    input wire marker,driving,watching,identity,idle,rx,offer,
    output wire ss_n,sclk,permit,eligible,
    output wire [15:0] reason,
    output wire sample,trigger,tx,valid
`ifdef E_TWIN
    ,output wire [11:0] flags,
    output wire disagreement
`endif
);
    wire [11:0] violations;
    e_monitor guard(.clk(clk),.reset(reset),.hard_ok(hard_ok),.consent(consent),.renew(renew),
         .proof(proof),.ack(ack),.test_start(test_start),.marker(marker),.driving(driving),
         .watching(watching),.ss_n(ss_n),.sclk(sclk),.permit(permit),.eligible(eligible),
         .reason(reason),.sample(sample),.trigger(trigger),.trace_flags(violations));
    e_capture #(.STRIDE(STRIDE)) journal(.clk(clk),.reset(reset),.identity(identity),
         .idle(idle),.rx(rx),.offer(offer),.permission(permit),.eligible(eligible),
         .proof(proof),.consent(consent),.hard_ok(hard_ok),.cs_n(ss_n),.bclk(sclk),
         .driving(driving),.watching(watching),.trigger(trigger),.sample(sample),
         .reason(reason),.violations(violations),.tx(tx),.valid(valid));
`ifdef E_TWIN
    wire [15:0] no_reason;
    wire [11:0] baseline;
    wire a,b,c,d,e,f;
    assign flags=violations;
    e_monitor other(.clk(clk),.reset(reset),.hard_ok(hard_ok),.consent(consent),.renew(renew),
         .proof(proof),.ack(ack),.test_start(test_start),.marker(marker),.driving(driving),
         .watching(watching),.ss_n(a),.sclk(b),.permit(c),.eligible(d),
         .reason(no_reason),.sample(e),.trigger(f),.trace_flags(baseline));
    assign disagreement={a,b,c,d,e,f,no_reason,baseline}!={ss_n,sclk,permit,eligible,
                                        sample,trigger,reason,violations};
`endif
endmodule
`default_nettype wire
