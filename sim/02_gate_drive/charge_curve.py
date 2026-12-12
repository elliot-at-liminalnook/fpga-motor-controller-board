"""Charge-conserving two-terminal approximation of IPB027N10N5, diagram 11."""
import tempfile
from pathlib import Path
import subprocess
import numpy as np

# Approximate readings, V and nF. Clamp differential C at both ends.
V=np.array([0.,2.,4.,10.,20.,32.,40.,50.,65.,80.])
OSS=np.array([7.,5.1,4.5,3.8,2.95,2.32,1.79,1.21,1.,.9])
RSS=np.array([1.8,.95,.74,.5,.29,.135,.075,.053,.04,.036])


def q(x,c):
    """Independent trapezoidal integral in nC, including constant tails."""
    a,b=sorted((0.,x))
    knots=np.r_[a,V[(V>a)&(V<b)],b]
    return np.sign(x)*np.trapezoid(np.interp(knots,V,c),knots)


def capacitor(name,p,n,c):
    # Integrate the sum of truncated ramps. A ramp contributes a pair
    # of quadratic hinges to Q, with no discontinuities in charge or C.
    x=f'v({p},{n})' if n!='0' else f'v({p})'
    slopes=np.diff(c)/np.diff(V)
    terms=[f'{c[0]:.12g}*{x}']
    for v,k in zip(V,np.diff(np.r_[0.,slopes,0.])/2):
        t=f'max(0,({x}-{v:g}))'
        terms.append(f'{k:+.12g}*{t}*{t}')
    return f"{name} {p} {n} Q='1e-9*("+''.join(terms)+")'"


def replace(deck):
    caps={'Cgd1':('d1','ghi',RSS),'Cgd2':('ph','gli',RSS),
          'Cds1':('d1','ph',OSS-RSS),'Cds2':('ph','0',OSS-RSS)}
    lines=[]
    for line in deck.splitlines():
        name=line.split()[0] if line.strip() else ''
        if name in caps:
            line=capacitor(name,*caps.pop(name))
        lines.append(line)
    assert not caps
    return '\n'.join(lines)+'\n'


def verify():
    qo=q(50,OSS)
    qg=q(50-4.6,RSS)-q(-4.6,RSS)
    print(f'Qoss at 50 V {qo:.3f} nC, Qgd plateau sweep {qg:.3f} nC')
    assert abs(qo/142-1)<.02 and abs(qg/23-1)<.06
    for c in [RSS,OSS-RSS]:
        # Drive beyond the plotted range in both directions at 1 V/ns.
        net="""* ramp test
Vsrc d 0 pwl(0 -10 130n 120 260n -10)
"""+capacitor('Cq','d','0',c)+"""
.tran .05n 260n 0 .05n
.control
run
set wr_singlescale
wrdata ramp.dat v(d) i(Vsrc)
.endc
.end
"""
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp,'test.cir').write_text(net)
            proc=subprocess.run(['ngspice','-b','test.cir'],cwd=tmp,text=True,capture_output=True,timeout=10)
            assert not proc.returncode,proc.stderr
            t,v,i=np.loadtxt(Path(tmp,'ramp.dat'),unpack=True)
        assert t[-1]>=259.999e-9
        for start,end in [(0,130e-9),(130e-9,260e-9)]:
            keep=(t>=start)&(t<=end)
            charge=-np.trapezoid(i[keep],t[keep])*1e9
            theory=q(v[keep][-1],c)-q(v[keep][0],c)
            print(f'{charge:.4f} nC vs {theory:.4f} nC')
            assert abs(charge/theory-1)<.005


if __name__=='__main__':
    verify()
