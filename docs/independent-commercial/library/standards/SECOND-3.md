# Second review 3 of 3, "standards": would the change really help?

**All six proposed design changes are worth keeping, but each needs a correction. None changes what we buy or which drive we choose.** Findings 7 to 10 change nothing a builder does.

**The most useful correction:** for a weak brake supply, do not only add an alarm. Our board already measures the 24 V rail but switches the coil at a fixed third of it. Let the program use the measured voltage. That removes most of the problem without a new part.

*2026-12-23. Reading and hand sums only. I assumed each finding is true and asked: does the change fix it, what does it break, do we have it already, is something cheaper? I did not re-check the accident reports or legal texts. Project numbers are simulation or estimates. Nothing was built or measured. This is not a safety assessment.*

**Duty:** the share of the time a switch is on. **Drag:** a brake that rubs although it should be open.

## Verdicts

| No. | The change | Verdict | My evidence, short |
|---|---|---|---|
| 1 | Until a button rule is tested, step only under an overhead support | **Uphold with correction** | A tether stage exists, but the next stage drops it after counting false stops only. Add the button rule to that gate |
| 2 | Test each brake at 1.3 times its load | **Uphold with correction** | Finds a brake below 38 % of its rating instead of 29 %. The torque must be counted *at the brake*, and the present start order cannot run the test |
| 2 | Repeat every 8 hours or shift | **Uphold with correction** | Adds little to "once per working day". On a loaded leg it must wait for a supported pose |
| 3 | Check for a weak brake supply while running | **Uphold with correction** | Gap confirmed in the firmware. First correct the duty, then warn. Do not close the brake at once |
| 4 | Before service, a stand or pin carries the arm | **Uphold with correction** | On the bench our rule already covers it: arm hanging, supply off. Needed for joints that cannot hang |
| 5 | Plan how to free a trapped person | **Uphold with correction** | No page has a plan. The 193 N is a low figure: the brake may be 75 % stronger, which gives 306 N |
| 6 | Coated rotor screws, no liquid thread locker | **Uphold**, other page | Maker's text confirmed. But FIRSTJOINT has no brake |
| 7 | Public force table is not a pain limit | **Not upheld** as a change | We use only its hand and lower-leg rows, the two that roughly agree |
| 8 | No stop path protects a finger in a gap | **Not upheld** as a change | No change is named, and no page claims that protection |
| 9 | Most counted deaths: robot moving under power | **Not upheld** as a change | Supports a rule we already have |
| 10 | ISO 13482 is being replaced | **Not upheld** as a change | Nothing to build, buy or test |

## Rows of the contradiction table

| Row | Verdict | Why |
|---|---|---|
| STOPBOARD 40, 49: button closes all brakes | **Uphold as a warning** | Write there that it may fell a stepping robot. Do not change the circuit yet |
| STOPBOARD 255: 17.3 N·m | **Uphold with correction** | See finding 2 |
| STOPBOARD 355: once per working day | **Not upheld** | That line is about hidden pairs of faults that block the *supply cut*. It is another test |
| STOPBOARD 131: a third brake fault, drag | **Uphold** | Add it as "not modelled". The walk through the faults knows only "does not grip" and "does not open" |
| STOPBOARD 149: "24 V rail low" | **Uphold** | `walk.py` sets the rail to 0 V for "low". Write "24 V rail gone" |
| STOPBOARD 286: lower limit missing | **Uphold** | `stopboard.c` line 206 has 0.4 A as a bare number, not among the stored limits. So the limits table and its checksum do not cover it |
| ARCHITECTURE 215: one brake over people | **Wording only** | HOLDARM already says one brake is not enough for a heavy arm. Link to it |

## Details

### 1. The button: put it into the gate we already have

**What exists.** BALANCE line 99 wants the robot to hang from a stand in early tests. FALSESTOP stage 4 runs it on a tether. Stage 5 takes the tether away once there was "no unexplained stop". That gate counts false stops. It does not ask what the button does to a stepping robot.

**The change that matters:** stage 5 also needs a tested button rule. This is one sentence.

**Does the support fix it?** It catches the fall. It does not make the button right, and it does not protect a person beside the robot.

**What it can break.** A slack line does not catch gently. By hand, for 45.5 kg:

- Weight: 45.5 × 9.81 = 446 N.
- With 50 mm of slack and 50 mm of stretch, like a spring: 2 × 446 × (50 + 50) / 50 = 1,785 N, four times the weight.
- So keep the line almost tight, and size the frame and the hook for several times the weight. The factor is an estimate.

**Cheaper than a new button circuit:** a separate "stand still" request to the robot computer. The red button stays direct. A timer in the red button's path would leave a misbehaving program in charge for longer. Card A should therefore include a program that is alive and gives wrong orders.

### 2. The push test: right size, three things missing

**What it gains.** 17.3 / 15 = 1.15 N·m is 29 % of 4 N·m. 1.5 N·m is 38 %. The price is 1.5 / 0.083 = 18 A for a few seconds instead of 14 A.

**Count the torque at the brake.** With the arm level, gravity already puts 1.15 N·m on it.

| Motor pushes | Torque on the brake |
|---|---:|
| 1.5 N·m, arm hanging | 1.5 N·m |
| 1.5 N·m upwards, arm level | 1.5 − 1.15 = 0.35 N·m. A nearly dead brake passes |
| 1.5 N·m downwards, arm level | 1.5 + 1.15 = 2.65 N·m. With a dead brake the drive throws the arm down |

STOPBOARD line 255 already says "count gravity in". A bare "1.5 N·m at the motor" would lose that. **Test with the arm hanging or on a stop.**

**The start order must change.** STOPBOARD runs the start test in step 2, with the branch off and the drives in reset. The push needs a live drive, so it belongs between steps 4 and 5, before any brake opens.

**The interval on a robot that stands.** A push test on a loaded knee can make it fall. "Due" should mean: test at the next supported pose, and start no new work before that.

**"Its load", not 22.5 N·m everywhere.** That figure is for the heavy joint. Each joint needs its own.

The same corrections were reached in the [brakes](../brakes/REPORT.md) area. I recalculated them here.

### 3. A weak brake supply: correct it first, then warn

**The gap is real in the firmware too, not only in the model.**

- `boardfirmware/fw/stopboard.c` line 164 looks only for a rail above 28 V.
- `boardfirmware/fw/board_g474.c` line 114 holds the coil at a fixed 1,667 of 5,000 steps, a third of whatever the rail gives.

**By hand, rail at 20 V.** The coil has 9.55 Ω cool, and 9.55 × 1.39 = 13.3 Ω when 100 °C warmer.

| Holding rule | Coil voltage | Cool | Hot |
|---|---:|---:|---:|
| Today, a fixed third | 6.67 V | 0.70 A | 0.50 A |
| Duty = 8 V / measured rail, here 40 % | 8.0 V | 0.84 A | 0.60 A |

**So the first change is one line of program:** duty = 8 V divided by the measured rail, with an upper limit of 40 %. The rail is already read. No part is added.

**What it can break.** If the reading is wrong and says 20 V when the rail is at 24 V, the coil gets 9.6 V and 1.0 A cool. That is below the 1.45 A alarm. The coil runs warmer and the brake grips somewhat later. Without the 40 % limit a bad reading could hold the coil fully on, and STOPBOARD gives up to 81 ms for that case.

**What it does not fix:** a bad contact or a damaged coil. For those, keep the proposed current check, but as a **warning that asks for a planned stop**.

- Today a current below 0.4 A closes the brake at once (`decide.h`, `COIL_NONE`). That is right for a broken wire.
- Doing the same at 0.54 A would add false stops: 0.60 A is a *healthy* hot coil, only 0.06 A away. A false stop can fell a stepping robot.
- 0.54 A is a guess until card C has measured when the brake really starts to rub.

**A second check that needs no limit from card C:** compare motor current with movement just after the brake opens. VIRTUALJOINT line 119 already proposes it for a brake that never opened, and says it was not tried. It should also show strong drag at the start. It does not see drag that begins later.

**The start test should not accept 20 V.** The coil needs its full voltage to open, and mayr lists "no overexcitation" (no raised opening voltage) as misuse (B.8981.EN, p. 19). His ±10 % is written for the coil's nominal voltage (p. 20). Using it for the 24 V is my assumption. It would give 21.6 V.

**Card B is not worth running before the change.** Reading the code already answers it: nothing reacts between 28 V and the 0.4 A limit. Keep it as a test of the new rule.

### 4. Taking the motor off

**On the bench we have the rule.** BENCHDAY and MEASURE say: before a hand goes in, arm hanging or on its lower stop, supply off, meter near 0 V. An arm that hangs has nowhere to fall.

**Where it is missing:** a hip, knee or shoulder on a whole robot, which cannot always hang. No page says that loosening the motor, gear or coupling also removes the brake.

**The rule in the right order:** let it hang or rest first. Use a stand or pin only if it cannot.

**A pin brings its own fault.** Left in, it meets the drive: 60 A × 0.083 × 15 = 75 N·m, or 750 N on a pin 0.1 m from the axis. Give it a long red flag, and make the first move after service small and at low current. BENCHDAY step 2 is already such a move.

**FIRSTJOINT is the wrong page.** Its joint has no brake: the word does not occur there. Use BENCHDAY, HOLDARM and STOPBOARD.

### 5. Freeing a trapped person

*Proposal only, not approved for use. Any hardware step needs the owner's written yes first.*

**No page has a plan.** DISTURBANCE line 101 says only that detection "frees nobody". Our main protection stays: nobody within reach. A plan costs an hour and covers the day somebody breaks that rule.

**The force can be higher than the report says.** mayr gives the brake torque a tolerance of +75 % (B.8981.EN, p. 15, note 1), so up to 7 N·m. Gear friction is left out here too and adds to every row.

| Moving the arm by hand against the brake, 0.4 m out | 4 N·m brake | 7 N·m brake |
|---|---:|---:|
| Upwards | (60 + 17.3) / 0.4 = 193 N | (105 + 17.3) / 0.4 = 306 N |
| Downwards | (60 − 17.3) / 0.4 = 107 N | (105 − 17.3) / 0.4 = 219 N |
| Upwards with a bar 1 m long | 77 N | 122 N |

**The cheapest plan:** supply off, a bar that fits the arm lying beside the bench, a second person present, and a coupling or arm that comes off with one known tool. Support the arm before loosening it, because of finding 4.

**Do not start with a switch that opens the brake.** It lets 17.3 N·m drop onto the person, 43 N at 0.4 m and more closer in. It also adds a way round the stop board. If it is wanted later, it should work only with the main supply unplugged.

**Afterwards,** test the brake again. mayr p. 25 says a lining that was pulled through needs regeneration.

**Try the plan on a soft dummy with the supply off,** never on a person.

### 6. Rotor screws

**Confirmed** in B.8981.EN, 23/11/2023, section 9.1, p. 23. The project also keeps the 2022 issue, so name the 2023 one. For size 80 the rotor screws are M3 at 1.1 N·m (5.2.2, p. 16, item 12).

**It costs nothing and brings no new fault that I found.** Whether a coated screw may be used twice is **unverified**: ask the screw's maker. The note belongs with the brake joint's parts and in BENCHDAY, not in FIRSTJOINT.

### 7 to 10. True or not, nothing to do differently

- **7.** DISTURBANCE line 109 uses 140 N for a hand and 130 N for a lower leg, and says it claims no compliance. The report itself says these two rows roughly agree with measured pain. A footnote is enough.
- **8.** Slower motion, covers and closed gaps would help a finger, but the finding names none of them. "Nobody within reach" already covers the bench. It becomes a design question when a robot is meant to work beside people.
- **9.** It supports the distance rule in RECOMMENDATION. The report says so itself.
- **10.** Note it in ROBOTS. Look again when the text can be read.

## What to do, in order

1. Correct the pages: STOPBOARD 40, 131, 149, 255 and 286, and FALSESTOP stage 5.
2. Change the coil duty rule on paper, with card B as its test.
3. Move the push test after the drives wake.
4. Write one page for service and for freeing a person before the first joint **with a brake** gets power.
5. Card A, with the misbehaving program added. Card C when a brake is on the bench.

## What I did not check

- The accident reports, the EU text, the DGUV guide and the force tables. I took them as the report states them.
- How a brake of this size starts to rub. Nobody here has a number.
- Whether the 24 V converter can really sag to 20 V in our circuit.
- Whether a correction of the duty disturbs the current reading. The board samples a switched current.
- The other second reviews of this area. I did not read them.
