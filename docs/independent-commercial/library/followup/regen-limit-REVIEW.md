# Review of the moteus regeneration limit page

**The main claim stands. The size of the benefit does not.** The setting adds a heating current, and each current has its own 60 A limit, so 85 A is possible. But the page assumes that the drive knows the motor's angle perfectly. In the maker's simulated drive the angle runs one control step ahead. By hand, that explains the 17 W the page could not explain. It also means a setting of 0 may still return energy.

**Three changes matter most:**
1. Do not promise that `0` keeps ordinary lowering off a bench supply. With the maker's simulated timing we get about 24 W *returned* at 6 rad/s, where the page has 7.8 W *drawn*.
2. Do not check this feature with the drive's own `power_W` reading. In that timing it hides 26 W out of 57 W.
3. At its limit, the drive reports code 99 and not 104.

Nothing was run or measured. All sums are by hand. "Pin" is the saved maker's source, commit `dfd74db`; "control" is its `fw/bldc_servo_control.h`. The page reviewed is [regen-limit.md](regen-limit.md).

## Verdict per finding

| Page item | Verdict | Our evidence |
|---|---|---|
| Sums A to E | Arithmetic right, for a perfect angle | All redone: 896, 146, 750, 604 W; 32 and 52 A; 0.98 × I; 6.2 V; 1,183 W |
| 1. Braking order left alone | **Holds** for the order. The real braking current can still shift | Control 1431-1493; see "The missing angle" |
| 2. Units and signs | **Holds** | 1.5 ÷ √3 × 60 ÷ 2π = 8.27; ÷ 100 = 0.083 N·m/A |
| 3. Separate limits, 85 A | **Holds** | Control 1053-1055, 1094-1104. The maker's current main branch does the same (read through a page-summary tool) |
| 4. At 0 the drive draws power | **Not safe to rely on** | True for a perfect angle only |
| 5. Power, heat and voltage limits | **Holds**, one gap | Speeds redone: 17.8 and 19.8 rad/s. The drive judges power with the biased figure below, so real speeds will differ |
| 6. Heating current served first | **Holds** as code; effect still inference | Redone: circle at about 24 rad/s (37.8 V) and 16 rad/s (24 V). At 37.8 V the power limit acts first, from 18 rad/s |
| 7. Late, and off after a fault | **Holds** | Redone: 0.245 J, 28.3 V |
| 8. Flux braking does not add | **Holds** | 44.8 V + 60 A × 0.025 Ω = 46.3 V |
| 9. Reports code 104 | **Partly wrong** | See "Code 99" |
| 10. Current check must allow 1.41 | **Holds** | 2 × 60 = 120 A; 1.4 × 60 = 84 A, just under 85 A |
| 11. Unexplained 17 W | **Explained, by hand** | See below |
| 12. No published measurement | **Holds**, still weak | One more search on the setting's name found only the maker's guides. Two searches in all |

## The missing angle

**Take-away: the page's 17 W gap is mostly a reporting error, and the true returned power is higher than either figure.**

Two facts from the code:
- **The angle leads by one step.** The angle filter compares its value with the encoder, then moves it on by one step (pin, `fw/motor_position.h:1300-1310, 1359`). At steady speed the angle used is therefore one step ahead of the encoder reading.
- **The voltage arrives late.** The simulated drive applies each voltage one step after it is worked out (pin, `fw/test/simulation_fixture.h:591-609`). It is then held for a step. On average it acts 1.5 steps after the current was sampled.

We found no correction for either in the voltage path (control 868-917).

**Redoing the maker's saturated test** (60 turns/s, 7 pole pairs, 30 kHz):

| Step | Sum | Result |
|---|---|---:|
| Electrical speed | 377 × 7 | 2,639 rad/s |
| One step of angle | 2,639 ÷ 30,000 | 0.088 rad |
| True braking current, set by torque | (0.5 − 0.0113) ÷ 0.0273 | 17.9 A |
| True heating current, after the angle error | 40 A order, turned by 0.088 rad | 38.6 A |
| Heat | 1.5 × 0.047 × (17.9² + 38.6²) | 128 W |
| **True returned power** | 188.5 − 4.3 − 128 | **57 W** |
| Reading error from 1.5 steps | 192 × sin(0.132) | 25 W |
| **Power the drive reports** | 57 × 0.991 − 25 | **31 W** |

The maker's test expects 31.6 W. Its comment credits "cross-coupling voltage effects", without a sum.

**Second check.** In the maker's 60 turns/s, 0.15 N·m, 20 W case, the same method gives 15.9 W reported. The test accepts 15 to 24 W. The true figure would be 33 W, against a setting of 20 W.

- Type: code reading and estimate. Confidence: high that the simulated drive has this timing; medium-high that it explains the gap, because two cases fit. Nobody has run it.
- **Limit:** a real encoder has its own delay, which could cancel some or all of the lead. We did not look up that delay. The reading error depends on voltage delay, not on the encoder, so it is more likely to carry over to hardware.

## What it does to our joint

Same timing at our 20 kHz. These are estimates for a simulated drive, not for hardware.

**Ordinary lowering, 13.9 A, 6 rad/s at the joint, setting 0.** One step is 1,800 ÷ 20,000 = 0.09 rad.
- The loop orders about 10.1 A of braking and 43 A of heating. The angle error supplies the rest of the torque.
- Real currents: 13.9 A and 42 A. Heat: 0.0407 × (13.9² + 42²) = 80 W.
- Returned: 104 − 80 = **24 W**. The page says 7.8 W is drawn.
- 24 W takes 2.2 mF from 24 to 30 V in 0.36 ÷ 24 = 15 ms.

**Full braking, 60 A order, 12 rad/s.** One step is 0.18 rad.

| Setting | Real braking / heating current | Truly returned | Drive would report |
|---|---|---:|---:|
| `nan` | 59 A / 11 A the other way | 736 W | 802 W |
| `0` | 70 A / 48 A | 750 W | 633 W |

So at this speed the setting might save nothing, while the drive's reading shows a saving of 169 W. Braking torque would also be about 16% above the order. The total stays 85 A.

- Confidence: medium for the simulated drive, low for a real one.
- Affects: the page's table B, finding 4, both settings in "Which setting", and the first two experiment cards.

## Code 99

- When the heating order is cut at the current limit, the limiter returns code 99 (`kLimitMaxCurrent`). That code is written after 104 and replaces it.
- So 104 appears while the heating current is *below* its limit. Full braking at 85 A shows 99, or another limit code if one acts.
- A log that looks for 104 would miss the worst case. The page's point that this is not a fault still holds.
- Source: control 74-80, 1032-1034, 1101-1105, 1186-1192, 1486-1488; `fw/error.h:64, 69`.
- Type: code reading. Confidence: high.
- Affects: `topics/TELEMETRY.md`, and the page's hardware card, which expects 104 at a 10 A limit.

## Gaps and wording

- **85 A is above the motor's own short rating.** The project's source list gives 80 A for 3 s (`independent/commercial/joint/outside/data.py`, maker's page, not reopened). The page compares 52 A with 40 A but never mentions this.
- **The drive heats too.** Path loss goes from 1.5 × 0.0031 × 60² = 17 W to 34 W at 85 A. `topics/THERMAL.md` tests 60 A only.
- **The first table reads backwards.** "It saves 146 W" sits in the `nan` row. The saving belongs to the setting `0`.
- **Friction is ignored in table B.** With the project's friction estimate, braking current is about 11.7 A, not 13.9 A. That lowers 52 A to about 48 A. The conclusion is unchanged.

## What we would now advise

- **Battery: `nan`.** Our result makes this stronger.
- **Bench supply: `0` may help, but treat it as unproven.** The diode, capacitor, discharge resistor and clamp must carry the whole job.
- `topics/PACKAGE.md:139` is still wrong that the limit takes braking torque away.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | Card 1 | Card 2 |
|---|---|---|
| Question | Does the angle lead explain the 17 W? | Does a real drive have this lead? |
| Why it matters | Decides whether `0` protects a bench supply | The simulation may not match hardware |
| Method | Run the maker's saturated test. Log the simulated motor's own currents and v × i beside `power_W`. Repeat with M8325s values at 20 kHz | Read the encoder's delay from its data sheet. Later, on an unloaded, guarded motor with the clamp fitted, compare bus power from a meter with `power_W` |
| Expected by hand | True 57 W, reported 31 W. Our lowering case returns 24 W | Reading error grows with speed. Lead is one step minus the encoder delay |
| Would change our minds | True power within 5 W of reported | Meter and `power_W` agree within 5% at 180 rad/s |
| Load | Light | Reading: light. Test: hardware |
| Priority | High. Run before the page's own cards | Medium |

The page's first card should record the motor's true currents and power, not only the drive's. Its "750, then 604 W" is a perfect-angle figure.

## Sources opened

- Pin: `fw/bldc_servo_control.h`, `fw/bldc_servo.cc`, `fw/bldc_servo_structs.h`, `fw/motor_position.h`, `fw/moteus_hw.cc`, `fw/drv8323.cc`, `fw/drv8323.h`, `fw/pid.h`, `fw/error.h`, `fw/test/simulation_regen_test.cc`, `fw/test/simulation_fixture.h`, `fw/test/spmsm_motor_simulator.h`, `fw/test/motor_model.h`, `docs/reference/configuration.md`, `docs/reference/hardware.md`, `docs/troubleshooting/overvoltage-fault-34.md`, `docs/guides/electrical-setup.md` (parts of each).
- Online: [maker's main branch, control file](https://raw.githubusercontent.com/mjbots/moteus/main/fw/bldc_servo_control.h), through a page-summary tool.
- Project: `joint/outside/data.py`, `joint/image/combined/joint.patch`, `joint/image/settings.py`, `studies/package/spec.py`, `MEASURE.md`, `topics/PACKAGE.md`, `topics/THERMAL.md`, and in `library/`: `battery/cells.md`, `field/REPORT.md`, `heat/magnets.md` (parts of each).
