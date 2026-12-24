# Challenge: the drives audit

*2026-12-23, second auditor. Reading and hand sums only. Nothing was run or measured. Project numbers are simulation or estimates.*

**The main verdict of [audit-drives](audit-drives.md) stands: most of this group was known, or was a short sum.** I agree with 20 of its 24 labels. I change one (row 24), and split three (10, 19 and 22) because one label hid two different results.

**Two of its proofs are wrong or incomplete, and should be repaired before the guide copies them.**

1. **Sum F uses the wrong noise.** The Revision E rule works on the mean of 12 readings. The audit used single readings. The verdict survives, but the table does not. The rule built on it, "6 times the noise", is also too weak for a check that runs 60,000 times a second.
2. **Sum A needs a third limit.** Heat and voltage alone would pick 10 cells over 9. The drive's own power limit is what rejects 10. The maker prints it, so the label does not change.

**One result is more interesting than either page says.** After its own fault, a moteus asks for zero current but also wipes its integrator at every step. So a spinning motor brakes almost as if its wires were tied through a small resistor. See [row 13](#row-13-what-moteus-really-does-after-a-fault).

## Agreed or changed, study by study

"Known" means already known. "Check" means the principle is known but our number was worth checking. "New" means no published equivalent was found.

| # | Study | Audit | Mine | Why |
|---|---|---|---|---|
| 1 | EVIDENCE-MOTORS | Known | **Agree** | It reads others' data. Quote it fully: of three motors with maker-fitted curves, two lose 23 and 25% at 57.83 A and one loses nothing |
| 2 | GEARING | Known | **Agree** | Heat sum repeated: 9.7, so 10:1 |
| 3 | PACKAGE, sizing | Known | **Agree, proof repaired** | Needs three limits, not two. See [Sum A](#sum-a-repaired) |
| 4 | PACKAGE, clamp | Known | **Agree** | 40.8² ÷ 1,353 = 1.23 Ω |
| 5 | PACKAGE, one list | Check | **Agree** | Conflicts between our own settings are not in any book |
| 6 | LEGRATIO, ratio | Known | **Agree, stronger** | With two-stage friction the sum gives 14.4:1, so 14:1 fails and 15:1 passes, as the study says |
| 7 | LEGRATIO, landing | Check | **Agree** | Two runs would have been enough. See [below](#row-7-two-landings-instead-of-nine) |
| 8 | LEGRATIO, easing | Check | **Agree** | Depends on sticking friction and on a load estimate. I found no sum for it |
| 9 | THERMAL | Check | **Agree** | The two heat cases differ by 1.42 times. Only a bench can choose |
| 10a | RIPPLE, ordinary motors | Known | **Agree, proof is weaker than it looks** | Sum C was fitted to the study's own output, so it cannot confirm it. The paper can. See [below](#row-10-one-label-two-results) |
| 10b | RIPPLE, loss of control at top speed | not separated | **Check** | The principle is published. Which drive fails where was not |
| 11 | FASTLOOP | Known | **Agree** | (24 ÷ 417)² = 0.33% |
| 12 | REGEN, voltage rise | Known | **Agree** | 1,680 and 1,398 µs, repeated |
| 13 | REGEN, after a fault | New | **Agree, wording changed** | "Keeps driving" is not quite right |
| 14 | SHORT, 20 mΩ | Known | **Agree** | I opened the data sheet: ±1 V, ±3 V for 200 ns, −5 V, −7 V for 200 ns, 2 µs. All correct |
| 15 | SHORT, phase pin | Check | **Agree** | The hand sum looked at one pin and missed it |
| 16 | CURRENTCHECK, idea | Known | **Agree** | Both vendor files read. ODrive's default margin is 8 A |
| 17 | CURRENTCHECK, number | Check | **Agree** | It holds at 15 kHz only. Our parts list uses 20 kHz |
| 18 | WEAKOUT | Check | **Agree** | See [below](#row-18-the-paper-is-further-away-than-it-looks) |
| 19a | REVEINJOINT, noise | Known | **Agree, proof replaced** | See [Sum F](#sum-f-repaired) |
| 19b | REVEINJOINT, healthy machines disturbed at low noise | not mentioned | **Check** | 9 of 14 disturbed at 0.04 A. Noise cannot explain that |
| 19c | REVEINJOINT, the main result | **skipped** | **Check** | "Revision E is not better than the repaired moteus" is the page's headline |
| 20 | SHOWDOWN | Check | **Agree** | I did not redo its force sum |
| 21 | ROBOTPACK, false stop | Known | **Agree, better source found** | 35 ÷ 1,614 = 0.0217 rad, above 0.020 |
| 22a | ROBOTPACK, stopping a robot that balances | part of row 22 | **Known** | See [below](#row-22-stopping-a-robot-that-balances) |
| 22b | ROBOTPACK, the rest | Check | **Agree** | Ankle stiffness, supply and heat together |
| 23 | SHAKE and SUPPLY | Known | **Agree** | 143,000 − 8,000 = 135,000, or 94%. 458,000 ÷ 369 = 1,241 |
| 24 | Checks that trip in healthy work | New | **Changed to Check** | Overshoot and loss of control near the voltage limit are published |

**New count for these 24 rows, after the splits:** 14 known, 13 worth checking, 1 new.

## The repaired proofs

### Sum F, repaired

*Row 19. Same inputs as the study.*

**The rule.** The three phase currents, each averaged over 12 readings, must add up to less than 0.293 A. The study says so itself, under "At the noise of a real board" in [REVEINJOINT](../../topics/REVEINJOINT.md).

**The noise.** Three readings add as √3. Averaging 12 divides by √12. So the sum flickers by √3 ÷ √12 = **half** the noise of one reading.

| Noise of one reading | Audit said: limit ÷ noise | Correct: limit ÷ noise | By luck, at 60,000 checks a second | Study saw |
|---:|---:|---:|---|---|
| 0.04 A | 4.2 | **14.6** | never | noise does not trip it |
| 0.145 A | 1.2 | **4.0** | about 3 times a second | 96 of 98 runs |
| 0.36 A | 0.5 | **1.6** | one check in ten | 98 of 98 runs |

**The corrected sum fits better.** The 98 runs last 0.030 hours, so 1.1 s each. At 3 alarms a second, the chance of a quiet run is e^−3.3 = 4%. That is 3 or 4 quiet runs of 98. The study had 2.

**It does not explain everything.** At 0.04 A noise can never trip this rule. Yet the monitor still disturbed 9 of 14 healthy machines. The study's own check points at winding resistance: the drive believed 13 to 31% too little in warm motors. That needed a simulation, or a real motor.

**What it means for rule D7.** Bell-shaped noise passes 6 times its typical size about twice in a billion checks. At 60,000 checks a second that is once in 2.3 hours for one joint, and **about once in 6 minutes for 24 joints**. A single-sample limit needs about 7.5 times (once in roughly four months for 24 joints), or must see several bad checks in a row. Real noise is not perfectly bell-shaped, so treat these times as optimistic.

### Sum A, repaired

*Rows 3 and 6. Same inputs as the study.*

**What was missing.** The moteus x1 limits its own power: 1,000 W up to 36 V, falling to 500 W at 44 V, at 15 kHz. It scales with switching rate (`vendor/moteus/docs/reference/hardware.md`, "Power Limits").

**Ten cells, 14:1, 20 kHz.**

- Full battery is 42 V. Limit: 1,000 − 500 × 6 ÷ 8 = 625 W, times 20 ÷ 15 = **833 W**.
- Needed, expected day: 47 A gives about 3.7 N·m. Times 168 rad/s is 624 W. Copper adds about 112 W. Total 736 W, so **13% spare**. The study says 12%.
- Needed, bad day: 57 A gives about 4.0 N·m, so 671 W, plus 206 W of copper. Total 877 W, so **5% short**. The study says 5% short.
- Voltage alone would show 28% spare at 10 cells. **So the audit's two sums would have chosen the wrong battery.**

**The "within one point" match is for one setting.** The audit compared with the table for 15 kHz. We chose 20 kHz, where 88% of the battery is usable, not 91%. The same sum at 15:1 then gives 24.8 × 0.88 ÷ √3 = 12.6 V against 11.6 V, or 9%. The study's stored table also says 9%.

**The lowest ratio, with a gear you can buy.** A two-stage gear has more friction: 11.9% plus 0.61 N·m (`studies/legratio/parts.py`; the second stage is partly an estimate).

- Bad day: (17.28 × 1.238 + 1.22) ÷ 0.0747 = 303 A. Divided by 21.0 A this is **14.4:1**.
- So 14:1 fails by 3%, and 15:1 passes on heat. LEGRATIO says exactly that.

**The cooling figure is even less certain than the audit says.** It gives 1.16 to 2.04 K/W. Our own [heat review](../heat/REVIEW.md) found two maker figures for still air, 40 A and 18 A. They differ about five times in heat, and the worse one means about 5.5 K/W. Then no ratio works. Rule D3's "1.7 times" should become "2 to 5 times until measured".

### Row 7: two landings instead of nine

A leg hitting the ground acts like a mass on a spring, so peak force follows the square root of the moving mass. The rotor's share of that mass grows with ratio squared. So force² = a + b × ratio².

Fit only the 8:1 and 15:1 rows (562 and 853 N): b = 2,557 and a = 152,000.

| Ratio | Fitted from two runs | LEGRATIO | Difference |
|---:|---:|---:|---:|
| 10:1 | 639 N | 660 N | −3% |
| 12:1 | 721 N | 746 N | −3% |
| 14:1 | 808 N | 820 N | −1% |
| 16:1 | 898 N | 883 N | +2% |

**Take away:** the *shape* is known. The two end points still needed a model or a drop test, so "worth checking" is right.

### Row 10: one label, two results

**Ordinary motors: known.** The audit's formula "41 ÷ √f + 200 ÷ f²" was fitted to our own table, so its agreement proves nothing. The outside paper is the real support. It plots motor loss falling and inverter loss rising with rate, with best points at 20 and 30 kHz for its two examples ([Amirpour 2025](https://research.chalmers.se/publication/546713/file/546713_Fulltext.pdf), section III-D, and abstract for 10 to 50 kHz).

**Top speed: worth checking.** The same study ran real vendor code and found drives losing control of a small fast motor. The cause is known. The *carrier ratio* is the number of switching cycles in one electrical turn. One open paper calls a ratio below 15 low, and warns that very low ratios can make the current loop unstable ([Machines 13, 995, section 1](https://www.mdpi.com/2075-1702/13/11/995)).

**That one number sorts our own failures well:**

| Our simulation | Control steps per electrical turn | Result |
|---|---:|---|
| M8325s stand-in on x1 at 79% of top speed | 15,000 ÷ 950 = 16 | Fine |
| The same at 86% | 15,000 ÷ 1,030 = 14.5 | Sometimes loses control |
| Small ironless motor, moteus, 25 kHz, 10,000 rpm | 25,000 ÷ 3,000 = 8 | Shuts down |

Top speed is taken as 1,200 electrical turns a second, the lower end the study gives. The ironless motor had added inductors. **This sort is mine, from three cases, so it is a hint and not a law.**

### Row 13: what moteus really does after a fault

*Code reading, moteus commit `dfd74db`. Confidence high for the text, medium for the size of the effect.*

- The audit and [REGEN](../../topics/REGEN.md) say it keeps driving for 192 control periods.
- **The request is zero current**, not the old current: `ISR_DoStopped` calls the current loop with 0 and 0 (`bldc_servo_control.h:1565-1574`). Another library page, [ride-through](../followup/ride-through.md), already says this.
- **But the loop is crippled.** `ISR_ClearPid` runs at every step. In fault mode it always wipes the integrator, the part that would cancel the motor's own voltage. In stopped mode it does not, until the count ends (same file, the `ISR_ClearPid` function).
- So only the proportional part is left, and it acts like a resistor.

**By hand, for REGEN's motor.** It generates ⅔ × 0.08 × 96 = 5.1 V. The loop's gain is 2π × 500 Hz × 16 µH = 0.050 V/A, assuming the loop speed was capped at control rate ÷ 30. Winding and board add 0.044 Ω. Current: 5.1 ÷ 0.094 = **54 A at most**.

**The stored runs fit.** With a 50.4 V battery the drive carried 14 A when it tripped. It then peaked at 46 A as delivered, against 33 A with the 192 steps removed (`studies/regen/vendor.json`).

**Why it matters.** The braking after a fault does not depend on what was asked. A fast joint that trips while barely braking can still push energy back. Setting `servo.cooldown_cycles` to 64 stays the right cure. **"New" stands**: the maker's documents in our copy never mention `cooldown_cycles`, and one web search found no report of this. The code itself is public.

### Row 18: the paper is further away than it looks

I opened [Energies 16, 5722](https://www.mdpi.com/1996-1073/16/15/5722). Three limits matter to us:

- The 20% resistance test was simulated, not measured.
- Its hardware runs were at 500 and 2,000 rpm. Nothing was near standstill.
- It gives no number for the fault threshold.

So the method is known and our threshold is not. The audit's label and its warning are both right.

### Row 21: a closer source

The patent application the audit cites is about *contact*. It turns twist into torque and stops when the torque is too high. It does not look for broken sensors.

**[US9205560B1](https://patents.google.com/patent/US9205560B1/en) (filed 2014) is closer.** It compares motor-side and joint-side positions through the gear ratio, and reports a fault above a threshold. It also uses belt stretch times stiffness in a similar check against a tension sensor. *Prior art only. This is not legal advice.*

### Row 22: stopping a robot that balances

The audit lists "locking one leg while the other moves fells the robot" as not predictable.

**The general warning is published.** A 2026 paper says emergency stops for humanoids cannot simply cut power, and need a planned fallback motion ([arXiv 2603.22703](https://arxiv.org/pdf/2603.22703), abstract and introduction). An industry guide says a brake that locks a robot in mid-stride only freezes the fall ([Joint brakes in humanoid robots](https://humanoid.guide/humanoid-robot-joint-brakes/)).

**What was ours:** the case of *one* limb locking alone, and that a shared brake wire helps while standing but hurts while stepping. I found no source for that in one search.

### Row 24: why it is not new

- **Overshoot trips healthy drives, and makers' staff say so.** ODrive staff tell a user that fast changes can push current above the soft limit, and to raise the hard limit ([forum thread](https://discourse.odriverobotics.com/t/making-odrive-pro-as-agressive-as-possible/12996)). That user's case was hard reversals, not top speed.
- **Loss of current control at high speed is published**, as row 10 shows.
- **What was ours:** the counts, such as 10 of 12 field-weakening runs stopped at 2 times. A simple sum does not give them. At its default ratio of 0.5, moteus field weakening adds at most √(1 + 0.5²) = 1.12 times the limit. The runs reached 1.8 to 3.7 times. So the peaks come from poor control, not from the extra current asked for.

## Studies the audit skipped

No page in this folder's four audits names these. I read their findings and main tables, not their code.

| Study | Main result | My label | Reason |
|---|---|---|---|
| [BUILDOPEN](../../topics/BUILDOPEN.md) | Copying an x1 repays its setup after about 440 boards | **Known as a method** | $15,500 ÷ saving per board. At 500 boards: 15,500 ÷ (155 − 116) = 397. Its cost model missed four real prices by up to 2.5 times, so get a quote instead |
| [FORK](../../topics/FORK.md) | Sense resistors in the motor leads survive a short without power diodes | **Check** | The amplifier type exists for this. The supply came within 9% of its limit, which no sum gave |
| [LATEST](../../topics/LATEST.md), clamp | A 2 Ω clamp lets three braking joints reach 48.5 V | **Known** | √(1,170 W × 2 Ω) = 48.4 V. The page gives this sum itself |
| LATEST, branch switch | Its driver chip sees pins move faster than allowed | **Check** | The limit is one line in the data sheet. The size of the jump needed a circuit model |
| LATEST, monitor | Notices 480 of 480 wrong voltages while turning | **Check** | Later runs on other machines were less kind |
| [REVENEW](../../topics/REVENEW.md) | A brake that holds a load may not catch it | **Known** | The page's own sum: 7.5 + 18.8 + 44.1 = 70 mm needed, 65 mm available |
| [SECONDDRIVE](../../topics/SECONDDRIVE.md) | VESC cannot take a stiffness with a command | **Known** | Reading one message format shows it |
| SECONDDRIVE, brake | VESC's time-out brake lets a leg fall, 0 of 4 passed | **Check** | Found in simulation, then explained in the source |
| [MULTIAXIS](../../topics/MULTIAXIS.md) | One processor can run a finger. Servo choice follows makers' graphs | **Known** | Data-sheet reading. One pick was withdrawn after reading the maker's graph |
| [BRUSHED](../../topics/BRUSHED.md) | One board from finger to leg is nearly possible | **Known** | A table of makers' limits |

ENGINE, FRESH, STARTER, IMAGE and SCHEDULE are about our own tools. The question "was it known?" does not fit them.

## Changes for the guide's rules

| Rule | Change | Strength after the change |
|---|---|---|
| D1 | Keep. [Lenze's page](https://www.manualslib.com/manual/1598415/Lenze-I950.html?page=268) confirms that loss in single phases doubles at standstill. It does not print 71%: that is our arithmetic, 1 ÷ √2 | Medium to strong |
| D2 | **Three sums, not two:** heat, voltage, and the drive's power limit at *full* battery | Strong as arithmetic |
| D3 | "Be ready for 1.7 times" becomes **"2 to 5 times until measured"** | Medium |
| D7 | **"6 times" becomes "at least 7.5 times for one sample, or several samples in a row". Count the noise after any averaging** | Strong as arithmetic, if the noise is bell-shaped |
| D8 | Cite US9205560B1 beside the first patent | Medium |
| D9 | Altium gives no exact number. It says buy for "tens, hundreds, or even a few thousand units". The 1,000 is our estimate | Medium |
| D10 | Do not cite Sum C as proof | Medium |

**One rule to add.**

| # | Rule | Why it works | When it fails | Strength | Source | Check in under an hour |
|---|---|---|---|---|---|---|
| D11 | Keep at least 15 control steps in one electrical turn. Turns per second = rpm ÷ 60 × pole pairs | The motor turns while the drive is still calculating. At 15 steps, one step is 24 electrical degrees | Drives that correct for the delay go lower. Small motors can trip earlier, when voltage runs out | Medium: one paper, and our simulations | [Machines 13, 995, section 1](https://www.mdpi.com/2075-1702/13/11/995) | One division. For 20 pole pairs at 15 kHz: 3,000 rpm at most |

## Experiment card

**Does a moteus brake harder than asked after its own fault?**
*Why it matters:* it decides how much energy a clamp must take when a drive trips. *Method:* rerun REGEN's one-joint case at the same speed. Trip the drive while it brakes at 0, 10 and 40 A, with `cooldown_cycles` 256 and 64. *Expected by hand:* about 40 to 54 A after the trip in all three cases at 256, and almost none at 64. *Would change our minds:* current that falls towards zero within 1 ms at 256. *Load:* light. *Priority:* medium. If confirmed, it is worth a report to the maker, which is the owner's decision.

## What I did not check

- I reran nothing. I read pages, some model code and vendor source.
- I did not redo rows 5, 8, 9, 15, 17 and 20. I agree with them from reading only.
- I did not open TI's SLVAF66 or INA296 pages again.
- Searches were few, about seven. "Not found" means not found in those.
