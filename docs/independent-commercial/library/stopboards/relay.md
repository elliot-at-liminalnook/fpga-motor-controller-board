# A plain timer plus a bought brake module could guard the first joint. A plain mechanical relay should not

**The strongest honest case:** one retriggerable timer chip on the health wire, driving the brake maker's own switching module, copies the part of our simulated "relay" that did the work. It has no processor. It still needs our unproven patch in the drive. In the simulation, 1 of 154 runs turned bad with it, against 106 with nothing in place of the boards. The bought module itself was not simulated.

**But the word "relay" misleads.** The simulated one acts within 0.23 ms. A real relay contact adds roughly 10 to 20 ms. By our own older runs that is about 46 to 92 mm more hand travel in the worst case. So let electronics open the coil, and use a relay contact only as a slow second switch.

**What it gives up:** the motor is not told to let go, wrong orders are not seen, nothing remembers a stop, and a timer output stuck at "healthy" stays hidden until a test. A sister page counts those losses: [against](against.md).

**One finding hits our own board too.** The timer chip does not restart on every edge, as [STOPBOARD](../../topics/STOPBOARD.md) says. It restarts on one direction only. With the values we chose, a timer at the short end of its range could stop a healthy x1 joint. Fix the values before anybody builds either design.

Written 2026-12-23 by reading only. Nothing was run, bought, built or measured. All project numbers are simulation or estimates.

## Words

- **Health wire:** the drive changes its level at the end of every healthy control step. Quiet means trouble.
- **Retriggerable timer:** a chip whose output stays on while pulses keep arriving, and drops a set time after the last one.
- **Charge pump:** capacitors and diodes that make a voltage only while a signal keeps switching. Stuck high or stuck low both give nothing.
- **Force-guided relay:** its contacts are linked, so a normally closed contact cannot close while a normally open one is welded. That makes welding visible.
- **DC-13:** the standard rating for contacts that switch a DC coil. Such loads are harder on contacts than a resistor.
- **Clamp:** a part that lets the coil voltage rise to a limit, so that its current dies quickly.

## What this would change in our design

| Now | Proposed | Why |
|---|---|---|
| Logic board before the first guarded joint | Timer, brake module and stop button first, once the drive patch is cleared for a loaded joint. Nobody in reach | Findings 1, 2, 9 |
| Own brake drive | Try the maker's module on a bench coil | Finding 2 |
| Health timer 0.23 ms, 200 kΩ and 1 nF | About 0.38 ms, 36 kΩ and 10 nF | Finding 3 |
| "Plain relay" in the text | "Timer and electronic switch" | Finding 1 |
| Planned stop by the board's program | One enable wire from the robot computer to the timer's clear pin | Finding 7 |

## The circuit candidates

### A. Timer and maker's module: the one to try

```text
health wire -- 1k to ground, 10k + 2.2 nF -- SN74LVC1G17 -- timer B (pin 2)
                                        ground ----------- timer A (pin 1)
stop button and enable wire, both "run" ------------------ timer CLR (pin 3)
timer Q (pin 5) -- level shifter to 24 V -- ROBA-switch 24 VDC, terminal 4
24 V rail, fuse -- terminals 5-7 (+), 2+3 (ground)
terminals 8+9 (+) and 10 (-) -- brake coil, size 80
```

- The timer is the SN74LVC1G123 (TI SCES586E, pins p. 3, table p. 13). The input filter is copied from [STOPBOARD](../../topics/STOPBOARD.md).
- The module is mayr type 018.100.2 (B.0181002.EN, p. 2 to 5). Settings: holding voltage one third (8 V). Opening pulse 0.45 s.
- **Why not the 0.15 s setting:** the brake asks for 140 ms (B.8981.EN p. 18). The module's times are ±20 %, so 0.15 s can be 0.12 s.
- **Do not bridge terminals 7 and 8.** That turns the fast switch-off into a slow one, 6 to 10 times longer (p. 2).
- **Open point:** the manual gives the control input's current, about 10 mA, but no voltage threshold and no switch-off delay.

### B. A, plus a slow second switch

Put one normally open contact of a force-guided relay in line with the coil. Drive that relay from a charge pump on the same health wire, not from the timer. Lead its normally closed contact back to the robot computer.

- The timer opens first. The contact opens about 10 ms or more later, when the coil current is nearly gone. So it hardly arcs (finding 5).
- A stuck timer or a shorted module then gives a **late** stop, not none.
- In that case the contact breaks the full coil current. So the coil needs a varistor of its own, set above the 70 V of the module. mayr shows one (B.8981.EN p. 22).
- A stuck health level stops both ways.
- **Price:** one relay coil takes 0.8 W all the time. For 24 joints that is 24 × 0.8 = 19 W.
- **Do not share one relay among all joints of a walking robot.** Closing every brake made 45 of 76 simulated robots fall (`STATUS.md`, 21:30 entry).

### C. A bare mechanical relay in the coil wire

Not recommended as the only switch. It is slow, its contact takes the coil's arc, and it can weld (findings 4 to 6).

### D. A bought safety relay

Good for the stop **button** of the whole bench. The Pilz PNOZ s4 checks its own contacts and has a monitored start. It does not count pulses, so it cannot read the health wire alone. It opens in 10 ms typically and 20 ms at most.

### E. A watchdog chip

Ruled out here. Both we read need tens of milliseconds at least (finding 8).

## Start-up

1. **Power on, no pulses:** the brake stays closed. The timer's maker promises a clean power-up reset (p. 1).
2. **The drive holds the load first.** Our patch sends pulses only while the drive makes ordered torque without a fault (`first.patch:481-494, 571-573`). So the brake cannot open before the drive holds.
3. **The brake opens** after about 70 ms, or up to twice that when worn (B.8981.EN p. 18). Our estimate asks for 0.6 s of rest before motion.
4. **Trap 1:** releasing the clear pin while the health wire is high starts one pulse by itself (table p. 13). At 0.4 ms it is far too short to open this brake, but the module may answer it with its long opening pulse. **Untested.** Release clear only when the wire is low, or test this first.
5. **Trap 2:** if pulses come back after a fault, the brake opens again. Candidate A has no memory. Add a latch with its own start button ([against](against.md), finding 5).

## Test at every start

The robot computer can run these. They need a coil current reading and the relay's normally closed contact.

| Test | Proves | Does not prove |
|---|---|---|
| Enable off, drive holds torque, pulses run: no coil current | Clear pin, timer and module can switch off | That the pulses are watched |
| Enable on, drive told to stop its pulses: current ends | Health wire, filter, timer | Speed, unless the time is measured |
| B only: the normally closed contact closes again after each stop | The relay did not weld | That the coil wire is not shorted past it |
| B only: hold the timer on, stop the pulses: current ends | The second path works alone | – |
| Enable off, drive pushes slowly up to the test load against the brake, arm supported | The brake holds | That it closes in time |

**The enable wire is needed for the last test.** Without it, a pushing drive sends pulses, and the pulses open the brake.

## Release time added to the brake time

The brake alone needs 24 to 32 ms with a fast clamp and 90 to 108 ms with a plain diode (`topics/STOPBOARD.md`, our simulation). In our runs with 28, 40 and 60 ms brakes, the hand went 70, 125 and 221 mm past the plan in a healthy stop (`topics/FAULTWIRE.md:116`). That is (125 − 70) / (40 − 28) = 4.6 mm for each extra millisecond.

| What opens the coil | Added time | Extra hand travel, worst of those runs |
|---|---:|---:|
| Timer, our board's values | 0.17–0.29 ms | about 1 mm |
| Timer, values proposed here | 0.34–0.42 ms | about 2 mm |
| Bought safety relay, typical / most | 10 / 20 ms | 46 / 92 mm |
| Watchdog chip at its smallest capacitor | 57–69 ms | 260–320 mm |
| Large force-guided relay, G7S-E | up to 50 ms | up to 230 mm |

*Hand check.* 6 rad/s at 0.4 m is 2.4 m/s downwards. Free fall for 28 ms adds 0.27 m/s, so the hand moves 2.7 mm in one more millisecond. It also falls 0.01 m/s faster, which lengthens the braking path. Taking the load as a mass at the hand, 17.3 / (9.81 × 0.4) = 4.4 kg, the brake pulls 4 × 15 − 17.3 = 43 N·m. That slows the hand at about 24 m/s². The path grows by 2.67 / 24 × 0.0098 m = 1.1 mm. Together 3.8 mm, against 4.6 from the runs. Rotor inertia, left out here, makes the real figure larger.

## Findings

**1. The "plain relay" we simulated was an ideal timer with our full brake drive.**
- *Value:* coil off as soon as the last pulse is older than 0.23 ms nominal. No contact delay. Clamp at 68 V.
- *Source:* `independent/commercial/joint/cases/layers.py:22` switches the boards' rules and the alive timer off. `joint/outside/boards.py:68, 86-87` keep the health timer. `joint/outside/brake.py` holds the clamp.
- *Type:* code reading. *Confidence:* high, read directly.
- *Result it gave:* 1 of 154 runs turned bad, on 1 of 7 machines (`topics/VIRTUALJOINT.md:194`). With 1 bad machine in 7, up to 52 % bad machines are still possible (exact, 95 %, worked out by hand). *Type:* our simulation. *Confidence:* low, because of so few machines and 22 chosen faults.
- *Affects:* `RECOMMENDATION.md:44`, `STATUS.md:142`, `topics/VIRTUALJOINT.md:12`.

**2. The brake's maker sells almost the brake drive we drew.**
- *Value:* 24 V in, 5 A at up to 45 °C, 16 A for opening. Holding at 6, 8, 12 or 16 V. Switch-off voltage limited to about 70 V. A control input of about 10 mA. It must rest 100 ms between uses.
- *Source:* [mayr B.0181002.EN](https://hvhindustrial.com/pdfs/Mayr-ROBA-switch-24.pdf), 20 September 2022, p. 2 to 5. The copy is on a dealer's site. The [maker's page](https://www.mayr.com/en/products/safety-brakes/supply-and-monitoring-components/roba-switch-24v~2119) names the same type.
- *Fits:* the size 80 coil takes 60.6 W / 24 V = 2.5 A to open and 6.7 W / 8 V = 0.84 A to hold (B.8981.EN p. 15).
- *Current dies in time:* our estimated coil time constant is 74 ms. From 0.84 A against 70 V it needs 74 × ln((8 + 70) / 70) = 8.0 ms. Our own 68 V clamp gives 8.2 ms.
- *The maker's limit:* it is "not suitable for being the only safety disconnection" (p. 2). That is a reason for candidate B.
- *Type:* maker's specification, plus an estimate for the 8 ms. *Confidence:* high for the ratings, low for the total time, because no switch-off delay is printed.
- *Affects:* `topics/STOPBOARD.md`, brake drive and hours.

**3. Our health timer restarts on one edge direction only, so its time is too short for the x1.**
- *Value:* the timer restarts when A falls with B high, or when B rises with A low. No setting restarts it on both edges of one wire.
- *Source:* [TI SCES586E](https://www.ti.com/lit/gpn/SN74LVC1G123), p. 3 (pin table) and p. 13, table 7-1. *Type:* maker's specification.
- *By hand:* the x1 changes the wire once per 67 µs step, so rising edges come every 133 µs. The longest healthy wait between two changes was 103 µs (`topics/FAULTWIRE.md:82`). Followed by one normal step, that is 170 µs between rising edges. Two long waits in a row would be 206 µs.
- *Our limit:* 0.23 ms, with 0.17 ms at its low end (`limits.json`, `health_lapse_ms`). The margin is nothing, or less than nothing.
- *Fix:* 36 kΩ and 10 nF. At 10 kΩ and 10 nF the maker gives 100 to 110 µs at 3.3 V (p. 7). Scaled by the resistor: 360 to 396 µs. With 1 % and 5 % parts: 0.34 to 0.42 ms.
- *Confidence:* high for the table. Medium for the scaling, because the maker tests only 10 kΩ. Medium for the false stop, because nobody has listed the times between rising edges.
- *Affects:* `topics/STOPBOARD.md:312`, `studies/stopspec/limits.json`, and the board model, which counts every change (`boards.py:67`).

**4. Real relay contacts are slow, and not every data sheet says how slow.**
- *Value:* PNOZ s4: 10 ms typical, 20 ms at most, but 40 and 80 ms after a **power failure**. Omron G7S-E: 50 ms at most, bounce not included. TE SR4: no release time in the data sheet.
- *Source:* [Pilz 1001742-EN-05](https://www.farnell.com/datasheets/1679412.pdf) p. 9. [Omron G7S-E](https://www.farnell.com/datasheets/2015073.pdf) p. 2. [TE SR4](https://www.farnell.com/datasheets/3626585.pdf) p. 1.
- *Watch out:* the Pilz power-failure figure means the 24 V rail must not be the thing that is switched.
- *Type:* maker's specification. *Confidence:* high. The Pilz sheet is from 2012, so check a current one.
- *Affects:* any page that says "relay".

**5. A diode across the relay's own coil makes it slower and helps contacts weld.**
- *Value:* no number. TE says a plain diode slows the contact as it opens, so that lightly welded contacts may not break apart. It advises a Zener diode in series with a diode. Omron warns that its socket with a built-in diode lengthens the release.
- *Source:* [TE, coil suppression and relay life](https://www.te.com/en/products/relays-and-contactors/electromechanical-relays/intersection/coil-suppression-relay-life.html). Omron G7S-E p. 4. *Type:* maker's advice.
- *What candidate B does about it:* the contact opens after the electronics. With our estimated coil, the current is gone after 5 to 15 ms. A contact opening at 10 ms then breaks 0.3 A at most, not 0.84 A.
- *Confidence:* high for the direction, low for the 0.3 A, because the coil's inductance is an estimate.
- *Affects:* the parts choice in candidates B and C.

**6. mayr asks for more than a small relay gives.**
- *Value:* a contact that switches the brake coil on its DC side should open at least 3 mm. mayr names contacts in series as added protection.
- *Source:* mayr B.8981.EN, p. 22, section 7.5. *Type:* maker's specification. *Confidence:* high.
- *Compare:* G7S-E promises only 0.5 mm between the other contacts when one has welded (p. 4). SR4 lists its open contacts as "microdisconnection" (p. 2). Neither prints a 3 mm gap.
- *Contact life:* SR4 is tested for 6,050 cycles at 3 A, 24 V, DC-13 (p. 1). At 20 stops a day that is about 300 days. G7S-E is rated 2 A DC-13 (p. 2), below the 2.5 A that flows while the brake opens.
- *Affects:* candidate C. It is the main reason not to use it.

**7. With a timer alone, a planned stop drops the load.**
- *Value:* when the robot computer sends "stop", the pulses end within 0.2 ms and the transistors go off after 7 to 13 ms (`topics/FAULTWIRE.md:64`). The brake grips after 24 to 32 ms. So the arm falls free for about 11 to 25 ms.
- *Cure:* pull the clear pin low first. The brake closes while the drive still holds. Send "stop" after 45 ms. That costs one wire per joint and no processor on the board.
- *Type:* our emulator runs and simulation, plus a hand sum. *Confidence:* medium.
- *Affects:* the claim that a relay "cannot do a planned stop" (`topics/VIRTUALJOINT.md:200`).

**8. Ordinary watchdog chips are too slow.**
- *Value:* TPS3431: 57 to 69 ms at its smallest allowed capacitor. TPS3813: about (155 / 15.55 + 1) × 6.25 = 69 ms at its smallest.
- *Source:* [TI SNVSB66A](https://www.ti.com/lit/gpn/TPS3431) p. 4 and 14. [TI TPS3813](https://www.ti.com/lit/gpn/TPS3813) p. 6. *Type:* maker's specification.
- *Confidence:* high for these two. We did not survey all chips.
- *Affects:* the choice of a timer chip over a watchdog chip.

**9. A pulse-fed relay is old practice in hobby machine tools.**
- *Value:* a 2008 post on a machine-control mailing list describes a pump of three diodes and two capacitors that holds a transistor on and so a relay. Its hold time is "a few tens of milliseconds".
- *Source:* [emc-users, 25 April 2008](https://www.mail-archive.com/emc-users@lists.sourceforge.net/msg06758.html). *Type:* user report of a design.
- *For us:* that hold time is too long for the fast path, but fine for the slow relay in candidate B.
- *Confidence:* medium. One designer, no measurements.
- *Affects:* candidate B.

**10. A timer has no motion rules that can stop healthy work.**
- *Value:* 44 of the watcher's 48 false stops in 1,000 simulated hours began with its own motion rule during a pause (`topics/WATCHER.md`). The one false stop in the virtual joint was a motion rule as well (`topics/VIRTUALJOINT.md:170`).
- *Type:* our simulation. *Confidence:* medium for "fewer false stops". The timer's own rate is unknown, and finding 3 shows how it could be bad.
- *Affects:* the choice between watching and a plain timer.

## Cost

**No prices were confirmed.** The web search allowance ran out, and the maker's and dealers' pages we could open list none. Get quotes for the ROBA-switch, SR4 and PNOZ s4 before deciding.

**Hours are the real saving. Estimate**, from our own list for four joints (`studies/stopspec/hours.csv`, likely column):

| Board | Sum | Hours |
|---|---|---:|
| Logic board as designed | – | 445 |
| Timer and own brake drives | less processor 29, latch and delays 32, reset leads 24, angle inputs 20, program 120 | 220 |
| Timer and bought modules | less brake drives 40 | 180 |

The branch board's 162 hours come on top of the first row only. These rows assume the remaining blocks take as long as before.

## What it gives up

- **The motor is not told to let go.** It may push against the closed brake. The cure is a delayed reset transistor. See [against](against.md), finding 1.
- **Wrong orders, drifting orders and a lying sensor.** The pulses go on. Drifting orders also pass our boards.
- **A branch short, or a transistor shorted in the drive.** Only a fuse, contactor or supply switch ends these.
- **Memory.** The brake opens again when pulses return.
- **A quick report of a hidden break.** Our boards' processor also times the pulses. Here only the start test would find a timer stuck at "healthy".
- **Everything, if our drive patch is wrong.** The timer believes the drive. The patch is not cleared for a loaded joint ([safety review](../../topics/PATCHREVIEW.md)).

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| `topics/STOPBOARD.md:312`, `studies/stopspec/parts.py:11` | The timer "restarts on every edge" | One direction per input (TI SCES586E p. 13) |
| `topics/STOPBOARD.md`, limits table, `health_lapse` | 0.17 ms at the low end is safe above a 0.103 ms gap | The gap that counts is between rising edges: 0.17 to 0.21 ms by hand |
| `topics/VIRTUALJOINT.md:12`, `RECOMMENDATION.md:44`, `STATUS.md:142` | "A plain relay" did nearly as well | The code is an ideal timer with no contact delay |
| `topics/VIRTUALJOINT.md:200` | The relay cannot do a planned stop | It can, with one enable wire (finding 7). The simulated one also closed the brake when a stop was ordered (`boards.py:106-108`) |
| `topics/SCHEDULE.md:126` | Nobody has designed a simpler detector | Candidates A and B are a first paper design. Not checked by a circuit simulation |

## Unknown

- The ROBA-switch's input threshold, switch-off delay and answer to a 0.4 ms pulse.
- Whether the brake's real coil current dies as fast as our estimate.
- The release time of the SR4. TE points to product specification 2158002, which we did not open.
- How the simulated timer does on the faults outside the 22, for example a lost battery or a short on the branch.
- Its false-stop rate over long healthy work.
- Prices.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**Card 1. How long is the wait between two rising edges?**
- *Why:* it decides whether our timer value stops healthy joints.
- *Method:* reread the health pin times of the FAULTWIRE healthy runs on x1, and list rising edge to rising edge.
- *By hand:* 133 µs normally, 170 µs at the longest, never over 206.
- *Would change our minds:* anything over 0.34 ms makes the new value too short as well.
- *Load:* light if the times were stored, else heavy. *Priority:* 1.

**Card 2. Repeat the simulated relay honestly.**
- *Why:* the present result has no contact delay, no latch and only 22 faults.
- *Method:* add 0.4, 10 and 20 ms before the coil opens. Run all faults on the 16 machines, and score "motor off" as well.
- *By hand:* 0.4 ms changes almost nothing. 10 ms adds about 46 mm and 20 ms about 92 mm at top speed.
- *Would change our minds:* if 10 ms adds under 10 mm, a bought safety relay alone is good enough.
- *Load:* heavy. *Priority:* 1.

**Card 3. The module and one brake on a bench, no arm, no motor.**
- *Why:* the maker prints no delay for the control input.
- *Method:* record input voltage, coil current and the click of the brake. Find the input threshold. Send one 0.4 ms pulse.
- *By hand:* current gone after 5 to 15 ms. Click 15 ms or more after switch-off.
- *Would change our minds:* a switch-off delay over 5 ms, or a single short pulse that opens the brake.
- *Load:* hardware. *Priority:* 2, once a brake is bought anyway.

**Card 4. Does the charge pump hold a relay driver at 3.3 V?**
- *Why:* candidate B needs a second path that cannot stick.
- *Method:* circuit simulation: three small Schottky diodes, two pump capacitors of 22 nF, 10 nF and 1 MΩ at the gate, driven at 7.5 kHz.
- *By hand:* about 2 × 3.3 − 3 × 0.3 = 5.7 V. After the pulses stop, 5.7 V falls to 1.5 V in 10 ms × ln(5.7 / 1.5) = 13 ms.
- *Would change our minds:* under 4 V at the gate, or a level that stays up with a stuck input.
- *Load:* light. *Priority:* 3.

## Sources opened

| Source | What we read |
|---|---|
| TI SCES586E, March 2024 | p. 1, 3 to 9, 13 to 15: edges, clear pin, pulse length, power-up |
| mayr B.0181002.EN, September 2022 | All six pages: settings, limits, wiring, warnings |
| mayr B.8981.EN | p. 5, 15, 18, 20 to 22: coil, times, contacts, protection |
| mayr product page for the ROBA-switch 24 V | Function and type. No price or threshold there |
| Pilz PNOZ s4, 1001742-EN-05, 2012 | Contact ratings p. 8, times p. 9 |
| Omron G7S-E data sheet | Times and ratings p. 2, weld gap and diode warning p. 4 |
| TE Schrack SR4, 1020 edition | Coil, DC-13 life p. 1, clearances p. 2 |
| TE pages on coil suppression, two | Text only. The time curves are pictures and were not read |
| TI TPS3431 SNVSB66A | Timeout table p. 14, limits p. 4 |
| TI TPS3813 SLVS331J | Timeout p. 6, windows p. 12 |
| emc-users post of 25 April 2008; LinuxCNC forum thread 43400 | Pump circuit; users' suggestions, no measurements |
| Project code and pages | Named in each finding |

**Could not open:** Omron G7SA (site refused or timed out; search text gives 10 ms response, **unverified**), LinuxCNC's manual page for its pulse output, ADI's MAX6746 data sheet. Price searches were not possible, because the shared search allowance was used up.
