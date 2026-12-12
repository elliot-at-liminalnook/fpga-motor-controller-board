"""Prove the constant and variable comparator mapping against the original Yosys cells."""
import pathlib, subprocess, shutil, random, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
yosys=shutil.which('yosys') or pathlib.Path.home()/'.local/opt/arch-yosys/usr/bin/yosys'
def prove(work,width,poison=False):
    # Widening, signed bounds of both signs, zero-width extension, extrema.
    constants={0,1,(1<<width)-1,1<<(width-1),max(0,(1<<(width-1))-1),
               random.Random(width).getrandbits(width)}
    checks=[]
    for op in ('<','>','<=','>='):
        for signed in ('','s'):
            x='$signed(x)' if signed else 'x'
            # Free operands may have unequal widths after wreduce.
            # Signed comparisons only apply when both arguments are signed.
            for n in sorted({1,max(width//2,1),width-1,width}):
                part=f"b[{n-1}:0]"
                for y in (part,f"$signed({part})"):
                    checks.extend((x+op+y,y+op+x))
            for number in sorted(constants):
                y=f"{width}'{signed}d{number}"
                checks.extend((x+op+y,y+op+x))
    verilog=f"module gold(input [{width-1}:0] x, b, output [{len(checks)-1}:0] y);assign y={{"+','.join(checks)+"};endmodule"
    (work/'order.v').write_text(verilog)
    js=(ROOT/'cmp.v').read_text()
    if poison:
        bad=js.replace('assign below[0]=','assign below[0]=1 || ')
        assert bad!=js
        js=bad
    (work/'mapping.v').write_text(js)
    ys='''read_verilog order.v
proc
opt -full
wreduce
copy gold gate
techmap -map mapping.v gate
select -assert-none gate/t:$lt gate/t:$gt gate/t:$le gate/t:$ge
select -assert-any gold/t:$lt gold/t:$gt gold/t:$le gold/t:$ge
select -clear
miter -equiv -flatten gold gate equiv
hierarchy -top equiv
opt -full
sat -prove trigger 0 -show-inputs
'''
    r=subprocess.run([yosys,'-p',ys],cwd=work,text=True,capture_output=True)
    match='model found: FAIL' if poison else 'no model found: SUCCESS'
    if r.returncode or match not in r.stdout:
        raise SystemExit(r.stdout[-950:]+r.stderr[-500:])
    return len(checks)
with tempfile.TemporaryDirectory() as td:
    n=sum(prove(pathlib.Path(td),w) for w in (2,3,4,5,6,7,8,10,12,13,14,15,16,17,18,19,20,24,26,32,33,34,36,38,40,44,48))
    print('PASS',n,'comparison expressions for all assignments to both free inputs')
    prove(pathlib.Path(td),16,True)
    print('PASS replacing strict comparisons with inclusive gives a counterexample')
