// Offline top. Word mode keeps the reference current-loop experiment.
// Buffer mode drives the same core straight from the proposed adapter.
// The command, gains, witness ADC capture and independent stop are external.
`default_nettype none
module force_current(
    input wire clk,rst,start,hold,
    input wire signed [15:0] ia,ib,ic,
    input wire [15:0] angle,angle_out,
    input wire signed [15:0] id_ref,iq_ref,kp,ki,vd_set,ff,
    input wire open,
    input wire feed_window,center,nearest,strobe,physical,
    input wire [2:0] slot,
    input wire [11:0] sample_u,sample_v,sample_w,second_u,second_v,
    output wire signed [15:0] word_u,word_v,word_w,
    output wire [15:0] turn_out,
    output wire [4:0] fault,
    output wire ready,
    output wire signed [15:0] id,iq,vd,vq,
    output wire [10:0] cmp_a,cmp_b,cmp_c,
    output wire done,mul_checked,mul_bad
);
    reg busy;
    wire locked=busy || hold || !feed_window;
    force_input front(
        .clk(clk),.rst(rst),.locked(locked),.strobe(strobe),
        .slot(slot),.sample_u(sample_u),.sample_v(sample_v),.sample_w(sample_w),
        .second_u(second_u),.second_v(second_v),.center(center),.nearest(nearest),
        .physical(physical),.turn_in(angle),.word_u(word_u),.word_v(word_v),.word_w(word_w),
        .turn_out(turn_out),.fault(fault),.ready(ready)
    );
    wire fire=feed_window ? ready && !strobe && !locked && fault==0 : start;
    always @(posedge clk) begin
        if(rst || done) busy<=0;
        if(!rst && fire) busy<=1;
    end
    foc_core2 current(
        .clk(clk),.rst(rst),.start(fire),.hold(hold || (feed_window && |fault)),
        .ia(feed_window ? word_u : ia),
        .ib(feed_window ? word_v : ib),
        .ic(feed_window ? word_w : ic),
        .angle(feed_window ? turn_out : angle),
        .angle_out(feed_window ? turn_out : angle_out),
        .id_ref(id_ref),.iq_ref(iq_ref),.kp(kp),.ki(ki),.open(open),.vd_set(vd_set),
        .ff(ff),.id(id),.iq(iq),.vd(vd),.vq(vq),
        .cmp_a(cmp_a),.cmp_b(cmp_b),.cmp_c(cmp_c),
        .done(done),.mul_checked(mul_checked),.mul_bad(mul_bad)
    );
endmodule
`default_nettype wire
