`default_nettype none
// Three-phase PWM, "centre-aligned": a counter runs 0 -> HALF -> 0, and a phase's high switch is on while the
// counter is below that phase's compare value. So every on-pulse is centred on the moment the counter is 0.
//   sample : one clock long, when the counter reaches the top (the middle of the low switches' on-time)
//   valley : one clock long, when the counter is back at 0; new compare values are taken only here
// run = 0 turns all six switches off (the motor coasts).
module pwm3 #(parameter HALF = 900, parameter W = 11, parameter DEAD = 15, parameter START = 0, parameter MIN_CMD = 1) (
    input  wire         clk, rst, run,
    input  wire [W-1:0] cmp_a, cmp_b, cmp_c,
    output wire [2:0]   inh, inl,
    output reg          sample, valley
);
    reg [W-1:0] cnt, ca, cb, cc;
    reg         up;
    always @(posedge clk) begin
        sample <= 1'b0;
        valley <= 1'b0;
        if (rst) begin
            cnt <= START; up <= 1'b1; ca <= 0; cb <= 0; cc <= 0;
        end else if (up) begin
            cnt <= cnt + 1'b1;
            if (cnt == HALF - 1) begin up <= 1'b0; sample <= 1'b1; end
        end else begin
            cnt <= cnt - 1'b1;
            if (cnt == 1) begin up <= 1'b1; valley <= 1'b1; ca <= cmp_a; cb <= cmp_b; cc <= cmp_c; end
        end
    end
    // "run, and counter below compare", kept in flip-flops: one clock late on all three phases alike, which shifts
    // nothing that matters, and it keeps the comparison out of the dead-time logic's path
    reg ha, hb, hc, la, lb, lc;
    always @(posedge clk) begin
        ha <= run && (cnt < ca); la <= run && !(cnt < ca);
        hb <= run && (cnt < cb); lb <= run && !(cnt < cb);
        hc <= run && (cnt < cc); lc <= run && !(cnt < cc);
    end

    // Admit a new command only if the next MIN_CMD carrier samples
    // (including this one) stay on its side of the comparison. A low
    // command can span the peak. At the valley, where new widths arrive,
    // defer any uncertain starts. Never extend a command or delay a stop.
    localparam [W:0] LOOK = MIN_CMD - 1;
    wire [W:0] ahead = {1'b0,cnt} + LOOK;
    wire over_peak = ahead > HALF;
    wire [W:0] end_count = up ? (over_peak ? 2*HALF-ahead : ahead) : {1'b0,cnt}-LOOK;
    wire can_start = up || cnt >= MIN_CMD;
    wire [2:0] low_at_end = {end_count >= cc, end_count >= cb, end_count >= ca};
    reg [2:0] may_h, may_l;
    always @(posedge clk) begin
        may_h <= {3{can_start && !over_peak && up}} & ~low_at_end |
                 {3{can_start && !up}};
        may_l <= {3{can_start}} & low_at_end;
    end
    // Once asserted, only the original request controls pulse termination.
    wire [2:0] start_h = MIN_CMD == 1 ? 3'b111 : may_h | inh;
    wire [2:0] start_l = MIN_CMD == 1 ? 3'b111 : may_l | inl;
    generate if (MIN_CMD < 1 || MIN_CMD > HALF) begin : invalid_command
        MIN_CMD_must_be_in_1_to_HALF invalid_setting();
    end endgenerate
    deadtime #(.DEAD(DEAD)) da (.clk(clk), .rst(rst), .want_h(ha && start_h[0]), .want_l(la && start_l[0]), .h(inh[0]), .l(inl[0]));
    deadtime #(.DEAD(DEAD)) db (.clk(clk), .rst(rst), .want_h(hb && start_h[1]), .want_l(lb && start_l[1]), .h(inh[1]), .l(inl[1]));
    deadtime #(.DEAD(DEAD)) dc (.clk(clk), .rst(rst), .want_h(hc && start_h[2]), .want_l(lc && start_l[2]), .h(inh[2]), .l(inl[2]));
endmodule

// One half-bridge: never both switches on, and DEAD clocks with both off between one going off and the other on.
module deadtime #(parameter DEAD = 15) (
    input  wire clk, rst, want_h, want_l,
    output reg  h, l
);
    reg [7:0] t;
    always @(posedge clk) begin
        if (rst) begin
            h <= 1'b0; l <= 1'b0; t <= DEAD;
        end else if (h && !want_h) begin
            h <= 1'b0; t <= DEAD;
        end else if (l && !want_l) begin
            l <= 1'b0; t <= DEAD;
        end else if (t != 0) begin
            t <= t - 1'b1;
        end else if (want_h && !l) begin
            h <= 1'b1;
        end else if (want_l && !h) begin
            l <= 1'b1;
        end
    end
    // Make truncation an elaboration failure in both Yosys hierarchy
    // -check and Verilator, even without running a single clock.
    generate if (DEAD < 0 || DEAD > 255) begin : invalid_deadtime
        DEAD_must_fit_8_unsigned_bits invalid_setting();
    end endgenerate
endmodule
