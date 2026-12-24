# Small stop board without a processor: specification

**Proposal only. Never simulated, never drawn, never built, not an owner decision.** Version 5, 2026-12-23. It answers the [fourth review](small-stop-board-REVIEW4.md), which attacked version 4. Earlier reviews: [first](small-stop-board-REVIEW.md), [second](small-stop-board-REVIEW2.md). Reading and hand sums only. Joint numbers are our simulation or estimates. Nobody has reviewed the changes of version 5. Short verdict: [FINAL](small-stop-board-FINAL.md).

**It is ready for the light logic check, not for drawing.** The [cases and expected answers](#first-does-the-logic-hold) are listed below.

**It is not worth building as a board of its own.** With its holes closed it is not simpler than the watching board:

| | This board | Watching board, without supply cut |
|---|---:|---:|
| Parts that do a job, one joint | **29** | 22 |
| Same, four joints | **110** | 61 |
| Order and report wires per joint | 8 | A bus |
| Program on the board | None | About 120 h to write and prove |
| Drives that push wrongly but still send pulses | Not noticed | Noticed |

- **The proof did not go away. It moved.** After a stuck latch, a stuck B input or a broken Q1, some stops end well only if the robot computer reacts within a few milliseconds.
- **What is worth keeping is the core,** not the board: [five circuit ideas for the watching board](#what-to-keep).
- **What would change this:** nobody can make the watching board's program trustworthy. Then this page is the fallback, and its [logic check](#first-does-the-logic-hold) comes first.

**What version 4 repairs:**

- **B now holds the drive in reset directly,** through a second reset transistor that does not pass the latch.
- **Both direct reset paths are proven at every start.** In version 3 only one could be.
- **A drive that ignores its reset** is cut from its supply on a bench joint with its own switch. **On a robot with shared branches there is no quick second way off** ([what then happens](#a-drive-that-ignores-its-reset)).
- **No single converter failure should lift the logic supply above 5.5 V.**
- **Two holes nobody had listed:** one broken 3.3 V lead could disable the reset, and a restarted drive may obey an old position order.

**What version 5 repairs:**

- **The sending ends of A and B are now defined** ([below](#who-drives-a-and-b)). One touching wire no longer reaches other joints.
- **The shared ARM wire gets a filter and its own input chip at each joint.**
- **A slow brake now carries its price: the hand drops 128 to 184 mm,** not 16.
- **The computer watches a waking drive** for motion, not only for two seconds of silence.
- **Report wires, both grounds, the coil's current limit and too little holding current** each have a rule.

## Purpose

1. When a drive falls silent, or the stop button or computer withdraws permission, it closes that joint's brake, switches the drive off and remembers the stop until a person presses a button.
2. In a planned stop it closes only the brake. The healthy drive holds the load until the computer has seen the brake carry it.
3. It does not judge motion.

It is not a certified stop. It protects nobody within reach of the joint.

## Words

- **Health wire:** the drive flips it at every healthy control step. It reports the drive's *mode*, not its torque ([patch reading](../patches/wires.md), finding 7). Quiet means trouble.
- **PERMIT A, PERMIT B:** two separate wires that both must be high. The stop button has one contact in each. A is shared by the robot, B belongs to one joint.
- **OPEN:** wire from the computer. High asks for an open brake.
- **ARM:** the button a person presses to allow a new start.
- **Reset lead:** pulls the drive's reset pin low. That switches its motor off, whatever its program does.
- **Stop wire:** the drive runs only while it is low.
- **Latch:** a chip that remembers one yes or no.
- **Schmitt input:** has two separate switching levels, so it accepts slow or noisy signals.
- **Opening push:** the short 24 V that opens the brake. Afterwards 8 V holds it.
- **Clamp:** limits a voltage. At the coil, a higher limit makes the current die faster.
- **Zener diode:** a small clamp for a signal or a supply pin.
- **Freewheel diode:** carries the coil current when only the plus switch is off.
- **Deaf stage:** drive transistors that keep working although the program says "off".

## The circuit

```text
health -- filter, U6 --+-- timer W1 (clear = A) --+-- gate P --- plus switch  --+
                       +-- timer W2 (clear = B) --|- + gate M --- minus switch --+-- coil, clamp
                                                  |  |
        W1 or W2 falls quiet --(edge)--> LATCH <--+--+   gate P = W1 and latch and OPEN
        B low for 18-170 ms, or 3.3 V low --> clear      gate M = W2 and latch and OPEN
        ARM, one 100 us pulse, filter, chip-> set

reset lead --100 ohm--+-- Q1: on unless (latch AND A).  Gate pulled up from the DRIVE's 3.3 V
                      +-- Q3: on unless B.              Gate pulled up from the BOARD's 3.3 V
stop wire low (run)   only while latch
supply order          only while latch; the switch itself waits 3.2 to 22 ms

stop button: contact 1 in A, contact 2 in B, contact 3 drops the main contactor
```

### Who drives A and B

Version 4 never said. One button contact cannot sit in 24 separate B wires, so the source needs a circuit of its own, beside the robot computer:

```text
supply 1 (3.3 V) -- contact 1 -- computer's switch in A --+-- diode, 1 kohm -- A of joint 1
                                                          +-- diode, 1 kohm -- A of joint 2 ...

supply 2 (3.3 V) -- contact 2 --+-- 10 kohm -- AND chip, joint 1 -- diode, 1 kohm -- B of joint 1
                                |              computer's order for joint 1 --^
                                +-- 10 kohm -- AND chip, joint 2 ...
```

- **A chip input does not pass current backwards.** So one B wire that touches 3.3 V cannot hold up the shared line of contact 2.
- **The diode blocks 24 or 42 V** from running back into the source. It needs a reverse rating well above 42 V. A 30 V part such as BAT54H is not enough (Nexperia BAT54H sheet, p. 1).
- **Two supplies,** so that one failed supply cannot hold up both A and B.
- **Every line has 10 kΩ to ground,** so a lost supply or a broken wire reads "stop".
- *Level by hand:* (3.135 − 0.45) × 10 / 11 = 2.44 V. The receiving chip needs at most 2.17 V at 3.465 V. The 0.45 V for the diode at 0.3 mA is **assumed**. With 0.76 V, a 100 V part's limit at 1 A (onsemi MBR1H100SF p. 2), only 2.16 V arrives, which is too little. Then feed the diodes from 5 V.
- *Load by hand:* A feeds 24 joints: 24 × 3.3 V / 11 kΩ = 7.2 mA.
- *Cost beside the computer, 24 joints:* 24 AND chips and 48 diodes. They are **not** in this board's part count.
- *Hidden:* a shorted diode. It is harmless until that wire touches a high voltage.
- *Type:* our design, logic reading. *Confidence:* high that a chip input separates the joints, medium for the levels.

### Why two reset transistors, not one more in series

The final verdict asked for one more transistor. This page uses two, Q3 and the one that releases it.

- **A broken Q1 is covered.** B still resets the drive.
- **The two gates get their pull-up from different places.** Q1 works when this board is dead. Q3 works when the lead that brings the drive's 3.3 V is broken. In version 3 that one broken lead could leave the reset without force. Its fault table did not list it.
- **Levels.** Both are BSS138. Worst threshold: 1.5 V at 1 mA, cold side not checked; lowest 0.8 V at 25 °C, 2 mV less per degree, so 0.68 V at 85 °C (onsemi [BSS138](https://www.onsemi.com/download/data-sheet/pdf/bss138-d.pdf) p. 2).
  - *On:* the reset pin gives at most 3.465 / 25 kΩ = 0.14 mA. Through 100 Ω that is 14 mV plus the transistor. The limit is 0.99 V.
  - *Released:* two transistors in series carry about 3.3 / 330 kΩ = 10 µA, so Q1's gate sits at millivolts.
- *Still shared by both:* the 100 Ω resistor, the reset lead and its ground.

### How each direct path is proven at every start

B clears the latch in two ways: at once through W2 if pulses are running, and slowly through the manual input of the rail watcher.

- **Slowly on purpose:** 10 kΩ and 10 µF in front of that input. By hand it acts after 18 to 170 ms. Sum: the input goes from 3.3 V towards 0.41 V and switches somewhere between 0.7 and 0.3 of the supply (TI [TPS3808](https://www.ti.com/lit/ds/symlink/tps3808.pdf) SBVS050N p. 6; built-in pull-up 70 kΩ at least). The capacitor was taken as 4.8 to 12 µF.
- **The test:** before the first pulses, drop B for 10 ms. The latch still says "armed", so only Q3 can pull the reset pin low.
- **Then hold B low for 0.3 s.** The latch must clear. Without pulses only the rail watcher can do that, so its output is proven too.
- **Price:** after B returns, ARM works only after up to about 0.55 s (0.12 s plus the watcher's 180 to 420 ms, p. 7).
- *Not checked:* the sheet gives no limit for a slow edge at that input.

### Stuck at "run", followed three times

"Press" is the stop button. "Computer" means it drops B. "Silent" is a drive whose pulses stop. The drive obeys its reset.

| Stuck at "run" | Press: motor off, brake closed? | Computer | Silent |
|---|---|---|---|
| Input chip or wire A | Yes, yes: B acts alone | Yes, yes | Yes, yes |
| **Input chip or wire B** | Yes, yes: A acts alone | **Neither through B.** The computer sees the reset pin still high and opens the shared switch in A: yes, yes, but **the whole robot stops** | Yes, yes |
| **Latch, or the shared ARM line stuck low** | Yes, yes. **Not remembered: letting the button out wakes the drive without ARM.** No supply order | **Yes, yes. This was the hole in version 3** | Brake yes. **Motor only when the computer drops B** |
| Gate that spots a quiet timer | Yes, yes. Latch clears late | Yes, yes | As the latch |
| W1 or W2 | Yes, yes | Yes, yes | Yes, yes |
| Plus switch, or gate P | Yes, yes | Yes, yes | Yes, yes |
| Minus switch or gate M. The same: clamp shorted, minus wire to ground | Motor yes. Brake **slowly: 90 to 108 ms** ([price](#what-a-slow-brake-costs)) | Same | Same |
| Q1, its release parts, or the drive's 3.3 V lead | Yes, by Q3 | Yes, by Q3 | Stop wire if the program lives. Else when the computer drops B |
| Q3 or its release part | Yes, by Q1 | Yes, by Q1. Before the first pulses up to 170 ms late | Yes, yes |
| **Reset lead or its 100 Ω** | Stop wire if the program lives, else the supply cut. Brake yes | Same | **Frozen drive: supply cut only.** The pin voltage shows the break at once, before the need |

*Type:* logic reading. *Confidence:* medium. Three earlier versions also looked right to their author.

**What the computer's delay costs** with a stuck latch and a silent drive that pushes down at 60 A. The brake closes by itself at 0.5 ms and grips at 32.9 ms:

| Computer drops B after | Hand moves |
|---:|---:|
| At once, for scale | 20 mm |
| 5 ms | 40 mm |
| 12 ms | 76 mm |
| Never | Does not stop: 92 N·m against a 60 N·m brake |

*By hand for 5 ms:* 299 × 0.005 = 1.5 rad/s and 0.004 rad. Gravity for 27.9 ms more: 3.06 rad/s and 0.067 rad. Stopping: 3.06² / 277 = 0.034 rad. 0.101 × 0.4 m = 40 mm.

### What a slow brake costs

The motor is off at once, but the current in the coil dies slowly. Load 17.3 N·m, hand 0.4 m out, from rest, gear friction left out:

| Brake grips after | Hand drops |
|---:|---:|
| 32.4 ms, healthy | 16 mm |
| 90 ms | **128 mm** |
| 108 ms | **184 mm** |
| About 199 ms, stop at the end of the opening push | **about 630 mm** |

- *By hand for 108 ms:* 56.2 × 0.108 = 6.07 rad/s and 0.328 rad. Stopping: 6.07² / 277 = 0.133 rad. 0.461 × 0.4 m = 184 mm.
- *Last row:* the current starts at 2.51 A instead of 0.84 A, which adds 83 ms × ln(2.51 / 0.84) = 91 ms.
- **When it shows:** at the next *normal* closing, when the minus wire does not jump. A switch that shorts while the brake is open stays unseen until the stop that needs it.
- **What to do:** never open that brake again before repair. If the arm is raised and the drive is healthy, a planned stop is far better than a reset.
- *Confidence:* high for the direction, low for the last row.

### Three details that matter

- **The latch clears on the edge when a timer falls quiet, not on the quiet level.** So it can be armed while the drive is still starting.
- **The ARM pulse is made once per button, about 100 µs long.** The latch goes to "armed" while its set input is low, even against "clear" (TI [SN74LVC1G74](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) SCES794G p. 10), so this pulse must be short. But it must outlast the new filter at each joint, which needs up to 33 µs. **Price:** pulses that stop inside those 100 µs are missed by the latch. The brake still closes. The motor waits for the computer to drop B.
- **A timer starts by itself if its clear input rises while health is high** (TI [SN74LVC1G123](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf) SCES586E p. 13). That gives one pulse of 0.5 ms. It opens nothing while OPEN is low. The logic check must include it.

## A drive that ignores its reset

A failed gate driver chip or a shorted transistor does not listen to the reset pin. Only taking the supply away helps.

| | Bench joint, one drive on its branch | Robot with shared branches |
|---|---|---|
| Second way off | **Yes: a supply switch at that drive,** ordered by this board | **None that is quick** |
| Why | One switch per joint was accepted for the bench only ([count](../followup/smallest-stop-COUNT.md), 9) | A cut on a shared branch drops the neighbours. The [switch count](../switch/SECOND.md) wants it late, and no switch per joint |
| What happens, drive pushing down at 60 A | 35 mm if the cut comes at 3.8 ms, 81 mm at 12.9 ms, 134 mm at 22 ms, plus up to about 4 ms from the drive's own capacitors | 92 N·m against 60 N·m: **the arm drives through its closed brake to its end stop.** It ends only when the branch or the main contactor opens |
| Who ends it | This board | The computer, which must see "reset pin low and still moving or drawing current". Or a person: third button contact, about 0.31 s, whole robot |

- *By hand for 12.9 ms:* 3.86 rad/s and 0.025 rad. Until grip at 32.9 ms: 4.98 rad/s and 0.113 rad. Stopping 0.090 rad. 0.203 × 0.4 m = 81 mm.
- *Capacitors:* ½ × 1.2 mF × (37.8² − 8²) = 0.82 J, against 230 to 450 W taken by the push: 2 to 4 ms. The x1 board alone has about 169 µF, so less.
- *Limit:* a cut does not end the drag of a shorted transistor, and it may not end torque on a joint that is already falling fast.
- *Confidence:* high for the direction, low for the millimetres.

### The supply switch, named but not proven

| Item | Proposal | Source |
|---|---|---|
| Chip | TI [TPS48111-Q1](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf) with CSD19532Q5B, as on the planned branch board | SLUSEE5E; [STOPBOARD](../../topics/STOPBOARD.md) |
| Waits by itself | Order through a diode into 1 µF (film) with 13.7 kΩ to ground, at the chip's input. The charge sits at the switch, so it also works when this board dies or the wire breaks | Our design |
| Delay by hand | **3.2 ms at least, about 12 ms typical, 21 ms at most** | Input low: 0.8 V minimum, 1.2 V typical. High: 2 V at most (p. 9). No maximum is printed for "low", so 2 V was used |
| Soft start | Slowed gate by R1, C1. The turn-off pin goes straight to the gate, so turn-off stays fast | pp. 19, 20 |
| Stay off after a trip | About 100 kΩ across the timer capacitor | [Switch count](../switch/SECOND.md), 4 |

- *Delay sums:* RC = 13.7 ms. Earliest 13.7 × 0.89 × ln(2.6 / 2.0) = 3.2 ms. Latest 13.7 × 1.11 × ln(3.27 / 0.8) = 21 ms. The diode was assumed to drop 0.2 to 0.5 V. *Confidence:* medium.
- **Not proven:** the chip allows 60 V/µs at its pins (p. 7), and our simulation of a hard short gave 196 or more ([switch report](../switch/REPORT.md), 5). That concerns shorts, not this ordinary cut.
- **Hidden:** a delay capacitor that has come loose. Reset and cut then come together, and a heavy joint may see 57.2 V against 54 V ([RESETSTOP](../../topics/RESETSTOP.md), rule 2, our simulation).

## Requirements

Old numbers are kept, so other pages still point to the right line. "Design decision" means no source: our choice. All bench checks run without an arm and with nobody at a powered joint, and each needs its own approval.

### Noticing and remembering

| No. | Requirement | Value | The failure that needs it | Source | Check |
|---|---|---|---|---|---|
| R1 | Count the drive as silent when no rising edge has come for | 0.5 ms (0.44 to 0.55). 47 kΩ 1 %, 10 nF 5 %, stable with temperature | Frozen drive. Healthy gaps reach 2 × 0.103 = 0.206 ms, so the margin is 2.1 | SN74LVC1G123 pp. 7, 13; [FAULTWIRE](../../topics/FAULTWIRE.md) | Gaps of 0.21 ms never trip, 0.6 ms always |
| R2 | Two timers, one for each brake switch. Either one falling quiet clears the latch | 2 | Stuck timer | Verdict | Hold each output high in turn |
| R4 | Filter and Schmitt input on the health wire | 1 kΩ to ground, 10 kΩ, 2.2 nF, Zener | Broken wire beside motor cables. Simulated noise 0.44 V against 1.48 V. The coupling is a guess | TI [SN74LVC1G17](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf) SCES351Y p. 6; STOPBOARD | **Once per cable:** wire open at the drive, unloaded motor switching, no pulse counted |
| R6 | A low logic rail clears the latch. A high rail cannot pass 5.5 V | See [logic supply](#the-logic-supply-r6) | Latch waking up "armed". Runaway converter | TPS3808 pp. 3, 6, 7 | Dips to 1, 2 and 2.7 V, a ramp of 1 s |
| R7 | A and B work through separate input chips and share nothing. A clears W1 and holds Q1 on. B clears W2, holds Q3 on, and clears the latch if it lasts | With pulses running, dips of 0.1 ms or more are remembered. Dips under 5 µs do nothing | Stop button or computer stop with any one part stuck | Second review M1, M2; FINAL, 1 | Start test, steps 2 to 5 |
| R8 | One press gives one start. Holding, letting go or bouncing gives none. A press on a running joint changes nothing. A press while B is held low gives no start | Set pulse 100 µs, one per press | Stuck button; one button for many joints | SN74LVC1G74 p. 10 | Press in every state, 5 ms of bounce |
| R9 | Power-up state is "stopped" | Always | Supply returns alone | RESETSTOP, rule 1 | 100 power cycles, half with the button held |

**Short dips before the first pulses are not remembered.** The brake is closed then and the drive only starts again. A real press lasts longer than 170 ms, because a stop button stays in. It clears the latch. **Exception:** if B is stuck high, a press before the first pulses is not remembered. The drive is off while the button is in and wakes when it comes out, with the brake closed.

### The logic supply (R6)

**High side: two converters in a row instead of a watcher.**

```text
24 V brake rail -- LMR38020, 5 V -- TLV760, 3.3 V -- logic chips
```

| What fails | Logic rail | Why |
|---|---|---|
| TLV760 passes its input through | 5 V | The logic chips work up to 5.5 V (SN74LVC1G74 p. 6, SN74LVC1G11 p. 4). "Stop" still reads as "stop": the Schmitt inputs fall at 1.51 V or more at 4.5 V |
| 5 V converter passes 24 V through | 3.3 V | TI [TLV760](https://www.ti.com/lit/ds/symlink/tlv760.pdf) SNVSAV1A works to 30 V, limit 35 V (p. 4) |
| 24 V converter passes the battery through, 37.8 V | 3.3 V | TI [LMR38020](https://www.ti.com/lit/ds/symlink/lmr38020.pdf) SNVSC40E works to 80 V (p. 4) |
| **Any two of these** | **Unknown** | Not covered |

- At 5 V the health pulses may no longer count: the c1's arrive at 2.18 V and the input may need up to 3.33 V. The joint then stops, or it runs on normally. Both are safe.
- **The third row saves the logic, not the brake side.** The two plus-side switches are made for 5 to 40 V, and for 48 V only during 400 ms (TI TPS1H100-Q1 SLVSCM2D, absolute and operating tables). The branch can reach 42.3 V while drives brake (our simulation). The brake should still close, with those switches outside their rating.
- **The 8 V converter must take the battery voltage too.** Candidate: a second LMR38020 (80 V, adjustable, 2 A). Not calculated further.
- **Heat of the TLV760 with 24 V at its input:** 275 K/W (its sheet, thermal table). At 50 °C around it, 75 K allows 0.27 W. Its own ground current takes up to 5 mA × 26.4 V = 0.13 W. That leaves about **6 mA** for all the logic. Nobody has added the logic up. If it overheats and switches off, the joint stops.
- The 5 V and 3.3 V rails must be reported, or a failed converter stays hidden (R21). Report outputs need series resistors, so 5 V cannot hurt the computer.
- *Type:* maker's specification and reading. *Confidence:* high for the ratings. Low for how a real converter fails: a part that breaks in another way than "passes through" is not covered.

**Low side: a lower watcher than version 3.** The TLV760 may give only 3.3 × 0.95 = 3.135 V (p. 5). The G33 watcher of version 3 may ask for 3.07 × 1.015 × 1.025 = 3.19 V before it lets go. **That board might never have started.**

- Use TPS3808**G30**: trips at 2.79 V ± 1.5 % (2.75 to 2.83 V), lets go at 2.90 V at most.
- The latch keeps its memory down to 1.5 V (SN74LVC1G74 p. 6), so the watcher acts well before that.
- *Weak point:* the sheets print input limits for 3.0 to 3.6 V, none for 2.75 to 3.0 V.

### Wires that touch something else (R22)

| Wire | Input network on the board | Broken | Touches 3.3 V | Touches 24 or 42 V |
|---|---|---|---|---|
| A, B, OPEN | 10 kΩ to ground at the plug, then 10 kΩ in series, 2.2 nF and a BZX84C5V1 Zener at the chip | Low: stop | Reads "run" | Reads "run", chip survives |
| Health | 1 kΩ to ground, 10 kΩ, 2.2 nF, same Zener | Quiet: stop | No edges: stop | No edges: stop. The 1 kΩ burns |
| **ARM,** new, at each joint | 10 kΩ in series, then 100 kΩ up to 3.3 V, 2.2 nF, same Zener, and a Schmitt chip in front of the latch | No start | No start | No start, latch survives. The shared sender may die. If it dies low: every joint "latch stuck" |
| **Reports,** new | 100 kΩ in series at the board | Computer reads nonsense | Same | 0.39 mA into the logic chip, harmless |

- **By hand:** (42.3 − 4.8) / 10 kΩ = 3.8 mA. The Zener holds 4.2 to 5.4 V between 1 and 5 mA (onsemi [BZX84C](https://www.onsemi.com/download/data-sheet/pdf/bzx84c2v4lt1-d.pdf) p. 3). The chip's inputs work to 5.5 V. The series resistor takes 0.14 W, the pull-down 0.18 W: use 0.25 W parts.
- **Speed:** 22 µs × ln(3.3 / 0.89) = 29 µs to a stop.
- **Why ARM needed this:** without it the latch arms on a pulse of 2.7 ns, and its input allows only 6.5 V (SN74LVC1G74, sections 6.6 and 6.1). One touching wire could have destroyed the latch of every joint on that button.
- **ARM by hand:** the slowest arming takes 20 µs × ln(3.0 / 0.59) = 33 µs. The shortest hard noise pulse that arms is 20 µs × ln(3.0 / 0.9) = 24 µs. Inputs: 9.1 kΩ and 2.2 nF, switching between 0.89 and 1.2 V (SN74LVC1G17 table 5-1, 3 V row).
- **Reports by hand:** (42.3 − 3.3) / 100 kΩ = 0.39 mA. The regulator cannot take current back, so fit 3.3 kΩ from the logic rail to ground. It uses 1 mA of the 6 mA above.
- **A and B run in separate cables.** One wire stuck at "run" is covered by the other. Both together leave only the third button contact.
- *Not checked:* how much the Zener leaks at 3.3 V. The sheet gives 2 µA, but at 2 V.
- *Not covered:* battery voltage on the reset lead, stop wire or health wire destroys the **drive**, perhaps while it pushes. Then only the supply cut helps.

### Brake

| No. | Requirement | Value | The failure that needs it | Source | Check |
|---|---|---|---|---|---|
| R3 | Two switches in line, one on each side of the coil, each with its own timer and gate | At least 4 A. 100 V on the minus side | One shorted switch. Coil: 2.5 A at 20 °C, 26.4 / 8.05 = 3.3 A at −20 °C | mayr [B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf) pp. 13, 15 | Start test, step 8 |
| R11a | Opening push at 24 V ± 10 % | 177 ms (155 to 203). 169 kΩ 1 %, 1 µF film, **5 %** | mayr allows 2 to 3 times the 70 ms opening time: 140 to 210 ms | B.8981.EN p. 18 | Oscilloscope, cold and hot |
| R11b | Holding voltage at the coil | 8 V ± 10 %, from a separate supply **per joint** through a diode | A continuous 24 V overheats the coil | B.8981.EN pp. 15, 20 | Meter at the coil |
| R11c | Fast switch-off through a clamp from the minus wire to ground | SMCJ58A: 64.4 to 71.2 V. 24 to 32 ms expected, 90 to 108 ms without | Slow grip. It must work without board power | Vishay [SMCJ](https://www.vishay.com/docs/88394/smcj.pdf) p. 2; STOPBOARD | Grip time on a fixture, 3 brakes, 30 closings each |
| R11d | Judge the design with a slower brake too | 45 ms as a stress case | 32 ms is expected, not a limit | [Brake time](../blind/brake-time-COMPARE.md) | Extra row in the comparison |
| R29 | **New.** The minus switch's gate driver gets its supply through 2.2 kΩ with a 15 V Zener | 15.6 V at most | A failed 8 V converter puts up to 26.4 V on a chip that allows 20 V | TI [UCC27517](https://www.ti.com/lit/ds/symlink/ucc27517.pdf) SLUSAY4D p. 5; BZX84C15, 13.8 to 15.6 V | Feed 26 V, unloaded |

**R11a without the 2 % capacitor.** Nobody found that part, so the limits were redone with 5 %.

- Shortest: 169 × 0.99 × 0.95 × 0.973 = 155 ms. Longest: 169 × 1.1 × 1.01 × 1.05 × 1.028 = 203 ms.
- WIMA [MKS 2](https://www.wima.de/wp-content/uploads/media/e_WIMA_MKS_2.pdf) film capacitors cover 0.01 to 4.7 µF and come in 5 % (p. 1). Whether 1 µF at 5 % is in stock: not checked.
- *Price:* a worn brake that needs 84 ms gets 1.8 times its opening time, not 2.
- *Weak point:* the timer's sheet gives its 1.0 to 1.1 spread only up to 0.1 µF (p. 7). Drift with temperature must fit into the last 7 ms. *Confidence:* medium.
- A better part may exist: Analog Devices LTC6993-2, a timer set by resistors only. Its sheet would not open today, so its figures are **unverified**.

**Plus switch and 24 V switch:** TI [TPS1H100-Q1](https://www.ti.com/lit/ds/symlink/tps1h100-q1.pdf) SLVSCM2D, one each. 0 to 4 A (p. 4), 5 to 40 V, input high from 2 V (p. 6), turn-on delay 20 to 50 µs (p. 9). *Not checked:* heat. *Known gap:* with 37.8 V on the 24 V rail a cold coil asks for 37.8 / 8.05 = 4.7 A.

**Set its current limit with the outside resistor.** Without one it limits only at 7 to 13 A, and a shorted coil then puts up to 13² × 0.122 Ω = 21 W into the minus switch. 1.233 V × 2000 / 4.5 A = **548 Ω** gives 3.9 to 5.1 A (SLVSCM2D, current limit rows, ± 14 %). A cold coil needs 3.3 A. A shorted coil may still pull the shared 24 V rail down and stop **every joint on it**. That is a safe failure, but a raised arm drops.

**Minus switch:** Diodes DMN10H120SE. 100 V, 3.6 A continuous at 25 °C on a large copper area, 2.9 A at 70 °C (p. 2). **This misses the 4 A of R3.** The push lasts 0.2 s and holding takes 0.84 A, so it may do. A larger part is the clean answer. None is chosen.

**R11b by hand.** 8.5 V ± 5 % gives 8.08 to 8.93 V. Diode and switches take about 0.6 V (assumed). The coil gets 7.5 to 8.3 V, inside 7.2 to 8.8.

**The bought mayr module still misses R11a and R11b on paper,** and its maker says it is not suitable as the only safety disconnection ([B.0181002.EN](https://hvhindustrial.com/pdfs/Mayr-ROBA-switch-24.pdf) pp. 2 to 4).

### Switching the drive off

| No. | Requirement | Value | The failure that needs it | Source | Check |
|---|---|---|---|---|---|
| R13 | On a trip, order brake and reset together | Orders within 0.1 ms | Deaf stage pushing down, see below | Hand sum | Comparison, case 1 |
| R14 | **Reset pin low while the latch is clear, or A is low, or B is low.** A and B act through different transistors | Under 0.99 V, through 100 Ω | Motor left on | RESETSTOP; FINAL, 1 | [Drive-off time](../procedures/drive-off-time.md), not yet approved |
| R15 | An unpowered board means "reset" | Q1 held on by the drive's own 3.3 V | Dead board | STOPBOARD, Q1, Q2 | Pull the board's supply |
| R16 | Board ground close to the drive's. **Two ground wires in the supply plug, each able to carry the coil current alone.** 10 Ω in the ground of the reset lead, as on the larger board | Less than 0.98 V apart | Reset not reached. With one ground wire and that broken, the coil current returns through the reset lead: 2.5 A × 0.43 Ω = 1.1 V, or about 12 V with the 10 Ω, enough to harm the drive's reset pin | STOPBOARD, reset lead; [fourth review](small-stop-board-REVIEW4.md), S2 | Measure under full current, with each ground wire open in turn |
| R17 | Reset transistors on the board, not at the drive | Lead up to 2 m | Noise switching off a healthy drive | RESETSTOP, rule 3 | Count false resets, unloaded motor |
| R18 | Open the stop wire on every trip | With the reset | Broken reset lead | FAULTWIRE | Unplug the reset lead, trip |
| R19 | Give an order that takes the supply away. ARM brings it back. **Bench joint with its own switch only** | Delay: R25 | Failed driver chip | RESETSTOP, rule 2 | Oscilloscope |
| R20 | Feed logic ahead of the cut, brakes behind the main contactor | – | Cut supply must not disturb the stop | [Count](../stopboards/SECOND.md) no. 7 | Drop the contactor |

### Demands on things outside this board

| No. | Requirement | Value | Why |
|---|---|---|---|
| R25 | **The supply switch waits by itself** after its order disappears, also when the wire breaks or this board loses power | 3.2 to 22 ms, from its own stored charge | Reset and cut together: 57.2 V on a heavy joint, limit 54 V. Over 200 V with a stuck drive. With 3 ms between them: 42.6 V |
| R26 | The supply switch charges the drive's capacitors slowly, reports its own state, and has a hand switch for service | – | Nobody else can see that it did not open |
| R27 | **The stop button has three contacts:** A, B, and one that drops the main contactor through its own slow relay | 150 ms, from [robot-stop-logic](robot-stop-logic.md), requirement 32 | The last path if this board fails in a way we missed. About 0.31 s to grip by hand |
| R28 | B and OPEN must fall when the computer stops. They never pass through a chip that keeps its last state | – | Collecting chips can hold a dead computer's last order |
| R30 | **New. The drive must start locked after every restart,** until it gets a stop order | Change to the `ext_wire` and watchdog patches, not written | See below |

**Why R30.** After a reset the drive has forgotten which turn it is on. Our patch locks it only after a restart by its own watchdog, not by the reset lead ([wires](../patches/wires.md), 1). If the computer is still sending positions, the drive obeys. At 60 A it makes 74.7 N·m, more than the 60 N·m of the closed brake. Until R30 exists, the computer must send no position order before the start test is over.

**What R30 covers.** The fourth review asked whether the lock also holds in the maker's raw voltage modes, which make torque without health pulses. By code reading it does: a locked drive turns *every* order except "stop" into a fault, before the motor voltages are set (`joint.patch`, `ISR_ExtNotAlive`). But one "stop" opens the lock. After that, one wrong order can still start a mode without pulses. So the [rule for Waking](#rules-for-the-computer) is needed as well. *Confidence:* high for the code, never run after a reset by the lead.

### Planned stop and reports

| No. | Requirement | Why |
|---|---|---|
| R12 | OPEN low closes the brake and does nothing else. The drive holds until the computer drops B | A blind 45 ms dropped the arm on 16 of 16 simulated machines with a dead brake. Looking first still dropped 5 of 20 ([HOLDARM](../../topics/HOLDARM.md)). That handover used a processor on the board. Run by the computer alone it was never simulated |
| R21 | Report per joint: latch, W1, W2, coil current, minus wire voltage, reset pin voltage. Shared: 24 V, 5 V and 3.3 V rails | Each one finds a named fault. **Latch, W1, W2 and the reset pin must reach the computer within about 2 ms,** because it now acts on them |

**Report resistors.** Each report leaves through 100 kΩ, and the wire carries at most 1 nF, so it arrives within about 0.1 ms. Without them, one report wire at 42 V could push into the nets that hold the stop.

**The minus wire voltage replaces two test wires.** At each closing it must jump to about 65 V for some 10 ms: 83 ms × ln(1 + 8 / 65) = 10 ms (estimate). No jump: the minus switch is stuck. Far above 71 V: the clamp is open. Not back to zero afterwards: the plus switch is stuck.

## Why reset at once

Hand sums, load 17.3 N·m, hand 0.4 m out, 0.308 kg·m². Gravity gives 56 rad/s². A 60 A push plus gravity gives 299 rad/s². The brake holds 60 N·m at the joint and grips at 32.4 ms. Gear friction is left out.

| Case | Reset at once | Reset after 45 ms |
|---|---:|---:|
| Frozen drive that was still holding, from rest | **16 mm** drop | about 0 |
| Deaf stage pushing down at 60 A, from rest | **20 mm** | **about 290 mm** |
| Healthy drive, stop button pressed, arm sinking at 2 rad/s | **59 mm** | about 4 mm if the drive brakes |

- For a silent drive, waiting saves 16 mm in the mild case and costs 270 mm in the bad one. So R13 stays.
- For a button press with a healthy drive it is the worse choice. With all joints on one button, every raised load drops at once.
- *Confidence:* high for the directions, low for 290 and 59 mm.

## States and times

| State | Latch | Brake | Drive | Supply order | Leaves when |
|---|---|---|---|---|---|
| **Stopped** | Clear | Closed | In reset | Off | ARM pressed with B high |
| **Waking** | Armed | Closed | Released if A **and B** are high | On | First pulses: Holding. The computer drops B after 2 s without |
| **Holding** | Armed | Closed | Released | On | OPEN high: Running. Trip: Stopped |
| **Running** | Armed | Open | Released | On | OPEN low: Holding. Trip: Stopped |

| Moment after the cause | Silent drive | Button or computer | Planned stop |
|---|---:|---:|---:|
| Coil and reset ordered | 0.44 to 0.6 ms | under 0.1 ms | Coil at once, no reset |
| Motor off, if the driver chip obeys | 0.7 ms at most | 0.2 ms at most | After about 290 ms |
| Brake grips, expected | 25 to 33 ms | 24 to 32 ms | 24 to 32 ms |
| Brake grips, first 0.6 s after opening | 33 to 65 ms | 33 to 64 ms | 33 to 64 ms |

**Service has no part on the board.** A person unplugs the brake and the reset lead and uses the hand switch of R26. The unplugged brake stays closed. Only then can drive settings be saved.

## Rules for the computer

These replace parts. **Without them the board is incomplete.** The first two are new and fast. That is the main reason this board lost its advantage.

| Rule | For | Time it has |
|---|---|---|
| **Outside Waking, W1 or W2 quiet: drop B in the same bus cycle** | Stuck latch, or a broken Q1 | **About 5 ms in all: 40 mm** |
| **B dropped and the reset pin not low after 1 ms: open the shared switch in A** | Stuck B input. Stops the whole robot | **A few ms** |
| **Reset pin reads 0 or full drive voltage at the wrong time: planned stop** | Broken reset lead | Before the next fault |
| **Reset pin low, but the joint still pushes: open the branch or main contactor** | Drive that ignores its reset | As fast as it can be sure |
| Drop B when a drive stops answering or does not follow its orders | Wrong push with good pulses | **Decides the comparison, case 4** |
| Open one brake at a time, and only with the 24 V rail above 22.9 V | Weak rail | Before the push |
| 150 ms into the push the coil current must have passed 1.25 A. Else drop OPEN and move nothing | Missing push | Before the first motion |
| From 0.6 s after opening it must be below 1.45 A. Else drop OPEN | Stuck push: brake from 60 to 120 °C in about 4 min | Seconds |
| Coil current under 0.40 A without an order: drop B at once. Under 0.54 A: only report it | Loose wire, or 8 V too low. The brake may drag ([count](../followup/brake-low-supply-COUNT.md)) | One bus cycle |
| **New. In Waking and Holding, any motion that was not ordered: drop B** | A drive that pushes past the closed brake without health pulses | **About 40 ms, see below** |
| **New. No answer from the drive 100 ms after the reset ends: drop B** | A drive that nobody can watch | 100 ms. A healthy one needs up to about 35 ms ([RESETSTOP](../../topics/RESETSTOP.md)) |
| Waking for 2 s without pulses: drop B | Drive that does not start | 2 s |
| **New. No jump of the minus wire at a closing: never open that brake again before repair** | Slow brake | Before the next opening |
| **New. After every press, hold B low until a person asks for a start** | Stuck latch, which forgets the stop | Before the button comes out |
| Whenever the button is pressed, drop OPEN too. Read the button on its own input | Wires that touch | One bus cycle |
| No motion for 0.6 s after opening. After every stop, set the joint position again from the output angle | Slow brake; lost turns | – |

**Why motion in Waking matters.** At 60 A the drive passes the closed brake with 74.7 + 17.3 − 60 = 32 N·m, or 104 rad/s². It turns the joint one radian in 0.14 s, long before the 2 s rule. If the computer notices 0.065 rad (35 ms) and B falls 5 ms later, the joint moves 0.083 + 4.2² / 277 = 0.146 rad: **about 58 mm** at the hand. The 0.065 rad is the limit of our proposed angle check, not a tested one.

**Why 1.25 A.** The holding voltage alone gives up to 8.8 / 8.05 = 1.09 A in a coil at −20 °C. The weakest good push gives by hand 1.62 × (1 − e^(−150/83)) = 1.35 A after 150 ms.

**The planned stop:** slow the arm to rest, drop OPEN, wait 180 ms, lower the torque to zero over 100 ms while watching the arm. If it stays, drop B. If it sinks, let the drive take the load back and call for help.

**The 24 V supply** must feed one push and all held brakes. Four joints: 2.51 + 3 × 6.7 / 24 = 3.35 A before losses.

**Still open from the second review (S2):** an almost empty battery may leave less than the 22.9 V asked for here, and so lock the brakes shut.

## Start test

The arm hangs or is supported, and nobody is near. A computer switch in line with the shared wire A is needed, one per robot. The computer sends no position orders before step 6.

| Step | Do | Pass |
|---|---|---|
| 1 | Power up | Latch clear, no coil current, 5 V and 3.3 V rails right |
| 2 | **Hold A low, B high, press ARM** | Latch armed, reset pin still low. Proves A and Q1 |
| 3 | Let A rise | Reset pin at 86 to 93 % of the drive's 3.3 V. A broken lead reads 0 |
| 4 | **Before any pulses, drop B for 10 ms** | Latch still armed, reset pin low. Proves B and Q3 |
| 5 | **Drop B for 0.3 s, raise it, wait 0.6 s, press ARM again** | Latch cleared, then armed. Proves the rail watcher's output |
| 6 | Set the position. Drive pushes slowly against the closed brake | Net 1.5 N·m on the brake (about 20 A) for 1 to 5 s, no slip |
| 7 | OPEN high | Current check passes. A small move is seen by both angle sensors |
| 8 | OPEN low, then high again | The minus wire jumps to about 65 V for some 10 ms, then reads zero |
| 9 | Order the drive to end its pulses | W1 and W2 fall, latch clear, reset pin low, supply switch reports open |
| 10 | Press ARM, set the position again | Ready |

- **Three presses per start,** one more than version 3. Step 5 could move to once a day.
- **Press the real stop button once a day.**
- Steps 4 and 5 restart the drive's program. Never do them while it saves settings.

## What fails

"Later stop" means the next time a stop is needed. From the logic, not simulated. Rows already in the table above are not repeated.

| What fails | Found | Later stop |
|---|---|---|
| Frozen drive, or deaf stage that the drive notices | 0.6 ms | This is the job: brake and reset |
| **Wrong push with healthy pulses** | **Not by this board** | Nothing until the computer drops B. A lying signal made 119 of 154 relay runs bad, and this board shares that |
| **Drive ignores its reset** | Only when it happens | Bench: supply cut. Shared branch: **not stopped** by this board |
| **Brake does not grip** | Step 6 | In a fault stop the load falls |
| Gear slips or coupling breaks | Computer, both angles | The motor-side brake cannot hold the arm |
| Health wire broken, or stuck at a level | At once | False stop, 16 mm drop from rest |
| **Broken health wire with noise like pulses** | **Hidden** | A frozen drive is missed |
| **Minus switch or clamp shorted, minus wire to ground** | Next normal closing | Motor off, **brake slow: 128 to 184 mm** |
| Coil shorted, or plus wire to ground | At once, rail report | Current limit. All joints on that 24 V rail may stop |
| Minus wire at 24 V | At once | The minus switch shorts the rail: all its joints stop |
| 8 V diode shorted | **Hidden** | The opening push reaches the output of the 8 V converter |
| 8 V too low | Computer, under 0.40 A | The brake may drag until then |
| Contact 2's shared line held high | Daily press | Button works through A. The computer's B still works |
| Drive makes torque without pulses while Waking | Computer, by motion | Brake closed but overpowered until B falls: about 58 mm |
| One of the two power grounds broken | **Hidden**, unless each is measured | None. Both broken: the reset may not reach the drive |
| Lead ground broken | **Hidden** | None while the power ground holds |
| One input of the quiet gate, gate P or gate M lost | **Hidden** | None by itself: the other timer or gate acts |
| W1 or W2 slower than it should be | **Hidden** | None by itself: the other is on time |
| Latch, gate or shared ARM line stuck | Step 9 | See the table above. ARM: **every joint of that button** |
| A or B stuck high | Steps 2, 4 | Full stop through the other |
| A and B both held high | Daily press | Contactor only, about 0.31 s |
| OPEN stuck high | Computer: current without an order | Planned stop does nothing. All others work |
| OPEN wire broken, or 8 V missing | Computer: current gone | Brake closes against a working drive until the computer drops B |
| Push stuck on, or 8 V converter failed high | Computer, after 0.6 s | Until then up to 81 ms to grip: 105 mm |
| Push missing | Computer, before motion | Brake drags if the computer does not look |
| Clamp open | Minus wire voltage, every closing | The minus switch may be destroyed |
| Freewheel diode open | **Hidden**, until the plus switch fails | The plus switch absorbs 0.4 J. It is rated for 70 mJ (TPS1H100-Q1 p. 4) |
| Rail watcher's *voltage check* dead. Its output is tested | **Hidden** | After a dip the latch may wake armed: drive released, brake closed until OPEN and pulses |
| One of three converters fails high | Rail reports, coil current, or at once | Logic works. If it is the 24 V one, the brake should close, with its switches outside their rating |
| Stop wire stuck low | **Hidden** | Reset still works |
| One of the 6 Zeners open, or a sending diode shorted | **Hidden** | Harmless until a wire touches a high voltage |
| Delay capacitor of the supply switch open | **Hidden** | Reset and cut together: 57.2 V |
| Clear input of W1 or W2 not connected | **Hidden** | About 0.6 ms later: the reset ends the pulses, and then both timers fall |
| 24 V rail sags | Computer | The 8 V supply keeps holding. No new opening |
| Board loses power | At once | Brake and reset at once, supply 3.2 to 22 ms later. 16 mm drop from rest |

## Is it still simpler than the watching board?

**No.** Counted as before: chips, transistors and diodes that do a job. Resistors, capacitors, plugs, converters and pure protection Zeners are left out for both boards.

| Group | Parts | Version 3 | Version 5 |
|---|---|---:|---:|
| Noticing | Health input, W1, W2 | 3 | 3 |
| Remembering | Gate for "a timer is quiet", latch, rail watcher, **input chip for ARM** | 3 | **4** |
| Orders | Input chips for A, B, OPEN; gates P and M | 5 | 5 |
| Push | Push timer, 24 V switch, 8 V diode | 3 | 3 |
| Brake | Plus switch, minus switch, its driver, freewheel diode, clamp | 5 | 5 |
| Drive off | Q1 and its two release transistors, **Q3 and its release transistor**, stop transistor, supply order | 5 | **7** |
| **Per joint** | | 24 | **27** |
| Per button | One-pulse timer, inverter | 2 | 2 |

One joint: 27 + 2 = 29. Four joints: 4 × 27 + 2 = 110. Add 6 Zeners per joint if protection is counted. The supply switch is outside both counts. So are the AND chip and two diodes per joint beside the computer.

| Question | Relay | This board | Watching board |
|---|---|---|---|
| Parts, one joint / four joints | about 4 / 16 | **29 / 110** | 22 / 61 |
| Wires per joint to the computer | about 2 | 8. At 24 joints: 192 | A bus |
| Hidden failures | Few parts, but one stuck timer keeps the brake open until the next start | **13 kinds** in the tables above: health noise, freewheel diode, watcher's voltage check, stop wire, Zeners, delay capacitor, clear inputs of the timers, lost gate input, 8 V diode, lead ground, one power ground, slow timer, sending diode | 6 in its own walk, none weakens the stop by itself |
| Button defeated by one part | Yes | No, on paper | Not shown |
| Computer stop defeated by one part | Yes | No, but a stuck B stops the whole robot | Not shown |
| Program that must be right | None on the board | None on the board. **Three fast rules and about a dozen slower ones in the computer** | About 120 h on the board, with 10 suspected bugs in the [desk review](../code-studies/boardfirmware.md) |
| Proof needed before a loaded joint | Little, and it fails the task | Logic check, bus delay under load, start test, health noise, both patches | Program proof, start test, health noise, both patches |
| Wrong motion noticed | No | No | Yes |
| Drive that ignores reset | Not stopped | Bench joint only | By its branch switch |

- **The hidden counts are not like for like.** The watching board's six come from a computer walk over its parts, ours from reading.
- **Its real advantages:** no program stands between the button and the reset, and it works while every program is dead, except with a stuck latch.
- **Hours:** the old figure of 276 for four joints was made for fewer parts and leaves out the computer's rules. It should not be used any more. There is no new one.
- *Confidence:* medium. High for the order of the part counts, low for exact numbers. Both are counts from lists, not drawings.

### What to keep

Take these into the watching board, whose processor then only *asks* and never *holds*:

1. **Two PERMIT wires, each with its own brake switch and its own reset transistor.** Neither passes the latch.
2. **Reset gates pulled up from two different supplies.**
3. **The slow clear,** which makes both direct paths testable at every start.
4. **5 V then 3.3 V converters in a row,** instead of a fuse and clamp that nobody has calculated.
5. **A delay with its own charge at the supply switch.** The watching board has the same gap: without power, its reset and cut come together (STOPBOARD, open point 18).

The second review guessed 20 to 24 parts and 4 wires for such a mix. Nobody has drawn or counted it.

### Which one, and when

| Stage | Advice | Why | How sure |
|---|---|---|---|
| Bare motor on the bench | **Neither board.** A supply with a low current limit and a hand switch that cuts it | No brake and no load to hold | High |
| First loaded joint, nobody in reach | **Both, as one board:** the watching board with the five ideas above in plain hardware | The guard alone misses a wrong push with healthy pulses. The program alone can hold a stop back | Medium, about 7 in 10 |
| Robot | **The same board at every joint,** plus branch switches and the main contactor | A drive that ignores its reset is stopped by neither | High for the need, low that it is enough |

- **This differs from the [judges' vote](../debates/relay-or-boards-FINAL.md)** for the small guard at the first loaded joint. They voted before its parts were counted.
- **Would change this:** in the [61-run comparison](../QUEUE.md) (job 3), at most 10 bad of 44 runs with lying pulses, using the computer's angle check. Then the guard alone is enough for the first joint.

## Every "must fix", and where it stands

| Item | Now |
|---|---|
| **Fourth review, M1:** nobody says what feeds A and B | **Closed on paper** ([source circuit](#who-drives-a-and-b)). Diode level assumed |
| **M2:** bare ARM wire | **Closed on paper,** one chip per joint. The shared sender is still single: if it sticks low, every joint has a "stuck latch" |
| **M3:** price of a slow brake | **Said, not cured.** 128 to 184 mm |
| **M4:** nothing watches a waking drive | **Closed only with the computer,** about 58 mm |
| **S1 to S9** | S1: 8 V converter proposed, switches still outside their rating. S2, S4, S5, S7, S9: closed on paper. S3: listed as hidden. S6: limit given, logic not added up. S8: open, c1 drive only, fails towards "stop" |
| M1 / FINAL 1: a stuck latch leaves the motor on after a computer stop | **Closed on paper.** B works Q3 directly |
| Same, silent drive | **Closed only with the computer,** about 5 ms. Without it: brake closed, motor on |
| M2: touching wires, protection values open | **Closed on paper** (R22). Zener leakage not checked |
| M3: reset and cut together when the board dies | **Closed on paper for a bench joint:** chip and delay named. The switch itself is not proven |
| M4: 2 % capacitor not found | **Closed.** 5 % film is enough: 155 to 203 ms |
| M5: logic rail too high | **Closed for one converter failing by passing its input through** |
| M6: untested guards | **Partly.** The watcher's output is now tested. Its voltage check stays hidden |
| FINAL, failure 2: driver chip ignores reset | **Bench joint only.** On shared branches openly not covered |
| FINAL, before simulation, 2: 2 s rule | **Closed.** Now one bus cycle |
| FINAL, before simulation, 3: wrong question | **Closed.** See below |

## Still unproven

1. **The logic.** No simulation. One reviewer walked version 4 and found the two reset paths sound. The source circuit and the ARM filter of version 5 are new and unreviewed.
2. **The computer's 5 ms.** Nobody has measured report, decision and order over a busy bus.
3. **Converters that fail in some other way** than passing their input through.
4. **Real brake times,** the clamp at 3.5 J (the maker's curve ends at 10 ms), and the levels 1.25 and 1.45 A.
5. **Noise on the health wire,** and stray edges while the drive starts.
6. **The supply switch** under a hard short.
7. **The drive patches.** Health and stop wires are not cleared for a loaded joint ([PATCHREVIEW](../../topics/PATCHREVIEW.md)). R30 is not written. Until both are done, a loaded joint is ruled out.
8. **A minus switch rated for 4 A.**

## The smallest set of cases that decides

*Proposals. No hardware step here is approved. Run the first only if this board is wanted as the fallback, or its core goes into the watching board.*

### First: does the logic hold?

- **Questions, asked separately** after a press, after a computer stop, and after silence: is the motor off? Is the brake closed? Is the stop remembered?
- **Why:** version 3 passed the old question, "brake open *and* motor on", with a stuck latch.
- **Method:** logic model with delays, for one joint and its source circuit, then two joints on one button. Start in each of the four states. Plant one fault, then ask for a stop in three ways. Run once with no computer and once with one that answers in 5 ms by the rules above.
- **Planted faults:** every signal stuck high, then low, on both the board and the source circuit. Every input of every gate broken on its own, read as high, then as low. Every wire broken, and shorted to its neighbour, to 3.3 V, to ground and to 42 V.
- **"Brake slow" is its own result,** not a kind of "closed".

**The named cases, without a computer.** *Press:* the stop button. *Computer:* it drops only B. *Silent:* the drive freezes and its pulses stop. **OK** means motor off, brake closed fast, stop remembered. The drive obeys its reset unless the row says otherwise. "Until B" means until the computer drops B.

| No. | Planted | Press | Computer | Silent |
|---:|---|---|---|---|
| 1 | Nothing | OK | OK | OK |
| 2 | A stuck high: chip, wire, contact 1 | OK | OK | OK |
| 3 | B stuck high: chip, wire, AND chip | OK. In Waking: not remembered | **Motor on, brake open.** Then the shared switch in A stops the whole robot | OK |
| 4 | Contact 2 or its shared line high, two joints | OK on both, through A. In Waking: not remembered | OK | OK |
| 5 | Latch stuck armed, or shared ARM line low | Off, closed, **not remembered** | Same | Closed. **Motor on until B** |
| 6 | Quiet gate stuck at "not quiet" | OK, latch clears 18 to 170 ms late | Same | Closed. **Motor on until B** |
| 7 | W1 stuck on, then W2, then the clear input of each lost | OK | OK. Brake up to about 0.6 ms later | OK |
| 8 | Plus switch or gate P stuck on | OK | OK | OK |
| 9 | Minus switch or gate M stuck on, clamp shorted, minus wire to ground | Off, **brake slow,** remembered | Same | Same |
| 10 | Q1 path dead, or the drive's 3.3 V lead broken | OK, by Q3 | OK, by Q3 | Closed. **Motor on until B** |
| 11 | Q3 path dead | OK, by Q1 | OK, by Q1. In Waking up to 170 ms late | OK |
| 12 | Reset lead broken or at 3.3 V | Program alive: OK, by the stop wire. In Waking up to 170 ms late, because that wire follows the latch | Same | Closed. **Motor on.** Bench: off by the supply cut |
| 13 | Drive ignores its reset and its stop wire | Closed, **motor on.** Bench: off after 3.2 to 22 ms. Robot: contact 3, about 0.31 s | Closed, **motor on.** Bench: supply cut | Same |
| 14 | Health wire broken and noisy | OK | OK | **Motor on, brake open until B** |
| 15 | Wrong push, pulses healthy | OK | OK | Not silent: **motor on, brake open until B** |
| 16 | A touches B | OK | **Motor on, brake open:** A holds B up. Opening the switch in A stops all joints | OK |
| 17 | B touches OPEN | OK, by A | **Motor on, brake open** until OPEN drops too | OK |
| 18 | OPEN stuck high | OK | OK. A planned stop does nothing | OK |
| 19 | OPEN broken, or 8 V missing | Off, closed already | Same | Brake closed, motor works on until B |
| 20 | Torque without pulses in Waking | Off, closed | Off, closed | Brake closed but overpowered. **Motor on until B** |
| 21 | Pulses stop inside the 100 µs ARM pulse, joint running | – | OK | Closed. **Motor on until B** |
| 22 | Board without power, then logic rail dipping to 1, 2 and 2.7 V | Stops at once: OK, remembered | Same | Same |
| 23 | Rail watcher's voltage check dead, with the same dips | Unknown latch. May wake with the brake closed, never opens it without OPEN and pulses | Same | Same |

**Start and dip cases:**

| Case | Expected |
|---|---|
| ARM held, bouncing, or held through a trip | One start, or none. Never a second |
| ARM pressed while B is low for 0.3 s | No start |
| ARM pressed with A low, B high | Latch arms, motor stays off until A rises. The start test uses this |
| Noise on ARM of 5 µs, then 24 to 33 µs, then 100 µs | No start. Either result. Start |
| A or B dips, pulses running: under 5 µs, 5 to 100 µs, over 100 µs | Nothing. Either result. Remembered stop |
| B dips in Waking: up to 10 ms, 18 to 170 ms, 300 ms | Off during the dip, not remembered. Either result. Remembered |
| Clear input of a timer rises while health is high | One pulse of 0.5 ms, brake stays closed while OPEN is low |

- **With the computer, only these stay bad:** 13 on a shared branch, 12 with a frozen drive on a shared branch, and the slow brake of 9. Cases 14 and 15 end when the computer notices. **How fast is not known,** so the logic check cannot pass them.
- *Against the fourth review:* it counts 14 as staying bad. By this page a frozen drive also stops answering the bus, and the computer then drops B. It counts 12 as covered. By this page nothing quick is left there on a shared branch.
- *New in cases 16 and 17:* the sending diodes let a line go but cannot pull it down. So the higher wire always wins.
- **Would change our minds:** any other case with the motor on, or a press that leaves the brake open.
- **What it cannot show:** real voltages, how chips really fail, brake torque, bus delay, or whether the drive's reset works.
- **Load:** light. **Priority:** 1 if any part of this circuit goes into a drawing, else 2.

### Then: six cases, three designs, 18 rows

Same machines for all designs. Count "motor off" and "brake closed" separately. Treat R25 as an assumption. Repair the scoring first, and plant "output stage ignores off" with the value 1 ([final verdict](../debates/relay-or-boards-FINAL.md)).

| Case | Relay, by hand | This board, by hand | Watching board, by hand |
|---|---|---|---|
| **1.** Deaf stage pushes at 60 A, pulses stop | **Never held:** 92 N·m against 60 | 20 mm | About 35 mm if it resets after 3 ms, 290 mm after 45 ms |
| **2.** Timer stuck on, then the drive freezes | **Brake stays open** | 16 mm | Full stop, by its own fault table |
| **3.** Stop button with a healthy drive, as built and with one timer stuck on | As built: brake only, motor on. Stuck timer: nothing | 59 mm at 2 rad/s, both times | Not known. Its fault list never tested the button |
| **4.** Wrong push at 60 A, **pulses go on**. The computer drops B after 12, 30 and 100 ms | Never held | 108 mm at 12 ms, about 350 mm at 30 ms | About 130 mm, if it notices at 12 ms and resets 3 ms later |
| **5.** Planned stop, brake does not grip | Load falls | Between 5 of 20 falls and all. Unknown over the bus | 5 of 20 fall |
| **6.** Healthy work, at least 60 machines, with a 3 ms dip of the 24 V rail | None expected | None expected | It stopped 1 of 28 or 0 of 28, by different counts |

- *By hand, case 4 at 12 ms:* 3.59 rad/s and 0.022 rad. After 32 ms more under gravity 5.38 rad/s and 0.165 rad. Stopping adds 0.105 rad. 0.27 × 0.4 m = 108 mm.
- **60 machines** without a false stop still allow about 3 / 60 = 5 %.
- **Would change the verdict at the top:** the watching board does worse than this board in cases 1 to 3, or stops healthy joints in case 6.
- **Load:** heavy. **Priority:** 3, only after the logic check.

### Questions on a bench or on paper

| Question | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| How fast can the computer act on a quiet timer? | Bus with full traffic, no motor. Time from the timer's fall to B low, 100,000 times | Under 5 ms | Any over 12 ms: 76 mm | hardware, 1 |
| Can the watching board take over the five ideas? | Count parts, wires, hidden failures of the mix | 20 to 24 parts, 4 wires | More than 28 parts | reading, 1 |
| Does the health filter hold, and does the pin stay quiet at start? | Unloaded motor switching, wire open at the drive. Then 100 drive starts | No pulse below 183 pF per metre | Any pulse counted | hardware, 2 |
| Real grip time, and does the clamp survive? | Coil and brake on a fixture. 30 closings, then 30 stops during opening | 24 to 32 ms. Clamp unknown | Over 32 ms, or a shifted clamp voltage | hardware, 1 |

## Sources

**Opened for version 4:** TI TPS3808, SN74LVC1G74, SN74LVC1G123, SN74LVC1G17, [SN74LVC1G11](https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf) (gates P and M, SCES487J p. 4), [SN74LVC1G00](https://www.ti.com/lit/ds/symlink/sn74lvc1g00.pdf) (quiet gate, SCES212AC p. 5), TPS48111-Q1, TLV760, LMR38020, TPS1H100-Q1, UCC27517; onsemi BSS138 and BZX84C; Diodes DMN10H120SE; Vishay SMCJ and ES1D (freewheel diode, 200 V, 1 A average, 30 A surge, p. 1); WIMA MKS 2. Drive patches `faultwire/0002`, `0003`, written for moteus `dfd74db`, and the watching board's `decide.h`.

**Taken from project pages or the reviews, not reopened:** mayr B.8981.EN and the module sheet, the 83 ms time constant, all stored runs, CSD19532Q5B, the watching board's 22 and 61 parts.

**Opened again for version 5:** SN74LVC1G74, SN74LVC1G17, TPS1H100-Q1, TLV760, LMR38020, Nexperia BAT54H, onsemi MBR1H100SF, and `joint.patch` (the lock). The reviewer's figures for the lead resistance and the 12 V were repeated, not measured.

**Would not open:** Analog Devices LTC6993.

**The word FINAL in the tables above** means the older verdict on version 3. That file now holds the verdict on version 5.

## Corrected against version 4

- The sending ends of A and B were not described.
- ARM pulse 10 µs, straight into the latch: now 100 µs through a filter.
- "One converter fails high: works" was too kind for the brake side.
- "Yes, slowly" had no price.
- Part count 28 and 106: now 29 and 110. Hidden kinds 7: now 13.

## Corrected against version 3

- G33 rail watcher: may never let go with a 5 % regulator. Now G30.
- The 4 A limit of R3 and the chosen minus switch did not agree. Now said openly.
- Supply delay "3.2 to 5.4 ms": not reachable with a simple delay at this chip. Now 3.2 to 22 ms.
- "8 V converter fails high" also overstresses a gate driver. R29 added.
- The health wire was described as "makes ordered torque". It reports the mode.
