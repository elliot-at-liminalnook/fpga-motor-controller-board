# Review of part 10: battery, connectors and cables

**Part 10's main point holds: no supply or wire fault in our list flickers, and "battery lost" leaves the stop board powered. But it ranks only flickering power plugs. Flickering signal wires are missing, and by code reading a stop wire open for about 0.1 ms can drop a loaded joint and cut its branch.**

Written 2026-12-23. Code reading and hand sums only. Nothing was run, built or measured. Robot numbers are our simulation or estimates.

## Corrections to part 10

| Part 10 says | What the files show | Matters? |
|---|---|---|
| A broken reset lead is noticed "only at the next start" | The design notices it at once: a good lead sits at 86 to 93% of 3.3 V ([STOPBOARD](../../topics/STOPBOARD.md), "Reset lead"). The simulated case plants the break at the drive, where the board's reading cannot see it (`play.py`, `reset_broken`). `boards.py` has a second fault, `reset_open`, that the board does see. No case uses it | **Yes.** The case list hides a working safeguard |
| "No main fuse is drawn", so a short before the branch switch burns wires | A branch fuse is drawn between contactor and switch (STOPBOARD, "The two boards"). A short after that fuse blows it. The board is fed from the same point, so it loses power too. Only a short *before* the branch fuse is unprotected | Yes. The main fuse is still needed |
| Minus wire breaks: health timer notices, 7 ms at rest | The board also reads the drive's 3.3 V lead and closes the brake above 3.6 V (`walk.py`, `rules`). A ground shift of 0.3 V is enough: 1.2 mF × 0.3 V / 0.32 A = 1.1 ms, plus up to 0.5 ms for the next reading. This assumes the input can read above 3.3 V, which is not designed | Yes, the processor comes first |
| Above "about 1.9 V" the health wire never looks low | 1.9 V is the chip's *rising* limit. It falls at 0.89 to 1.20 V. Through 100 Ω and 1 kΩ that is a shift of 0.98 to 1.32 V, or 3.7 to 5 ms at rest | Small |
| Minus wire, version A, is a steady state | Only for light loads. At most 37.8 V / 10 Ω = 3.8 A can flow, and that is 143 W in the 10 Ω part. It is meant to burn open. The drive's ground then floats towards battery plus, and its signal pins see the difference. Expect a ruined drive, with too little current left to push | Yes |
| Contact at 0.5 Ω makes the drive fault while braking | Earlier on paper. At 650 W with the branch at 40.8 V, the 45.8 V check in the limits table is reached at 5.0 V / 14.2 A = 0.35 Ω. The "2.5 V gap" rule is reached at 2.5 / 15.0 = 0.17 Ω. Neither has been run with a bad contact | Yes, for the values to try |
| Dead clamp: "13 of 16 stopped" | The other 3 showed no effect. None was left unstopped | Wording |
| Reclosing trips the switch after 1.6 ms at 300 W | Right for a 140 A switch, and slightly late: the load's own 10 A adds to the surge, giving about 1.5 ms. For 180 A it is about 1.9 ms | Small |
| Return of the pack: "expected 0 mm" | The simulation cannot test this. "A drive that was reset stays off" (`image/level1.py`, header). `boards.py` does not clear its run latch when power fails. Zero would come from the model, not the design | **Yes** |
| `lead_ohm` "exists already" | It is set once at the start, in two places: the supply and the drive. A step or a slow rise needs new code in both | Yes, for the cost |

**Checked and right:** the free-fall and brake sums (13, 147 and 122 mm), the 1.6 J, the 22 A per volt, the 74 W contact, and the constant 24 V rail.

**Sources spot-checked:** the Sky Mantis report supports 7.5 kg, 13 min 27 s, 75%, 12 pins and one minute of fluctuation. The Yuneec report supports three flickers and a loose battery as the maker's probable cause. The Sandia abstract supports 2,341 to 45,238 cycles. TI's 2.5 V limit is in table 16-1. The other sources were not reopened.

## "Who notices", against the board's rules

- **Battery lost:** in the row we opened, the 20 V branch rule noticed it, not the power watcher chip. That chip is not simulated and has no trip voltage on paper.
- **The 20 V rule acts on one reading.** So do the brake current, reset lead and 3.3 V rules. One bad contact for one reading stops the joint for good.
- **Contact resistance:** "nobody" is right for the simulation. On paper the 2.5 V gap rule exists, for braking only.
- **Healthy joints losing power:** a one-joint run cannot show it. The neighbour is a lump of watts there. Use two joints.

## Failures part 10 missed

### 1. A signal wire flickers

A robot could stop, or drop a joint, with every part healthy but one contact. Part 10's own fretting source is about small signal contacts, not power plugs.

| Wire opens for longer than | What the rules do | Result by code reading |
|---|---|---|
| Stop wire: two control steps, at most 0.14 ms | The drive switches off and stays off until it gets a stop and a new order (`0003-stop-input.patch`) | Brake closes, drive is reset. **The joint falls until the brake grips, about 13 mm from rest.** If it still moves 9 ms after the reset, the branch is cut |
| Health wire: 0.17 to 0.29 ms | Health timer closes the brake | Joint held, then stopped. No fall expected while the drive still answers on the bus that it is running |
| Reset lead: one reading, every 0.5 ms | Brake closes | Stop, no fall expected |
| Joint angle wire: 3.5 ms | Brake closes, reset 45 ms later | Stop |
| Brake wire: one reading | Brake closes | Stop |
| Bus: 8 ms | Brake closes | Stop. See [part 11](part-11.md) |

- **Evidence:** code reading. **Confidence:** high for the rules, none for how often contacts flicker.
- **Trade-off:** waiting longer on the stop wire avoids false drops, but delays a real stop by the same time.

### 2. The battery and the board die together

One cause, two faults we only ever plant apart. By the design, a board without power closes the brake, resets the drive and cuts the supply at once. The load is then free for 24 to 32 ms.

### 3. The pack returns before the branch switch has opened

Part 10 tries returns from 50 ms on. The capacitors reach 20 V after about 21 ms at 60 W, and the timer chain needs another 37 to 61 ms to open the switch. A return in between meets empty capacitors with the switch closed. By hand, a 17.8 V gap × 22 A per volt = 390 A, above every trip setting. Other branches share the pack's resistance, so this is an upper value. The pack contact carries it.

### 4. The stop board's own minus wire breaks

It is not in STOPBOARD's wire list. Two held brakes take 13.4 W, or 0.35 A. Through two 10 Ω lead grounds that is a 1.8 V shift, above the 0.98 V where reset is no longer sure. The 3.3 V reading then drops to about 1.5 V, so the brakes should close within 0.5 ms and the shift should shrink. **Probably safe, but only by hand.** Add the wire to the list.

## Final short list worth simulating

| # | Case | How to plant it | Expected by hand | Would change our minds | Load |
|---:|---|---|---|---|---|
| 1 | **Stop, health and reset wires flicker** for 0.05, 0.1, 0.2, 0.5, 1, 3 and 10 ms | `stop_broken`, `health_broken` and the board's `reset_open`, each with an end time | Stop wire: 13 mm from rest for any opening past 0.14 ms. Health wire: no effect under 0.17 ms, a stop above 0.29 ms, no fall at any length | A fall from a health flicker, or no fall from the stop wire | Light |
| 2 | **Drive's power plug flickers,** two joints on the branch | `lead_cut` with an end time: 0.3, 1, 1.5, 2, 3 and 10 ms, at rest, 300 W and 956 W. Add lead inductance before believing any peak | Trip from 1.5 to 1.9 ms at 300 W. None at rest | No trip at 3 ms and 300 W, or a trip at rest | Light |
| 3 | **Battery and board die together** | `battery_lost` with `power_lost`. Again with `minus_stuck_on` for a slowly dying coil. Then a real power watcher at 20, 22 and 24 V | From rest 13 mm, and 147 mm with the slow coil | Over 25 mm with the watcher working | Light |
| 4 | **A cable with several wires breaks** | Part 10's card 5. Use `reset_open` too, so the board can see it | 13 mm from rest, 122 mm moving down at 4.7 rad/s | Any joint not stopped | Light |
| 5 | **Contact resistance** 0.05, 0.1, 0.2, 0.35 and 0.5 Ω, fixed for the whole run | Same value in supply and drive. Add the 2.5 V gap rule | Gap rule from 0.17 Ω in hard braking. Nothing at rest | Missed at 0.35 Ω | Light |

- **Every case needs healthy runs beside it,** to count false stops. A power watcher at 28 V, as part 10 proposes, would stop healthy robots: our design accepts 24.8 V as empty and sagging. Even 24 V leaves only 0.8 V.
- **Order:** 1, 3 and 4 use faults that exist. 2 needs little more. 5 needs a small change.
- **Scoring:** `play.py` counts `lead_cut` and `battery_lost` as ending the drive's output. Check that for a wire that comes back.

**Leave out of the simulator:**

- **Weak cells:** a BMS that opens is case 3. The missing number is the whole robot's current.
- **Pack return:** first model a drive restart and a latch that forgets.
- **Minus wires, short before the fuse, swapped plus and minus:** drawing and checklist work.
- **Burning cell:** a battery requirement.

## Change on paper now

1. Decide how long the stop wire must be open before the drive obeys. Write down the cost of each choice.
2. Give the power watcher a trip voltage below 24.8 V, with its tolerance.
3. Add the board's own plus and minus wires to STOPBOARD's list.
4. Add the main fuse. Part 10 and [fuses](../battery/fuses.md) agree.

## What this review does not cover

- **How often** any contact flickers. We did not search for new rates.
- **Damage from voltage spikes.** Wire inductance is unknown.
- **A drive that loses its logic supply and restarts.** The maker's code faults below 4.0 V (`bldc_servo_control.h:1790`). At what voltage the real chip resets first was not checked.
- **Part 10's claims about BMS currents, plug ratings and the jumping robot.** Not rechecked.
