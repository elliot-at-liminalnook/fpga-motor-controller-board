// Replace the parallel indicators with a single fault indication.
// The independent permit is unchanged. Read detailed event records by serial.
`default_nettype none
module e_reduced (
    input wire clk,reset,hard_ok,consent,renew,proof,ack,test_start,
    input wire marker,driving,watching,identity,idle,rx,offer,
    output wire ss_n,sclk,permit,eligible,reason,sample,trigger,tx,valid
);
    wire [15:0] causes;
    e_scope board(.clk(clk),.reset(reset),.hard_ok(hard_ok),.consent(consent),
        .renew(renew),.proof(proof),.ack(ack),.test_start(test_start),.marker(marker),
        .driving(driving),.watching(watching),.identity(identity),.idle(idle),.rx(rx),.offer(offer),
        .ss_n(ss_n),.sclk(sclk),.permit(permit),.eligible(eligible),.reason(causes),.sample(sample),
        .trigger(trigger),.tx(tx),.valid(valid));
    assign reason=|causes;
endmodule
`default_nettype wire
