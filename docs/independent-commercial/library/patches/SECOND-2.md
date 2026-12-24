# Second look 2 of 3, physics and engineering: the first five changes stand, one of them narrower. The advice on rules 74 and 75 needs a correction

**Desk review, 2026-12-23. Every sum was redone by hand from the source values. Nothing was run, built or measured.** I read the report, its detail pages, the patch, parts of the maker's code and our stored results. I did not read the other second looks.

**Three things matter most:**

1. **The restart danger is larger than the report says.** The drive forgets *every* whole motor turn, not one. Our brake alone may not hold against a motor that chases the lost turns.
2. **"Leave rules 74 and 75 off" is right only for first motor tests.** Off has a price on a loaded joint. Running at 15 kHz removes the timing problem without new code.
3. **"Room for a hot winding" hardly hides anything in our joint.** The 2.2 V and 4.4 V are right for one rule alone. The other rule trips first, at about 1.8 V.

## Verdicts

| Finding | Change | Verdict | Own evidence |
|---|---|---|---|
| 1 | Lock after every start | **Uphold with correction** | Patch tests 2 of the 7 cause flags in RM0440 7.4.28. The error is all whole turns lost: 3 turns = 72° = 0.50 m at the hand. A stop opens the lock but does not restore the position |
| 2 | "Guards not set" is a fault | **Uphold with correction** | All defaults are "off" in the patch. The fault must cover stop wire, health wire, lease and current check only. Our joint gives the drive no force sensor, and rules 74 and 75 are to stay off at first |
| 3 | Timeout in current mode, or never use it | **Uphold.** The free half is enough | `bldc_servo_control.h:1805-1808` names two modes only. The joint image already requires the lease, which covers current mode. Only `first.patch` is open |
| 4 | Leave 74 and 75 off until they run after the voltage write | **Uphold with correction** | Late write is likely: 94 to 165 cycles. Its effect on motion is small. Off is not free. 15 kHz is a second way out |
| 5 | Answer registers in the type asked for | **Uphold** | 1 + 1 + 2 + 16 × 4 = 68 bytes, over 64. One lost drive lets the hand drop about 12 mm before a 32 ms brake grips |
| 6 | Compare all settings at every start | **Uphold** | No checksum exists. Add a free rule: give no joint the address 1 |
| 7, NaN | Stop on NaN | **Uphold, low urgency** | 19.2 V × 50 µs / 9.9 µH = 97 A in one step, so rule 74 trips after about 13 steps. A blind rule 75 is no worse than one that is off |
| 7, room | Start with room 0 | **Not upheld as a gain** | At rest rule 74 acts at 50 A × 0.0351 Ω = 1.8 V, before either figure. At a normal hold, room costs 0.19 V. Room 0 does no harm |
| 7, mode 15 | None, we use mode 10 | Sum upheld | About 2.3 rad/s, see below |
| 8 | Keep the check at 2 times, field weakening off | **Uphold.** The reason is weak here | 1.41 times needs 44.8 V or more on the supply. Our clamp acts at 40.4 to 41.2 V |
| 9 | Reflex can push into the contact | Logic upheld, **no change now** | Our joint has no force input to the drive. A retreat below about 48 A cannot slip a closed brake |
| 10 | Health wire shows mode, not torque | Upheld, **no change now** | The mode list in the patch includes current mode at any current |
| 11 | Emulator hides finding 1 | **Uphold** | `prepare.py:262-266` gives every unknown cause the window-watchdog flag. Fix it before any lock test |
| Design item 7 | Stop wire open until the position is set | **Uphold** | `sb_wires` in `stopboard.c` closes the wire in the same state that releases the reset |

## Details

### Restart: the size of the jump, and why the brake is not enough (finding 1, design item 7)

**Take away: keep the drive off until its position is set. Do not count on the brake to win.**

- One motor turn is 360° / 15 = 24° at the joint. At 0.4 m that is 0.419 rad × 0.4 m = 0.17 m.
- After a reset the drive reports only the part of a turn. With the joint three motor turns from zero, the error is 3 × 24° = 72°, or 0.50 m at the hand.
- Our own emulator run saw exactly three turns ([RESETSTOP](../../topics/RESETSTOP.md), lines 43-46).
- Our setting `servo.fault_position_error` of 0.5 turn does not catch it in our joint image, by source. The maker compares with a planned position that moves gradually, because our orders use the saved acceleration limit (`bldc_servo_position.h:662-688`, `joint/image/chip.py:24`). An order sent with no limits at all jumps, and then the fault should come.
- With our limit of 100 rad/s² at the joint, one lost turn takes about 2 × √(0.419 / 100) = 0.13 s. The hand peaks near 2.6 m/s. This assumes that the motor follows its plan and the brake is open.

**Motor against brake,** at the motor shaft:

| | N·m |
|---|---:|
| Brake, maker's rated value (`joint/outside/data.py`) | 4.0 |
| Brake over 60 °C, 10% less | 3.6 |
| Motor at our 60 A limit, 0.083 × 60, before loss at high current | 5.0 |
| Load, 17.3 / 15, gear friction ignored | 1.15 |

- The motor beats a rated brake at 4.0 / 0.083 = 48 A. If gravity helps, 34 A is enough.
- A brake at +75%, the maker's upper end, would hold: 7.0 N·m.
- So the report's "reserve of about 4 ms" between grip and returning torque is not the real protection. The real protection is that the drive gets no torque order it can obey.
- **Correction:** a stop message alone is not enough. The order must be: stop, set the position, close the stop wire, then motion. The drive accepts a new position while stopped (registers 0x130 and 0x131), and an open stop wire raises no fault while it is stopped. So the change costs only an extra state in the stop board.
- The full robot is partly covered already: the stop board holds the reset until a person starts it ([STOPBOARD](../../topics/STOPBOARD.md), "Power-up and restart"). A bench drive is not.

### The late voltage write (finding 4)

**Take away: likely, but small in motion. It mainly eats margin of rule 75.**

- Step with rules: 4,554 cycles. Deadline: 170 MHz / 20 kHz / 2 = 4,250. Difference: 304. ✔
- Stored gaps between write and end of step: 4,285 − 4,075 = 210, and 3,327 − 3,188 = 139. ✔
- The health wire adds a few port accesses after the write. An extra 94 cycles or more there is unlikely. So I agree with "probably late".
- Without the rules: 3,686 cycles, so always in time. ✔

What 25 µs does in our joint:

| Joint speed | Electrical speed | Turn in 25 µs | False voltage in rule 75 | Share of its limit |
|---|---:|---:|---:|---:|
| 4.7 rad/s, about the peak of our simulated moves (1 rad in 0.4 s) | 1,410 rad/s | 0.035 rad | 4.5 V × 0.035 = 0.16 V | 0.16 / 1.90 = 8% |
| 12 rad/s, design speed | 3,600 rad/s | 0.090 rad | 10.9 V × 0.090 = 0.98 V | 0.98 / 2.20 = 45% |

- The current loop is set to 600 Hz. The delay costs it 360° × 600 × 25 µs = 5.4° of phase. That is small.
- So the harm is a false stop at high speed, not bad control.

**What "off" costs.** In our simulation the current check alone noticed 539 of 960 weak wrong voltages. The worst hand ended 159 mm off its plan. With the voltage rule it was 960 of 960 and 59 mm ([WEAKOUT](../../topics/WEAKOUT.md), result table). An outside watcher gave 66 mm.

**Correction to the change:**

- First motor tests without load: both rules off. Agreed, because they never ran on a real motor.
- Loaded joint: do not leave them off by default. Either move them after the write, or run at 15 kHz.
- At 15 kHz the deadline is 5,667 cycles. The write is at 4,415 at most, so about 1,250 cycles remain.
- The limits were chosen at 15 kHz (`joint/image/settings.py`), and every x1 false-stop run used 15 kHz (WEAKOUT line 143). So 15 kHz is the better tested case.
- Price: current ripple rises by 20 / 15 = 1.33 times and its heating by about 1.8 times. I did not size that heat.
- One warning: the maker's small simulated motor gave fault 75 at 15 kHz ([current](current.md), finding 10). The cause is unknown. Check it first.

### Room for a hot winding (finding 7)

**Take away: the sum is right, the conclusion does not follow.**

- Real winding at 110 °C: 0.024 × (1 + 0.00393 × 85) + 0.0031 = 0.0351 Ω. The drive believes 0.0271 Ω. ✔
- Without room: V × 0.0271 / 0.0351 > 1.7, so V > 2.2 V. ✔
- With room 0.5: 0.386 × V > 1.7, so V > 4.4 V. ✔

Both figures assume that the control loop does not react. Then the current is large: 2.2 V gives 63 A and 4.4 V gives 125 A.

- Rule 74 stops the drive when the current is 50 A away from the order for 12 steps. At rest that needs only 50 × 0.0351 = 1.76 V.
- The current check acts at 120 A, or 4.2 V.
- So rule 74 is first in both cases, and room changes nothing there.

If the loop does react, it holds the current near the order. Then the room is only 0.5 × 0.0271 Ω × 13.9 A = 0.19 V on top of 1.7 V, or 11%.

- Heat itself uses 0.0080 Ω × 13.9 A = 0.11 V at a hold, and 0.48 V at 60 A.
- Our stored run with a winding 100 °C warmer reached 72% of the limit without room and 61% with it (`joint/image/results/hot.json`).
- Either setting works. This assumes that rule 74 is on. With 74 off, the report's point returns.

### Shorted windings (finding 7)

At 2.3 rad/s: 690 electrical rad/s, 1.91 V, impedance √(0.0295² + 0.0068²) = 0.0303 Ω, so 63 A.

- Split: about 61 A along q and 14 A along d. Less 13.9 A of holding order: √(47² + 14²) = 49 A. ✔ for "about 2.3 rad/s".
- We use timeout mode 10, so nothing changes.

### Current check (finding 8)

- √(1² + 1²) = 1.41, and 1.5 / 1.41 = 1.06, so 6% is left. ✔
- Braking current along d starts at 47.8 − 3 = 44.8 V. A full pack is 37.8 V.
- Lowering our load at 12 rad/s returns at most 17.3 × 12 = 208 W. The 1 Ω clamp takes 41² / 1 = 1,681 W.
- So this case needs a failed clamp as well as a pack that takes no charge. It is not a normal state of our joint.
- The better reason for 2 is the overshoot in [CURRENTCHECK](../../topics/CURRENTCHECK.md): at 1.5 times, harsh but healthy work stopped 99 of 200 machines, at 2 times 1.
- That count was made at 15 kHz. False stops at 20 kHz were never counted (same page, line 9). This is one more reason to start at 15 kHz.
- The setting stays at 2. Nothing changes in the build.

### A drive that lets go (findings 5 and 7)

- Moving mass at the joint: 0.18 + 5.69 × 10⁻⁴ × 15² = 0.308 kg·m².
- Fall, friction ignored: 17.3 / 0.308 = 56 rad/s².
- In 32 ms from rest: ½ × 56 × 0.032² = 0.029 rad, or 12 mm at the hand. More if it was already sinking.
- So one mistyped read is a real but bounded event, if the health wire drives the brake. The repair is a few lines, so it is worth doing.

### Current mode (finding 3)

- With `first.patch`, the last current stays. A constant torque does not hold a position.
- Example: the computer dies while asking for 30 A. Torque is 30 × 0.083 × 15 = 37 N·m, less 17 N·m of load. That leaves 20 / 0.308 = 65 rad/s². After 100 ms the hand is 0.13 m further. Friction is ignored and nothing else steps in.
- "Never use current mode without the lease" costs nothing and closes this.

### Settings (findings 2 and 6)

- The two changes overlap. The comparison at start covers a careful computer. The fault covers a careless one. Both are cheap, so I keep both.
- A lost health-wire setting shows itself: no pulse, so the brake stays shut. The lost stop wire, lease and current check are silent.
- A cut save gives address 1. If no joint ever uses 1, the damaged drive obeys nobody and is missing at the start test. This rule is free and works before any checksum exists.
- How often a save is cut is unknown. Our own rule already forbids a reset during a save.

### Reflex (finding 9)

- 0.5 × 100 N = 50 N is the most the default scale can show. ✔
- 50 − 32 = 18 ms and 50 − 24 = 26 ms. ✔ This holds if the brake is ordered at the trip.
- "Fights the brake" matters only above about 48 A. Below that the closed brake simply holds.

## What I could not check

- When the joint image writes its voltage. Nobody logged it. The report's card for it is the right first test.
- What a NaN voltage does to the real outputs.
- The start-up race in finding 10, and how long a restart takes.
- Whether the 15 kHz stop in the maker's motor model would also appear on our motor.
- Ripple heating at 15 kHz on the M8325s.
