#!/usr/bin/env python3
"""Lesson 09: are the capacitors across the battery supply enough?

Every figure the simulation gives is printed beside a figure worked out
another way, with the tolerance. The script exits non-zero if any pair
disagrees by more than its tolerance, or if the recommended set of
capacitors is over its maker's ripple rating.
"""
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).parent
PI = np.pi

# --- Figures and where each comes from ----------------------------------
VBUS = 50.4      # V, 12 cells full                      [board/features.md]
FSW = 20e3       # Hz, switching frequency               [assumed, as board/channel/thermal.py]
I_CONT, I_BURST, T_BURST = 30.0, 60.0, 2.0   # A peak of the phase current, s  [task; lesson 06]
L_MOTOR = 16e-6  # H, phase to neutral, ODrive D5065     [docs/system-map.md, via the briefing]

# Ceramics: KEMET C1210C225K1RACTU part sheet generated 11/25/2026.
N_CER = 6            # two beside each half-bridge        [board/channel/circuit.py lines 104-105]
C_CER_LABEL = 2.2e-6  # page 1
C_CER = 1.0e-6       # left at 50 V: page 2 curve, read by eye (55 % lost, +/- 5 points)
ESR_CER = 0.035      # ohm near 20 kHz: page 2 "Impedance and ESR", read by eye
ESL_CER = 1e-9       # H: assumed, part plus its pads (page 2 "Inductance" reads under 1 nH)

# Bulk capacitors as fitted: "100u 100V" x 2, no part chosen (bom.md problem 2).
N_BULK_NOW = 2       # [board/channel/circuit.py lines 106-107]
C_WET = 100e-6
ESR_WET = 0.30       # ohm: UNVERIFIED. A distributor's search snippet, no datasheet read.
RATING_WET = 0.45    # A rms: UNVERIFIED, from bom.md (search snippets)

# Proposed bulk: Panasonic EEHZS1K101UV, 100 uF 80 V, 10 mm can, 16.8 mm tall.
# Panasonic "Products Catalog, Conductive Polymer Hybrid Aluminum Electrolytic
# Capacitors", 2026.5, ZSU series, pages 41-42 (page dated 11-May-26).
C_HYB = 100e-6
ESR_HYB = 0.015      # ohm at 100 kHz, +20 C (note *2). Used at 20-40 kHz too: assumed.
RATING_HYB = 3.5     # A rms at 100 kHz, +125 C (note *1)
FACTOR_HYB = 0.85    # maker's correction factor for 20 kHz <= f < 30 kHz, page 42
ESL_BULK = 5e-9      # H per can: assumed
L_TRACE = 10e-9      # H, copper between the cans and the half-bridges: assumed
HEAT_CAP_CAN = 2.0   # J/K for one 10 x 16.8 mm can: assumed (about 2.5 g of aluminium)

# Battery lead: a pair of 2.5 mm2 wires, 0.3 m long, 6 mm between centres. Assumed.
LEAD_LEN, LEAD_GAP, LEAD_RADIUS = 0.30, 6e-3, 0.89e-3
R_SUPPLY = 0.05      # ohm, battery plus lead: assumed
# Hand formula for two parallel round wires: (mu0/pi) * (ln(gap/radius) + 1/4) per metre.
L_LEAD = 4e-7 * (np.log(LEAD_GAP / LEAD_RADIUS) + 0.25) * LEAD_LEN

F_FUND = 400.0                 # Hz, electrical. 50 switching periods per turn.
SAMPLES_PER_PERIOD = 2000
N = int(FSW / F_FUND) * SAMPLES_PER_PERIOD
T = np.arange(N) / (N * F_FUND)
TH = 2 * PI * F_FUND * T
PHASES = (0.0, -2 * PI / 3, 2 * PI / 3)

results = []


def check(name, sim, hand, tol, unit=""):
    diff = abs(sim - hand) / abs(hand)
    ok = diff <= tol
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name:58s} sim {sim:8.3f}  hand {hand:8.3f} {unit:6s} diff {diff:5.1%}  tol {tol:.0%}")


def verdict(name, value, limit, unit, must_pass):
    ok = value <= limit
    if must_pass:
        results.append(ok)
        tag = "PASS" if ok else "FAIL"
    else:
        tag = "OVER" if not ok else "ok  "
    print(f"{tag}  {name:58s} {value:8.2f} against {limit:6.2f} {unit}")
    return ok


# --- 1. The current the bridge takes from the bus ------------------------
def switching(m):
    """On/off state of each top switch. Centre-aligned triangle carrier."""
    carrier = np.abs(2 * ((T * FSW) % 1.0) - 1)          # 1 -> 0 -> 1 each period
    return [(0.5 + 0.5 * m * np.sin(TH + p)) > carrier for p in PHASES]


def bus_current(m, phi, ipk, l_motor=None):
    """Simulated: the three switched phase currents, added up, sample by sample."""
    s = switching(m)
    i_in = np.zeros(N)
    s_mean = (s[0].astype(float) + s[1] + s[2]) / 3
    for sk, p in zip(s, PHASES):
        i = ipk * np.sin(TH + p - phi)
        if l_motor:
            # Phase ripple: the winding integrates the part of its voltage that
            # is not the smooth average. Mean removed over each switching period.
            v = VBUS * (sk - s_mean)
            v = v.reshape(-1, SAMPLES_PER_PERIOD)
            v = v - v.mean(axis=1, keepdims=True)
            rip = np.cumsum(v, axis=1) / (SAMPLES_PER_PERIOD * FSW) / l_motor
            rip = rip - rip.mean(axis=1, keepdims=True)
            i = i + rip.ravel()
        i_in += sk * i
    return i_in


def ripple_hand(m, phi, ipk=1.0):
    """Hand method. No waveform: only duties and currents, angle by angle.

    Bus current = sum of (switch state x phase current). Square it and average
    over one switching period. A state squared is itself, so its average is
    the duty d. Two centre-aligned pulses overlap for the shorter of the two,
    so the average of a product of states is min(d1, d2). Then average round
    one turn of the motor, and take away the square of the steady part.
    """
    th = np.linspace(0, 2 * PI, 3600, endpoint=False)
    d = [0.5 + 0.5 * m * np.sin(th + p) for p in PHASES]
    i = [ipk * np.sin(th + p - phi) for p in PHASES]
    sq = sum(dk * ik**2 for dk, ik in zip(d, i))
    for a, b in ((0, 1), (0, 2), (1, 2)):
        sq = sq + 2 * np.minimum(d[a], d[b]) * i[a] * i[b]
    i_dc = 0.75 * m * ipk * np.cos(phi)       # power in = power out, by hand
    return np.sqrt(max(sq.mean() - i_dc**2, 0.0)), i_dc


def ripple_closed_form(m, phi, ipk=1.0):
    """Closed form from the literature (Kolar and Round, 2006). Quoted from
    memory, so it is only trusted because check 1c confirms it numerically."""
    c = np.cos(phi)
    return ipk / np.sqrt(2) * np.sqrt(2 * m * (np.sqrt(3) / (4 * PI) + c * c * (np.sqrt(3) / PI - 9 * m / 16)))


print("1. Ripple current the bridge puts into the bus capacitors")
MS = np.linspace(0.1, 1.0, 10)
PHIS = np.radians([0, 30, 60, 90, 120, 180])
worst_diff, worst_cf, worst_dc = 0, 0, 0
grid_sim = np.zeros((len(PHIS), len(MS)))
for a, phi in enumerate(PHIS):
    for b, m in enumerate(MS):
        i_in = bus_current(m, phi, 1.0)
        sim = i_in.std()
        hand, i_dc = ripple_hand(m, phi)
        grid_sim[a, b] = sim
        worst_diff = max(worst_diff, abs(sim - hand) / hand)
        worst_cf = max(worst_cf, abs(ripple_closed_form(m, phi) - hand) / hand)
        worst_dc = max(worst_dc, abs(i_in.mean() - i_dc))
print(f"   {len(MS) * len(PHIS)} cases: depth 0.1 to 1.0, current 0 to 180 degrees behind the voltage")
for name, val, tol in (("1a. ripple rms, worst disagreement, sim against hand", worst_diff, 0.02),
                       ("1b. steady (average) current, worst gap, per amp of phase", worst_dc, 0.005),
                       ("1c. textbook closed form against hand, worst", worst_cf, 0.005)):
    ok = val <= tol
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name:58s} {val:7.2%}  tol {tol:.1%}")

# Worst case, searched finely with the hand method, then simulated at that point.
fine_m = np.linspace(0.05, 1.0, 96)
hand_fine = np.array([ripple_hand(m, 0.0)[0] for m in fine_m])
M_WORST = fine_m[hand_fine.argmax()]
K_WORST = hand_fine.max()
print(f"   worst case: depth {M_WORST:.2f}, current in step with voltage: {K_WORST:.3f} A rms per amp of phase peak")
wave = {}
for ipk in (I_CONT, I_BURST):
    wave[ipk] = bus_current(M_WORST, 0.0, ipk)
    check(f"1d. worst ripple at {ipk:.0f} A phase peak", wave[ipk].std(), K_WORST * ipk, 0.02, "A rms")
with_motor = bus_current(M_WORST, 0.0, I_CONT, L_MOTOR).std()
print(f"INFO  with the motor's own ripple (16 uH) added, 30 A: {with_motor:.1f} A rms (not checked by hand)")
worst_motor, m_wm = max((bus_current(m, 0.0, I_CONT, L_MOTOR).std(), m) for m in MS)
print(f"INFO  the same, worst over depth: {worst_motor:.1f} A rms at depth {m_wm:.1f}")


# --- 2. Where that current goes ------------------------------------------
def network(f, n_bulk, c_bulk, esr_bulk, c_cer=C_CER, lead=True, esr_cer=ESR_CER):
    """Impedance of each of the three paths from the bridge's supply rail."""
    w = 2j * PI * f
    z_cer = (esr_cer + w * ESL_CER + 1 / (w * c_cer)) / N_CER
    z_bulk = w * L_TRACE + (esr_bulk + w * ESL_BULK + 1 / (w * c_bulk)) / n_bulk if n_bulk else np.full(f.shape, 1e12 + 0j)
    z_sup = R_SUPPLY + w * L_LEAD if lead else np.full(f.shape, 1e12 + 0j)
    return z_cer, z_bulk, z_sup


def split(i_in, n_bulk, c_bulk, esr_bulk, fmax=5e6, **kw):
    """Simulated: every harmonic of the switched waveform through the network."""
    spec = np.fft.rfft(i_in - i_in.mean())
    f = np.fft.rfftfreq(N, T[1])
    keep = (f > 0) & (f < fmax)
    zc, zb, zs = network(f[keep], n_bulk, c_bulk, esr_bulk, **kw)
    zp = 1 / (1 / zc + 1 / zb + 1 / zs)
    out = {}
    for key, z in (("cer", zc), ("bulk", zb), ("lead", zs), ("volt", None)):
        s = np.zeros_like(spec)
        s[keep] = spec[keep] * zp if z is None else spec[keep] * zp / z
        out[key] = np.fft.irfft(s, N)
    return out


def split_hand(i_rms, f_tone, n_bulk, c_bulk, esr_bulk):
    """Hand: treat all the ripple as one tone. Ceramics as C and R only; the
    bulk path as C, R and the inductance of the copper and cans in series."""
    w = 2 * PI * f_tone
    zc = complex(ESR_CER, -1 / (w * C_CER)) / N_CER
    zb = complex(esr_bulk, -1 / (w * c_bulk)) / n_bulk + 1j * w * (L_TRACE + ESL_BULK / n_bulk)
    zs = complex(R_SUPPLY, w * L_LEAD)
    zp = 1 / (1 / zc + 1 / zb + 1 / zs)
    return i_rms * abs(zp / zb), i_rms * abs(zp / zc), i_rms * abs(zp / zs), i_rms * abs(zp)


spec = np.abs(np.fft.rfft(wave[I_CONT] - wave[I_CONT].mean())) * np.sqrt(2) / N
freq = np.fft.rfftfreq(N, T[1])
band = lambda k: np.sqrt((spec[(freq > (k - 0.5) * FSW) & (freq < (k + 0.5) * FSW)] ** 2).sum())
bands = [band(k) for k in range(1, 9)]
total = wave[I_CONT].std()
print("\n2. How the worst-case ripple divides (30 A phase peak)")
print("   A consistency check, not evidence: both sides use the same impedance formulas,")
print("   the hand side at one frequency, the simulation at many. See README.md.")
print("   share of the ripple's power near each multiple of 20 kHz: "
      + ", ".join(f"{k}x {(b / total) ** 2:.0%}" for k, b in enumerate(bands[:4], 1)))
F_TONE = FSW * (1 + int(np.argmax(bands)))
print(f"   the hand method puts it all at {F_TONE / 1e3:.0f} kHz, the strongest")
print(f"   battery lead assumed {LEAD_LEN * 100:.0f} cm of twin wire: {L_LEAD * 1e9:.0f} nH by formula, {R_SUPPLY * 1e3:.0f} mOhm with the battery")

F_SLOW = 200e3   # Hz: the hand method is compared with the harmonics below this
CASES = {
    "as fitted (2 wet electrolytics)": (N_BULK_NOW, C_WET, ESR_WET),
    "proposed (6 hybrid)": (6, C_HYB, ESR_HYB),
}
rms = lambda x: float(np.sqrt(np.mean(x**2)))
store = {}
for label, (nb, cb, eb) in CASES.items():
    full = split(wave[I_CONT], nb, cb, eb)
    sim = split(wave[I_CONT], nb, cb, eb, fmax=F_SLOW)   # the part the hand method can see
    hb, hc, hs, hv = split_hand(total, F_TONE, nb, cb, eb)
    store[label] = full
    print(f"   {label}, harmonics up to {F_SLOW / 1e3:.0f} kHz:")
    check("   2a. current in all bulk capacitors together", rms(sim["bulk"]), hb, 0.15, "A rms")
    check("   2b. current in the battery lead (ripple only)", rms(sim["lead"]), hs, 0.25, "A rms")
    check("   2c. bus voltage ripple", rms(sim["volt"]), hv, 0.25, "V rms")
    print(f"INFO     ceramics, all six together: sim {rms(sim['cer']):.2f} A rms, hand {hc:.2f} (not checked: see README)")
    print(f"INFO     every harmonic to 5 MHz: bulk {rms(full['bulk']):.2f} A, ceramics {rms(full['cer']):.2f} A, "
          f"lead {rms(full['lead']):.2f} A, bus {rms(full['volt']):.2f} V rms, {np.ptp(full['volt']):.1f} V peak to peak")

# Does the ceramics' lost capacitance change the split?
a = rms(split(wave[I_CONT], *CASES["proposed (6 hybrid)"], c_cer=C_CER_LABEL)["cer"])
b = rms(store["proposed (6 hybrid)"]["cer"])
print(f"INFO  ceramics' share if they kept all 2.2 uF: {a:.2f} A rms; with 1.0 uF left: {b:.2f} A rms")
only = split(wave[I_CONT], 0, C_HYB, ESR_HYB)
print(f"INFO  with no bulk capacitors at all: bus ripple {rms(only['volt']):.1f} V rms, {np.ptp(only['volt']):.0f} V peak to peak")

# --- 3. Resonances --------------------------------------------------------
print("\n3. Resonances (frequencies where two parts trade energy and the ripple grows)")
f_scan = np.logspace(3, 7, 40001)


def peak_between(lo, hi, *args, **kw):
    zc, zb, zs = network(f_scan, *args, **kw)
    zp = np.abs(1 / (1 / zc + 1 / zb + 1 / zs))
    sel = (f_scan > lo) & (f_scan < hi)
    k = np.argmax(zp[sel])
    return f_scan[sel][k], zp[sel][k]


f_res = lambda l, c: 1 / (2 * PI * np.sqrt(l * c))
# 3a. Ceramics against the battery lead, if the bulk capacitors were left off.
f1, z1 = peak_between(2e4, 1e6, 0, C_HYB, ESR_HYB)
h1 = f_res(L_LEAD, N_CER * C_CER)
check("3a. ceramics with the lead, no bulk fitted", f1 / 1e3, h1 / 1e3, 0.05, "kHz")
print(f"INFO     that is {h1 / FSW:.1f} times 20 kHz; the impedance there peaks at {z1:.2f} ohm")
# 3b. Ceramics against the inductance of the path to the proposed bulk capacitors.
l_path = L_TRACE + ESL_BULK / 6 + ESL_CER / N_CER
f2, z2 = peak_between(2e5, 5e6, 6, C_HYB, ESR_HYB)
h2 = f_res(l_path, N_CER * C_CER)
check("3b. ceramics with the path to 6 hybrid capacitors", f2 / 1e3, h2 / 1e3, 0.10, "kHz")
print(f"INFO     that is {h2 / FSW:.0f} times 20 kHz; the impedance there peaks at {z2:.3f} ohm")
q2 = np.sqrt(l_path / (N_CER * C_CER)) / (ESR_CER / N_CER + ESR_HYB / 6)
print(f"INFO     sharpness (Q) by hand: {q2:.1f}. The sharp edges of the bus current ring here.")
low = split(wave[I_CONT], 6, C_HYB, ESR_HYB, esr_cer=0.005)
print(f"INFO     if the ceramics' resistance up there is 5 mOhm, not 35: ceramics {rms(low['cer']):.1f} A rms, "
      f"bus {np.ptp(low['volt']):.1f} V peak to peak")
# 3c. Bulk against the battery lead: series loop of lead and bulk.
for label, (nb, cb, eb) in CASES.items():
    f3 = f_res(L_LEAD, nb * cb)
    r_loop = R_SUPPLY + eb / nb
    q = np.sqrt(L_LEAD / (nb * cb)) / r_loop
    print(f"INFO  bulk with the lead, {label}: {f3 / 1e3:.1f} kHz by hand, Q {q:.2f} (under 0.5 means no ringing)")

# --- 4. Heating of the bulk capacitors ------------------------------------
print("\n4. Bulk capacitor current against the maker's ripple rating")
limit_hyb = RATING_HYB * FACTOR_HYB
print(f"   hybrid: {RATING_HYB} A at 100 kHz and 125 C, times {FACTOR_HYB} for 20 to 30 kHz = {limit_hyb:.2f} A each")
per_now = rms(store["as fitted (2 wet electrolytics)"]["bulk"]) / N_BULK_NOW
verdict("as fitted, 30 A, per capacitor (rating unverified)", per_now, RATING_WET, "A rms", must_pass=False)
print(f"INFO     heat in each: {per_now**2 * ESR_WET:.1f} W with the assumed {ESR_WET} ohm")
per_30 = rms(store["proposed (6 hybrid)"]["bulk"]) / 6
verdict("proposed 6 hybrid, 30 A all day, per capacitor", per_30, limit_hyb, "A rms", must_pass=True)
# Harsher: no help from the battery lead, and the motor's own ripple included.
harsh = rms(split(bus_current(m_wm, 0.0, I_CONT, L_MOTOR), 6, C_HYB, ESR_HYB, lead=False)["bulk"]) / 6
verdict("the same, motor ripple added and no help from the lead", harsh, limit_hyb, "A rms", must_pass=True)
per_60 = rms(split(wave[I_BURST], 6, C_HYB, ESR_HYB)["bulk"]) / 6
p30, p60 = per_30**2 * ESR_HYB, per_60**2 * ESR_HYB
rise = (p60 - p30) * T_BURST / HEAT_CAP_CAN
print(f"INFO  60 A burst: {per_60:.2f} A rms each, {p60:.2f} W each against {p30:.2f} W at 30 A")
verdict("60 A for 2 s: extra warming of one can (assumed 2 J/K)", rise, 5.0, "K", must_pass=True)
n_min = int(np.ceil(rms(store["proposed (6 hybrid)"]["bulk"]) / limit_hyb))
print(f"INFO  fewest hybrid capacitors that stay inside the rating at 30 A, by this model: about {n_min}")
print(f"INFO  wet electrolytics needed at the unverified 0.45 A each: about {int(np.ceil(per_now * N_BULK_NOW / RATING_WET))}")

# --- Plot ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))
for a, phi in enumerate(PHIS[:4]):
    line, = ax1.plot(fine_m, [ripple_hand(m, phi)[0] for m in fine_m], label=f"current {np.degrees(phi):.0f} degrees behind (hand)")
    ax1.plot(MS, grid_sim[a], "o", color=line.get_color())
ax1.set(xlabel="modulation depth (how much of the bus voltage is used)", ylabel="ripple, A rms per amp of phase peak",
        title="Ripple into the bus capacitors (dots: simulated)")
ax1.legend(fontsize=8)
for label, args, kw in (("as fitted", CASES["as fitted (2 wet electrolytics)"], {}),
                        ("6 hybrid", CASES["proposed (6 hybrid)"], {}),
                        ("ceramics only", (0, C_HYB, ESR_HYB), {})):
    zc, zb, zs = network(f_scan, *args, **kw)
    ax2.loglog(f_scan / 1e3, np.abs(1 / (1 / zc + 1 / zb + 1 / zs)), label=label)
for k in range(1, 9):
    ax2.axvline(20 * k, color="gray", lw=0.5, ls=":")
ax2.set(xlabel="frequency (kHz); dotted lines are multiples of 20 kHz", ylabel="impedance seen by the bridge (ohm)",
        title="What the bridge sees looking into the bus", xlim=(1, 1e4))
ax2.legend(fontsize=8)
fig.tight_layout()
fig.savefig(HERE / "bus_capacitors.png", dpi=100)

print()
print("ALL PASS" if all(results) else "SOMETHING FAILED")
sys.exit(0 if all(results) else 1)
