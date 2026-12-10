`default_nettype none
// The trial build: one channel's fast logic, to see whether it fits an iCE40UP5K (fpga-plan.md, step 1).
// Not the real design. Left out are listed in ../README.md.
module trial_top #(
    parameter HALF = 900,           // 36 MHz / (2 x 900) = 20 kHz
    parameter DEAD = 15,            // clocks: 417 ns
    parameter BIT  = 36,            // serial port: 1 Mbit/s
    parameter TIMEOUT = 200, parameter RAMP_STEP = 60, parameter RAMP_MAX = 2000,
    parameter signed [15:0] SENSE_LIMIT = 16'sd993,    // 5 A: how far A + B + C may be from zero   PLACEHOLDER
    // 0: commands over a serial port (regs.v), as the trial was first written. 1: over CAN FD (../../board/can_regs.v),
    // as the channel board is wired; link_rx and link_tx are then the CAN driver chip's RXD and TXD.
    parameter USE_CAN = 0,
    parameter [10:0] CAN_ID = 11'h100                  // PLACEHOLDER
) (
    input  wire clk,
    // gate driver
    output wire [2:0] inh, inl,
    output wire       drv_enable,
    input  wire       drv_nfault,
    // the two converters: shared clock, chip select and data in; one data-out wire each
    output wire adc_sclk, adc_cs_n, adc_mosi,
    input  wire adc_miso_a, adc_miso_b,
    // encoder
    input  wire enc_a, enc_b, enc_z,
    // across the barrier
    input  wire link_rx, logic_present,
    output wire link_tx,
    // to the hardware watchdog: must keep changing, or the watchdog turns the driver off
    output reg  wdt_kick,
    output wire [2:0] led
);
    localparam W = 11;
    // reset for the first 256 clocks after the design loads
    reg [8:0] por = 0;
    wire rst = !por[8];
    always @(posedge clk) if (rst) por <= por + 1'b1;

    wire sample, valley, adc_done, foc_done, run, run_req, clear_fault, heartbeat, fault_over, fault_link, fault_sense;
    wire [1:0] state;
    wire [11:0] d0, d1, d2;
    wire [W-1:0] cmp_a, cmp_b, cmp_c;
    wire [12:0] count;
    wire signed [15:0] iq_cmd, id_cmd, kp, ki, id_ref, iq_ref, id, iq, vd, vq;
    // converter code 0..4095 with zero current at 2048 -> Q15
    wire signed [15:0] ia = {d0 ^ 12'h800, 4'b0}, ib = {d1 ^ 12'h800, 4'b0}, ic_read = {d2 ^ 12'h800, 4'b0};
    // The motor has three wires and no fourth, so the three currents add up to zero. The loop uses C = -(A + B),
    // from the two readings taken at the same instant. The C that was read, one frame later, is only compared:
    // if A + B + C is far from zero, a sensor, an amplifier or a converter is wrong.
    wire signed [16:0] nsum = -(ia + ib);
    wire signed [17:0] left_over = ia + ib + ic_read;
    reg  signed [15:0] ic;
    reg  sense_bad;
    always @(posedge clk) begin
        ic <= (nsum > 17'sd32767) ? 16'sd32767 : (nsum < -17'sd32768) ? -16'sd32768 : nsum[15:0];
        sense_bad <= (left_over > SENSE_LIMIT) || (left_over < -SENSE_LIMIT);
    end
    // electrical angle = count x pole pairs x 65536 / 8192. PLACEHOLDER: 7 pole pairs, 8192 counts per turn
    reg  [15:0] angle;
    always @(posedge clk) angle <= {count, 6'b0} - {count, 3'b0};      // x 56 = x 64 - x 8
    reg  nf1, nf2;
    always @(posedge clk) begin nf1 <= drv_nfault; nf2 <= nf1; end

    pwm3 #(.HALF(HALF), .W(W), .DEAD(DEAD)) pwm (.clk(clk), .rst(rst), .run(run), .cmp_a(cmp_a), .cmp_b(cmp_b),
        .cmp_c(cmp_c), .inh(inh), .inl(inl), .sample(sample), .valley(valley));
    adc_spi adc (.clk(clk), .rst(rst), .start(sample), .sclk(adc_sclk), .cs_n(adc_cs_n), .mosi(adc_mosi),
        .miso_a(adc_miso_a), .miso_b(adc_miso_b), .da(d0), .db(d1), .dc(d2), .done(adc_done));
    quad_enc enc (.clk(clk), .rst(rst), .a(enc_a), .b(enc_b), .z(enc_z), .count(count));
    safety #(.TIMEOUT(TIMEOUT), .RAMP_STEP(RAMP_STEP), .RAMP_MAX(RAMP_MAX)) safe (.clk(clk), .rst(rst),
        .tick(adc_done), .heartbeat(heartbeat), .fast(1'b0), .halt(1'b0), .logic_present(logic_present), .run_req(run_req && nf2),
        .clear_fault(clear_fault), .sense_bad(sense_bad), .ia(ia), .ib(ib), .ic(ic), .id_cmd(id_cmd), .iq_cmd(iq_cmd), .id_ref(id_ref),
        .iq_ref(iq_ref), .state(state), .run(run), .fault_over(fault_over), .fault_link(fault_link), .fault_sense(fault_sense));
    // the current loop starts one clock after the safety block has seen the same currents
    reg go;
    always @(posedge clk) go <= adc_done;
    foc_core #(.HALF(HALF), .W(W)) foc (.clk(clk), .rst(rst), .start(go), .hold(!run), .ia(ia), .ib(ib), .ic(ic),
        .angle(angle), .id_ref(id_ref), .iq_ref(iq_ref), .kp(kp), .ki(ki), .id(id), .iq(iq), .vd(vd), .vq(vq),
        .cmp_a(cmp_a), .cmp_b(cmp_b), .cmp_c(cmp_c), .done(foc_done));
    wire [15:0] status = {9'd0, fault_sense, nf2, fault_link, fault_over, run, state};
    generate if (USE_CAN) begin : link
        can_regs #(.ID(CAN_ID)) r (.clk(clk), .rst(rst), .can_rx(link_rx), .can_tx(link_tx), .run_req(run_req),
            .clear_fault(clear_fault), .heartbeat(heartbeat), .iq_cmd(iq_cmd), .id_cmd(id_cmd), .kp(kp), .ki(ki),
            .status(status), .id(id), .iq(iq), .angle(angle));
    end else begin : link
        regs #(.BIT(BIT)) r (.clk(clk), .rst(rst), .rx(link_rx), .tx(link_tx), .run_req(run_req),
            .clear_fault(clear_fault), .heartbeat(heartbeat), .iq_cmd(iq_cmd), .id_cmd(id_cmd), .kp(kp), .ki(ki),
            .status(status), .id(id), .iq(iq), .angle(angle));
    end endgenerate

    assign drv_enable = run;
    // one change per finished current-loop sum: stops if the clock, the PWM, the converter or the sum stops
    always @(posedge clk) if (rst) wdt_kick <= 1'b0; else if (foc_done) wdt_kick <= !wdt_kick;
    assign led = {fault_over | fault_link | fault_sense, run, heartbeat};
endmodule
