"""Offline stationary-axis correction study. Never edits either reference fixture."""
import csv,sys,math,subprocess
from pathlib import Path
from itertools import product
from cases import ROOT,check

# The A dual core scales Q15 by 519 counts after min-max injection. At
# zero speed the largest phase compare separation must exceed the blanking
# interval before the first opposite rail overlap. Fractional dither,
# winding resistance and dynamic current affect the actual transition.
SCALE=900*18919//32768
BLANK=25
SHIFTS=(-16,-8,0,8,16)

def ideal(theta):
    phases=[math.sin(theta+k*2*math.pi/3) for k in range(3)]
    return BLANK*32768/(SCALE*(max(phases)-min(phases)))

def table(sector):
    return round(ideal(math.pi/3*(sector+.5)/128))

def ff(angle,variant):
    if variant=='off':return 0
    # Mirror the phase used by the 1024-entry Park sine table.
    word=round(angle*65536/12)%65536
    i=(((word & ~63)*6)&65535)>>9
    return table(min(i,127-i))+int(variant)

def test():
    check(SCALE==519,'dual compare scale')
    core=(ROOT.parent/'fpga/dual/rtl/foc_core2.v').read_text()
    check('HSV       = (HALF * 18919) / 32768' in core and
          'HALF = 900' in core,'compare implementation')
    check('.DEAD(24)' in (ROOT/'rtl/pair.sv').read_text(),'carrier blanking')
    for code in range(1024):
        theta=math.tau*code/1024
        folded=math.remainder(theta,math.pi/3)
        closed=BLANK*32768/(SCALE*math.sqrt(3)*math.cos(folded))
        check(abs(ideal(theta)-closed)<1e-9 and abs(ff(code*12/1024,0)-closed)<3,
              'angle projection')

def grid():
    return product(('off',*SHIFTS),('1','.8','1.2'),range(48))

def sweep(exe,path):
    test()
    with (ROOT/'evidence/early.csv').open() as f:header=next(csv.reader(f))
    with Path(path).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['offset',*header])
        for variant,ratio,j in grid():
            angle=j/4
            cmd=[exe,'1','2',str(ff(angle,variant)),f'{angle:.2f}',ratio]
            rows=subprocess.check_output(cmd,text=True,timeout=10).splitlines()
            check(len(rows)==6,'closed loop')
            for row in csv.reader(rows):
                check(len(row)==len(header),'window fields')
                w.writerow([variant,*row])
            f.flush()

def validate(r,i):
    check(r['profile']=='H' and r['midrail']=='2' and int(r['axis'])==i%2 and
          float(r['command_A'])==(.05,-.05,0)[i//2]*(-1)**i,'input sequence')
    check(all(math.isfinite(float(v)) for k,v in r.items() if k!='profile'),'finite')
    # Window::observe updates the index only for a positive magnitude.
    # A completely zero trace retains index zero.
    empty=all(float(r[k])==0 for k in ('early_peak_A','largest_mean_A','first_ms_A','second_ms_A'))
    check((int(r['peak_cycle'])==0 if empty else 1<=int(r['peak_cycle'])<=40) and
          max(abs(float(r[k])) for k in ('first_ms_A','second_ms_A'))<=
          float(r['largest_mean_A'])<=float(r['early_peak_A']) and
          abs(float(r['cycle_mean_A']))<=float(r['cycle_rms_A'])<=float(r['cycle_peak_A']),
          'window consistency')

def midpoints(original,projected):
    groups={}
    for name,path in [('original',original),('projected',projected)]:
        with Path(path).open() as f:
            rows=list(csv.DictReader(f))
        groups[name]=rows
        for r,(ratio,j,i) in zip(rows,product(('1','.8','1.2'),range(48),range(6)),strict=True):
            check(r['L_ratio']==ratio and float(r['angle'])==(j+.5)/4 and r['ff']=='-2',
                  'interleaved angle')
            validate(r,i)
    summary(groups)

def compare(path):
    test()
    with (ROOT/'evidence/early.csv').open() as f:
        reference=[r for r in csv.DictReader(f) if r['profile']=='H']
    groups={'original':reference}
    with Path(path).open() as f:
        reader=csv.DictReader(f)
        for variant,ratio,j in grid():
            for i in range(6):
                r=next(reader)
                check(r.pop('offset')==str(variant) and r['L_ratio']==ratio and
                      float(r['angle'])==j/4 and int(r['ff'])==ff(j/4,variant),'trial identity')
                validate(r,i)
                groups.setdefault(variant,[]).append(r)
        check(next(reader,None) is None,'extra data')
    summary(groups)

def summary(groups):
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('offset step cases peak_A settled_peak_A first_ms second_ms sampled settled'.split())
    for variant,group in groups.items():
        for i,name in enumerate(('start','reverse','return')):
            rows=[r for j,r in enumerate(group) if j//2%3==i]
            check(len(rows)==288,'coverage')
            def passed(k):
                if i==2:return ''
                return sum(.8<=float(r[k])/float(r['command_A'])<=1.2 for r in rows)
            w.writerow([variant,name,len(rows),max(float(r['early_peak_A']) for r in rows),
                        max(float(r['cycle_peak_A']) for r in rows),
                        *(passed(k) for k in ('first_ms_A','second_ms_A','mean_A','cycle_mean_A'))])

if __name__=='__main__':
    if sys.argv[1]=='--sweep':sweep(*sys.argv[2:])
    elif sys.argv[1]=='--test':test()
    elif sys.argv[1]=='--mid':midpoints(*sys.argv[2:])
    else:compare(sys.argv[1])
