// Receive a pair of bits per returned clock. Starting at select, the
// sources launch after each falling edge on the wire. The later receiver
// samples before a new falling edge can propagate back.
// The timing analysis must include both PCB directions and source tCO.
`default_nettype none
module e_reader(
    input wire clk,reset,
    input wire [8:0] tick,
    input wire [15:0] tag,
    input wire driving,watching,
    output reg ss_n, sclk,
    output wire ready,
    output wire [11:0] violations
);
    // Polynomial x^8 + x^2 + x + 1, direct MSB first. Append the remainder.
    function automatic [7:0] advance(input [7:0] c,input bit_in);
        advance={c[6:0],1'b0} ^ ((c[7]^bit_in) ? 8'h07 : 8'h00);
    endfunction
    reg [87:0] main,other;
    reg [7:0] check_a,check_b;
    reg [6:0] sampled;
    always @(posedge clk)begin
        if(reset)begin
            ss_n<=1;sclk<=0;sampled<=0;
        end else if(tick==119)begin
            ss_n<=0;sclk<=0;sampled<=0;
            check_a<=8'h5a;check_b<=8'ha5;
        end else if(!ss_n)begin
            if(tick==312)begin
                ss_n<=1;sclk<=0;
            end else begin
                sclk<=!sclk;
`ifdef E_EARLY
                if(!sclk)begin
`else
                if(sclk)begin
`endif
                    check_a<=advance(check_a,driving);
                    check_b<=advance(check_b,watching);
                    sampled<=sampled+1'b1;
                    if(sampled<88)begin
                        main<={main[86:0],driving};
                        other<={other[86:0],watching};
                    end
                end
            end
        end
    end
    wire invalid=ss_n || sclk || sampled!=96 || |check_a || |check_b ||
                 main[87:72]!=tag || other[87:72]!=tag ||
                 main[7:4]!=4'ha || other[7:1]!=7'h28;
    e_compare compare(.clk(clk),.reset(reset),.accept(tick==312),
        .primary_angle(main[71:56]),.witness_angle(other[71:56]),
        .u(main[55:40]),.v(main[39:24]),.w(main[23:8]),
        .du(other[55:40]),.dv(other[39:24]),.reference(other[23:8]),
        .clipped(main[0]),.flat(main[1]),.repeated_emf(main[2]),.jump(main[3]),
        .copy_clip(other[0]),.transport_error(invalid),.ready(ready),.violations(violations));
endmodule
`default_nettype wire
