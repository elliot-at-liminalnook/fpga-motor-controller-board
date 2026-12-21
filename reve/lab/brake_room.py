"""First possible response after charge acceptance disappears.

A filter cannot warn in time if a ceiling is reached before even its
step response would reach the alarm. The simulated winding supplies
constant terminal power. No extra voltage from wiring, magnetics or
capacitor impedance. Positive results cannot establish protection.
"""
import argparse
from hashlib import sha256
import json
import math

from .records import ROOT, EVIDENCE, check, compare, csv_text, receipt
from .buy import power, H, PROFILES, CATALOG, catalog
from revc.buyer_interface import inputs as read_public, firmware as check_public, FAMILY
from revc.tools.reference import REV

CONFIG = EVIDENCE/'brake-config.json'
PRIOR = ROOT/'revc/evidence/buyer-interface.json'
NAMES = ('bldc_servo.cc','bldc_servo_control.h','moteus_hw.cc','bldc_servo_structs.h')


def public_inputs(record=False):
    text = read_public()
    check_public(text)
    files = {key:text['fw/'+key] for key in NAMES}
    old = json.loads(PRIOR.read_text())['inputs']
    for name,body in files.items():
        check(sha256(body.encode()).hexdigest()==old['fw/'+name], name)
    parts = files['bldc_servo_structs.h']
    regs = files['bldc_servo_control.h']
    init = files['bldc_servo.cc']
    pins = files['moteus_hw.cc']
    check('1000.0f' in regs.split('fast_bus_v_filter_ = ExponentialFilter(pwm_rate_hz,')[1][:20]
          and 'alpha_(cutoff_hz / rate_hz)' in regs and 'status_.filt_1ms_bus_V - flux_brake_min_voltage_' in regs
          and 'status_.bus_V > self().config_.max_voltage' in regs
          and 'config_.max_voltage - config_.flux_brake_margin_voltage' in init
          and 'InitControlFilters(rate_config_.pwm_rate_hz)' in init
          and 'max_regen_power_W = std::numeric_limits<float>::quiet_NaN()' in parts
          and '(g_measured_hw_family == 4) ? 2.5f :' in parts
          and '3.0f;' in parts.split('float flux_brake_margin_voltage =')[1][:80]
          and 'flux_brake_resistance_ohm = 0.025f;' in parts,'changed brake model')
    fields = {}
    for name, v in (('n1',56), ('c1',54), ('x1',56)):
        family, rate, *_ = FAMILY[name]
        check(f'fv.family == {family}) {{\n      // moteus-{name}' in pins, name)
        check(f'g_measured_hw_family == {family} ? {v}.0f' in parts.split(
            'float max_voltage =')[1].split('invalid_float')[0],name)
        fields[name] = dict(family=family, voltage_setting_V=v, pwm_Hz=rate,
                    feedback_V=v-3, hardware_ceiling_V=catalog()[name]['ceiling_V'])
    facts = dict(study_commit=REV, project='mjbots/moteus, Apache-2.0, source inspection',
                 files={key:old['fw/'+key] for key in NAMES}, defaults=fields,
                 note='Initialization expressions only. Shipped configuration unknown.')
    from .records import canonical
    compare(CONFIG,canonical(facts),record)


def filter_bound(start, end, trigger, hz):
    """First positive sample count if the entire interval were at the ceiling."""
    check(0 < start < trigger < end and hz>1000, 'step assumptions')
    return math.floor(math.log((end-trigger)/(end-start))/math.log1p(-1000/hz))+1


def voltage(start, power_W, cap_uF, us):
    check(cap_uF>0 and us>=0 and power_W>0 and start>0,'charging')
    return math.sqrt(start*start+2*power_W*us/cap_uF)


def last_sample(start, end, watts, uF, hz, phase):
    """Greatest filtered value by the time the rail reaches end."""
    check(0 < phase <= 1 and 0 < start < end and hz >= 15000 and min(watts,uF)>0,
          'phase, voltage or rate')
    alpha = 1000/hz
    dt = 1e6/hz
    max_us = .5*uF*(end*end-start*start)/watts
    n = max(0, math.floor(max_us/dt-phase)+1)
    f = start
    for i in range(n):
        v = voltage(start, watts, uF, (i+phase)*dt)
        f += alpha*(v-f)
    return n, f


def most_favorable(start,end,watts,uF,hz):
    """Align the last reading with the instant the rail reaches end.

    For increasing input this maximizes the entire sequence counting
    backwards from its last sample, over all possible sample phases.
    """
    check(0 < start < end and hz >= 15000 and min(watts,uF)>0, 'voltage, rate or power')
    period = 1e6/hz
    dt = .5*uF*(end*end-start*start)/watts
    k = math.ceil(dt/period)
    alpha = 1000/hz
    filt = start+sum(alpha*(1-alpha)**i*(
        voltage(start,watts,uF,max(0,dt-i*period))-start) for i in range(k))
    return k,filt


def required_cap(v0,max_v,power_W,hz,on):
    """Infimum of effective capacitance just for the filtered estimate to reach on."""
    a,b = 0., 100000.
    def possible(c):
        return most_favorable(v0,max_v,power_W,c,hz)[1] > on
    check(v0 < on < max_v and possible(b), 'threshold outside search')
    for _ in range(40):
        m = (a+b)*.5
        if possible(m):
            b = m
        else:
            a = m
    return b


def trials(settings):
    for name in ('n1','x1'):
        config=settings[name]
        on, vhi, hz = config['feedback_V'], config['hardware_ceiling_V'],config['pwm_Hz']
        for cells in (8,9,10,12):
            start = round(4.2*cells,5)
            cutoff = filter_bound(start,vhi,on,hz)
            for watts in (25.,100., round(-power(-60),6),500.4):
                needed = required_cap(start,vhi,watts,hz,on)
                for u in (100.,470.,1000.,4700.):
                    duration = .5*u*(vhi**2-start**2)/watts
                    n,f = most_favorable(start,vhi,watts,u,hz)
                    # For all 32 phases, check sampled recurrence against a
                    # separately summed convolution at its own last value.
                    tests = []
                    for p in range(1,33):
                        k,z = last_sample(start,vhi,watts,u,hz,p/32)
                        check(k<=n and z<=f+1e-9, 'phase bound')
                        if k:
                            t = (k-1+p/32)*1e6/hz
                            end = voltage(start,watts,u,t)
                            _,ref = most_favorable(start,end,watts,u,hz)
                            check(abs(z-ref)<1e-9,'convolution')
                        tests.append(z>on)
                    if n < cutoff:
                        check(f<on+1e-9,'step bound')
                    check((f>on) == (u>needed), 'inverse bound')
                    yield dict(profile=name, cells=cells, start_V=start, ceiling_V=vhi,
                               feedback_V=on, sample_Hz=hz, input_W=watts, assumed_uF=u,
                               time_to_ceiling_us=round(duration,3), samples_at_most=n,
                               samples_needed_step=cutoff, filtered_best_V=round(f,5),
                               warning_possible=int(f>on), warning_phases_of_32=sum(tests),
                               lower_bound_uF=round(needed,3))


def run(record=False,local=False):
    if local or record:
        public_inputs(record)
    settings=json.loads(CONFIG.read_text())['defaults']
    for product, item in settings.items():
        check(item['hardware_ceiling_V']==catalog()[product]['ceiling_V'],product)
    rows=list(trials(settings))
    check(len(rows)==128,'sweep')
    file=EVIDENCE/'brake-time.csv'
    compare(file,csv_text(rows),record)
    r=H['R']
    iq, rotation = H['peak'], H['gear']*H['speed']
    gross = iq*H['kt']*rotation
    total = math.sqrt(gross/(1.5*r))
    result=dict(ideal_rotor_W=round(gross,6), ideal_needed_vector_A=total,
                fast_injection_d_A=math.sqrt(total**2-iq**2),
                at_72A_vector_remaining_W=gross-1.5*r*72**2,
                at_40A_d_remaining_W=gross-1.5*r*(40**2+iq**2),
                no_warning=sum(not r['warning_possible'] for r in rows),
                cases=len(rows), note='Upper bound on the reading before a limit, not a protection test.')
    receipt('brake-room',[__file__,PROFILES,CATALOG,'reve/lab/buy.py',CONFIG,PRIOR,
                         'revc/buyer_interface.py'],result,record,[file])
    print(result)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    args=ap.parse_args()
    run(args.record,args.local)
