# Lesson 4. Bus capacitors, ripple and cable inductance

**The moteus x1 holds the arm easily on its own small capacitors.** We plan 1.2 mF more at each heavy drive, mainly to buy time when the arm brakes or the supply is cut. That part is in our simulation but **not on the x1**. Once fitted, it also takes most of the ripple current, so it must be rated for it and sit close to the drive.

**After this lesson you can:**

- estimate the voltage ripple at a drive,
- choose a capacitor by ripple current, not only by microfarads,
- say why a battery cable must never be plugged into an empty drive.

Nothing here was measured. The sums are ours.

## The parts

A **capacitor** stores charge and resists a change of voltage. **Inductance**, in henries, is the opposite habit of a wire or winding: it opposes a change of *current*. 1 mF is 1,000 µF.

| Part | Value | Source |
|---|---|---|
| x1 capacitors | 36 ceramic, 4.7 µF, 100 V: 169 µF on the label | [1] |
| The same at 37.8 V (full battery) | about 93 µF, **our guess** (55 % left) | [2] |
| Capacitor in our model | 1.2 mF at each heavy drive, **not on the x1** | [3] |
| Supply path in our model | 2 µH; 30 mΩ for battery and leads together. Estimates | [3] |
| x1 limit | 54 V absolute maximum | [4] |
| Switching rate | 20 kHz in our settings, 15 kHz as delivered | [3], [4] |
| Motor, per winding | 24 mΩ, 9.9 µH, 0.083 N·m per peak ampere | [5] |

A **peak ampere** is the top of the sine-shaped winding current, not its average.

Ceramics lose capacitance as voltage rises. We could not open the maker's curve, so 93 µF is unverified. Another page of ours uses 40 %, or 68 µF. Ripple would then be 1.4 times larger.

## Why the drive needs a capacitor

The x1 connects the motor to the battery in short pulses, two in each switching period. During a pulse it draws motor current. Between pulses the current circles inside the drive and the motor, and nothing is drawn.

The cable's inductance stops the battery from following that. So the battery supplies the average, and the capacitor at the drive (the **bus capacitor**) supplies the difference.

- The voltage moves up and down: **ripple voltage**.
- Current flows in and out of the capacitor and heats it: **ripple current**, given in amperes **RMS** (the steady current that would heat equally).

## Worked sum: a hard, fast push

Take 60 A peak of motor current, our drive limit, at a joint speed of 12 rad/s and 37.8 V. The gear is 15:1.

**1. Winding voltage.**

- Motor speed: 12 × 15 = 180 rad/s.
- A turning motor makes its own voltage: 180 × 0.083 / 1.5 = 9.96 V peak. The 1.5 is there because three windings share the power.
- Resistance, with 3.1 mΩ for the drive: 60 A × 0.0271 Ω = 1.63 V.
- Total: 11.6 V peak. Winding inductance adds 2.1 V, but a quarter turn out of step, so the true total is only 11.8 V. We leave it out.

**2. Modulation index** *m*, that peak voltage divided by the battery voltage: 11.6 / 37.8 = 0.307. With this drive's switching pattern the most it can reach is 0.577.

**3. Ripple voltage.** A published formula [6] gives the worst moment of each turn, for current in step with voltage. Here *I* is peak motor current, *f* the switching rate and *C* the capacitance:

ΔV = (0.75 *m* − 1.125 *m*²) × I / (f × C), from lowest to highest

The bracket is 0.230 − 0.106 = 0.124.

- 93 µF: 0.124 × 60 A / (20,000 Hz × 0.000093 F) = **4.0 V**
- 1,293 µF, if the added part were ideal and had no leads: **0.29 V**

The formula fits the x1: its firmware centres the three pulses in the way the paper assumes [1].

**4. Ripple current.** From the same paper's switching times we get, by hand, 0.46 × 60 A = **27.5 A RMS**.

**5. Can the added capacitor carry it?** One 150 µF, 63 V Panasonic EEHZU1J151 is rated 5.2 A RMS at 100 kHz and 125 °C [7]. Ripple here is mainly at 40 kHz, twice the switching rate. The maker's factor there is 0.85, so one part carries 4.4 A.

27.5 / 4.4 = 6.2, so **seven parts**. Eight give 1.2 mF and 35 A.

The added part is by far the easier path at 40 kHz, so it takes nearly all the ripple current. That is why we count none for the ceramics.

**Now compare holding still.** 17.3 N·m needs 17.3 / (15 × 0.083) = 13.9 A, ignoring friction. Then *m* is only 0.01, ripple is about 0.06 V even at 93 µF, and ripple current is about 1.6 A.

**Takeaway:** current *and* speed together load the capacitor. Holding barely does. The 60 A case is brief, so seven parts is a cautious count.

**What this does not show:** that the x1 fails without the added part. Its maker sells it without one, rated 120 A peak within a power limit [4]. By that table the limit is about 1,180 W at 37.8 V and 20 kHz. Our push takes 896 W of motion plus 146 W of heat, or 1,042 W. At the delivered 15 kHz the limit is about 890 W, and the firmware would cut the push back.

## The cable: a spring for current

Cable and capacitor ring together, like a weight on a spring.

**Plugging in.** Connect 37.8 V to an empty x1 through 2 µH and 30 mΩ. The standard ringing equation [8] gives a peak near **65 V**. That is over the 54 V limit. The board's **surge diode** (SMBJ51D, a part that starts to conduct above a set voltage) would clip some of it, but it only begins at 57.6 to 61.8 V. Current would peak near 220 A. The sum uses a fixed 93 µF. Real ceramics hold more when empty, which makes the overshoot worse.

A larger capacitor lowers that voltage peak, to about 48 V with 1.2 mF added, but raises the current.

The cure is **precharge**: fill the capacitor slowly through a resistor. Our planned stop board uses 15 Ω for 110 ms into 2.4 mF, two heavy joints on one supply branch. The **time constant** (the time to get 63 % of the way) is 15 × 0.0024 = 36 ms, so 110 ms fills it to 95 %. The first current is only 37.8 / 15 = 2.5 A. The drive's maker also forbids **hot-plugging**, which means connecting a live supply [4].

**Cutting off.** Current in a cable cannot stop at once. Our stop board opens the branch by itself at 140 to 180 A. At 160 A the cable holds ½ × 2 µH × (160 A)² = 26 mJ. If the switch opened in 1 µs (an example), 2 µH × 160 A / 1 µs = 320 V would appear across the cable. So TI's data sheet for the switch driver suggests a surge diode and capacitor at the input and a diode at the output [9].

## Common mistake: the right capacitor on a long lead

A pair of wires has about 0.7 µH per metre (our estimate). **Impedance** is resistance to alternating current. At 40 kHz:

- the x1's own 93 µF has 43 mΩ,
- the added 1.2 mF has only 3 mΩ,
- 10 cm of lead adds 18 mΩ, and 20 cm adds 35 mΩ.

An inductance and a capacitance pull in opposite directions, so ripple current can swing back and forth between the lead and the ceramics:

| Lead to the added part | Ripple current in it, against the drive's own ripple | For our push |
|---|---:|---:|
| 3 cm | 1.05 times | 29 A |
| 10 cm | 1.5 times | 41 A, over the 35 A rating |
| 20 cm | about 4 times | far over |

At 20 cm the pair rings near **46 kHz**, close to the ripple's 40 kHz. So a big capacitor 20 cm away can make ripple *worse* than none. **Mount it at the drive's power input, with leads of a few centimetres.** This hand estimate ignores losses, which would soften the 20 cm case. Simulate the real lead before relying on it.

## Three questions

**1. Can 1.2 mF absorb a braking arm?**
No. From 37.8 V to 47.8 V, where our setting makes the drive switch off, it takes ½ × 0.0012 × (47.8² − 37.8²) = 0.51 J. Our estimate of peak braking power is 704 W, so it is full in 0.7 ms. The battery or the **clamp** (a 1 Ω resistor switched on at about 41 V) must take the rest.

**2. Why not fit 10 mF everywhere?**
Precharge takes longer, and a short circuit releases more energy. The maker also limits a system on its own precharge boards to 4,000 µF in total [4]. Eight heavy joints at 1.2 mF already make 9,600 µF, so that board could not feed them all.

**3. Would doubling the switching rate halve the ripple?**
The voltage, yes: *f* is under the line. The ripple current in amperes stays nearly the same, so the capacitor's current rating still decides. The transistors also waste more heat.

## What this does not cover

Temperature, ageing, current sharing between the added parts, the inductance inside each capacitor, and neighbouring drives. Our supply model leaves out switching ripple, so no simulation has tested these sums.

**Confidence:** high for the method, medium for ripple current, low for ripple voltage on the x1 alone (it rests on the 93 µF guess) and for the cable values.

## Read next

1. [Electrical guesses](../guesses/electrical.md), findings 5 and 9: the missing capacitor and the cable values.
2. [Regeneration when the supply is cut](../switch/regen.md): where braking energy goes.

## Sources

Opened 2026-12-23 unless marked.

1. moteus source, commit dfd74db: `hw/x1/bulk_capacitance.kicad_sch` (C45 to C80, GRJ31CC72A475KE01K), `hw/x1/power_input.kicad_sch` (surge diode) and `fw/bldc_servo_control.h`, lines 864 to 887 (pulse centring). Diode range: Vishay document 87606, SMBJ51D row.
2. `independent/commercial/studies/regen/bus.py`, line 19. Our estimate.
3. `independent/commercial/joint/outside/data.py`; precharge and switch-off current: [STOPBOARD](../../topics/STOPBOARD.md).
4. moteus `docs/reference/hardware.md` (limits), `docs/guides/electrical-setup.md` (hot-plugging), [fault 34 guide](https://mjbots.github.io/moteus/troubleshooting/overvoltage-fault-34/) (4,000 µF). Read in our saved copy.
5. [ODrive motor table](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s 100KV.
6. [Energies 2018, 11, 471](https://cris.unibo.it/retrieve/e1dcb331-0ef6-7715-e053-1705fe0a6cc9/energies-11-00471.pdf): equations 4, 8, 9, 20 and 24. Assumes the capacitor carries all ripple.
7. Panasonic hybrid capacitor catalogue 2026.5, p. 44, ZU series.
8. [TI SLUAAL8](https://ti.com/lit/pdf/sluaal8), equation 3, p. 2.
9. [TI TPS4811-Q1 data sheet](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf), SLUSEE5E, section 9.5.

Items 1, 4, 5 and 7 to 9 are makers' figures. Item 6 is a peer-reviewed paper. Items 2 and 3 are ours.

*Checked by a second reader, 2026-12-23. Every sum was redone by hand, and all nine sources were opened. The ripple, precharge, ringing and braking results did not change. Corrected: the opening no longer says the x1 needs the added capacitor for hard moves, because no source shows that; the 30 mΩ includes the battery; a 10 cm lead is already too long for eight parts, and the 20 cm ringing is near 46 kHz with both capacitors counted, not 44. Added: the maker's power limit, the winding inductance left out of step 1, the second guess for ceramic loss, a confidence line, and plain meanings for terms used too early.*
