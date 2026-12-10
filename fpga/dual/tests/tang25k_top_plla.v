`default_nettype none
// A STAND-IN for Gowin's PLLA, for test_tang25k_top.py only. It is not a model of the real PLL: its two outputs,
// CLKOUT0 (the 36 MHz) and LOCK, are whatever the test's main loop (tang25k_top_harness.cpp) writes into clk_r and
// lock_r, at any moment it likes. Every port and parameter tang25k_top.v names is here, so a misspelt one fails
// the build; the values of the parameters are test_cst.py's business, not this file's.
module PLLA #(
    parameter FCLKIN = "100.0", parameter IDIV_SEL = 1, parameter FBDIV_SEL = 1, parameter MDIV_SEL = 8,
    parameter MDIV_FRAC_SEL = 0, parameter ODIV0_SEL = 8, parameter ODIV0_FRAC_SEL = 0,
    parameter CLKOUT0_EN = "TRUE", parameter CLKFB_SEL = "INTERNAL"
) (
    input  wire CLKIN, CLKFB, RESET, PLLPWD, RESET_I, RESET_O,
    input  wire [2:0] PSSEL,
    input  wire PSDIR, PSPULSE, SSCPOL, SSCON,
    input  wire [6:0] SSCMDSEL,
    input  wire [2:0] SSCMDSEL_FRAC,
    input  wire MDCLK,
    input  wire [1:0] MDOPC,
    input  wire MDAINC,
    input  wire [7:0] MDWDI,
    output wire LOCK, CLKOUT0
);
    reg clk_r  /*verilator public_flat_rw*/ = 1'b0;
    reg lock_r /*verilator public_flat_rw*/ = 1'b0;
    assign CLKOUT0 = clk_r;
    assign LOCK = lock_r;
endmodule
