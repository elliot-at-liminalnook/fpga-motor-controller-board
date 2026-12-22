// A bad local observation can only break the external permissive.
// The latched cause survives until reset, then the complete monitor
// startup test and separate operator authorization are still required.
`default_nettype none
module e_listener (
    input wire clk,reset,hard_ok,consent,renew,proof,ack,test_start,
    input wire marker,driving,watching,identity,idle,rx,offer,
    input wire level,outgoing,qa,qb,
    input wire [1:0] reader,
    output wire ss_n,sclk,permit,eligible,reason,sample,trigger,tx,valid
);
    wire veto,original;
    wire [3:0] cause;
    e_travel check(.clk(clk),.reset(reset),.level(level),.outgoing(outgoing),
        .qa(qa),.qb(qb),.reader(reader),.veto(veto),.cause(cause));
    e_reduced board(.clk(clk),.reset(reset),.hard_ok(hard_ok && !veto),.consent(consent),
        .renew(renew),.proof(proof),.ack(ack),.test_start(test_start),.marker(marker),
        .driving(driving),.watching(watching),.identity(identity),.idle(idle),.rx(rx),.offer(offer),
        .ss_n(ss_n),.sclk(sclk),.permit(permit),.eligible(eligible),.reason(original),.sample(sample),
        .trigger(trigger),.tx(tx),.valid(valid));
    assign reason=original || |cause;
endmodule
`default_nettype wire
