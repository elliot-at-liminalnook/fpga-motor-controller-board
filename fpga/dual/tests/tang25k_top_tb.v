`default_nettype none
// The test's outer shell round tang25k_top.v, for test_tang25k_top.py only. It adds one thing: for each of the five
// pins tang25k_top.v leaves undriven ("high-impedance", written z) until "go", an output that says whether the pin
// is driven at this moment. Verilator shows an undriven pin as 0, which cannot be told from a pin driven low; the
// comparison "!== 1'bz" is how it lets a test ask.
module tang25k_top_tb (
    input  wire clk50,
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
    output wire wdt_kick,
    output wire [1:0] cs_drv_n_driven, adc_cs_n_driven,
    output wire can_tx_driven
);
    wire [1:0] w_cs_drv_n, w_adc_cs_n;
    wire       w_can_tx;
    tang25k_top top (.clk50(clk50), .inh(inh), .inl(inl), .fpga_en(fpga_en), .cs_drv_n(w_cs_drv_n), .nfault(nfault),
        .adc_sclk(adc_sclk), .adc_cs_n(w_adc_cs_n), .adc_mosi(adc_mosi), .adc_miso_a(adc_miso_a), .adc_miso_b(adc_miso_b),
        .enc_a(enc_a), .enc_b(enc_b), .enc_z(enc_z), .trip(trip), .trip_reset(trip_reset),
        .can_rx(can_rx), .sys_ok(sys_ok), .can_tx(w_can_tx), .wdt_kick(wdt_kick));
    assign cs_drv_n = w_cs_drv_n; assign adc_cs_n = w_adc_cs_n; assign can_tx = w_can_tx;
    assign cs_drv_n_driven[0] = (w_cs_drv_n[0] !== 1'bz);
    assign cs_drv_n_driven[1] = (w_cs_drv_n[1] !== 1'bz);
    assign adc_cs_n_driven[0] = (w_adc_cs_n[0] !== 1'bz);
    assign adc_cs_n_driven[1] = (w_adc_cs_n[1] !== 1'bz);
    assign can_tx_driven      = (w_can_tx !== 1'bz);
endmodule
