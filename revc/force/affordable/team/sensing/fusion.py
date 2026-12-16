"""Offline check: could motor current fill in the high-frequency band of a noisy Hall reading?

Complementary filter: F = LP_fc(hall) + HP_fc(current estimate). Its error is
LP_fc(hall noise) + HP_fc(current-estimate error). From sensorless.py data
(per-device in-sample current model, gm28, 1 kHz samples) compute the RMS of
HP_fc(current error) inside graded windows, and compare with the Hall noise
that the low-pass would remove. Offline only: no closed loop, true force used
only as a label. Hand calc for the Hall side: white noise sigma at rate f_out
through a first-order low-pass fc keeps sigma*sqrt(pi*fc/f_out).
"""
import numpy as np
from . import sensorless as s
from .. import common as c

GF = 0.00980665


def hp(x, fc, fs=1000.):
    a = np.exp(-2 * np.pi * fc / fs)
    y = np.zeros_like(x); lp = x[0]
    for i, v in enumerate(x):
        lp = a * lp + (1 - a) * v
        y[i] = v - lp
    return y


def main(n=8):
    dev = [s.collect(cs, "gm28", False) for cs in c.devices("development", n)]
    rows = []
    for fc in (5., 20., 50.):
        r = []
        for d in dev:
            th = s.fit([d], False)
            for tr in d:
                e = s.features(tr) @ th - tr["F"]
                r.append(np.sqrt(np.mean(hp(e, fc)[tr["graded"]] ** 2)) / GF)
        hall = .22 * np.sqrt(np.pi * fc / 770.)   # 2xMLX90393, 0.22 gf at 770 Hz (calc)
        rows.append(dict(fc_hz=fc, hp_current_rms_median_gf=float(np.median(r)),
                         hp_current_rms_max_gf=float(np.max(r)), hall_lp_noise_gf=float(hall)))
        print(f"fc {fc:4.0f} Hz: HP current-error RMS median {np.median(r):.2f} gf, max {np.max(r):.2f};"
              f" Hall noise kept by LP {hall:.3f} gf")

    c.save_csv(c.OUT / "sensing" / "fusion.csv", rows)


if __name__ == "__main__":
    main()
