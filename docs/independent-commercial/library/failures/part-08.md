# How the watching board fails

*2026-12-23. Reading and hand sums only. Nothing was run, built or measured. Project numbers are our simulation or estimates.*

## Verdict

**Our 97 simulated faults treat the board as serving one joint. On the robot it serves up to four, so its worst failure is dropping all of them at once.** That is not in the list.

- **Covered fairly well:** the board dies, freezes, decides nothing, loses power, has wrong limits, or has one broken wire.
- **Not covered:** eight failures below. The first four matter most.
- **One covered case looks better than the real design.** "Watcher program frozen" keeps the board's pins as they were for ever. The real program starts a second watchdog, which resets the processor after about 5 ms. The pins then let go, and so do the drives, long before the brakes grip. We found this by reading the code. It has not been tested.
- **Cheapest repair:** make that second watchdog slower than the brake, about 70 to 80 ms instead of 5.
- **Dead chips are not the main risk, as far as the one published rate we opened shows.** Program hangs, loose contacts and swapped plugs deserve the work first. That ranking is our judgment.

## Words

- **Watching board:** reads each joint's angle, orders and health wire. It closes the brake, opens the stop wire or resets the drive.
- **Health wire:** the drive toggles it while its control loop runs.
- **Alive timer:** a chip beside the processor. If the processor stops toggling it for 2.25 to 3.75 ms, it closes the brakes.
- **Processor's own watchdog:** a timer inside the processor that restarts it.
- **Hidden:** nobody notices until the broken part is needed.
- **FIT:** failures in 10⁹ hours.

## How it fails today

"Moved" is the hand's distance beyond a healthy stop, middle / worst of 16 machines, one joint, at a random moment. Source: [level 1 table](../../../../independent/commercial/joint/cases/results/level1-confirmation.md). A planned stop was ordered 50 ms after each of these single faults.

| Failure | How it starts | Who notices, how fast | What happens | Simulated? |
|---|---|---|---|---|
| Processor dead, pins let go | Broken supply pin, damage | Stop wire opens, 0.1 to 0.3 ms | Drive lets go before the brake grips. Moved 0 / 14 mm | Yes, "watcher dead" |
| Board loses power | Plug, fuse, converter | At once | Same. Moved 0 / 14 mm | Yes, for one joint |
| Program hangs | Bug, upset, stopped clock | Alive timer, 2.9 to 3.6 ms | Simulated: drive holds for about 45 ms, moved 0 / 1.2 mm. **Real program: see gap 2** | Only the mild form |
| Program runs, decides nothing | Bug, damaged memory | Robot computer's question, up to 1 s | 3 of 16 not stopped. Moved 19 / 219 mm | Yes |
| Limits far too large | Wrong settings | Simulated: nobody. Real program: checksum in at most 27 ms, but not if wrong since power-up | No harm alone | Yes |
| All outputs stuck at "run" | 3.3 V too high, damaged chips | Nobody | An ordered stop is ignored, 16 of 16 | Yes, "stop board stuck at run" |
| Health wire broken | Contact, cable | Health timer, 0.2 ms | Needless stop. Moved 0 / 1.2 mm | Yes, if broken for good |
| Health wire stuck healthy | Short, damaged input | 96 ms, only because a stop was ordered | No harm alone | Yes |
| Stop wire broken | Contact, cable | 0.3 ms | Drive lets go early. Moved 0 / 14 mm | Yes |
| Reset lead broken | Contact, cable | Simulated: nobody. Design: the lead's voltage shows it at once | No harm alone | Yes |
| Angle reading frozen or dead | Chip, magnet, cable | Dead: 3 to 4 ms. Frozen: 6 of 16 noticed | Dead: needless stop. Frozen: hidden while the joint rests | Yes |
| Brake switch stuck on | Overload, shorted transistor | Plus side 34 ms. Minus side 6 of 16 noticed | Slow brake. Minus side moved 16 / 102 mm | Yes |
| Motion rules off because orders cannot be read | Another number format | Nobody | "Off its path" and "too fast" stop working | **No.** See [code review, bug 4](../code-studies/boardfirmware.md) |
| Crystal stops | Crack, solder joint | Unknown. The program never switches on the clock monitor (code reading) | Unverified | **No** |
| Clock counter goes round | 71.6 minutes of running | Not needed | Handled by the program (code reading) | Not needed |

**A warning on two rows of the 97.** "Output stage ignores off" is planted with strength zero, so it never happens ([fault list review](../code-joint/faults.md), bug 1). The board's reset and supply cut are therefore tested less than the list suggests.

## What the list misses, ranked

Harm and likelihood are **our judgment**, 1 to 5. No field data for such a board was found. We searched for failure rates of its chips and for connector faults, not for every part.

| Rank | Failure | Harm | Likelihood | Product |
|---:|---|---:|---:|---:|
| 1 | One board drops all its joints | 5 | 3 | 15 |
| 2 | Program hang, and its own watchdog lets the joints go | 4 | 3 | 12 |
| 3 | Plugs of two joints swapped | 4 | 3 | 12 |
| 4 | Contact that opens for a moment | 3 | 4 | 12 |
| 5 | Too much voltage reaches the whole board | 5 | 2 | 10 |
| 6 | The 45 ms delay has become short | 4 | 2 | 8 |
| 7 | Board hears nothing on the bus | 2 | 3 | 6 |
| 8 | Its bus chip blocks the bus | 5 | 1 | 5 |

### Hand sums used below

Heavy joint, arm level, load pulling down, friction ignored.

- Inertia at the joint: 0.18 + 5.69e-4 × 15² = 0.308 kg·m².
- Fall: 17.28 / 0.308 = 56 rad/s², or 22.4 m/s² at the hand (0.4 m).
- Brake: 4 × 15 = 60 N·m. Slowing down: (60 − 17.3) / 0.308 = 139 rad/s².
- Hand distance after `t` of free fall: 0.4 × (½ × 56 × t² + (56 × t)² / (2 × 139)).
- **Check:** 24 to 32 ms free gives 9 to 16 mm. The simulated worst for "watcher dead" is 14 mm.

### 1. One board drops all its joints

- **Start:** lost supply, a dead processor, or any fault below that ends the same way.
- **Notice:** at once, by the timer chips. Noticing does not help: every drive lets go together, and the brakes need 24 to 32 ms.
- **Robot:** the closest runs are the supply cuts in [ROBOTSTOP](../../topics/ROBOTSTOP.md). With a foot in the air, 5 of 39 robots fell with one joint cut, 9 of 39 with a leg split in two, 23 of 39 with a whole limb. In those runs the healthy drives held until their brakes gripped. Here they do not, so it may be worse.
- **Published parallel:** all generator controllers of the Boeing 787 could shut down together from one shared counter overflow after 248 days ([FAA rule 2018-22152](https://www.govinfo.gov/content/pkg/FR-2018-10-16/html/2018-22152.htm)). Copies of one program are not independent.
- **Proposed fault:** `board power_lost` for 1, 2, 3 and 6 joints of one limb, at the same instant, on the stepping robot. Every drive goes limp at once. Brakes grip after 24 to 32 ms.
- **Expected:** 9 to 16 mm per level heavy joint. Falls with a foot in the air: about 9 of 39 for half a leg, about 23 of 39 for a whole leg.
- **Would change our minds:** no more falls with three joints than with one. Then sharing a board is harmless.
- **Design answer:** one board per half leg at most. Keep each drive's hold for 45 ms without the board, if a safe way exists.

### 2. Program hang, and its own watchdog lets the joints go

- **Start:** the program stops in a loop or in its fault handler.
- **What the code does:** `board_g474.c` line 126 starts the processor's own watchdog. By hand it acts after 4.8 to 5.6 ms (clock 29.5 to 34 kHz, [watching](../stopboards/watching.md) finding 27).
- **What the chip does then:** this watchdog causes a system reset (ST RM0440, p. 270). The pins become floating inputs (ST DS12288, p. 56). With pull-downs, as the design intends, that means "drive in reset". The restarted program also sets them to "stop".
- **What the design wants:** pins held, so that the drives hold their load for about 45 ms.
- **What our model does:** `processor_frozen` keeps the last orders for ever, in [`boards.py`](../../../../independent/commercial/joint/outside/boards.py) and in the firmware study's `board.py`. Neither has this watchdog.
- **Notice:** alive timer after 2.25 to 3.75 ms. The brakes grip at 26.5 to 35.7 ms.
- **Expected by hand:** free for 21 to 31 ms. From rest **7 to 15 mm per joint, on all joints of the board**, against 1.2 mm in the table. At 6 rad/s downwards, with the brake alone stopping the arm in both cases, 27 to 45 mm more than with a drive that holds.
- **Proposed fault:** `processor_frozen`, then all pins released 4.8 to 5.6 ms after the last step.
- **Would change our minds:** under 3 mm from rest, or a circuit that holds the permit through a processor reset.
- **Repair:** 600 counts instead of 41 give 71 to 81 ms. That is later than the slowest chain, 3.75 + 56 + 5.3 = 65 ms. The alive timer stays the fast one.
- **Confidence:** high for the code and the reset. Medium for the circuit, which is not drawn.
- **Affects:** STOPBOARD (stop rule 5), BOARDFIRMWARE, VIRTUALJOINT.

### 3. Plugs of two joints swapped

- **Start:** assembly or repair. The plugs of neighbouring joints are alike.
- **Published:** the FAA reported cross-wired fire extinguisher plugs on DC-8 aircraft, which would have served the wrong engine. It proposed repeated electrical tests, labels and lanyards ([docket FAA-2005-20135](https://www.govinfo.gov/content/pkg/FR-2005-01-28/html/05-1588.htm)).
- **Notice:** with both brakes open or both closed, everything looks normal. Opening one brake at a time could show it, if the start test checks *which* joint became free.
- **Arm:** brake plugs of A and B swapped, then drive A freezes. The board closes B's brake. A falls.
- **Time by hand:** reset at 3.2 ms. "Still turning" 9 ms later cuts the branch at about 12.5 ms. The cut brakes every joint, so A's brake grips at 37 to 45 ms.
- **Expected:** **22 to 32 mm at A**, against 9 to 16 mm with correct plugs. B stops for nothing.
- **Without the supply cut the arm falls to its end stop.** So the smaller board proposed in the library needs this check even more.
- **Proposed fault:** in the three-joint run, exchange the brake outputs of two joints before the start. Then freeze one drive. Repeat with health wires and with reset leads.
- **Would change our minds:** the start test finds all three swaps.
- **Design answer:** different plugs or cable lengths, and a start test that moves one joint at a time.
- **Worse case:** [part 4](part-04.md) plays a planned stop of A alone and gets 94 to 120 mm by hand. If A and B sit on two boards, the arm falls to its end.

### 4. Contact that opens for a moment

- **Start:** vibration, wear, a plug not fully latched.
- **Published:** a car maker's study says a half-latched plug can pass the factory test, come loose later, and cause faults that are hard to repeat ([Du and others, 2017, p. 1](https://papers.phmsociety.org/index.php/phmconf/article/download/2190/1185)). **We found no open source with measured gap lengths.**
- **Notice:** the health timer, after 0.17 to 0.29 ms.
- **Joint:** a needless stop that only a person can end. The log shows a healthy wire afterwards.
- **Robot:** a false alarm without a supply cut felled 1 of 36 stepping robots. The harm comes from how often it happens.
- **Proposed fault:** the health wire opens for 0.05, 0.1, 0.3, 1 and 10 ms, then recovers. Same for the angle, stop and button wires.
- **Expected by hand:** the longest healthy wait between useful edges is up to 0.206 ms ([stop board report](../stopboards/REPORT.md), finding 3). Today's timer has no room left. With the proposed 0.5 ms timer (0.44 at least), gaps up to 0.44 − 0.206 = **0.23 ms pass**. Those of 1 ms and more stop the joint, moved under 2 mm.
- **Would change our minds:** the brake ever opens again by itself.
- **Design answer:** the 0.5 ms timer, latched plugs, and a counter of short gaps in the log.

### 5. Too much voltage reaches the whole board

- **Start:** battery voltage on an angle wire, or a 3.3 V converter that runs away.
- **Published:** TI warns that a converter fault can exceed the rating of the very chip that watches it, and can damage the processor too ([SNVAA92](https://www.ti.com/document-viewer/lit/html/SNVAA92/GUID-7C4F9D3D-475A-4F22-8FCD-E08332251195)).
- **Size:** 37.8 V against chip limits of 4.0 to 6.5 V. No protection is listed on the angle wire ([watching](../stopboards/watching.md), finding 4).
- **Notice and result:** two outcomes, and nobody can say which. Pins let go: failure 1. Pins stay high: "stop board stuck at run", which nobody notices.
- **Proposed fault:** all four angle inputs die together, then draw one of two endings by lot: everything released, or every output held at "run". Follow with a frozen drive after 50 ms.
- **Expected:** released: 9 to 16 mm on every joint. Held: the frozen drive's own watchdog lets go and **the arm falls**, as in "frozen, stop board stuck at run", 16 of 16.
- **Would change our minds:** a drawn input circuit that keeps the pin under 4.0 V at 42 V on the wire.
- **Design answer:** a series resistor and clamp on every wire that leaves the board. Test the rail's fuse and clamp.

### 6. The 45 ms delay has become short

- **Start:** a leaking or cracked capacitor in the delay between brake and reset.
- **Published:** NASA work says a cracked ceramic capacitor can fail after months or years, as a short or as an intermittent fault ([Teverovsky, p. 1](https://nepp.nasa.gov/files/24612/MLCCs%20Vabs%20DMR%20Teverovsky%202C_n181.pdf)).
- **Notice:** nobody while running. The start test checks the *order* of the steps. It must also check the *time*.
- **Proposed fault:** delay of 0, 5, 15 and 30 ms instead of 45, then a frozen board with its pins held.
- **Expected, brake gripping 28 ms after the order:** free for 28, 23, 13 and 0 ms. That is 12, 8, 3 and 0 mm.
- **Would change our minds:** the start test already refuses a delay under 34 ms.

### 7. Board hears nothing on the bus

- **Start:** the bus chip's receiver, a pin, a plug, or a bus controller that shut itself off. The program never switches it on again.
- **Published:** TI estimates 45% of this chip family's internal failures as receiver failures and 45% as transmitter failures ([SLLA502A](https://www.ti.com/lit/pdf/slla502), p. 4).
- **Our model is too kind.** `bus_deaf` exists in `boards.py`, but it is not among the 97, and it hides only the answers. A deaf chip hears no orders either.
- **Notice, by code reading:** without orders the program does not expect answers. If the board hears no other bus, "drive silent" (about 8 to 12 ms) usually does not start. "Robot computer silent" does, after 100 ms. The path check ends after 20 ms.
- **Proposed fault:** drop orders *and* answers on one bus. Add wrong orders of 0.2 rad 30 ms later.
- **Expected:** stop at about 100 ms. The wrong orders go unseen for the last 70 ms.
- **Would change our minds:** notice within 12 ms on every machine.
- **Design answer:** no orders *and* no answers for 10 ms should close the brakes. Check this against the false stops from late orders.

### 8. Its bus chip blocks the bus

- **Start:** the chip's output stage sticks on. TI's estimate is 5% of internal failures (same page).
- **Size:** the chip is rated 12 FIT in all, 4 of them internal (p. 3, SOIC package, maker's estimate). So 5% × 4 = 0.2 FIT per chip.
- **Robot:** every drive on that bus loses its orders. The permission ends after about 18.5 ms and all joints of the limb let go.
- **Notice:** the health wires go quiet at 18.5 ms. The brakes grip at 43 to 51 ms.
- **Proposed fault:** "robot computer silent" on all six joints of one bus at once.
- **Expected:** per joint as today's "robot computer silent", 115 to 148 mm of total travel at top speed. On the robot like a lost limb.
- **Would change our minds:** a listener that cannot drive the bus. Then this case is gone.

## Findings to carry over

| Claim | Evidence | Confidence | File |
|---|---|---|---|
| The processor's own watchdog undercuts the 45 ms hold | Code reading; ST RM0440 p. 270, DS12288 p. 56 | High for code, medium for effect | STOPBOARD, BOARDFIRMWARE, `boards.py` |
| `bus_deaf`, `noisy_cable` and `button` can be planted but are not in the 97 | Code reading, `boards.py`, `faults.py` | High | `faults.py` |
| `bus_deaf` hides answers only | Code reading | High | `boards.py` |
| Three bus chips on eight boards: 24 × 12 = 288 FIT, or 0.00014 failures in 500 h | Maker's estimate, our sum; eight boards is a guess | Medium | FAULTTREE |

## Order of work

All cards are simulated faults. None was run. Method, hand result and what would change our minds are in each section above.

| Card | Question it answers | Load | Priority |
|---|---|---|---:|
| Gap 2, frozen with the real watchdog | Is the hold real? | light | 1 |
| Gap 3, swapped plugs | Does the start test find it? | light | 1 |
| Gap 1, several joints at once on the stepping robot | How many joints may share a board? | heavy | 1 |
| Gap 4, short gaps | Which timer value? | light | 2 |
| Gap 7, really deaf | How long is the board blind? | light | 2 |
| Gaps 5, 6 and 8 | Do they add anything new? | light | 3 |

## What this does not show

- **No failure rates for the whole board.** One chip's estimate is not a board.
- **The circuit is not drawn.** Pull-downs, clamps and the delay circuit are assumed from our pages.
- **Hand sums ignore** gear friction, play and the brake's gradual grip.
- **Not opened:** a measured study of contact gaps (the server refused), and the trial testimony behind [Koopman's slides](https://docenti.ing.unipi.it/~a008669/didattica/FMSS/koopman14_toyota_ua_slides.pdf). Slide 45 reports a car watchdog fed by a timer routine, which missed dead tasks. Our program feeds its timers from the main loop, and "watcher decides nothing" covers that kind of failure.
