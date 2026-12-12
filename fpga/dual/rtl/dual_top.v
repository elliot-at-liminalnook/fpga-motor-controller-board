`default_nettype none
// The two-channel board's FPGA design: two channel_core.v, one CAN connection, one watchdog line.
// Signal n of a pair belongs to channel n+1 (bit 0 = motor 1); the six-bit buses hold motor 1 in bits 2:0.
// The pins are the nets of board/dual/circuit.py: M<n>_INH_A.., M<n>_FPGA_EN, M<n>_SCLK.., M<n>_TRIP, WDT_KICK.
//
// Each channel answers to its own CAN identifier (CAN_ID, CAN_ID + 16), with the registers of can_regs2.v.
// Each start reprograms the driver before enabling PWM. Still to integrate:
// phase voltage and temperature readings, (clk is taken as 36 MHz: tang25k_top.v makes it from the module's 50 MHz).
module dual_top #(
    parameter HALF = 900, parameter DEAD = 104, parameter TIMEOUT = 200, parameter RAMP_STEP = 60, parameter RAMP_MAX = 2000,
    parameter [10:0] CAN_ID = 11'h100                  // PLACEHOLDER
) (
    input  wire clk, hold,               // hold high: stay in reset (tang25k_top.v holds it until the clock generator has locked; it is built with DUAL_TOP_HOLD defined). 0 in the simulations
    output wire [5:0] inh, inl,
    output wire [1:0] fpga_en, cs_drv_n,
    input  wire [1:0] nfault,
    output wire [1:0] adc_sclk, adc_cs_n, adc_mosi,
    input  wire [1:0] adc_miso_a, adc_miso_b,
    input  wire [1:0] enc_a, enc_b, enc_z,
    input  wire [1:0] trip,
    output wire [1:0] trip_reset,
    input  wire can_rx, sys_ok,
    output wire can_tx,
    output reg  wdt_kick
);
    reg [8:0] por = 0;                       // reset for the first 256 clocks after the design loads
    wire rst = !por[8];
    always @(posedge clk) if (hold) por <= 9'd0; else if (rst) por <= por + 1'b1;
    wire [1:0] done, clear_idle, blocked;
    stop_guard guard (.clk(clk), .rst(rst), .sys_ok(sys_ok), .clear_idle(clear_idle), .blocked(blocked));
    wire [1:0] requests, sent;
    wire [47:0] answers;
    wire [3:0] indexes, length;
    wire [10:0] identifier;
    wire [7:0] received;
    wire frame;
    can_pair #(.BASE(CAN_ID)) bus (.clk(clk), .rst(rst), .can_rx(can_rx), .can_tx(can_tx),
        .indexes(indexes), .requests(requests), .answers(answers), .sent(sent),
        .frame(frame), .identifier(identifier), .length(length), .received(received), .error());
    // ONE identify.v FOR BOTH CHANNELS (2026-12-09). One for each did not fit the FPGA (fpga/dual/fit.py). It works
    // on one motor at a time: a start for the other channel while it is busy is ignored (the host waits for the
    // first to finish). "sel" is the channel it works for; results are copied to that channel's registers.
    wire [1:0]  start_v, tick_v, en_v;
    wire [31:0] itest_v, imax_v, id_v, vq_v, speed_v;
    wire [63:0] pos_v;
    wire [25:0] count_v;
    wire        s_active, s_open, s_steer, s_load, s_load_m, s_load_f, s_dir, s_mul_checked, s_mul_bad;
    wire [15:0] s_angle, s_tau;
    wire signed [15:0] s_vd, s_id, s_iq, s_kff, s_kp, s_ki, s_dv, s_di, s_dvq, s_ds;
    wire [5:0]  s_pairs;
    wire [12:0] s_offset;
    wire signed [31:0] s_moved;
    wire [8:0]  s_flags;
    reg         sel;
    wire        pick = s_active ? sel : (start_v[1] && !start_v[0]);
    always @(posedge clk) if (rst) sel <= 1'b0; else if (!s_active && |start_v) sel <= pick;
    identify ident (.clk(clk), .rst(rst), .tick(tick_v[pick]), .start(start_v[pick]), .enabled(en_v[pick]), .i_test(itest_v[16 * pick +: 16]), .i_max(imax_v[16 * pick +: 16]),
        .id(id_v[16 * pick +: 16]), .vq(vq_v[16 * pick +: 16]), .position(pos_v[32 * pick +: 32]), .count(count_v[13 * pick +: 13]),
        .speed(speed_v[16 * pick +: 16]), .active(s_active), .open(s_open), .steer(s_steer), .angle_f(s_angle), .vd_set(s_vd),
        .id_ref(s_id), .iq_ref(s_iq), .load(s_load), .load_m(s_load_m), .load_f(s_load_f), .kff(s_kff), .pairs(s_pairs),
        .offset(s_offset), .dir(s_dir), .kp(s_kp), .ki(s_ki), .r_dv(s_dv), .r_di(s_di), .r_tau(s_tau), .r_moved(s_moved),
        .r_dvq(s_dvq), .r_ds(s_ds), .flags(s_flags), .mul_checked(s_mul_checked), .mul_bad(s_mul_bad));
    wire [1:0] pack_tick, pack_active;

    // The ripple budget assumes staggered carriers. Compare both actual
    // peak pulses against a free-running phase counter, including missing
    // or extra pulses. A CAN clear cannot restart a misphased bridge.
    localparam PHASE_BITS = $clog2(2 * HALF);
    reg [PHASE_BITS-1:0] carrier_phase;
    reg carrier_fault;
    always @(posedge clk) begin
        if (rst) begin
            carrier_phase <= 0;
            carrier_fault <= 0;
        end else begin
            carrier_phase <= carrier_phase == 2*HALF-1 ? 0 : carrier_phase + 1'b1;
            if (pack_tick[0] != (carrier_phase == HALF) ||
                pack_tick[1] != (carrier_phase == HALF - HALF/2))
                carrier_fault <= 1;
        end
    end

    wire [15:0] pack_share, pack_word;
    wire [31:0] pack_current;
    pack_budget pack (.clk(clk),.rst(rst),.tick(pack_tick[0]),.active(pack_active),
        .current0(pack_current[15:0]),.current1(pack_current[31:16]),
        .allowance(pack_share),.report(pack_word));
    genvar n;
    generate for (n = 0; n < 2; n = n + 1) begin : ch
        wire run_req, clear_fault, heartbeat;
        wire signed [15:0] iq_cmd, id_cmd, kp, ki, target, g1, g2, id, iq, speed;
        wire signed [31:0] position;
        wire [15:0] aux, status, angle;
        wire [11:0] vbus;
        wire [5:0]  pairs, ident_pairs;
        wire [12:0] offset, ident_offset;
        wire        dir, ident_start, ident_load, ident_load_m, ident_dir;
        wire        ident_load_f;
        wire signed [15:0] kff, ident_kff;
        wire signed [15:0] batt_max, regen_max, i_max, winding_request;
        wire [15:0] budget;
        wire thermal_stop, heavy;
        wire signed [15:0] i_test, ident_kp, ident_ki;
        wire signed [15:0] ident_i_test;          // i_test held within 0 .. i_max by channel_core.v (audit 2026-12-10, finding 4)
        // what the shared identify.v measured for THIS channel: kept from when it last worked on this channel
        reg  signed [15:0] ident_dv, ident_di, ident_dvq, ident_ds;
        reg  [15:0] ident_tau;
        reg  signed [31:0] ident_moved;
        reg  [8:0]  ident_flags;
        always @(posedge clk)
            if (rst) begin ident_dv <= 0; ident_di <= 0; ident_dvq <= 0; ident_ds <= 0; ident_tau <= 0; ident_moved <= 0; ident_flags <= 0; end
            // a start for this channel while identify works for the other is refused with flag 4, not dropped silently
            else if (ident_start && s_active && sel != n) ident_flags <= 9'b0_0001_0000;
            else if (sel == n) begin ident_dv <= s_dv; ident_di <= s_di; ident_dvq <= s_dvq; ident_ds <= s_ds; ident_tau <= s_tau; ident_moved <= s_moved; ident_flags <= s_flags; end
        assign ident_load = s_load && sel == n; assign ident_load_m = s_load_m && sel == n; assign ident_load_f = s_load_f && sel == n;
        assign ident_kff = s_kff; assign ident_pairs = s_pairs; assign ident_offset = s_offset; assign ident_dir = s_dir;
        assign ident_kp = s_kp; assign ident_ki = s_ki;
        wire ident_tick, ident_enabled;
        wire signed [15:0] ident_vq;
        wire [12:0] ident_count;
        assign start_v[n] = ident_start; assign tick_v[n] = ident_tick; assign en_v[n] = ident_enabled;
        assign itest_v[16 * n +: 16] = ident_i_test; assign imax_v[16 * n +: 16] = i_max; assign id_v[16 * n +: 16] = id; assign vq_v[16 * n +: 16] = ident_vq;
        assign speed_v[16 * n +: 16] = speed; assign pos_v[32 * n +: 32] = position; assign count_v[13 * n +: 13] = ident_count;
        wire [15:0] proof_word, speed_max, speed_guard_word;
        // Invalid/uncommissioned profiles get at most 409 counts/ms.
        wire [11:0] speed_ceiling = speed_max==0 || speed_max>2599 ? 12'd409 : speed_max[11:0];
        wire [11:0] temp_board, temp_motor, diag_a, diag_b;
        wire [1:0] diag_pair;
        wire diag_valid, stimulating, stimulate, proof_tick, trip_sync, permitted;
        assign pack_tick[n] = proof_tick;
        assign pack_active[n] = status[2];
        wire [15:0] draw_limit = batt_max==0 || batt_max[15] || $unsigned(batt_max)>pack_share ?
                                    pack_share : batt_max;
        wire [15:0] return_limit = status[4] || regen_max[15] ? 16'd0 : regen_max;
        wire [15:0] measured_bus;
        assign pack_current[16*n+:16] = measured_bus;
        trip_proof proof (.clk(clk), .rst(rst), .tick(proof_tick), .clear_idle(clear_idle[n]),
            .request(run_req), .running(status[2]), .trip(trip_sync), .stimulated(stimulating),
            .valid(diag_valid), .pair_index(diag_pair), .a(diag_a), .b(diag_b), .bus(vbus),
            .position(ident_count), .stimulate(stimulate), .reset_latch(trip_reset[n]),
            .passed(permitted), .report(proof_word), .temp_board(temp_board), .temp_motor(temp_motor));
        thermal_guard heat (.clk(clk),.rst(rst),.tick(proof_tick),.clear_idle(clear_idle[n]),
            .running(status[2]),.heavy(heavy),
            .light(!heavy && !s_active && aux[3:2]==0 && iq_cmd==0 && id_cmd==0),
            .temp_board(temp_board),.temp_motor(temp_motor),.requested(winding_request),
            .applied(i_max),.shutdown(thermal_stop),.budget(budget));
        can_regs2 #(.ID(CAN_ID + 16 * n), .SHARED(1)) regs (.clk(clk), .rst(rst),
            .can_rx(1'b1), .can_tx(), .frame(frame), .sent(sent[n]), .identifier(identifier),
            .length(length), .received(received), .index(indexes[2*n+:2]),
            .reply(requests[n]), .answer(answers[24*n+:24]), .run_req(run_req),
            .clear_fault(clear_fault), .heartbeat(heartbeat), .iq_cmd(iq_cmd), .id_cmd(id_cmd), .kp(kp), .ki(ki),
            .target(target), .g1(g1), .g2(g2), .aux(aux), .speed(speed), .position(position[15:0]),
            .status(status), .id(id), .iq(iq), .angle(angle), .pairs(pairs), .offset(offset), .dir(dir),
            .ident_start(ident_start), .i_test(i_test), .ident_load(ident_load), .ident_load_m(ident_load_m), .ident_load_f(ident_load_f), .ident_kff(ident_kff), .kff(kff), .batt_max(batt_max), .regen_max(regen_max), .i_max(winding_request), .budget(budget), .effective_limit(i_max), .ident_pairs(ident_pairs),
            .ident_offset(ident_offset), .ident_dir(ident_dir), .ident_kp(ident_kp), .ident_ki(ident_ki), .ident_dv(ident_dv),
            .ident_di(ident_di), .ident_dvq(ident_dvq), .ident_ds(ident_ds), .ident_tau(ident_tau), .ident_moved(ident_moved),
            .ident_flags(ident_flags), .vbus(vbus), .proof_word(proof_word), .speed_max(speed_max), .speed_guard_word(speed_guard_word),
            .pack_word(pack_word),.draw_limit(draw_limit),.measured_bus(measured_bus),.return_limit(return_limit),
            .temp_board(temp_board), .temp_motor(temp_motor));
        // A combined clear+run must never release an interlock.
        assign clear_idle[n] = clear_fault && !run_req && status[1:0] == 0;
        // Advance motor 2 by one quarter carrier. Keep sampling local to each peak.
        channel_core #(.PWM_START(n * (HALF / 2)), .HALF(HALF), .DEAD(DEAD), .TIMEOUT(TIMEOUT), .RAMP_STEP(RAMP_STEP), .RAMP_MAX(RAMP_MAX)) core (
            .clk(clk), .rst(rst), .inh(inh[3 * n +: 3]), .inl(inl[3 * n +: 3]), .fpga_en(fpga_en[n]), .nfault(nfault[n]),
            .adc_sclk(adc_sclk[n]), .adc_cs_n(adc_cs_n[n]), .adc_mosi(adc_mosi[n]), .adc_miso_a(adc_miso_a[n]),
            .cs_drv_n(cs_drv_n[n]), .adc_miso_b(adc_miso_b[n]), .enc_a(enc_a[n]), .enc_b(enc_b[n]), .enc_z(enc_z[n]), .trip(trip[n]),
            .trip_reset(), .stimulate(stimulate), .stimulating(stimulating),
            .diag_pair(diag_pair), .diag_valid(diag_valid), .diag_a(diag_a), .diag_b(diag_b),
            .proof_tick(proof_tick), .trip_sync(trip_sync), .heavy(heavy), .max_step(speed_ceiling), .speed_guard_word(speed_guard_word), .stop_fault(blocked[n] || !permitted || thermal_stop || carrier_fault), .run_req(run_req), .clear_fault(clear_idle[n]), .heartbeat(heartbeat),
            .iq_cmd(iq_cmd), .id_cmd(id_cmd), .kp(kp), .ki(ki), .target(target), .g1(g1), .g2(g2), .aux(aux),
            .pairs(pairs), .offset(offset), .dir(dir), .kff(kff), .batt_max(draw_limit), .regen_max(return_limit),
            .pack_limited(1'b1),.measured_bus(measured_bus), .i_max(i_max), .i_test(i_test), .ident_i_test(ident_i_test),
            .ident_tick(ident_tick), .ident_enabled(ident_enabled), .ident_vq(ident_vq), .ident_count(ident_count),
            .ident_active(s_active && sel == n), .ident_open(s_open && sel == n), .ident_force(s_steer && sel == n),
            .ident_angle(s_angle), .ident_mul_ok(s_mul_checked && !s_mul_bad), .ident_vd(s_vd), .ident_id(s_id), .ident_iq(s_iq),
            .status(status), .id(id), .iq(iq), .angle(angle), .speed(speed), .position(position), .vbus(vbus), .foc_done(done[n]));
    end endgenerate
    // The watchdog line changes when channel 1's sum has finished, then when channel 2's has, in turn: if either
    // channel's clock, PWM, converter link or sum stops, the line stops and the board's watchdog turns both off.
    reg turn;
    always @(posedge clk) if (rst || carrier_fault) begin wdt_kick <= 1'b0; turn <= 1'b0; end
        else if (done[turn]) begin wdt_kick <= !wdt_kick; turn <= !turn; end
endmodule

// SYS_OK is shared by the two channels. Qualify high, then low, then high
// after reset. In particular the watchdog's initial low is NOT a test.
// Each level must last 2048 clocks (~57 us). This tests the combined
// signal, not the cause of a low. The host must exercise the physical stop.
// No debounce on shutdown. Each channel needs a separate clear in OFF.
// The board also cuts the driver enables independently of the FPGA clock.
module stop_guard (
    input wire clk, rst, sys_ok,
    input wire [1:0] clear_idle,
    output wire [1:0] blocked
);
    reg [1:0] sync_ok, phase, latched;
    reg [10:0] stable;
    localparam FIRST_HIGH=2'd0, TEST_LOW=2'd1, RELEASE=2'd2, READY=2'd3;
    assign blocked = latched | {2{!sync_ok[1] || phase != READY}};
    always @(posedge clk) begin
        if (rst) begin
            sync_ok <= 0; phase <= FIRST_HIGH; stable <= 0; latched <= 2'b11;
        end else begin
            sync_ok <= {sync_ok[0], sys_ok};
            if (phase == READY) begin
                if (!sync_ok[1]) begin
                    phase <= RELEASE;
                    latched <= 2'b11;
                end else latched <= latched & ~clear_idle;
            end else if (sync_ok[1] == (phase != TEST_LOW)) begin
                stable <= stable + 1'b1;
                if (&stable) phase <= phase + 1'b1;
            end else stable <= 0;
        end
    end
endmodule

// The board's actual TRIP_RESET pin is owned here. A clear request on
// CAN cannot clock the latch directly. All test actions require OFF.
// tick is the independent PWM sample strobe (20 kHz), even if the
// converter is silent. Start each timed check after the write completes.
module trip_proof(
    input wire clk, rst, tick, clear_idle, request, running, trip, stimulated,
    input wire valid,
    input wire [1:0] pair_index,
    input wire [11:0] a, b, bus,
    input wire [12:0] position,
    output wire stimulate, reset_latch, passed,
    output wire [15:0] report,
    output reg [11:0] temp_board, temp_motor
);
    localparam WAIT_REST=0, CHECK_IDLE=1, PULL=2, RECOVER=3,
               CHECK_RELEASE=4, READY=5, FAILED=6;
    reg [2:0] stage;
    reg [8:0] age;
    reg [3:0] pulse;
    reg [3:0] fault;
    reg [12:0] previous;
    reg [2:0] good;
    reg [3:0] stale;
    reg [1:0] sequence_next;
    reg [5:0] stationary;
    reg fresh_rest, manual;
    wire moving = previous != position;
    wire idle = !running && !request;
    wire references = a >= 2820 && a <= 2940 && b >= 2960 && b <= 3115;
    wire bus_ok = bus >= 1100 && bus <= 2600;
    // The phase and bus dividers match. Use a conservative subset of
    // 3 .. 70 percent without another multiplier (1/32 .. 11/16).
    wire [11:0] low = bus >> 5;
    wire [11:0] high = (bus >> 1) + (bus >> 3) + (bus >> 4);
    wire a_rest = a > low && a <= high;
    wire b_rest = b > low && b <= high;
    wire motor_connected = b > 100 && b < 4050;
    wire board_connected = a > 100 && a < 4050;
    wire monitor_ok = trip ? b <= 650 : b >= 2500;
    wire complete = valid && pair_index == 3 && sequence_next == 3;
    wire qualified = complete && references && (&good) && bus_ok && (&stationary) && !moving;
    wire timed_out = &age;
    // Require a fresh clear after proof. A held RUN must not turn
    // into an enable as the proof completes, even for one tick.
    wire safe_start = fresh_rest && !moving && (&stationary) && bus_ok;
    assign passed = stage == READY && manual && !trip && !stimulated &&
                    (running || !request || safe_start);
    always @(posedge clk) begin
        if (rst || stage != READY) manual <= 0;
        else if (clear_idle && idle && safe_start) manual <= 1;
    end
    assign stimulate = !rst && stage == PULL && idle;
    assign reset_latch = !rst && pulse != 0 && idle && !stimulated;
    assign report = {fault, stage, fresh_rest, good, stimulated, trip, reset_latch, passed, &stationary};

    always @(posedge clk) begin
        previous <= position;
        if (rst || moving || running) stationary <= 0;
        else if (tick && !(&stationary)) stationary <= stationary + 1'b1;
        if (rst) begin
            good <= 0; stale <= 0; sequence_next <= 0; fresh_rest <= 0;
            temp_board <= 0; temp_motor <= 0;
        end else begin
            if (tick && !(&stale)) stale <= stale + 1'b1;
            if (running || moving || !bus_ok || &stale || stimulated) fresh_rest <= 0;
            else if (complete) fresh_rest <= qualified;
            if (valid) begin
                stale <= 0;
                sequence_next <= pair_index + 1'b1;
                if (pair_index != sequence_next || pair_index == 3)
                    good <= 0;
                else case (pair_index)
                    0: good[0] <= a_rest && b_rest && bus_ok;
                    1: good[1] <= a_rest && motor_connected && bus_ok;
                    2: good[2] <= board_connected && monitor_ok && bus_ok;
                    default: good <= 0;
                endcase
                if (pair_index == 1) temp_motor <= b;
                if (pair_index == 2) temp_board <= a;
            end
        end
    end

    always @(posedge clk) begin
        if (rst) begin
            stage <= WAIT_REST; pulse <= 0; age <= 0; fault <= 0;
        end else begin
            if (pulse != 0) pulse <= pulse - 1'b1;
            if (tick && !timed_out) age <= age + 1'b1;
            case (stage)
                WAIT_REST: begin
                    age <= 0;
                    if (idle && qualified && !stimulated) begin
                        pulse <= 8; stage <= CHECK_IDLE;
                    end
                end
                CHECK_IDLE, CHECK_RELEASE: begin
                    if (age >= 22 && complete) begin
                        if (!qualified || trip || stimulated) begin
                            stage <= FAILED; fault <= stage == CHECK_IDLE ? 1 : 4;
                        end else begin
                            stage <= stage == CHECK_IDLE ? PULL : READY;
                            age <= 0;
                        end
                    end
                end
                PULL: begin
                    if (!stimulated) begin
                        if (age >= 10) begin stage <= FAILED; fault <= 2; end
                    end else if (age >= 51 && valid && pair_index == 2) begin
                        // At least 41 complete periods after the latest
                        // acceptable acknowledgement of the pin write.
                        if (trip && b <= 650) begin stage <= RECOVER; age <= 0; end
                        else begin stage <= FAILED; fault <= 3; end
                    end
                end
                RECOVER: begin
                    if (stimulated) begin
                        if (age >= 10) begin stage <= FAILED; fault <= 5; end
                    end else if (age >= 272 && complete) begin
                        if (trip && qualified) begin pulse <= 8; stage <= CHECK_RELEASE; age <= 0; end
                        else begin stage <= FAILED; fault <= 6; end
                    end
                end
                READY: begin
                    age <= 0;
                    if (trip || stimulated || (&stale)) begin stage <= FAILED; fault <= 7; end
                    else if (valid && pair_index == 3 && !references) begin stage <= FAILED; fault <= 8; end
                    else if (valid && pair_index == 2 && (!board_connected || b < 2500)) begin stage <= FAILED; fault <= 9; end
                    else if (valid && pair_index == 1 && !motor_connected) begin stage <= FAILED; fault <= 10; end
                    else if (request && !running && (!safe_start || !manual)) begin
                        stage <= FAILED; fault <= 11;
                    end
                end
                FAILED: begin
                    pulse <= 0; age <= 0;
                    if (clear_idle && idle && !stimulated) begin stage <= WAIT_REST; fault <= 0; end
                end
                default: begin stage <= FAILED; pulse <= 0; fault <= 15; end
            endcase
            if (stage != READY && stage != FAILED && stage != WAIT_REST &&
                (!idle || moving || !bus_ok || timed_out || (&stale))) begin
                stage <= FAILED; fault <= 12; pulse <= 0;
            end
        end
    end
endmodule

// Independent per motor. Always count carrier periods, including OFF,
// pauses during SPI reconfiguration, and loss of host communication.
// A reset earns no fresh boost. At 20 kHz the two intervals are 58 s
// and 1.99 s (reserve 10 ms for detection, pacing and current decay).
module thermal_guard (
    input wire clk, rst, tick, clear_idle, running, heavy, light,
    input wire [11:0] temp_board, temp_motor,
    input wire signed [15:0] requested,
    output wire signed [15:0] applied,
    output reg shutdown,
    output wire [15:0] budget
);
    localparam [20:0] RECOVERY=21'd1160000, BURST=21'd39800;
    localparam [1:0] COOLING=0, AVAILABLE=1, SPENDING=2;
    reg [20:0] remaining;
    reg [1:0] mode;
    // 10 k NTC to ground on each input. Lower code is hotter. Upper
    // rail and missing readings also inhibit. See board/dual/COOLING.md.
    wire warm = temp_board < 1024 || temp_motor < 1024;
    wire cool = temp_board >= 1152 && temp_motor >= 1152;
    wire invalid = temp_board >= 4050 || temp_motor >= 4050;
    wire critical = temp_board < 576 || temp_motor < 576 || invalid;
    wire boost = (mode==AVAILABLE || mode==SPENDING) && !warm && !critical && !shutdown;
    wire signed [15:0] ceiling = boost ? 16'sd11916 : 16'sd5958;
    assign applied = requested[15] || critical || shutdown ? 16'sd0 :
                     requested < ceiling ? requested : ceiling;
    assign budget = {shutdown,critical,warm,boost,mode,remaining[20:11]};

    always @(posedge clk) begin
        if (rst) begin
            remaining <= RECOVERY;
            mode <= COOLING;
            shutdown <= 0;
        end else begin
            if (clear_idle && !running && cool && !invalid) shutdown <= 0;
            if (critical) shutdown <= 1;
            if (warm || critical || shutdown) begin
                mode <= COOLING;
                remaining <= RECOVERY;
            end else if (tick) case(mode)
                COOLING: begin
                    if (remaining!=0) remaining <= remaining - 1'b1;
                    else if (cool && (!running || light || applied==0 || requested<=5958))
                        mode <= AVAILABLE;
                end
                AVAILABLE: begin
                    if (running && heavy) begin
                        mode <= SPENDING;
                        remaining <= BURST;
                    end
                end
                SPENDING: begin
                    if (remaining>1) remaining <= remaining - 1'b1;
                    else begin mode <= COOLING; remaining <= RECOVERY; end
                end
                default: begin mode <= COOLING; remaining <= RECOVERY; shutdown <= 1; end
            endcase
        end
    end
endmodule

// Shared battery power allowance, synchronized to channel 1's free-running
// PWM tick. Do not debit regenerated current against the other motor.
// This is a controller target. It has no battery shunt and cannot open
// a failed power switch or block rectification. See BATTERY.md.
module pack_budget (
    input wire clk, rst, tick,
    input wire [1:0] active,
    input wire signed [15:0] current0, current1,
    output wire [15:0] allowance,
    output wire [15:0] report
);
    localparam [20:0] RECOVER=21'd1160000, PEAK=21'd38000;
    localparam [1:0] COLD=0, READY=1, BOOST=2;
    reg [1:0] mode;
    reg [20:0] remaining;
    // Reserve 10 A for loss, estimation error and auxiliaries under
    // the provisional 40/70 A targets. Split equally if both run.
    wire [15:0] draw0 = active[0] && !current0[15] ? current0 : 0;
    wire [15:0] draw1 = active[1] && !current1[15] ? current1 : 0;
    wire [15:0] total = draw0 + draw1;
    wire allowed = mode==READY || mode==BOOST;
    wire [15:0] cap = allowed ? 16'd11914 : 16'd5957;
    assign allowance = &active ? cap >> 1 : cap;
    assign report = {mode,active,remaining[20:9]};
    always @(posedge clk) begin
        if (rst) begin mode <= COLD; remaining <= RECOVER; end
        else if (tick) case (mode)
            COLD: if (remaining!=0) remaining <= remaining-1'b1;
                  else if (total<4965) mode <= READY;
            READY: if (total>5957) begin mode <= BOOST; remaining <= PEAK; end
            BOOST: if (remaining>1) remaining <= remaining-1'b1;
                   else begin mode <= COLD; remaining <= RECOVER; end
            default: begin mode <= COLD; remaining <= RECOVER; end
        endcase
    end
endmodule
