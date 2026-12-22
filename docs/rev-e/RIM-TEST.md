# Compare two motion readings without knowing their starting offsets

**Can a coarse sensor on the wheel catch a dead motor-position path even when voltage also lies?** The [voltage check](MOVEMENT.md) produced 28 false withdrawals in 32 restrained cases. The [wheel's commercial harness](https://shop.odriverobotics.com/products/botwheels) carries the original position signals. Assume it can fail as one unit. Test a second pattern read separately from those wires.

## Geometry gives a tolerance before testing the controller

Propose 96 slots on a separate 60 mm radius target, two quadrature gates separated by four and a quarter pitches. Count all four transitions per slot. The 3,200 motor counts per turn have 0.1125° pitch. The witness's 384 transitions have 0.9375° pitch. In units of 0.0375° one gives 3 and the other 25. Normalize polarity with a marked, independently observed direction. Compare changes only. Integrate the signed difference in both directions starting at every possible reversal. No absolute zero is required.

Make these **installation assumptions** for the first test. The motor count has the simulated ±0.8 mrad cyclic error and nearest-count quantization. Every optical transition including disc, mounting, threshold and runout error must lie within 0.20 mm of its nominal location after removing one common offset. Channels observe the same motion within 50 µs. Bound speed by 18 rad/s. Assume no dropped or extra edges and no skips. No component specification establishes these conditions.

Across two samples, maximum disagreement during valid motion is the sum of one count, one witness pitch, twice each channel's systematic bound and twice the timing displacement. In degrees this gives

    0.1125 + 0.9375 + 2 × (0.0008 + 0.20/60 + 18 × 0.000050) × 180/π = 1.627°

Use an excursion threshold of 44 units or 1.65°. While count is fixed, another 0.9375° + 2 × (0.20/60 + 18 × 0.000050) × 180/π covers witness uncertainty. An additional two frames for sampling and action add 0.1032°. This gives a conditional motion bound of about 3.18° from a healthy sample to withdrawal during an uninterrupted freeze. At 15 pole pairs that adds less than 48° electrical, under the 55.49° left by the largest [simulated stationary offset](WHEEL-COUNT.md). This budget does not constrain other angle errors, torque decay, passive motion or stopping distance. Test the actual angle separately.

## Challenge the proposed veto

- Reproduce the earlier hot false withdrawals including the fixed shaft. Run previously unseen wheels 8540–8555, confirmation population, at the locked slower height setting. Count healthy moving and fixed runs, single and shared freezes, loss of the optical path, reversed routing, common loss and installation outside the assumed tolerance. Keep both primary count consumers frozen. Check prior torque reversal and balance loss separately. No diagnostic-only channel grants permission.
- Compare a separate hardware implementation against the signed arithmetic and unrestricted prefix extrema. Invalid signals, stale samples and out-of-order steps must not renew. Keep physically independent supply, clock, command withdrawal, wiring, transition quality and stop testing open.
- The [Vishay TCST2300 drawing, p.5](https://www.vishay.com/docs/81147/tcst2103.pdf#page=5) gives a minimum 3.0 mm slot, 0.25 mm aperture, 6.3 mm nominal body width and 24.5 mm mounting span. The two optical axes in this proposal are about 16.6 mm apart. A 1.4 mm disc with ±0.6 mm axial motion leaves 0.2 mm per side before further tolerance. No model of the wheel's internal clearances establishes a fit. The [original sourcing assessment](OPTICAL.md) leaves delays, stock, optical power and conditioning open. The supply and signal wires must stay separate.
