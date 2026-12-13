"""Gain sensitivity for H only. Keep the voltage projection fixed."""
from pathlib import Path
from itertools import product
import math,csv,sys,subprocess,cmath
from cases import ROOT,check
import tuning,projection

GAINS=tuple(product((.75,1,1.25,1.5),(.75,1,1.25,1.5)))
# Keep every pair passing the one-delay linear screen, and the current baseline.
SHORTLIST=((.75,.75),(.75,1),(1,.75),(1,1))
RATIOS=('1','.8','1.2')

def plant():
    data=(ROOT/'rtl/plant.cpp').read_text()
    start=data.index('#ifdef GAIN_TEST')
    end=data.index('#endif',start)
    check(data.count('#ifdef GAIN_TEST')==1,'gain stimulus')
    print(data[:start]+'''#ifdef GAIN_TEST
  assert(std::getenv("TRIAL_P") && std::getenv("TRIAL_I"));
  const int p=std::atoi(std::getenv("TRIAL_P"));
  const int i=std::atoi(std::getenv("TRIAL_I"));
  assert(p>0 && p<=32767 && i>0 && i<=32767);
  m.trial_p=p;m.trial_i=i;
'''+data[end:],end='')

def gains(p,i):
    return math.floor(1285*p+.5),math.floor(1333*i+.5)

def run(exe,path,trial=GAINS,ratios=('1',),shift=0):
    import os
    with (ROOT/'evidence/early.csv').open() as f:header=next(csv.reader(f))
    with open(path,'w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['kp','ki',*header])
        for pair,ratio,j in product(trial,ratios,range(48)):
            p,i=gains(*pair)
            cmd=[exe,'1','2','-2',str(j/4+shift),ratio]
            rows=subprocess.check_output(cmd,text=True,timeout=10,
                       env=dict(os.environ,TRIAL_P=str(p),TRIAL_I=str(i))).splitlines()
            check(len(rows)==6,'response rows')
            for row in csv.reader(rows):
                check(len(row)==len(header),'fields')
                w.writerow([p,i,*row])
            f.flush()

def linear(kp,ki,ratio,bus,delay):
    # Unit step in amperes. No clipping, dead time, sensor poles or extra bias.
    # y[n+1]=a*y[n]+b*u[n-delay], integral includes the current error.
    a=math.exp(-.039/(20000*16e-6*ratio))
    b=(1-a)/.039
    scale=bus*projection.SCALE/(900*80)
    p,i=kp*scale/4096,ki*scale/32768
    def loop(f):
        z=cmath.exp(2j*math.pi*f/20000)
        return (p+i/(1-1/z))*b/(z-a)/z**delay
    def first_below(open_loop):
        lo=1.e-6
        def above(f):
            x=loop(f)
            return abs(x)>1 if open_loop else abs(x/(1+x))>1/math.sqrt(2)
        for j in range(1,1001):
            hi=10*j
            if not above(hi):break
            lo=hi
        else:raise AssertionError('no crossing')
        for _ in range(32):
            mid=(lo+hi)/2
            if above(mid):lo=mid
            else:hi=mid
        return (lo+hi)/2
    fc=first_below(True)
    bw=first_below(False)
    margin=180+math.degrees(cmath.phase(loop(fc)))
    if margin>180:margin-=360
    pending=[0.]*delay
    v=integral=peak=0.
    for j in range(500):
        error=1-v
        integral+=i*error
        pending.append(p*error+integral)
        v=a*v+b*pending.pop(0)
        if j==delay:check(abs(v-b*(p+i))<1.e-12,'initial response')
        peak=max(peak,v)
    check(abs(abs(loop(fc))-1)<1e-9 and abs(abs(loop(bw)/(1+loop(bw)))-1/math.sqrt(2))<1e-9,
          'frequency solution')
    return fc,bw,margin,100*(peak-1),abs(v-1)

def screen():
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('kp ki L_ratio bus delay crossover_Hz bandwidth_Hz phase_deg overshoot_pct residual pass_model'.split())
    for pair,r,bus,d in product(GAINS,(.8,1,1.2),(48,50.4),(1,2)):
        p,i=gains(*pair)
        result=linear(p,i,r,bus,d)
        fc,bw,pm,over,res=result
        w.writerow([p,i,r,bus,d,*(f'{x:.8g}' for x in result),int(bw>=1000 and pm>=45 and over<=15 and res<1e-6)])

def compare(path,trial=GAINS,ratios=('1',),shift=0):
    ref='mid-projected.csv' if shift else 'projected.csv'
    with (ROOT/'evidence'/ref).open() as f:
        old={(r['L_ratio'],float(r['angle']),r['axis'],r['command_A']):r for r in csv.DictReader(f)}
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('kp ki L_ratio active first_ms second_ms sampled settled early_A peak_A zero_A'.split())
    with Path(path).open() as f:
        reader=csv.DictReader(f)
        for pair,ratio in product(trial,ratios):
            p,i=gains(*pair)
            rows=[]
            for j,k in product(range(48),range(6)):
                r=next(reader)
                check(int(r.pop('kp'))==p and int(r.pop('ki'))==i and r['L_ratio']==ratio
                      and float(r['angle'])==j/4+shift and r['ff']=='-2','gain identity')
                projection.validate(r,k)
                if (p,i)==(1285,1333):
                    source=old[ratio,float(r['angle']),r['axis'],r['command_A']]
                    check(all(r[x]==source[x] for x in r if x!='angle'),'nominal replay')
                rows.append(r)
            active=[r for r in rows if float(r['command_A'])]
            check(len(active)==192,'signed commands')
            def score(key):
                return sum(.8<=float(x[key])/float(x['command_A'])<=1.2 for x in active)
            w.writerow([p,i,ratio,len(active),*(score(k) for k in
                       ('first_ms_A','second_ms_A','mean_A','cycle_mean_A')),
                       max(float(x['early_peak_A']) for x in active),
                       max(float(x['cycle_peak_A']) for x in active),
                       max(float(x['early_peak_A']) for x in rows if not float(x['command_A']))])
        check(next(reader,None) is None,'extra trials')

if __name__=='__main__':
    if sys.argv[1:] == ['--plant']:plant()
    elif sys.argv[1]=='--pair':print(tuning.fixture(sys.argv[2]),end='')
    elif sys.argv[1]=='--run':run(*sys.argv[2:])
    elif sys.argv[1]=='--linear':screen()
    elif sys.argv[1]=='--repeat':
        for name,shift in [('grid',0),('mid',.125)]:
            run(sys.argv[2],name+'.csv',SHORTLIST,RATIOS,shift)
    elif sys.argv[1]=='--grid':compare(sys.argv[2],SHORTLIST,RATIOS)
    elif sys.argv[1]=='--mid':compare(sys.argv[2],SHORTLIST,RATIOS,.125)
    else:compare(sys.argv[1])
