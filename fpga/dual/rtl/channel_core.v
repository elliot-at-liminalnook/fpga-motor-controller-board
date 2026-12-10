`default_nettype none
// One motor channel's logic on the two-channel board: the trial's blocks (../../trial/rtl: PWM, current loop,
// encoder, safety) with this board's converter link, hardware trip and motion loop. Commands come in as plain
// wires; dual_top.v gives each channel its own CAN registers.
//
// THE HARDWARE TRIP (board/dual/circuit.py). "trip" is the board's latch: high once any current has passed 80 A or
// the bus 60 V. The board has then already taken the six commands low by itself. Here it only stops the loop:
// the sums are held at zero, the run request is dropped, and "tripped" stays set until a clear-faults command,
// which also clocks the board's latch (trip_reset) to let the commands through again. The latch's state at
// power-up is not known, so it is clocked once after reset too.
//
// THE THREE CURRENTS NOT ADDING UP TO ZERO is a check on the sensors, and it has to be patient. Phase C is read
// one frame (5.3 us) after A and B. When the loop asks for a large change the duty goes to its limit, the quiet
// part of the PWM period is shorter than that, and C is read while the bridge is switching: the three then
// differ by more than SENSE_LIMIT for a few periods though nothing is wrong. So the check counts SENSE_N periods
// in a row before it tells the safety block. The loop itself uses only A and B, read together. Found in the
// closed-loop simulation, 2026-12-09: a position move stopped itself the moment it began to brake.
//
// THE CURRENTS ARE READ SAMPLE_LAG CLOCKS AFTER THE MIDDLE OF THE PWM PERIOD, not at it. What the converter sees is
// late: the gate driver passes each edge on 0.2 us late (DRV8353, SLVSDY6A p12), the amplifier's 400 kHz adds
// 0.4 us (INA240, SBOS662C p5) and the fast filter (1 kohm, 1 nF) 1.0 us. With a 16 uH motor the current falls
// quickly in the quiet part of the period, by back-EMF / inductance, so a reading 1.6 us early is high: 0.4 A at
// 2000 rpm, in the simulation of 2026-12-09. Reading 1.6 us later takes that out. It is right for the fast
// filter setting only; the slow setting (16 us) is for a different kind of motor.
//
// THE GATE DRIVER TAKES UP TO 1 ms TO WAKE after its ENABLE pin goes high (DRV8353, SLVSDY6A p12, tWAKE), and until
// then it ignores the six commands. So after asking for enable the PWM and the loop's sums are held for WAKE
// periods (1.2 ms). Without this the sums ran up against a bridge that was not answering, and the first real
// pulses were full voltage: found in the closed-loop simulation, 2026-12-09.
module channel_core #(
    parameter HALF = 900, parameter DEAD = 15,
    parameter TIMEOUT = 200, parameter RAMP_STEP = 60, parameter RAMP_MAX = 2000,
    parameter signed [15:0] SENSE_LIMIT = 16'sd993,      // 5 A                              PLACEHOLDER
    parameter signed [15:0] I_SLEW = 16'sd1589,           // Q15 per period: 8 A
    parameter signed [7:0] C_LATE = 8'sd27,               // 5.3 us of the 50 us period, in 256ths
    parameter ZERO_SKIP = 8,                              // periods driven alike before the zero readings are taken
    parameter SAMPLE_LAG = 58,                            // clocks: 1.6 us
    parameter SENSE_N = 16,                               // PWM periods in a row: 0.8 ms         PLACEHOLDER
    parameter EVERY = 20,
    parameter WAKE = 24,                                  // PWM periods: 1.2 ms
    parameter signed [15:0] I_BRAKE = 16'sd1986           // 10 A: the braking current when a stop is asked for above base speed
) (
    input  wire clk, rst,
    output wire [2:0] inh, inl,
    output wire       fpga_en,
    input  wire       nfault,
    output wire adc_sclk, adc_cs_n, adc_mosi,
    input  wire adc_miso_a, adc_miso_b,
    input  wire enc_a, enc_b, enc_z,
    input  wire trip,
    output wire trip_reset,
    input  wire run_req, clear_fault, heartbeat,
    input  wire signed [15:0] iq_cmd, id_cmd, kp, ki, target, g1, g2,
    input  wire signed [15:0] batt_max, regen_max,  // battery current limits, Q15 of 165 A; 0 = none
    input  wire signed [15:0] i_max,                // the most current in the windings (register 32)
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
    wire sample, valley, adc_done, adc_ready, run, fault_over, fault_link, fault_sense;
    wire [1:0] state;
    wire [11:0] d0, d1, d2;
    wire [W-1:0] cmp_a, cmp_b, cmp_c;
    wire [12:0] count;
    wire signed [15:0] id_ref, iq_ref, vd, vq, iq_want;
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
    // pairs the current turns through 26 degrees a period, and at 60 A the 5.3 us were worth 2.8 A of the 5 A
    // allowed: braking hard from top speed stopped itself with a sensor fault (simulation, 2026-12-09).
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
    reg  [18:0] turned;
    wire [15:0] electrical = {turned[12:0], 3'b0};
    always @(posedge clk) begin
        turned <= rel * pairs;
        angle <= ident_force ? ident_angle : dir ? -electrical : electrical;
    end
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
    wire signed [33:0] ff_w = m_p >>> 8;
    always @(*) begin
        case (mstep)
            4'd1: begin m_a = turn; m_b = kff; end
            4'd2: begin m_a = vd;   m_b = id;  end
            4'd3: begin m_a = vq;   m_b = iq;  end
            4'd6: begin m_a = p_loop >>> 15; m_b = 17'sd28378; end   // x sqrt 3 / 2, for the battery current
            default: begin m_a = iq_want_raw; m_b = $signed({1'b0, cut}); end
        endcase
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
    wire signed [16:0] room   = (i_batt >= 0) ? ((batt_max == 0) ? 17'sd32767 : batt_max - i_batt)
                                              : ((regen_max == 0) ? 17'sd32767 : regen_max + i_batt);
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
    wire signed [15:0] brake = (turn > 16'sd0) ? -I_BRAKE : (turn < 16'sd0) ? I_BRAKE : 16'sd0;
    wire signed [15:0] iq_want_raw = ident_active ? ident_iq : stopping ? brake : iq_want;
    // While identify.v works on this channel its currents bypass the clamp below, but identify.v holds its own test
    // current to the same i_max (audit 2026-12-10, finding 22). The battery limits (iq_cut) are NOT applied to it.
    // THE WINDINGS' WHOLE CURRENT IS HELD TO i_max, REGISTER 32 (2026-12-10; 70 A after reset). Field weakening's current and the torque current are
    // at right angles, and the winding carries the square root of their squares. Without this, 60 A of torque and
    // 40 A of field weakening were 72 A, and more of either would have reached the 80 A hardware trip. The size is
    // estimated as elsewhere here (the larger plus 3/8 of the smaller: never more than 3 % under), and turned round
    // to give the most torque current that fits beside the current along the magnets.
    wire signed [17:0] aid = id_total[15] ? -{{2{id_total[15]}}, id_total} : {2'b0, id_total};
    wire signed [17:0] room_i = i_max - aid;
    wire signed [17:0] lim1 = i_max - (aid >>> 2) - (aid >>> 3);                     // while the torque current is the larger
    wire signed [19:0] lim2 = (room_i <<< 1) + (room_i >>> 1) + (room_i >>> 3);      // x 2.625 = 1 / (3/8), while it is the smaller
    wire signed [15:0] iq_lim = (room_i <= 0) ? 16'sd0 : (lim1 >= aid) ? lim1[15:0] : lim2[15:0];
    wire signed [15:0] iq_cut16 = iq_cut[30:15];
    wire signed [15:0] iq_asked = ident_active ? ident_iq : (iq_cut16 > iq_lim) ? iq_lim : (iq_cut16 < -iq_lim) ? -iq_lim : iq_cut16;
    // FIELD WEAKENING (aux bits 15:8, the most current spent on it, in amps; 0 = none). When the voltage the loop asks
    // for nears what the PWM can make, current is put AGAINST the magnets (negative id): that lowers the motor's
    // own voltage by speed x L x id, so it can go faster. The voltage's size is estimated as 15/16 of the larger of
    // vd, vq plus 15/32 of the smaller (within 6 %), and a sum holds it at 95 % of the most.
    // Costs: the extra current heats the motor and the bridge and makes no torque; and if the bridge stops above the
    // speed the battery can hold by itself, the motor's voltage is above the bus and current flows back through the
    // MOSFETs' diodes, unasked. How much is NOT worked out yet (lesson 15 says so).
    wire [15:0] avd = vd[15] ? -vd : vd, avq = vq[15] ? -vq : vq;
    wire [15:0] vbig = (avd > avq) ? avd : avq, vsmall = (avd > avq) ? avq : avd;
    // The size is the larger plus 3/8 of the smaller: from 3 % under to 7 % over, and never under when one of the two
    // is zero. (15/16 of the larger, tried first, read a saturated q voltage alone as 94 %, under the 95 % target, so
    // at light load field weakening never began: found by review, 2026-12-09.)
    wire [16:0] vmag = vbig + (vsmall >> 2) + (vsmall >> 3);
    // amps -> Q15 of 165 A is x 198.6; x 198 (128 + 64 + 4 + 2) here, and held at 32767 (165 A). Review, 2026-12-09:
    // the first version multiplied by 166 and wrapped negative above 197 A, which would have STRENGTHENED the field.
    wire [16:0] fw_w = {1'b0, aux[15:8], 8'd0} - {3'b0, aux[15:8], 6'd0} + {6'b0, aux[15:8], 2'b0} + {8'b0, aux[15:8], 1'b0};
    wire signed [15:0] fw_max = (fw_w > 17'd32767) ? 16'sd32767 : $signed(fw_w[15:0]);
    reg  signed [15:0] id_fw;
    wire signed [17:0] fw_n = id_fw + ($signed({1'b0, 17'd31130} - {1'b0, vmag}) >>> 5);
    always @(posedge clk) begin
        if (rst || !run || aux[15:8] == 0) id_fw <= 0;
        else if (adc_done) id_fw <= (fw_n > 18'sd0) ? 16'sd0 : (fw_n < -fw_max) ? -fw_max : fw_n[15:0];
    end
    wire fast = (id_fw != 16'sd0);
    wire signed [16:0] id_sum = id_cmd + id_fw;
    wire signed [15:0] id_total = (id_sum < -17'sd32768) ? -16'sd32768 : (id_sum > 17'sd32767) ? 16'sd32767 : id_sum[15:0];
    reg  signed [15:0] iq_paced;
    wire signed [16:0] gap = iq_asked - iq_paced;
    always @(posedge clk) begin
        if (rst || !run || !awake || !zeroed) iq_paced <= 0;
        else if (adc_done) iq_paced <= (gap > I_SLEW) ? iq_paced + I_SLEW : (gap < -I_SLEW) ? iq_paced - I_SLEW : iq_asked;
    end
    reg nf1, nf2, t1, t2, tripped, booted, awake;
    reg [5:0] waking;
    reg [3:0] pulse;
    always @(posedge clk) begin
        nf1 <= nfault; nf2 <= nf1; t1 <= trip; t2 <= t1;
        if (rst) begin tripped <= 1'b0; booted <= 1'b0; pulse <= 0; awake <= 1'b0; waking <= 0; end
        else begin
            if (!run) begin awake <= 1'b0; waking <= 0; end
            else if (adc_done && !awake) begin waking <= waking + 1'b1; if (waking == WAKE - 1) awake <= 1'b1; end
            if (pulse != 0) pulse <= pulse - 1'b1;
            if (!booted) begin booted <= 1'b1; pulse <= 4'd8; end            // clock the board's latch once after reset
            if (t2 && run) tripped <= 1'b1;
            if (clear_fault && state == 2'd0) begin tripped <= 1'b0; pulse <= 4'd8; end
        end
    end
    wire going = run && awake && zeroed;                     // the loop may work
    always @(posedge clk) begin
        if (rst) begin zero_a <= 16'h8000; zero_b <= 16'h8000; zero_c <= 16'h8000; zeroed <= 1'b0; zn <= 0; zsum_a <= 0; zsum_b <= 0; zsum_c <= 0; zcount <= 0; end
        else if (!run || !awake) begin zeroed <= 1'b0; zn <= 0; zsum_a <= 0; zsum_b <= 0; zsum_c <= 0; zcount <= count; end
        else if (!zeroed && adc_done) begin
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

    pwm3 #(.HALF(HALF), .W(W), .DEAD(DEAD)) pwm (.clk(clk), .rst(rst), .run(run && awake), .cmp_a(cmp_a), .cmp_b(cmp_b),
        .cmp_c(cmp_c), .inh(inh), .inl(inl), .sample(sample), .valley(valley));
    ads7038_link adc (.clk(clk), .rst(rst), .sample(sample_late), .filt(aux[1:0]), .sclk(adc_sclk), .cs_n(adc_cs_n), .mosi(adc_mosi),
        .miso_a(adc_miso_a), .miso_b(adc_miso_b), .da(d0), .db(d1), .dc(d2), .vbus(vbus), .done(adc_done), .ready(adc_ready));
    quad_enc enc (.clk(clk), .rst(rst), .a(enc_a), .b(enc_b), .z(enc_z), .count(count));
    motion #(.EVERY(EVERY)) move (.clk(clk), .rst(rst), .tick(adc_done), .hold(!going), .mode(aux[3:2]), .count(count),
        .target(target), .limit(iq_cmd), .g1(g1), .g2(g2), .iq_out(iq_want), .position(position), .speed(speed));
    safety #(.TIMEOUT(TIMEOUT), .RAMP_STEP(RAMP_STEP), .RAMP_MAX(RAMP_MAX)) safe (.clk(clk), .rst(rst),
        .tick(adc_done), .heartbeat(heartbeat), .fast(fast), .logic_present(1'b1), .run_req(run_req && nf2 && !t2 && !tripped && adc_ready && mul_ok),
        .clear_fault(clear_fault), .sense_bad(sense_bad), .ia(ia), .ib(ib), .ic(ic), .id_cmd(ident_active ? ident_id : id_total), .iq_cmd(iq_paced), .id_ref(id_ref),
        .iq_ref(iq_ref), .state(state), .run(run), .fault_over(fault_over), .fault_link(fault_link), .fault_sense(fault_sense));
    reg go;
    always @(posedge clk) go <= adc_done;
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
    foc_core2 #(.HALF(HALF), .W(W)) foc (.open(ident_open || !zeroed), .vd_set(zeroed ? ident_vd : 16'sd0), .ff(ff), .angle_out(angle + turn), .clk(clk), .rst(rst), .start(go), .hold(!run || t2 || !awake), .ia(ia), .ib(ib), .ic(ic),
        .angle(angle_s), .id_ref(id_ref), .iq_ref(iq_ref), .kp(kp), .ki(ki), .id(id), .iq(iq), .vd(vd), .vq(vq),
        .cmp_a(cmp_a), .cmp_b(cmp_b), .cmp_c(cmp_c), .done(foc_done), .mul_checked(foc_checked), .mul_bad(foc_bad));
    // bit 10 (2026-12-10): a multiplier block did not pass its self-check (mul_dsp.v); this channel will not run
    assign status = {5'd0, !mul_ok, awake, adc_ready, tripped, fault_sense, nf2, fault_link, fault_over, run, state};
    assign fpga_en = run;
endmodule
