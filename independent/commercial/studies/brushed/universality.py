# SPDX-License-Identifier: MIT
"""What one power board for every joint costs, and what several bought classes cost instead.
Writes universality.json. Every input is in sources.tsv. Results are estimates unless labelled."""
import ast, csv, io, json, math, re, subprocess, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; PIN = "e77d0b55911ec8ecc0bdb2764d9eac2b570b7374"
sys.path.insert(0, str(ROOT))
def pinned(p): return subprocess.run(["git", "show", f"{PIN}:{p}"], cwd=ROOT, capture_output=True, text=True, check=True).stdout


# 1. Current sensing. N_PER_A turns finger-motor amperes into newtons at the fingertip.
N_PER_A = 0.02 * 10 * 0.7 / 0.035
# Noise in converter codes, low and high: n1 reads 1.9 to 2.2 usually and 4.2 to 4.7 on one channel at zero current; x1 has one figure.
BOARD = dict(c1=(2e-3, 30e3, 1.9, 4.7, "assumed equal to n1 in codes"), r5=(0.5e-3, 20e3, 1.9, 4.7, "assumed equal to n1 in codes"),
             n1=(0.5e-3, 20e3, 1.9, 4.7, "published"), x1=(0.5e-3, 15e3, 0.36 / 80.566e-3, 0.36 / 80.566e-3, "published"))

def code_A(R, gain=20): return 3.3 / (4096 * R * gain)
def slow_noise(per_sample_A, rate, band=100): return per_sample_A * math.sqrt(2 / 3) * math.sqrt(band / (rate / 2))   # white noise assumed

def sensing(dT=30):
    out = {}
    for k, (R, rate, low, high, basis) in BOARD.items():
        a = code_A(R)
        out[k] = dict(mA_per_code=1e3 * a, full_scale_A=1.4 / 20 / R, tip_N_per_code=a * N_PER_A, noise_0_100Hz_mA=[1e3 * slow_noise(n * a, rate) for n in (low, high)], noise_basis=basis,
                      gain40_mA_per_code=1e3 * code_A(R, 40), gain40_full_scale_A=1.4 / 40 / R,
                      drift_mA_30C=1e3 * 10e-6 * dT / R, sense_heat_W_at_30A=1.5 * 30**2 * R)
    for k, R, fs in (("project finger card", 5e-3, 8), ("project heavy card", 0.5e-3, 80)):
        out[k] = dict(mA_per_code=1e3 * fs / 32768, full_scale_A=fs, tip_N_per_code=fs / 32768 * N_PER_A, drift_mA_30C=1e3 * 10e-6 * dT / R, sense_heat_W_at_30A=1.5 * 30**2 * R)
    # The XL330 measures current at its supply input. Held still at 5 V: supply A = duty x motor A and duty = motor A x (5 / 1.47) / 5.
    out["XL330 servo"] = dict(supply_mA_per_code=1.0, friction_tip_N=0.011919956825702578 / 0.035, gear=288.4, motor_mA_if_supply_reads_100mA_at_stall=1e3 * math.sqrt(0.1 * 1.47))
    return out


# 2. A 6 V brushed motor behind a higher supply. Exact periodic current of an R-L winding at standstill.
def ripple(V, mean_A, f, R=4.49, L=250e-6):
    """Peak-to-peak and RMS from the closed-form exponentials; the switch gives V for D of the period, 0 for the rest."""
    D = mean_A * R / V; T = 1 / f; t = L / R
    if D > 1: return None
    a, b = math.exp(-D * T / t), math.exp(-(1 - D) * T / t)
    top = V / R * (1 - a) / (1 - a * b); low = top * b
    n = 4000; x = (np.arange(n) + .5) / n
    on = V / R + (low - V / R) * np.exp(-x * D * T / t); off = top * np.exp(-x * (1 - D) * T / t)
    rms = math.sqrt(D * np.mean(on**2) + (1 - D) * np.mean(off**2))
    return dict(peak_A=top, pp_A=top - low, rms_A=rms, heat_ratio=(rms / mean_A)**2, on_us=1e6 * D * T)

def stepped(V, mean_A, f, R=4.49, L=250e-6, n=20000):
    """Independent check: march the winding equation until it repeats."""
    D = mean_A * R / V; dt = 1 / f / n; i = 0.0; on = round(D * n); d = math.exp(-R * dt / L); periods = math.ceil(12 * L / R * f) + 2
    for _ in range(periods):
        hi = V / R + (i - V / R) * d**on; i = hi * d**(n - on)
    return dict(peak_A=hi, pp_A=hi - i)

def two_leg(V, mean_A, f, R=4.49, L=250e-6, n=40000, periods=None):
    """Two legs of a three-phase stage, centre-aligned at duties 1/2 +- D/2, marched in time. The winding sees two short pulses a period."""
    D = mean_A * R / V; x = (np.arange(n) + .5) / n; tri = np.abs(2 * x - 1)      # carrier
    v = V * ((tri < .5 + D / 2).astype(float) - (tri < .5 - D / 2)); d = math.exp(-R / (L * f * n)); i = 0.0
    k = d ** np.arange(n - 1, -1, -1); end = float((k * v).sum() * (1 - d) / R); i = end / (1 - d**n)      # start value that repeats
    cur = np.empty(n)
    for j in range(n): i = i * d + v[j] / R * (1 - d); cur[j] = i
    return dict(peak_A=float(cur.max()), heat_ratio=float((cur**2).mean()) / mean_A**2)

def brushed():
    rows = []
    for L in (65e-6, 250e-6, 650e-6):
        for V, f, who in ((6, 40e3, "6 V bridge, 40 kHz"), (12, 40e3, "12 V bridge, 40 kHz"), (24, 30e3, "c1-like, 24 V 30 kHz"), (24, 15e3, "x1-like, 24 V 15 kHz"), (48, 15e3, "x1-like, 48 V 15 kHz"), (48, 40e3, "48 V, 40 kHz")):
            rows.append(dict(case=who, L_uH=L * 1e6, volts=V, **ripple(V, 0.375, f, L=L), two_leg={k: v for k, v in ripple(V, 0.375, 2 * f, L=L).items() if k in ("peak_A", "heat_ratio")}, stuck_on_A=V / 4.49, stuck_on_W=V * V / 4.49,
                             us_to_1A=-1e6 * L / 4.49 * math.log(1 - 4.49 / V) if V > 4.49 else None))
    return rows


# 3. Boards, mass and money
def cards():
    rows = [r for r in csv.DictReader(io.StringIO(pinned("revc/evidence/economics-boards.csv"))) if r["name"] == "local" and r["board"].endswith("-m4")]
    pts = {}
    for r in rows: pts.setdefault(r["board"], {})[int(r["starts"])] = (float(r["per_good_USD"]), float(r["area_cm2"]), float(r["installed_g"]))
    def price(board, n):
        x = sorted(pts[board]); return float(np.interp(math.log(n), [math.log(k) for k in x], [pts[board][k][0] for k in x]))
    def fitted(board, n):         # second way: cost = a + b / n through the two nearest lots
        x = sorted(pts[board]); lo = max([k for k in x if k <= n] or x[:1]); hi = min([k for k in x if k >= n] or x[-1:])
        if lo == hi: return pts[board][lo][0]
        b = (pts[board][lo][0] - pts[board][hi][0]) / (1 / lo - 1 / hi); return pts[board][lo][0] + b * (1 / n - 1 / lo)
    out = dict(area_cm2={b: v[min(v)][1] for b, v in pts.items()}, mass_g={b: v[min(v)][2] for b, v in pts.items()}, lots={b: sorted(v) for b, v in pts.items()}, robots=[])
    for joints, mix in ((24, (8, 8, 8)), (48, (16, 16, 16)), (48, (24, 16, 8))):
        for robots in (1, 10, 100):
            need = lambda n: math.ceil(n * robots / 0.95)
            three = sum(n * price(b, need(n)) for n, b in zip(mix, ("P-m4", "arm-m4", "H-m4"))); one = joints * price("H-m4", need(joints))
            three2 = sum(n * fitted(b, need(n)) for n, b in zip(mix, ("P-m4", "arm-m4", "H-m4"))); one2 = joints * fitted("H-m4", need(joints))
            out["robots"].append(dict(joints=joints, mix=mix, robots=robots, three_sizes_USD=three, one_size_USD=one, extra_USD=one - three, extra_percent=100 * (one - three) / one, extra_percent_other_fit=100 * (one2 - three2) / one2))
    return out

def hand(n=16):
    """n drives in one hand, held 0.6 m from the shoulder."""
    kit = {"x1 board": (23.8, 56 * 56), "r5 board": (10.0, 40 * 40), "c1 board": (8.9, 38 * 38), "XL330, motor and gears included": (18.0, 20 * 34), "project heavy card": (90.95, 10444), "project finger card": (64.96, 7908)}
    return {k: dict(total_g=n * g, area_cm2=n * a / 100, shoulder_Nm=n * g / 1000 * 9.81 * 0.6) for k, (g, a) in kit.items()}

def bought():
    """Same maker and message set: x1 on every joint against c1 on the fingers. USD each at 10 and one-off."""
    return dict(r5_over_c1_per_finger_USD=[79 - 65, 89 - 69], x1_over_c1_per_finger_USD=[165 - 65, 175 - 69], fingers8=[8 * 100, 8 * 106], fingers24=[24 * 100, 24 * 106])

def heavy():
    """Can one bought board carry the project's heavy joint if peak torque and peak speed come together? Shaft power plus winding heat,
    against the maker's power table at the stock switching rate. Iron, switching and inductance are left out."""
    need = 60 * 0.08 * 8 * 12 + 1.5 * 60**2 * 0.039; phase_V = 0.08 * 8 * 12 / 1.5 + 60 * 0.039
    table = dict(c1=(51, 20, 28, 250, 41, 150), r4=(44, 100, 30, 900, 38, 400), r5=(34, 100, 26, 600, 32, 200), n1=(54, 100, 36, 1333, 44, 667), x1=(54, 120, 36, 1000, 44, 500))
    allowed = lambda t, V: None if V > t[0] else float(np.interp(V, (t[2], t[4]), (t[3], t[5])))
    return dict(needed_W=need, needed_phase_V=phase_V, needed_A=60, peak_A={k: t[1] for k, t in table.items()}, max_V={k: t[0] for k, t in table.items()},
                allowed_W={f"{V} V": {k: allowed(t, V) for k, t in table.items()} for V in (24, 36, 48)})

def robots():
    m = json.loads((ROOT / "architecture/model.json").read_text())["robots"]
    keep = ("moteus", "servo+moteus", "servo+smart", "smart", "custom lean")
    out = {k: {s: v[s]["likely"] for s in keep if s in v} for k, v in m.items()}
    for v in out.values():
        for s in ("servo+moteus", "servo+smart"):
            v[f"{s} saves"] = v["moteus"] - v[s]; v[f"{s} hours at $100"] = v[f"{s} saves"] / 100
    return out


# 4. Spares: units on the shelf so that a year's failures are covered with 95 % chance
def shelf(n, rate, cover=0.95):
    m = n * rate; k = 0; p = c = math.exp(-m)
    while c < cover: k += 1; p *= m / k; c += p
    return k

def spares():
    out = []
    for rate in (0.02, 0.05, 0.10):
        for mix in ((8, 8, 8), (24, 16, 8)):
            each = [shelf(n, rate, 0.95 ** (1 / 3)) for n in mix]; one = shelf(sum(mix), rate)
            out.append(dict(failures_per_year=rate, mix=mix, one_type=one, one_type_USD=one * 175, one_type_r5_USD=one * 89, three_types=sum(each), three_types_USD=sum(k * p for k, p in zip(each, (69, 94, 175)))))
    return out


# 5. Code: lines that hide the variety, and settings each family exposes
def loc(p):
    """Lines after Python rewrites the file one statement to a line, without comments or docstrings."""
    t = ast.parse(p.read_text())
    for n in ast.walk(t):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef)) and ast.get_docstring(n, clean=False) is not None: n.body = n.body[1:] or [ast.Pass()]
    return sum(1 for l in ast.unparse(t).splitlines() if l.strip())

def software():
    J = HERE / "onejoint"; V = ROOT / "vendor"
    bldc = (V / "bldc/datatypes.h").read_text(); mc = bldc[:bldc.index("} mc_configuration;")]; mc = mc[mc.rindex("typedef struct {"):]
    return dict(lines={p.stem: loc(p) for p in sorted(J.glob("*.py")) if p.stem != "__init__"}, test_lines=loc(ROOT / "tests/test_brushed_layer.py"), stand_in_lines=loc(HERE / "fakes.py"),
                vendor_moteus_library_raw_lines=sum(len((V / f"moteus/lib/python/moteus/{n}.py").read_text().splitlines()) for n in ("moteus", "multiplex", "protocol")),
                moteus_settings_documented=len(re.findall(r"^#+ `", (V / "moteus/docs/reference/configuration.md").read_text(), re.M)), vesc_motor_settings=mc.count(";"),
                vesc_hardware_headers=len(list((V / "bldc/hwconf").rglob("hw_*.h"))),
                moteus_board_families=5, moteus_family_tests=len(re.findall(r"family == \d", "".join(p.read_text() for p in (V / "moteus/fw").glob("*.[hc]*")))))


# 6. Bytes on the wire for one command and one full reading, from the adapters themselves
def wire():
    from studies.brushed.onejoint.core import Spec, Limits, Command, Mode
    from studies.brushed.onejoint import dynamixel_drive as dx, feetech_drive as ft
    from studies.brushed import fakes
    out = {}
    for k, cls, fake, extra, baud, back in (("Dynamixel XL330", dx.Dynamixel, fakes.FakeDynamixel(1, 0.354), {}, 4e6, 500e-6), ("Feetech ST3215", ft.Feetech, fakes.FakeFeetech(1), dict(stall_torque=2.94), 1e6, 0)):
        j = cls(Spec(1, Limits(0.3, 2, -1, 1), 0.354, extra=extra)); 
        if hasattr(j, "identify"): [j.receive(r, 0) for f in j.identify() for r in fake.feed(f)]
        [j.receive(r, 0) for f in j.poll() for r in fake.feed(f)]; j.start(Mode.POSITION)
        b = n = 0
        for f in j.command(Command(Mode.POSITION), 0) + j.poll():
            b += len(f.data)
            for r in fake.feed(f): b += len(r.data); n += 1
        out[k] = dict(bytes=b, replies=n, baud=baud, us_each=1e6 * b * 10 / baud, max_Hz_16=1 / (16 * b * 10 / baud), max_Hz_16_default_reply_delay=1 / (16 * (b * 10 / baud + n * back)))
    return out


def everything():
    return dict(pin=PIN, sensing=sensing(), heavy=heavy(), brushed=brushed(), cards=cards(), hand16=hand(), bought=bought(), robots=robots(), spares=spares(), software=software(), wire=wire())

if __name__ == "__main__":
    r = everything(); (HERE / "universality.json").write_text(json.dumps(r, indent=1) + "\n"); print(json.dumps(r, indent=1))
