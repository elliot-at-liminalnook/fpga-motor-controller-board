"""Fuse and switch for each supply branch. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.short.branch      writes branch.json

Our calculation from data sheets, and our ngspice run of the electronic switch. Joint numbers are copied from studies/package (sweep.json, passes.csv) and
studies/gearing/catalog.py as they stood 2026-12-22 07:15 UTC. PACKAGE is under repair by another study: if its burst currents move, run this again."""
import json, math, re, subprocess as sp, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
FULL, EMPTY = 37.8, 24.795                                             # nine cells, studies/package/spec.json
PACKS = (.005, .010, .020, .045)                                       # battery plus wiring, ohm. ESTIMATE. WATCHER used 0.045: 42 V / 0.045 = 930 A
HOT = 1.3                                                              # copper at about 100 C, by hand
# kt N.m per peak A, r ohm (catalog.py). heavy and arm: bad-day burst at job speed, all joints of the branch at once. fingers: 5 A peak at 2 rad/s, 0.35 ohm between leads
JOB = dict(heavy=dict(n=2, a=56.9, hold=19.5, kt=.083, r=.024, gear=14, speed=12., half=258.), arm=dict(n=4, a=16.5, hold=9., kt=.0910, r=8.3 / 135, gear=14, speed=5., half=1e9), finger=dict(n=8, a=5., hold=1.75, kt=.02, r=.175, gear=13, speed=2., half=1e9))
# Fuses. JJN: Eaton Bussmann data sheet 1025 (Dec 2016) p. 1: 160 V dc, 20 kA dc. Average melting currents read by eye off the curve on p. 3, +-15 %.
JJN = {15: {.01: 125, .1: 66, 1: 52, 300: 24}, 30: {.01: 240, .1: 130, 1: 100, 300: 45}, 60: {.01: 400, .1: 250, 1: 220, 300: 90}, 100: {.01: 620, .1: 400, 1: 340, 300: 145}}
FUSES = {'Eaton JJN (class T)': dict(volts=160, breaks=20000), 'Eaton EVM10': dict(volts=500, breaks=20000),          # EVM10: ELX1304 Jan 2026 p. 2
         'Bel 0ACH': dict(volts=72, breaks=1000), 'Littelfuse MIDI 498 (old sheet)': dict(volts=32, breaks=1000)}     # docs/datasheets/belfuse_0ach.pdf p. 1, littelfuse_midi_498.pdf
CONTACTORS = {'Sensata GV24': dict(volts=400, breaks=3000, carries_20ms=4000), 'Sensata GV21': dict(volts=400, breaks=220, carries_20ms=None)}   # GV24 sheet p. 1; GV21 chart p. 2 stops near 220 A
PLAN = dict(heavy=dict(fuse=60, sense=.25e-3), arm=dict(fuse=30, sense=.3e-3), finger=dict(fuse=15, sense=.3e-3))      # were 0.4 and 1 mohm: 647 and 595 A then put 0.26 and 0.60 V on the switch chip's sense pins
# Switch: TPS48111-Q1 SLUSEE5E p. 9-10: trips at 35 to 45 mV with 2.1 kohm, gate pulled down 1.6 us later at most. Four CSD19532Q5B: 100 V, 400 A each for up to 100 us, p. 1.
SENSE_PIN_V = .3                                                       # CS+ to CS-, absolute maximum, SLUSEE5E p. 7. The 100 ohm in the CS+ wire may help; the sheet does not say how, so no credit is taken
TRIP_V, T_SC, FET_PEAK, N_FET = (.035, .045), 1.6e-6, 400., 4


def draw(job, volts, amps=None, eff=.95):
    """Battery amperes of one branch, all its joints at once: shaft power plus winding heat over drive efficiency."""
    j = JOB[job]; i = amps or j['a']; torque = j['kt'] * i / (1 + (i / j['half'])**2)
    return j['n'] * (torque * j['gear'] * j['speed'] + 1.5 * j['r'] * HOT * i * i) / eff / volts / (.9 if job == 'finger' else 1)      # fingers sit behind a 24 V converter, 90 %: ESTIMATE


def melt(fuse, amps):
    """Seconds to melt, from the curve points: straight lines on log-log paper, constant I2t below 10 ms."""
    c = sorted(JJN[fuse].items())
    if amps >= c[0][1]: return c[0][0] * (c[0][1] / amps)**2
    for (t1, a1), (t2, a2) in zip(c, c[1:]):
        if amps >= a2: return math.exp(math.log(t1) + math.log(a1 / amps) / math.log(a1 / a2) * math.log(t2 / t1))
    return math.inf


def suits(part, amps, volts=FULL + 4.5): return part['volts'] >= volts and part['breaks'] >= amps            # 42.3 V: highest supply with the clamp working, studies/package/supply.json


def hand_peak(trip, coil, late, ohm=.0125):
    """Current keeps rising through the wire until the gates are open. 12.5 mohm: input capacitor 7.5, switch 1, wire and short 4."""
    end = FULL / ohm; return end - (end - trip) * math.exp(-late * ohm / coil)


def switch(trip, pack, load_l, late=T_SC, guarded=True):
    """The electronic switch opens on a short after `load_l` of wire. Two passes: find the trip instant, then open `late` seconds later. Transistor model fitted to CSD19532Q5B p. 1-3 (as in studies/mincustom)."""
    caps = "Cin s1 cin 300u IC=37.8\nRin cin 0 7.5m\n" if guarded else ''; dio = "Dfw 0 out dfw\n.model dfw D(is=1e-6 n=1.05 rs=2m bv=110)\n" if guarded else ''
    deck = lambda off, stop: f"""branch short
Vb bat 0 {FULL}
Rb bat b1 {pack}
Lb b1 s1 1u IC=30
{caps}M1 s1 g out m4
Vg g out PULSE(12 0 {off} 60n 60n 1 2)
{dio}Ll out l1 {load_l} IC=30
Rl l1 x 2m
Rload x 0 1.25
S1 x 0 f 0 sw
Vf f 0 PULSE(0 1 2u 50n 50n 1 2)
.model sw SW(vt=0.5 vh=0.01 ron=2m roff=1meg)
.model m4 VDMOS(Vto=2.6 Kp=800 Rd=0.6m Rs=0.3m Rg=0.3 Cgs=14.8n Cgdmax=6n Cgdmin=0.2n Cjo=6n Is=1e-9 Rb=1m BV=105 IBV=1m)
.tran 5n {stop} 0 5n uic
.meas tran tcross WHEN i(Ll)={trip} RISE=1
.meas tran ipk MAX i(Ll)
.meas tran vin MAX v(s1)
.end
"""
    def go(text):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'a.cir').write_text(text); r = sp.run(['ngspice', '-b', 'a.cir'], cwd=d, capture_output=True, text=True, timeout=60)
        m = {k: float(v) for k, v in re.findall(r'^(\w+)\s*=\s*([-+0-9.eE]+)', r.stdout, re.M)}
        if 'ipk' not in m: raise RuntimeError(r.stdout[-800:] + r.stderr[-800:])
        return m
    a = go(deck(1, 60e-6))
    if 'tcross' not in a: return dict(trip_A=trip, trips=False)
    b = go(deck(a['tcross'] + late, 60e-6)); total = load_l + (0 if guarded else 1e-6)
    return dict(trip_A=trip, trips=True, pack_ohm=pack, load_uH=load_l * 1e6, off_after_fault_s=a['tcross'] + late - 2e-6, sim_peak_A=b['ipk'], hand_peak_A=hand_peak(trip, total, late + 3e-8), sense_pin_V=b['ipk'] * (TRIP_V[1] / trip), input_peak_V=b['vin'], input_caps_and_diode=guarded)


def table():
    out = {}
    for job, p in PLAN.items():
        peak = draw(job, EMPTY); hold = draw(job, EMPTY, JOB[job]['hold']); trip = [v / p['sense'] for v in TRIP_V]; f = p['fuse']; i2t = .01 * JJN[f][.01]**2
        out[job] = dict(joints=JOB[job]['n'], peak_A_all_joints=peak, one_joint_A=peak / JOB[job]['n'], hold_current_all_moving_A=hold, sense_ohm=p['sense'], switch_trips_A=trip, trip_over_peak=trip[0] / peak, sense_loss_W=peak**2 * p['sense'],
            fuse=f'JJN-{f}', fuse_melts_at_peak_after_s=min(melt(f, peak), 1e9), fuse_100ms_current_over_peak=JJN[f][.1] / peak, burst_i2t=peak**2 * .2, melt_i2t_at_200ms=.2 * math.exp(math.log(JJN[f][.1]) + math.log(2) / math.log(10) * math.log(JJN[f][1] / JJN[f][.1]))**2,
            capacitor_charging_i2t=.5 * 2e-3 * FULL**2 / .045, melt_i2t=i2t, melts_full_short_after_s={str(r): melt(f, FULL / r) for r in PACKS}, melts_weak_short_after_s=melt(f, EMPTY / .1), wire_i2t_limit_mm2_2=(115 * 2.08)**2 if job != 'heavy' else (115 * 5.26)**2)
    return out


def main():
    fault = {str(r): FULL / r for r in PACKS}
    out = dict(label='our calculation from data sheets; the switch rows are our simulation', fault_A=fault, lowest_resistance_the_fuse_allows_ohm=FULL / 20000, lowest_resistance_GV24_allows_ohm=FULL / 3000, branches=table(),
        parts={n: {str(r): suits(p, a) for r, a in zip(PACKS, fault.values())} for n, p in {**FUSES, **CONTACTORS}.items()},
        switch={job: [switch(TRIP_V[1] / p['sense'], pack, l) for pack in (.005, .045) for l in (1e-7, 5e-7)] for job, p in PLAN.items()},
        old_finger_sense=switch(TRIP_V[1] / 1e-3, .005, 1e-7),
        bare_switch=switch(TRIP_V[1] / PLAN['heavy']['sense'], .005, 5e-7, guarded=False), transistor_limit_A=dict(four=FET_PEAK * N_FET, one=FET_PEAK))
    (HERE / 'branch.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
if __name__ == '__main__': main()
