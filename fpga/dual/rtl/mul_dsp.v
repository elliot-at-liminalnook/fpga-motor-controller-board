`default_nettype none
// ONE MULTIPLIER, IN ONE OF THE FPGA'S OWN MULTIPLIER BLOCKS (2026-12-10).   p = a x b, both signed, two clocks later.
//
// WHY. The GW5A-25 has 28 blocks made for multiplying ("DSP" blocks: DS1103-1.1.1E, table 1-1). yosys 0.66 does not
// use them for this family, so every "*" in the design was built from the FPGA's ordinary logic cells, and the design
// did not fit: nextpnr could not place it (fpga/dual/build.py, 2026-12-10). This module asks for a block by name.
//
// THE TIMING, the same in simulation and on the part:
//      clock n      a and b are on the inputs
//      clock n+1    they are in the registers a_r, b_r (ordinary flip-flops, next to the block)
//      clock n+2    their product is in p (ordinary flip-flops again)
// The block itself is used with all of its own registers switched off. Why registers on both sides, in ordinary
// logic: nextpnr 0.11.1 has no figures for how long a signal takes through a multiplier block, so it does not time
// any path into or out of one. With a flip-flop directly before every input and directly after every output, each
// such path is "flip-flop, wire, multiplier, wire, flip-flop" and nothing else, and build.py adds those up itself
// from the routed wire delays.
//
// THE PRIMITIVE: MULTALU27X18, Gowin UG305-1.0.1E "Arora V Digital Signal Processing (DSP) User Guide"
// (docs/datasheets/gowin_ug305e.pdf; pages are the printed ones, "n(88)").
//   - It works out "DOUT = +-(A * B)", or that plus C, plus the last result, plus the block before (p29). Which, is
//     set by the parameters below; here it is A x B alone.
//   - "All operands for arithmetic operation are signed numbers" (p4). A is 27 bits, B 18, DOUT 48 (table 4-5, p31).
//     So a 27-bit by 18-bit signed product, which needs 45 bits, is DOUT[44:0].
//   - Every register is "BYPASS" (table 4-6, p32 to p41: AREG_CLK, BREG_CLK, PREG_CLK, OREG_CLK and the rest;
//     BYPASS is each one's default). CLK, CE and RESET then do nothing; they are wired as Gowin's own example wires
//     them (p44): {0, clk}, {0, on}, {0, off}.
//   - What the adder after the multiplier adds to the product (figure 4-5, p30; table 4-6, p41 to p43):
//       C_SEL = 0      "select 0", not the C input        ACC_SEL = 0   "select PRE_LOAD", not the last result,
//       CASI_SEL = 0   "select 0", not the block before                  and PRE_LOAD = 0
//       ADD_SUB_0 = 0, ADD_SUB_1 = 0   "addition"
//     and none of them switched by a pin while running (DYN_C_SEL, DYN_CASI_SEL, DYN_ACC_SEL, DYN_ADD_SUB_0,
//     DYN_ADD_SUB_1 = "FALSE"). NOTE: yosys's copy of the primitive (cells_xtra_gw5a.v) has C_SEL = 1 as its default,
//     Gowin's table has 0. So nothing is left to a default here: every one of these is written out.
//   - A comes from the A pins (A_SEL = 0, "select A", not the neighbouring block's SIA), and goes to the multiplier
//     as it is (P_SEL = 0, "select INA", not INA +- D). MULT12X12_EN = "FALSE" is "27X18 mode" (p43).
//   - The inputs not used (C, D, SIA, CASI, and the pins ACCSEL, CASISEL, ASEL, PSEL, CSEL, ADDSUB, PADDSUB) are
//     tied to 0, as in Gowin's example (p44).
//
// NOT PROVEN, AND IT CANNOT BE HERE: that the block, set up like this by the open tools, multiplies. There is no
// open simulation model of Gowin's primitive, so the simulations (Verilator) run the plain "a_r * b_r" below, and the
// part runs the block: two different things with the same name. Reading Gowin's guide is all that ties them.
// SO THE DESIGN CHECKS ITSELF ON THE PART, every time it comes out of reset: eight products with known answers go
// through the block before anything else may use it.
//      1 x 1, -1 x 1                         the smallest; the second fails if a sign is lost
//      largest x largest, lowest x lowest    67108863 x 131071, -67108864 x -131072: every bit of both widths
//      largest x lowest, lowest x largest    the two mixed signs at full width
//      0101.. x 0101.. and 1010.. x 1010..   between them every input bit is once 0 and once 1
// "bad" is set if any answer differs from the constant written here, and stays set. "checked" is set when all eight
// have been through. channel_core.v does not let the bridge run unless every multiplier it uses is checked and not
// bad, and says so in its status word (bit 10). Each answer is different from the one before, so a register left
// switched on (answers one clock late) or the last result being added in also fails.
// What the self-check does NOT show: that every one of the 2^45 products is right (eight are tried); that the block
// is fast enough (build.py's sum, from apicula's delay table); anything about a fault that appears later.
// fpga/dual/test_mul_dsp.py plants wrong multipliers in the simulation and sees the refusal.
module mul_dsp (
    input  wire               clk, rst,
    input  wire signed [26:0] a,
    input  wire signed [17:0] b,
    output reg  signed [44:0] p,
    output reg                checked, bad
);
    // The eight: {a, b, a x b}. The products were worked out by hand (Python's whole numbers), not by a tool that
    // will also build the multiplier; test_mul_dsp.py works them out again.
    function [89:0] vec(input [2:0] k);
        case (k)
            3'd0: vec = {27'h0000001, 18'h00001, 45'h000000000001};      //         1 x       1 =              1
            3'd1: vec = {27'h7FFFFFF, 18'h00001, 45'h1FFFFFFFFFFF};      //        -1 x       1 =             -1
            3'd2: vec = {27'h3FFFFFF, 18'h1FFFF, 45'h07FFFBFE0001};      //  67108863 x  131071 =  8796025782273
            3'd3: vec = {27'h4000000, 18'h20000, 45'h080000000000};      // -67108864 x -131072 =  8796093022208
            3'd4: vec = {27'h3FFFFFF, 18'h20000, 45'h180000020000};      //  67108863 x -131072 = -8796092891136
            3'd5: vec = {27'h4000000, 18'h1FFFF, 45'h180004000000};      // -67108864 x  131071 = -8796025913344
            3'd6: vec = {27'h2AAAAAA, 18'h15555, 45'h038E37FF1C72};      //  44739242 x   87381 =  3909359705202
            default: vec = {27'h5555555, 18'h2AAAA, 45'h038E3AAB1C72};   // -44739243 x  -87382 =  3909404531826
        endcase
    endfunction

    reg  signed [26:0] a_r;
    reg  signed [17:0] b_r;
    wire signed [44:0] prod;
    // step k (0 to 7) puts pair k on the registers; its product is in p two clocks later, at step k + 2
    reg  [3:0]  step;
    wire [89:0] put = vec(step[2:0]);
    wire [2:0]  was = step[2:0] - 3'd2;
    wire [89:0] due = vec(was);
    always @(posedge clk) begin
        a_r <= checked ? a : $signed(put[89:63]);
        b_r <= checked ? b : $signed(put[62:45]);
        p   <= prod;
        if (rst) begin step <= 4'd0; checked <= 1'b0; bad <= 1'b0; end
        else if (!checked) begin
            step <= step + 1'b1;
            if (step >= 4'd2 && p != $signed(due[44:0])) bad <= 1'b1;
            if (step == 4'd9) checked <= 1'b1;
        end
    end

`ifdef MUL_DSP_GOWIN
    wire [47:0] dout;
    MULTALU27X18 #(
        .AREG_CLK("BYPASS"), .AREG_CE("CE0"), .AREG_RESET("RESET0"),
        .BREG_CLK("BYPASS"), .BREG_CE("CE0"), .BREG_RESET("RESET0"),
        .DREG_CLK("BYPASS"), .DREG_CE("CE0"), .DREG_RESET("RESET0"),
        .C_IREG_CLK("BYPASS"), .C_IREG_CE("CE0"), .C_IREG_RESET("RESET0"),
        .C_PREG_CLK("BYPASS"), .C_PREG_CE("CE0"), .C_PREG_RESET("RESET0"),
        .PSEL_IREG_CLK("BYPASS"), .PSEL_IREG_CE("CE0"), .PSEL_IREG_RESET("RESET0"),
        .PADDSUB_IREG_CLK("BYPASS"), .PADDSUB_IREG_CE("CE0"), .PADDSUB_IREG_RESET("RESET0"),
        .ADDSUB0_IREG_CLK("BYPASS"), .ADDSUB0_IREG_CE("CE0"), .ADDSUB0_IREG_RESET("RESET0"),
        .ADDSUB1_IREG_CLK("BYPASS"), .ADDSUB1_IREG_CE("CE0"), .ADDSUB1_IREG_RESET("RESET0"),
        .ADDSUB0_PREG_CLK("BYPASS"), .ADDSUB0_PREG_CE("CE0"), .ADDSUB0_PREG_RESET("RESET0"),
        .ADDSUB1_PREG_CLK("BYPASS"), .ADDSUB1_PREG_CE("CE0"), .ADDSUB1_PREG_RESET("RESET0"),
        .CSEL_IREG_CLK("BYPASS"), .CSEL_IREG_CE("CE0"), .CSEL_IREG_RESET("RESET0"),
        .CSEL_PREG_CLK("BYPASS"), .CSEL_PREG_CE("CE0"), .CSEL_PREG_RESET("RESET0"),
        .CASISEL_IREG_CLK("BYPASS"), .CASISEL_IREG_CE("CE0"), .CASISEL_IREG_RESET("RESET0"),
        .CASISEL_PREG_CLK("BYPASS"), .CASISEL_PREG_CE("CE0"), .CASISEL_PREG_RESET("RESET0"),
        .ACCSEL_IREG_CLK("BYPASS"), .ACCSEL_IREG_CE("CE0"), .ACCSEL_IREG_RESET("RESET0"),
        .ACCSEL_PREG_CLK("BYPASS"), .ACCSEL_PREG_CE("CE0"), .ACCSEL_PREG_RESET("RESET0"),
        .PREG_CLK("BYPASS"), .PREG_CE("CE0"), .PREG_RESET("RESET0"),
        .OREG_CLK("BYPASS"), .OREG_CE("CE0"), .OREG_RESET("RESET0"),
        .FB_PREG_EN("FALSE"), .SOA_PREG_EN("FALSE"), .MULT_RESET_MODE("SYNC"), .PRE_LOAD(48'h000000000000),
        .DYN_A_SEL("FALSE"), .A_SEL(1'b0), .DYN_P_SEL("FALSE"), .P_SEL(1'b0), .DYN_P_ADDSUB("FALSE"), .P_ADDSUB(1'b0),
        .DYN_ADD_SUB_0("FALSE"), .ADD_SUB_0(1'b0), .DYN_ADD_SUB_1("FALSE"), .ADD_SUB_1(1'b0),
        .DYN_C_SEL("FALSE"), .C_SEL(1'b0), .DYN_CASI_SEL("FALSE"), .CASI_SEL(1'b0), .DYN_ACC_SEL("FALSE"), .ACC_SEL(1'b0),
        .MULT12X12_EN("FALSE")
    ) dsp (
        .A(a_r), .B(b_r), .C(48'd0), .D(26'd0), .SIA(27'd0), .CASI(48'd0),
        .ACCSEL(1'b0), .CASISEL(1'b0), .ASEL(1'b0), .PSEL(1'b0), .CSEL(1'b0), .ADDSUB(2'b00), .PADDSUB(1'b0),
        .CLK({1'b0, clk}), .CE({1'b0, 1'b1}), .RESET({1'b0, 1'b0}),
        .DOUT(dout), .CASO(), .SOA()
    );
    assign prod = $signed(dout[44:0]);
`else
    // SIMULATION: plain Verilog. "fault" is 0 except when test_mul_dsp.py sets it, to stand for a multiplier block
    // that was set up wrongly:  1 one bit of the answer wrong   2 the operands taken as unsigned
    //                           3 a register left in: answers one clock late   4 the last answer added to each new one
    reg  [2:0] fault = 3'd0;
    reg  signed [44:0] last = 45'sd0;
    wire signed [44:0] right = a_r * b_r;
    wire [44:0] plain = {18'd0, a_r} * {27'd0, b_r};
    always @(posedge clk) last <= right;
    assign prod = (fault == 3'd1) ? right ^ (45'sd1 <<< 30) : (fault == 3'd2) ? $signed(plain) : (fault == 3'd3) ? last
                : (fault == 3'd4) ? right + p : right;
`endif
endmodule
