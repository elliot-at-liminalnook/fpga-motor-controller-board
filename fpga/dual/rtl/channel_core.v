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
    parameter SAMPLE_LAG = 58,                            // clocks: 1.6 us
    parameter SENSE_N = 16,                               // PWM periods in a row: 0.8 ms         PLACEHOLDER
    parameter EVERY = 20,
    parameter WAKE = 24                                   // PWM periods: 1.2 ms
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
    input  wire        [15:0] aux,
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
    // converter code 0..4095 with zero current at 2048 -> Q15 (as the trial)
    wire signed [15:0] ia = {d0 ^ 12'h800, 4'b0}, ib = {d1 ^ 12'h800, 4'b0}, ic_read = {d2 ^ 12'h800, 4'b0};
    wire signed [16:0] nsum = -(ia + ib);
    wire signed [17:0] left_over = ia + ib + ic_read;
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
        else if (adc_done) off_run <= !sum_off ? 8'd0 : (off_run == SENSE_N) ? off_run : off_run + 1'b1;
        sense_bad <= (off_run == SENSE_N);
    end
    // electrical angle = count x pole pairs x 65536 / 8192. PLACEHOLDER: 7 pole pairs, 8192 counts per turn
    always @(posedge clk) angle <= {count, 6'b0} - {count, 3'b0};      // x 56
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
    assign trip_reset = (pulse != 0);

    pwm3 #(.HALF(HALF), .W(W), .DEAD(DEAD)) pwm (.clk(clk), .rst(rst), .run(run && awake), .cmp_a(cmp_a), .cmp_b(cmp_b),
        .cmp_c(cmp_c), .inh(inh), .inl(inl), .sample(sample), .valley(valley));
    ads7038_link adc (.clk(clk), .rst(rst), .sample(sample_late), .filt(aux[1:0]), .sclk(adc_sclk), .cs_n(adc_cs_n), .mosi(adc_mosi),
        .miso_a(adc_miso_a), .miso_b(adc_miso_b), .da(d0), .db(d1), .dc(d2), .vbus(vbus), .done(adc_done), .ready(adc_ready));
    quad_enc enc (.clk(clk), .rst(rst), .a(enc_a), .b(enc_b), .z(enc_z), .count(count));
    motion #(.EVERY(EVERY)) move (.clk(clk), .rst(rst), .tick(adc_done), .hold(!run || !awake), .mode(aux[3:2]), .count(count),
        .target(target), .limit(iq_cmd), .g1(g1), .g2(g2), .iq_out(iq_want), .position(position), .speed(speed));
    safety #(.TIMEOUT(TIMEOUT), .RAMP_STEP(RAMP_STEP), .RAMP_MAX(RAMP_MAX)) safe (.clk(clk), .rst(rst),
        .tick(adc_done), .heartbeat(heartbeat), .logic_present(1'b1), .run_req(run_req && nf2 && !t2 && !tripped && adc_ready),
        .clear_fault(clear_fault), .sense_bad(sense_bad), .ia(ia), .ib(ib), .ic(ic), .id_cmd(id_cmd), .iq_cmd(iq_want), .id_ref(id_ref),
        .iq_ref(iq_ref), .state(state), .run(run), .fault_over(fault_over), .fault_link(fault_link), .fault_sense(fault_sense));
    reg go;
    always @(posedge clk) go <= adc_done;
    foc_core #(.HALF(HALF), .W(W)) foc (.clk(clk), .rst(rst), .start(go), .hold(!run || t2 || !awake), .ia(ia), .ib(ib), .ic(ic),
        .angle(angle), .id_ref(id_ref), .iq_ref(iq_ref), .kp(kp), .ki(ki), .id(id), .iq(iq), .vd(vd), .vq(vq),
        .cmp_a(cmp_a), .cmp_b(cmp_b), .cmp_c(cmp_c), .done(foc_done));
    assign status = {6'd0, awake, adc_ready, tripped, fault_sense, nf2, fault_link, fault_over, run, state};
    assign fpga_en = run;
endmodule
