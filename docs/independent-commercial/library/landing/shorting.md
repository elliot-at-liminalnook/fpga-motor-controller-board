# Shorting the motor windings as a brake

> **Status after the reviews.** [SECOND.md](SECOND.md) and [REPORT.md](REPORT.md) win where this page differs. Fallen: one resistor per joint; 50 mΩ stays. The rotor's 130 N·m is not what the gear feels, which is about 91 to 107 N·m by hand.

**Our "tied windings" claim survives a hand check, but only as a claim about a linear motor model.** The braking force, the sinking speed and the currents all follow from the published motor constants. Published work supports the same shape of curve, and one paper measured it on a car motor within a few percent. Nobody we found has measured it on a robot joint motor of this kind.

**Three things on our page need changing.**

1. **The proposed normally-on transistor is a poor match.** Its own curves show that, hot and with no gate voltage, it stops behaving like a small resistor near 150 A. Our simulation asks for up to 218 A.
2. **One resistor value does not suit both legs and arms.** The 50 mΩ chosen for a leg lets a loaded arm sink about three times faster than a bare short. But a bare short at arm speed brakes the rotor with about 130 N·m, of which the gear feels about 91 to 107 N·m by hand. **This change fell:** keep 50 mΩ.
3. **Shorting through the drive is not a power-loss brake.** The drive opens its transistors on any fault, and its gate chip opens them when the supply falls to 8.0 to 8.8 V.

Nothing here was built or measured by us. Numbers marked "hand" are our arithmetic.

## Words

- **Shorting, or tying:** joining the motor's three wires. The turning magnets then drive a current that opposes the motion.
- **Flux linkage, ψ:** how much magnet field one winding catches. It sets both torque and voltage.
- **d current and q current:** the winding current split in two. The q part makes torque. The negative d part pushes against the magnets and can weaken them.
- **Characteristic current:** ψ / L, the steady current a shorted motor tends to at very high speed.
- **Demagnetisation:** lasting loss of magnet strength, caused by too much opposing current, worst when the magnets are hot.
- **Bare short:** no added resistor.

## The check by hand

Inputs, from the [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html): 0.083 N·m/A, 24 mΩ and 9.9 µH per phase, 20 pole pairs. The leg has a 12:1 gear and a 0.14 m lever, so the rotor turns 12 / 0.14 = 85.71 rad per metre of fold.

| Step | Sum | Result |
|---|---|---:|
| Flux linkage | 0.083 / (1.5 × 20) | 2.767 mWb |
| Characteristic current | 2.767 mWb / 9.9 µH | 279.5 A |
| Largest braking torque | 1.5 × 20 × (2.767 mWb)² / (2 × 9.9 µH) | 11.60 N·m |
| Same at the foot | 11.60 × 85.71 | 994 N |
| Total resistance used in our page's own check | winding 24.1, transistors 3, resistor 50 mΩ | 77.1 mΩ |
| Damping at low speed | 1.5 × (20 × 2.767 mWb × 85.71)² / 77.1 mΩ | 438 N·s/m |
| Sinking speed under 8 kg | 78.45 N / 438 N·s/m | 0.179 m/s |
| The same with a bare short, 27.1 mΩ | 78.45 / 1,245 | 0.063 m/s |

**Both page values, 994 N and 0.179 m/s, are confirmed.** The largest torque does not depend on the resistor. The resistor only sets the speed at which it occurs: 1.60 m/s of fold for a bare short, 4.54 m/s with 50 mΩ added.

What the resistor does at a fold speed of 1.2 m/s (rotor 102.9 rad/s, electrical 2,057 rad/s, 5.69 V of motor voltage, ωL = 20.4 mΩ):

| | q current | d current | Total | Force at the foot |
|---|---:|---:|---:|---:|
| 50 mΩ added | 69 A | 18 A | 71 A | about 490 N |
| Bare short | 134 A | 101 A | 168 A | about 955 N |

**The resistor buys magnet safety.** It cuts the opposing d current by more than five times here, and halves the force.

**These sums assume the iron never saturates.** Saturation means that extra current brings less and less field. The maker rates 80 A for 3 s. Above that, real torque is probably lower and real current higher. By how much is unverified.

## What it would change in our design

- **Keep winding braking as a helper for legs.** The physics is sound. It cannot hold a load, because torque falls to zero with speed.
- **Do not order the listed transistor on the strength of our page.** Look for a switch that stays a small resistor at 220 A when hot, blocks both ways, and closes without power.
- **Fallen: choose the resistor per joint.** Keep 50 mΩ, the only value simulated on the arm.
- **Give the tie circuit its own stored charge,** and let it close only after the drive is off. Otherwise it shorts the supply, about 380 A by hand. Two published robot patents store charge. Do not rely on the drive.
- **Put the magnet test early.** It is cheap, and no maker figure replaces it.
- **Limit deliberate tests.** Servo makers treat this brake as an emergency function with a limited number of uses.

## Findings

**1. The braking curve has a peak, and our formula puts it in the right place.**
- Value: a simulated 0.168 N·m peak at 202 rad/s for a small robot motor. The peak lies where q and d currents are equal, which is our condition ωL = R.
- Source: Boston Dynamics patent [US12311543B2](https://patents.google.com/patent/US12311543B2), description of figures 7 and 8.
- Type: another company's simulation. The motor's resistance and inductance are not given, so we could not redo it.
- Confidence: medium. The condition agrees, the number cannot be checked.
- Affects: topics/LANDCATCH.md.

**2. The steady braking curve has been measured on a car motor, and a good model matched it.**
- Value: predicted peak braking torque 2.9 N·m, or 3.5 %, below the measured one. Current at 700 rpm 148.6 A, about 2.4 % below the model. Motor: 35 kW, interior magnets.
- Source: Olson and others, IEEE Access 12 (2024), section V-C and figure 12, [open copy](https://iris.polito.it/retrieve/handle/11583/2992454/748783).
- Type: measured.
- Confidence: high for that motor, medium for ours. Their model used measured saturation. Ours has none.
- Affects: topics/LANDCATCH.md, "Can the numbers be trusted?".

**3. The first milliseconds can be much worse than the steady state in a low-resistance motor.**
- Value: a direct short from 21 N·m at 1,500 rpm was simulated to pass a 200 A limit by 44 %, about 288 A, with a torque reversal of 140 N·m within 6 ms. The paper calls that more than the motor's nominal torque.
- Source: same paper, section V-E and figure 14a.
- Type: simulation in a paper whose milder cases were measured.
- Confidence: medium.
- Affects: topics/LANDCATCH.md, current table.

**4. With 50 mΩ our motor should show almost no such overshoot. With a bare short at high speed it would.**
- Value: the extra swing shrinks by exp(−πR / ωL). At 1.2 m/s this is about 1 part in 100,000 with 50 mΩ, and 1.6 % bare. At 396 rad/s of rotor speed, bare, it is about 34 %. That speed is 100 rpm/V × 37.8 V. The current would then peak near 330 A.
- Source: hand, from the two-current motor equations with constant speed and no starting current.
- Type: estimate.
- Confidence: medium. No saturation. A motor already pushing hard starts from a worse point.
- Affects: topics/LANDCATCH.md.

**5. Demagnetisation is mainly a high-speed problem, and the worst start is hard braking.**
- Value, for a modified Prius motor (table read from extracted text): opposing d current of 753 A at 4,000 rpm from no load, and about 1,015 A from full generating current at 500 rpm. The simple ψ / L value is 0.075 Wb / 0.25 mH = 300 A. At 300 rpm the magnets kept at least 0.5 T, which the authors did not find worrying.
- Source: Alatalo and Thiringer, Chalmers report 2016:1, tables 3 and 4 and section 10, [PDF](https://publications.lib.chalmers.se/records/fulltext/248962/local_248962.pdf).
- Type: simulation, not measured.
- Confidence: medium for the trend, low for transfer to our motor. Its magnets are buried in iron.
- Affects: topics/LANDCATCH.md. **It also warns us:** with saturation, the peak was 2.5 times ψ / L. The linear theory allows 2.

**6. Magnet type and temperature decide whether a short is safe.**
- Value: in one study a motor with rare-earth magnets became less tolerant when hot, and one with ferrite magnets when cold. For the ferrite machine open circuit was the better choice.
- Source: Politecnico di Torino, ECCE 2023, sections II-D and III, [PDF](https://iris.polito.it/bitstream/11583/2985704/1/ECCE2023_safeStateModes.pdf).
- Type: simulation.
- Confidence: high for the direction of the effect.
- Affects: joint/outside/PARTS.md, which has no magnet grade. The ODrive page names none either.

**7. A motor with 12 slots and 14 poles took real short circuits when cold.**
- Limit: its magnets are buried like spokes, so it says little about ours. No hot rotor was tested.
- Value: peak current matched most models within 5 %. The authors report no demagnetisation risk at low rotor temperature.
- Source: World Electric Vehicle Journal 15(11), 536, section 3.7, [page](https://www.mdpi.com/2032-6653/15/11/536).
- Type: measured current. The demagnetisation statement rests on field simulation.
- Confidence: medium. We read it through a text extractor, with garbled equations.
- Affects: topics/LANDCATCH.md.

**8. Our simulated currents pass the motor's published limit.**
- Value: at 1.8 m/s, up to 69 A with torque gone, 95 A stuck, 168 A the wrong way, 63 A with a broken gear. At 3.6 m/s, up to 218 A. The maker allows 80 A for 3 s.
- By hand, 168 A with 77.1 mΩ is about 134 A of q and 101 A of d current. The d part is 36 % of ψ / L. At 218 A it is about 170 A, or 61 %.
- Source: `studies/landcatch/results/built.json`; ODrive page; hand.
- Type: our simulation and an estimate.
- Confidence: medium. **We cannot say the magnets survive.** The maker is silent.
- Affects: topics/LANDCATCH.md lines 267 to 273.

**9. The listed normally-on transistor runs out of current when hot.**
- Value: with 0 V on the gate, typical on-resistance at 175 °C rises from 43 mΩ at 20 A to about 90 mΩ at 150 A, where the curve ends. The output curve reaches only about 143 A at 10 V. At 25 °C it is about 40 mΩ at 200 A.
- Source: onsemi UJ3N065025K3S/D rev. 4, table on page 3, figure 3 on page 4 and figure 8 on page 5, read by eye, [PDF](https://www.onsemi.com/download/data-sheet/pdf/uj3n065025k3s-d.pdf).
- Type: maker's specification, typical curves.
- Confidence: high that it is unsuitable for 218 A when hot, medium on the exact values.
- Affects: topics/LANDCATCH.md, parts table. The 250 A pulse rating is given at 25 °C case temperature and does not promise low resistance.

**10. That transistor needs a constant negative gate voltage to stay open.**
- Value: threshold between −14 and −6 V. The leakage ratings use −20 V. If that bias fails while the drive is switching, the tie closes onto a live bridge.
- One device probably cannot block both directions at our voltages, because it can conduct backwards with a few volts across it. That is our inference from the threshold, not a maker's statement.
- Source: same sheet, page 3.
- Type: maker's specification, plus inference.
- Confidence: high for the bias, medium for the blocking.
- Affects: topics/LANDCATCH.md, "How the tying is triggered".

**11. moteus shorts the wires only while it is healthy and supplied.**
- Value: the brake state turns all lower transistors on. A driver fault, too high a bus, a bus under 4 V or overheating each move it to the fault state, which switches the transistors off. The gate chip itself switches them off when its supply falls to 8.0 to 8.8 V.
- **Our own reset lead ends it too.** Our stop board resets the drive, and topics/FAULTWIRE.md line 123 counts on that turning the transistors off. So the drive's short and our reset cannot be used together.
- moteus can also enter this state by itself when messages stop, with `servo.timeout_mode` 15.
- Source: `fw/bldc_servo.cc` DoBrake; `fw/bldc_servo_control.h` lines 1781 to 1800 (enter the fault state), 1830 to 1833 and 1565 to 1580 (stop the output); `fw/bldc_servo.cc` lines 1307 to 1314 and 1327 to 1332 (gate driver off); vendor copy dfd74db; TI DRV8353 sheet SLVSDY6A, section 8.3.6.1 and the undervoltage rows of the electrical table.
- Type: code reading and maker's specification.
- Confidence: high.
- Affects: topics/LANDCATCH.md, topics/ROBOTSTOP.md.

**12. After a supply cut the short lasts only as long as the drive's capacitors.**
- Value: 1.2 mF falling from 37.8 to 8.8 V gives ½ × 0.0012 × (1,429 − 77) = 0.81 J. That lasts 0.8 s at 1 W of standby draw and 0.4 s at 2 W.
- A shorted motor returns nothing to the supply, so it cannot keep its own brake alive.
- Source: hand. Capacitance from `joint/outside/data.py`. The standby draw is an example, not a measurement.
- Type: estimate.
- Confidence: medium.
- Affects: topics/ROBOTSTOP.md. **In our favour:** that covers the first catch of a landing, if the drive is otherwise healthy.

**13. The robot industry has published ways to short windings with no supply.**
- Value: Boston Dynamics describes capacitors of 10 to 1,000 µF that turn on three transistors when power is lost, with optional series resistors to soften the brake. US9114536B2 does the same for robot arms, and brakes only after the bridge is off.
- Source: [US12311543B2](https://patents.google.com/patent/US12311543B2), figure 5; [US9114536B2](https://patents.google.com/patent/US9114536B2).
- Type: vendor claim. A patent does not prove a product uses it. Neither gives measurements.
- Confidence: high that the idea is published, low on performance.
- Affects: the stop board's scope. Patents may also limit who can sell such a circuit. We did not study that.

**14. Some servo drives keep the short after control power is lost, and larger ones do not.**
- Value: Panasonic MINAS A6B keeps its dynamic brake on in sizes A to F and releases it in G and H. It asks for about 10 minutes of rest after use at high speed.
- Source: MINAS A6B manual, section 8-4, page 74, [copy](https://manualslib.com/manual/2019181/Panasonic-Minas-A6b-Series.html?page=76).
- Type: maker's specification.
- Confidence: high.
- Affects: topics/ROBOTSTOP.md. A power-off short is ordinary engineering, but it must be designed in.

**15. Makers treat it as a limited-life emergency brake.**
- Value: Mitsubishi expects about 1,000 stops from rated speed, one every 10 minutes, within its recommended load inertia. Its relay adds about 10 ms.
- Source: MR-J4 manual, section 15.4.3, for a direct-drive motor, [copy](https://homeappliance.manualsonline.com/manuals/mfg/mitsubishi/mrj4brj.html?p=473).
- Type: maker's specification, read on a mirror site.
- Confidence: medium.
- Affects: topics/LANDCATCH.md. A relay that slow would lose part of the advantage over our 24 to 32 ms brake.

**16. Too strong a winding brake can itself make a robot fall.**
- Value: no numbers. Kawasaki weakens the brake at an emergency stop so that arms and knees fold gradually instead of locking.
- Source: [US12113469B2](https://patents.google.com/patent/US12113469B2), description.
- Type: vendor claim.
- Confidence: medium.
- Affects: topics/ROBOTSTOP.md. It is evidence for a resistor and against a bare short in legs.

**17. The arm result in our page agrees with a hand sum.**
- Value: 44 A through about 77.5 mΩ means the rotor turned near 62 rad/s, or 4.2 rad/s at the joint. The torque is then 3.6 N·m at the motor, times 15 = 54 N·m. The page shows 49 to 66 N·m in the gear.
- Type: hand check of our simulation.
- Confidence: medium. The speed is worked back from the current.
- Affects: topics/LANDCATCH.md, complete joint.

**18. The best resistor for an arm is not the leg's.**
- Value: 17.3 N·m through 15:1 is 1.153 N·m, or 13.9 A. With 77.1 mΩ the arm sinks at 1.29 rad/s, which is 0.52 m/s at a hand 0.4 m out. With a bare short, 0.45 rad/s and 0.18 m/s. Gear friction, left out here, slows both.
- At 4.2 rad/s a bare short gives about 105 A of q current, 8.7 N·m at the motor and 130 N·m at the joint.
- These torques act on the rotor, not on the gear. The 75 N·m flange once named here was already rejected; the chosen one is rated 100 N·m (PARTS.md line 13).
- Source: hand.
- Type: estimate.
- Confidence: medium.
- Affects: topics/LANDCATCH.md, "This may help every joint". It applies equally to the moteus brake command, which is a bare short.

**19. Most of the heat goes into the added resistors, not the motor.**
- Value: their share is 50 / 77.1 = 65 %. The largest electrical loss in our full set was 17.4 J at 1.8 m/s and 39.7 J at 3.6 m/s, so about 11 and 26 J in three resistors. At 168 A they take 1.5 × 168² × 0.05 = 2.1 kW for a moment.
- Source: `built.json` and hand.
- Type: our simulation and an estimate.
- Confidence: medium.
- Affects: topics/LANDCATCH.md, which names no resistor.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| LANDCATCH.md line 255, "Tying without power" | UJ3N065025K3S, 25 mΩ typical, 250 A pulsed | True at 25 °C. Hot, near 150 A, about 90 mΩ (finding 9) |
| LANDCATCH.md line 273 | 250 A for pulses that keep it below 175 °C | The rating exists. At 175 °C and 0 V gate the curve reaches only about 143 A at 10 V |
| LANDCATCH.md line 196, "This may help every joint" | Same 50 mΩ used on the arm | It helps the stop, but the arm then sinks about 3 times faster than with a bare short (finding 18) |
| LANDCATCH.md line 58 | "Fast and free" | Free in walking power. It adds switches, pulse resistors, stored charge and a new way to short the bridge |
| LANDCATCH.md lines 235 and 247, one wire open | Hardly shows in hits | The model doubles the resistance. That gives the right average torque at low speed. The real torque would swing between zero and twice the average, which was not modelled |
| LANDCATCH.md line 256, "Tying by the drive" | Works only while the drive is alive | Correct but too mild. It also ends on any drive fault (finding 11) |

The 994 N, the 0.179 m/s and the arm's gear torque are **not** contradicted.

## What remains unknown

- **The M8325s magnet grade, its temperature limit and its demagnetising current.** The maker's page gives none of them.
- **Its torque and inductance above 80 A.**
- **A measured shorted-winding curve for any robot joint motor.** Five searches for robot, quadruped, exoskeleton and drone motors found patents and no measurement. This is not proof that none exists.
- **What happens with one phase shorted.** A [2003 paper](https://minds.wisc.edu/items/cd7c26cd-bcb8-4333-bb11-7d270d2863a4) says in its abstract that uneven shorts are more severe and risk the magnets more. We saw the abstract in search results only.
- **Whether the gear survives repeated winding stops.**

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**A. Do the magnets survive?**
- Why: every use of tied windings depends on it, and the maker is silent.
- Method: spin the bare motor with another motor, behind a guard and with nobody near. Record its open-circuit voltage per rad/s. Short it through 50 mΩ, then bare, at rising speeds, first cold, then with a warm rotor. Measure the voltage again after each step at the same temperature.
- The test must reach 168 A with a warm rotor. A pass at 71 A proves little, because the maker already allows 80 A for 3 s.
- Expected by hand: no lasting change. 71 A at 103 rad/s with 50 mΩ, 168 A bare.
- Would change our minds: a lasting voltage loss above 1 %, clear of measuring error.
- Load: hardware. Priority: high.

**B. The braking curve.**
- Why: our model has no saturation.
- Method: same rig with a torque sensor. Hold each speed briefly.
- Expected: 11.6 N·m peak, bare, near 137 rad/s of rotor speed.
- Would change our minds: a peak under 8 N·m, or current more than 25 % above the sum.
- Load: hardware. Priority: high.

**C. Saturation in the landing study.**
- Why: findings 3 and 5 show that linear models can understate peak current.
- Method: repeat the full set with inductance and torque falling above 80 A, by 0, 20 and 40 %.
- Expected: more current, less force, and still no hits with the 46 mm block.
- Would change our minds: hits at 1.8 m/s, or currents above 280 A.
- Load: heavy. Priority: medium.

**D. The resistor for the arm.**
- Why: one value cannot give both a gentle stop and slow sinking.
- Method: complete joint with 0, 10, 25 and 50 mΩ, and with 50 mΩ followed by a bare short at low speed. Fresh machines, several moments.
- Expected: about 91 to 107 N·m in the gear at 0 mΩ, about 54 N·m at 50 mΩ, sinking at 0.45 and 1.29 rad/s without friction.
- Would change our minds: gear torque with a bare short no higher than with 50 mΩ.
- Load: heavy. Priority: high.

**E. A tie circuit that closes without power.**
- Why: the listed transistor does not fit.
- Method: on paper, compare three ordinary transistors held on by a capacitor with normally-on parts. Then a circuit simulation: supply cut, drive still switching, lost bias, one device failed.
- Expected: ordinary low-voltage transistors win on resistance. The capacitor must hold the gates for at least 0.5 s.
- Would change our minds: no way to prevent closing onto a live bridge.
- Load: light. Priority: medium.

## Sources opened

- [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html): M8325s constants. No magnet data.
- [Olson and others 2024](https://iris.polito.it/retrieve/handle/11583/2992454/748783): abstract, section V, conclusion.
- [Chalmers report 2016:1](https://publications.lib.chalmers.se/records/fulltext/248962/local_248962.pdf): nearly all of the text and tables. Figures not viewed.
- [Torino, ECCE 2023](https://iris.polito.it/bitstream/11583/2985704/1/ECCE2023_safeStateModes.pdf): section II and extracts of III to V.
- [World Electric Vehicle Journal 15(11), 536](https://www.mdpi.com/2032-6653/15/11/536): through a text extractor.
- Patents [US12311543B2](https://patents.google.com/patent/US12311543B2), [US9114536B2](https://patents.google.com/patent/US9114536B2) and [US12113469B2](https://patents.google.com/patent/US12113469B2): descriptions, through a text extractor, the first and third in part.
- [US12337470B2](https://patents.google.com/patent/US12337470B2), CMR Surgical: holds joints with a powered current, not a passive short. Not used as evidence.
- [US7072740B2](https://patents.google.com/patent/US7072740B2), Sony: switches a joint motor between shorted and open to set its damping. First part only. No power-loss data.
- [Roboteq note](https://roboteq.freshdesk.com/support/solutions/articles/70000681905-calculating-the-motor-dynamic-braking-3-phase-short-current): the same current law, with a table that rises towards ψ / L. A worked example, not a measurement.
- [onsemi UJ3N065025K3S/D rev. 4](https://www.onsemi.com/download/data-sheet/pdf/uj3n065025k3s-d.pdf): pages 1 to 6.
- TI DRV8353 sheet SLVSDY6A, local copy: protection table and sections 8.3.6.1 to 8.3.6.3.
- Panasonic MINAS A6B page 74 and Mitsubishi MR-J4 section 15.4.3, on mirror sites, linked above.
- moteus firmware, local vendor copy dfd74db: brake, stop, fault and timeout code.
- Our own `studies/landcatch` model, hand checks and results.
- [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334) on gravity-loaded axes: a word search found nothing on winding brakes.

**Could not open:** Kollmorgen's dynamic braking note (refused) and web help (timed out), though search excerpts say its AKD drive has a current limit for this brake; the 2003 short-circuit paper by Welchko and others (abstract seen in search results only); Egorov's 2015 thesis on surface-magnet motors and a Sheffield paper on the same motor type (fetch limit). **The last two are the best next reading,** because they cover motors with magnets on the rotor surface.
