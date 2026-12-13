// Standalone H acquisition candidate. Signed, centered, calibrated input.
// 0.5 mOhm, gain 40, +/-3.3 V differential ADC. Keep the raw diagnostic code.
// Not the independent trip and not integrated into the routed pair.
module range_h(
 input wire signed [15:0] raw,
 input wire sample_ok,
 output wire signed [15:0] feedback,
 output wire feedback_ok,
 output wire outside_swing
);
 // 165 / 80 = 33 / 16. Use magnitude for symmetric ties-to-even.
 wire [15:0] magnitude=raw[15] ? (~raw+16'd1) : raw;
 wire [20:0] scaled={magnitude,5'b0}+{5'b0,magnitude};
 wire round_up=scaled[3] && (|scaled[2:0] || scaled[4]);
 wire [16:0] rounded=scaled[20:4]+{16'b0,round_up};
 // Mark estimated +/-3 V differential boundary and missing acquisitions.
 assign outside_swing=magnitude>=16'd29790;
 assign feedback_ok=sample_ok && !outside_swing &&
                    rounded<=(raw[15] ? 17'd32768 : 17'd32767);
 wire [15:0] signed_code=raw[15] ? (~rounded[15:0]+16'd1) : rounded[15:0];
 assign feedback=feedback_ok ? signed_code : 16'd0;
endmodule
