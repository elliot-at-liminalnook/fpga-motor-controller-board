# Boards: the eight rules to design by

**Three fixes cost least: draw shunt sense wires properly, add a battery-side surge diode, and fit gate resistors.** Our stop-board pages lack all three.

2026-12-23, from [A](boards-A.md), [B](boards-B.md) and the [challenge](boards-CHALLENGE.md). We built and measured nothing. "By hand", costs and hours are our estimates.

*Shunt*: small current-measuring resistor. *Gate*: a transistor's control pin. *Branch*: supply cable feeding a few drives. *Pre-charge*: filling capacitors slowly.

## 1. Take shunt sense wires from inside its own pads

- **Number:** wrong tap points cost 18 to 35%.
- **Why:** solder and copper resist about as much as the shunt.
- **Fails:** it does not remove amplifier offset or shunt tolerance. Makers differ on the best edge: follow the shunt's drawing.
- **Strength:** strong, three independent measurements.
- **Source:** [ROHM](https://fscdn.rohm.com/en/products/databook/applinote/common/pcb_layout_guide_for_sensing_circuits_using_shunt_resistors_an-e.pdf) pp. 3–4: 2.36 mΩ read from 2.00, then 2.04. [ODrive](https://discourse.odriverobotics.com/t/current-sense-scale-error/321): true current 74% of the reading. [Analog Devices reprint](https://www.radiolocman.com/review/article.html?di=655891), table 1: 22.8%.
- **Check:** pass a known 10 A, no motor; compare with a meter.
- **OUR STATUS: missed.** [STOPBOARD](../../topics/STOPBOARD.md) plans 0.25 mΩ and gives no sense layout. [The count](../stopboards/SECOND.md) proposes two 0.5 mΩ parts side by side. By hand, 2.5 µΩ of stray copper is 1%.
- **Fix:** one layout line: separate sense pairs from both shunts, joined through small equal resistors. $1, 2 hours.

## 2. A switch that cuts current needs protection on both sides

- **Number:** wire energy is ½ × inductance × current². By hand, 0.5 µH at 293 A holds 21 mJ.
- **Why:** wire current cannot stop at once. The battery side jumps up; the load side swings below ground.
- **Fails:** diodes limit height, not speed.
- **Strength:** strong physics; guidance from one maker.
- **Source:** [TI TPS4811-Q1](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf), PDF pp. 38 and 40: surge diode and capacitor at the input, diode at the output.
- **Check:** compare wire energy and current with the diode's pulse curves.
- **OUR STATUS: half missed.** The [parts list](../../../../independent/commercial/architecture/supervisor_bom.csv) has an input capacitor and two output diodes, but no input surge diode. [SHORT](../../topics/SHORT.md) simulated 104–105 V without ceramic at the switch and 48–54 V with 10 µF.
- **Fix:** list 10 µF ceramic plus a surge diode at the input. Check its pulse curve: an SMCJ40A is rated 23.3 A for 1 ms ([Vishay](https://www.vishay.com/docs/88394/smcj.pdf)), far below 293 A. About $2, 4 hours with a simulation. It does **not** cure the driver's 60 V/µs limit.

## 3. Every power switch must be off when its controller is dead

- **Number:** 5.1 to 20 kΩ from gate to source.
- **Why:** unpowered outputs float, and stray charge can turn a transistor on.
- **Fails:** a transistor already shorted. "Off" also drops a loaded joint until its brake grips.
- **Strength:** strong physics; both sources are TI.
- **Source:** [UCC21330](https://www.ti.com/document-viewer/UCC21330/datasheet/GUID-18D74DA0-8727-4BAE-A55E-4595F522973B); [SLVAF66](https://www.ti.com/lit/pdf/slvaf66) section 6.2, PDF p. 18.
- **Check:** hold the processor in reset, then unplug it. Measure every gate, no motor.
- **OUR STATUS: followed for logic, missed for gates.** STOPBOARD simulates a dead processor and has reset and health pull-downs. No gate resistor for Q6–Q9 appears in either parts list. Its open item 18: a dead board cuts power before the brake grips.
- **Fix:** 10 kΩ per discrete gate, after checking each driver's datasheet. Under $1, 1 hour. Item 18 stays open.

## 4. Never connect a live supply without pre-charge, and size it for a short

- **Number:** 24 V peaked at 57 V with 10 µF and 1 µH. With 22 µF it was 41 V.
- **Why:** cable inductance and low-loss capacitors ring.
- **Fails:** pre-charge at the battery does not protect a joint plugged in later.
- **Strength:** strong.
- **Source:** [Linear Technology AN88 reprint](https://www.radiolocman.com/review/article.html?di=665593), table 1. moteus `electrical-setup.md`, "Hot plugging".
- **Check:** by hand, 37.8² / 15 Ω = 95 W into a short. Compare 110 ms of that (10.5 J) with the resistor's pulse curve.
- **OUR STATUS: followed in the newer pages, missed in STOPBOARD.** [MEASURE](../../MEASURE.md) forbids live plugging. [Leg power](../specs/leg-power.md) P13–P16 ends by measured voltage, refuses a short and switches pre-charge off. STOPBOARD still uses a fixed 110 ms, and our program keeps pre-charge on while running ([count](../stopboards/SECOND.md)).
- **Fix:** copy P13, P14 and P16 into STOPBOARD and `stopboard.c`. $0, 3 hours.

## 5. Name the part that absorbs braking energy with the battery full or cut off

- **Number:** 24 V rose to 32 V in one test. By hand, 1 mF from 37.8 to 45 V stores only 0.30 J.
- **Why:** a braking motor is a generator.
- **Fails:** a slow joint burns it in its winding; by hand, ours below about 26° per second.
- **Strength:** strong.
- **Source:** [TI SSZTCH8](https://www.ti.com/document-viewer/lit/html/SSZTCH8/GUID-DE5BCF99-20E7-4AEE-9B5E-6868089AF0F8), figure 1. moteus `electrical-setup.md`, "Hardware design considerations".
- **Check:** compare falling-load energy with ½CV².
- **OUR STATUS: followed, with one maker's rule broken for a good reason.** [RECOMMENDATION](../../RECOMMENDATION.md) puts a clamp on every branch. The maker advises at most 8 cells for sharp braking; we chose 9 for speed at low battery ([REGEN](../../topics/REGEN.md)). No clamp resistor is finally chosen (leg power P18).

## 6. Keep supply ceramics 5 mm from board edges, and clear of screws and connectors

- **Why:** bending cracks them, and a cracked one can short the battery.
- **Fails:** very small boards; use flexible-ended parts there.
- **Strength:** strong on placement.
- **Source:** [Vishay 49088](https://www.vishay.com/docs/49088/49088_technicalpaper.pdf), PDF p. 2. [moteus maker](https://blog-575.pages.dev/2020/05/15/more-mlcc-learning/): about 8 of 40 boards failed, cracking judged most likely.
- **Check:** measure the layout. Electrical tests miss many cracks.
- **OUR STATUS: missed on the design page.** [Own boards](../ownboards/REPORT.md) requires it for both stop boards, without a distance. STOPBOARD does not mention it.
- **Fix:** add "5 mm, flexible-ended, no snapping". About $1, 15 minutes.

## 7. Measure ground shift under load before trusting a logic wire

- **Number:** ODrive saw 1.2 V spikes between two ground pins at 10 A.
- **Why:** motor current through shared copper makes a voltage.
- **Fails:** a meter misses short spikes; use an oscilloscope.
- **Strength:** medium; one board, simple physics.
- **Source:** [ODrive thread](https://discourse.odriverobotics.com/t/grounding-issue-on-the-left-side-of-the-board/161).
- **Check:** step up a free motor's current; measure between logic grounds.
- **OUR STATUS: followed as a plan.** STOPBOARD's reset lead becomes unsure at 0.98 V. [Wiring](../wiring/SECOND.md) change 1 orders the measurement.

## 8. Read a connector's temperature rise, not only its amperes

- **Number:** by hand, 20 A at 85 K becomes 20 × √(30/85) = 12 A at 30 K.
- **Why:** heat follows current squared.
- **Fails:** short peaks; use rms current.
- **Strength:** medium; the scaling is an estimate.
- **Source:** XT30U seller's sheet, section 1.2 (project copy `amass_xt30u.pdf`, PDF p. 4).
- **Check:** read the rise beside the rating.
- **OUR STATUS: followed.** Leg power P8 refuses to choose a plug until rms current is known.

## Held back

- **Check gate settings after firmware updates:** sound, but one maker. Use firmware 1.1.2 or later.
- **Tight switching loop; 100–300 ns edges; capacitor ripple:** custom drives only.
- **Prove a footprint on one board:** one maker's evidence.

## Rejected

- **2 µF per watt:** TI itself calls the advice nebulous.
- **Capacitor ripple is 0.7 of motor current:** a peak, not our holding case.
- **Connectors at 0.7 of rating:** too hopeful for an XT30.
- **15 cm² per watt:** needs free air; a joint housing has none.
- **Always split grounds, or never:** makers disagree.
- **No 90° corners:** no failure found.
- **Transistors at twice the bus:** measure the peak instead.
- **A clamp diode is enough:** a 30 V part let 32 to 35 V through.
- **A current limit makes first power safe:** one student board still lost six drivers.
