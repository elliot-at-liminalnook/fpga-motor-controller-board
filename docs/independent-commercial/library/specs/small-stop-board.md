# Small stop board without a processor: specification

**Proposal, not an owner decision.** 2026-12-23, corrected the same day after [a review](small-stop-board-REVIEW.md). Reading and hand sums only. Nothing was drawn, simulated, built or measured. Joint numbers are our simulation or estimates.

**Do not draw it yet.** The [final verdict](../debates/relay-or-boards-FINAL.md) names this kind of board as first candidate, but asks for one repaired comparison first. This page says what that comparison should model, and what a drawing would have to meet.

**The repairs made it bigger.** By hand count the chips and transistors went from about 22–25 to 32–36 per joint. Whether it is still simpler than a board with a processor is now an open question (question 10).

## Purpose

1. When a drive falls silent, or permission is withdrawn, the board closes that joint's brake, switches the drive off, and remembers the stop until a person presses a button.
2. In a planned stop it closes only the brake, so the healthy drive holds the load until the robot computer has seen the brake carry it.
3. It does not judge motion: a drive that pushes wrongly and keeps sending healthy pulses must be found by the drive itself or by the robot computer.

It is not a certified stop. It protects nobody within reach of the joint.

## Words

- **Health wire:** the drive flips it at every healthy control step, and only while it makes ordered torque. Quiet means trouble.
- **PERMIT:** wire from the robot computer, in series with the robot's stop button circuit. Low means "stop at once".
- **OPEN:** wire from the robot computer. High asks for an open brake.
- **ARM:** the button a person presses to allow a new start.
- **Reset lead:** pulls the drive's reset pin low. That switches its motor off, whatever its program does.
- **Stop wire:** the drive runs only while it is low.
- **Latch:** a chip that remembers one yes or no.
- **Opening push:** the short 24 V that opens the brake. Afterwards 8 V holds it.
- **Clamp:** a part that limits the coil voltage at switch-off. A higher limit makes the current die faster.
- **Deaf stage:** drive transistors that keep working although the program says "off".
- **Bounce:** a button's contacts chatter for some milliseconds when pressed or let go.

## What changed against circuit S

[Circuit S](../followup/smallest-stop.md) is the starting point. Its [review](../followup/smallest-stop-REVIEW.md) found four holes.

| Hole in S | Answer here |
|---|---|
| A short dip of the enable wire is forgotten | PERMIT clears the latch directly (R7) |
| A held start button blocks the cut | ARM acts only as an edge, so clearing always wins (R8) |
| The 45 ms delay can end before the brake grips | No blind delay. The computer ends a planned stop after looking (R12) |
| The bought brake module must not be the only safety disconnection | Our own two switches in line (R3) |

S used one wire for two different wishes. Two wires, PERMIT and OPEN, make the 45 ms timer unnecessary. One reviewer has attacked this split. The idea stands, but both wires needed extra rules (R7, R23).

```text
health -- filter --+-- timer W1 --+-------------- brake switch plus --+
                   +-- timer W2 --|--+----------- brake switch minus -+-- coil, clamp
                                  |  |
W1 or W2 quiet --------> clears --> LATCH "armed" --+-- both brake switches
                          ^            ^            +-- reset lead, stop wire
                          |            |                  +-- 4 ms later: supply-off output
GO = PERMIT and rails good             ARM button (filtered edge)
  |
  +--> ALSO directly, beside the latch: both brake switches, reset lead, stop wire

OPEN -- 3 s lock-out -- push checks --> both brake switches
```

Both brake switches are on only if the latch, their own timer, GO and OPEN all agree. The drive runs only if the latch **and** GO agree.

## Requirements

Numbers are fixed names, not an order. "Check" says how we would find out. All bench checks run without an arm, and with nobody at a powered joint. "Design decision" means no source: it is our choice.

### Noticing

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---|---|---|---|---|---|
| R1 | Count the drive as silent when no rising edge has come for | 0.5 ms (0.44 to 0.55), at most 0.6 ms with the input filter. **Needs a 1 % resistor and a 5 % capacitor that is stable with temperature** | Healthy drives leave up to 0.103 ms between flips. The timer restarts on one direction only, so up to 0.206 ms. Margin 0.44 / 0.206 = 2.1. Spread: 0.47 × 0.99 × 0.95 = 0.44; 0.47 × 1.1 × 1.01 × 1.05 = 0.55 | [SN74LVC1G123](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf) p. 7 (the chip alone spreads 1.0 to 1.1), p. 13; [FAULTWIRE](../../topics/FAULTWIRE.md) | Pulse generator: 0.21 ms gaps never trip, 0.6 ms gaps always do |
| R2 | Two separate timers, one for each brake switch. Either one clears the latch | 2 | One stuck timer must not keep the brake open | Verdict; circuit logic | Hold each timer output high in turn |
| R4 | Input filter on the health wire, and a pull-down | 1 kΩ to ground, 10 kΩ, 2.2 nF, then a Schmitt input (one with two separate switching levels) | A broken wire beside motor cables must not look like pulses. Simulated noise 0.44 V against a 1.48 V limit | [STOPBOARD](../../topics/STOPBOARD.md), health wires. The cable coupling is a guess | **Once per cable:** health wire open at the drive, unloaded motor switching, no pulse counted. The start test cannot show this |
| R5a | No opening push on a weak rail, and end a push whose rail sags | Start only above 22.9 V ± 0.3 V. The rail must stay above 22.6 V to the end | The coil needs 21.6 V. By hand 0.8 V is lost in the switches and 0.2 V in the wires | mayr p. 20 (± 10 %); [low supply page](../followup/brake-low-supply.md), sum 9 | Bench rail at 22, 22.6 and 23.2 V |
| R5b | Trip when the 24 V brake rail sags in use | 21.3 V ± 0.3 V, for longer than 1 ms | Something is wrong with the supply. One maker's controller cuts at 21 V. Level and time: design decision | [Low supply review](../followup/brake-low-supply-REVIEW.md) | Lower a bench rail slowly |
| R6 | A logic rail that is too low or too high must end in "stopped" | Watcher for low, fuse and clamp for high. **Levels and times still open, so this cannot be checked yet** | A high 3.3 V rail could hold every output at "run" | STOPBOARD, "What each safeguard is worth": 2 stops lost without it | Current-limited bench test, spare board |

### Remembering and starting

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---|---|---|---|---|---|
| R7 | PERMIT low clears the latch, **and beside the latch** blocks both brake switches, pulls reset and opens the stop wire. A broken wire reads low. The rail watchers act the same way | Every dip of 0.1 ms or more is remembered. Dips under 5 µs do nothing (design decision) | S forgot dips under about 45 ms. Through the latch alone, one stuck latch would disconnect the stop button at this joint | Reviews of S and of this page. The latch needs under 3 ns: [SN74LVC1G74](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf), timing table | Dips of 0.001, 0.1, 1, 5, 40 and 50 ms. **Then force the latch output high and drop PERMIT: brake closed, reset low** |
| R8 | ARM sets the latch by its edge, only while PERMIT is high and OPEN is low | One press, one start. A press while armed changes nothing. Letting go never arms. A press counts only after the button was open for 50 ms (design decision). A held or stuck button starts nothing and blocks no stop | One button may serve many joints, so pressing it must not disturb those that run | SN74LVC1G74 p. 10, table 8-1: "clear" wins over the edge | See "The start button" below |
| R9 | Power-up state is "stopped". Nothing restarts by itself | Always. The power-up "clear" must outlast the button filter | A returning drive has forgotten which turn it is on. A button held at power-up gives an edge when its filter charges | [RESETSTOP](../../topics/RESETSTOP.md), rule 1; logic | Switch the board's power off and on 100 times, half of them with the button held |
| R10 | After ARM, wait for good pulses only for a limited time. Good means 8 rising edges, each in time after the last | 2 s (1.4 to 2.6). Both numbers: design decision | Supply return about 110 ms, then 32 to 59 ms to first switching: 0.17 s. The rest is for the computer's orders. A single change of the pin is not a pulse train. Eight edges take at most 8 × 0.206 = 1.65 ms | [Lock review](../followup/lock-after-reset-REVIEW.md); FAULTWIRE; STOPBOARD (110 ms) | No pulses, one edge, seven edges: trips by itself inside the window |

**The start button.** Two natural drawings are both wrong. If the conditions sit on the latch's data input, a press on a running joint trips it. If they gate the clock, a held button arms the joint when PERMIT returns. A form that avoids both on paper:

- Clock = the button alone, through a slow filter and a Schmitt input. The latch needs edges faster than 10 ns per volt at 3.3 V (SN74LVC1G74 p. 6).
- Data = "already armed" **or** (PERMIT high, rails good and OPEN low).
- Nobody has simulated this. It belongs in question 3.

### Brake

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---|---|---|---|---|---|
| R3 | Two switches in line, one on each side of the coil, each with its own timer | 2. Rated for at least **4 A**, and 100 V on the minus side | mayr says his module must not be the only safety disconnection. A coil at 20 °C takes 24 / 9.55 = 2.5 A. At 26.4 V: 3.0 A at 0 °C (8.8 Ω) and 3.3 A at −20 °C (8.05 Ω), the end of mayr's range | [B.0181002.EN](https://hvhindustrial.com/pdfs/Mayr-ROBA-switch-24.pdf) p. 2; [B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf) p. 15, section 5.1.2 | Start test step 6 |
| R11a | Opening push | 24 V ± 10 % at the coil for 190 ms (171 to 209), **timed by a counter** | mayr's limits are 140 to 210 ms, and missing either one or leaving the push out is "prohibited". A worn, slow brake needs up to 70 × 2 × 1.2 = 168 ms. This timer chip spreads about ± 11 %: 169 to 211 ms, just outside | B.8981.EN pp. 18, 19; low supply page, sum 9 | Oscilloscope, cold and hot coil |
| R11b | Holding voltage at the coil | 8 V (7.2 to 8.8) | mayr's ± 10 % applies to it | Low supply review, attack 1 | Meter at the coil, rail at 21.6 and 26.4 V |
| R11c | Fast switch-off through a passive clamp from the minus wire to ground | SMCJ58A: 64.4 to 71.2 V | 24 to 32 ms expected, against 90 to 200 ms with a plain diode. It must work without board power | [Brake time](../blind/brake-time-COMPARE.md); [Vishay SMCJ](https://www.vishay.com/docs/88394/smcj.pdf) | Grip time on a fixture, at least 3 brakes, 30 closings each |
| R11d | Design for a slow brake too | 45 ms as a stress case | 32 ms is expected, not a limit | Brake time comparison | Repaired comparison, extra row |
| R11e | Check that the push came, and that it ended | Coil current above 1.1 A at the end of the push, and below 1.45 A from 0.6 s after the start of the push. If not, close the brake, as OPEN low does, until OPEN has gone low | Push missing: 0.84 A still flows, and the brake may drag. Push stuck on: 2.5 A and 60.6 W instead of 6.7 W | mayr pp. 15, 19; low supply page; STOPBOARD (1.45 A) | Push blocked, then push held on, coil only |
| R23 | After the brake switches open, no new push for a while. Every reopening then gets a full push | At least 3 s (3 to 4), design decision | A loose OPEN wire would otherwise start push after push, each putting up to 3.5 J into the clamp. On small copper pads the clamp sheds 125 K / 75 K/W = 1.7 W, so 3.5 J needs 2.1 s from 25 °C, and 2.6 s from 50 °C | Vishay SMCJ, thermal table; STOPBOARD (3.5 J, our simulation) | Flicker OPEN at 5 Hz: one push per 3 s |

**What R11e does not prove.** Above 1.1 A shows that 24 V arrived, not that the brake plate moved.

**What a stuck push costs.** By an estimate in the [low supply page](../followup/brake-low-supply.md) 60 W takes the brake from 60 to 120 °C in about 4 min. It then grips after up to 81 ms (STOPBOARD, our simulation). From rest the hand drops 39.4 × 0.0816² × 0.4 m = **105 mm** at full torque. mayr takes off 30 % above 100 °C, and then it is about **127 mm**, not 16.

**The bought module misses R11a and R11b on paper.** Its shortest push is 150 ms ± 20 %, so 120 to 180 ms, and mayr's own minimum for this brake is 140. Its 8 V is ± 20 %, so 6.4 to 9.6 V, against 7.2 to 8.8 V. The next setting, 450 ms, is far too long. (B.0181002.EN pp. 3, 4; B.8981.EN p. 18. Maker's specification, confidence high for the numbers.) Ask mayr. Until then it is a bench part only.

### Switching the drive off

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---|---|---|---|---|---|
| R13 | On a trip, order brake and reset together, with no wait | Within 0.1 ms of each other | See "Why reset at once" below | Hand sum here | Repaired comparison, 0 against 45 ms |
| R14 | Reset pin below its "low" level for as long as the latch is clear (except in Service, R24) or PERMIT is low | Under 0.99 V, through 100 Ω | Motor off after about 15 µs, about 60 µs with every data sheet limit against us | RESETSTOP; STOPBOARD, wires | [Drive-off time](../procedures/drive-off-time.md), not yet approved for use; resistors first |
| R15 | An unpowered board means "reset" | The pull-down transistor is held on by the drive's own 3.3 V | A dead board must not leave the motor on | STOPBOARD, Q1 and Q2 | Pull the board's supply |
| R16 | Board ground close to the drive's | Less than 0.98 V apart, one common point | Beyond that the reset is no longer sure | STOPBOARD, reset lead | Measure under full current |
| R17 | Keep the reset transistor on the board, not at the drive | Lead up to 2 m | At the drive, noise can trip it unless it is filtered and switches on at 1 V or more. The BSS138 may switch on at 0.8 V | RESETSTOP, rule 3; onsemi BSS138, threshold row | Count false resets with a running, unloaded motor |
| R18 | Open the stop wire on every trip | Together with the reset | A second way off if the reset lead is broken and the program lives. x1 motor off in 0.14 ms at most | FAULTWIRE | Unplug the reset lead, trip |
| R19 | Output that takes the supply away, later than the reset order (from the latch **or** from PERMIT). ARM brings it back | 4 ms (3.2 to 5.4), never under 3 ms | A reset does not stop a failed driver chip. Cut together with the reset, a winding's energy could push a stuck joint's supply over 200 V in simulation | RESETSTOP, rule 2 and table; STOPBOARD, limits | Oscilloscope on both outputs |
| R20 | Feed logic and supply-off output ahead of the cut, through a fuse. Feed the brakes behind the main contactor | – | A dropped contactor then still closes the brakes | [Count](../stopboards/SECOND.md) no. 7 | Drop the contactor on the bench |
| R24 | A service plug that a person fits | Coil feed blocked, stop wire open, reset released, supply on, no time limit. PERMIT low still resets | In Stopped the drive is held in reset, so nobody can save settings, load firmware or read its faults | Reading of our own state table; RESETSTOP (reset during a save) | Fit the plug: OPEN and ARM do nothing |

R19 is only an output. What it switches is not part of this board: for the first bench joint a contactor or a bought switch. **That outside device must also charge the drive's capacitors slowly (precharge) each time the supply returns.** On a branch shared by several joints the cut must wait until the robot is steady ([switch count](../switch/SECOND.md), no. 2), so R19 as written fits one joint per branch only.

### Planned stop and reporting

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---|---|---|---|---|---|
| R12 | OPEN low closes the brake and does nothing else. The drive keeps holding until the computer drops PERMIT | No time limit on the board | A blind 45 ms dropped the arm on 16 of 16 simulated machines whose brake did not grip. **Looking first is better, not perfect: 5 of 20 still fell** | STOPBOARD rule 3; [HOLDARM](../../topics/HOLDARM.md) | Repaired comparison, brake that does not grip |
| R21 | Report to the computer | Latch, both timers, "push failed", coil current above 0.4 A, reset pin level, rail below 22.6 V | Without these the start test sees nothing | STOPBOARD; design decision | Start test itself |
| R22 | A resistor and a clamp on every wire that leaves the board | **Not a requirement yet:** values open. Choose the clamp first | A wire that touches battery voltage must not destroy several blocks | Count no. 9 | Open |

HOLDARM's handover ran in a simulated board with a processor plus the robot computer. Run by the computer alone, over the bus, it has never been simulated.

### Why reset at once

Hand sums, load 17.3 N·m, hand 0.4 m out. Inertia 0.308 kg·m². Gravity gives 56 rad/s². A 60 A push plus gravity gives 92 N·m, or 299 rad/s². The brake holds 60 N·m and grips at 32.4 ms.

| Case | Reset at once | Reset after 45 ms |
|---|---:|---:|
| Frozen drive that was still holding, from rest | **16 mm** drop | about 0 |
| Deaf stage pushing down at 60 A, reset still obeyed, from rest | **20 mm** | **about 290 mm** |
| **Healthy drive, stop button pressed, arm sinking at 2 rad/s** | **59 mm** | **about 4 mm** if the drive is ordered to brake |

- *16 mm:* free for 31.9 ms: 1.79 rad/s and 0.029 rad. Stopping at 139 rad/s² adds 0.012 rad. 0.040 × 0.4 m. With a 45 ms brake it is 32 mm.
- *290 mm:* at 32.5 ms: 9.7 rad/s and 0.158 rad. The push still beats the brake by 32 N·m, so 104 rad/s²: at 45 ms 11.0 rad/s and 0.288 rad. Stopping adds 0.437 rad. 0.725 × 0.4 m.
- *59 mm:* 2 + 56.2 × 0.0324 = 3.82 rad/s after 0.094 rad. Stopping adds 3.82² / 277 = 0.053 rad. 0.147 × 0.4 m.
- *4 mm:* 60 A gives 74.7 N·m at the joint. (74.7 − 17.3) / 0.308 = 186 rad/s². 2² / 372 = 0.011 rad. 0.011 × 0.4 m.
- **For a silent drive, waiting saves 16 mm in the mild case and costs 270 mm in the bad one.** So R13 stays.
- **For a stop button and a healthy drive, R13 is the worse choice.** The board cannot tell a healthy drive from a lying one. Any wait therefore belongs outside this board: the button tells the computer at once and lowers PERMIT a fixed, short time later, in hardware. Until question 11 is answered, that time is zero.
- With all joints on one button, every raised load drops at once.
- Left out: gear friction, gear play, and voltage from the turning motor. Confidence: high for the directions, low for 290 and 59 mm.
- The larger board waits 3 ms to ask the drive. This board cannot ask, so those 3 ms would buy nothing.

## States and times

| State | Latch | Brake | Reset pin, stop wire | Supply output | Leaves when |
|---|---|---|---|---|---|
| **Stopped** | Clear | Closed | Low, open | Off | ARM pressed, with PERMIT high and OPEN low |
| **Waking** | Armed | Closed | Released, low | On, outside device precharges | 8 good edges: Holding. 2 s without: Stopped |
| **Holding** (also: pause) | Armed | Closed | Released, low | On | OPEN high: Running. Any trip: Stopped |
| **Running** | Armed | Open | Released, low | On | OPEN low, or a failed push check: Holding. Any trip: Stopped |
| **Service** (plug fitted) | Clear | Closed, coil feed blocked | Released, **open** | On | Plug removed: Stopped |

**A trip** is any of: silent health wire (after the first good pulses), PERMIT low, rail out of range, Waking too long.

| Moment after the cause | Silent drive | PERMIT low | Planned stop |
|---|---:|---:|---:|
| Coil and reset ordered | 0.44 to 0.6 ms | under 0.1 ms | Coil at once, no reset |
| Motor off, if the driver chip obeys | 0.7 ms at most | 0.2 ms at most | After about 290 ms, by the computer |
| Supply-off output | 3.6 to 6.1 ms | 3.2 to 5.6 ms | 3.2 to 5.6 ms after PERMIT drops |
| Brake grips, expected | 25 to 33 ms | 24 to 32 ms | 24 to 32 ms |
| Brake grips, first 0.6 s after opening | 33 to 65 ms | 33 to 64 ms | 33 to 64 ms |

**Planned stop, step by step** (HOLDARM; the drive stays on 287 / 293 ms, middle / worst, in simulation):

1. The drive slows the arm to rest, if there is time.
2. The computer drops OPEN. The brake closes and the drive holds.
3. After 180 ms it lowers the drive's torque to zero over 100 ms and watches the arm.
4. The arm stays: it drops PERMIT. The arm sinks: the drive takes the load back, and the computer calls for help.

**Rules for the computer**

- **Open one brake at a time.** Two pushes together ask for 5 A. The rail then sags, R5b trips, and every joint on that rail drops its load.
- **Size the 24 V supply for one push plus all held brakes.** Four joints: 2.51 A + 3 × 6.7 W / 24 V = 3.35 A, before losses and in warm coils. The larger board's converter gives 3 A for sure, which is not enough.
- No motion for 0.6 s after the brake opens. A stop in that time is slower: up to about 66 mm from rest by hand, 39.4 × 0.0648² × 0.4 m.
- **Drop OPEN whenever PERMIT is low, whoever lowered it.** With a stuck latch the brake would otherwise open again when PERMIT returns.
- After every stop, set the joint position again from the output angle before any position order. **This includes planned stops.** For a pause, stay in Holding.
- **Save drive settings only in Service,** and confirm that the save has ended before the plug comes out. Saving can end the pulses for 0.2 s, and a reset during a save can damage the settings.
- In Service do not rely on the stop wire: after a change of an AUX setting it can go dead ([PATCHREVIEW](../../topics/PATCHREVIEW.md)). Unloaded or supported joint only, nobody near.
- Drop PERMIT when a drive stops answering, does not follow its orders, or when its brake closed without an order. The board cannot see any of these as a trip.

## Self-test at start

The board has no program, so the robot computer runs the test and reads R21. Two test inputs, A and B, each block one brake switch. The arm hangs or is supported, and nobody is near.

| Step | When | Do | Pass |
|---|---|---|---|
| 1 | Start | Power up | Latch clear, no coil current. A low reset pin proves nothing here: an unpowered drive reads low too |
| 2 | Daily | Press ARM while PERMIT is low | Nothing happens |
| 3 | Daily | Press ARM, keep the drive quiet | Waking, then Stopped by itself after 1.4 to 2.6 s |
| 4 | Start | Press ARM. **Read the released reset lead.** Drive holds with the brake closed. Push slowly against the brake | Lead at the level of a good one (86 to 93 % of the drive's 3.3 V on STOPBOARD's circuit; a broken one reads 0). Net 1.5 N·m on the brake (about 20 A) for 1 to 5 s, no slip. That is 22.5 N·m at the joint |
| 5 | Start | OPEN high | Push check passes, and a small move is seen by both angle sensors |
| 6 | Start | Test input A alone, then B alone, at least 4 s apart | Current ends each time: slowly with A, fast with B |
| 7 | Start | Order the drive to end its pulses | **Both** timers drop, latch clears, reset pin low, supply-off follows |
| 8 | Daily | Press ARM, pulses back, dip PERMIT for 0.1 ms | Stopped, and stays so |
| 9 | Start | Press ARM | Ready |

- **Two presses per start, five once a day.** Step 7 still finds a stuck latch at every start. What stays hidden for up to a day is a fault in the PERMIT path, the Waking window or the button conditions.
- Repeat the start steps after about 8 hours or a shift ([brake count](../brakes/SECOND.md)).
- One button can serve all joints at once, but only with R8 as now written.
- **After service, by hand:** force the latch output high and drop PERMIT (R7). Open the health wire at the drive while the unloaded motor switches (R4).
- A passed push proves holding strength. It does not prove a short stop.

## What fails, who notices, what happens

"Later fault" means a drive that goes silent afterwards. From the logic above. Not simulated.

| What fails | Who notices, when | What happens |
|---|---|---|
| Drive freezes | Both timers, 0.6 ms | Brake and reset |
| Deaf stage, drive notices | Same | Same |
| **Drive pushes wrongly, pulses go on** | **Not this board.** Computer or drive | Nothing, until PERMIT drops. In our runs a lying signal made 119 of 154 relay runs bad, and this board shares that |
| Failed driver chip or shorted transistor | Nobody directly | Reset does not help. Only the supply cut ends a driven push. A shorted transistor's drag remains |
| Brake does not grip | Self-test, or step 3 of a planned stop | **In a fault stop the load falls.** In a planned stop 5 of 20 still fell |
| Gear slips or coupling breaks | Computer, by comparing both angles | The motor-side brake cannot hold the arm |
| Health wire broken or stuck at a level | Timers, at once | False stop, load drops 16 mm from rest |
| **Broken health wire picks up noise that looks like pulses** | **Not found at start.** In step 7 the motor stops switching, and the noise stops with it | Later fault missed. Only the cable check in R4 covers it |
| Timer W1 or W2 stuck on | Self-test step 7 | The other timer still clears the latch. Full stop |
| Latch stuck "armed", drive goes silent | Self-test step 7 | Brake still closes through both timers. **No reset, no supply cut** |
| Latch stuck "armed", stop button pressed | Same | With R7: brake, reset and supply cut while PERMIT stays low. **Not remembered:** PERMIT back with OPEN high opens the brake again |
| One brake switch stuck on | Self-test step 6 | Plus side stuck: still fast. Minus side stuck: slow, 90 to 200 ms |
| **Opening push stuck on** | R11e, after 0.6 s | Brake closes. Without the check: a hot coil and up to 81 ms to grip |
| **Opening push missing or weak** | R5a, R11e, at the end of the push | Brake closes again. Without the check: the drive may turn against a half-closed brake |
| Clamp open | Nobody, unless the coil current is timed | Next switch-off may destroy the minus switch |
| Reset lead broken | Start test step 4, or the pin level when a reset is ordered | Stop wire still works if the program lives. Else brake and supply cut |
| Stop wire shorted low | Nobody. The self-test does not separate it from the reset yet. Test it by hand after every change of drive settings (FAULTWIRE) | Reset still works |
| PERMIT stuck high | Self-test step 8 | A silent drive still trips. The computer can end its orders, and the drive's 20 ms permission then ends the pulses. **The stop button does not reach this joint until then** |
| OPEN stuck high | Self-test step 3: the board cannot be armed (R8) | Until then, a planned stop does not close the brake. PERMIT still does |
| **OPEN wire broken** | Computer: coil current gone without an order | Brake closes on a moving joint while the healthy drive pushes on. At 60 A the motor gives about 4.9 N·m, the brake 4 at least. The computer must drop PERMIT |
| **OPEN wire loose** | Same | One push every 3 s at most (R23) |
| ARM stuck pressed | Next start | No start possible. Stops work |
| 24 V rail sags | R5a, R5b | No opening below 22.6 V. Stop at 21.3 V |
| Holding supply (8 V) fails | Coil current, if the computer looks | Brake closes while the drive pushes on. The computer must drop PERMIT |
| Board loses power | At once | Brake, reset and supply cut together. Load drops about 16 mm from rest |
| Common input filter stuck pulsing | Self-test step 7 | As a lying health wire |
| A trip blocks the shared CAN bus | Neighbours lose contact | On x1 a drive held in reset *might* block its bus for 1.2 to 4 ms (RESETSTOP, unproven). Other joints could stop too |

**What this shows:** one stuck timer or brake switch never costs the brake. Since the repair, one stuck latch no longer disconnects the stop button. The weak single points are the health signal, the PERMIT wire, the latch (for reset and cut after a silent drive, and for remembering) and the brake itself.

**Improvement to try in the model:** let timer W2 also act directly on the supply-off output, once good pulses have been seen. Then a stuck latch would still leave brake and supply cut after a silent drive.

## What it costs

**Parts per joint, counted from the requirements, not from a drawing.** Low confidence.

| Group | First version | After review |
|---|---:|---:|
| Timers and counters: W1, W2, opening push, waking window, supply-off delay; new: lock-out, 8-edge count, 0.6 s check | 5 | 8 |
| Latches: armed, pulses seen; new: push failed | 2 | 3 |
| Gates and Schmitt inputs | 5 to 8 | 8 to 12 |
| Rail watchers; new: 22.9 V level, two current levels | 2 | 5 |
| Brake: two switches, gate driver, clamp, freewheel diode | 5 | 5 |
| Reset and stop transistors | 3 | 3 |
| **Sum** | **22 to 25** | **32 to 36** |
| 24 V, 8 V and logic supplies with fuse and clamp, partly shared between joints | 3 | 3 |
| Wires to the computer: PERMIT, OPEN, 2 tests; reports | 9 | 11 |

- **Wires are a real problem.** 11 × 24 joints = 264 signals. No computer with that many inputs is named. Chips that collect them on a bus are not in the count.
- Money: only the timer has a price here, $0.72 to $1.35 each ([listing](../followup/smallest-stop.md)). The rest is **not checked**.
- **A processor would replace most timers, gates and wires.** "Without a processor" saves the program and its proof, not parts.

**Hours, four joints:** 445 − 29 (bus chips) − 20 (angle inputs) − 120 (program) = **276**, from [`hours.csv`](../../../../independent/commercial/studies/stopspec/hours.csv). Low confidence, **and too low now:**

- It was made before the repairs above.
- It leaves out an expected second board. For the larger board that adds 100 hours (445 to 545, STOPBOARD).
- It leaves out the computer's part of the self-test, its check of orders against motion, collecting the wires, clearing the drive patch for a loaded joint, and whatever switches the supply.

Both larger boards together: 607 on the same basis, which includes the branch board. A one-joint version has not been estimated.

**Failure modes added**

- Three more wires can drop the load when they break: health, PERMIT and the 24 V feed. A broken coil or OPEN wire closes the brake while the drive works on.
- Target: one false stop per robot in 500 h ([comparison](../blind/false-stops-COMPARE.md)). With 24 joints that is one per 24 × 500 = 12,000 joint-hours. We have no measured rate.
- The reset lead gives electrical noise a way to switch a healthy drive off.
- Every new check (R5a, R11e) can also close a healthy brake.
- Every stop costs the turn count, so a wrong position setting becomes possible at every start.

## Deliberately left out

| Left out | Why | What we lose |
|---|---|---|
| Processor, bus chips, output angle input | 169 hours by the same table, and a program to prove | Wrong motion is not seen here |
| Asking the drive before a reset | Needs the bus | A loose wire drops the load instead of pausing |
| Blind delay in a planned stop | Dropped 16 of 16 arms with a dead brake | The computer must do the handover |
| Delay after the stop button | The board cannot tell a healthy drive from a lying one | 59 instead of about 4 mm in the example above |
| Supply switch, precharge and overvoltage clamp | Supply board stays on paper ([verdict](../debates/relay-or-boards-FINAL.md)) | R19 needs an outside device |
| Keeping the turn count after a stop | A pulse that ends must always mean reset, or a deaf stage with an obedient program is missed | Position is set again each time |
| Second brake output | A heavy arm needs a second holder after the gear ([brake side](../debates/brake-side-VERDICT.md)), closing at the same moment | Add a second pair of switches before anybody could be under such an arm |
| Bought mayr module | R3, R11a, R11b | 40 hours |

## Open questions and the cheapest test

| Question | Why it matters | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| **1.** Does this board beat relay and watching board? | Decides whether to draw it | The verdict's repaired comparison. Add this board as written, a deaf stage planted at 1, honest and lying health signal, push stuck on, push missing | Lying signal: near 119 of 154 bad, unless the computer drops PERMIT. Push stuck on, unchecked: 105 to 127 mm | Above 35 of 154 with the computer's help: watching board first | heavy, 1 |
| **2.** Reset at once, or after 45 ms? | R13 rests on a hand sum | Same runs, delays of 0, 3 and 45 ms, brakes of 24 to 32 and 45 ms | 16 against 0 mm, 20 against 290 mm | Deaf-stage case under 40 mm with the delay | heavy, 1 |
| **3.** Any races in the logic? | One would drop a load or miss a stop | Logic simulation: all five states; PERMIT dips; ARM pressed in every state; button held through a trip, then let go with 5 ms of bounce; button held at power-up; latch output forced high, then PERMIT low; pulses lost in Waking | No path from Stopped to Running without a press. A press never trips a running joint | Any such path | light, 1 |
| **4.** Do the repairs hold? | R7, R8, R11e, R23 and R24 are new and unreviewed | A second reader tries to break them on paper | Survives | A single stuck wire or chip that leaves brake open and motor on after PERMIT falls | reading, 1 |
| **5.** Which plus-side switch? | TPS1H200A-Q1 is rated 2.5 A nominal ([sheet](https://www.ti.com/lit/ds/symlink/tps1h200a-q1.pdf) p. 4), the coil takes up to 3.3 A | Search for a part rated 4 A or more, 40 V | Common size | None found: a separate transistor with a driver | reading, 2 |
| **6.** How is 8 V made without a processor? | R11b. Chopping 24 V needs a corrected pulse share. A separate 8 V supply with a diode does not | Compare both on paper, with rail at 21.6 and 26.4 V | Separate supply stays inside 7.2 to 8.8 V | Diode loss moves it out of range | light, 2 |
| **7.** Does the clamp survive a stop during opening? | 3.5 J there, against 0.4 J when holding. The maker's curve ends at 10 ms | Bench, coil only: 30 stops during opening, 3 s apart | Unknown | Clamp voltage shifts | hardware, 2 |
| **8.** Real grip time? | Every distance here | R11c | About 25 ms | Any closing over 32 ms | hardware, 1 |
| **9.** Do mayr's module limits really exclude it? | It would save 40 hours | Ask mayr. A person must send it | "Use another setting or type" | mayr approves it for size 80, with a second disconnection | none, 2 |
| **10.** Is it still simpler than a small processor? | 32 to 36 parts and 11 wires per joint | Count parts, wires and hours for the same rules in a small processor with two separate timers outside it | Fewer parts and wires, more program | Processor version under 276 hours with its proof | reading, 1 |
| **11.** How long may PERMIT wait after the button? | 59 against 4 mm | Runs of question 1: 0, 50, 100 ms, healthy and lying drive, moving arm | Healthy drive gains about 55 mm at 2 rad/s | The lying drive loses more than the healthy one gains | heavy, 2 |
| **12.** Does the health filter hold beside a switching motor? | The start test cannot show it | R4's check, cable coupling measured too | No pulses below 183 pF per metre | Any pulse counted | hardware, 2 |

**Also open:** the drive patch with health and stop wires is **not cleared for a loaded joint** (PATCHREVIEW). Until it is, a loaded joint is ruled out. A trial with a bare drive or an unloaded motor needs its own approval first.

## How sure we are

- **Survived two reviews:** brake at once on silence, two timers, a latch, clamp instead of diode, handover before letting go, supply later than reset.
- **Survived one review:** splitting PERMIT from OPEN, the 16, 20 and 290 mm sums, the module's mismatch.
- **New, not reviewed:** the direct PERMIT path, the button circuit, the push checks and their retry rule, the 3 s lock-out, the service plug, the 8 edges, the 3.35 A supply sum, the new part count.
- **Opened for this page:** TI SN74LVC1G123 and SN74LVC1G74, mayr B.0181002.EN and B.8981.EN, Vishay SMCJ, TI TPS1H200A-Q1, onsemi BSS138 (all local copies), `hours.csv`, `circuits.json`.
- **Taken from project pages, not reopened:** drive code, DRV8353, Miki Pulley, the 24 V converter's 3 A, the 81 ms, HOLDARM's stored runs.

## Changed after review

All ten attacks of the [review](small-stop-board-REVIEW.md) were checked against the text, the data sheets and the project pages. None was refuted. Where the review itself needed a correction, the table says so.

| Attack | What changed here |
|---|---|
| 1. Stuck latch disconnects the stop button | R7: PERMIT and the rail watchers also act beside the latch. New drawing, fault row and test. *Added:* the stop is then not remembered, so the computer must drop OPEN |
| 2. Start button can trip or arm a joint | R8 rewritten, with a circuit to simulate. *Added:* a button held at power-up (R9) |
| 3. Opening push unguarded | R11e and two fault rows. *Corrected:* the review's 105 mm leaves out the 30 % torque loss it quotes itself. With it, about 127 mm |
| 4. Saving "only in Stopped" is impossible | Service state and plug (R24) |
| 5. Low-voltage trip below the push's need | R5 split into R5a and R5b. One brake at a time. *Added:* the 24 V supply for four joints needs 3.35 A, more than the larger board's sure 3 A |
| 6. Self-test cannot find health-wire noise | Fault row now says "not found at start". Check per cable |
| 7. Button takes away a healthy drive | Price stated: 59 against about 4 mm. R13 stays. The wait is a question for outside this board |
| 8. OPEN has no memory or filter | Lock-out (R23), two fault rows. *Corrected:* the review's 100 ms would still allow several pushes per second. The clamp's thermal data ask for about 3 s |
| 9. Supply missing from the states | Supply column, who precharges, and the reset lead now checked in Waking |
| 10. Uncheckable requirements | R1 names its capacitor, R3 is 4 A, R10 counts 8 edges, R11a needs a counter and stays at 190 ms, because 175 ms ± 20 % could undercut a worn brake's 168 ms. **R6 and R22 are still open** and say so |
| Costs and claims | 5 of 20 added to R12. 276 hours marked as too low. CAN risk added. Wires counted: 264. Presses cut from five to two per start. *Corrected:* this does not hide a stuck latch longer, because step 7 still runs at every start |
