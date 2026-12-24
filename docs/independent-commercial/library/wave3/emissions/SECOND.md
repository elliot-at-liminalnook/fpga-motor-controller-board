# Emissions: what survived the second reviews

**Eleven changes stand, most of them reworded. None changes what we buy.** Three proposals fell. Five ideas have one vote each.

*2026-12-23. Count of reviews [1](SECOND-1.md), [2](SECOND-2.md) and [3](SECOND-3.md) of the [report](REPORT.md). Two of three votes keep a change. Reading and hand sums only. "Opened" means checked again for this count.*

**Terms.** *Health timer*: the stop board part that notices missing drive pulses. *K*: its factor in pulse = K × R × C.

## Changes that stand

| Finding | Final wording | Votes | Evidence | File |
|---|---|---|---|---|
| 1, 8 | "Indoors, dry, clean. After a cold trip, wait overnight." 5–35 °C and 30–70 % humidity are advice, not limits | 3 | mayr B.8981.EN p. 13, opened; Franka p. 78 | RECOMMENDATION |
| 1 | "Aim no dusty or drive-exhaust air at the brake, but leave it ventilated." | 2 | mayr p. 13 names forced convection against condensation, opened | PACKAGE |
| 2 | "Screen drives from dirt without blocking fans. Shade the n1." | 3 | moteus `mechanical-setup.md` lines 24, 30, opened | PACKAGE 24 |
| 3 | "Cover the *mated* debug plug and unused signal plugs." | 3 | Our reset lead uses that plug (STOPBOARD wire table, opened) | STOPBOARD |
| 4 | "Study **24 kΩ with 10 nF** for the health timer." | 3; value 2 | Below | STOPBOARD 280 |
| 5 | "Keep 10 kΩ as the first guess." | 2 | Static hints at a low value, signal noise at a high one (NASA table V, opened) | `wiring/grounds.md` 33 |
| 5 | "Leave room for ferrites on signal and supply cables." | 2 | Chin tests 17, 18 | PACKAGE |
| 6, 7 | "Short, tied motor wires. Supply plus and minus side by side, twisted where the wire allows. Leave gate settings alone." | 3 | NASA table I, opened: twisting adds at most 0.4 dB up to 5 MHz, then helps from 10 MHz | PACKAGE, FIRSTJOINT |
| 9 | "Leave room for a body capacitor. On the x1, empty R8 is that room. Fit nothing yet." | 2 | x1 board file: R8 is "DNP" (do not fit), opened | `wiring/grounds.md` 33 |
| 10 | "No 24 V protection diode on CAN." A note; none is planned | 2 | TI ESD2CAN24-Q1 p. 6: conducts from 25.5–35.5 V; our battery reaches 37.8 V | STOPBOARD |
| 11 | "If the health wire needs a shield, join it at the stop board." | 2 | STOPBOARD 218 counts *electric* pickup. NASA's 0 dB is *magnetic* (table II, opened) | STOPBOARD 218 |

## Clashes settled at the source

- **Timer value.** TI SN74LVC1G123 figure 5-6, by eye at 3.3 V, gives K of about 0.98 at 10 nF. The table gives 1.0 to 1.1, but at 10 kΩ. By the curve, less our 25 %, the shortest pulse is 0.147 ms (20 kΩ), 0.162 ms (22 kΩ) or 0.176 ms (24 kΩ). Only 24 kΩ keeps STOPBOARD's 0.17 ms floor.
- **Humidity.** The report says mayr prints no limit. Page 22 does, for *storage* only: under 50 %, 20 to 40 °C.
- **First experiment.** VIRTUALJOINT's backup table already has an output stage that ignores "off" with a broken reset lead. The supply cut ends the push at 30 ms. Without the cut it never ends.

## Changes that fell

| Proposal | Votes | Why |
|---|---|---|
| "Drive ignores reset" as the *first* experiment | 1 | A close case has run |
| Test 470 Ω against 10 kΩ in a laboratory now | 1 | Wait for a static fault of our own |
| Keep *all* fan air off the brake | 1 | It removes mayr's own remedy for damp |

## Undecided: one vote each

| Idea | What would settle it |
|---|---|
| No timing resistor above 50 kΩ in U1, U3, U4 | Decide whether U3 and U4 are timer chips or plain delays |
| Low-voltage diode where the reset lead enters the stop board | A chosen part, with its leakage checked against the reset level |
| Turn on the 1 Ω clamp after a supply cut | A light virtual-joint run with the drive capacitor charged |
| Add fast temperature changes to `brakes/torque.md` 77 | A second vote; mayr p. 13 supports it, opened |
| Store spare brakes under 50 % humidity | A second vote; mayr p. 22 supports it, opened |

**Still unmeasured:** motor winding-to-body capacitance, and any moteus's emissions or shock survival.
