# Parallel research handover: affordable precision finger

**Status: in progress (16:50 EST, 2026-12-16).** This document is updated at each
checkpoint so that an interruption keeps the findings. The shared interface is
[team/README.md](../../../../revc/force/affordable/team/README.md). Investigator reports
appear in [team/](team/) as they are written.

## Baseline at handover (commit 44b2bb9)

- The paused agent's uncommitted fingertip side-load model, spring trials and
  blade elastica were committed unchanged as 44b2bb9. Its 43 unit tests pass.
- The affordable bench implements six of ten protocol families (1–5, 10). Lift,
  slip recovery, obstruction and release (6–9) are not implemented there.
- On 8 development devices the GM2804 profile with the mode 4 controller completed
  every family case the reference completed except one of four one-gram cases:
  mean retention 95.8% over six families. This profile keeps the reference's
  mechanics and bridge sensor, so it does not show that a cheaper finger works.

## Interim findings at 17:30 EST (unverified; independent reviews pending)

All results are simulations on the frozen single-finger bench (families 1–5, 10)
or on the new two-finger model (families 6–9), plus calculations. Nothing is a
physical measurement. Full detail and file paths: [team/BULLETIN.md](team/BULLETIN.md).

1. **The contact force sensor, not the motor, decides most families.** With a
   force sensor after the transmission, motor friction, backlash up to ~0.3 mm and
   unit spread barely matter for touch, fragile, hold, squeeze and track
   (mech, motors, calib, adversary). Sensorless current-plus-encoder force is
   limited to ~0.08–0.12 N by gear stiction, and temperature alone makes
   current ambiguous by ~7% of load (learn, sensing, adversary).
2. **Sensor specification that matters:** gain known to ~1% (one station point
   or a per-unit certificate), zero by a free-air tare before each approach,
   hysteresis ≲0.2 gf, creep ≲0.1–0.3% of load. Noise up to ~1 gf per 4 kHz
   sample, 1 kSPS and a few ms latency are tolerable (sensing, calib, embedded).
3. **Leading cheap design:** N20 10:1 gearmotor + printed 10:1 capstan +
   12-bit encoder on the motor shaft + dither ≈1.2–1.5× the measured friction
   band + Phidgets-class load cell + tare + low-friction hinge. On 96 unseen
   transfer devices it retains 93.9% [91.7–96.1] and fails only the one-gram
   family floor (66% < 75%). Priced at roughly $140–160 per accepted hinge on
   the full boundary (econ; labor and station are allowances).
4. **One-gram is a controller gap on relaxing surfaces.** An ideal motor fails
   the same cases; the reference controller passes them with the same signals.
5. **The reference's own one-gram success depends on a frictionless hinge.**
   With a realistic 4 mN ball-bearing hinge on both, the cheap dithered design
   completes more one-gram cases than the reference in absolute terms.
6. **$25 is impossible** (zero-labor floor ≈$55); **$50 is impossible with a
   force sensor** (≈$58 production floor). Labor and assembly dominate cost.
7. **Dither works only when sized to each unit's measured friction band** and
   re-sized as the gear wears; it depends on unmeasured gear presliding.
