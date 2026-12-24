# The smallest circuit that closes the brake and removes motor power

*2026-12-23, corrected the same day after a [review](smallest-stop-REVIEW.md). Reading and hand sums only. Nothing was built, simulated or measured. Joint numbers are our simulation or estimates.*

## The answer

**Twelve small logic chips, one bought brake module, one backup switch and one bought supply switch per joint. No processor.** We call it circuit S. The first version had seven chips. It had three logic faults, listed under "Changed after review".

- **S handles two of the four faults alone:** a frozen drive, and a health wire stuck at one level.
- **It handles a third, an output stage that ignores "off", only if something notices it.** The drive must stop its pulses, or the computer must drop a wire.
- **It cannot see a wrong order.** No circuit that only counts pulses can.
- **The supply switch is the part that matters most.** A reset cannot be trusted if the drive's gate driver chip itself is broken. The supply cut has its own weak case: a joint already lowering its load can keep the drive awake.
- **A plain relay is smaller but slower.** By hand the hand travels about 110 to 410 mm with a relay, against 37 mm with S. That is for a drive that pushes at 60 A and ignores "off". The brake module's unknown delay comes on top of all of them.
- **The brake maker says its module must not be the only safety disconnection.** So S is a circuit for a bench joint. It is not a finished safety function.

**Main doubts:** the module's switch-off delay is not published. The bought supply switch should open in 0.2 to 0.5 ms by hand, but nobody has measured it. The repaired logic has only been traced on paper.

**Words.** *Health wire*: the drive flips it at every healthy control step. *Enable wire*: from the robot computer; high means "may run". *Latch*: a memory chip that stays stopped until a person presses start. *Gate driver*: the chip that switches the drive's power transistors. *Deaf stage*: transistors that keep working although the program says off. *One-way switch*: blocks battery to drive, still lets current flow back.

## The circuit

```text
health -- filter, U6 --+-- timer U1 = Q1 --+-- brake module, control input
                       +-- timer U2 = Q2 --|--- Q5: 24 V feed of the brake module
                                           |
U4 = (Q1 AND Q2) OR Q3 -- 1 kOhm, 100 pF -- U12 = "keep on"

U8  = "may run":  set by the EDGE of a start press, cleared at once by enable low
U3  = 45 ms pulse Q3, started when U8 falls
U5  = "run":      set by U10, cleared when "keep on" is low --> supply switch
U7  = U8 AND U5 --> clear pins of U1 and U2
U9  = "pulses seen": set when "keep on" rises, cleared when the button is released
U10 = sets U5 only while: button pressed AND NOT U9 AND U8
U11 = cleans up the button

battery - fuse - +- supply switch --- drive
                 +- 24 V --- Q5 --- brake module --- brake coil
```

| Event | Brake | Supply |
|---|---|---|
| Pulses stop | Closes now | Opens now |
| Enable falls, even briefly | Closes now, drive still holds | Opens about 45 ms later |
| Pulses or enable come back | Stays closed | Stays off until start is pressed again |
| Fault while the finger is still on start | Closes now | Opens as above, once the first pulses have been seen |

**Start:** the person holds the button. The drive boots, takes the load and sends pulses. The brake opens. From the first pulses on, the button has no more power over the supply.

**Paper check of an enable dip.** At 0 ms enable falls: U8 clears, so U7 clears U1 and U2, and Q3 starts. At 5 ms enable returns: U8 stays cleared, so the brake stays closed. At about 45 ms Q3 ends: "keep on" goes low, U5 clears, the supply opens. Fast flicker cannot restart Q3, because U8 falls only once.

**What the logic still allows:**
- **Before the first pulses, a held button keeps the supply on.** The brake is closed then, but a deaf stage at 60 A beats it (finding 3). Releasing the button or dropping enable ends it.
- **One stray edge on the health wire during boot ends the start too early.** That is safe, but annoying. How the drive's pin behaves at boot was not checked.
- **At power-up the memory chips may wake in either state.** Keep enable low and the button free until the logic has power.
- **mayr asks for 100 ms before the module is switched on again** (p. 4). Nothing in S enforces it. The person must wait.

**No motion and no planned stop in the first 0.6 s after the brake opens.** During opening the coil carries more current, so the brake closes in 33 to 64 ms instead of 24 to 32 (hand sum 3). The 0.6 s comes from STOPBOARD's own brake drive. With the mayr module it holds only if the strong opening pulse is set to 450 ms or less.

**The price of no processor:** every planned stop also ends with the supply off, so the drive forgets its turn count. For a pause, let the drive go on holding.

### Parts per joint

| Place | Part | What we rely on | Source |
|---|---|---|---|
| U1, U2 | TI SN74LVC1G123, 47 kΩ, 10 nF | Restarts on a rising edge at B; clear pin overrides; Schmitt inputs | [SCES586E](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf) pp. 1, 3, 7, 13 |
| U3 | Same, 47 kΩ, 1 µF, U8 on input A | Starts on a falling edge at A | Same, p. 13 |
| U4 | TI SN74LVC1G0832 | Y = (A AND B) OR C. Its inputs need edges faster than 10 ns/V at 3.3 V | [SCES606E](https://www.ti.com/lit/ds/symlink/sn74lvc1g0832.pdf) p. 1 and operating conditions |
| U5, U8, U9 | TI SN74LVC1G74 | Clear low: off. Preset low: on, even if clear is low too. Clock edge: takes D | [data sheet](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) p. 10, table 8-1 |
| U6, U11, U12 | TI SN74LVC1G17 | Schmitt buffer: accepts slow edges | STOPBOARD parts table; sheet not reopened |
| U7 | SN74LVC1G08 | AND gate | Sheet not opened |
| U10 | SN74LVC1G10 | NAND gate with three inputs | [TI](https://www.ti.com/product/sn74lvc1g10), read through a search summary |
| Brake module | mayr ROBA-switch 24 V, 018.100.2 | 24 V to open, 8 V to hold, fast switch-off at about 70 V, 5 A up to 45 °C | [B.0181002.EN](https://hvhindustrial.com/pdfs/Mayr-ROBA-switch-24.pdf) pp. 2–4 |
| Q5 | TI TPS1H200A-Q1 | 4 to 40 V, 2.5 A nominal, limits itself at 3.5 to 6 A | SLVSEE0E pp. 4–5 |
| Supply switch | mjbots mjpower-ss, or our own TPS2490 with CSD19532Q5B | 10–54 V, 45 A; see finding 5 | [mjbots](https://blog.mjbots.com/2024/09/19/mjpower-ss/); [SLVS503F](https://www.ti.com/lit/ds/symlink/tps2490.pdf) pp. 5–7, 11–12 |

Also needed:
- A level shifter from 3.3 V to the module's 24 V input. Its threshold is not published.
- Pull-downs on health and enable.
- A high-side transistor, rated for the battery, between "run" and the bought switch (finding 5).

**Why the small delay before U12.** When enable falls, Q1 and Q2 drop a few nanoseconds before Q3 rises. Without the delay that gap would clear U5 and drop the load. The delay holds for about 0.92 × 0.1 µs = 92 ns; one timer chip takes at most 12.5 ns.

**Let Q5 open about 10 ms after the module.** If both let go together, the module may lose its fast switch-off. mayr does not say.

**Feed the 24 V and the logic before the supply switch.** Otherwise the cut also takes the brake's fast switch-off.

## The three choices compared

| | Plain relay | **S: timers and supply switch** | Processor board, as designed |
|---|---|---|---|
| Watches pulses with | Charge pump or timer chip | Two timer chips | Timer chip and program |
| Brake opens its circuit after | 0.6 or 13 ms, plus 10 to 20 ms for the contact | 0.6 ms, plus the module's unknown delay | 0.2–0.6 ms |
| Brake closed, by hand | 35–65 ms | **25–33 ms**, plus that delay | 25–33 ms; 44 ms if pulses go on |
| Planned stop without dropping the load | No, unless a second relay is added | Only if the brake grips. S cuts without looking | The written rule keeps holding if the joint sinks. Our simulated board does not do that yet |
| Removes power from a deaf stage, once noticed | Yes, at 13–34 ms | **Yes, about 4.5 ms** | By reset at 4 ms, else supply cut |
| Finds a wrong order | No | No | Jumps yes, slow drift no |
| Remembers a stop | With a self-holding contact | Yes, on paper | Yes |
| Program to write and prove | None | None | About 120 h |

**Hours, four joints:** 607 h for the processor board together with the branch board and its clamp. Subtraction gives about 212 h for S. **These two are not like for like.** The 212 leaves out the branch clamp, the order check that S depends on, trials of the brake module, the added memory logic and fitting the bought switch.

**The middle choice in our question had a reset and a relay.** We changed both.
- *Relay out:* a transistor switch acts about 10 to 20 ms sooner and lets braking current flow back.
- *Reset optional:* it ends the push within 15 µs if the gate driver still listens. Fit it as the **second** version. It covers a supply switch that sticks closed, and a lowering joint that keeps the drive awake. Then the supply must open at least 3 ms after the reset ([RESETSTOP](../../topics/RESETSTOP.md), rule 2), which adds one more delay.

## Truth table of faults

"Now" means within about 1 ms. Rows for S follow from its repaired logic. None has been simulated.

| Fault | Pulses | Enable | Plain relay | S | Processor board |
|---|---|---|---|---|---|
| Drive freezes | stop | high | Brake and power, late | **Brake now, power now** | Brake now, reset 4 ms |
| Stage deaf, drive notices a fault | stop | high | Late | **Brake now, power now** | Reset; supply if that fails |
| Stage deaf, found only at a planned stop | go on | falls | Late, load drops | **Brake now, power off at 45 ms** | Brake. The reset may not come ([stopboards](../stopboards/REPORT.md), finding 2) |
| Stage pushes weakly wrong, drive sees nothing | go on | high | **Missed** | **Missed** until the computer drops enable | Seen in about 12 ms |
| Health wire stuck at one level, or broken | stop | high | False stop, late | False stop, now | Joint pauses |
| Health wire carries false pulses, drive frozen | go on | falls after about 8 ms of bus silence | Not stopped without an enable contact | Brake at 8 ms, power at 53 ms | Brake and reset |
| Wrong order, check in the drive | stop | high | Late | **Brake now, power now** | Same |
| Wrong order, check in the computer | go on | falls | Late | **Brake now, power off at 45 ms** | Same |
| Wrong order, nobody checks | go on | high | **Missed** | **Missed** | Jumps in about 12 ms |
| Robot computer dead, enable stuck high | stop when the drive's 20 ms permission ends | high | Late | Brake and power after about 20 ms | Same or sooner |

**One broken part inside S:**

| Broken part | Stop that is left | Who finds it |
|---|---|---|
| U1 stuck on | U2 cuts the supply now. Q5 removes the module's feed 10 ms later. How fast the brake then closes is unknown | Start test |
| U2 stuck on | Module closes the brake fast. U1 still cuts the supply through U4 | Start test |
| Brake module stuck on | Supply now, brake through Q5, speed unknown | Start test |
| **U7, U8 or the enable wire stuck at "run"** | Loss of pulses still stops everything. **An order to stop does nothing** | Start test: drop enable, brake and supply must go |
| U3 dead | Planned stop drops the load at once | Start test |
| **U3, U4, U5 or U12 stuck on, or U10 stuck "set"** | Brake works, **supply is never cut** | Start test: the drive must lose its supply |
| Start button stuck pressed | Stops still work. No new start until it is released | At the next start |
| Supply switch shorted, or its switch pins leaking | Brake works, **supply is never cut** | Start test. The reset lead would cover it |
| Common filter U6 stuck at a level | Safe stop | At once |
| Brake does not grip | **Load falls** | Push test at start |

**What this shows:** when pulses stop, no single part listed here takes away both the brake and the cut. **For a deaf stage at 60 A that is not enough.** Losing the cut alone loses the joint, because the brake is weaker than the push. The enable path is single, so for wrong orders found by the computer one stuck part is enough. The shared 3.3 V rail going too high could also defeat everything. It still needs the fuse and clamp from STOPBOARD.

## Hand sums

**1. Time to notice.** At 10 kΩ and 10 nF the pulse is 100 to 110 µs (SCES586E p. 7). Scaled to 47 kΩ: 470 to 517 µs. With 1 % and 5 % parts: 0.44 to 0.55 ms. The filter adds 10 kΩ × 2.2 nF = 22 µs. Call it 0.6 ms at most.

**2. Brake closed.** Our brake estimate is 24.3 to 31.9 ms with a 68 V clamp. The module limits at about 70 V, so nearly the same.
- Sum: 24.3 + 0.44 = **24.7 ms**; 31.9 + 0.6 = **32.5 ms**. Add the module's delay, which mayr does not print.
- **Stopped while still opening: 32.8 to 64.2 ms** (`studies/stopspec/circuits.json`, size 80, SMCJ58A clamp).

**3. Delay after a planned stop.** 47 kΩ × 1 µF × (1.0 to 1.1) = 47 to 52 ms.
- With 1 % and 10 % parts: 42 to 57 ms. Against 32.5 ms that leaves 9 ms for the module's delay.
- An X7R capacitor may move another 15 % with temperature (KEMET and AVX sheets, through a search summary). Then it is 36 to 66 ms, and only **3 ms** are left. Voltage can lower it further.
- **So choose a capacitor that holds ±5 % over temperature.** Then 47 × 0.99 × 0.95 = 44 ms at least, which leaves 11 ms.
- Scaling to 1 µF goes beyond the maker's tested 0.1 µF.
- If a planned stop comes while the brake is still opening, the joint can be loose for 64.2 + 0.6 − 42 = 23 ms. From rest: 56 × 0.023 = 1.3 rad/s, 0.015 + 0.006 rad, or about **8 mm** at the hand.
- A longer delay is the wrong cure. It would let a deaf stage push longer.

**4. How long the drive lives after the cut.** It has 1.2 mF at 37.8 V. Its gate driver, a DRV8353S, watches two pins ([DRV8353](https://www.ti.com/lit/ds/symlink/drv8353.pdf) p. 15). On the x1 the pin with the 8.0 to 8.8 V limit is fed from the drive's own 12 V rail. The pin on the battery side stops the chip at **6.1 to 6.8 V**.
- Energy: 0.5 × 0.0012 F × (37.8² − 6.1²) V² = **0.835 J**.
- Pushing at 60 A: heat is 1.5 × 60² × 0.0295 Ω = 159 W. The push on the arm takes 74.7 N·m × angle.
- From 0.65 to 4.5 ms: 159 × 0.00385 + 74.7 × 0.0030 = 0.61 + 0.22 = 0.83 J. So power is gone at **4.5 ms** after a deaf 60 A push loses its pulses.
- Only holding the load at 13.9 A: about 8 W, plus 2 W for the board (a guess), so about **80 ms**. A frozen drive that was holding goes on holding while the brake closes. A reset would take that help away.
- Left out: how long the 12 V rail itself holds up.

**5. Hand travel, deaf stage pushing down at 60 A from rest.** Inertia 0.18 + 5.69 × 10⁻⁴ × 15² = 0.308 kg·m². Push plus gravity: 60 × 0.083 × 15 + 17.3 = 92 N·m, so 299 rad/s². Gravity alone: 56 rad/s². Brake against gravity: (60 − 17.3) / 0.308 = 139 rad/s².

| Circuit | Push ends | Brake grips | Speed then | Hand at 0.4 m, stopping included |
|---|---:|---:|---:|---:|
| S with reset | 0.65 ms | 32.5 ms | 2.0 rad/s | 20 mm |
| Processor board, reset | 4.0 ms | 32.5 ms | 2.8 rad/s | 35 mm |
| **S** | 4.5 ms | 32.5 ms | 2.9 rad/s | **37 mm** |
| Relay with S's timer, contact 10 ms | 12.6 ms | 42.5 ms | 5.5 rad/s | **107 mm** |
| Relay with S's timer, contact 20 ms | 21.9 ms | 52.5 ms | 8.3 rad/s | **218 mm** |
| Relay with charge pump, contact 20 ms | 33.9 ms | 65 ms | 11.9 rad/s | **410 mm** |

*Worked row S:* 299 × 0.0045 = 1.35 rad/s and 0.003 rad. Then 28.0 ms of fall: +1.57 rad/s and 0.060 rad. Stop: 2.91² / (2 × 139) = 0.031 rad. Sum 0.093 rad × 0.4 m = 37 mm.

- Friction, gear play and falling supply voltage are left out. A stage stuck at **full** voltage passes 60 A and does worse in every row.
- All rows assume a brake that had settled. In the first 0.6 s after opening, every row gets worse.
- The 10 and 20 ms belong to a Pilz safety relay. The SR4's own time is not published.

**6. Voltage after the cut.** Three winding currents at 60 A peak hold 0.75 × 9.9 µH × 60² = 0.027 J. In 1.2 mF: √(37.8² + 2 × 0.027 / 0.0012) = 38.4 V. That is harmless, and a one-way switch sends the rest to the battery. **A joint that is still braking while the supply opens is different:** a relay or contactor would trap that energy.

## Findings

**1. The supply cut can be the only power-off path when the gate driver is broken. It is not a sure path either.**
- Value: the reset works through the gate driver's own inputs, which fall low by pull-down. A broken gate driver need not obey. Without a supply it stops at 6.1 to 6.8 V on its battery-side pin.
- A joint lowering its load can feed the drive and keep it awake from about 3.6 to 4.9 rad/s. There the reset is the better path.
- In our model a reset always cures a deaf stage, because it is written that way. So no run tests this.
- Source: DRV8353 pp. 12, 15; x1 board files `gate_driver.kicad_sch` and `power_input.kicad_sch`, followed wire by wire; `joint/cases/level1.py` line 37; [FAULTTREE](../../topics/FAULTTREE.md) line 102; RESETSTOP line 136.
- Type: maker's specification, code reading, our simulation. Confidence: high for the threshold and the model; medium for the conclusion, because no failure rate of this kind was found.
- File: STOPBOARD, WHERE-CUSTOM, ROBOTSTOP.

**2. A turning joint can keep a cut drive awake. By reasoning, the drive then only brakes.**
- Value: with no supply, the only energy left is the joint's own. The result should be drag, not push. **Nobody has run this case.** FAULTTREE says only that the gates stay alive.
- Type: reasoning. Confidence: medium.
- File: FAULTTREE.

**3. One delay for everything would be wrong.**
- Value: waiting 45 ms before every cut is good for a frozen, holding drive. A deaf stage at 60 A would push all that time. The brake gives 4 × 15 = 60 N·m, the push plus gravity 92 N·m, so the brake alone would not win.
- So S cuts at once when pulses stop, and waits only when enable falls.
- Source: mayr B.8981.EN p. 15, as quoted in STOPBOARD; `joint/outside/data.py`. Type: estimate. Confidence: high for the direction.
- File: STOPBOARD, "How a stop runs".
- **What stays open:** if enable falls while the stage is deaf and pushing hard, S lets it push for the whole delay.

**4. Two memories are needed. Losing power is not a memory, and one latch leaks.**
- Value: if pulses vanish for 1 ms, the capacitors keep the drive alive for 4 to 80 ms. Returning pulses would open the brake again. U5 prevents that.
- An enable dip shorter than the delay never reaches U5. Without U8 the brake would open again and the supply would stay on.
- Source: sum 4; SN74LVC1G74 table 8-1; SCES586E table 7-1 (a rising clear pin can start the timer). Type: estimate, maker's specification, logic reasoning. Confidence: high for the leak, medium for the repair until experiment B.
- File: stopboards/against, finding 5.

**5. The bought supply switch looks right. Its opening is a hand sum, not a measurement.**
- Value: $84, 10–54 V, breaker above 100 A. Its drawing lists a TPS2490, three PSMN3R7-100BSE transistors and a shunt.
- **Opening time:** one transistor holds 176 nC typical, 246 nC at most, at 10 V (maker's sheet, through a search summary). Three hold 528 to 738 nC. The chip pulls 2.4 mA typical, 1.8 mA at least. So 528 / 2.4 = **0.22 ms** and 738 / 1.8 = **0.41 ms**. The gate is driven to 12 to 16 V, so allow about 0.5 ms.
- **Direction:** all three transistors sit the same way round, with the tab on the battery side. That blocks battery to drive and lets current return, if the tab is the drain. We did not open the transistor's pin table.
- **The switch pins are not logic pins.** One goes to the battery through 3.3 kΩ. The other goes to EN through 499 kΩ, and 140 kΩ runs from EN to ground. The visible part of the drawing shows no capacitor at EN. So "run" must drive a **high-side** transistor rated for the battery. A plain low-side transistor will not work.
- **A small leak keeps it on.** EN must fall below 1.22 V: 1.22 V / 140 kΩ = **8.7 µA**. A leaky transistor or wet connector is enough.
- **Cable slows it.** 639 kΩ × 100 pF × ln(37.6 / 5.7) = 0.12 ms. With 1 nF it is 1.2 ms.
- **The switch on the board is in parallel. Left on, it defeats the cut.** Remove it or lock it off.
- After an overload the chip stays off until EN is cycled.
- Source: mjbots page; [drawing](https://github.com/mjbots/power_dist/blob/main/hw/mjpower-ss/mjpower_ss.kicad_sch), wire coordinates read through a page reader, without its last 5 %; [reference](https://github.com/mjbots/power_dist/blob/main/docs/reference.md), switch pins; SLVS503F pp. 6–7, 11–12; [Nexperia sheet](https://www.mouser.lt/datasheet/2/916/PSMN3R7_100BSE-1545573.pdf). Type: vendor claim, maker's specification, estimate. Confidence: high for the chip, medium for the board.
- File: switch/REPORT finding 8. It says "neither states its opening time"; that still holds.

**6. The plain relay has the fewest parts and fails on time, not on logic.**
- Value: one TE SR4 with three make contacts: coil, supply enable, self-hold. £18.32 each at 25 to 49 pieces. TE's sheet gives **no release time**. We used 10 to 20 ms, from a Pilz safety relay.
- With S's own timer in front, a relay is three to six times worse than S, not ten times.
- Its contacts are rated 3 A at 24 V DC-13 for 6,050 cycles. mayr asks for a 3 mm gap; TE prints only "microdisconnection".
- Source: [TE SR4](https://www.farnell.com/datasheets/3626585.pdf) pp. 1–2; [relay](../stopboards/relay.md) findings 4 and 6; [RS](https://uk.rs-online.com/web/p/force-guided-relays/7196268P), read through a search summary. Type: maker's specification, estimate. Confidence: high for ratings, low for the time.
- File: RECOMMENDATION 44, VIRTUALJOINT 12.

**7. "Health wire stuck" is two faults.**
- Value: a stuck level stops the joint safely. False pulses fool every timer, also two of them, because both listen to one wire. Only the enable wire, or a program that reads the bus, helps.
- Source: SCES586E table 7-1; circuit logic. Type: maker's specification, reasoning. Confidence: high.
- File: VIRTUALJOINT fault list. Say which of the two each row means.

**8. The backup brake path has no spare current, and its speed is unknown.**
- Value: opening takes 24 V ÷ 9.55 Ω = 2.5 A; Q5 is rated 2.5 A nominal.
- mayr's slow wiring example does switch the feed, but it also shows a bridge on terminals 7 and 8. Page 2 says that this bridge turns the fast switch-off off and makes it 6 to 10 times slower. S has no bridge. mayr does not say what happens then.
- Source: SLVSEE0E p. 4; B.0181002.EN pp. 2–3. Type: maker's specification. Confidence: high. What the module draws at switch-on is unpublished.
- File: this circuit; a larger switch is better.

**9. For the whole robot, S needs one supply switch per joint.**
- Value: 24 × $84 = $2,016, and 24 × 34 g = 0.8 kg. On a shared branch, S would drop healthy joints: 22 of 76 stepping robots fell with a whole leg cut, 2 of 76 with only the bad joint off.
- [switch/REPORT](../switch/REPORT.md) advises against 24 switches, and that stands for the robot. S is for the **first bench joint**, where joint and branch are the same.
- Source: ROBOTSTOP; mjbots. Type: our simulation, vendor claim. Confidence: medium.
- File: ROBOTSTOP 128, RECOMMENDATION.

**10. A single brake module is outside its maker's advice for a safety function.**
- Value: mayr calls it "not suitable for being the only safety disconnection". Q5 is a second path, but of unknown speed, so it is no equal backup.
- The two brake switches of our own in STOPBOARD do not carry this warning.
- Source: B.0181002.EN p. 2. Type: maker's specification. Confidence: high.
- File: STOPBOARD, WHERE-CUSTOM.

## Cost per joint

| Item | Price | Basis |
|---|---:|---|
| Three SN74LVC1G123 | $2 to $4 | $0.72 to $1.35 each, [search listing](https://www.findchips.com/search/SN74LVC1G123) |
| Nine other logic chips, Q5, small parts | not checked | – |
| Brake module | ask | No public price found |
| mjpower-ss | $84 | Maker's 2024 page; the shop page refused access |
| Relay instead | £18.32 | At 25 to 49 pieces |
| Processor board | not priced here | – |

**Hours decide, not parts.** From `hours.csv`, four joints: 445 − 29 − 20 − 120 − 24 (reset leads) − 40 (own brake drives) = **212 h**, with the gaps named above. A one-joint version should take less; nobody has estimated it.

**With twelve chips S is no longer clearly the simpler board.** It saves the program, not the thinking. If the logic simulation finds more holes, a very small processor beside one hardware timer may be the better answer.

## What would change our mind

- **The module opens the coil more than 9 ms late,** or more than 3 ms late with an X7R capacitor. Then the 45 ms delay is too short, and our own brake drive is better.
- **mjpower-ss opens in more than 5 ms, or blocks returned current.** Then draw the TPS2490 circuit.
- **False stops are common.** S cannot ask the drive first, so a loose health wire drops the load for about 30 ms: 9 mm from rest by hand, more when moving. The processor board pauses instead.
- **The order check cannot be made reliable** in the drive or computer. Then the processor board earns its hours.
- **Deaf stages from a broken gate driver turn out never to happen.** Then reset alone is smaller still: no supply switch.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question and why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **B.** Does the repaired logic hold? Three holes were found on paper; there may be more | Logic simulation of U1 to U12, any power-up state. Cases: start, planned stop, 1 ms pulse gap, enable low for 0.1, 1, 5, 40 and 50 ms, enable flicker at 100 Hz, pulses lost while start is held, one stray pulse during boot | Every stop ends with brake closed and supply off, until a new press | Any case that ends otherwise, or U5 clearing at the start of a planned stop | light, 1 |
| **A.** Does S stop the faults it claims? Nobody has simulated it | Add S to the joint model after B. Deaf stage planted at 1, with reset forbidden to cure it. Compare relay, S, S with reset, processor board. Repeat 0.1 to 0.6 s after opening | 37 mm at 60 A; relay 107 to 410 mm; 8 mm for a planned stop during opening | S worse than twice the processor board, or over 30 mm for the planned stop | heavy, 1 |
| **C.** Is the mjpower-ss drawing as we read it? | Open the board file in KiCad. Check the transistor's pin table | As finding 5 | Transistors back to back, or a capacitor at EN | light, 2 |
| **D.** How late is the brake module, and what does it do when only its feed goes? | Bench: module and brake only, no motor, no arm. Record input and coil current | Current gone 5 to 15 ms after the input falls | More than 3 ms of delay before the current falls | hardware, 2 |
| **E.** How fast does the supply switch open? Do cable and leaks hold it on? | Bench: resistor and 1.2 mF as load, no motor. Add 0.1 and 1 nF across the switch pins, then 5 and 10 µA of leakage | 0.2 to 0.5 ms; 0.12 and 1.2 ms more; 10 µA keeps it on | Over 5 ms, or it opens at 10 µA | hardware, 2 |

## Not known

- The module's input threshold, switch-off delay, and answer to losing its feed. mayr tells users to check the "response delay time" after a fault (p. 4), so the figure should exist. Ask mayr.
- The SR4's release time, and prices of the module and small parts.
- What the x1's health pin does while the drive boots, and how long the boot takes.
- Whether TPS2490 survives the fast voltage jumps that trouble our TPS48111. We looked for a limit in its sheet and saw none, which proves nothing.
- How often any of the four faults happens. We found no rates for them. Failure rates of gate drivers were not searched for.

## Sources opened

- **Data sheets:** TI SCES586E, SCES606E, SN74LVC1G74, SLVS503F (TPS2490), SLVSEE0E (TPS1H200A-Q1), DRV8353, CD74HC4538 (a dual timer, not chosen: both halves share one chip); mayr B.0181002.EN; TE SR4.
- **Drawings:** moteus x1 r1 gate driver and power input; mjpower-ss, all but the last 5 %.
- **Web:** mjbots mjpower-ss page, power_dist README and reference; price searches for the timer, SR4 and the brake module; searches for the transistor's gate charge, X7R limits and the three-input gate.
- **Project pages:** stopboards REPORT, relay, against; switch REPORT, mechanical; orders REPORT; STOPBOARD, ROBOTSTOP, RESETSTOP, FAULTTREE, FAULTWIRE.
- **Project code:** `joint/cases/level1.py`, `faults.py`, `more.cpp`, `joint/outside/data.py`, `studies/stopspec/hours.csv`, `circuits.py`, `circuits.json`.
- **Taken from project pages, not reopened:** mayr B.8981.EN, Pilz PNOZ s4, SN74LVC1G17.
- **Not opened:** SN74LVC1G08; the Nexperia transistor sheet and SN74LVC1G10, both read through search summaries.
- **Refused:** one reseller page for mjpower-ss (HTTP 410), the mjbots shop (429), Nexperia (403).

## Changed after review

**Accepted, after checking at the source:**

| Point | What changed | Checked in |
|---|---|---|
| "Three of four faults alone" was wrong | Two alone, a third if something notices it | This page's own fault table |
| An enable dip was forgotten | U8 added; U3 now starts from U8 | SCES586E table 7-1; traced by hand |
| A held start button blocked the cut | U9, U10, U11 added. The button's power ends at the first pulses | SN74LVC1G74 table 8-1 |
| The delay is short just after opening | No planned stop in the first 0.6 s; 33 to 64 ms and 8 mm stated | `circuits.json`; STOPBOARD line 197 |
| Capacitor drift was left out | 3 ms margin with X7R; a steadier capacitor asked for | KEMET and AVX, by search summary |
| mayr's two rules were missing | Finding 10, and the 100 ms rule | B.0181002.EN pp. 2, 4 |
| Wrong pin for the gate driver's limit | 6.1 to 6.8 V instead of 8.0 to 8.8 V; 0.835 J | DRV8353 p. 15; x1 drawing |
| Push time ignored the work done on the arm | 4.5 ms and 37 mm, not 5.8 ms and 43 mm | Sums 4 and 5 redone |
| The relay was treated unfairly | 107 to 410 mm, not one figure of 460 mm | All three rows redone |
| Bought switch: opening time, direction, switch pins | 0.2 to 0.5 ms by hand; high-side drive; leak warning | Drawing's wire coordinates; SLVS503F p. 6 |
| "Slow brake" through Q5 was a misreading | Speed unknown | B.0181002.EN pp. 2–3, wiring drawing |
| 212 h beside 607 h | Marked as not like for like | `hours.csv` |

**Where this page differs from the review:**
- **Eight chips are not enough.** One more memory closes only the enable hole. The button hole needs its own memory, a gate and a clean button signal.
- **The review passed the 1 kΩ, 100 pF delay. It breaks a rule.** It gives U4 edges of roughly 60 ns/V, and TI's operating table allows 10 ns/V at 3.3 V. The delay now sits behind U4 and feeds a Schmitt buffer, U12. That makes twelve chips.
- **The transistor direction is slightly less sure than the review says.** The drawing gives pin numbers, not names.

**Still open:** the repairs are a paper design. Do not draw a board before experiment B.
