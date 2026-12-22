// Tie the optional rim reader to the paced monitor. Any missing,
// extra or incorrectly phased pulse can only withdraw a permission.
// The independent electrical input remains a separate veto.
`default_nettype none
module e_observer(
    input wire clk,reset,hard_ok,consent,qualified,serial_id,incoming,proof,ack,test_start,
    input wire marker,driving,watching,identity,idle,rx,offer,
    input wire shaft,beam_a,beam_b,
    output wire selected_n,shift_clock,ss_n,sclk,permit,eligible,
    output wire reason,sample,trigger,tx,valid
`ifdef E_AUDIT
    ,output wire renew_seen,lost,legacy_conflict,angular_fault
`endif
);
    wire agree,original,invalid;
    wire [4:0] motion;
    e_indexed position(.clk(clk),.reset(reset),.pulse(trigger),.ss_n(ss_n),.sclk(sclk),.shaft(shaft),
        .beams({beam_a,beam_b}),.healthy(agree),.fault(motion),.protocol(invalid));
    e_renewed drive(.clk(clk),.reset(reset),.hard_ok(hard_ok && agree),.consent(consent),
         .qualified(qualified),.reference(serial_id),.incoming(incoming),.proof(proof),
         .ack(ack),.test_start(test_start),.marker(marker),.driving(driving),.watching(watching),
         .identity(identity),.idle(idle),.rx(rx),.offer(offer),.selected_n(selected_n),
         .shift_clock(shift_clock),.ss_n(ss_n),.sclk(sclk),.permit(permit),.eligible(eligible),
         .reason(original),.sample(sample),.trigger(trigger),.tx(tx),.valid(valid)
`ifdef E_AUDIT
         ,.renew_seen(renew_seen),.lost(lost)
`endif
    );
    assign reason=original || |motion || invalid;
`ifdef E_AUDIT
    wire old_ready;
    wire [4:0] old_fault;
    wire old_protocol;
    e_rim_port unadjusted(.clk(clk),.reset(reset),.ss_n(ss_n),.sclk(sclk),.shaft(shaft),
        .beams({beam_a,beam_b}),.healthy(old_ready),.fault(old_fault),.protocol(old_protocol));
    assign legacy_conflict=old_protocol || (old_ready && |old_fault);
    assign angular_fault=|motion || invalid;
`endif
endmodule
`default_nettype wire
