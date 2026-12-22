# How fast must torque be removed? A blind replication

> **Read with [COMPARE.md](COMPARE.md).** The text below is the blind record and is left as written. It says the Everest NET and Denali Safe certificates are pending. We have since opened both certificates, and they were issued. A web page that still said "pending" misled us.

**A certified torque cut wired directly to a drive is fast enough for the leg, and for the arm only with the fastest drives. It is too slow for the finger near hard objects. Cutting torque does not hold a load.** No purchasable spring brake found here keeps a falling arm or leg within one degree when a full-torque fault comes first.

Everything about motion below is **our simulation** or a hand calculation. Nothing was measured. Motor and joint values are the synthetic ones in `revb/profiles.json` at `e77d0b55`. Currents are peak phase current.

## Two different clocks

- **Time to remove torque**: from the wrong torque request until the transistors are off and winding current is gone. It limits how much energy the fault adds.
- **Time to stop motion**: until the joint is at rest. After the cut, gravity accelerates a loaded joint until a brake acts.

Safe torque off (STO) is a hardware input that turns the transistors off. It addresses only the first clock.

## Deadline for removing torque

The fault commands full peak current in the direction gravity already pulls, with no friction credit. The deadline includes detecting the fault.

| Limit and why | Finger | Arm | Leg |
|---|---:|---:|---:|
| 1 degree of extra travel (the project's exploratory figure) | 4.3 ms | 10.8 ms | 11.2 ms |
| Motion energy no more than doubled from rated speed (stopping hardware is sized by energy) | 0.6 ms | 6.9 ms | 17.9 ms |
| Impact no harder than the finger's own 35 N peak push, rigid object | 1.3 ms | n/a | n/a |
| Same, 5 N/mm soft contact | 10.2 ms | n/a | n/a |
| Tightest of travel and energy | **0.6 ms** | **6.9 ms** | **11.2 ms** |

Faults stuck at continuous current allow more: 14.4 ms arm, 13.8 ms leg. A finger already pressing reaches full force in 0.35 ms, so no cut limits force there. Limit its current, power or gearing instead. At rated speed the arm and leg already hit a rigid stop harder than their peak torque (above about 0.6 and 0.5 rad/s), so faster cutting cannot make that safe.

## What happens electrically

| Action | Result |
|---|---|
| Cut only the supply | **Does not remove torque.** Capacitors feed a full push for 0.8 to 2.3 ms with 100 or 470 uF, at peak current, and up to 45 ms at continuous current with 1,730 uF. When the leg is lowering its load at rated speed it returns 165 W: torque stays on and 48 V reaches 60 V in 1.9 ms (470 uF). The arm returns 6.4 W, 27 ms to +25%. |
| Switch the bridge off | Current is gone in 0.25 ms finger, 0.13 ms arm, 0.04 ms leg. The bus rises 5.6, 3.5 and 2.1 V. Then the motor is free, unless driven above 104, 78 or 65 rad/s, where the diodes make it a generator. |
| Short the windings | Brakes, never holds. Loads creep down at 3.0 rad/s (arm) and 2.5 rad/s (leg). At rated speed the leg draws **127 A** and 78 N m, over twice its 60 A peak. The arm draws 13 A. |

Drives carry little capacitance themselves (19 uF Everest NET, 49 uF Everest XCR). Hand bound, with the supply open: V = sqrt(48^2 + 2 x 43.2 mJ / 49 uF) = 64 V after a leg cut. With 49 uF the lowering leg reaches 80 V in about 0.6 ms.

## Reaction times documented by makers

Links, pages and status are in [products.json](products.json).

| Part | Time | Removes torque? |
|---|---|---|
| Everest NET / Capitan NET / Everest XCR STO | < 4.8 / 5.1 / 6.3 ms | Yes |
| Synapticon Circulo safe-motion STO | 7 or 14 ms by input, 10 ms by network | Yes |
| Synapticon Node Safety STO and brake output | 10 ms | Yes |
| Denali Safe NET functions | 25 ms | Yes |
| Pilz PNOZ s4 safety relay | 10 ms typical, 20 ms maximum | Only through STO. Adds delay |
| TI TPS2663, TPS1685, TPS4811 electronic fuses | about 0.2 to 5 us, or 12 us enable filter | No. Supply only, not safety certified |
| TE EV200, Sensata GV21 contactors | 12 ms maximum, 10 ms | No. Supply only |
| Mayr Cobot 60 / 80 / 100 brakes | 15 / 20 / 30 ms mean, +/-20%. 65 / 90 / 150 ms if switched on the AC side | No. Stops motion |
| ODrive Regen Clamp | No response time published. 800 uF on board | No. Limits voltage |
| Vishay SMCJ58A surge clamp | Holds only to 93.6 V at 16 A | No. Above an 80 V drive's limit |

## Which combination fits

| Joint | Verdict |
|---|---|
| Finger | No certified STO meets 1 degree, the energy limit or rigid contact. 4.8 to 6.3 ms passes the soft-contact case only. |
| Arm | Everest XCR leaves 0.45 ms to detect the fault, Everest NET 1.95 ms. Circulo misses by 0.25 ms and Node by 3.3 ms on energy, but both meet 1 degree. Capitan NET is fast enough but its 20 A peak is below the arm's 30 A. |
| Leg | Everest leaves 4.9 to 6.4 ms, Circulo 4.2 ms, Node 1.2 ms. A slow relay in series, or a 25 ms drive, misses. |

**Holding a load needs a brake as well.** Pessimistic assumptions: brake torque appears only at the published time plus 20%.

| Case | Arm, Cobot 60 | Leg, Cobot 100 |
|---|---:|---:|
| Torque simply lost while holding | 0.9 deg, at rest in 26 ms | 4.4 deg, 49 ms |
| Full-torque fault from rest, 6.3 ms cut | 4.8 deg, 46 ms | 10.0 deg, 63 ms |
| Same fault at rated speed | 23 deg, 83 ms | 70 deg, 113 ms |

Zero drop needs a support already carrying the load. Put the voltage clamp on the drive side of any supply switch.

## Assumptions and uncertainty

- The limits are choices with stated reasons, not a standard or an owner requirement. Travel time scales with the square root of inertia over torque.
- Pole pairs are assumed to be 7. Between 4 and 14 the shorted leg current is 130 to 115 A.
- Bus capacitance (100 uF finger, 470 uF arm and leg) comes from the project's notes. The bridge is assumed to stop at 10 V.
- The brake sits on the motor shaft at the joint's own gear with 90% efficiency. Gear play, twist and brake inertia are omitted.

## Not settled

- How quickly a real controller fault is **detected**. It must fit in the margins above and no maker's figure covers it.
- Shorted transistors. STO cannot stop these. Novanta warns of up to 180 electrical degrees of movement, about 3.2 degrees at the leg with 7 pole pairs.
- Certification scope. No certificate was read. Everest NET's page still says pending, and so does Denali Safe's.
- Elmo, Copley and maxon timings: their manuals could not be fetched.
- Whether the makers' peak ratings match this duty, prices, stock and any physical test.

## Reproduce

From this folder, each takes about 10 s or less:
`../../bin/light python3 -B run.py`, `../../bin/light python3 -B chain.py`, `../../bin/light python3 -B -m unittest test_cutoff` (13 checks). `fetch.sh` downloads sources to the ignored raw folder.
