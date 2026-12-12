"""All inputs to the final arithmetic, independently of the multiplier schedule."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

RTL=Path(__file__).resolve().parents[1]/'rtl/motion.v'
YOSYS=shutil.which('yosys') or Path.home()/'.local/opt/arch-yosys/usr/bin/yosys'


def model():
    s=RTL.read_text()
    def function(name):
        return re.search(r'function signed \[\d+:0\] '+name+r'\(.*?endfunction',s,re.S)[0]
    def expression(name):
        reset,update = re.findall(r'\b'+name+r' <= ([^;]+);',s)
        assert reset=='0' and update!='0'
        return update
    finish=s[s.index('wire signed [17:0] i_next'):s.index('    always @(*) begin')]
    return f"""
    module check(input signed [35:0] up, prod, ui,
                 input signed [15:0] previous, limit,
                 input signed [19:0] err, input position, output wrong);
        {function('sat17')}
        {function('clamp')}
        wire [1:0] mode_u=position ? 2 : 1;
        wire signed [15:0] lim={s.split('wire signed [15:0] lim = ')[1].split(';')[0]};
        wire signed [31:0] p_full={expression('p_full').replace('prod','up')};
        wire signed [35:0] pd={s.split('wire signed [35:0] pd = ')[1].split(';')[0]};
        wire signed [16:0] p_term={expression('p_term')};
        wire signed [16:0] i_inc={expression('i_inc').replace('prod','ui')};
        {finish}
        // Reference uses wide signed comparisons and additions throughout.
        wire signed [39:0] p=up>>>4, d=prod>>>4, di=ui>>>8;
        wire signed [39:0] bound=lim, old=previous;
        wire signed [39:0] total=p+old, next_i=old+di;
        wire stop=(total>bound && err>0)||(total < -bound && err<0);
        wire signed [39:0] acc=stop ? old : next_i>bound ? bound :
                                    next_i < -bound ? -bound : next_i;
        wire signed [39:0] cmd=position ? p-d : p+acc;
        wire signed [39:0] ref_out=cmd>bound ? bound : cmd < -bound ? -bound : cmd;
        // Previous integral is either reset or clamped by a prior limit.
        assign wrong=previous!=16'h8000 &&
           (ref_out!=bounded || (!position && (stop!=stuck || acc!=integral)));
    endmodule
    """


def prove(src,poison):
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp,'check.v').write_text(src)
        script='read_verilog -sv check.v; prep -top check; sat -prove wrong 0 -show-inputs'
        run=subprocess.run([YOSYS,'-p',script],cwd=tmp,capture_output=True,text=True,timeout=90)
        expect='model found: FAIL' if poison else 'no model found: SUCCESS'
        if run.returncode or expect not in run.stdout:
            raise SystemExit(run.stdout[-1800:]+run.stderr[-500:])


if __name__=='__main__':
    source=model()
    prove(source,False)
    print('PASS speed and position outputs, anti-windup and integral against 40-bit reference')
    bad=source.replace("17'h0ffff","17'h07fff")
    assert source!=bad
    prove(bad,True)
    print('PASS narrower positive saturation gives a counterexample')
