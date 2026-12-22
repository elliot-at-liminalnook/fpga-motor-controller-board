// Divide the exact absolute countdown at a byte boundary. Check the
// equivalence at every edge, including reset and coincident renewal.
`default_nettype none
module e_split(
    input wire clk,reset,consent,accepted,
    output wire within_time
);
    reg [7:0] upper,lower;
    wire [15:0] remain={upper,lower};
    always @(posedge clk) begin
        if(reset || !consent)begin
            upper<=0;lower<=0;
        end else if(accepted)begin
            upper<=8'd187;lower<=8'd120;
        end else begin
            if(|remain)lower<=lower-1'b1;
            if((|upper) && lower==8'd0)upper<=upper-1'b1;
        end
    end
    assign within_time=|remain[15:1];
endmodule
`default_nettype wire
