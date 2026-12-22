"""How many small motors one processor can run, what 16 cost, and what one failure stops. Writes study.json.
Run after measure.py: independent/commercial/bin/light python3 -B independent/commercial/studies/multiaxis/study.py"""
import csv, functools, json, math, pathlib
def table(p):
    with open(p) as f: return list(csv.DictReader(f))
HERE = pathlib.Path(__file__).resolve().parent
F = {r['id']: float(r['value']) for r in table(HERE / 'facts.csv')}
CY = json.loads((HERE / 'cycles.json').read_text())
RATES = (10e3, 16e3, 20e3, 30e3)
SHARE = 0.6            # most of the period the control step may use; the rest is for the bus, supervision and slack. Our choice
ENTRY, PER_MOTOR = 60, 60   # cycles, estimates: interrupt entry, exit and register saving; reading converters and writing timers and sensor bus

def line(d, a=1, b=8):
    """fixed and per-motor cost from the 1- and 8-motor runs"""
    m = (d[str(b)] - d[str(a)]) / (b - a); return d[str(a)] - m, m

def code_costs():
    f1, m1 = line(CY['m4_cycles']['joint step']); f2, m2 = line(CY['m4_cycles']['SimpleFOC loopFOC + move'])
    out = {'joint step': (f1, m1), 'SimpleFOC': (f2, m2), 'Revision E plain': (0, CY['m4_cycles']['Revision E, 2 readings, plain']['1']),
           'Revision E all extras': (0, CY['m4_cycles']['Revision E, 2 readings, all extras']['1']), 'whole moteus step': (0, F['moteus_step'])}
    return out

def motors(clock_mhz, fixed, each, rate, share=SHARE):
    return max(0, int((share * clock_mhz * 1e6 / rate - ENTRY - fixed) // (each + PER_MOTOR)))

def capacity():
    """M33 is given M4 cycles (same instruction count within 3%). M7 likewise, which is cautious: it can start two instructions per cycle."""
    c = {k: v for k, v in code_costs().items() if k != 'SimpleFOC'}; chips = {'STM32G474': F['g4_clock'], 'RP2350, one core': F['rp_clock'], 'STM32H743': F['h7_clock']}
    rows = [dict(chip=k, code=n, kHz=r / 1e3, motors=motors(mhz, *c[n], r)) for k, mhz in chips.items() for n in c for r in RATES]
    rows += [dict(chip='F28P65, one C28x core', code='TI, measured on a real board', kHz=r / 1e3, motors=int(SHARE * 1e6 / r // F['c2_step_us'])) for r in RATES]
    return rows

I2C_BITS = 48         # AS5600 read by the library: start, address, register, restart, address, two bytes, stop, with 9 bits a byte
SPI_BITS, SPI_WAIT = 32, 1.0    # two 16-bit transfers and the 1 us wait in MagneticSensorSPI.cpp
SENSORS = {'I2C at 400 kHz': I2C_BITS / 0.4, 'I2C at 1 MHz': I2C_BITS / 1.0, 'SPI at the library default 1 MHz': SPI_BITS + SPI_WAIT, 'SPI at 10 MHz': SPI_BITS / 10 + SPI_WAIT}
def simplefoc(n=4, clock=None):
    """The unmodified library waits for each angle reading inside its loop. Fastest loop for n motors with nothing else running, and motors that fit 10 kHz."""
    clock = clock or F['g4_clock']; f, m = code_costs()['SimpleFOC']; out = []
    for k, wait in {'maths only, no sensor': 0.0, **SENSORS}.items():
        each = wait + (m + PER_MOTOR) / clock; out.append(dict(sensor=k, wait_us=round(wait, 1), four_motor_loop_kHz=round(1e3 / (n * each + (f + ENTRY) / clock), 1), motors_at_10kHz=max(0, int((SHARE * 100 - (f + ENTRY) / clock) / each))))
    return dict(rows=out, four_motors_at_20kHz_share_of_time=round((ENTRY + f + n * (m + PER_MOTOR)) / (clock * 50), 3))

def sensing(duty=0.9, rate=20e3, settle_us=1.5, readings=3):
    """Low-side sensing sees current only while all three low switches are on. Motors whose readings fit one such window."""
    window = (1 - duty) * 1e6 / rate - settle_us; out = {'window_us': round(window, 3)}
    for k in ('g4', 'h7', 'rp', 'c2'): out[k] = int(int(window / F[k + '_adc_us'] + 1e-9) * F[k + '_adc'] // readings)
    return out

def switching():
    """TI asks for more than 50 kHz with small coreless motors (TIDUFG6B p. 25). 'top duty' still leaves room for one motor's three readings."""
    out = [dict(kHz=r / 1e3, duty=d, **sensing(d, r)) for r in (20e3, 50e3, 64e3) for d in (.9, .8, .6)]
    top = {k: {str(int(r / 1e3)): round(1 - (1.5 + math.ceil(3 / F[k + '_adc']) * F[k + '_adc_us']) * r / 1e6, 2) for r in (20e3, 50e3, 64e3)} for k in ('g4', 'h7', 'rp', 'c2')}
    return dict(rows=out, top_duty=top)

def limits():
    s, r = sensing(), sensing(duty=0.6)
    pins = {'g4': int(F['g4_ain'] // 3), 'rp': int(F['rp_ain'] // 3)}      # three current signals each; other chips not counted
    return [dict(chip=n, by_timers=int(F[k + '_pwm_sets']), by_analog_pins=pins.get(k), by_converters_90pct=s[k], by_converters_60pct=r[k]) for n, k in (('STM32G474', 'g4'), ('STM32H743', 'h7'), ('RP2350B', 'rp'), ('F28P65', 'c2'))] \
        + [dict(chip='ESP32-P4', by_timers=int(F['p4_pwm_sets']), by_analog_pins=4, by_converters_90pct=None, by_converters_60pct=None)]

def costs():
    t = {}
    for r in table(HERE / 'prices.csv'):
        o = t.setdefault(r['option'], [0, 0, 0, 0]); q = int(r['qty']); o[3] += float(r['likely']) * (q if q == 1 else q * 3 // 4)
        for k, c in enumerate(('low', 'likely', 'high')): o[k] += float(r[c]) * int(r['qty'])
    return {k: dict(total=[round(x) for x in v[:3]], per_motor=[round(x / 16, 1) for x in v[:3]], twelve_motors=round(v[3]), includes_motor='servos' in k or 'gearmotors' in k) for k, v in t.items()}

def graph(name):
    return [(float(r['torque_Nm']), float(r['rpm']), float(r['supply_A'])) for r in table(HERE / 'graphs.csv') if r['servo'] == name]
def between(x, pts, i, o):
    """straight line between read points; None outside the graph"""
    p = sorted(pts, key=lambda q: q[i])
    for a, b in zip(p, p[1:]):
        if a[i] <= x <= b[i]: return a[o] + (b[o] - a[o]) * (x - a[i]) / (b[i] - a[i])
NEED_RPM = F['need_speed'] * 60 / (2 * math.pi)
def line_torque(r, rpm=NEED_RPM): return float(r['stall_Nm']) * max(0, 1 - rpm / float(r['rpm']))
def derate():
    """Torque on the maker's graph at the needed speed, over the straight-line guess, for each servo whose graph we read."""
    return {r['servo']: round(between(NEED_RPM, graph(r['graph']), 1, 0) / line_torque(r), 3) for r in table(HERE / 'servos.csv') if r['graph']}

def servos():
    """Each motor against the project's finger job: peak torque while turning at the needed speed, and rated torque.
    With a graph we read it. Without one we ask what share of the straight-line torque is needed, and in how many of the five graphs that share was reached."""
    out = {}; ratios = sorted(derate().values()); peak, cont = F['need_peak'], F['need_cont']
    for r in table(HERE / 'servos.csv'):
        stall, i0, i1 = float(r['stall_Nm']), r['noload_A'], float(r['stall_A']); g = graph(r['graph']) if r['graph'] else None; ln = line_torque(r)
        rated = float(r['rated_Nm']) if r['rated_Nm'] else None
        amp = lambda x: between(x, g, 0, 2) if g else (float(i0) + (i1 - float(i0)) * x / stall if i0 else None)
        ap, ac = amp(peak), amp(cont)
        if g: t = between(NEED_RPM, g, 1, 0); d = dict(basis='maker graph', torque_at_needed_speed=round(t, 2), graph_ends_at=round(g[-1][0], 2), peak='meets' if t >= peak else 'fails')
        else:
            n = sum(x >= peak / ln for x in ratios)
            d = dict(basis='straight line', line_torque=round(ln, 2), torque_if_like_robotis=[round(ln * ratios[0], 2), round(ln * ratios[-1], 2)], share_of_line_needed=round(peak / ln, 2),
                     graphs_reaching_that_share=n, peak='likely' if n == len(ratios) else 'borderline' if n >= 3 else 'unlikely')
        out[r['servo']] = d | dict(rated=rated, continuous='unknown' if rated is None else 'meets' if rated >= cont else 'fails', peak_share_of_stall=round(peak / stall, 2), peak_share_of_weak_unit=round(peak / stall / .9, 2),
                                   amps_at_peak=ap and round(ap, 2), amps_at_continuous=ac and round(ac, 2), torque_command=r['torque_command'], mass_g=r['mass_g'])
    out['XC330-M288']['torque_at_550mA_moving'] = round(between(F['leap_limit'], graph('xc330-m288'), 2, 0), 3)
    return out

def groups(kind, fingers=4, joints=4):
    J = [(f, j) for f in range(fingers) for j in range(joints)]
    if kind == 'one drive per joint': return [[x] for x in J]
    if kind == 'one processor per finger': return [[x for x in J if x[0] == f] for f in range(fingers)]
    if kind == 'pairs inside a finger': return [[(f, j), (f, j + 1)] for f in range(fingers) for j in range(0, joints, 2)]
    if kind == 'one processor per joint position': return [[x for x in J if x[1] == j] for j in range(joints)]
    if kind == 'six per processor in order': return [J[k:k + 6] for k in range(0, len(J), 6)]
    if kind == 'one processor for the hand': return [J]
    raise KeyError(kind)

KINDS = ('one drive per joint', 'pairs inside a finger', 'one processor per finger', 'six per processor in order', 'one processor per joint position', 'one processor for the hand')
def containment():
    out = []
    for k in KINDS:
        g = groups(k); hit = [len({f for f, _ in x}) for x in g]; ks = len(g)
        both = [len({f for f, _ in a + b}) for i, a in enumerate(g) for b in g[i + 1:]]
        out.append(dict(layout=k, processors=ks, joints_lost=max(map(len, g)), fingers_touched=max(hit), whole_fingers_left=4 - max(hit),
                        finger_loss_events_per_processor_failure_rate=sum(hit), share_of_pairs_of_failures_leaving_two_fingers=round(sum(b <= 2 for b in both) / len(both), 3) if both else None))
    return out

DT = 2e-6
def frozen(kind, amps=0.3, poles=1, t_end=0.2, cut=None, action='off', angle=0.0, speed=0.0, gear=None, dt=DT):
    """Processor hangs with its last switch timings still applied, and the object slips away so nothing resists. No friction.
    cut: when a separate circuit acts. action: 'off' opens all switches; 'brake' joins the windings through the low-side switches.
    angle: electrical degrees by which the stuck field is away from the strongest-push position; speed: motor rad/s at the hang.
    angle and speed may be arrays. Returns joint travel in degrees at t_end and the largest travel, one value per entry."""
    import numpy as np
    R, L, J = F['tmotor_r'], F['tmotor_l'], F['tmotor_j']; N = gear or F['tmotor_gear']
    an, w = np.broadcast_arrays(np.radians(np.asarray(angle, float)), np.asarray(speed, float)); w = w.astype(float).copy(); th = np.zeros_like(w); top = np.zeros_like(w); n1 = int(t_end / dt); nc = n1 if cut is None else int(round(cut / dt))
    still = lambda w, *i: np.max(abs(w)) < 1e-3 and all(np.max(abs(x)) < 1e-6 for x in i)      # braked to rest
    if kind == 'brushed':
        k = F['tmotor_t'] / 0.4; i = np.full_like(w, amps); v = R * amps + k * w
        for n in range(n1):
            if n >= nc: v = 0.0
            i = 0 * i if n >= nc and action == 'off' else i + dt * (v - R * i - k * w) / L
            w = w + dt * k * i / J; th = th + dt * w; top = np.maximum(top, abs(th))
            if n % 1000 == 0 and n > nc and still(w, i): break
    else:                                               # brushless: the voltage direction is stuck
        r, l = R / 2, L / 2; lam = F['tmotor_t'] / (0.4 * math.sqrt(2)) / 1.5 / poles; e0 = an; ia, ib = 0 * w, 0 * w + amps
        va, vb = -poles * w * lam * np.sin(e0), r * amps + poles * w * lam * np.cos(e0)      # what the loop was applying at that speed
        for n in range(n1):
            if n >= nc:
                if action == 'off':                      # nothing pushes: the rest is straight coasting
                    top = np.maximum(top, abs(th + w * (n1 - n) * dt)); th = th + w * (n1 - n) * dt; break
                va = vb = 0.0
            e = e0 + poles * th; s, c = np.sin(e), np.cos(e)
            ia = ia + dt * (va - r * ia + poles * w * lam * s) / l; ib = ib + dt * (vb - r * ib - poles * w * lam * c) / l
            w = w + dt * 1.5 * poles * lam * (ib * c - ia * s) / J; th = th + dt * w; top = np.maximum(top, abs(th))
            if n % 1000 == 0 and n > nc and still(w, ia, ib): break
    deg = math.degrees(1) / N; return dict(end_deg=np.round(abs(th) * deg, 2), most_deg=np.round(top * deg, 2))

ANGLES = tuple(range(-180, 180, 15)); GEAR = 100      # 100:1 is the least that turns 2.8 mN.m into the finger job's 0.28 N.m, before gear loss
@functools.lru_cache(None)
def hang():
    """Worst of 24 starting angles, at rest and at the job's 2 rad/s at the joint, on a gear ratio that can do the job."""
    rows = []; w = F['need_speed'] * GEAR
    for kind, p in (('brushless', 1), ('brushless', 7), ('brushed', None)):
        for cut, act in ((None, 'none'), (.001, 'off'), (.001, 'brake'), (.01, 'off'), (.01, 'brake')):
            a = ANGLES if p else (0,); n = len(a)
            m = frozen(kind, poles=p or 1, cut=cut, action=act, gear=GEAR, angle=a * 2, speed=(0.0,) * n + (w,) * n)['most_deg']
            rows.append(dict(motor=kind, pole_pairs=p, acts_after_ms=cut and cut * 1e3, action=act, from_rest_deg=float(m[:n].max()), from_2_rad_s_deg=float(m[n:].max())))
    return rows

def study():
    c = code_costs()
    return dict(label='estimates from facts.csv, servos.csv, graphs.csv, cycles.json and prices.csv; frozen-output rows are our simulation', assumptions=dict(share=SHARE, entry_cycles=ENTRY, per_motor_cycles=PER_MOTOR),
                per_motor_cycles={k: round(v[1]) for k, v in c.items()}, per_motor_us_at_170MHz={k: round(v[1] / 170, 2) for k, v in c.items()},
                ti_equivalent_cycles=round(F['c2_step_us'] * F['c2_clock']), ti_four_axis_load=round(4 * F['c2_step_us'] / F['c2_period_us'], 3),
                capacity=capacity(), limits=limits(), costs=costs(), simplefoc=simplefoc(), switching=switching(), containment=containment(), derate=derate(), servos=servos(), hang_gear=GEAR, ti_joint_torque_Nm=round(F['tmotor_t'] * F['tmotor_gear'], 4), hang=hang())

if __name__ == '__main__':
    r = study(); (HERE / 'study.json').write_text(json.dumps(r, indent=1) + '\n')
    print(r['per_motor_cycles'], r['ti_equivalent_cycles'], r['ti_four_axis_load'])
    print(r['derate'], r['simplefoc'], r['switching']['top_duty'])
    for k, v in r['servos'].items(): print(k, v)
    print(*r['switching']['rows'], sep='\n')
    for k in ('limits', 'containment', 'hang'):
        print('--', k); [print(*x.values(), sep=' | ') for x in r[k]]
    print('--'); [print(k, v) for k, v in r['costs'].items()]
