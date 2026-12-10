`default_nettype none
// The two-channel board's FPGA design: two channel_core.v, one CAN connection, one watchdog line.
// Signal n of a pair belongs to channel n+1 (bit 0 = motor 1); the six-bit buses hold motor 1 in bits 2:0.
// The pins are the nets of board/dual/circuit.py: M<n>_INH_A.., M<n>_FPGA_EN, M<n>_SCLK.., M<n>_TRIP, WDT_KICK.
//
// Each channel answers to its own CAN identifier (CAN_ID, CAN_ID + 16), with the registers of can_regs2.v.
// NOT HERE YET: the gate driver's own serial settings (its reset values are used; chip select is held high), the
// phase voltage and temperature readings, the clock generator for the module (clk is taken as 36 MHz).
module dual_top #(
    parameter HALF = 900, parameter DEAD = 15, parameter TIMEOUT = 200, parameter RAMP_STEP = 60, parameter RAMP_MAX = 2000,
    parameter [10:0] CAN_ID = 11'h100                  // PLACEHOLDER
) (
    input  wire clk,
    output wire [5:0] inh, inl,
    output wire [1:0] fpga_en, cs_drv_n,
    input  wire [1:0] nfault,
    output wire [1:0] adc_sclk, adc_cs_n, adc_mosi,
    input  wire [1:0] adc_miso_a, adc_miso_b,
    input  wire [1:0] enc_a, enc_b, enc_z,
    input  wire [1:0] trip,
    output wire [1:0] trip_reset,
    input  wire can_rx,
    output wire can_tx,
    output reg  wdt_kick
);
    reg [8:0] por = 0;                       // reset for the first 256 clocks after the design loads
    wire rst = !por[8];
    always @(posedge clk) if (rst) por <= por + 1'b1;
    wire [1:0] tx, done;
    assign can_tx = &tx;                     // either may pull the bus low; they never answer the same frame
    assign cs_drv_n = 2'b11;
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
        wire signed [15:0] batt_max, regen_max;
        wire signed [15:0] i_test, ident_kp, ident_ki, ident_dv, ident_di, ident_dvq, ident_ds;
        wire [15:0] ident_tau;
        wire signed [31:0] ident_moved;
        wire [7:0]  ident_flags;
        can_regs2 #(.ID(CAN_ID + 16 * n)) regs (.clk(clk), .rst(rst), .can_rx(can_rx), .can_tx(tx[n]), .run_req(run_req),
            .clear_fault(clear_fault), .heartbeat(heartbeat), .iq_cmd(iq_cmd), .id_cmd(id_cmd), .kp(kp), .ki(ki),
            .target(target), .g1(g1), .g2(g2), .aux(aux), .speed(speed), .position(position[15:0]),
            .status(status), .id(id), .iq(iq), .angle(angle), .pairs(pairs), .offset(offset), .dir(dir),
            .ident_start(ident_start), .i_test(i_test), .ident_load(ident_load), .ident_load_m(ident_load_m), .ident_load_f(ident_load_f), .ident_kff(ident_kff), .kff(kff), .batt_max(batt_max), .regen_max(regen_max), .ident_pairs(ident_pairs),
            .ident_offset(ident_offset), .ident_dir(ident_dir), .ident_kp(ident_kp), .ident_ki(ident_ki), .ident_dv(ident_dv),
            .ident_di(ident_di), .ident_dvq(ident_dvq), .ident_ds(ident_ds), .ident_tau(ident_tau), .ident_moved(ident_moved),
            .ident_flags(ident_flags), .vbus(vbus));
        channel_core #(.HALF(HALF), .DEAD(DEAD), .TIMEOUT(TIMEOUT), .RAMP_STEP(RAMP_STEP), .RAMP_MAX(RAMP_MAX)) core (
            .clk(clk), .rst(rst), .inh(inh[3 * n +: 3]), .inl(inl[3 * n +: 3]), .fpga_en(fpga_en[n]), .nfault(nfault[n]),
            .adc_sclk(adc_sclk[n]), .adc_cs_n(adc_cs_n[n]), .adc_mosi(adc_mosi[n]), .adc_miso_a(adc_miso_a[n]),
            .adc_miso_b(adc_miso_b[n]), .enc_a(enc_a[n]), .enc_b(enc_b[n]), .enc_z(enc_z[n]), .trip(trip[n]),
            .trip_reset(trip_reset[n]), .run_req(run_req), .clear_fault(clear_fault), .heartbeat(heartbeat),
            .iq_cmd(iq_cmd), .id_cmd(id_cmd), .kp(kp), .ki(ki), .target(target), .g1(g1), .g2(g2), .aux(aux),
            .pairs(pairs), .offset(offset), .dir(dir), .ident_start(ident_start), .i_test(i_test), .ident_load(ident_load), .ident_load_m(ident_load_m), .ident_load_f(ident_load_f), .ident_kff(ident_kff), .kff(kff), .batt_max(batt_max), .regen_max(regen_max),
            .ident_pairs(ident_pairs), .ident_offset(ident_offset), .ident_dir(ident_dir), .ident_kp(ident_kp), .ident_ki(ident_ki),
            .ident_dv(ident_dv), .ident_di(ident_di), .ident_dvq(ident_dvq), .ident_ds(ident_ds), .ident_tau(ident_tau),
            .ident_moved(ident_moved), .ident_flags(ident_flags),
            .status(status), .id(id), .iq(iq), .angle(angle), .speed(speed), .position(position), .vbus(vbus), .foc_done(done[n]));
    end endgenerate
    // The watchdog line changes when channel 1's sum has finished, then when channel 2's has, in turn: if either
    // channel's clock, PWM, converter link or sum stops, the line stops and the board's watchdog turns both off.
    reg turn;
    always @(posedge clk) if (rst) begin wdt_kick <= 1'b0; turn <= 1'b0; end
        else if (done[turn]) begin wdt_kick <= !wdt_kick; turn <= !turn; end
endmodule
