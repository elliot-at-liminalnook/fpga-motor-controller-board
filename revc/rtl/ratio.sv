// Compare mechanical motor angle with an independent output encoder.
// 4096 and 65536 counts each cover a full turn. Arithmetic wraps by design.
// The serial receiver owns frame validity, age and the latched mismatch.
module ratio_check(
    input wire [11:0] rotor,
    input wire [15:0] position,
    input wire ten, twelve, aligned,
    output wire apart
);
    wire [15:0] eight={position[12:0],3'b0};
    wire [15:0] more=twelve ? {position[13:0],2'b0} :
                      ten ? {position[14:0],1'b0} : 16'b0;
    wire signed [15:0] deviation = $signed({rotor,4'b0}-eight-more);
    assign apart=(ten && twelve) ||
                 (aligned && (deviation < -16'sd364 || deviation > 16'sd364));
endmodule
