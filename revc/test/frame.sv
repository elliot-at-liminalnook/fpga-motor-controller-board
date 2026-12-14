// Multiple repetitions of the exact carrier. The clock stays at 36 MHz.
`default_nettype none
module frame_bank (
    input wire clk,rst,run,
    input wire [10:0] a,b,c,
    output wire [20:0] upper,lower,
    output wire [6:0] valley
);
    for(genvar k=0;k<7;k=k+1) begin:cell_i
        localparam N=k==0 || k==5 ? 1 : k==1 || k==6 ? 2 : k==2 ? 3 : 5;
        frame_pwm #(.MULT(N),.BLANK(k>=5 ? 6 : 1),.LOOK(k>=5 ? 12 : 5),
                    .DISTRIBUTE(k==4 ? 0 : 1)) pwm(
            .clk(clk),.rst(rst),.run(run),.cmp_a(a),.cmp_b(b),.cmp_c(c),
            .inh(upper[3*k+:3]),.inl(lower[3*k+:3]),.sample(),.valley(valley[k]));
    end
endmodule
