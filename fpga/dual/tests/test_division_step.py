#!/usr/bin/env python3
"""Prove the invariant of motor identification's restoring divider in Yosys."""
from pathlib import Path
import shutil
import subprocess
import tempfile

RTL = Path(__file__).resolve().parents[1] / "rtl/identify.v"
YOSYS = shutil.which("yosys") or Path.home() / ".local/opt/arch-yosys/usr/bin/yosys"
# Use the actual sequential logic. Stub the inputs from the rest of
# the sequencer. Compare the next state against wide unsigned arithmetic.
text = RTL.read_text()
logic = text[text.index("    // The high end of quo"):text.index("    reg signed [15:0] va, vb")]
harness = """module proof(input clk, input [31:0] den, input [47:0] num_in, input div_go,
    output valid, output correct);
    reg [47:0] quo;
    reg [31:0] rem;
    reg [5:0] bit_n;
    reg div_busy;
""" + logic + """
    assign valid = div_go || (div_busy && bit_n>=1 && bit_n<=48 && (den==0 || rem<den));
    wire [48:0] wide = {16'b0,rem,quo[47]};
    wire take = wide >= den;
    reg [48:0] expected;
    reg [47:0] shifted;
    reg [5:0] left;
    reg busy;
    reg [31:0] divisor;
    always @(posedge clk) begin
        expected <= div_go ? 0 : take ? wide - den : wide;
        shifted <= div_go ? num_in : {quo[46:0],take};
        divisor <= den;
        left <= div_go ? 48 : bit_n - 1;
        busy <= div_go || bit_n!=1;
    end
    // The zero divisor always emits ones and its remainder is unused.
    assign correct = shifted==quo && busy==div_busy && left==bit_n &&
                     (divisor==0 || (expected==rem && rem<divisor));
endmodule
"""


def prove(work, source, expected):
    (work/"proof.v").write_text(source)
    cmd = ("read_verilog proof.v; prep -top proof; "
           "sat -seq 2 -set-at 1 valid 1 -prove correct 1 -prove-skip 1 -show-ports")
    run = subprocess.run([YOSYS, "-p", cmd], cwd=work, capture_output=True, text=True)
    if run.returncode or expected not in run.stdout:
        raise SystemExit(run.stderr + run.stdout[-1200:])


with tempfile.TemporaryDirectory() as tmp:
    prove(Path(tmp), harness, "no model found: SUCCESS")
    print("PASS divider load and all valid 48/32 steps, including denominator zero")
    prove(Path(tmp), harness.replace("!difference[33]", "!difference[32]"), "model found: FAIL")
    print("PASS losing the borrow bit gives a counterexample")
