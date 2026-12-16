"""Signal budget for a Hall-effect sensor reading the deflection of a series spring.

A small axially magnetised disc magnet rides on a calibrated spring (stiffness
k) between the finger pad and the finger body. A 3-axis Hall sensor faces it
along the axis. Force F moves the magnet by F/k towards the sensor.

Sources (all read 2026-12-16, files in revc/out/affordable/team/sensing/datasheets):
  TMAG5273 (TI SLYS045C, rev. April 2026), sec. 5.7 p. 8, sec. 5.11 p. 10:
    A1 range +-40 mT, Z noise 68 uT rms (CONV_AVG=000b, 50 us conversion,
    20 kSPS single axis), 11 uT rms (CONV_AVG=101b, 32x, 825 us),
    offset drift 3 uT/C typ (10 max), sensitivity error drift +-5 % typ,
    linearity 0.10 %.
  MLX90393 (Melexis rev. 012, 2025-11-18) Fig. 3 p. 16 (read from plot):
    Z noise ~7.7 uT rms at 1.3 ms conversion, ~2.5 uT at ~4.5 ms, highest gain.
  NdFeB N42: Br ~1.3 T (Indigo Instruments N42 spec page), reversible
    temperature coefficient of Br -0.12 %/C (E-Magnets UK neodymium data
    sheet). Supplier typical values, not a specific purchased part.
On-axis field of a uniformly magnetised cylinder (textbook magnetostatics):
  B(z) = Br/2 * [(z+L)/sqrt(R^2+(z+L)^2) - z/sqrt(R^2+z^2)]

Calculation only. It excludes stray fields from the motor (a gm28 gimbal
motor has its own magnets), magnet tilt, off-axis loads, spring creep and
hysteresis, and the sensor's own package stress.
"""
from __future__ import annotations
import numpy as np

GF = 0.00980665
BR = 1.30          # T, N42 nominal
TC_BR = -0.0012    # 1/C


def field(z, R=1.5e-3, L=2.0e-3, Br=BR):
    """On-axis flux density (T) at distance z (m) from the magnet face."""
    return Br / 2 * ((z + L) / np.sqrt(R**2 + (z + L)**2) - z / np.sqrt(R**2 + z**2))


def gap_for(B, R=1.5e-3, L=2.0e-3):
    """Distance (m) at which the on-axis field equals B (bisection)."""
    lo, hi = 0.0, 0.05
    for _ in range(80):
        mid = .5 * (lo + hi)
        if field(mid, R, L) > B: lo = mid
        else: hi = mid
    return .5 * (lo + hi)


def design(deflection_mm, fmax=7.5, bmax=.038, noise_uT=68., f_op=1.0, R=1.5e-3, L=2.0e-3,
           offset_drift_uT=3.0):
    """Force noise (gf rms per conversion) and drift for one spring choice.

    The closest approach (at fmax) sits at the field bmax inside the +-40 mT
    range. Operating point f_op. Returns a dict of derived quantities.
    """
    d = deflection_mm * 1e-3
    k = fmax / d                                 # N/m
    z_min = gap_for(bmax, R, L)
    z = z_min + d * (1 - f_op / fmax)            # gap at the operating force
    h = 1e-7
    S = (field(z - h, R, L) - field(z + h, R, L)) / (2 * h)   # T per m of approach
    Bop = field(z, R, L)
    sigma_F = k * noise_uT * 1e-6 / S
    drift_mag = k * abs(TC_BR) * Bop / S        # N/C from magnet remanence (zero shift)
    drift_off = k * offset_drift_uT * 1e-6 / S  # N/C from Hall offset drift
    B0 = field(z_min + d, R, L)                  # field at zero force
    return dict(deflection_mm=deflection_mm, k_N_per_mm=k / 1000, gap_mm=z * 1e3,
                field_mT=Bop * 1e3, slope_mT_per_mm=S, field_span_mT=(bmax - B0) * 1e3,
                noise_gf=sigma_F / GF, drift_magnet_gf_per_C=drift_mag / GF,
                drift_offset_gf_per_C=drift_off / GF)


def averaged(noise_gf, conversion_s, window_s):
    """White-noise mean of independent conversions over a window."""
    n = max(1, int(round(window_s / conversion_s)))
    return noise_gf / np.sqrt(n)


def table():
    rows = []
    for chip, noise, conv in (("TMAG5273A1 1x", 68., 50e-6), ("TMAG5273A1 32x", 11., 825e-6),
                              ("MLX90393 1.3ms", 7.7, 1.3e-3)):
        for defl in (.1, .25, .5, 1.0):
            d = design(defl, noise_uT=noise)
            d.update(chip=chip, conversion_ms=conv * 1e3,
                     mean_45ms_gf=averaged(d["noise_gf"], conv, .045),
                     mean_2ms_gf=averaged(d["noise_gf"], conv, .002))
            rows.append(d)
    return rows


if __name__ == "__main__":
    from .. import common as c
    rows = table()
    c.save_csv(c.OUT / "sensing" / "hall_budget.csv", rows)
    for r in rows:
        print("%-15s defl %.2f mm k %5.1f N/mm gap %.2f mm slope %5.1f mT/mm noise %6.2f gf "
              "45ms %5.3f gf  magnet drift %5.2f gf/C offset drift %5.2f gf/C" % (
                  r["chip"], r["deflection_mm"], r["k_N_per_mm"], r["gap_mm"], r["slope_mT_per_mm"],
                  r["noise_gf"], r["mean_45ms_gf"], r["drift_magnet_gf_per_C"],
                  r["drift_offset_gf_per_C"]))
