"""Compare public data and the synthetic joint tasks. No controller firmware runs here."""
import csv
import json
import math
from .held import HERE,ROOT,EVIDENCE,digest,canonical,need
from .baseline import rounded,tab,save
from .tools.reference import OUT,PIN,REV

BOOK=HERE/'reference/catalog.csv'
DEVICE=json.loads(OUT.read_text())
M=DEVICE['devices']
PROFILES=ROOT/'revb/profiles.json'
PROF=json.loads(PROFILES.read_text())
PRICES={r['product']:r for r in csv.DictReader(BOOK.read_text().splitlines())}


def unit(product,n):
    """Use only stated breaks. Return the listed currency with the value."""
    need(type(n) is int and n>=1,'Specify unit count')
    r=PRICES[product]
    for threshold in (100,40,10,1):
        k='price_'+str(threshold)
        if n>=threshold and r[k]:
            return r['currency'],float(r[k])
    raise ValueError(product+' missing price')


def bracket(values,x):
    domain=sorted(set(values))
    need(domain[0]<=x<=domain[-1],'Outside source data range')
    lo=max(y for y in domain if y<=x)
    hi=min(y for y in domain if y>=x)
    if lo==hi:
        return [(lo,1.)]
    return [(lo,(hi-x)/(hi-lo)),(hi,(x-lo)/(hi-lo))]


def quadratic(model,volts,hz):
    """Independent reconstruction from zero, half and full current loss."""
    m=M[model]
    table={(f,v):data for f,v,*data in m['loss_points']}
    step=m['grid_current_A']*.5
    vals=[0.,0.,0.]
    for f,w in bracket([k[0] for k in table],hz):
        for v,z in bracket([k[1] for k in table],volts):
            for i,l in enumerate(table[f,v]):
                vals[i]+=l*w*z
    y0,y1,y2=vals
    a=(y0+y2-2*y1)/(2*step**2)
    b=(y1-y0)/step-a*step
    need(a>0. and b>=-1e-12,'Unexpected loss shape')
    return a,b,y0


def loss_w(model,volts,hz,amps):
    a,b,c=quadratic(model,volts,hz)
    return a*amps**2+b*abs(amps)+c


def power_limit(model,volts,hz):
    m=M[model]
    x=min(1.,max(0.,(volts-m['V_l'])/(m['V_h']-m['V_l'])))
    return hz/30000.*((1.-x)*m['P_l_W']+x*m['P_h_W'])


def motor_output(p,amps,speed):
    # Sinusoidal operating point with i_d=0, no iron loss or harness.
    angular=speed*p['gear']
    rotor_power=p['kt']*amps*angular
    winding=1.5*p['R']*amps**2
    vq=p['R']*amps+(2./3.)*p['kt']*angular
    vd=-7.*angular*p['L']*amps
    return rotor_power,winding,math.hypot(vd,vq)


def screen(model,job,volts,hz,cooling,ambient=40.):
    m=M[model]
    p=PROF[job]
    nominal,peak=p['continuous'],p['peak']
    speed=p['speed']
    r,c,fan=m['cooling'][cooling]
    a,b,z=quadratic(model,volts,hz)
    j=loss_w(model,volts,hz,nominal)
    h=loss_w(model,volts,hz,peak)
    theta=m['maxTemp']-ambient
    ceiling=theta/r
    heat_max=0. if ceiling<z else (-b+math.sqrt(b*b+4*a*(ceiling-z)))/(2*a)
    shaft,winding,v=motor_output(p,nominal,speed)
    boost,b_winding,b_v=motor_output(p,peak,speed)
    power=power_limit(model,volts,hz)
    rpm_gate=(power-b_winding)/(p['kt']*peak*p['gear'])
    # Ideal centered modulation with 0.60 us minimum slots at each half-cycle.
    available=volts/math.sqrt(3)*(1.-2.4e-6*hz)
    electrical=shaft+winding
    supply=electrical+j+fan
    full=boost+b_winding
    steady=ambient+j*r
    # Temperature state under a pulse from continuous-load equilibrium.
    after=steady+(h-j)*r*(-math.expm1(-.2/(r*c)))
    return rounded(dict(model=model,job=job,V=volts,Hz=hz,cooling=cooling,ambient_C=ambient,
        requested_A=nominal,boost_A=peak,shaft_W=shaft,winding_W=winding,drive_W=j,fan_W=fan,
        dc_A=supply/volts,drive_eff_pct=100*electrical/supply,
        shaft_eff_pct=100*shaft/supply,peak_power_W=full,transfer_cap_W=power,
        req_V_peak=b_v,ideal_available_V=available,
        max_speed_at_peak_rad_s=max(0.,rpm_gate),power_only_min_Hz=full*hz/power,
        power_margin_W=power-full,board_model_C=steady,model_limit_C=m['maxTemp'],
        max_K_per_W=theta/j,margin_C=m['maxTemp']-steady,model_only_ceiling_A=heat_max,
        boost_drive_W=h,end_200ms_board_C=after,
        bus_margin_V=m['maxVoltage']-volts,
        continuous_screen='exceeds' if max(steady-m['maxTemp'],nominal-m['maxCurrent'],
                               electrical-power,v-available,volts-m['maxVoltage'])>0 else 'candidate only',
        pulse_from_steady_screen='exceeds' if max(full-power,peak-m['maxCurrent'],b_v-available,
                               volts-m['maxVoltage'],after-m['maxTemp'])>0 else 'candidate only'))


def rows():
    for model,job,voltages,rates in (
        ('c1','P',[24,36,48],[15000,30000]),
        ('c1','arm',[24,36,48],[30000]),
        ('n1','arm',[24,36,48],[15000,20000]),
        ('x1','arm',[24,36,48],[15000,20000]),
        ('n1','H',[24,33.6,36,42,48,50.4],[15000,20000,24000,30000]),
        ('x1','H',[24,29.6,33.6,36,42,48,50.4],[15000,20000,24000,30000])):
        for v in voltages:
            for f in rates:
                for air in (25.,40.):
                    for cool in M[model]['cooling']:
                        yield screen(model,job,v,f,cool,air)


def basket(counts,sets=1):
    """Per-robot kit cost and mass for the count of identical robots in one order."""
    need(type(sets) is int and sets>0 and counts,'One or more robots required')
    usd=grams=0.
    for product,n in counts.items():
        need(type(n) is int and n>0,'Positive quantities required')
        currency,value=unit(product,n*sets)
        need(currency=='USD','No conversion rate for '+currency)
        mass=PRICES[product]['base_g']
        need(mass!='','Missing mass for '+product)
        usd+=n*value
        grams+=n*float(mass)
    return dict(usd=usd,grams=round(grams,4))


def mix(n,arm='x1',sets=1):
    need(arm in ('n1','x1'),'Arm choice')
    counts={'moteus-c1':n,'moteus-x1':n,'x1-12V-fan':n}
    if arm=='n1':
        counts.update({'moteus-n1':n,'n1-5V-fan':n})
    else:
        counts['moteus-x1']+=n
    return basket(counts,sets)


def validate():
    need(DEVICE['commit']==REV and DEVICE['hashes']['docs/mpat.html']==PIN and
         digest(OUT.parent/'LICENSE')==DEVICE['hashes']['LICENSE'],'Pinned reference')
    for model,m in M.items():
        for hz,v,*sample in m['loss_points']:
            for ix,y in enumerate(sample):
                need(abs(loss_w(model,v,hz,ix*m['grid_current_A']/2)-y)<1.e-9,
                     'Grid reconstruction')
    need(abs(loss_w('x1',48,15000,30)-14.491)<1.e-9,'30 A high bus hand check')
    need(abs(loss_w('n1',48,20000,30)-18.226)<1.e-9,'n1 hand check')
    need(abs(loss_w('c1',24,30000,2)-1.404)<1.e-9,'P hand check')
    need(power_limit('x1',48,15000)==500 and power_limit('x1',40,15000)==750,'Derating')
    need(abs(sum(motor_output(PROF['H'],60.,12.)[:2])-671.4)<1e-8,'Motor power')
    need(unit('moteus-x1',9)==('USD',175) and unit('moteus-x1',10)==('USD',165) and
         unit('moteus-x1',100)==('USD',155) and unit('VESC-6-MkVI',1)==('GBP',185),'Catalog')


def verify(record=False):
    validate()
    result=list(rows())
    save(EVIDENCE/'commercial.csv',tab(result),record)
    info=dict(inputs={p.name:digest(p) for p in (BOOK,OUT,HERE/'commercial.py',PROFILES)},
              rows=len(result),equal_mix={str(3*n):{arm:mix(n,arm) for arm in ('n1','x1')} for n in (8,16)},
              reviewed='2026-12-14',commit=REV,
              scope='Controller board-temperature and electrical power screens only. Junction and duty open.')
    save(EVIDENCE/'commercial.json',canonical(info),record)
    print(len(result),'public model screens, no qualification')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
