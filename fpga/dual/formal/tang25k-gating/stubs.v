// Black boxes for the formal check of tang25k_top.v. Every output is left undriven;
// the yosys script turns undriven wires into free inputs (setundef -undriven -expose),
// so the solver may choose any value at every step, glitches included.
module PLLA #(parameter FCLKIN="50", parameter IDIV_SEL=1, parameter FBDIV_SEL=1, parameter MDIV_SEL=2,
              parameter MDIV_FRAC_SEL=0, parameter ODIV0_SEL=1, parameter ODIV0_FRAC_SEL=0,
              parameter CLKOUT0_EN="TRUE", parameter CLKFB_SEL="INTERNAL") (
    input wire CLKIN, CLKFB, RESET, PLLPWD, RESET_I, RESET_O,
    input wire [2:0] PSSEL, input wire PSDIR, PSPULSE, SSCPOL, SSCON,
    input wire [6:0] SSCMDSEL, input wire [2:0] SSCMDSEL_FRAC,
    input wire MDCLK, input wire [1:0] MDOPC, input wire MDAINC, input wire [7:0] MDWDI,
    output wire LOCK, CLKOUT0
);
endmodule

module dual_top (
    input  wire clk, hold,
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
    output wire wdt_kick
);
endmodule
