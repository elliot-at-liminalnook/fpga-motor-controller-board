`default_nettype none
// One motor channel's logic on the two-channel board: the trial's blocks (../../trial/rtl: PWM, current loop,
// encoder, safety) with this board's converter link, hardware trip and motion loop. Commands come in as plain
// wires; dual_top.v gives each channel its own CAN registers.
//
// THE HARDWARE TRIP (board/dual/circuit.py). "trip" is the board's latch: high once any current has passed 80 A or
// the bus 60 V. The board has then already taken the six commands low by itself. Here it only stops the loop:
// the sums are held at zero, the run request is dropped, and "tripped" stays set until a clear-faults command,
// with state OFF. The legacy core strobe is unconnected in dual_top. The physical trip-reset line comes
// exclusively from trip_proof after the independent monitor, stationary and reference checks.
//
// THE THREE CURRENTS NOT ADDING UP TO ZERO is a check on the sensors, and it has to be patient. Phase C is read
// one frame (2.0 us: 71 clocks) after A and B. When the loop asks for a large change the duty goes to its limit, the quiet
// part of the PWM period is shorter than that, and C is read while the bridge is switching: the three then
// differ by more than SENSE_LIMIT for a few periods though nothing is wrong. So the check counts SENSE_N periods
// in a row before it tells the safety block. The loop itself uses only A and B, read together. Found in the
// closed-loop simulation, 2026-12-09: a position move stopped itself the moment it began to brake.
//
// Sample 58 clocks after the actual low interval centre for common
// propagation (0.2 us), amplifier (0.4 us) and fast filter (1 us).
// The command centre shifts by (104+3+29)/2 = 68 more clocks for
// blanking and asymmetric gate response. Verify both edges on hardware.
// The slow 16 us filter needs a separate motor and timing qualification.

// THE GATE DRIVER TAKES UP TO 1 ms TO WAKE after its ENABLE pin goes high (DRV8353, SLVSDY6A p12, tWAKE), and until
// then it ignores the six commands. So after asking for enable the PWM and the loop's sums are held for WAKE
// periods (1.2 ms). Without this the sums ran up against a bridge that was not answering, and the first real
// pulses were full voltage: found in the closed-loop simulation, 2026-12-09.
//
// THE FAULTS THIS BLOCK LATCHES ITSELF (2026-12-10, the audit of that day, board/reviews/audit-2026-12-10.md). Each
// takes the safety block to OFF at the next period with no ramp ("halt"), holds the run request low, shows in a
// status bit, and is cleared only by a clear-faults command in OFF; then a fresh start runs the wake hold and the
// zero measurement again.
//   bit 11  the gate driver's nFAULT went low while the bridge was awake (finding 8). The driver has switched the
//           MOSFETs off itself, so a ramp would act on nothing. OFF drops ENABLE; after tSLEEP (1 ms, DRV8353
//           SLVSDY6A p12) the driver's own latched faults clear with it. nFAULT is NOT watched during the 1.2 ms
//           wake hold: a precaution, since the datasheet does not say whether nFAULT stays high during tWAKE
//           (UNVERIFIED; the PWM is held then anyway). Before the start, nFAULT low still refuses the start.
//   bit 12  a stop above base speed held its brake (RAMP with "fast") for N_LONG periods, 2 s (finding 3). RAMP
//           must always end: a motor driven from outside, or currents that cannot follow while the sensor turns,
//           would hold it for ever. The cost when it fires above base speed: the bridge goes off with the motor's
//           voltage above the bus, and current flows back through the MOSFETs' diodes (lesson 15, part 5).
//   bit 13  the current asked for was 20.6 A or more with the sensor not moving a count, for N_LONG periods
//           (findings 27 and 3). A dead or unplugged encoder freezes the angle: the loop then holds DC in the
//           windings, and in speed or position mode asks for the whole limit. It cannot be told from a jammed rotor
//           or a hard hold in position mode, and it does not need to be: each is the windings heating with nothing
//           turning. Below 20.6 A nothing is flagged: 1.5 x 20.6^2 x 0.039 ohm = 25 W in lesson 15's motor, without
//           end. At 60 A (i_max after reset) the 2 s put 1.5 x 60^2 x 0.039 x 2 = 421 J into the windings: 11 K in
//           100 g of copper (0.385 J/g/K) with no cooling. Both numbers are PLACEHOLDERS for the owner: a motor is
//           not chosen. Also flags invalid A/B transitions, missing or inconsistent index pulses.
//           Small losses and chatter on one edge can still go unnoticed.
//   bit 14  (not a fault) the encoder's Z pulse has been seen since reset or the last clear-faults (finding 6). Z no
//           longer zeroes the count: the count is relative to power-up for the whole power cycle, which is what
//           identify.v's offset is measured against. Zeroing it in mid-run made the angle jump by up to half a turn.
//   bit 15  the common stop path has not passed its startup test or needs a fresh clear.
// A clear-faults also clears bit 14.
module channel_core #(
    parameter HALF = 900, parameter DEAD = 104, parameter PWM_START = 0,
    parameter TIMEOUT = 200, parameter RAMP_STEP = 60, parameter RAMP_MAX = 2000,
    parameter signed [15:0] SENSE_LIMIT = 16'sd993,      // 5 A                              PLACEHOLDER
    parameter signed [15:0] I_SLEW = 16'sd1589,           // Q15 per period: 8 A
    parameter signed [7:0] C_LATE = 8'sd10,               // 1.97 us (71 clocks: the link's GAP 22 + 12 x DIV 4 + 1) of the 50 us period, in 256ths
    parameter ZERO_SKIP = 8,                              // periods driven alike before the zero readings are taken
    parameter SAMPLE_LAG = 126,                            // clocks: 3.5 us, including the power-stage edge shift
    parameter SENSE_N = 16,                               // PWM periods in a row: 0.8 ms         PLACEHOLDER
    parameter EVERY = 20,
    parameter WAKE = 24,                                  // PWM periods: 1.2 ms
    parameter signed [15:0] I_BRAKE = 16'sd1986,          // 10 A: the braking current when a stop is asked for above base speed
    parameter [15:0] N_LONG = 16'd40000                   // PWM periods: 2 s                                         PLACEHOLDER
    // Two more numbers are set by which bits are looked at, because a comparison with a number cost the FPGA a carry
    // chain per channel (2026-12-10): "turning" is an angle step of 256 or more a period (bits 15:8 of turn not all
    // alike), and "a large current" for status bit 13 is 4,096 or more (20.6 A; bits 15:12 of iq_ref not all alike).
) (
    input  wire clk, rst,
    output wire [2:0] inh, inl,
    output wire       fpga_en,
    input  wire       nfault,
    output wire adc_sclk, adc_cs_n, adc_mosi, cs_drv_n,
    input  wire adc_miso_a, adc_miso_b,
    input  wire enc_a, enc_b, enc_z,
    input  wire trip, stop_fault,
    // The isolated core's legacy clear strobe stays inside the FPGA.
    // Only dual_top.trip_proof drives the physical latch.
    output wire trip_reset,
    input wire stimulate,
    output wire [11:0] diag_a, diag_b,
    output wire [1:0] diag_pair,
    output wire diag_valid, stimulating, proof_tick, trip_sync, heavy,
    input  wire run_req, clear_fault, heartbeat,
    input  wire signed [15:0] iq_cmd, id_cmd, kp, ki, target, g1, g2,
    input  wire signed [15:0] batt_max, regen_max,  // battery current limits, Q15 of 165 A; 0 = none
    input  wire        [11:0] max_step,
    input wire pack_limited,
    output wire signed [15:0] measured_bus,
    output wire        [15:0] speed_guard_word,
    input  wire signed [15:0] i_max,                // the most current in the windings (register 32)
    input  wire signed [15:0] i_test,               // identification's test current as the host wrote it (register 21)
    output wire signed [15:0] ident_i_test,         // ... and as identify.v is given it: within 0 .. i_max
    input  wire        [15:0] aux,
    // the motor's own figures, and finding them out (identify.v)
    input  wire        [5:0]  pairs,          // pole pairs
    input  wire        [12:0] offset,         // the sensor's count when the rotor is lined up with phase A
    input  wire               dir,            // 1: the sensor counts down when the windings turn the rotor forwards
    input  wire signed [15:0] kff,            // the motor's back-EMF constant, as foc_core2's feed-forward wants it (identify.v)
    // finding the motor out: ONE identify.v on the board, shared by the two channels (dual_top.v)
    output wire               ident_tick, ident_enabled,
    output wire signed [15:0] ident_vq,
    output wire        [12:0] ident_count,
    input  wire               ident_active, ident_open, ident_force,
    input  wire        [15:0] ident_angle,
    input  wire               ident_mul_ok,   // the shared identify.v's multiplier passed its self-check (mul_dsp.v)
    input  wire signed [15:0] ident_vd, ident_id, ident_iq,
    output wire        [15:0] status,
    output wire signed [15:0] id, iq,
    output reg         [15:0] angle,
    output wire signed [15:0] speed,
    output wire signed [31:0] position,
    output wire        [11:0] vbus,
    output wire        foc_done
);
    localparam W = 11;
    wire sample, valley, adc_done, adc_fresh, adc_ready, run, fault_over, fault_link, fault_sense;
    wire [1:0] state;
    reg  nf1, nf2, t1, t2, tripped, booted, awake;          // below; declared here because they are used before
    reg  fault_drv, fault_brake, fault_still;
    wire z_seen, encoder_bad;
    wire halt, going;
    wire [11:0] d0, d1, d2;
    wire [W-1:0] cmp_a, cmp_b, cmp_c;
    wire [12:0] count;
    wire signed [15:0] id_ref, iq_ref, vd, vq, iq_want;
    // Budget by the sum of absolute requested components, which bounds
    // vector magnitude from above. Also cover open-voltage identification.
    wire [15:0] id_heat = id_ref[15] ? -id_ref : id_ref;
    wire [15:0] iq_heat = iq_ref[15] ? -iq_ref : iq_ref;
    assign heavy = ident_active || ({1'b0,id_heat} + {1'b0,iq_heat} > 17'd5958);

    // Converter code 0..4095 -> Q15. WHERE ZERO CURRENT READS IS MEASURED, not taken as 2048, and it is measured
    // WITH THE BRIDGE SWITCHING: each time the bridge starts, the three legs are first driven alike (half the bus
    // each, so no current flows) for ZERO_SKIP + 32 periods, and the last 32 readings of each phase are averaged.
    // That is zero until the next start. In the simulation of 2026-12-09 zero read 2 to 3 codes away from where it
    // reads with the bridge off (0.2 A, which was 7 % of a small motor's test current), so measuring it with the
    // bridge off, tried first, did not help. Legs driven alike are a short across a motor that is turning, so if the
    // sensor moves by one count the measurement is given up at once and the zeros from the last start are kept.
    reg [16:0] zsum_a, zsum_b, zsum_c;
    reg [15:0] zero_a, zero_b, zero_c;                       // code x 16
    reg [5:0]  zn;
    reg        zeroed;
    reg [12:0] zcount;
    function signed [15:0] centred(input [11:0] code, input [15:0] zero);
        reg signed [17:0] x;
        begin
            x = $signed({2'b0, code, 4'b0}) - $signed({2'b0, zero});
            centred = (x > 18'sd32767) ? 16'sd32767 : (x < -18'sd32768) ? -16'sd32768 : x[15:0];
        end
    endfunction
    wire signed [15:0] ia = centred(d0, zero_a), ib = centred(d1, zero_b), ic_read = centred(d2, zero_c);
    wire signed [16:0] nsum = -(ia + ib);
    // PHASE C, READ C_LATE / 256 OF A PERIOD AFTER A AND B, IS PUT BACK TO THEIR MOMENT before the three are added:
    // what it changed by since the period before, times that fraction, is taken off. At 12,000 rpm with 7 pole
    // pairs the current turns through 26 degrees a period; braking hard from top speed stopped itself with a sensor
    // fault (simulation, 2026-12-09). C_LATE was 27 (5.3 us) until 2026-12-10, but the link reads C 71 clocks
    // (1.97 us) after A and B: 10 / 256 (sim/10_current_sensing/dual.py). The 27 used 4.3 of the 5 A at 60 A.
    reg  signed [15:0] c_last, c_then;
    reg  [2:0] done_d;
    wire signed [16:0] c_step = c_last - c_then;
    wire signed [24:0] c_back = c_step * C_LATE;
    wire signed [17:0] left_over = ia + ib + c_last - (c_back >>> 8);
    always @(posedge clk) begin
        done_d <= {done_d[1:0], adc_done};
        if (rst) begin c_last <= 0; c_then <= 0; end
        else if (adc_done) begin c_last <= ic_read; c_then <= c_last; end
    end
    reg  signed [15:0] ic;
    reg  sense_bad, sum_off, sample_late;
    reg  [7:0] lag;
    reg  [7:0] off_run;
    always @(posedge clk) begin
        ic <= (nsum > 17'sd32767) ? 16'sd32767 : (nsum < -17'sd32768) ? -16'sd32768 : nsum[15:0];
        sum_off <= (left_over > SENSE_LIMIT) || (left_over < -SENSE_LIMIT);
        sample_late <= (lag == SAMPLE_LAG);
        if (rst) lag <= 0; else if (sample) lag <= 8'd1; else if (lag != 0) lag <= (lag == SAMPLE_LAG) ? 8'd0 : lag + 1'b1;
        if (rst) off_run <= 0;
        else if (done_d[2]) off_run <= !sum_off ? 8'd0 : (off_run == SENSE_N) ? off_run : off_run + 1'b1;
        sense_bad <= (off_run == SENSE_N);
    end
    // electrical angle = (count - offset) x pole pairs x 65536 / 8192, the other way round if the sensor counts
    // backwards. 8192 counts per turn is still a PLACEHOLDER. While identify.v is finding the motor out it sets the
    // angle itself.
    wire [12:0] rel = count - offset;
    // Use the channel multiplier between the other products. Keep the
    // last valid angle during the short burst of power calculations.
    // The ADC tick and late sample see a three-clock encoder pipeline.
    reg [1:0] angle_valid;
    // How far the angle moves in one PWM period: for the angle a period ahead, and for the back-EMF feed-forward.
    reg  [15:0] angle_then;
    reg  signed [15:0] turn, ff;
    // ONE MULTIPLIER FOR THE FIVE PRODUCTS BELOW, one after another in the clocks after each reading. Written as
    // four "*" they took about a thousand of the FPGA's logic cells per channel, and the design did not fit
    // (2026-12-09). Each is wanted once a PWM period; the loop uses the first, ff, 20 clocks later.
    // SINCE 2026-12-10 IT IS ONE OF THE FPGA'S OWN MULTIPLIER BLOCKS (mul_dsp.v), and its answer comes two clocks
    // after the question. Each pair of numbers goes in at the same clock after a reading as it did before (clocks 1
    // to 4), so the same values are multiplied; each product is kept two clocks later than it was. The fifth is
    // made from the second and third, so it now goes in at clock 6 and is kept at clock 8. Nothing reads any of them
    // before clock 20, so nothing downstream changes.
    reg  [3:0] mstep;
    reg  signed [16:0] m_a, m_b;
    wire signed [44:0] m_pw;
    wire        mul_checked, mul_bad, foc_checked, foc_bad;
    mul_dsp mul (.clk(clk), .rst(rst), .a({{10{m_a[16]}}, m_a}), .b({m_b[16], m_b}), .p(m_pw), .checked(mul_checked), .bad(mul_bad));
    wire signed [33:0] m_p = m_pw[33:0];
    // EVERY MULTIPLIER BLOCK THIS CHANNEL USES HAS PASSED ITS SELF-CHECK: its own, the current loop's, and the one in
    // identify.v, which both channels share. If not, the bridge is never allowed to run, and status bit 10 says so.
    wire        mul_ok = mul_checked && !mul_bad && foc_checked && !foc_bad && ident_mul_ok;
    reg  signed [31:0] vdid, vqiq, iq_cut;
    wire signed [31:0] p_loop = vdid + vqiq;                                          // Q30, last period's
    reg  signed [15:0] i_batt;                                                       // Q15 of 165 A
    assign measured_bus = i_batt;
    wire signed [33:0] ff_w = m_p >>> 8;
    always @(*) begin
        case (mstep)
            4'd1: begin m_a = turn; m_b = kff; end
            4'd2: begin m_a = vd;   m_b = id;  end
            4'd3: begin m_a = vq;   m_b = iq;  end
            4'd6: begin m_a = p_loop >>> 15; m_b = 17'sd28378; end   // x sqrt 3 / 2, for the battery current
            4'd4: begin m_a = iq_want_raw; m_b = $signed({1'b0, cut}); end
            default: begin m_a = $signed({4'b0, rel}); m_b = $signed({11'b0, pairs}); end
        endcase
    end
    wire [15:0] electrical = {m_pw[12:0], 3'b0};
    always @(posedge clk) begin
        if (rst) begin
            angle_valid <= 0;
            angle <= 0;
        end else begin
            angle_valid <= {angle_valid[0],mul_checked && (mstep==0 || mstep==5 || mstep>=7)};
            if (ident_force) angle <= ident_angle;
            else if (angle_valid[1]) angle <= dir ? -electrical : electrical;
        end
    end
    always @(posedge clk) begin
        if (adc_done) begin turn <= angle - angle_then; angle_then <= angle; end
        if (rst) begin mstep <= 0; ff <= 0; vdid <= 0; vqiq <= 0; iq_cut <= 0; i_batt <= 0; end   // i_batt: as (0 + 0) x 28378 was
        else if (adc_done) mstep <= 4'd1;
        else case (mstep)                      // the product kept at step n went in at step n - 2
            4'd0: ;
            4'd3: begin ff <= (ff_w > 34'sd32767) ? 16'sd32767 : (ff_w < -34'sd32768) ? -16'sd32768 : ff_w[15:0]; mstep <= 4'd4; end
            4'd4: begin vdid <= m_p; mstep <= 4'd5; end
            4'd5: begin vqiq <= m_p; mstep <= 4'd6; end
            4'd6: begin iq_cut <= m_p; mstep <= 4'd7; end      // of step 4: the torque current x cut
            4'd8: begin i_batt <= m_p[30:15]; mstep <= 4'd0; end      // of step 6
            default: mstep <= mstep + 1'b1;    // 1, 2, 7: nothing to keep yet
        endcase
    end
    // THE CURRENT TARGET MOVES BY AT MOST I_SLEW A PERIOD (8 A, so 0 to 60 A takes 0.4 ms). Asked to go from +60 A
    // to -60 A in one step at top speed, the loop overshot to 81 A and tripped (simulation, 2026-12-09).
    // BATTERY CURRENT LIMITS (registers 30 and 31; 0 = none). The battery current is worked out from the loop's own
    // figures: power = 1.5 (vd id + vq iq), and with 1.0 of voltage = bus / sqrt 3 the bus voltage cancels:
    //     battery current = sqrt 3 / 2 x (vd id + vq iq), in the currents' own scale (Q15 of 165 A).
    // Not counted: switching and dead-time losses, a few per cent. A sum ("cut", 0 to 1.0) scales the torque current
    // down while the figure is over the limit for drawing (30) or for charging (31), and lets it back up after.
    // Why: a battery has a rated current, and one that is full, or a supply that cannot take current back, must not
    // be charged by braking (lesson 15 found 26 A going back into the battery).
    // x sqrt 3 / 2 (28378 / 32768) is the shared multiplier's fifth product (2026-12-09:
    // written as its own "*" it took about 350 logic cells a channel). p_loop >>> 15 fits 17 bits, and the product,
    // under 2^31, is the same 32 bits the separate multiply gave. i_batt now changes 8 clocks after a reading
    // (4 at first, then 5); it is read only at the next reading, 1,800 clocks on, so cut is the same.
    // Reserve one eighth on positive draw. At speed the sampled dq
    // estimator missed about 1.5 A at a measured 16.58 A in sim/15.
    // Preserve the unlimited sentinel and the separate return policy.
    wire signed [15:0] draw_target = batt_max > 0 ? batt_max - (batt_max >>> 3) : batt_max;
    wire signed [16:0] room   = (i_batt >= 0) ? ((batt_max == 0) ? 17'sd32767 : draw_target - i_batt)
                                              : ((regen_max == 0 && !pack_limited) ? 17'sd32767 : regen_max + i_batt);
    reg  [15:0] cut;                                                                 // Q15, 32768 = 1.0
    wire signed [17:0] cut_n  = $signed({2'b0, cut}) + (room >>> 3);
    always @(posedge clk) begin
        if (rst || !run) cut <= 16'd32768;
        else if (adc_done) cut <= (cut_n > 18'sd32768) ? 16'd32768 : (cut_n < 18'sd0) ? 16'd0 : cut_n[15:0];
    end
    // A STOP ABOVE BASE SPEED BRAKES FIRST (2026-12-10). While field weakening is at work ("fast") the motor's own
    // voltage is above what the battery can hold. If the bridge simply switched off there, current would flow back
    // through the MOSFETs' diodes, unasked (lesson 15 measured 12.5 A). So when a stop is asked for, or the link is
    // lost, the safety block stays in its ramp, field weakening goes on, and the torque asked for here is I_BRAKE
    // against the way the motor turns. The battery charging limit above still applies to it. When the speed has
    // fallen so far that field weakening has let go, the ordinary ramp to zero follows and the bridge switches off.
    // NOT COVERED, and it cannot be from here: a hardware trip or a gate-driver fault switches the bridge off at
    // once, at any speed. A motor driven from outside is braked for as long as it is driven.
    wire stopping = (state == 2'd2);
    // RAMP also owns autonomous stops. CAN freezes writes during a
    // lost-link response except STOP. A return of heartbeats cannot
    // hand control back to a stale command or extend the braking timer.
    wire at_target, keep_position, link_brake, qualified_joint;
    link_response response(.clk(clk), .rst(rst), .tick(adc_done), .policy(aux[5:4]),
        .request(run_req), .healthy(going && nf2 && !ident_active && adc_ready),
        .state(state), .lost(fault_link), .at_target(at_target), .speed(speed),
        .hold(keep_position), .braking(link_brake), .joint(qualified_joint));
    wire signed [15:0] brake = (turn > 16'sd0) ? -I_BRAKE : (turn < 16'sd0) ? I_BRAKE : 16'sd0;
    wire signed [15:0] iq_want_raw = ident_active ? ident_iq : (stopping && !keep_position) ? brake : iq_want;
    // While identify.v works on this channel its currents are clamped below (id_pick, iq_src), but identify.v holds its own test
    // current to the same i_max (audit 2026-12-10, finding 22). The battery limits (iq_cut) are NOT applied to it.
    // THE WINDINGS' WHOLE CURRENT IS HELD TO i_max, REGISTER 32 (2026-12-10; 60 A after reset). Since the audit of
    // 2026-12-10 (finding 4) that is true of every source: the d current (register 2 plus field weakening, or
    // identification's) is clipped to +-i_max first, and the torque current (the loops', or identification's) to what
    // is left. Non-positive limits permit no current. Leave 1024 codes
    // above field weakening for the brake (2.25 x 5.15 A exceeds 10 A).
    // identify.v's test current is held within 0 .. i_max here too (ident_i_test), so its open-voltage steps, which
    // raise the voltage until the current reaches it, stop at i_max. NOT COVERED: register 2 and field weakening
    // together can still leave the brake no room (register 2 is the host's own d current). A lower i_max written at
    // speed acts at once, field weakening's floor included: it is a limit.
    // Field weakening's current and the torque current are
    // at right angles, and the winding carries the square root of their squares. Without this, 60 A of torque and
    // 40 A of field weakening were 72 A, and more of either would have reached the 80 A hardware trip. The size is
    // bounded from above by max + 7/16 min. For 0 <= r = min/max <= 1,
    // (1+7r/16)^2 - (1+r^2) = r(224-207r)/256 >= 0.
    wire signed [15:0] i_cap = i_max[15] ? 16'sd0 : i_max;
    assign ident_i_test = i_test[15] ? 16'sd0 : (i_test > i_cap) ? i_cap : i_test;
    // FIELD WEAKENING (aux bits 15:8, the most current spent on it, in amps; 0 = none). When the voltage the loop asks
    // for nears what the PWM can make, current is put AGAINST the magnets (negative id): that lowers the motor's
    // own voltage by speed x L x id, so it can go faster. The voltage's size is estimated as 15/16 of the larger of
    // vd, vq plus 15/32 of the smaller (within 6 %), and a sum holds it at 95 % of the most.
    // Costs: the extra current heats the motor and the bridge and makes no torque; and if the bridge stops above the
    // speed the battery can hold by itself, the motor's voltage is above the bus and current flows back through the
    // MOSFETs' diodes, unasked. How much is NOT worked out yet (lesson 15 says so).
    // THE MAXIMUM CANNOT FALL WHILE IT IS IN USE (2026-12-10, audit finding 23). fw_amps follows aux[15:8] while the
    // bridge is off, while field weakening is not at work (id_fw = 0), or when the new value is larger; otherwise the
    // old value is kept, and a reduction waits until the motor is below base speed. Before, a host write with a zero
    // high byte (any mode or filter change) took field weakening away in one period, at any speed, and a stop then
    // switched off above base speed. Clearing it is no way to stop field weakening at speed: slowing down is.
    wire [15:0] avd = vd[15] ? -vd : vd, avq = vq[15] ? -vq : vq;
    wire [15:0] vbig = (avd > avq) ? avd : avq, vsmall = (avd > avq) ? avq : avd;
    // The size is the larger plus 3/8 of the smaller: from 3 % under to 7 % over, and never under when one of the two
    // is zero. (15/16 of the larger, tried first, read a saturated q voltage alone as 94 %, under the 95 % target, so
    // at light load field weakening never began: found by review, 2026-12-09.)
    wire [16:0] vmag = vbig + (vsmall >> 2) + (vsmall >> 3);
    // amps -> Q15 of 165 A is x 198.6; x 198 (128 + 64 + 4 + 2) here, and held at 32767 (165 A). Review, 2026-12-09:
    // the first version multiplied by 166 and wrapped negative above 197 A, which would have STRENGTHENED the field.
    reg  [7:0] fw_amps;
    wire [16:0] fw_w = {1'b0, fw_amps, 8'd0} - {3'b0, fw_amps, 6'd0} + {6'b0, fw_amps, 2'b0} + {8'b0, fw_amps, 1'b0};
    // i_max - 1,024, at most 32767; 1,024 so that only the top six bits are subtracted from (I_BRAKE is 1,986)
    wire        [5:0]  fw_cap_hi = i_cap[15:10] - 6'd1;
    wire        [15:0] fw_cap = (i_cap[15:10] == 6'd0) ? 16'd0 : {fw_cap_hi, i_cap[9:0]};
    wire signed [15:0] fw_max = (fw_w > {1'b0, fw_cap}) ? $signed(fw_cap) : $signed(fw_w[15:0]);
    reg  signed [15:0] id_fw;
    wire signed [17:0] fw_n = id_fw + ($signed({1'b0, 17'd31130} - {1'b0, vmag}) >>> 5);
    always @(posedge clk) begin
        if (rst) fw_amps <= 8'd0;
        else if (!run || id_fw == 16'sd0 || aux[15:8] >= fw_amps) fw_amps <= aux[15:8];
        if (rst || !run || fw_amps == 0 || !nf2) id_fw <= 0;
        else if (adc_done) id_fw <= (fw_n > 18'sd0) ? 16'sd0 : (fw_n < -fw_max) ? -fw_max : fw_n[15:0];
    end
    // "FAST" MEANS THE ROTOR IS TURNING, NOT ONLY THAT THE VOLTAGE IS SATURATED (2026-12-10, audit finding 3). With no
    // motor connected, or currents that cannot follow, the voltage saturates with the rotor still, id_fw went to its
    // floor, and "fast" held the stop's RAMP for ever with the bridge switching. Now it also needs the angle to move
    // by 256 or more a period (78 Hz electrical: 670 rpm with 7 pole pairs, 5 % of lesson 15's motor's 13,400 rpm
    // base speed with no current; a still rotor reads 0, and one count of jitter 56), and the bridge able to act
    // and the readings valid. The time bound on the brake is N_LONG (status bit 12, above).
    wire turning = (turn[15:8] != {8{turn[15]}});
    wire fast = (id_fw != 16'sd0) && turning && nf2 && !t2 && !tripped && adc_ready && mul_ok && !halt;
    // (all signed: a {...} here made the whole choice unsigned and a negative d current came out positive)
    wire signed [16:0] id_pick = ident_active ? ident_id : id_cmd + id_fw;
    wire        [16:0] aid_raw = id_pick[16] ? -id_pick : id_pick;               // up to 65,536: fits 17 bits
    wire               id_over = aid_raw > {1'b0, i_cap};
    wire signed [15:0] id_total = id_over ? (id_pick[16] ? -i_cap : i_cap) : id_pick[15:0];
    wire signed [17:0] aid = id_over ? {2'b0, i_cap} : {1'b0, aid_raw};
    wire signed [17:0] room_i = i_cap - aid;
    // Subtract ceil(7*aid/16) if torque is larger. With field larger,
    // floor(2.25*room) is conservative relative to (16/7)*room.
    wire [18:0] seven = ({1'b0,aid} << 3) - {1'b0,aid} + 19'd15;
    wire signed [17:0] lim1 = i_cap - $signed({3'b0,seven[18:4]});
    wire signed [19:0] lim2 = (room_i <<< 1) + (room_i >>> 2);
    wire signed [15:0] iq_lim = (room_i <= 0) ? 16'sd0 : (lim1 >= aid) ? lim1[15:0] : lim2[15:0];
    wire signed [15:0] iq_cut16 = iq_cut[30:15];
    wire signed [15:0] iq_src = ident_active ? ident_iq : iq_cut16;
    wire signed [15:0] iq_asked = (iq_src > iq_lim) ? iq_lim : (iq_src < -iq_lim) ? -iq_lim : iq_src;
    reg  signed [15:0] iq_paced;
    // Downward limit changes take precedence over the acceleration ramp.
    // Reserve 1/16 of peak torque when field weakening is selected.
    // Entering the voltage limit can overshoot before id_fw responds.
    // The combined vector limit and the d-axis brake reserve still apply.
    wire signed [15:0] fw_torque = i_cap - (i_cap >>> 4);
    wire signed [15:0] paced_limit = fw_amps != 0 && !ident_active && fw_torque < iq_lim ? fw_torque : iq_lim;
    wire signed [15:0] iq_bounded = iq_paced > paced_limit ? paced_limit :
                                   iq_paced < -paced_limit ? -paced_limit : iq_paced;
    wire signed [15:0] iq_safe;
    speed_guard overspeed (.clk(clk),.rst(rst),.clear(clear_fault && !run),
        .speed(speed),.step(turn),.sample(mstep==3),.emf(ff_w),.kff(kff),
        .maximum(max_step),.before_limit(iq_bounded),.limited(iq_safe),.word(speed_guard_word));
    wire signed [16:0] gap = iq_asked - iq_safe;
    always @(posedge clk) begin
        if (rst || !run || !awake || !zeroed) iq_paced <= 0;
        else if (adc_done) iq_paced <= (gap > I_SLEW) ? iq_safe + I_SLEW : (gap < -I_SLEW) ? iq_safe - I_SLEW : iq_asked;
    end

    reg [15:0] held;
    reg [5:0] waking;
    reg [3:0] pulse;
    // The shared stop_guard checks the physical stop input and blocks stale requests.
    // Wake with all six PWM pins low. Transfer SPI ownership only at the end of an
    // ADC burst. Register contents are lost on sleep, so repeat after every stop.
    wire line_ok = !stop_fault;
    reg drv_go;
    wire drv_ok, drv_busy, drv_bad, drv_clk, drv_data, link_clk, link_data;
    drv8353_cfg cfg (.clk(clk), .rst(rst), .go(drv_go), .miso(adc_miso_a),
        .sclk(drv_clk), .cs_n(cs_drv_n), .mosi(drv_data), .busy(drv_busy),
        .ok(drv_ok), .fail(drv_bad), .rd_data(), .rd_addr(), .rd_valid());
    assign adc_sclk = drv_clk | link_clk;
    assign adc_mosi = drv_data | link_data;
    assign halt = fault_drv || fault_brake || fault_still || encoder_bad || !line_ok || t2 || tripped;
    // A stop's brake held, or the current asked for with the sensor still: either may last N_LONG periods (above)
    wire brake_hold = stopping && (fast || link_brake);
    wire stall = going && !ident_active && !qualified_joint && turn == 16'sd0 && (iq_ref[15:12] != {4{iq_ref[15]}});
    always @(posedge clk) begin
        nf1 <= nfault; nf2 <= nf1; t1 <= trip; t2 <= t1;
        if (rst) begin
            tripped <= 1'b0; booted <= 1'b0; drv_go <= 1'b0; pulse <= 0; awake <= 1'b0; waking <= 0;
            fault_drv <= 1'b0; fault_brake <= 1'b0; fault_still <= 1'b0; held <= 0;
        end else begin
            if (run && (drv_bad || ((drv_go || awake) && !nf2))) fault_drv <= 1'b1;
            if (!run) held <= 0;
            else if (adc_done) begin
                if (!(brake_hold || stall)) held <= 0;
                else begin
                    held <= held + 1'b1;
                    if (held == N_LONG - 1) begin if (brake_hold) fault_brake <= 1'b1; else fault_still <= 1'b1; end
                end
            end
            if (clear_fault && state == 2'd0) begin fault_drv <= 1'b0; fault_brake <= 1'b0; fault_still <= 1'b0; end
            if (!run || halt) begin awake <= 1'b0; waking <= 0; drv_go <= 1'b0; end
            else if (drv_go) begin
                if (drv_ok && adc_ready && nf2) awake <= 1'b1;
            end else if (adc_done) begin
                waking <= waking + 1'b1;
                if (waking == WAKE - 1) drv_go <= 1'b1;
            end
            if (pulse != 0) pulse <= pulse - 1'b1;
            if (!booted) begin booted <= 1'b1; pulse <= 4'd8; end            // clock the board's latch once after reset
            if (t2 && run) tripped <= 1'b1;
            if (clear_fault && state == 2'd0) begin tripped <= 1'b0; pulse <= 4'd8; end
        end
    end
    assign going = run && awake && zeroed && !halt;                     // the loop may work
    always @(posedge clk) begin
        if (rst) begin zero_a <= 16'h8000; zero_b <= 16'h8000; zero_c <= 16'h8000; zeroed <= 1'b0; zn <= 0; zsum_a <= 0; zsum_b <= 0; zsum_c <= 0; zcount <= 0; end
        else if (!run || !awake) begin zeroed <= 1'b0; zn <= 0; zsum_a <= 0; zsum_b <= 0; zsum_c <= 0; zcount <= count; end
        else if (!zeroed && adc_fresh) begin
            if (count != zcount) zeroed <= 1'b1;
            else if (zn == ZERO_SKIP + 31) begin
                zero_a <= (zsum_a + {5'd0, d0}) >> 1; zero_b <= (zsum_b + {5'd0, d1}) >> 1; zero_c <= (zsum_c + {5'd0, d2}) >> 1; zeroed <= 1'b1;
            end else begin
                zn <= zn + 1'b1;
                if (zn >= ZERO_SKIP) begin zsum_a <= zsum_a + {5'd0, d0}; zsum_b <= zsum_b + {5'd0, d1}; zsum_c <= zsum_c + {5'd0, d2}; end
            end
        end
    end
    assign trip_reset = (pulse != 0);

    // Reuse a single arithmetic path for all three phases between
    // completion of the control update and the following valley.
    // Compensation only adjusts the requested width. The actual
    // interlock in pwm3 retains all 104 clocks.
    reg [W-1:0] pwm_a, pwm_b, pwm_c;
    reg [2:0] adjust;
    wire [W-1:0] raw_pwm = adjust[0] ? cmp_a : adjust[1] ? cmp_b : cmp_c;
    wire signed [15:0] measured = adjust[0] ? ia : adjust[1] ? ib : ic;
    wire signed [11:0] volts = $signed({1'b0,raw_pwm}) - HALF/2;
    wire quiet = !turning && !ident_active && (measured[15:8]=={8{measured[15]}});
    wire signed [12:0] drive = quiet ? (volts <<< 2) : (measured >>> 4);
    // Positive stationary d excitation begins at angle zero. Predict
    // its A+, B-, C- signs even before the first nonzero reading.
    wire signed [6:0] change = ident_open && ident_vd>0 ?
                             (adjust[0] ? 7'sd39 : -7'sd39) : drive>39 ? 7'sd39 : drive< -39 ? -7'sd39 : drive[6:0];
    wire signed [12:0] corrected = $signed({1'b0,raw_pwm}) + change;
    wire [W-1:0] width_cmd = corrected<0 ? 0 : corrected>HALF ? HALF : corrected[W-1:0];
    always @(posedge clk) begin
        adjust <= {adjust[1:0],foc_done};
        if (rst || !going) begin
            adjust <= 0;
            pwm_a <= HALF/2; pwm_b <= HALF/2; pwm_c <= HALF/2;
        end else begin
            if (adjust[0]) pwm_a <= width_cmd;
            if (adjust[1]) pwm_b <= width_cmd;
            if (adjust[2]) pwm_c <= width_cmd;
        end
    end

    pwm3 #(.HALF(HALF), .W(W), .DEAD(DEAD), .START(PWM_START), .MIN_CMD(24)) pwm (.clk(clk), .rst(rst), .run(run && awake && !halt), .cmp_a(pwm_a), .cmp_b(pwm_b),
        .cmp_c(pwm_c), .inh(inh), .inl(inl), .sample(sample), .valley(valley));
    assign proof_tick = sample;
    assign trip_sync = t2;
    ads7038_link #(.SCAN(1)) adc (.stimulate(stimulate), .stimulating(stimulating),
        .diag_a(diag_a), .diag_b(diag_b), .diag_valid(diag_valid), .diag_pair(diag_pair),.clk(clk), .rst(rst || drv_busy), .sample(sample_late), .filt(aux[1:0]), .sclk(link_clk), .cs_n(adc_cs_n), .mosi(link_data),
        .miso_a(adc_miso_a), .miso_b(adc_miso_b), .da(d0), .db(d1), .dc(d2), .vbus(vbus), .done(adc_fresh), .period(adc_done), .ready(adc_ready));
    encoder_guard enc (.clk(clk), .rst(rst), .clear(clear_fault && state == 2'd0),
        .a(enc_a), .b(enc_b), .z(enc_z), .count(count), .index_seen(z_seen), .fault(encoder_bad));
    // motion counts the way the windings turn (dir), except while identify.v runs: it measures dir from the raw count
    motion #(.EVERY(EVERY)) move (.clk(clk), .rst(rst), .tick(adc_done), .hold(!going), .dir(dir && !ident_active), .mode(aux[3:2]), .count(count),
        .target(target), .limit(iq_cmd), .g1(g1), .g2(g2), .iq_out(iq_want), .position(position), .speed(speed), .at_target(at_target));
    safety #(.TIMEOUT(TIMEOUT), .RAMP_STEP(RAMP_STEP), .RAMP_MAX(RAMP_MAX)) safe (.clk(clk), .rst(rst),
        .tick(adc_done), .heartbeat(heartbeat), .fast(fast || link_brake || keep_position), .halt(halt), .logic_present(1'b1),
        .run_req(run_req && (nf2 || run) && !t2 && !tripped && (adc_ready || (run && !awake)) && mul_ok && !halt),
        .clear_fault(clear_fault), .sense_bad(sense_bad), .ia(ia), .ib(ib), .ic(ic), .id_cmd(id_total), .iq_cmd(iq_safe), .id_ref(id_ref),
        .iq_ref(iq_ref), .state(state), .run(run), .fault_over(fault_over), .fault_link(fault_link), .fault_sense(fault_sense));
    reg go;
    // A filter rewrite advances elapsed time but must not run another
    // PI integration on the preceding samples. The watchdog independently
    // stops both drives if either stops producing fresh control results.
    always @(posedge clk) go <= adc_fresh;
    // THE ANGLE THE CURRENTS ARE TURNED BY IS THE ANGLE WHEN THEY WERE READ (2026-12-10), kept at that moment. The sum
    // starts when the converter's frames are in, about 11 us later, and used the angle of that later moment: at
    // 15,500 rpm with 7 pole pairs the rotor has turned 7 degrees by then, and the FPGA's figures for the two currents
    // were 1.5 to 2 A away from the true ones at 30 A (lesson 15, part 6, first run).
    reg [15:0] angle_s;
    always @(posedge clk) if (sample_late) angle_s <= angle;
    assign ident_tick = adc_done;
    assign ident_enabled = going && state == 2'd1;
    assign ident_vq = vq;
    assign ident_count = count;
    foc_core2 #(.HALF(HALF), .W(W)) foc (.open(ident_open || !zeroed), .vd_set(zeroed ? ident_vd : 16'sd0), .ff(ff), .angle_out(angle + turn), .clk(clk), .rst(rst), .start(go), .hold(!run || halt || !awake || !nf2), .ia(ia), .ib(ib), .ic(ic),
        .angle(angle_s), .id_ref(id_ref), .iq_ref(iq_ref), .kp(kp), .ki(ki), .id(id), .iq(iq), .vd(vd), .vq(vq),
        .cmp_a(cmp_a), .cmp_b(cmp_b), .cmp_c(cmp_c), .done(foc_done), .mul_checked(foc_checked), .mul_bad(foc_bad));
    // bit 10 (2026-12-10): a multiplier block did not pass its self-check (mul_dsp.v); this channel will not run
    // bits 11 to 14 (2026-12-10): the faults latched here and Z seen (the header); bit 15 is kept for the stop line
    assign status = {stop_fault, z_seen, fault_still || encoder_bad, fault_brake, fault_drv, !mul_ok, awake, adc_ready, tripped, fault_sense, nf2, fault_link, fault_over, run, state};
    assign fpga_en = run && !halt;
endmodule

// Fixed 8192 count differential interface. Z is a consistency check only.
// Keep an index anchor for the entire session between explicit idle clears.
// One missing transition cannot be distinguished from an offset of one
// count. Verify the +/-16 window against the installed sensor and cable.
module encoder_guard(
    input wire clk, rst, clear, a, b, z,
    output wire [12:0] count,
    output reg index_seen, fault
);
    // Isolate the first stage. Require three agreeing samples on each
    // channel independently, so noise on Z cannot block real A/B edges.
    reg [2:0] meta, synced, last, older, clean, prev;
    reg [3:0] fill;
    always @(posedge clk) begin
        meta <= {z,b,a};
        synced <= meta;
        last <= synced;
        older <= last;
        clean <= (clean | (synced & last & older)) & (synced | last | older);
        prev <= clean;
        if (rst) fill <= 0;
        else if (!fill[3]) fill <= fill + 1'b1;
    end

    quad_enc relative (.clk(clk), .rst(rst || !fill[3]), .a(clean[0]), .b(clean[1]), .z(1'b0), .count(count));
    wire illegal = &(prev[1:0] ^ clean[1:0]);
    // A single narrow interval may be jitter. Four filtered edges
    // with three consecutive gaps <= 6 clocks span <= 18 clocks.
    // At 30 krpm and 8192 counts/turn three ordinary gaps span 26.37.
    wire moved_ab = |(prev[1:0] ^ clean[1:0]);
    reg [2:0] recent;
    reg [1:0] fast_gaps;
    wire too_fast = moved_ab && recent != 0 && fast_gaps == 2;
    always @(posedge clk) begin
        if (rst || !fill[3] || clear) begin
            recent <= 0;
            fast_gaps <= 0;
        end else if (moved_ab) begin
            recent <= 6;
            fast_gaps <= recent == 0 ? 0 : fast_gaps + 1'b1;
        end else if (recent != 0) recent <= recent - 1'b1;
    end
    wire index_edge = clean[2] && !prev[2];
    reg [12:0] anchor;
    reg signed [14:0] travel;
    reg [1:0] prior;
    wire [1:0] delta = count[1:0] - prior;
    wire [12:0] phase_error = count - anchor;
    wire displaced = phase_error > 13'd16 && phase_error < 13'd8176;
    // Signed displacement avoids false missing pulses from repeated
    // reversals over a small range. A stuck-high Z also has to trip.
    wire missing = travel > 15'sd8208 || travel < -15'sd8208;
    wire stuck = clean[2] && (travel > 15'sd16 || travel < -15'sd16);
    always @(posedge clk) begin
        prior <= count[1:0];
        if (rst || !fill[3] || clear) begin
            fault <= 0;
            index_seen <= 0;
            travel <= 0;
            anchor <= 0;
        end else begin
            if (illegal || too_fast || missing || (stuck && !index_edge) ||
                (index_edge && index_seen && displaced)) fault <= 1;
            if (index_edge) begin
                if (!index_seen) anchor <= count;
                index_seen <= 1;
                travel <= 0;
            end else if (delta != 0 && !missing) begin
                travel <= travel + {{13{delta[1]}},delta};
            end
        end
    end
endmodule


// Only a settled position can be held. A moving target, stale history,
// broken feedback, STOP or leaving the window makes hold unavailable
// until a new RUN. Brake mode uses the ordinary fast-stop torque command
// down to 16 counts/ms (~117 rpm). The ordinary ramp finishes the stop.
module link_response (
    input wire clk, rst, tick, request, healthy, lost, at_target,
    input wire [1:0] policy, state,
    input wire signed [15:0] speed,
    output wire hold, braking, joint
);
    localparam [1:0] BRAKE=1, POSITION=2, RUN=1, RAMP=2;
    reg [8:0] settled;
    reg brake_ready;
    wire slow = speed >= -16'sd4 && speed <= 16'sd4;
    wire moving = speed <= -16'sd16 || speed >= 16'sd16;
    // Load pickup can briefly move a settled joint through the
    // acquisition speed (measured 5 counts/ms in the coupled test).
    // Retain the original position window and require requalification
    // from RUN after any excursion outside the retention window.
    wire retaining = settled==400 && state==RAMP && lost &&
                     speed >= -16'sd8 && speed <= 16'sd8;
    wire eligible = healthy && request && policy==POSITION && at_target && (slow || retaining);
    wire autonomous = state==RAMP && lost && request && healthy;
    assign joint = eligible && settled==400;
    assign hold = autonomous && joint;
    assign braking = autonomous && policy==BRAKE && moving && brake_ready;
    always @(posedge clk) begin
        if (rst || !eligible || state==0 || (state==RAMP && !lost)) settled <= 0;
        else if (tick && state==RUN && settled!=400) settled <= settled+1'b1;
        if (rst || !healthy || !request || state==0 || policy!=BRAKE || !moving)
            brake_ready <= 0;
        else if (tick && state==RUN) brake_ready <= 1;
    end
endmodule

// Independent of the requested control mode. Remove only accelerating
// torque. Do not switch off field weakening or suppress opposing current.
// maximum==0 is reserved for the standalone core arithmetic fixture.
// dual_top always supplies a nonzero ceiling. With no valid feed-forward
// calibration use the lower of the programmed and commissioning ceilings.
module speed_guard(
    input wire clk, rst, clear, sample,
    input wire signed [15:0] speed, step, kff, before_limit,
    input wire signed [33:0] emf,
    input wire [11:0] maximum,
    output wire signed [15:0] limited,
    output wire [15:0] word
);
    wire [11:0] cap = kff<=0 && maximum>409 ? 12'd409 : maximum;
    wire [15:0] magnitude = speed[15] ? -speed : speed;
    reg mechanical, electrical, reverse, hit;
    // The unsaturated product is in units of calibrated bus / 32768.
    // 35108 corresponds to ~54 V at 50.4 V calibration. The step check
    // also limits demand near 2500 electrical Hz at 20 kHz.
    wire excess = emf>=35108 || emf<=-35108 || step>=8192 || step<=-8192;
    always @(posedge clk) begin
        if (rst || clear) begin
            mechanical<=0; electrical<=0; reverse<=0; hit<=0;
        end else begin
            mechanical <= magnitude >= {4'd0,cap};
            if (sample) begin
                electrical <= excess;
                reverse <= step[15];
            end
            if (limited != before_limit) hit<=1;
        end
    end
    wire inhibit = (mechanical && speed[15]==before_limit[15]) ||
                   (electrical && reverse==before_limit[15]);
    assign limited = maximum!=0 && inhibit ? 16'sd0 : before_limit;
    assign word = {hit,electrical,mechanical,kff<=0,cap};
endmodule
