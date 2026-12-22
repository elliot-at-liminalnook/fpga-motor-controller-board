// New member of the monitoring study. Reuses the paced observer, hardware
// veto, first-cause memory, independent age and manual release unchanged.
`default_nettype none
module e_renewed (
    input wire clk,reset,hard_ok,consent,qualified,reference,incoming,proof,ack,test_start,
    input wire marker,driving,watching,identity,idle,rx,offer,
    output wire selected_n,shift_clock,ss_n,sclk,permit,eligible,
    output wire reason,sample,trigger,tx,valid
`ifdef E_AUDIT
    ,output wire renew_seen,lost
`endif
);
    wire renewal,blocked;
    e_renewal permission(
         .clk(clk),.reset(reset),.pulse(trigger),.qualified(qualified),
         .reference(reference),.incoming(incoming),
         .selected_n(selected_n),.shift_clock(shift_clock),
         .renew(renewal),.blocked(blocked));
    e_reduced eyes(.clk(clk),.reset(reset),.hard_ok(hard_ok),.consent(consent && !blocked),
         .renew(renewal),.proof(proof),.ack(ack),.test_start(test_start),.marker(marker),
         .driving(driving),.watching(watching),.identity(identity),.idle(idle),.rx(rx),.offer(offer),
         .ss_n(ss_n),.sclk(sclk),.permit(permit),.eligible(eligible),.reason(reason),.sample(sample),
         .trigger(trigger),.tx(tx),.valid(valid));
`ifdef E_AUDIT
    assign renew_seen=renewal;
    assign lost=blocked;
`endif
endmodule
`default_nettype wire
