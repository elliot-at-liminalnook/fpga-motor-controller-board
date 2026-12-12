`default_nettype none
// Finds out what motor is connected, with nothing known about it but a safe current to test it with.
// TRIAL: written on 2026-12-09 for the simulation in sim/16_identify. Not run on a motor.
//
// What it measures, in order. "d" is the direction the bridge is pushing current along; the rotor turns its
// magnets to line up with it and then sits still.
//   1. RESISTANCE. A voltage along a fixed direction is raised slowly until the test current flows (voltage "vb"),
//      and held until the rotor has swung into line and is still. It is then lowered slowly until three quarters of the
//      test current flows ("va"), and the current is let settle there. (Not half: at small currents the bridge's
//      loss in its pauses is no longer the same at both points, and the answer came out 8 % low.)
//      resistance = (vb - va) / (current at vb - current at va).
//      Two points, not one: the bridge loses about half a volt in the pauses between its switches, the same at
//      both points, so the difference does not see it. One point would be wrong by that much.
//   2. INDUCTANCE. When the voltage then steps from va back up to vb the current rises along a curve. The area between
//      that curve and where it ends, divided by the size of the rise, is the time constant L / R, whatever the curve's
//      shape in between. So nothing has to be timed: the readings are added up.
//   3. GAINS for the current loop, from 1 and 2: ki = R x (2 pi x 1 kHz) x one period, kp = ki x (L / R in periods).
//      If kp does not fit its register the loop is made slower by halves until it does ("slower" in the flags).
//   4. POLE PAIRS and DIRECTION. The current loop now holds the test current, and its direction is turned through TURNS whole electrical turns and
//      the position sensor's counts are watched. pairs = TURNS x counts per turn / counts moved. If the counts went
//      down, the sensor counts the other way from the windings: "dir".
//   5. OFFSET. After those whole turns the rotor is lined up with direction 0 again. The bridge goes back to plain
//      voltage until the rotor is still, and the sensor's count there is the offset.
//   6. BACK-EMF. With all that loaded, the real current loop spins the motor with the test current. The voltage the
//      loop needs grows with speed. Speed is noted once that voltage has grown by 5 % of half the bus, and again when it
//      has grown by 10 % more.
//      back-EMF constant = (voltage difference) / (speed difference). Again two points, for the same reason.
//
// Units, as everywhere: currents Q15 of the converter's full scale, voltages Q15 of half the bus, one PWM period
// per "tick". The host turns the results into ohms, henries and volt-seconds (sim/16_identify/run.py shows how).
//
// LIMITS (the 2026-12-10 audit, findings 11, 13, 21, 22, 29; fpga/dual/tests/test_identify_audit.py):
//   - the test current used is i_test held to i_max (register 32), and a start is refused (flag 4) unless that is
//     64 to 16383 (0.3 to 82 A at 165 A full scale). So a negative, zero or tiny register 17, or one above i_max,
//     never drives the motor at it. Below 64 the 1/32 and 3/4 comparisons mean nothing; 16383 is above the 80 A trip.
//   - every wait for the rotor and current to settle (RAMP2, SET2, STEP, ROT1) gives up after 16383 ticks with
//     flag 8, "did not settle", and the bridge is given back. That is 0.82 s (a choice, no reference). The five
//     motors of sim/16_identify finish without reaching it: its run.py fails on flag 8.
//     Kept under 16384 so that STEP's n and its n_stop = 2n cannot wrap.
//   - RAMP2 raises the voltage no further than twice RAMP1's, nor than V_MAX: past that, flag 1.
//   - the sensor may flicker by one count while "still"; a rotor that moves on by two counts is not still.
// NOT COVERED: a motor that cannot turn freely (steps 4 to 6 need it to); a motor whose inductance differs along
// and across the magnets (one figure is measured, along); friction that holds the rotor away from where it should
// rest; a sensor with other than 8192 counts; noise in the current larger than the settling tolerance, which now
// ends the run with flag 8 rather than hanging, but is not measured, so how often that happens is not known.
module identify #(
    parameter TURNS = 6,                  // electrical turns in step 4. NOT free to change: the profile in ROT adds up to 6
    parameter SLEW = 4,                   // Q15 of half the bus per tick: about 3 mV per period on 50 V
    parameter signed [15:0] V_MAX = 16'sd16384   // give up if this much voltage (half of what there is) makes no current
) (
    input  wire               clk, rst,
    input  wire               tick,           // one clock per PWM period
    input  wire               start,          // one clock: begin
    input  wire               enabled,        // the bridge is running; if this falls the run is abandoned
    input  wire signed [15:0] i_test,
    input  wire signed [15:0] i_max,          // the winding current limit (register 32): the test current is held to it
    input  wire signed [15:0] id, vq,         // from the current loop
    input  wire signed [31:0] position,
    input  wire        [12:0] count,
    input  wire signed [15:0] speed,
    output reg                active, open, steer,
    output reg         [15:0] angle_f,
    output reg  signed [15:0] vd_set, id_ref, iq_ref,
    output reg                load,           // one clock: kp and ki are ready to be taken
    output reg                load_m,         // one clock: pairs, offset and dir are
    output reg                load_f,         // one clock: kff is
    output reg  signed [15:0] kff,            // step 6 as the loop wants it: Q15 volts x 256 per (65536ths of a turn per tick)
    output reg         [5:0]  pairs,
    output reg         [12:0] offset,
    output reg                dir,
    output reg  signed [15:0] kp, ki,
    output reg  signed [15:0] r_dv, r_di,     // step 1: voltage difference, current difference
    output reg         [15:0] r_tau,          // step 2: L / R in sixteenths of a period
    output reg  signed [31:0] r_moved,        // step 4: counts moved
    output reg  signed [15:0] r_dvq, r_ds,    // step 6: voltage difference, speed difference (counts per 128 ticks)
    output reg         [8:0]  flags,          // 0 done, 1 no current, 2 did not turn, 3 never reached speed, 4 abandoned or refused, 7:5 slower, 8 did not settle
    output wire               mul_checked, mul_bad   // the multiplier block's self-check (mul_dsp.v)
);
    localparam IDLE = 0, RAMP1 = 1, RAMP2 = 2, SET2 = 3, STEP = 4, DIV1 = 5, DIV2 = 6, GAIN = 7, FIT = 8, ROT0 = 9,
               ROT = 10, ROT1 = 11, DIV3 = 12, LOAD = 13, SPIN = 14, DONE = 15, DIV4 = 16, DIVS = 17, ACC = 18, ACCW1 = 19, ACCW2 = 20;
    reg [4:0] st;
    // the test current used: i_test, held to i_max (finding 22). Combinational, so lowering i_max in mid-run counts.
    wire signed [15:0] it = (i_test > i_max) ? i_max : i_test;
    wire        it_bad = it[15] || it[14] || it[13:6] == 8'd0;      // not 64 to 16383: a start is refused
    // settling: the current averaged over 32 ticks, against the 32 before
    reg signed [21:0] acc;
    reg signed [15:0] avg, prev;
    reg [5:0]  blk;
    reg [7:0]  blocks;
    reg        settled, fresh;
    // Settled: three blocks in a row within tol of the one before, and the sensor not moving by a single count.
    // (The current alone cannot tell: near its resting place a creeping rotor changes it hardly at all, and an
    // offset read then was 10 degrees out.) The rotor creeps to its resting place slowly (the
    // windings brake it), and while it creeps it makes a voltage of its own that spoils both measurements: with a
    // looser test the resistance came out 21 % high in the simulation of 2026-12-09.
    wire signed [15:0] tol = (it >>> 9) + 16'sd6;
    reg [1:0] calm;
    reg        late;
    // the size of r_ds, at its own width. Written in line, the minus was worked out at the divider's 32 bits on an
    // unsigned copy, and a sensor counting backwards got a feed-forward constant of 0 (simulation, 2026-12-09).
    wire [15:0] ds_size = r_ds[15] ? (~r_ds + 16'd1) : r_ds;
    reg [15:0] n_stop;
    // "Still" allows the sensor one count of flicker (finding 13: a quadrature sensor resting on an edge flickers,
    // and with an exact comparison the run never settled). "where" is kept until the sensor is two counts away from
    // it, so a rotor that creeps on is still caught: one count is 0.04 degrees of the shaft.
    reg [15:0] where;                      // where the sensor was when it last moved
    reg        still;                      // it is within one count of that
    wire [15:0] dpos = position[15:0] - where;
    wire        near = dpos == 16'd0 || dpos == 16'd1 || dpos == 16'hffff;
    wire signed [16:0] drift = avg - prev;
    // one divider: 48 bits by 32, a bit a clock
    reg [47:0] num_in, quo;
    reg [31:0] den;
    reg [31:0] rem;
    reg [5:0]  bit_n;
    reg        div_busy, div_go;
    // The high end of quo still holds the unused numerator bits.
    // After each step rem < den (nonzero). Thus the trial remainder
    // needs 33 bits, and one subtract gives both comparison and result.
    // For den==0 this still shifts in 48 ones as in the original.
    wire [32:0] trial = {rem,quo[47]};
    wire [33:0] difference = {1'b0,trial} - {2'b0,den};
    always @(posedge clk) begin
        if (div_go) begin rem <= 0; quo <= num_in; bit_n <= 6'd48; div_busy <= 1'b1; end
        else if (div_busy) begin
            rem <= difference[33] ? trial[31:0] : difference[31:0];
            quo <= {quo[46:0],!difference[33]};
            bit_n <= bit_n - 1'b1;
            if (bit_n == 6'd1) div_busy <= 1'b0;
        end
    end
    reg signed [15:0] va, vb, i1, i2, vq_f, vqa, sa;
    // RAMP2's limit: twice RAMP1's vb (vb is never negative). No added margin: vb already holds the bridge's loss in
    // its pauses, about half a volt (above), so twice it is at least that much above the voltage the current needs.
    wire signed [16:0] v_lim = {vb, 1'b0};
    wire signed [16:0] vd_wide = {vd_set[15], vd_set};
    reg signed [39:0] sum;
    reg [15:0] n, wait_n;
    reg signed [31:0] p0;
    // Positive gain products are at most (2^24-1)*643 before
    // shifting down 8 bits. R is used only in bits 23:0 before FIT.
    reg [25:0] kp_w, ki_w;
    reg [2:0]  slower;
    reg        got_a, waiting;
    wire [15:0] back = wait_n - 16'd3056;
    wire [7:0]  step = (wait_n < 16'd2048) ? 8'd1 + wait_n[10:4] : (wait_n < 16'd3056) ? 8'd128 : 8'd128 - back[10:4];
    // ONE MULTIPLIER for the four products this module needs, each in a state of its own (2026-12-09: written as
    // plain "*" they made the two-channel design too large for the FPGA).
    // SINCE 2026-12-10 IT IS ONE OF THE FPGA'S OWN MULTIPLIER BLOCKS (mul_dsp.v): "mu" is the product of what mu_a and
    // mu_b were TWO CLOCKS BEFORE. So the step before ACC waits two clocks (ACCW1, ACCW2), and GAIN takes six clocks
    // instead of three. The same numbers are multiplied; nothing here is timed in clocks, only in PWM periods.
    reg  signed [24:0] mu_a;
    reg  signed [16:0] mu_b;
    wire signed [44:0] mu_w;
    mul_dsp mul (.clk(clk), .rst(rst), .a({{2{mu_a[24]}}, mu_a}), .b({mu_b[16], mu_b}), .p(mu_w), .checked(mul_checked), .bad(mul_bad));
    wire signed [41:0] mu = mu_w[41:0];
    reg  [2:0]  gstep;
    reg  [47:0] kpt;
    always @(*) begin
        mu_a = {9'd0, n}; mu_b = {i2[15], i2};                                   // ACC: n x i2
        if (st == GAIN) case (gstep)
            3'd0: begin mu_a = {1'b0, ki_w[23:0]}; mu_b = {1'b0, r_tau}; end      // R x tau
            3'd1: begin mu_a = {1'b0, ki_w[23:0]}; mu_b = 17'sd643; end          // R x 643
            default: begin mu_a = {1'b0, (kpt[47:29] != 0) ? 24'hffffff : kpt[28:5]}; mu_b = 17'sd161; end   // (R x tau / 32) x 161, held at its largest (review, 2026-12-09)
        endcase
    end
    wire signed [39:0] area = mu - sum;                             // between the rising current and where it ends
    wire signed [31:0] moved = position - p0;
    wire [31:0] moved_abs = moved[31] ? -moved : moved;
    wire signed [15:0] di = i2 - i1;
    // THE STEP IS MADE EIGHT TIMES, each a little higher than the last, and the eight are added up (2026-12-10).
    // Why: the converter reads current in steps of 16 counts (80 mA), and the final current of the step enters the
    // sum hundreds of times. Where it falls within one converter step moved the inductance by more than 10 %
    // (sim/16_identify/quantization.py). Raising both voltages of the step by an eighth of a converter step's worth
    // each time puts the final current at eight places across one step, and the rounding averages out.
    // "sh_q" is that rise in voltage, with 8 more bits: 2 counts of current x (vb - va) / (a quarter of the test current).
    reg [2:0]  rep;
    reg [23:0] sh_q, sh_acc;
    wire [23:0] sh_next = sh_acc + sh_q;
    wire signed [15:0] sh = sh_acc[23:8];
    reg signed [43:0] area_acc;
    reg signed [19:0] di_acc;

    // Speed for step 6: how far the sensor has moved in the last 128 ticks (6.4 ms). The loop's own speed figure is
    // counts per millisecond, and a slow motor with many poles reaches the second voltage at ten of those: too
    // coarse. This figure is late by half its window, but by the same amount at both points while the motor speeds
    // up steadily, so the difference is not.
    // The travel over the last 128 ticks, worked out once every 128 ticks (2026-12-09; it was kept for every tick
    // from a store of the last 128 positions, which cost the FPGA about a thousand logic cells per channel). The
    // spin step below only looks at it in the tick after it is new (slot 0).
    reg [6:0]  slot;
    reg [15:0] old;
    reg signed [15:0] travel;
    always @(posedge clk) if (tick) begin
        slot <= slot + 1'b1;
        if (slot == 7'd127) begin travel <= position[15:0] - old; old <= position[15:0]; end
    end

    task restart_settle; begin acc <= 0; blk <= 0; blocks <= 0; settled <= 1'b0; calm <= 0; wait_n <= 0; end endtask
    // TIMEOUT (finding 13): a settling wait has gone on for 16383 ticks. wait_n counts the ticks: it is free in these
    // four states, and restart_settle zeroes it. STEP's second wait counts only until it has settled ("late"); after
    // that it is bounded by n_stop.
    wire timed_out = &wait_n[13:0] && (st == RAMP2 || st == SET2 || st == ROT1 || (st == STEP && !(waiting && late)));

    always @(posedge clk) begin
        load <= 1'b0; load_m <= 1'b0; load_f <= 1'b0; div_go <= 1'b0; fresh <= 1'b0;
        if (tick) begin                                   // the settling detector runs all the time
            wait_n <= wait_n + 1'b1;                      // every tick, in every state (ROT0, ROT and SPIN count with it)
            if (blk == 6'd31) begin
                avg <= (acc + id) >>> 5; prev <= avg; acc <= 0; blk <= 0; fresh <= 1'b1;
                still <= near; if (!near) where <= position[15:0];
                if (blocks != 8'hff) blocks <= blocks + 1'b1;
            end else begin acc <= acc + id; blk <= blk + 1'b1; end
        end
        if (fresh) begin
            if (blocks >= 8'd2 && drift <= tol && drift >= -tol && still) begin if (calm != 2'd3) calm <= calm + 1'b1; end else calm <= 0;
            settled <= (calm == 2'd3);
        end
        if (rst) begin
            st <= IDLE; active <= 1'b0; open <= 1'b0; steer <= 1'b0; angle_f <= 0; vd_set <= 0; id_ref <= 0; iq_ref <= 0; flags <= 0;
            kff <= 0; pairs <= 6'd7; offset <= 0; dir <= 1'b0; kp <= 0; ki <= 0; r_dv <= 0; r_di <= 0; r_tau <= 0; r_moved <= 0; r_dvq <= 0; r_ds <= 0;
            waiting <= 1'b0;
        end else if (active && !enabled) begin            // a trip, a stop, a lost link: give the bridge back at once
            st <= IDLE; active <= 1'b0; open <= 1'b0; steer <= 1'b0; vd_set <= 0; id_ref <= 0; iq_ref <= 0; flags[4] <= 1'b1;
            waiting <= 1'b0;                              // or the next run skips RAMP2's wait for the rotor (finding 21)
        end else case (st)
            // A start while the bridge is not running, or with a test current out of range, is refused, and says so:
            // it is not remembered for later.
            // Last run's figures are cleared at any start, refused or not, so a channel never shows the other motor's
            // (identify is shared; finding 29).
            IDLE: if (start) begin
                    r_dv <= 0; r_di <= 0; r_tau <= 0; r_moved <= 0; r_dvq <= 0; r_ds <= 0;
                    if (!enabled || it_bad) flags <= 9'b0_0001_0000;
                    else begin
                        active <= 1'b1; open <= 1'b1; steer <= 1'b1; angle_f <= 0; vd_set <= 0; id_ref <= 0; iq_ref <= 0; flags <= 0; st <= RAMP1;
                        rep <= 0; sh_acc <= 0; sh_q <= 0; area_acc <= 0; di_acc <= 0; waiting <= 1'b0;
                    end
                  end
            RAMP1: if (tick) begin                        // up, slowly, until the whole test current flows
                    if (id >= it) begin vb <= vd_set; restart_settle; st <= RAMP2; end
                    else if (vd_set > V_MAX) begin flags[1] <= 1'b1; st <= DONE; end
                    else vd_set <= vd_set + SLEW;
                   end
            // The rotor swings into line, and while it swings it holds the current down, so the voltage has usually gone
            // too far: once it is still, the voltage is walked back until the current is the test current again.
            // It is raised no further than twice what RAMP1 needed, nor than V_MAX: a phase come loose reads no
            // current, and without the limit the voltage climbed to full scale and wrapped to full negative (finding 11).
            RAMP2: if (tick) begin
                    if (!waiting) begin if (settled) waiting <= 1'b1; end
                    else if (id > it + (it >>> 5)) vd_set <= vd_set - SLEW;
                    else if (id < it - (it >>> 5)) begin
                        if (vd_set > V_MAX || vd_wide > v_lim) begin flags[1] <= 1'b1; waiting <= 1'b0; st <= DONE; end
                        else vd_set <= vd_set + SLEW;
                    end
                    else begin vb <= vd_set; restart_settle; waiting <= 1'b0; st <= SET2; end
                   end
            SET2: if (tick) begin                         // settle at vb; then down, slowly, to three quarters of it. The rotor does not move: the direction is the same
                    if (!waiting) begin if (settled) waiting <= 1'b1; end
                    else if (id <= it - (it >>> 2) || vd_set <= SLEW) begin va <= vd_set; restart_settle; st <= DIVS; waiting <= 1'b0; end
                    else vd_set <= vd_set - SLEW;
                  end
            DIVS: if (!waiting) begin                     // the rise per repeat (above). None for a test current too small to divide by
                    if (vb <= va || it < 16'sd64) st <= STEP;
                    else begin num_in <= {23'd0, vb - va, 9'd0}; den <= {18'd0, it[15:2]}; div_go <= 1'b1; waiting <= 1'b1; end
                  end else if (!div_go && !div_busy) begin
                    sh_q <= (quo > 48'd4095) ? 24'd4095 : quo[23:0]; waiting <= 1'b0; restart_settle; st <= STEP;   // at most 16 units a repeat
                  end
            STEP: if (tick) begin
                    if (!waiting) begin                   // settled at va: note the current, step up to vb, and add up
                        if (settled) begin i1 <= avg; vd_set <= vb + sh; sum <= 0; n <= 0; late <= 1'b0; restart_settle; waiting <= 1'b1; end
                    end else if (late && n >= n_stop) begin i2 <= avg; st <= ACCW1; waiting <= 1'b0; end
                    else begin
                        // Once it looks settled, go on for as long again. The area is small against n x i2, so
                        // a final current read 1 % early made the inductance of a slow motor (L / R of 51 periods)
                        // 10 % low (simulation, 2026-12-09).
                        sum <= sum + id; n <= n + 1'b1;
                        if (!late && settled) begin late <= 1'b1; n_stop <= {n[14:0], 1'b0}; end
                    end
                  end
            ACCW1: st <= ACCW2;                           // n x i2 is on its way through the multiplier
            ACCW2: st <= ACC;
            ACC: begin                                    // add this repeat to the others; then down again, a little higher
                    area_acc <= area_acc + area; di_acc <= di_acc + di; rep <= rep + 1'b1;
                    if (rep == 3'd7) begin vd_set <= vb; st <= DIV1; end
                    else begin sh_acc <= sh_next; vd_set <= va + $signed(sh_next[23:8]); restart_settle; st <= STEP; end
                 end
            DIV1: if (!waiting) begin                     // resistance, Q12: (vb - va) x 4096 / (the eight rises in current / 8)
                    if (di_acc <= 0 || vb <= va) begin flags[1] <= 1'b1; st <= DONE; end
                    else begin num_in <= {17'd0, vb - va, 15'd0}; den <= {12'd0, di_acc}; div_go <= 1'b1; waiting <= 1'b1; end
                  end else if (!div_go && !div_busy) begin
                    r_dv <= vb - va; r_di <= di_acc[18:3]; ki_w <= quo[25:0]; waiting <= 1'b0; gstep <= 0; st <= DIV2;       // ki_w holds R for a moment
                  end
            DIV2: if (!waiting) begin                     // L / R in sixteenths of a period: the eight areas x 16 / the eight rises
                    num_in <= area_acc[43] ? 48'd0 : {area_acc, 4'd0}; den <= {12'd0, di_acc}; div_go <= 1'b1; waiting <= 1'b1;
                  end else if (!div_go && !div_busy) begin
                    // less one period: each reading the sum took had been made one period earlier than it was added
                    r_tau <= (quo > 48'd65535) ? 16'hffff : (quo < 48'd32) ? 16'd16 : quo[15:0] - 16'd16; waiting <= 1'b0; st <= GAIN;
                  end
            // ki, Q15 = R x 0.3142 x 32768 = R(Q12) x 643 / 256.     kp, Q12 = R x tau x 0.3142 x 4096 = R(Q12) x tau(Q4) x 161 / 8192
            // The multiplier answers two clocks after it is asked (mul_dsp.v). Asked at step 0: R x tau. At step 1:
            // R x 643, while ki_w still holds R. From step 3, when kpt is in: (R x tau / 32) x 161.
            GAIN: begin
                    gstep <= gstep + 1'b1;
                    case (gstep)
                        3'd2: kpt <= mu;                                             // asked at step 0
                        3'd3: ki_w <= mu >>> 8;                                      // asked at step 1
                        3'd5: begin kp_w <= mu >>> 8; slower <= 0; st <= FIT; end    // asked at step 3
                        default: ;
                    endcase
                  end
            FIT: if (kp_w > 48'd32767 || ki_w > 48'd32767) begin kp_w <= kp_w >> 1; ki_w <= ki_w >> 1; slower <= slower + 1'b1; end
                 else begin
                    kp <= (kp_w == 0) ? 16'sd1 : kp_w[15:0]; ki <= (ki_w == 0) ? 16'sd1 : ki_w[15:0]; flags[7:5] <= slower;
                    // From here the real current loop holds the test current, with the gains just found, still along a
                    // direction set here. Plain voltage could not do the next step: once the rotor turns it makes a voltage
                    // of its own, larger than the one applied, and it fell out of step (simulation, 2026-12-09).
                    load <= 1'b1; open <= 1'b0; vd_set <= 0; id_ref <= it; wait_n <= 0; st <= ROT0;
                 end
            ROT0: if (tick) begin                         // let it settle
                    if (wait_n == 16'd400) begin p0 <= position; wait_n <= 0; st <= ROT; end
                  end
            // The turning starts gently and ends gently: the step grows by one every 16 ticks up to 128 (0.1 s), holds
            // for 1008 ticks, and shrinks the same way. That adds up to exactly TURNS = 6 turns. Under the current loop
            // nothing slows a swinging rotor, so it must not be set swinging: with a start and stop five times as
            // sudden, a heavy rotor fell out of step (simulation, 2026-12-09).
            ROT: if (tick) begin
                    angle_f <= angle_f + {8'd0, step};
                    if (wait_n == 16'd5103) begin
                        // Whole turns done. To read the offset the rotor must be still, and under the current loop nothing
                        // slows it. Plain voltage does: a swinging rotor then drives current round the windings, which brakes it.
                        open <= 1'b1; vd_set <= vb; id_ref <= 0; restart_settle; wait_n <= 0; st <= ROT1;
                    end
                 end
            // The 15-pair hub was still creeping at 0.2 rad/s when
            // consecutive short windows first agreed. Wait at least
            // 2048 PWM periods, retaining the original settling and
            // timeout checks. At 20 kHz this gives 102.4 ms to align.
            ROT1: if (tick && settled && |wait_n[13:11]) begin r_moved <= moved; offset <= count; dir <= moved[31]; waiting <= 1'b0; st <= DIV3; end
            DIV3: if (!waiting) begin                     // pairs = TURNS x 8192 / counts moved, to the nearest whole number
                    if (moved_abs < TURNS * 8192 / 60) begin flags[2] <= 1'b1; st <= DONE; end
                    else begin num_in <= TURNS * 8192 + (moved_abs >> 1); den <= moved_abs; div_go <= 1'b1; waiting <= 1'b1; end
                  end else if (!div_go && !div_busy) begin
                    pairs <= (quo > 48'd63) ? 6'd63 : quo[5:0]; waiting <= 1'b0; st <= LOAD;
                  end
            LOAD: begin                                   // hand over to the real loop, and spin
                    load_m <= 1'b1; open <= 1'b0; steer <= 1'b0; vd_set <= 0; id_ref <= 0; iq_ref <= it; vq_f <= vb; got_a <= 1'b0; wait_n <= 0; st <= SPIN;
                  end
            SPIN: if (tick) begin
                    // The voltage is smoothed over 64 ticks, because the speed figure is the travel over 128: on a
                    // motor that is speeding up both then lag by the same 64 ticks. With 16 here the voltage ran
                    // ahead of the speed, and a light servo motor's constant came out 11 % high (simulation, 2026-12-09).
                    vq_f <= vq_f + ((vq - vq_f) >>> 6);
                    // the first point: not before 400 ticks, so both smoothings have forgotten the start of the spin
                    if (slot == 7'd0 && !got_a && wait_n >= 16'd400 && vq_f >= vb + 16'sd1638) begin got_a <= 1'b1; vqa <= vq_f; sa <= travel; end
                    if (slot == 7'd0 && got_a && vq_f >= vqa + 16'sd3277) begin r_dvq <= vq_f - vqa; r_ds <= travel - sa; waiting <= 1'b0; iq_ref <= 0; st <= DIV4; end
                    else if (wait_n == 16'd12000) begin flags[3] <= 1'b1; st <= DONE; end
                  end
            // kff = voltage difference x 256 / (difference in angle per tick) = dvq x 4096 / (counts per 128 ticks x pairs)
            DIV4: if (!waiting) begin
                    if (r_ds == 0) begin flags[3] <= 1'b1; st <= DONE; end
                    else begin num_in <= {20'd0, r_dvq, 12'd0}; den <= ds_size * pairs; div_go <= 1'b1; waiting <= 1'b1; end
                  end else if (!div_go && !div_busy) begin
                    kff <= (quo > 48'd32767) ? 16'sd32767 : quo[15:0]; load_f <= 1'b1; waiting <= 1'b0; st <= DONE;
                  end
            DONE: begin active <= 1'b0; open <= 1'b0; steer <= 1'b0; vd_set <= 0; id_ref <= 0; iq_ref <= 0; flags[0] <= 1'b1; st <= IDLE; end
            default: st <= IDLE;
        endcase
        // after the case, so only these three are overridden: it never settled, give up (DONE gives the bridge back)
        if (!rst && enabled && timed_out) begin flags[8] <= 1'b1; waiting <= 1'b0; st <= DONE; end
    end
endmodule
