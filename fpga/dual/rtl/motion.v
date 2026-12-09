`default_nettype none
// The outer loop: from where the motor is and where it should be, the torque-making current to ask for.
// TRIAL: written on 2026-12-09 for the closed-loop simulation (sim/14_closed_loop). The gains' formats and the
// update rate are first choices, not tuned on a motor.
//
//   mode 0  torque    the current target is passed straight through
//   mode 1  speed     current = g1 x (target - speed) / 16 + sum of g2 x (target - speed) / 256
//   mode 2  position  current = g1 x (target - position) / 16 - g2 x speed / 16
// In modes 1 and 2 the result is kept within +-limit (the current-target register, used as the limit).
//
// Units. Position: encoder counts, 8192 to a turn, counted across turns in 32 bits. Speed: counts per EVERY
// periods (20 PWM periods = 1 ms at 20 kHz). Current: Q15 of the converter's full scale, as everywhere else.
// The loop runs once per EVERY periods. The two multiplications are written as plain "*": they have a millisecond.
module motion #(parameter EVERY = 20, parameter CPR = 8192, parameter W = 13) (
    input  wire               clk, rst,
    input  wire               tick,           // one clock per PWM period
    input  wire               hold,           // 1: the bridge is off; the sum is kept at zero
    input  wire [1:0]         mode,
    input  wire [W-1:0]       count,          // the encoder, 0 .. CPR-1
    input  wire signed [15:0] target, limit, g1, g2,
    output reg  signed [15:0] iq_out,
    output reg  signed [31:0] position,
    output reg  signed [15:0] speed
);
    reg [W-1:0] last;
    reg [7:0]   n;
    reg signed [31:0] pos_then, integ;
    wire signed [W:0] raw = {1'b0, count} - {1'b0, last};
    // the shortest way round: a step of more than half a turn is the wrap from CPR-1 to 0 or back
    wire signed [W:0] step = (raw > CPR / 2) ? raw - CPR : (raw < -(CPR / 2)) ? raw + CPR : raw;
    wire signed [15:0] lim = (limit < 0) ? -limit : limit;
    function signed [15:0] clamp(input signed [47:0] x, input signed [15:0] l);
        clamp = (x > l) ? l : (x < -l) ? -l : x[15:0];
    endfunction
    wire signed [31:0] moved = position - pos_then;
    wire signed [31:0] err = (mode == 2'd2) ? {{16{target[15]}}, target} - position : {{16{target[15]}}, target} - moved;
    wire signed [47:0] p_term = (g1 * err) >>> 4;
    wire signed [47:0] d_term = (g2 * moved) >>> 4;
    wire signed [47:0] i_next = integ + ((g2 * err) >>> 8);
    wire signed [15:0] i_lim = clamp(i_next, lim);
    // No wind-up: while the answer is already at the limit and the error would push it further, the sum is not
    // added to. (Clamping the sum alone was not enough: it filled to the limit during a long acceleration and the
    // speed overshot by 10 %, in the closed-loop simulation of 2026-12-09.)
    wire signed [47:0] sum_now = p_term + integ;
    wire stuck = (sum_now > lim && err > 0) || (sum_now < -lim && err < 0);
    always @(posedge clk) begin
        if (rst) begin
            last <= 0; n <= 0; position <= 0; pos_then <= 0; speed <= 0; integ <= 0; iq_out <= 0;
        end else begin
            last <= count;
            position <= position + step;
            if (tick) begin
                n <= (n == EVERY - 1) ? 8'd0 : n + 1'b1;
                if (n == EVERY - 1) begin
                    speed <= moved[15:0];
                    pos_then <= position;
                    case (mode)
                        2'd1: begin
                            integ <= hold ? 32'sd0 : stuck ? integ : {{16{i_lim[15]}}, i_lim};
                            iq_out <= clamp(p_term + (stuck ? integ : {{16{i_lim[15]}}, i_lim}), lim);
                        end
                        2'd2: begin integ <= 0; iq_out <= clamp(p_term - d_term, lim); end
                        default: begin integ <= 0; iq_out <= limit; end
                    endcase
                end
                if (mode == 2'd0) iq_out <= limit;
            end
        end
    end
endmodule
