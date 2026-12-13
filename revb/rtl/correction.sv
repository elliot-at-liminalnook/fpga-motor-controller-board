// Experimental only. Magnitude is a 32-point approximation over 60 electrical
// degrees. Taper to zero on both sides of the low-effort test range.
module correction #(parameter HEAVY=0)(
  input wire [15:0] angle,
  input wire signed [15:0] request,
  output wire signed [15:0] bias
);
  wire [15:0] six=angle*6;
  wire [4:0] index=six[15:11];
  wire [4:0] sector=index[4] ? ~index : index;
  wire [15:0] amp=request[15] ? -request : request;
  wire [4:0] weight=amp<16 ? amp[4:0] : amp<=32 ? 16 : amp<48 ? 48-amp : 0;
  reg [10:0] peak;
  always @* case(sector)
    5'd0: peak=HEAVY ? 11'd1051 : 11'd900;
    5'd1: peak=HEAVY ? 11'd1052 : 11'd903;
    5'd2: peak=HEAVY ? 11'd1053 : 11'd909;
    5'd3: peak=HEAVY ? 11'd1055 : 11'd917;
    5'd4: peak=HEAVY ? 11'd1057 : 11'd928;
    5'd5: peak=HEAVY ? 11'd1060 : 11'd940;
    5'd6: peak=HEAVY ? 11'd1063 : 11'd954;
    5'd7: peak=HEAVY ? 11'd1067 : 11'd968;
    5'd8: peak=HEAVY ? 11'd1070 : 11'd983;
    5'd9: peak=HEAVY ? 11'd1074 : 11'd997;
    5'd10: peak=HEAVY ? 11'd1077 : 11'd1011;
    5'd11: peak=HEAVY ? 11'd1080 : 11'd1023;
    5'd12: peak=HEAVY ? 11'd1082 : 11'd1034;
    5'd13: peak=HEAVY ? 11'd1084 : 11'd1042;
    5'd14: peak=HEAVY ? 11'd1085 : 11'd1048;
    5'd15: peak=HEAVY ? 11'd1086 : 11'd1051;
    default: peak=0;
  endcase
  wire [15:0] product=peak*weight;
  wire signed [15:0] value={4'd0,product[15:4]};
  assign bias=request[15] ? -value:value;
endmodule
