"""Independent whole-robot cost of 24 joints: custom boards, bought moteus, smart actuators, mix.
Run: ../../bin/light python3 -B model.py > results.json
USD. Reads component price tiers from the pinned commit; every other input is in inputs.csv."""
import csv,io,json,math,random,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[3]
PIN='e77d0b55911ec8ecc0bdb2764d9eac2b570b7374'; JOBS=('P','arm','H'); EACH=8
def pinned(p): return subprocess.check_output(['git','-C',str(ROOT),'show',f'{PIN}:{p}'],text=True)
PRICES={}
for f in ('interface-prices','assembly-prices'):
    for r in csv.DictReader(io.StringIO(pinned(f'revc/reference/{f}.csv'))):
        PRICES[r['part']]=sorted((int(k[4:]),float(v)) for k,v in r.items() if k.startswith('USD_') and v)
IN={r['key']:tuple(float(r[k]) for k in ('low','mode','high')) for r in csv.DictReader(open(HERE/'inputs.csv'))}
MODE={k:v[1] for k,v in IN.items()}
def price(part,n):
    t=PRICES[part]; return next((p for q,p in reversed(t) if n>=q),t[0][1])
# Named parts for each job. Same candidate parts as the project's Revision C cards.
shunt={'P':'CSS2H-3920K-3L00F','arm':'CSS2H-3920R-1L00F','H':'CSS2H-3920R-L500F'}
def drive(j):
    d={'STM32G474VET6':1,'INA241A3IDGKR':4,shunt[j]:4,'TCAN1042HGVDRQ1':1,'EEH-ZS1J151V':2 if j=='P' else 6}
    d.update({'EPC2361':6,'LMG1210RVRR':3} if j=='H' else {'LMG2100R044RARR':3}); return d
def supervisor(j,own_meter):
    d={'CSD19532Q5B':{'P':2,'arm':4,'H':8}[j],'MSPM0G3507SPTR':1,'ICE40HX1K-VQ100':1,'TLV3202AIDGKR':3,'TCAN1042HGVDRQ1':1}
    d.update({shunt[j]:3,'INA240A2PWR':3} if j=='P' else {'TMCS1133A1AQDVGR':3})
    if own_meter:
        d['INA241A3IDGKR']=1; d[shunt[j]]=d.get(shunt[j],0)+1; d['EEH-ZS1J151V']=2 if j=='P' else 6
    return d
def add(a,b): return {k:a.get(k,0)+b.get(k,0) for k in a|b}
# unlisted parts USD, area cm2, machine solder joints, hand joints, part types, test minutes
B={'services':(10,10,144,5,13,2),'feedback':(7,9,118,4,13,2),'brake':(6,6,50,2,7,1),'local':(7,12,139,3,16,3),
   'light':(6,13,87,3,10,2),'heavy':(10,23,153,3,13,3),'watch':(6,12,136,2,16,2),'entry':(12,14,86,6,10,2),
   'protection':(4,5,57,0,8,1),'adapter':(5,5,27,4,5,2)}
def card(kind,j):
    br=[] if j=='P' else ['brake']; pw='heavy' if j=='H' else 'light'
    if kind=='custom_full': return add(drive(j),supervisor(j,False)),['services','feedback','local',pw,'watch','entry','protection']+br
    if kind=='custom_basic': return drive(j),['services','feedback','local',pw]+br
    if kind=='adapter_full': return supervisor(j,True),['services','feedback','watch','entry','protection','adapter']+br
    if kind=='adapter_basic': return {'MSPM0G3507SPTR':1,'TCAN1042HGVDRQ1':1},['feedback']+br
    if kind=='adapter_smart':
        d=supervisor(j,True); [d.pop(k,None) for k in ('INA240A2PWR','TMCS1133A1AQDVGR','TLV3202AIDGKR')]; d[shunt[j]]=1
        return d,['services','feedback','watch','entry','adapter']+br
def cards(kind,robots,x,jobs=JOBS):
    """Per-robot cost of one card per joint, eight joints per listed job. JLCPCB Standard fees."""
    starts={j:math.ceil(EACH*robots/x['yield']) for j in jobs}; need={}
    for j in jobs:
        for k,q in card(kind,j)[0].items(): need[k]=need.get(k,0)+q*starts[j]
    total=0
    for j in jobs:
        parts,bl=card(kind,j); n=starts[j]; s=[sum(B[b][i] for b in bl) for i in range(6)]
        named=sum(q*price(k,need[k]) for k,q in parts.items())*x['part_scale']
        machine=s[2]+14*sum(parts.values()); each=named+s[0]*x['misc_scale']+.10*s[1]+s[5]*x['test_usd_min']
        each+=max(.48,machine*.0016)+s[3]*.0164+.5
        total+=n*each+math.ceil(n/500)*(25.56+8.21+16.42+1.53*(s[4]+len(parts)))
    return total/robots
def vol(x,k,n): return x[k+'_1'] if n<40 else x[k+'_vol']
def recurring(opt,level,n,x):
    """opt custom|moteus|smart|mix ; level basic|full. Returns itemised USD per robot, same mechanical boundary."""
    drives={'custom':JOBS,'moteus':JOBS,'smart':(),'mix':('P',)}[opt]; smart=[j for j in JOBS if j not in drives]; r={}
    if opt=='custom':
        r['cards']=cards('custom_'+level,n,x); r['warranty']=r['cards']*x['warranty_custom']
    elif drives:
        m={'P':'c1','arm':'r4','H':'x1'}; r['drives']=sum(EACH*vol(x,m[j],n*EACH) for j in drives)
        r['adapters']=cards('adapter_'+level,n,x,drives)
    if smart:
        r['actuators']=EACH*sum(x['smart_'+j] for j in smart)*(1+x['import_smart'])
        r['smart_nodes']=cards('adapter_'+('smart' if level=='full' else 'basic'),n,x,smart)
    if 'H' in drives: r['heavy_cooling']=EACH*x['heavy_cooling']
    r['spares']=x['spare_frac']*sum(r.get(k,0) for k in ('cards','drives','adapters','actuators','smart_nodes'))
    f=len(drives)/3
    r['shared']=f*x['shared']+(1-f)*x['shared_smart']; r['install']=x['labor_h']*(f*x['install_h_drive']+(1-f)*x['install_h_smart'])
    elec=sum(r.values()); r['motor_gear_encoder']=EACH*sum(x['motor_'+j]+x['output_encoder'] for j in drives)
    return r,elec,sum(r.values())
def fixed(opt,level,x,free_labour=False):
    rate=0 if free_labour else x['rate']; up=1+2*x['sustain_frac']
    small=dict(x); small['yield']=min(x['yield'],.8)
    if opt=='custom': return x['hours_custom']*rate*up+x['spins_custom']*cards('custom_'+level,1,small)+x['equip_custom']+x['emc_custom']
    h=x['hours_smart' if opt=='smart' else 'hours_basic']; c=x['equip_buy']
    if level=='full':
        h+=x['hours_adapter']; c+=x['spins_adapter']*cards('adapter_full',1,small)+x['emc_adapter']
    return h*rate*up+c
GRID=sorted({round(10**(i/20)) for i in range(0,81)})
def tie(a,b,level,x,free=False,cap=10000):
    """First order size on the grid at which a is no dearer than b over the whole programme."""
    fa,fb=fixed(a,level,x,free),fixed(b,level,x,free)
    for n in GRID:
        if fa+n*recurring(a,level,n,x)[2]<=fb+n*recurring(b,level,n,x)[2]: return n
    return None
def pct(v,q): v=sorted(v); return v[min(len(v)-1,int(q*len(v)))]
def main():
    rng=random.Random(20261221); out={'pin':PIN,'mode':{},'range':{},'break_even':{},'sensitivity':{}}
    OPT=('custom','moteus','smart','mix')
    for lv in ('basic','full'):
        for o in OPT:
            out['mode'][f'{o}/{lv}']={'fixed':round(fixed(o,lv,MODE)),'fixed_free_labour':round(fixed(o,lv,MODE,True)),
              **{f'robots_{n}':{'electronics':round(e),'with_motor_gear':round(t),'items':{k:round(v) for k,v in r.items()}}
                 for n in (1,10,100) for r,e,t in [recurring(o,lv,n,MODE)]}}
    draws=[{k:(rng.triangular(a,c,b) if c>a else b) for k,(a,b,c) in IN.items()} for _ in range(1000)]
    for lv in ('basic','full'):
        for o in OPT:
            e=[recurring(o,lv,10,x) for x in draws]; f=[fixed(o,lv,x) for x in draws]
            out['range'][f'{o}/{lv}/10 robots']={'electronics_p5_p50_p95':[round(pct([i[1] for i in e],q)) for q in (.05,.5,.95)],
              'with_motor_gear_p5_p50_p95':[round(pct([i[2] for i in e],q)) for q in (.05,.5,.95)],'fixed_p5_p50_p95':[round(pct(f,q)) for q in (.05,.5,.95)]}
        for b in ('moteus','smart','mix'):
            for free in (False,True):
                t=[tie('custom',b,lv,x,free) or 10**9 for x in draws[:300]]
                out['break_even'][f'custom vs {b}/{lv}/'+('cash only' if free else 'paid labour')]={'mode':tie('custom',b,lv,MODE,free),
                    'p10_p50_p90':[None if (v:=pct(t,q))==10**9 else v for q in (.1,.5,.9)],'never_by_10000_pct':round(100*sum(v==10**9 for v in t)/len(t))}
    for b in ('moteus','smart'):
        for k,(lo,md,hi) in IN.items():
            if lo==hi: continue
            v=[tie('custom',b,'full',{**MODE,k:z}) for z in (lo,hi)]
            out['sensitivity'][f'{b}/{k}']=v
    out['scenarios']={}
    big=dict(MODE,r4_1=MODE['x1_1'],r4_vol=MODE['x1_vol'])
    sets={'reference':MODE,'x1 instead of r4.11 on the arm':big,'half the custom hours':dict(MODE,hours_custom=1500),
      'cheapest listed actuators, no import cost':dict(MODE,smart_P=20,smart_arm=130,smart_H=225,import_smart=0),
      'dear actuators (AK40-10, AK70-10, AK10-9), no import cost':dict(MODE,smart_P=99.9,smart_arm=398.9,smart_H=798.9,import_smart=0)}
    for name,x in sets.items():
        gap={lv:round(recurring('moteus',lv,100,x)[2]-recurring('custom',lv,100,x)[2]) for lv in ('basic','full')}
        out['scenarios'][name]={'custom_saves_vs_moteus_per_robot_at_100':gap,'robots_to_repay_a_flat_100000':{k:(round(1e5/v) if v>0 else None) for k,v in gap.items()},
          'smart_electronics_motor_gear_at_10':{lv:round(recurring('smart',lv,10,x)[2]) for lv in ('basic','full')},
          'tie_vs_moteus_full':tie('custom','moteus','full',x),'tie_vs_smart_full':tie('custom','smart','full',x),'tie_vs_moteus_basic':tie('custom','moteus','basic',x)}
    json.dump(out,sys.stdout,indent=1)
if __name__=='__main__': main()
