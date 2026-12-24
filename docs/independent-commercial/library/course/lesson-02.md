# Lesson 2. Reading a MOSFET datasheet: losses, heat and voltage margin

*Written 2026-12-23. Hand sums from datasheets and the maker's code. We built and measured nothing. Letters like [A] point to the sources.*

**In the x1's hardest-working transistor, most heat comes from switching, not from resistance. The datasheet's switching times predict only about a third of the switching loss that the drive's maker fitted to its tests.**

Afterwards you can:

- find the five datasheet lines that matter;
- estimate the heat in one transistor by hand;
- say how many volts are left before it breaks down.

## The part

A **MOSFET** is a transistor used as a fast switch. Current flows between two terminals, **drain** and **source**. Voltage on a third, the **gate**, turns it on.

The moteus x1 uses six **FDMT80080DC** [B]. Each of the three motor wires, called **phases**, has a top one to the battery's plus and a bottom one to its minus.

The **junction** is the hot silicon inside. The **case** is the outside of the part. **Thermal resistance** says how many degrees each watt adds between two places.

| Line to find | Value [A] |
|---|---|
| Drain-to-source voltage | 80 V maximum |
| On-resistance, 10 V gate, 25 °C | 1.06 mΩ typical, 1.35 maximum |
| The same with a 125 °C junction | **1.74 typical, 2.22 maximum** |
| Rise / fall time (how long each change takes) | 65 / 30 ns typical, at 40 V and 36 A |
| Thermal resistance, junction to case | 0.8 °C/W (bottom) |
| Junction temperature | 150 °C maximum |

Use the hot resistance: it is 1.64 times the cold one.

**Conduction loss** is current squared times resistance, while the switch is on. **Switching loss** occurs at each change, when the transistor briefly has both current and voltage.

## Worked sum: the top transistor of one phase

**Conditions.** Full battery, 37.8 V. The drive switches 20,000 times a second (20 kHz), our setting [C]. The joint stands still, and this phase carries the full peak current out to the motor. A still motor needs little voltage, so each transistor is on about half the time.

If the current flows the other way, the bottom transistor takes over the hard switching.

**20.3 A** is our bad-day estimate for holding 17.3 N·m through 15:1, gear friction included [D]. **60 A** is our current limit [C].

**Step 1, conduction at 60 A**, worst hot resistance:

½ × (60 A)² × 0.00222 Ω = **4.0 W**

**Step 2, switching at 60 A**, datasheet times:

½ × 37.8 V × 60 A × (65 + 30) ns × 20,000 per second = **2.2 W**

The first ½ is the time share. The second is there because current and voltage overlap roughly as a triangle.

**Step 3, compare with the maker.** The x1 firmware holds a loss formula fitted to bench tests [E]. We worked it by hand, with a 125 °C junction:

| Loss | 20.3 A | 60 A |
|---|---:|---:|
| Conduction, datasheet | 0.5 W | 4.0 W |
| Conduction, maker | 0.5 W | 4.2 W |
| Switching, datasheet | 0.7 W | 2.2 W |
| Switching, maker | **2.2 W** | **7.4 W** |
| Fixed switching loss, maker | 0.2 W | 0.2 W |
| **Total, maker** | **2.8 W** | **11.8 W** |

**Why three times more?** The maker's 7.4 W has two parts.

- **Slow gate, 5.1 W.** Switching means moving charge in and out of the gate. The datasheet test does it with 10 V through 6 Ω plus 1.8 Ω inside the part, so at most 1.3 A. The x1 asks for only 0.3 A to turn this transistor on and 0.2 A to turn it off [F]. Slower edges make more heat but smaller voltage spikes.
- **Losses the gate does not set, 2.2 W.** The maker fitted these from tests. Rise and fall times do not show them.

**Step 4, heat.** Warming = watts × thermal resistance. The firmware uses a deliberately cautious 4.28 °C/W from this junction to the **pad**, the copper under the part [E].

- Holding: 2.8 W × 4.28 = **12 °C** above the pad.
- 60 A for ever: 11.8 W × 4.28 = **50 °C** above it.
- 60 A for 200 ms, our test push: **40 °C**. The junction needs time to warm. It gets 63% of the way in 0.129 s (its **time constant**) and 79% in 200 ms.

**What this means.** The firmware starts lowering our 60 A limit when it estimates a 115 °C junction [G]. So a full 60 A pulse needs a pad below about 115 − 40 = 75 °C at the start. The pad warms too: 11.8 W × 0.2 s = 2.4 J, and at 0.65 J per degree [E] that is under 4 °C. Plan on 70 °C.

**Left out:** the other five transistors, which warm the same board, and the air.

## Voltage margin

The transistor must survive the supply *plus* a short spike at each switching edge. A braking motor also pushes energy back and lifts the supply. Our planned **clamp**, a switched resistor, burns that energy.

| Step | Voltage |
|---|---:|
| Full battery | 37.8 V |
| Highest with the clamp working (our simulation) [H] | 42.3 V |
| Drive switches off, our setting [C] | 47.8 V |
| Highest with a dead clamp (our simulation) [H] | 52.9 V |
| x1 limit [I] | 54 V |
| **Transistor limit** [A] | **80 V** |

**The spike.** Copper loops have **inductance**: they answer a change of current with a voltage. It is counted in nanohenries (nH): 1 nH gives 1 V when current changes by 1 A per nanosecond.

Take 5 nH, an estimate borrowed from another circuit of ours [H]. Take 60 A falling in 30 ns, or 2 A/ns. The spike is 5 × 2 = 10 V. At 54 V the transistor sees 64 V, so 16 V are left. The x1's real spike is **unverified**. Its slow edges should make it smaller.

**Cold removes a little.** The breakdown voltage typically falls 0.041 V per degree [A]: from 80 V at 25 °C to about 79 V at 0 °C.

**The x1's surge diode is no rescue.** This part across the supply should conduct when the voltage gets too high. It starts between 57.6 and 61.8 V, but may let 81.2 V through at 7.4 A [J]. That is above 80 V.

## Common mistake: believing the front page

Page 1 says **254 A**. That line assumes a case held at 25 °C, and note 5 says it is computed from temperature alone. The same table gives **36 A** on one square inch of copper in 25 °C air. The x1's maker allows 120 A peak [I]. We set 60 A.

"0.8 °C/W" hides a similar trap. It would turn our 11.8 W into only 9 °C. It covers the bare part. The maker's 4.28 was fitted on a real board, then raised by 22 to 44% for safety [E].

## Three questions

**1. What does 15 kHz save at 60 A, instead of 20?**
About 2 W in this transistor. Switching falls from 7.4 to 5.4 W and conduction stays. We still chose 20 kHz, because the firmware's limit on total drive power rises with the rate [C].

**2. A switch that can cut one heavy joint's supply may carry 38.6 A at the worst peak. Which loss matters in a CSD19532Q5B?**
Conduction, because it almost never switches. One part, 25 °C: (38.6 A)² × 4.9 mΩ (maximum) = 7.3 W [K]. Hot, about 1.75 times that: 12.8 W. Two in parallel halve the total, and each then makes a quarter.

**3. At 54 V and 2 A/ns, how much inductance uses up the whole margin?**
(80 − 54) V ÷ 2 A/ns = 13 nH. So capacitors belong right beside the transistors, to keep the loop small.

## Read next

1. [THERMAL](../../topics/THERMAL.md): all six transistors, with fan and air.
2. [Where returned energy goes](../switch/regen.md): what pushes the supply towards 80 V.

## Sources

moteus paths are inside `independent/commercial/vendor/moteus/`. Confidence: high for datasheet values, medium for losses, low for the spike.

- **[A]** onsemi [FDMT80080DC](https://www.onsemi.com/download/data-sheet/pdf/fdmt80080dc-d.pdf), Rev 3, pp. 1–3.
- **[B]** moteus `hw/x1/h_bridge.kicad_sch`, used three times.
- **[C]** [PACKAGE](../../topics/PACKAGE.md), settings table.
- **[D]** [Heat review](../heat/REVIEW.md), "Heavy joint hold". The motor pays all friction.
- **[E]** moteus `fw/moteus_hw.cc:573-661`, `fw/fet_thermal_model.h:527-690`. Code reading; raw test data not seen.
- **[F]** moteus `fw/drv8323.h:246-265`; TI DRV8353 datasheet, pp. 13–14, typical values.
- **[G]** moteus `fw/bldc_servo_structs.h:547-559`: 140 °C minus 25; `fw/bldc_servo_control.h:1002-1029`.
- **[H]** [STOPBOARD](../../topics/STOPBOARD.md), `clamp_peak` and `dead_clamp_peak`; [SHORT](../../topics/SHORT.md) for 5 nH.
- **[I]** moteus `docs/reference/hardware.md`, Electrical Limits.
- **[J]** SMBJ51D: Vishay [87606](https://www.vishay.com/docs/87606/smbj5cdthrusmbj120cd.pdf), p. 2; fitted per moteus `hw/x1/power_input.kicad_sch`.
- **[K]** TI [SLPS414B](https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf), p. 3; 38.6 A and the hot factor (read by eye) are our estimates, [silicon](../switch/silicon.md).

*Checked by a second reader, 2026-12-23. Every sum was redone by hand and the values compared with the local datasheets and code. Changed: the "three times" is about switching loss only, and only 5.1 of its 7.4 W come from the slow gate; the 0.8 against 4.28 °C/W explanation; the dead-clamp voltage and the hot loss in question 2 were added; drain, source, phase, case, thermal resistance, pad, time constant, clamp and nanohenry are now explained before use. Not checked: the web links, and the maker's raw test data.*
