// One optional wheel-specific replacement for the serial encoder listener.
// Keep the previous permit, physical veto and event journal unchanged.
`default_nettype none
module e_wheel (
    input wire clk,reset,hard_ok,consent,renew,proof,ack,test_start,
    input wire marker,driving,watching,identity,idle,rx,offer,
    input wire shaft,beam_a,beam_b,
    output wire ss_n,sclk,permit,eligible,reason,sample,trigger,tx,valid
`ifdef RIM_TRACE
    ,output wire ring_ready, ring_lost
`endif
);
    wire agree,original,invalid;
    wire [4:0] motion;
    e_rim_port position(.clk(clk),.reset(reset),.ss_n(ss_n),.sclk(sclk),.shaft(shaft),
        .beams({beam_a,beam_b}),.healthy(agree),.fault(motion),.protocol(invalid));
    e_reduced board(.clk(clk),.reset(reset),.hard_ok(hard_ok && agree),.consent(consent),
        .renew(renew),.proof(proof),.ack(ack),.test_start(test_start),.marker(marker),
        .driving(driving),.watching(watching),.identity(identity),.idle(idle),.rx(rx),.offer(offer),
        .ss_n(ss_n),.sclk(sclk),.permit(permit),.eligible(eligible),.reason(original),.sample(sample),
        .trigger(trigger),.tx(tx),.valid(valid));
    assign reason=original || |motion || invalid;
`ifdef RIM_TRACE
    assign ring_ready=agree;
    assign ring_lost=|motion || invalid;
`endif
endmodule
`default_nettype wire
