"""Candidate low-cost force sensors expressed as bench rig fields.

Each candidate replaces only the force-reading fields of common.cheap()
(gm28 drive, mode-4 controller). The bench force sensor reads the force
transmitted through the face (contact-side), so every candidate here is
modelled as if mounted at the contact. Mechanical side effects (series
compliance of a sensing spring, packaging, cable routing) are NOT modelled
in this bench; see SENSING.md.

Rig field meaning (sim/measure.hpp):
  force_rms   N rms added once per output sample (after a 3rd-order CIC)
  force_period  ticks of 50 us per output sample (bench limit 1..100)
  latency     extra ticks of delay (bench limit 0..100)
  force_code  quantization step N
  beta        gain (1 = exact); bias N zero error
  memory      hysteresis: +-memory N over a 0.2 N reversal width
  relax       fraction of a 0.35 s relaxing (creep-like) term
  nonlin      N at full scale, quadratic
Unit conversions: 1 gf = 0.00980665 N.

PRICES (source-price, 2026-12-16, batch of eight fingers): TMAG5273A1QDBVR
$3.386 at 1-9, $2.6378 at 30+ (LCSC C3716049, read in a browser by the econ
investigator, team/econ/prices.csv; an earlier search snippet of $1.33 was
WRONG and is not used). Magnet: K&J D21B-N52 1/8 x 1/16 in disc, $1.68 per
10-pack -> $0.168 (team/econ/prices.csv). MLX90393 $2.39 at 1 (LCSC C2649492, econ bulletin 17:01; an earlier $2.13 figure was a search-engine
snippet of DigiKey MX/BR USD pages). HX711 $0.50 and FSR400 ~$8.50
are search snippets: UNVERIFIED. Spring steel, passives, optical sensor:
ALLOWANCES.

Provenance of every number is in SOURCE. "calc" = our calculation from the
cited datasheet; "assume" = engineering assumption, not from a datasheet.
"""
from __future__ import annotations
GF = 0.00980665

# Bridge sensitivities (BRIDGE.md, Phidgets 3132_0 drawing: 800 uV/V at 780 gf)
UV_PER_GF_33 = 800e-6 * 3.3 / 780 * 1e6     # 3.385 uV/gf at 3.3 V excitation

CANDIDATES = {
    # 0. The bench default: Phidgets 3132_0 + OPA2388 + ADS131M04 at 4 kSPS.
    "bridge_amp": dict(
        rig=dict(force_rms=.00104, force_period=5, memory=.0019, nonlin=.0038),
        cost_usd=dict(bar=6.00, preamp=3.84, adc_share=7.14 / 4, passives=1.0),
        SOURCE="BRIDGE.md: 0.106 gf one-sample noise (calc, OPA2388 SBOS777D + ADS131M04 "
               "SBAS890D). Phidgets 3132_0 listing: hysteresis 0.39 gf max -> memory 0.0019 N "
               "half-width; nonlinearity 0.39 gf max -> nonlin 0.0038 N. Bar $6 (Phidgets, "
               "2026-12-16), OPA2388 $3.84, ADS131M04 $7.14/4 (DigiKey 2026-12-16, prices.csv)."),
    # 1. Same bar on an HX711 at 80 SPS. The bench cannot represent a 12.5 ms
    # period (limit 5 ms); we model 200 Hz + 5 ms latency, an OPTIMISTIC bound.
    "bridge_hx711_bound": dict(
        rig=dict(force_rms=90e-9 / (UV_PER_GF_33 * 1e-6) * GF, force_period=100, latency=100,
                 memory=.0019, nonlin=.0038),
        cost_usd=dict(bar=6.00, adc=0.50, passives=0.5),
        SOURCE="HX711 datasheet (Avia, sparkfun copy) p.2: 90 nV rms input noise at gain 128, "
               "80 SPS; output settling 50 ms at 80 SPS. 90 nV / 3.385 uV/gf = 0.027 gf (calc). "
               "Period and settling clipped to bench limits (100 ticks): optimistic. "
               "HX711 ~$0.50 at 1 (LCSC C6705483 listing via search, 2026-12-16)."),
    # 2. Same bar on NAU7802 at 320 SPS (3.125 ms). Noise at 320 SPS not
    # published in what we read; assume white scaling from 150 nV at 80 SPS.
    "bridge_nau7802": dict(
        rig=dict(force_rms=300e-9 / (UV_PER_GF_33 * 1e-6) * GF, force_period=62, latency=62,
                 memory=.0019, nonlin=.0038),
        cost_usd=dict(bar=6.00, adc=2.07, passives=0.5),
        SOURCE="NAU7802 rev 2.7 p.4 (via BRIDGE.md): 150 nV at 80 SPS gain 128; x2 at 320 SPS is "
               "an ASSUMPTION (white noise). One-sample conversion latency assumed. $2.07 "
               "(DigiKey, prices.csv 2026-12-16)."),
    # 3. Hall sensor on a 15 N/mm spring (0.5 mm at 7.5 N), TMAG5273A1, 1x
    # conversions read ~16 kSPS, averaged 4 per 4 kHz output.
    "hall_tmag_fast": dict(
        rig=dict(force_rms=5.84 / 2 * GF, force_period=5, memory=.002, beta=.99),
        cost_usd=dict(hall=3.386, magnet=0.168, spring_steel=0.50, passives=0.3),
        SOURCE="hall.py: TMAG5273 SLYS045C sec 5.7 p.8 Z noise 68 uT (1x), N42 disc 3x2 mm, "
               "0.5 mm deflection -> 5.84 gf per conversion (calc); mean of 4 -> 2.9 gf. "
               "Spring hysteresis 0.002 N ASSUMED (steel flexure, unmeasured). beta .99 from "
               "Br tempco -0.12 %/C x ~8 C away from calibration (E-Magnets UK data sheet). "
               "TMAG5273A1QDBVR $1.33 (DigiKey SG via search 2026-12-16); magnet, spring ASSUMED."),
    # 4. Same, 32x on-chip averaging (825 us), 1.2 kHz output.
    "hall_tmag_avg": dict(
        rig=dict(force_rms=.94 * GF, force_period=17, latency=8, memory=.002, beta=.99),
        cost_usd=dict(hall=3.386, magnet=0.168, spring_steel=0.50, passives=0.3),
        SOURCE="TMAG5273 sec 5.7 p.8: 11 uT rms at CONV_AVG=101b; sec 5.11 p.10: 825 us. "
               "hall.py -> 0.94 gf (calc). Latency: half the averaging window (calc)."),
    # 5. Softer 7.5 N/mm spring (1 mm at 7.5 N) with MLX90393 1.3 ms.
    "hall_mlx_soft": dict(
        rig=dict(force_rms=.46 * GF, force_period=26, latency=13, memory=.002, beta=.99),
        cost_usd=dict(hall=2.39, magnet=0.168, spring_steel=0.50, passives=0.3),
        SOURCE="MLX90393 rev 012 Fig. 3 p.16: ~7.7 uT rms Z at 1.3 ms (read from plot). "
               "hall.py 1.0 mm deflection -> 0.46 gf (calc). $2.13 (DigiKey MX/BR USD via search "
               "2026-12-16). 1 mm compliance at the contact NOT modelled in the bench."),
    # 6. Reflective optical sensor (TCRT5000 class) on a 15 N/mm flexure,
    # MCU 12-bit ADC. All noise numbers are ASSUMPTIONS from a budget.
    "optical_flexure": dict(
        rig=dict(force_rms=1.3 * GF, force_period=5, memory=.002, beta=.99, bias=.001),
        cost_usd=dict(sensor=1.00, flexure=0.50, passives=0.3),
        SOURCE="TCRT5000 Vishay 83760 rev 1.7 Fig. 9 p.4: relative current falls ~60 %/mm on the "
               "near side (read from plot); Fig. 5 p.3: CTR ~0.1-0.3 %/C near 25 C. ASSUMED 1 V "
               "signal on a 12-bit ADC with 1 LSB rms -> 1.3 um -> 2 gf per sample, 1.3 gf at "
               "4 kHz (calc). bias 0.1 gf from in-task LED drift ASSUMED. Price $1 ALLOWANCE."),
    # 7. Force-sensing resistor (Interlink FSR 400). Datasheet kills 1 gf.
    "fsr400": dict(
        rig=dict(force_rms=.003, force_period=5, memory=.05, relax=.05, beta=.94, bias=.02),
        cost_usd=dict(fsr=8.50, divider=0.2),
        SOURCE="Interlink FSR 400 datasheet p.2: actuation ~0.2 N min, hysteresis +10 %, "
               "repeatability +-2 % (part) +-6 % (part to part), drift <5 %/log10(time). "
               "memory 0.05 N = 10 % of 1 N /2 (calc); bias 0.02 N stands in for the 0.2 N "
               "dead zone near zero (ASSUMED; the bench has no dead-zone field, so this is "
               "OPTIMISTIC). ~$8.50 (DigiKey CA 11.77 CAD via search, 2026-12-16)."),
    # 8. Magnetic skin, normal-force use (real-data result, SKINS.md).
    "magnetic_skin": dict(
        rig=dict(force_rms=.02, force_period=10, memory=.05, beta=.95, relax=.05),
        cost_usd=dict(magnetometers=5 * 2.39, skin=2.0, passives=0.5),
        SOURCE="SKINS.md (real recorded data, Haskell CC BY 4.0): 14.98 gf RMS on a new skin "
               "after five-press calibration; 3.88 gf RMS for 0-20 gf steps. Split into noise "
               "0.02 N + hysteresis 0.05 N + gain 5 % is OUR ASSUMPTION reproducing ~15 gf RMS "
               "at 1 N. Five MLX90393-class pickups."),
    # 9. No force sensor: motor current only, gm28. Friction band as
    # hysteresis (sensorless.py measured 8-20 gf RMS in-sample).
    "sensorless_gm28": dict(
        rig=dict(force_rms=.01, force_period=5, memory=.10, bias=.02),
        cost_usd=dict(none=0.0),
        SOURCE="sensorless.py (simulation): per-device calibrated current model leaves 8-20 gf "
               "RMS. Proxy: memory 0.10 N = dry 0.079 N + 0.042 x 1 N (prototype.configuration, "
               "calc); bias 0.02 N, noise 0.01 N ASSUMED. Proxy is OPTIMISTIC: a real sensorless "
               "loop also loses the friction-free contact detection."),
    # 10. Range-limited Hall resolution (hall.py: sigma_F ~ F_fullscale x
    # sigma_B / field span). Two MLX90393 averaged, sensing span cut to 5 N
    # with a hard mechanical stop above it (stop NOT modelled).
    "hall_mlx_x2_stop": dict(
        rig=dict(force_rms=.46 * (5 / 7.5) / 2**.5 * GF, force_period=26, latency=13,
                 memory=.002, beta=.995),
        cost_usd=dict(hall=2 * 2.39, magnet=0.168, spring_steel=0.50, stop=0.2, passives=0.5),
        SOURCE="hall.py scaling (calc): 0.46 gf x 5/7.5 / sqrt(2) = 0.22 gf per 1.3 ms. beta .995 "
               "ASSUMES temperature compensation of Br with the on-chip thermometer to 0.5 %."),
    # 11. Four TMAG5273 at 32x averaging (cheapest chip, sqrt(4) noise cut).
    "hall_tmag_x4": dict(
        rig=dict(force_rms=.94 / 2 * GF, force_period=17, latency=8, memory=.002, beta=.995),
        cost_usd=dict(hall=4 * 2.6378, magnet=0.168, spring_steel=0.50, passives=0.6),
        SOURCE="hall_tmag_avg with four sensors averaged (calc, independent noise ASSUMED)."),
    # 12. Sensitivity check: hall_mlx_x2_stop with a perfectly elastic spring.
    "hall_x2_no_hysteresis": dict(
        rig=dict(force_rms=.46 * (5 / 7.5) / 2**.5 * GF, force_period=26, latency=13, beta=.995),
        cost_usd=dict(hall=2 * 2.39, magnet=0.168, spring_steel=0.50, stop=0.2, passives=0.5),
        SOURCE="As hall_mlx_x2_stop with memory 0: isolates the ASSUMED spring hysteresis."),
    # 13. hall_mlx_x2_stop made stiff enough for the 8 mm travel budget:
    # 15 N/mm (0.33 mm at 5 N), 1 x 1 mm magnet at ~1.4 mm (hall.py: 0.31 gf
    # per conversion at 1 N, /sqrt(2) for two sensors = 0.22 gf). The spring's
    # compliance and the sensing-side tip mass ARE modelled (compliance.py).
    "hall_x2_stiff": dict(
        rig=dict(force_rms=.22 * GF, force_period=26, latency=13, memory=.002, beta=.995),
        beam_k=15000.,
        cost_usd=dict(hall=2 * 2.39, magnet=0.20, spring_steel=0.50, stop=0.2, passives=0.5),
        SOURCE="hall.design(0.33 mm, fmax 5 N, R .5 mm, L 1 mm, MLX 7.7 uT) = 0.309 gf (calc); "
               "1 mm magnet price ALLOWANCE $0.20; compliance 15 N/mm in the bench."),
    # 14. Leader-spec Hall option: hall_x2_stiff with spring hysteresis held to
    # +-0.1 gf (the requirement found by decompose.py; ASSUMED achievable).
    "hall_x2_stiff_lowhyst": dict(
        rig=dict(force_rms=.22 * GF, force_period=26, latency=13, memory=.001, beta=.995),
        beam_k=15000.,
        cost_usd=dict(hall=2 * 2.39, magnet=0.20, spring_steel=0.50, stop=0.2, passives=0.5),
        SOURCE="hall_x2_stiff with memory 0.001 N (requirement, not a measurement)."),
    # 15. Leader-spec bar: bridge_amp with a 0.5 % residual gain error after
    # the station (or per-unit trim); run with flip=True as well.
    "bridge_cal": dict(
        rig=dict(force_rms=.00104, force_period=5, memory=.0019, nonlin=.0038, beta=.995),
        cost_usd=dict(bar=6.00, preamp=3.84, adc_share=7.14 / 4, passives=1.0),
        SOURCE="bridge_amp + beta 0.995: residual gain after calibration (ASSUMED 0.5 %)."),
}


def apply(q, name, flip=False):
    """Profile -> Profile with candidate sensor `name` installed (rig fields and,
    for spring designs, the sensing-spring compliance). Use on any drive's
    profile, e.g. apply(common.cheap(case, "gm28"), "hall_x2_stiff").
    flip=True applies the opposite-sign gain/zero error (test both)."""
    from .compliance import beam
    r = rig(name)
    if flip:
        r = flipped(r)
    k = CANDIDATES[name].get("beam_k")
    return q.modify(rig=r, world=beam(q.device, k) if k else None)


def flipped(r):
    """Opposite-sign gain and zero errors: candidates must survive both signs."""
    r = dict(r)
    if "beta" in r: r["beta"] = 2. - r["beta"]
    if "bias" in r: r["bias"] = -r["bias"]
    return r


def rig(name):
    return dict(CANDIDATES[name]["rig"])


def cost(name):
    return round(sum(CANDIDATES[name]["cost_usd"].values()), 2)


def c_pops():
    from .. import common as c
    return c.OPTIMIZER_POPS


def main(n=24, start=0, pop="development", names=None, no_ref=False):
    """Score each candidate on n devices; reference rows from the same devices."""
    import time
    from .. import common as c
    from .sweep import score, OUT
    from .compliance import beam
    cases = c.devices(pop, n, start)  # pop may be train/tune/development only
    rows = [] if no_ref else score(c.reference, cases, "reference")
    for name in names or CANDIDATES:
        t = time.time()
        k = CANDIDATES[name].get("beam_k")
        mk = (lambda cs, rr: c.cheap(cs).modify(rig=rr, world=beam(cs, k) if k else None))
        r = score(lambda cs: mk(cs, rig(name)), cases, name)
        rows += r
        ok = {k: sum(x["success"] for x in r if x["family"] == k) for k in c.FAMILIES}
        print(name, cost(name), ok, f"{time.time()-t:.1f}s", flush=True)
        if "beta" in CANDIDATES[name]["rig"] or "bias" in CANDIDATES[name]["rig"]:
            r = score(lambda cs: mk(cs, flipped(rig(name))), cases, name + "_flip")
            rows += r
            print(name + "_flip", {k: sum(x["success"] for x in r if x["family"] == k)
                                   for k in c.FAMILIES}, flush=True)
    c.save_csv(OUT / f"candidates_{pop}_{start}_{n}{'_' + '_'.join(names) if no_ref else ''}.csv", rows)


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    noref = "--noref" in a
    pop = "development"
    if "--pop" in a:
        i = a.index("--pop"); pop = a[i + 1]; del a[i:i + 2]
    assert pop in c_pops(), "optimizer populations only"
    a = [x for x in a if x != "--noref"]
    main(int(a[0]) if a else 24, int(a[1]) if len(a) > 1 else 0, pop=pop, names=a[2:] or None,
         no_ref=noref)
