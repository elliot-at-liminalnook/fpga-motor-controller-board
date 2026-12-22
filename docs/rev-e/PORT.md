# Put the amplifier by the load and keep the driver independent

**Offer expansion for direct measurements. A motor-only axis can omit it.** The two-channel version is the first candidate for a fingertip measuring normal force and shear. At 4,000 readings per second, a small amplifier cut the estimated time to average below 0.05 gram-force of electrical noise from 40.25 ms to 2 ms. The physical sensor itself can still be wrong by much more. See the [actual finger comparison](PORT-HAND.md) and [processor budget](OPTION.md).

## An observation describes what happened and when

Keep primary phase currents, motor angle, bus state, clock and independent trips local. Reserve a separate differential position input when output motion matters. A replaceable sensor board can report force, torque, tactile channels, temperature or motion. Separate a displacement encoder that times commutation from an optional observer. A stopped observer may reduce the available behaviors or require withdrawal according to the bound profile. It cannot keep a command alive.

The [executed receiver](../../reve/controller/observation.h) consumes a 32-byte little-endian message. Proposed classes 1–4 carry bridge forces, output torque, inertial measurements or application-specific readings respectively. Bind scale, sign, frame, valid range, channel ordering and calibration version to a unique nonzero installation ID in an independent profile. The code checks identity and timing. Unit conversion and plausibility belong to each profile. For example, the finger uses 2 µN per count, covering ±16.78 N. Omit channels explicitly in the profile. Use separate records for different capture times.

| Bytes | Meaning | Rejection |
|---|---|---|
| 0–3 | 0xE5, class, valid flag 1, zero status | Wrong type or bad health |
| 4–11 | Installation and consecutive 32-bit sequence starting at one | Changed installation, gap, replay, exhaustion |
| 12–15 | Center of the physical sample in microseconds, low 32 bits | More than 2 µs from separately timed event |
| 16–27 | Four signed 24-bit measurements | Entire record rejected on any failed check |
| 28–31 | CRC-32/ISO-HDLC of first 28 bytes | Accidental damage |

Keep full 64-bit time at the receiver, one clock-qualified event per period and a bounded arrival window. At 8 kHz the sequence lasts less than 6.22 days. Arrange a controlled rebind before exhaustion. The host cannot reset a latched fault by sending another reading. Call `ev_watch` even when nothing arrives. A missing first record needs a preconfigured start deadline. The simulation's finger adapter initializes on first delivery, so that adapter alone cannot catch absence at startup. Time-witness hardware and identity management remain proposals.

The [300 packet cases](PORT-TEST.md) agreed on the host and both Arm emulators. They include all 256 one-bit errors, signed endpoints, bad length, wrong installation, clock rollover, invalid time, gap, stale timestamp on a newly arriving packet and a valid-looking all-zero message. **The last message passed.** Neither time nor checksum establishes that the sensor told the truth. Swapping calibration data under an unchanged ID is also invisible. The [costs](../../reve/evidence/observations-costs.csv.gz) peaked at 421 instructions and 620/808 estimated clocks on M7, 422 instructions and 625/815 on M4 under middle/busy assumptions. Those clocks exclude scheduling.

## The bridge needs gain and an independent zero

For the [Phidgets 3132_0](https://www.phidgets.com/?prodid=223) rated 780 gram-force (gf), keep the [prior common-mode check](../rev-c/force/affordable/BRIDGE.md). At 3.3 V supply the converter with 128× gain cannot accept the bridge midpoint under 3.3 V excitation. Reduce excitation to 2.5 V or amplify externally. A differential stage with gain 301 using the [OPA2388](https://www.ti.com/lit/ds/symlink/opa2388.pdf#page=7) and unity converter gain can use 3.3 V excitation. Predicted full overload gives 0.969 V differential against a 1.2 V half-range. Reference tracking, resistor ratios, filtering, offset, stability and ratiometric compensation remain open.

| Samples per second | Direct noise per sample, gf | Amplified noise, gf | Amplified delay to half / 90% | Amplified noise after 2 ms, gf |
|---|---:|---:|---:|---:|
| 2,000 | 0.392 | 0.088 | 504 / 739 µs | 0.0489 |
| 4,000 | 0.471 | 0.106 | 379 / 544 µs | 0.0489 |
| 8,000 | 0.663 | 0.150 | 192 / 274 µs | 0.0497 |

These [root-mean-square estimates](../../reve/evidence/port-ranges.csv) use typical [ADS131M08 noise](https://www.ti.com/lit/ds/symlink/ads131m08.pdf#page=18) and the [two-channel ADS131M02](https://www.ti.com/lit/ds/symlink/ads131m02.pdf#page=15), 4.096 MHz modulator and the earlier white noise budget. Integrate three moving averages, each up to 1,024 samples, then combine two outputs for the 2 kHz case. Account for overlap before averaging. Add 4.79 µs low-frequency amplifier delay. These calculations omit aliasing from the drive, common supply noise, nonwhite drift and mounted cross-axis loading. Repeatability, hysteresis and nonlinearity each have a 0.39 gf published limit. Do not treat these as independent noise contributions.

## Spend bandwidth on freshness

Use local 20 Mbit/s synchronous serial or a dedicated point-to-point differential link. Separate data from timing and supervision. A 32-byte asynchronous record at 10 Mbit/s with one start and stop bit takes 32 µs. Four [SN65HVD75DR](https://jlcpcb.com/partdetail/C57928) transceivers provide two dedicated unidirectional pairs between endpoints. The second pair supplies a timing or supervision path. No shared diagnostic traffic may block a measurement. The [THVD1451](https://www.ti.com/lit/ds/symlink/thvd1451.pdf) is a full-duplex alternative. Power isolation, shielding, ground range, signal integrity, connector protection, physical aperture witness and the ability to align converter clocks need verification.

Using an example [STM32G431CBT6](https://www.st.com/resource/en/datasheet/stm32g431cb.pdf) at 160 MHz and a [480 MHz H743](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf), the [two- and eight-input timing estimates](../../reve/evidence/port-links.csv) are 49.68 and 56.88 µs including readout, modeled encoding and decoding and a 6 µs allowance. A regular 75 µs allocation and a 25 µs local allocation fit these costs. With no other drive load, alignment at 4 kHz still misses the 1 ms half-response screen on 9 of 500 phases remotely. At 8 kHz the worst 90% case is 904 µs. See [all phases](../../reve/evidence/port-phases.csv). The fully loaded processor changes that result.

The [dated assembly records](../../reve/evidence/port-parts.csv) price a two-channel converter, dual amplifier, processor and four transceivers at **$13.26** in individual component prices. The [converter](https://jlcpcb.com/partdetail/C2922448) and [processor](https://jlcpcb.com/partdetail/C529355) each appeared in the assembly catalog. The eight-channel converter adds $1.08 before further analog channels. Add sensing elements, regulated power, protection, clock, wiring, mounting, assembly and calibration. Do not double-count these parts in the earlier [installed estimates](PRICE.md). [Source revisions and locations](../../reve/reference/port.tsv) and [observed hashes](../../reve/evidence/port-sources.json) preserve the basis of the comparison.
