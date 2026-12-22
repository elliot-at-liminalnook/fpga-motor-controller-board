// One synchronized observation per period. The external veto remains
// mandatory even with no power, illegal configuration or a stopped clock.
`default_nettype none
module e_monitor (
    input wire clk,reset,hard_ok,
    input wire consent,renew,proof,ack,test_start,
    input wire marker,driving,watching,
    output wire ss_n,sclk,
    output wire permit,eligible,
    output wire [15:0] reason,
    output wire sample,
    output reg trigger
`ifdef REVE_TEST
    ,output wire [11:0] trace_flags
`endif
);
    reg [8:0] tick;
    reg [15:0] tag;
    wire finish=tick==399;
    always @(posedge clk)begin
        if(reset)begin
            tick<=0;tag<=0;trigger<=0;
        end else begin
            tick<=finish ? 9'd0 : tick+1'b1;
            if(finish)tag<=tag+1'b1;
            trigger<=finish;
        end
    end
    // First synchronize the pulse sent back by the drive timer. One
    // leading edge must arrive near the beginning of every period.
    reg [2:0] sync;
    reg seen;
    wire arrival=sync[1] && !sync[2];
    always @(posedge clk)begin
        if(reset)begin sync<=0;seen<=0;end
        else begin
            sync<={sync[1:0],marker};
            if(finish)seen<=0;
            else if(arrival)seen<=1;
        end
    end
    wire [11:0] violations;
    wire ready;
    e_reader wire_port(.clk(clk),.reset(reset),.tick(tick),.tag(tag),
        .driving(driving),.watching(watching),.ss_n(ss_n),.sclk(sclk),
        .ready(ready),.violations(violations));
    wire broken=(arrival && (seen || tick<6 || tick>18)) ||
        (tick==19 && !seen) || (ready!=(tick==318)) || tick>399;
    wire fresh,update;
    e_age age(.clk(clk),.reset(reset),.finish(finish),
              .consent(consent),.renew(renew),.fresh(fresh),.update(update));
    e_rearm guard(.clk(clk),.reset(reset),.finish(finish),
        .hard_ok(hard_ok),.command_ok(fresh),.proof(proof),.ack(ack),.grant(update),.test_start(test_start),
        .observation(ready),.alarm(violations),.broken(broken),
        .permit(permit),.eligible(eligible),.reason(reason));
    assign sample=ready;
`ifdef REVE_TEST
    assign trace_flags=violations;
`endif
endmodule
`default_nettype wire
