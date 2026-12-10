`default_nettype none
// Decides whether the bridge may run, and brings the motor to a stop by itself when the logic side goes away.
//
//   OFF   every switch off. Left only by a "run" request with no fault and the link alive.
//   RUN   the current targets are the ones asked for.
//   RAMP  the link is lost: both targets step towards zero, RAMP_STEP each PWM period. At zero -> OFF.
//         If that has not happened by the (RAMP_MAX + 1)-th period -> OFF anyway. (The count runs 0 .. RAMP_MAX and
//         its comparison is used a period later: 2,001 periods, not 2,000. fpga/dual/tests/test_safety.py, 2026-12-10.)
//         EXCEPT while "fast" is high (2026-12-10): the motor is turning faster than the battery can hold by itself
//         (field weakening is at work). Switching off then lets the motor's voltage push current back through the
//         MOSFETs' diodes, unasked. So the targets asked for are still followed (the caller asks for braking), the
//         ramp's clock does not run, and the ramp to zero starts when "fast" has gone. The caller must bound how long
//         "fast" may hold RAMP (channel_core.v does: 2 s, then "halt").
//   "halt" (2026-12-10): the bridge cannot act or must not: OFF at the next period, from any state, targets zero, with
//         no ramp. The caller keeps the reason latched (a gate-driver fault, a hold that ran out of time) and keeps
//         run_req low until it is cleared. Tied low in trial_top.v.
//
// The link counts as lost when logic_present is low (the logic side has no power: seen at once), or when no
// heartbeat has arrived for TIMEOUT periods (something has crashed but still has power).
// A current above I_TRIP on any phase for TRIP_N periods in a row -> OFF at once, and a fault that must be cleared.
// The three current readings not adding up to zero (sense_bad) for TRIP_N periods in a row -> OFF at once too.
// All four numbers are PLACEHOLDERS: nobody has chosen them yet (fpga-plan.md, decision 1).
module safety #(
    parameter TIMEOUT   = 200,                 // PWM periods without a heartbeat: 10 ms at 20 kHz
    parameter RAMP_STEP = 60,                  // Q15 per period
    parameter RAMP_MAX  = 2000,                // periods
    parameter signed [15:0] I_TRIP = 16'sd15887,   // 80 A if full scale is 165 A
    parameter TRIP_N    = 3
) (
    input  wire               clk, rst,
    input  wire               tick,            // one clock per PWM period, after new currents are in
    input  wire               heartbeat,       // one clock: a heartbeat message arrived
    input  wire               logic_present,
    input  wire               run_req, clear_fault,
    input  wire               fast,            // too fast to switch off safely (above)
    input  wire               halt,            // OFF now, no ramp (above)
    input  wire               sense_bad,       // A + B + C is far from zero (worked out in the top level)
    input  wire signed [15:0] ia, ib, ic,
    input  wire signed [15:0] id_cmd, iq_cmd,
    output reg  signed [15:0] id_ref, iq_ref,
    output reg  [1:0]         state,
    output wire               run,
    output reg                fault_over, fault_link, fault_sense
);
    localparam OFF = 2'd0, RUN = 2'd1, RAMP = 2'd2;
    assign run = (state != OFF);

    function signed [15:0] toward0(input signed [15:0] x);
        toward0 = (x > RAMP_STEP) ? x - RAMP_STEP : (x < -RAMP_STEP) ? x + RAMP_STEP : 16'sd0;
    endfunction
    function over(input signed [15:0] x);
        over = (x > I_TRIP) || (x < -I_TRIP);
    endfunction

    // Counters start from zero (a counter loaded with any other number does not pack into one carry chain on
    // this FPGA, and was the slowest path), and every comparison is worked out a clock early and kept in a flip-flop.
    // Nothing here changes faster than once per PWM period, so that costs nothing, and it keeps each path short
    // enough for the clock.
    reg [15:0] quiet;                          // periods since the last heartbeat; stops at TIMEOUT
    reg [15:0] ramping;                        // periods spent ramping; stops at RAMP_MAX
    reg        seen;                           // a heartbeat has arrived since reset
    reg [3:0]  hits, bad;
    reg [1:0]  lp;
    reg        alive, ramp_end, at_zero, ov, tripped, bad_long;
    reg signed [15:0] id_next, iq_next;        // the targets one ramp step nearer zero
    wire link_ok = lp[1] && alive;

    always @(posedge clk) begin
        lp       <= {lp[0], logic_present};
        ov       <= over(ia) || over(ib) || over(ic);
        alive    <= seen && (quiet != TIMEOUT);
        ramp_end <= (ramping == RAMP_MAX);
        at_zero  <= (id_ref == 0) && (iq_ref == 0);
        tripped  <= (hits >= TRIP_N - 1);
        bad_long <= (bad >= TRIP_N - 1);
        id_next  <= toward0(id_ref);
        iq_next  <= toward0(iq_ref);
        if (rst) begin
            state <= OFF; id_ref <= 0; iq_ref <= 0; quiet <= 0; seen <= 1'b0; ramping <= 0; hits <= 0; bad <= 0;
            fault_over <= 1'b0; fault_link <= 1'b0; fault_sense <= 1'b0;
        end else begin
            if (heartbeat) begin quiet <= 0; seen <= 1'b1; end
            else if (tick && alive) quiet <= quiet + 1'b1;
            if (clear_fault && state == OFF) begin fault_over <= 1'b0; fault_link <= 1'b0; fault_sense <= 1'b0; end
            if (tick) begin
                // the count stops at 15 (2026-12-10): it runs in OFF too, and wrapping 15 -> 0 let a start with the
                // current already over the level run 2 or 3 periods before the trip instead of 1 (test_safety.py, D6)
                hits <= ov ? ((&hits) ? hits : hits + 1'b1) : 4'd0;
                bad  <= (sense_bad && state != OFF) ? bad + 1'b1 : 4'd0;
                case (state)
                    OFF: begin
                        id_ref <= 0; iq_ref <= 0; ramping <= 0;
                        if (run_req && link_ok && !fault_over && !fault_link && !fault_sense) state <= RUN;
                    end
                    RUN: begin
                        id_ref <= id_cmd; iq_ref <= iq_cmd;
                        if (!link_ok) begin state <= RAMP; fault_link <= 1'b1; end
                        else if (!run_req) state <= RAMP;
                    end
                    RAMP: begin
                        if (fast) begin id_ref <= id_cmd; iq_ref <= iq_cmd; end
                        else begin
                            id_ref <= id_next; iq_ref <= iq_next;
                            if (!ramp_end) ramping <= ramping + 1'b1;
                            if (at_zero || ramp_end) state <= OFF;
                        end
                    end
                    default: state <= OFF;
                endcase
                if (state != OFF && tripped && ov) begin
                    state <= OFF; fault_over <= 1'b1; id_ref <= 0; iq_ref <= 0;
                end
                if (state != OFF && bad_long && sense_bad) begin
                    state <= OFF; fault_sense <= 1'b1; id_ref <= 0; iq_ref <= 0;
                end
                if (state != OFF && halt) begin state <= OFF; id_ref <= 0; iq_ref <= 0; end
            end
        end
    end
endmodule
