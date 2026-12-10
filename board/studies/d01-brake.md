# d01-brake: brake resistor, FPGA speed limit, or both

## The question

The board has no brake resistor. When a motor is spinning fast and the battery lead opens, the bus rises to the motor's own voltage. Should we put a brake chopper back on the board, rely on a speed limit kept by the FPGA, or do both?

## Why it matters

Some terms first:

- **The bus** is the supply rail the two bridges share, with its twelve 100 µF bulk capacitors.
- **Back-EMF** is the voltage a spinning motor makes, because a motor is also a generator. It grows with speed.
- **Field weakening** spends extra current to push the motor past the speed the battery voltage alone allows. That speed is the **base speed**, about 13,300 rpm for the D5065 on a full 50.4 V battery (lesson 15).
- **A brake chopper** is a MOSFET that switches a power resistor across the bus when the bus gets too high. The resistor burns the extra energy as heat.

With the bridge off and nothing on the battery side to take current, the MOSFETs' own diodes act like a rectifier. They charge the bus up to the motor's line-to-line peak voltage, less two diode drops. Lesson 21 gives this rule (branch `worktree-agent-a5f06cdf5fdd45424`, `sim/21_faults/README.md`, "The rule for a board with no brake resistor"):

    bus = 3.70 mV per rpm x speed - 1.4 V      (D5065: flux 2.917 mWb, 7 pole pairs)

How much energy the rotor holds does not change the peak. It only changes how long the bus stays up.

The speeds below include the two diode drops (lesson 21). `circuit.py` and `decisions.md` 41 d leave the drops out, so they give 17,390 rpm for 64.4 V and 21,600 rpm for 80 V. Both are the same rule; lesson 21's figures are the more exact.

| The bus reaches | At | Why that level matters |
|---|---|---|
| 56.6 V | 15,660 rpm | The proposed limit. 58 V back-EMF is the surge diode's stand-off voltage (Vishay SMBJ58A, `docs/datasheets/vishay_smbj.pdf` p2) |
| 60.3 V | 16,650 rpm | The over-voltage trip (nominal) |
| 64.4 V | 17,770 rpm | The earliest an SMBJ58A may start to conduct (p2) |
| 75 V | 20,630 rpm | The gate driver's working limit (DRV8353, SLVSDY6A p11) |
| 80 V | 21,980 rpm | The gate driver's absolute limit (p10) and the bulk capacitors' rating (Panasonic ZSU p2) |

Without field weakening the motor cannot pass about 13,300 rpm, and nothing flows back. With 60 A of field weakening, which the FPGA allows today, it reaches 19,040 rpm. If the trip acts there with the battery open, the surge diode holds the bus at 66.5 V. The diode then takes 23 W for as long as the rotor stays above 17,770 rpm (lesson 21, results part 2: a FAIL).

That diode is rated 600 W only for a short surge (Vishay's 10/1000 µs test pulse, about 1 ms). Its 5 W rating needs an infinite heatsink, and its thermal resistance is 100 °C/W (typical) from junction to air on the smallest recommended pads (vishay_smbj.pdf p1, p3). So 23 W held for any length of time overheats it. Above 21,980 rpm, the 80 V parts are next.

**What to take away:** no part on this board holds the bus once the battery path is open (`board/dual/circuit.py`, OPEN list; `board/decisions.md` 41 d). Something must keep the motor's voltage down. That can be the FPGA, a chopper, or both.

## The options

### Option A: keep only the FPGA speed limit (the current plan)

**What it is:** `fpga/dual/rtl/channel_core.v` compares the feed-forward voltage `ff` (speed × flux, already worked out every PWM period) with a limit held in a new register. Above the limit it takes the torque target to zero. The default is back-EMF of 58 V line to line at its peak, which is 15,660 rpm for the D5065 (`circuit.py` `FPGA_MUST["back_emf_line_peak_V"]`; `decisions.md` 41 d). Lesson 21's proposal A describes the same mechanism but asks only for "60 V less a margin"; the 58 V figure is the one in `circuit.py`.

**Numbers:**

- **Bus after a cut at the limit:** 56.6 V. That is 7.8 V under the diode's 64.4 V and 1.6 V under the trip's lowest level, 58.2 V (0.1 % parts, decisions 41 j). Lesson 22's branch still takes these resistors as 1 %, which puts the trip's lowest level at 56.9 V. That only affects whether the trip fires, and with the bridge already off it does not matter.
- **Room for a wrong flux figure:** the motor's true flux may be up to 13.4 % above the figure the FPGA uses before the diode starts to conduct ((64.4 + 1.4) / 58 − 1). Said the other way round, the FPGA's figure may be up to 11.9 % low. Lesson 16's check allows the back-EMF constant 6 % (`sim/16_identify/README.md`, "Tolerances"). With a true flux 6 % above the FPGA's, the limit could go as high as 16,760 rpm with no margin left. 15,660 rpm keeps a 7 % margin. Lesson 22 (branch `worktree-agent-aaabf56e3ba05300d`, README results table) found that with real part tolerances one board in three read the servo motor's constant 6.1 % out, just over lesson 16's 6 %. That is still well inside the 13.4 %.
- **What it costs in speed:** top speed is 15,660 rpm. That is 1.18 × base speed, and it allows about 35 A of field weakening (my arithmetic, from lesson 21's formula 47 V / (1 − I × 16 µH / 2.92 mWb)). Without the limit, 60 A of field weakening reaches 19,040 rpm, 1.43 × base. So the limit gives up about 18 % of the top speed that 60 A would allow. Torque below base speed is not affected.

**Cost:** no parts, no board area, no layout change. The FPGA work is not done yet. It is one register, one compare in `channel_core.v`, and its default set from the identified flux. It is also on the integration list (`integration_todo.md`, "speed bound").

**What it blocks and unblocks:**

- It leaves the layout as it stands (`board/dual/kicad/dual.kicad_pcb`). That layout is only started: placed, partly routed, without the audit's 22 parts, and failing its checks (`board/STATUS.md`). So A removes one obstacle to fabrication; it does not make the board ready.
- It blocks field weakening past about 35 A on this motor.
- **It does not cover:**
  - A motor turned faster by its load. For a joint geared N:1, the joint would have to turn at 15,660 / N rpm. The gear ratio has not been chosen.
  - A position sensor that reports the wrong speed. Lesson 21 found a sensor failure at low speed that nothing notices.
  - An FPGA that is unprogrammed or hung while the load drives the motor.
  - A flux figure in the FPGA more than about 12 % low (true flux more than 13.4 % above it).
- It does nothing for braking when no battery takes the energy, for example a bench supply or a full pack. There the trip still stops the bridge and the motor coasts. With the trip at its highest level the bus peaks at 67.5 V (lesson 04 DUAL.md, simulated; 67.8 V by hand: under 75 V, and the surge diode takes 0.24 J, 22 % of its rating). That worst case brakes both channels at 76 A from 12,900 rpm, without field weakening. Braking from the 15,660 rpm limit with no battery is not simulated on the circuit as drawn. Lesson 21 (part 4) did run it, from about 15,490 rpm: 70.3 V with one channel at 60 A and 74.2 V with both. But its rig still models the trip through the converter's 100 nF filter (317 µs; `run.py` `TAU_OV`), which `decisions.md` 41 j replaced with its own 1 nF divider. So those figures are pessimistic for the board as drawn, and the case is open.

### Option B: put a brake chopper back on the board

**What it would be:** the old board's chopper, already designed and simulated (`board/channel/circuit.py` 978–1022; lessons 04 and 13). One chopper serves both channels, because they share the bus. Its parts:

- An IPB027N10N5 as the switch.
- A second IPB027N10N5 used only for its body diode, which carries the current from the resistor's own inductance when the switch opens.
- A comparator with hysteresis: on above about 57.4 V, off below about 55.4 V (the old file says 55.5 V; worked from its resistors it is 55.4 V), with no FPGA needed. On the old board this was the spare of the trip comparators. The old board also had an OR gate (SN74LVC1G32) so that the FPGA could switch the chopper too. It is left out here.
- A Schmitt inverter (a logic gate that switches cleanly on a slow edge).
- A low-side gate driver from 12 V. The old board used a UCC27524. **Its datasheet is not in `docs/datasheets`, so its ratings are unverified here.**
- About 12 resistors and capacitors.
- Two wire pads for a resistor mounted off the board.

The holding-brake parts that went out with it in cut 5 are not counted here.

**How big it must be.** This is the main result of the study. The motor's internal impedance is small: 16 µH and 39 mΩ per phase. So pulling a spinning motor's rectified voltage down takes a low resistance and a large current. I estimated it with the standard formula for a three-phase diode rectifier fed through inductance:

    I_dc = (1.654 x E_phase_peak - 1.4 V - V_bus) / (3 x w_e x L / pi + 2R)

Here 1.654 is 3√3/π, which turns the phase peak into the rectifier's average output. E_phase_peak = flux × electrical speed, L = 16 µH, and R = 42.2 mΩ per phase (the motor's 39 mΩ plus one MOSFET and the shunt, as lesson 21's `run.py` takes it). This is **my own hand estimate, not simulated** (simulations were not allowed today). The formula holds only while the diodes conduct continuously. Near the open-circuit voltage it under-reads. At 19,040 rpm and 66.5 V it predicts about 0 W where lesson 21 simulated 23 W. Treat the figures as ±30 %.

| Motor speed (battery open, bridge off) | Current to hold the bus at 55.4 V | Power | Resistor needed |
|---|---|---|---|
| 15,660 rpm (the limit) | 0: the bus peaks at 56.6 V, under the 57.4 V on level, so the chopper never switches on | 0 | none |
| 16,650 rpm | 7.7 A | 0.43 kW | 7.2 Ω or less |
| 17,770 rpm | 21 A | 1.2 kW | 2.6 Ω or less |
| 19,040 rpm (60 A field weakening) | 35 A | 2.0 kW | 1.56 Ω or less |
| 21,980 rpm (bus would reach 80 V) | 63 A | 3.5 kW | 0.87 Ω or less |

Compare lesson 04's example resistor: 4 Ω, 15 A, about 0.6 to 0.9 kW (`sim/04_brake_resistor/README.md`). That is too large a resistance to hold 19,040 rpm. A 4 Ω chopper only helps up to about 17,800 rpm.

For **braking with no battery** (bench supply, full pack, or the pack's own protection cutting out), lesson 04 DUAL.md gives 36.5 A returned for one channel braking at 60 A from 11,080 rpm (that figure is from its battery-joined run), and 110 A at 50.4 V for both at 76 A from top speed. A chopper that takes all of that needs 0.5 Ω and about 6 kW. Register 31 (the FPGA's charging limit) can instead hold braking down to what the chopper takes.

**Energy per event:** stopping from 19,040 rpm to the 15,880 rpm where the bus falls under 57.4 V releases about 60 J, using lesson 14's assumed inertia of 1e-4 kg m². A robot joint's inertia, reflected through its gearbox, will be larger and is not known. A load that keeps driving the motor gives energy with no end. Then the resistor must be rated for kilowatts continuously, which is a choice for each robot.

**Parts against their ratings** (IPB027N10N5 Rev. 2.4):

- 166 A continuous at a 25 °C case, 664 A pulsed, 100 V (p1, p3).
- 2.7 mΩ at most (2.4 mΩ typical) at 10 V gate drive, 100 A and 25 °C (p4). At 35 A that is 3.3 W while on. The rise with temperature was not read (p6 graph).
- 40 K/W junction to air on 6 cm² of copper (p3). So it cannot hold 35 A for long on board copper alone. It needs the same path to the frame as the bridge MOSFETs (row AE). That has not been worked out.
- The 6 mm² wire pads take a wire rated 54 A (Stäubli catalogue p11, as cited in `features.md`). The conditions of that rating were not read.

**Cost:**

| | Figure | Source and confidence |
|---|---|---|
| MOSFETs | 2 × $4.08 = $8.17 | BOM.md / out/bom.csv line 2, LCSC price read 2026-11-30, dated |
| Comparator, Schmitt inverter, about 12 passives | about $0.40 | LM339LVPWR $0.26, SN74LVC1G14 $0.04, stand-in passives (bom.csv) |
| Gate driver | not priced | no datasheet on hand |
| The resistor, off the board | not priced | no maker or seller read; its rating depends on the robot |
| **On the board** | **about $9 plus the gate driver** | about 4 % of the board's $224 parts cost (BOM.md) |

There is a spare comparator in each channel's second LM339LV (comparator 4, `circuit.py` line 350). Its output is tied into the trip line `OC_N`, though (its inputs are parked, `IN4+` on the trip reference and `IN4-` on ground, so it never pulls), so using it means rewiring its inputs and its output to a pull-up of its own, or adding a comparator.

**Board area (my estimate):**

| | Area |
|---|---|
| Two D2PAK courtyards, 16.65 × 11.3 mm each (`Infineon_PG-TO263-3_D2PAK.kicad_mod`) | 376 mm² |
| Two 6 mm² wire pads, 7 mm across (the wire's outside diameter, Stäubli p11) | about 100 to 130 mm² |
| About 15 small parts | about 100 mm² |
| Copper for 35 to 60 A from the bus to the pads, and the heat path | not estimated |
| **Total** | **roughly 700 to 1,000 mm²** |

That is 3 to 4 % of the 191 × 121 mm board (`LAYOUT.md`). It must sit on the bus, near the bulk capacitors, against the frame for heat. It needs no FPGA pin if it is run by the comparator only. Channel 1's connector has no free pin (decisions 41 a).

**What it blocks and unblocks:**

- **Unblocks:**
  - Field weakening past 35 A with the battery open, if the resistor is 1.5 Ω or less (2 kW).
  - Controlled braking on a bench supply.
  - Some protection against a load driving the motor, up to the resistor's heat limit.
- **Blocks:** the layout as far as it has got (started, partly routed: `board/STATUS.md`). It needs:
  - Placement and routing round the bus to be done again.
  - ERC, DRC and `--schematic-parity`.
  - The BOM check.
  - Lessons 04 (dual), 13 (the ladder of levels) and 21 (the deep field-weakening case) run again.
  - The owner to reverse cut 5 / row U in `features.md`.
- **Adds a failure mode:** a chopper stuck on puts the resistor across the battery. At 1.5 Ω that is 50.4² / 1.5 = 1.7 kW with no end, and the 100 A board fuse will not open at 34 A. Lesson 04 README already flags this ("Failure"). The resistor's lead would need its own fuse or thermal cut-off.

### Option C: both

**What it is:** the chopper sized for the speed you want, plus the FPGA limit set at that speed.

- The limit then protects against the chopper failing open, and against a resistor too small for the speed.
- The chopper covers what the limit cannot: a wrong flux figure, a sensor fault, a load driving the motor, braking with no battery.
- For 60 A of field weakening: a chopper of 1.5 Ω or less and 2 kW pulses, with the limit at about 19,000 rpm.
- **Cost:** everything in B, plus the FPGA work in A. It is the most robust. It also costs the most layout work, and it re-opens a feature the owner cut.

## Recommendation

**Option A for this board: keep the FPGA speed limit at 15,660 rpm for the D5065. Make it a check before fabrication. Leave the chopper off.** Write down the chopper as the path to higher speed.

The reasons:

1. **The limit stops the problem at its cause.** Below 15,660 rpm the bus never passes 56.6 V, so no current flows into the diode at all. That holds however much energy the rotor holds. It leaves room for a flux error about twice lesson 16's 6 % tolerance.
2. **A chopper that fixes the same case is not a small part.** To hold 19,040 rpm it must sink about 35 A and 2 kW. That is not lesson 04's 4 Ω, 15 A sketch. It needs a heat path to the frame, a resistor chosen for the robot, and a fuse against sticking on. It also costs about 700 to 1,000 mm² of a board whose layout is already under way.
3. **The limit's price is speed the robot may never use.** The limit only gives up speed above 1.18 × base, which takes field weakening above about 35 A. With the battery joined (the normal case), lessons 04 and 15 show braking is safe without a resistor.
4. **What A leaves uncovered should be written down, not hidden.** A motor driven by its load, or a bad speed reading, is not covered. The board's notes should say so, with the joint speed that would cause it (15,660 / gear ratio).

If the owner wants more than about 35 A of field weakening, or plans hard braking on a bench supply, choose C, not B alone. The chopper needs the limit to set its size and to cover the chopper failing.

## What check would confirm the choice

**If A:**

1. **RTL:** a speed-limit register in `channel_core.v`. Its default is worked out from the identified flux. Its test is a small case with a known answer: feed-forward above the limit gives a torque target of zero.
2. **Lesson 21's `trip_open_deep` run again** with 60 A of field weakening asked for and the battery opened. Pass if:
   - speed is 15,660 rpm or less (within 1 %);
   - the bus after the cut is 56.6 V or less (tolerance −1.5 / +0.3 V, as lesson 21's);
   - the surge diode's energy is 0 J.
3. **A planted case:** the FPGA's flux set 6 % low (lesson 16's tolerance). Pass if the bus stays under 64.4 V.
4. **`board/dual/check.py` part 13:** the `back_emf_line_peak_V` line turns from OPEN into a check that reads the RTL's default.

**If B or C:**

1. ERC on the new block.
2. In `check.py`, the chopper's on and off levels worked out from its parts' tolerances. Pass if they sit above 50.4 V and below the trip's lowest level, 58.2 V.
3. Lesson 04 DUAL run again with the chopper.
4. Lesson 21's deep case run again. Pass if:
   - the bus is held at 57.4 V or less;
   - the resistor's power is within a stated tolerance of the 1.6 to 2.0 kW hand figure (the rectifier formula above, with the bus held at 57.4 V and 55.4 V, the chopper's two levels);
   - the surge diode's energy is 0 J.
5. The chopper MOSFET's temperature checked in lesson 06.
6. DRC and `--schematic-parity` after layout.
7. A planted case: the chopper stuck on. Pass only if the resistor's own fuse opens.

## Reviewed

Reviewed on 2026-12-10 against the sources. No simulations were run; only single-line arithmetic. I checked these and found them right: the 3.70 mV/rpm rule and every speed in the first table (flux = 8.27/270 / (1.5 × 7) = 2.917 mWb, as in `sim/15_limits/run.py` and lesson 21's `scenarios.py`); SMBJ58A 58 V / 64.4 V (p2), 600 W and 5 W (p1), 100 °C/W (p3); DRV8353 80 V (p10) and 75 V (p11); ZSU 80 V (p2); IPB027N10N5 166 A, 664 A, 40 K/W (p1, p3) and 100 V (p1, p4); Stäubli 6 mm² 54 A (p11); trip band 58.2 to 63.1 V (41 j) and lesson 22's 56.89 V; lesson 21's 66.5 V, 23 W, 19,040 rpm and its tolerances; lesson 04's 4 Ω / 15 A / 0.58 to 0.9 kW, 36.5 A, 110 A and 67.5 V; the rectifier table (it reproduces with R = 42.2 mΩ); 60 J; 4 Ω up to 17,780 rpm; 1.7 kW stuck on; D2PAK courtyard 16.65 × 11.3 mm; BOM prices and $224; comparator 4 at `circuit.py` line 350; register 31.

Corrected:

1. The 58 V default was credited to lesson 21's proposal A, which says only "60 V less a margin". It now cites `circuit.py` `FPGA_MUST` and `decisions.md` 41 d.
2. The flux margin was called "13.4 % low". That figure is the true flux above the FPGA's. The FPGA's figure itself may be 11.9 % low. Both stated; the 16,760 rpm and 7 % figures were already on the first convention and stand. "Lesson 16 finds within 6 %" became "lesson 16's check allows 6 %", and lesson 22's 6.1 % result on one board is added.
3. "Unblocks fabrication with the board as laid out": the layout is only started and failing its checks (`STATUS.md`). Reworded here and in B and the recommendation.
4. The MOSFET price was read on 2026-11-30, not 11-29 (`out/bom.csv`).
5. The surge diode's 600 W is for Vishay's 10/1000 µs pulse; its 100 °C/W is typical, on the smallest pads. Said so.
6. RDS(on) 2.7 mΩ is the maximum, at 100 A (2.4 mΩ typical).
7. Added a note that `circuit.py` and 41 d give 17,390 and 21,600 rpm because they leave out the diode drops.
8. Lesson 04's 67.5 V is for braking from 12,900 rpm. Added that braking from the 15,660 rpm limit with no battery is not simulated on the circuit as drawn. Lesson 21 part 4 gives 70.3 V and 74.2 V, but on a rig with the old 100 nF trip filter.
9. Lesson 04's 36.5 A is from its battery-joined run, at 11,080 rpm. Said so.
10. The rectifier formula's R (42.2 mΩ, not the motor's 39 mΩ alone) and the meaning of 1.654 are stated. The 15,660 rpm row now says why the current is 0. The source of the 1.6 to 2.0 kW range (bus at 57.4 V and 55.4 V) is stated.
11. The chopper's off level: the old file says about 55.5 V, and its resistors give 55.4 V. Also noted: on the old board the comparator was the spare trip comparator, and an OR gate is left out.
12. The spare comparator 4 also has its inputs parked, so its inputs need rewiring as well as its output.
