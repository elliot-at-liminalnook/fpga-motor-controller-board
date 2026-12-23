# Automatic set-up measures a joint well. It improves motion only through a torque model, and mainly on a soft joint

**After the same set-up, adding a torque model on the robot computer cut following error from 16.1 to 4.2 thousandths of a radian (mrad) on a soft joint.** The set-up alone changed nothing visible: the maker's own calibration gave 16.0. On a stiffer joint the drive's own integral correction gave 4.7, close to the model's 4.2. These are middle results of six simulated joints the program had never seen.

**A push on the joint's own end stop finds a slipping coupling.** No clamp or added sensor is needed. It refused 5 of 5 couplings that slipped below the approved load. Without that push, all six slips were accepted silently.

**The push also shows the most load the coupling has been seen to carry. That is not a safe working load: it has no margin.** We asked for 3.2 N·m. Two of six joints could not deliver that at the drive's 20 A limit.

**A wrong gear ratio still cannot be seen from the motor side.** It was accepted 6 of 6 times. An output encoder or a known weight caught all six.

Nothing here argues for a custom motor controller.

**Nobody may be under or within reach of a powered joint, at any step. That includes you.** Before a hand goes in: the arm rests on its lower stop, supply off, and the meter reads close to 0 V. **With the power off nothing holds a raised arm: it falls.** No stop described here is certified, and none protects people. This holds for every move below, also when a program makes it.

These are **our simulations**. The drive firmware is the maker's own code, running inside. Joint spreads, faults and friction are our estimates. No hardware was touched.

> **Corrected after review.** The first version credited 18.7 to 3.8 mrad to automatic set-up, and said slips need a clamp. Both were wrong. We changed the procedure and tested it on new joints. [What changed](#what-the-review-changed)

## What was tested

- **Joints:** small geared joints, 8:1 to 10:1, with random motor lead order and encoder direction.
- **Drive:** a moteus c1. The set-up program sees only its telemetry, 1,000 times a second, plus any extra sensor fitted. The hidden joint runs in a separate process.
- **Order:** settings were tuned on development joints. Three new selection joints passed a rule written beforehand. Six new confirmation joints then ran once. Tables use those six unless they say otherwise.
- **Six is few.** No failures in six tries still allows a true failure rate near 39% (95% limit). Each joint was tried with every fault, so faults do not add more joints.

## Does it help at the output?

Average (RMS) following error at the output, in mrad, middle of six joints. The motion was never used for fitting.

| Joint stiffness, at the motor | Maker's calibration only | Our set-up | + drive's integrator | + our torque model |
|---|---:|---:|---:|---:|
| Soft, 0.5 N·m/rad | 16.0 | 16.1 | 8.0 | **4.2** |
| Stiff, 1.2 N·m/rad | 8.4 | 8.1 | 4.7 | **4.2** |

At the output that is 32–50 N·m/rad soft and 77–120 stiff. The integrator gain was the best of four tried on four development joints.

- **Use the model when the joint must stay soft**, or when peaks matter. Middle peak error on the stiff joint was 7.1 mrad with the model and 11.1 with the integrator.
- **What is left is mostly gear play and twist.** A hand calculation from friction, load, stiffness and play matches the drive-alone results within 12%. Neither method can see play from the motor side.
- **The model goes stale.** On a stiff joint with extra load it gave 6.4, worse than the integrator's 5.4. A three-second stroke at power-up brought it to 4.5.

| After a change, soft / stiff | + integrator | + model | + model updated at power-up |
|---|---:|---:|---:|
| Extra 0.8 N·m load | 9.3 / 5.4 | 9.2 / 6.4 | **4.6 / 4.5** |
| Warm | 6.8 / 4.5 | 5.8 / 4.7 | **4.1 / 4.2** |
| Worn gears | 15.5 / 10.2 | 13.4 / 10.6 | **10.0 / 10.0** |

**Pushing on a stop.** Asking for torque by nameplate current missed by 0.39 N·m on the middle joint. A friction model cut that to 0.14, and a 20 Hz shake to 0.11. The worst single errors were 1.27, 0.76 and 0.73.

## How much load can each joint be approved for?

The program approves only what the coupling was seen to carry, up to the 3.2 N·m asked for. Figures are N·m at the output.

**"Approved" means proven once, with no margin.** With the end-stop push, a coupling that slips 10% above the approved load was missed on 1 of 4 joints, and one that slips 30% above it on all 4. If a coupling or gear slips in use, the arm falls: neither the drive nor a brake on the motor side can hold it ([virtual joint](topics/VIRTUALJOINT.md#the-faults-to-worry-about)). Work well below these figures, and fit end stops or a counterweight. We have not worked out how far below.

| Joint | Gear | True limit at 20 A | Approved: end stop | Approved: clamp | Approved: with load cell |
|---|---|---:|---:|---:|---:|
| 10 | 9:1 | 3.3 | 3.2 | 3.2 | 3.2 |
| 11 | 8:1 | 3.1 | 2.5 | 2.5 | 3.0 |
| 12 | 9:1 | 4.1 | 3.2 | 3.2 | 3.2 |
| 13 | 9:1 | 2.7 | 1.9 | 2.4 | 2.5 |
| 14 | 8:1 | 3.6 | 2.9 | 2.9 | 3.2 |
| 15 | 10:1 | 3.6 | 2.9 | 2.9 | 3.2 |

- **Why less without a load cell.** Motors lose torque at high current, and the drive cannot see it. We allow for 25% loss at 20 A, the most our simulated motors have. A load cell replaces that guess.
- **This is a brief push, not a continuous rating.** Told to hold 20 A, the drive fell to 14.2–16.5 A within a second on six development joints. We did not trace which firmware limit does this.
- **The stop and gears must survive the push.** True torque reached 4.0 N·m in the pushes we scored, 24% over the load asked for.

## Silent errors

A **silent error** means the program approved something it should have refused.

| Hidden fault, and the sizes tried | Motor side only | + end-stop push | + output encoder | + known weight | Everything |
|---|---:|---:|---:|---:|---:|
| Coupling slips at 1.7–3.1 N·m | **6 of 6 silent** | 0 | 6 | 6 | 0 |
| Gear ratio one step off, 10–12.5% | **6 of 6 silent** | 6 | 0 | 0 | 0 |
| Sticky spot, 0.4–1.2 N·m | 0 | 0 | 0 | 0 | 0 |
| Something in the way | 0 | 0 | 0 | 0 | 0 |
| Load cell reads 35–65% of true | not used | not used | not used | not used | 0 |

One slip, at 3.1 N·m, was correctly accepted: that joint was approved for only 1.9–2.5.

These faults are large. Smaller ones get through, so we also shrank each fault on four joints:

| Fault | Caught on 4 of 4 | Partly caught | Missed on all |
|---|---|---|---|
| Slip, relative to the approved load | 98% and below | 110%: 3 of 4 | 130% by the stop push. The clamp caught 1 |
| Sticky spot | 0.3 N·m | 0.2: 1 of 4 | 0.1 |
| Gear ratio, by weight | 3% | 1.5%: 2 of 4 | |
| Gear ratio, by output encoder | 6% | **3%: 1 of 4** | 1.5% |
| Weak load cell | reads 70% | 80%: 2 of 4. 90%: 1 of 4 | |

The encoder's alarm is set at 2%, so missing a 3% error is a defect. We suspect the fast strokes, from a single trial on one joint. It is not fixed.

**Needless refusals:** none of six sound joints, and four of six with unusual but usable friction. That friction varies around the turn and looks like a sticky spot.

## Changes after set-up

| Change, found by the power-up stroke | Caught |
|---|---:|
| Motor leads swapped, or encoder reversed | 6 of 6 each |
| Extra 0.8 N·m of arm load | 6 of 6 |
| Wear | 6 of 6 |
| Warm joint with thinner grease | 5 of 6 |
| Nothing changed | 0 of 6 false alarms |

**The drive must know the arm's angle first.** One motor encoder repeats every motor turn, which is 36–45 degrees at the output. We started each joint one turn away from home, both ways. The stroke noticed 11 of 12 times and missed one. Use an output encoder, a homing move, or a rest position known to within half a motor turn.

## Safe order of moves

| Step | Move | Stops if |
|---|---|---|
| 1. Winding | Small voltages, rotor nearly still | No current flows |
| 2. Encoder sweep | One slow motor turn each way | Not finished in 26 s, or the maker's fit rejects it |
| 3. Gentle, then fast strokes | Up to 4 rad/s. Finds torque per ampere and magnet angle | Motor falls 0.45 rad behind, or leaves the declared travel |
| 4. Slow strokes | Friction, gravity, cogging | A sticky spot, or over 0.2 N·m unexplained |
| 5. Known weight, hung on with the supply off and the arm resting on its lower stop | Two strokes with 1.5 N·m added | Reads over 5.5% from expected |
| 6. End-stop push | Three short pushes | Motor creeps over 0.5 mrad per push, or runs on |
| 7. Clamp (optional) | Slow push both ways | Motor creeps |
| 8. Load cell | Push on the stop with a shake | Differs by over 15%, or needs over 40% torque loss to explain |

Limits run in our command player on the host, not in the drive.

**The maker's calibration needs help on a loaded arm.** It left the magnet angle 0.08–0.16 electrical radians out, which step 3 corrected. Its torque-constant routine asks for a motor that can "spin freely" (`moteus_tool.py:1529`).

## Extra steps for a robot leg

*Added on 2026-12-22,* from the [whole-robot study](topics/ROBOTPACK.md) (our simulation). The set-up program does not do these yet. Do them with the leg off the ground in a stand, nobody within its reach, before the watcher is trusted.

1. **Match the counts at joint angle zero.** Put the joint at its zero mark, then tell the drive which motor turn it is on. If you match them at whatever pose the robot wakes up in, a wrong gear shows only once the leg moves.
2. **Check the ratio with the output sensor.** Fold the joint by 1 rad and divide motor turns by joint turns. In simulation this came within 0.18 of the true ratio on 12 robots, enough to tell 13:1, 14:1 and 15:1 apart. That sum left out sensor error.
3. **Measure each gear's stiffness.** Load the joint with a known torque both ways and read both angle sensors. The watcher needs the figure within about 10%. Our clamp push above was 20% off in the middle and 53% at worst, so it is **not good enough**. Use a known weight and the output sensor.
4. **Prefer stiff knee gears.** With our first rules, robots with a knee gear below about 0.7 of its catalogue stiffness did not finish a deep crouch. With the newer rules all 40 robots finished it. But the two healthy robots that were stopped by mistake, in a half-second crouch, both had a soft knee. A stiff gear lowers the risk and does not end the falls: robots with normal gears also fell after a sensor slip ([Recover](topics/RECOVER.md#soft-gears)).

## How well does it measure?

| Quantity | Middle error | Worst of six |
|---|---:|---:|
| Torque per ampere | 0.7% | 1.3%. One development joint was 2.0% out |
| Winding resistance | 0.5% | 0.8% |
| Fixed friction | 0.010 N·m | 0.013 |
| Friction that grows with load, using the weight | 0.015 | 0.048, on true values of 0.05–0.14 |
| Arm gravity | 0.4% | 2.9% |
| Gear stiffness, from the clamp | 20% | 53% |
| Torque lost at 20 A, from the load cell | 9 points | 15 points. Rough only |
| Inductance | 42% high | 42%. Cause not found |

Letting the winding stay warm between moves shifted torque per ampere by at most 0.2 points on six development joints.

**Fitting method: use plain least squares.** This is a first-round result on five joints. A small neural network predicted torque better only with unusual friction, 0.106 against 0.151 N·m.

## Time and cost

**Do not start here.** This is for a joint that already runs. First come the c1 noise test and the first joint, in [this order](OPEN-PATH.md#the-next-five-steps).

- **Drive time:** about 2.3 minutes per joint with everything, including about 35 s of waits in the maker's tool. Handling is our guess, 10 minutes per joint, so 24 joints take about 5 hours.
- **These set-up parts cost about $433 for one joint with a c1. This is not the price of a first joint.** From nothing, with motor, gear, instruments and protection parts, plan about $1,490, and that joint uses an n1 ([first joint](topics/FIRSTJOINT.md#checklist-for-a-beginner-in-order)). The $433 is drive $69, bus adapter $39, supply and cut-off $150, clamp and end stops $60, weights $20, load cell $65 and output encoder $30. Sources are the [architecture](ARCHITECTURE.md), [fleet](FLEET.md) and [gearing](topics/GEARING.md) studies. The encoder price is a guess.
- **Buy a strong end stop and a known weight first.** Together they caught every slip below the approved load and every wrong ratio. The load cell mainly lets you approve more load.

## What the review changed

| Objection | Verdict | Action |
|---|---|---|
| The 18.7 to 3.8 gain is the torque model, not set-up | Right | Maker-only arm added |
| Gain depends on softness and an untuned integrator | Right | Both stiffnesses, tuned gain |
| Slip does not need a clamp | Right | End-stop push added |
| Clamp never reached rated load | Right | Higher torque limit. Approval follows proven load |
| One joint could not deliver rated load | Right, two of the new six | Approved load reported |
| Counts hide fault size | Right | Ranges and shrinking faults added |
| Every move restarted cold | Right, but small | Heat now carried. The suggested 1% error did not appear |
| Power-up check assumes a known angle | Right | Stated and tested |
| "A custom drive would be just as blind" | Never tested | Removed for slip. For gear ratio it is our reasoning: no drive can see past the gears from motor signals |

**Corrected on 2026-12-23,** after an independent reader's report: the approved load is now called what it is, a proven load without margin. The safety paragraph says that a raised arm falls when the power goes off. Soft knee gears are no longer a reason to reject by themselves, and $433 is no longer presented as the price of a joint.

We also slowed the fast stroke, which had refused a sound heavy arm, and made the program refuse a load cell that needs over 40% torque loss to explain.

## What this does not show

- **No real joint.** Real friction, wiring noise and loose parts may defeat these checks.
- **One motor, one drive, one gear type.** ODrive and VESC set-up routines were not run.
- **The slip is idealised.** It gives way cleanly at one torque, the same both ways, and we pushed one way. A coupling that grips again, or slips only when warm, was not tried.
- **The end stop is rigid and never yields.** A soft stop could look like a slip.
- **No contact test at the stiffer setting.** Soft may be needed for touch, where the model's advantage returns.
- **Friction, cogging and gear shapes mostly match the form we fit**, which flatters the model.
- **The supply was ideal**, and a frozen host was not tested.
- **Scoring runs start cold**, so tracking after long work is unknown.

## Repeat it

From `independent/commercial`:

```
python3 studies/commission/build.py
python3 studies/commission/study.py tune            # then: selection, confirmation (about 30 minutes in all)
bin/light python3 studies/commission/study.py table
bin/light python3 -B -m unittest tests.test_commission
```

Data: [second round](../../independent/commercial/studies/commission/results-second.json), [side checks](../../independent/commercial/studies/commission/checks.json), [first round](../../independent/commercial/studies/commission/results.json). Code: [studies/commission](../../independent/commercial/studies/commission/README.md).
