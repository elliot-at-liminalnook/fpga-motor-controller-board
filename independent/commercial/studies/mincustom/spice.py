"""Key circuits of three minimal custom boards, run in ngspice beside a hand calculation.

    bin/light python3 -B -m studies.mincustom.spice      (from independent/commercial, about 20 s)

OUR SIMULATION of datasheet limits and stated estimates. Nothing was built. Writes studies/mincustom/spice.json.
Datasheet pages for every number are in studies/mincustom/facts.json.
"""
import json, math, re, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
VBAT = 37.8                                 # nine cells full, project value
H = dict(L=16e-6, R=.039, KT=.08, I=60., GEAR=8, EFF=.9, J=.2)   # heavy example joint, bench/motors.json H and architecture/supervisor.py


def run(deck, measures):
    """Run one deck in batch mode. Returns {measure: float or None}. A measure that never happens is None."""
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / 'a.cir'; p.write_text(deck)
        r = subprocess.run(['ngspice', '-b', str(p)], capture_output=True, text=True, cwd=d, timeout=100)
    out = {}
    for m in measures:
        hit = re.findall(rf'^{m}\s*=\s*([-+0-9.eE]+)', r.stdout, re.M | re.I)
        out[m] = float(hit[-1]) if hit else None
    if all(v is None for v in out.values()): raise RuntimeError(r.stdout[-1500:] + r.stderr[-1500:])
    return out


# ---- 1. Reset line veto: opto-emulator off -> open-drain buffer -> 0.1 uF reset net -> processor pins float -> driver input decays ----
OPTO, R_SER, R_BUF, C_NRST, R_PU = 21e-6, 150., 25., .1e-6, 25e3
VDD, NRST_LOW, T_FILTER = 3.3, .3 * 3.3, 350e-9
R_INL, C_INL, V_INL, T_DRV = 100e3 / 3, 30e-12, .8, 200e-9     # three driver inputs in parallel. 30 pF is our estimate


def veto_logic(r_ser=R_SER, c=C_NRST, opto=OPTO):
    hand = opto + -(r_ser + R_BUF) * c * math.log(NRST_LOW / VDD) + T_FILTER + R_INL * C_INL * math.log(VDD / V_INL) + T_DRV
    deck = f"""reset veto
VDD vdd 0 {VDD}
Vled led 0 PULSE(1 0 10u 10n 10n 1 2)
Bopto o 0 V = V(led) > 0.5 ? 0 : 1
A1 %v(o) %v(od) dly
.model dly delay(delay={opto} has_delay_cnt=FALSE)
Rod od 0 1k
Rpu vdd n {R_PU}
Cn n 0 {c} IC={VDD}
Rs n b {r_ser}
Sb b 0 od 0 sw
.model sw SW(vt=0.5 vh=0.01 ron={R_BUF} roff=100meg)
* processor pin holds the driver input high until reset is accepted, then floats
Bin pin 0 V = {VDD}
Bn2 r 0 V = V(n) < {NRST_LOW} ? 1 : 0
A2 %v(r) %v(rd) dly2
.model dly2 delay(delay={T_FILTER} has_delay_cnt=FALSE)
Rrd rd 0 1k
Bhold h 0 V = V(rd) > 0.5 ? 0 : 1
Sp pin inl h 0 sp
.model sp SW(vt=0.5 vh=0.01 ron=50 roff=1g)
Rpd inl 0 {R_INL}
Cpd inl 0 {C_INL} IC={VDD}
.tran 20n 150u 0 20n uic
.meas tran trst WHEN v(n)={NRST_LOW} FALL=1
.meas tran tinl WHEN v(inl)={V_INL} FALL=1
.end
"""
    m = run(deck, ['trst', 'tinl'])
    return dict(hand_s=hand, sim_s=m['tinl'] - 10e-6 + T_DRV, reset_low_s=m['trst'] - 10e-6)


def tail_states():
    """Reset pin voltage after a stop is asked for, with one thing broken. A drive is held off only if the pin is below 0.99 V.
    Two ways to ask: open this joint's lamp switch, or remove the feed shared by all eight lamps."""
    ok = dict(feed=1, joint=0, wire=1, stuck=0, power=1, buffer=1, plug=1, opto=0); out = {}
    broken = dict(lamp_wire_cut_or_hub_dead=dict(wire=0), lead_loses_its_3V3=dict(power=0), opto_shorted=dict(opto=1), buffer_output_open=dict(buffer=0),
                  plug_out=dict(plug=0), lamp_switch_shorted=dict(stuck=1), lamp_return_wire_touches_ground=dict(stuck=1))
    ask = dict(joint_switch=dict(joint=0, feed=1), shared_feed=dict(joint=1, feed=0))
    for name, b in (dict(nothing_broken={}) | broken).items():
        out[name] = {}
        for way, a in ask.items():
            v = tail(**(ok | a | b)); out[name][way] = dict(reset_pin_V=v, drive_held_off=v < NRST_LOW)
    v = tail(**(ok | dict(joint=1))); out['running normally, no stop asked'] = dict(reset_pin_V=v, drive_held_off=v < NRST_LOW)
    return out


def tail(feed, joint, wire, stuck, power, buffer, plug, opto):
    """One lead. The lamp sits between a shared 5 V feed and a switch to ground. `stuck` holds its return at ground."""
    return run(f"""tail
Vf f 0 {5 if feed else 0}
Rfeed f la 2k
Vlamp la lk 1.2
Rlw lk lr {.1 if wire else 1e9}
Rsw lr 0 {2 if joint or stuck else 1e9}
Vdd vdd 0 {VDD}
Rp vdd vt {1 if power else 1e9}
Bopto vt in I = {'V(vt,in)/1k' if opto else 'I(Vlamp) > 0.5m ? V(vt,in)/1k : V(vt,in)/1g'}
Rdn in 0 10k
Ren vt 0 1meg
* open-drain buffer: pulls low while its input is low and it has supply
Bc c 0 V = V(vt) > 1.65 && V(in) < 0.8 ? 1 : 0
Sb b 0 c 0 sw
.model sw SW(vt=0.5 vh=0.01 ron={R_BUF if buffer else 1e9} roff=1g)
Rs n b {R_SER if plug else 1e9}
Rpu vdd n {R_PU}
.tran 1u 100u
.meas tran vn FIND v(n) AT=90u
.end
""", ['vn'])['vn']


def coast(c_bus, i0=H['I'], v0=VBAT):
    """All six transistors off at i0 in phase A, -i0/2 in B and C, no speed. The winding empties into the supply."""
    L, R = H['L'], H['R']
    e = .75 * L * i0 ** 2; hand_v = math.sqrt(v0 ** 2 + 2 * e / c_bus)
    hand_t = 1.5 * L * i0 / ((v0 + hand_v) / 2 + 1.8 + 1.5 * R * i0 / 2)      # mean supply, two diodes, mean winding drop
    nodes = ''
    for k, i in zip('abc', (i0, -i0 / 2, -i0 / 2)):
        nodes += f"L{k} {k} {k}1 {L} IC={i}\nR{k} {k}1 n {R}\nDh{k} {k} bus d\nDl{k} 0 {k} d\nCs{k} {k} 0 4n IC={v0 / 2}\n"
    deck = f"""coast
Cbus bus 0 {c_bus} IC={v0}
{nodes}.model d D(is=1e-9 n=1.5 rs=2m)
Rn n 0 100k
.tran 20n 200u 0 20n uic
.meas tran tzero WHEN i(La)=0.6 FALL=1
.meas tran vpk MAX v(bus)
.end
"""
    m = run(deck, ['tzero', 'vpk'])
    return dict(hand_s=hand_t, sim_s=m['tzero'], hand_peak_V=hand_v, sim_peak_V=m['vpk'], winding_J=e)


def spinning(energy=.12512, limit=54.):
    """Hand case. The project's own moving example puts 125.12 mJ into the supply after the gates open (docs/rev-c/ISLAND.md at b4a9646, line 24)."""
    peak = lambda c: math.sqrt(VBAT ** 2 + 2 * energy / c)
    return dict(energy_J=energy, least_capacitance_F=2 * energy / (limit ** 2 - VBAT ** 2), peak_V={f'{round(c * 1e6)} uF': peak(c) for c in (100e-6, 470e-6, 600e-6)})


# ---- 2. Branch card: short on the load side, inrush, clamp -------------------------------------------------------------------------------
L_SRC, L_LOAD, R_SRC, I_TRIP, T_SC, T_PD = 1e-6, .5e-6, .02, 100., 1.6e-6, 1e-6
FET = '.model m4 VDMOS(Vto=2.6 Kp=800 Rd=0.6m Rs=0.3m Rg=0.3 Cgs=14.8n Cgdmax=6n Cgdmin=0.2n Cjo=6n Is=1e-9 Rb=1m BV={bv} IBV=1m)'


def short(front_cap=True, diode=True, i_load=30., bv=105.):
    """Dead short after 0.5 uH of cable, before the drives' own capacitors (worst case: nothing slows the rise). Pass one finds when current crosses the trip level, pass two opens the gate 1.6 us later.
    bv is an ASSUMED breakdown voltage. The datasheet gives only a 100 V minimum. Where the switch breaks down, its peak voltage simply repeats bv."""
    cap = 'Cin s1 cin 300u IC=37.2\nRin cin 0 7.5m\n' if front_cap else ''
    dio = 'Dfw 0 out dfw\n.model dfw D(is=1e-6 n=1.05 rs=2m bv=110)\n' if diode else ''
    def deck(t_off, stop):
        return f"""branch short
Vb bat 0 {VBAT}
Rb bat b1 {R_SRC}
Lb b1 s1 {L_SRC} IC={i_load}
{cap}M1 s1 g out m4
Vg g out PULSE(12 0 {t_off} 60n 60n 1 2)
{dio}Ll out l1 {L_LOAD} IC={i_load}
Rl l1 x 2m
Bd ds 0 V = V(s1) - V(out)
Rload x 0 {37.1 / i_load}
S1 x 0 f 0 sw
Vf f 0 PULSE(0 1 5u 50n 50n 1 2)
.model sw SW(vt=0.5 vh=0.01 ron=2m roff=1meg)
{FET.format(bv=bv)}
.tran 5n {stop} 0 5n uic
.meas tran tcross WHEN i(Ll)={I_TRIP} RISE=1
.meas tran ipk MAX i(Ll)
.meas tran vds MAX v(ds)
.meas tran vin MAX v(s1)
.meas tran vout MIN v(out)
.meas tran tend WHEN i(Ll)={.1 * I_TRIP} FALL=LAST
.meas tran efet INTEG v(s1,out)*i(Ll) from={t_off} to={stop}
.end
"""
    names = ['tcross', 'ipk', 'vds', 'vin', 'vout', 'tend']
    a = run(deck(1, 12e-6), names)
    b = run(deck(a['tcross'] + T_SC, 25e-6 if not diode else 400e-6).replace('.meas tran efet', '* '), names)
    e = energy(deck(a['tcross'] + T_SC, 25e-6), a['tcross'] + T_SC)
    l = L_LOAD + (0 if front_cap else L_SRC)
    hand = I_TRIP + (37.4 / l) * T_SC
    return dict(trip_level_A=I_TRIP, hand_peak_A=hand, sim_peak_A=b['ipk'], opens_after_fault_s=a['tcross'] + T_SC - 5e-6, assumed_breakdown_V=bv,
                tail_to_10A_s=b['tend'] - a['tcross'] - T_SC if b['tend'] else None,
                switch_peak_V=b['vds'], input_peak_V=b['vin'], output_min_V=b['vout'], switch_J=e)


def energy(deck, t0):
    """Heat in the switch from gate-off onward: drain-source volts times drain current."""
    body = deck.replace('M1 s1 g out m4', 'Vid s1 d 0\nM1 d g out m4\nBp p 0 V = V(d,out)*I(Vid)').replace('INTEG v(s1,out)*i(Ll)', 'INTEG v(p)')
    return run(body, ['efet'])['efet']


def inrush(r_pre=0., c=2.4e-3, seconds=None):
    """Close onto empty capacitors, directly or through a precharge resistor."""
    r = r_pre + (.0012 if not r_pre else .05); stop = seconds or (3e-4 if not r_pre else 6 * r_pre * c); l = L_SRC + L_LOAD
    deck = f"""inrush
Vb bat 0 {VBAT}
Rb bat b1 {R_SRC + r + .005}
Lb b1 y {l} IC=0
Vi y x 0
Bp p 0 V = I(Vi)*I(Vi)*{r_pre}
Cx x 0 {c} IC=0
.tran {stop / 5000} {stop} 0 {stop / 5000} uic
.meas tran ipk MAX i(Lb)
.meas tran t95 WHEN v(x)={.95 * VBAT} RISE=1
.meas tran epre INTEG v(p)
.end
"""
    m = run(deck, ['ipk', 't95', 'epre']); rt = R_SRC + r + .005
    if r_pre: hand = VBAT / rt
    else:
        a = rt / 2 / l; w2 = 1 / l / c - a * a
        if w2 > 0: w = math.sqrt(w2); t = math.atan(w / a) / w; hand = VBAT / w / l * math.exp(-a * t) * math.sin(w * t)
        else: w = math.sqrt(-w2); t = math.atanh(w / a) / w; hand = VBAT / w / l * math.exp(-a * t) * math.sinh(w * t)
    return dict(hand_peak_A=hand, sim_peak_A=m['ipk'], time_to_95pct_s=m['t95'], resistor_J=m['epre'] if r_pre else None, each_of_four_transistors_if_even_A=m['ipk'] / 4, capacitor_J=.5 * c * VBAT ** 2)


CL = dict(on=42., off=41., r=1.5, lr=2e-6, delay=5e-6)


def clamp(c=470e-6, p=500.4, diode=True, r=CL['r'], ms=3., bv=105.):
    """Constant returned power into an isolated supply. Comparator with 1 V of hysteresis, 5 us total delay, wound resistor with 2 uH."""
    deck = f"""clamp
Cbus bus 0 {c} IC={VBAT}
Breg 0 bus I = {p}/max(V(bus),1)
Rr bus r1 {r}
Lr r1 d {CL['lr']} IC=0
{'Df d bus df' if diode else '* no diode'}
.model df D(is=1e-6 n=1.05 rs=5m)
Bk k 0 V = V(bus)
Scmp cmp vh k 0 cmp
Vh vh 0 1
Rcmp cmp 0 1k
.model cmp SW(vt={(CL['on'] + CL['off']) / 2} vh={(CL['on'] - CL['off']) / 2} ron=1 roff=100meg)
A1 %v(cmp) %v(g) dly
.model dly delay(delay={CL['delay']} has_delay_cnt=FALSE)
Rg g 0 1k
S1 d 0 g 0 swf
.model swf SW(vt=0.5 vh=0.05 ron=3m roff=1meg)
{'' if diode else 'Dav 0 av dav' + chr(10) + f'.model dav D(bv={bv} ibv=1m is=1e-9 rs=2m)' + chr(10) + 'Vav d av 0'}
.tran 100n {ms}m 0 100n uic
.meas tran vpk MAX v(bus)
.meas tran vdk MAX v(d)
.meas tran ion MAX i(Lr)
.meas tran n1 WHEN v(g)=0.5 RISE=5
.meas tran n2 WHEN v(g)=0.5 RISE=15
.end
"""
    m = run(deck, ['vpk', 'vdk', 'ion', 'n1', 'n2'])
    hz = 10 / (m['n2'] - m['n1']) if m['n1'] and m['n2'] else None
    return dict(hand_peak_V=math.sqrt(CL['on'] ** 2 + 2 * p * CL['delay'] / c), sim_peak_V=m['vpk'], switch_peak_V=m['vdk'], resistor_peak_A=m['ion'],
                switching_Hz=hz, lost_without_diode_W=None if diode or not hz else .5 * CL['lr'] * m['ion'] ** 2 * hz)


def stuck():
    """Two hand cases: a cut that will not open while the resistor is on, and a resistor switch that will not open."""
    p = VBAT ** 2 / CL['r']
    return dict(cut_shorted=dict(resistor_W=p, seconds_until_contactor=.02, resistor_J=p * .02),
                clamp_shorted=dict(branch_A=VBAT / CL['r'], seconds_to_notice=1e-3, resistor_J=p * 1e-3 + .5 * 2.4e-3 * VBAT ** 2,
                                   below_trip_level=VBAT / CL['r'] < I_TRIP),
                precharge_into_short=dict(resistor_W=VBAT ** 2 / 15, seconds_allowed=.25, resistor_J=VBAT ** 2 / 15 * .25))


# ---- 3. Drive fork: phase comparator to gate-off, against the driver's own trip ------------------------------------------------------------
T_COMP, T_LATCH, T_AND, T_GATE = 55e-9, 5.9e-9, 5.5e-9, 273e-9 / .2      # gate time: maximum charge at the 0.2 A sink set in the firmware
BW, T_RC = 1.1e6, 100e-9


def trip(l, level=90., v=42., lags=(1 / (2 * math.pi * BW), T_RC), after=T_COMP + T_LATCH + T_AND + T_DRV + T_GATE):
    """Current ramps v/l. Amplifier pole, RC filter, comparator, latch, gate, driver, transistor."""
    slope = v / l; lag = sum(lags)
    hand = level + slope * (lag + after)
    deck = f"""phase trip
Vbus b 0 {v}
Lx b x {l} IC=0
Bsen s 0 V = I(Lx)
Vx x y 0
S1 y 0 g 0 sw
Dfw y b df
.model df D(is=1e-6 n=1.05)
.model sw SW(vt=0.5 vh=0.01 ron=1m roff=1meg)
Ra s a 1k
Ca a 0 {lags[0] / 1e3} IC=0
Ea a2 0 a 0 1
Rf a2 f 1k
Cf f 0 {lags[1] / 1e3} IC=0
Bc c 0 V = (V(f) > {level} || V(q) > 0.5) ? 1 : 0
A1 %v(c) %v(q) dly
.model dly delay(delay={after} has_delay_cnt=FALSE)
Rq q 0 1k
Bg g 0 V = V(q) > 0.5 ? 0 : 1
.tran 10n {max(4 * level / slope, 6e-6) + 5e-6} 0 5n uic
.meas tran ipk MAX i(Vx)
.end
"""
    return dict(hand_peak_A=hand, sim_peak_A=run(deck, ['ipk'])['ipk'], reaction_s=lag + after, slope_A_us=slope * 1e-6)


def builtin():
    """The DRV8353 trip as moteus x1 ships it, and at lower settings. Transistor resistance from FDMT80080DC.
    Its filter must see the current above the level for the whole time, so a hard short climbs far past the level."""
    out = {}
    for mv, lo, hi, filt in ((700, .63, .77, 4e-6), (200, .18, .22, 4e-6), (200, .18, .22, 1e-6)):
        cold, hot = [lo / 1.35e-3, hi / 1.06e-3], [lo / 2.22e-3, hi / 1.74e-3]; after = filt + T_DRV + T_GATE
        runs = [trip(1e-6, x, lags=(1e-10, 1e-10), after=after) for x in (hot[0], cold[1])]
        out[f'{mv} mV, {round(filt * 1e6)} us filter'] = dict(level_hot_A=hot, level_cold_A=cold, overshoot_1uH_A=42 / 1e-6 * after,
            peak_1uH_hot_A=[x + 42 / 1e-6 * after for x in hot], peak_1uH_cold_A=[x + 42 / 1e-6 * after for x in cold],
            sim_peak_1uH_lowest_and_highest_A=[q['sim_peak_A'] for q in runs])
    out['shunt trip, shipped 500 mV on 0.5 mohm'] = .5 / .5e-3
    out['shunt trip, lowest 250 mV on 0.5 mohm'] = .25 / .5e-3
    return out


def sense():
    """Amperes per converter step, 12 bits over 3.3 V. Full scale from mid-supply with 0.25 V kept clear of each rail."""
    lsb = VDD / 4096; row = lambda gain, r: dict(A_per_step=lsb / gain / r, range_A=1.4 / gain / r, shunt_W_each_at_60A_peak=60 ** 2 / 2 * r)
    return {'x1 as shipped: 20 V/V, 0.5 mohm': row(20, .5e-3), 'x1, gain setting 40, no hardware': row(40, .5e-3),
            'fork: INA241A2 20 V/V, 1 mohm': row(20, 1e-3), 'fork, second range: 100 V/V, 1 mohm': row(100, 1e-3)}


LOAD = 17.28                                                    # N.m of gravity on the heavy joint, architecture/supervisor.py
def push(gravity=1): return (H['KT'] * H['I'] * H['GEAR'] * H['EFF'] + gravity * LOAD) / H['J']      # rad/s2 under a stuck 60 A. 1: gravity helps, 0: level, -1: opposes


PUSH = push()                               # the worst direction. The first version left gravity out and used 172.8
SPEED_WINDOW = 1.9                          # rad/s. Heavy joint, studies/faults/nuisance.json read 2026-12-21: healthy motions reached 1.39
FRAME, FRAMES = 1e-3, 4                     # angle chip sends one 12-bit pulse a millisecond (MA600 p. 7). Speed is taken across four


def notice():
    """HAND CALCULATION of how soon a separate watcher can tell a 60 A runaway from hard but healthy motion, from rest.
    A fault that gravity helps shows sooner, one that gravity opposes later. 15 ms is the level joint, and our planning figure for all."""
    step = 2 * math.pi / 4096 / FRAME; lag = FRAMES * FRAME / 2 + 2 * FRAME      # half the averaging time, one frame to arrive, one to decide
    seen = {k: SPEED_WINDOW / push(g) + lag for k, g in dict(gravity_helps=1, level=0, gravity_opposes=-1).items()}
    return dict(joint_acceleration_rad_s2=PUSH, speed_window_rad_s=SPEED_WINDOW, one_step_between_frames_rad_s=step,
                one_step_over_four_frames_rad_s=step / FRAMES, sensing_lag_s=lag, notice_s=seen['level'], notice_by_direction_s=seen,
                speed_when_noticed_rad_s={k: push(g) * seen[k] for k, g in dict(gravity_helps=1, level=0, gravity_opposes=-1).items()}, window_that_2ms_would_need_rad_s=push(0) * 2e-3)


DETECT = (.002, .005, .010, .015, .020, .050); LIKELY_DETECT = .015          # notice() gives 15.0 ms on a level joint


def torque_gone():
    """Bad drive pushing at 60 A on the heavy example joint, from rest, gravity helping. A supply cut does not end torque when the joint is lowering fast. Detection time is the same for each way of stopping."""
    v = veto_logic(); c = coast(1.37e-3)
    ways = {'reset line': v['sim_s'] + T_GATE + c['sim_s'], 'branch cut and drain (architecture study)': 8.006e-3, 'contactor alone, 10 ms release plus 32 ms drain': .042,
            'certified torque-off drive': 6.3e-3, 'gate input inside a forked drive': T_LATCH + T_AND + T_DRV + T_GATE + c['sim_s']}
    return {k: dict(stop_s=t, added_joint_speed_rad_s=PUSH * t, with_detection_rad_s={f'{round(d * 1e3)} ms': PUSH * (t + d) for d in DETECT}) for k, t in ways.items()}


def report():
    return dict(label='our simulation and hand calculation from datasheet limits. Nothing was built',
                reset_veto=veto_logic(), reset_veto_slow_corner=veto_logic(c=.12e-6, opto=3 * OPTO),
                tail_states=tail_states(),
                winding_into_supply={f'{round(c * 1e6)} uF': coast(c) for c in (100e-6, 470e-6, 1370e-6)},
                short_circuit=dict(as_designed=short(), no_input_capacitors=short(front_cap=False), no_output_diode=short(diode=False)),
                breakdown_is_an_input={f'{b} V assumed': dict(no_input_capacitors_V=short(front_cap=False, bv=b)['input_peak_V'], no_output_diode_V=short(diode=False, bv=b)['output_min_V'],
                                                              no_clamp_diode_V=clamp(diode=False, bv=b)['switch_peak_V']) for b in (105, 115, 130)},
                spinning_case=spinning(),
                inrush=dict(direct=inrush(), precharge_15_ohm=inrush(15.)),
                clamp=dict(bare_470uF=clamp(), with_banks_2870uF=clamp(c=2.87e-3, ms=20.), no_flyback_diode=clamp(diode=False)),
                stuck=stuck(), fork_trip=dict(phase_short_1uH=trip(1e-6), winding_16uH=trip(16e-6)), driver_own_trip=builtin(), current_sense=sense(),
                notice=notice(), torque_gone=torque_gone())


def rounded(x):
    if isinstance(x, dict): return {str(k): rounded(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [rounded(v) for v in x]
    return float(f'{x:.4g}') if isinstance(x, float) else x


if __name__ == '__main__':
    d = rounded(report()); (HERE / 'spice.json').write_text(json.dumps(d, indent=1) + '\n'); print(json.dumps(d, indent=1))
