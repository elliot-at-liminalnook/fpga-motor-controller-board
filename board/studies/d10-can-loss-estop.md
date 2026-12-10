# Owner decision d10: losing the CAN cable, the stop line and the watchdog

Study for the owner, 2026-12-10. Nothing in the project was changed, and nothing was run: everything below comes
from the files named, the unmerged lesson 21 and 22 branches (read with `git show`), and the makers' datasheets
already in `docs/datasheets` (page numbers are the printed ones).

## The question in one sentence

When the CAN cable is lost, or the stop line or the watchdog cuts the bridges, should the motors coast at once or
brake first, and what must happen before they can run again?

## Terms used here

- **Coast**: every MOSFET off. The motor spins down by its own friction and load. Nothing holds it.
- **Brake**: the FPGA keeps the bridge switching and asks for current *against* the way the motor turns, so it
  slows. Today that is 10 A (`I_BRAKE = 1986`, Q15 of 165 A, `fpga/dual/rtl/channel_core.v` line 41).
- **Heartbeat**: a CAN message the host must send at least every 10 ms. If it stops, the FPGA counts the link as
  lost (`TIMEOUT = 200` PWM periods of 50 us, `fpga/trial/rtl/safety.v`).
- **Stop line**: a wire in the CAN cable. Held high by the far end, it means "run". It crosses the isolator upside
  down, so a cable pulled out, a dead far end or a broken wire all read "stop" (`board/dual/circuit.py`, block 7).
- **Watchdog**: a timer chip (SN74LVC1G123) that the FPGA must keep resetting. If it is not reset for 1.0 to
  1.1 ms, it says "stop" (`circuit.py`, "the board's own"; SN74LVC1G123 SCES586E p7, 1 to 1.1 ms with 10 kohm and
  0.1 uF).
- **SYS_OK**: one net, "watchdog fed AND stop line says run AND 3.3 V rail good". It is the B input of each
  channel's last enable gate, so it switches both gate drivers' ENABLE pins off directly (`circuit.py` line 366,
  383 to 391). Since decision 41 a it also reaches the FPGA pin `sys_ok` (J1 pin 18) through 1 kohm. **The FPGA
  does not read that pin yet** (no `sys_ok` in `fpga/dual/rtl`; FMEA H21 and H23).
- **Trip gates**: six AND gates per channel between the FPGA's six switch commands and the gate driver. Today
  their other input is the overcurrent/over-voltage latch's TRIP_OK (`circuit.py` lines 306 to 312).
- **Base speed**: the speed where the motor's own voltage reaches what the bridge can make. Above it the FPGA
  uses **field weakening** (current against the magnets) to go faster (lesson 15, lesson 21 "Terms").

## What the board does today

| Event | What happens in hardware | What the FPGA does | Source |
|---|---|---|---|
| CAN cable pulled out, or its 5 V lost | The far side loses power, both isolator outputs go to "stop", RUN is under 0.8 V in 0.32 us, SYS_OK falls, ENABLE falls on both channels. The gate driver turns off within tSLEEP, "1 ms" at most | Does not know (no `sys_ok` logic). 10 ms later the heartbeat is missed, it sets `fault_link` and goes to its brake/ramp state, but the bridge is already off. With field weakening set, the wound-up loop can hold `fast` high, and then that state never ends and `fpga_en` stays high (audit findings 3 and 7) | `sim/18_can/README.md` "cable pulled out"; DRV8353 SLVSDY6A p12 (tSLEEP 1 ms max); `safety.v` |
| Stop wire driven low | RUN under 0.8 V in 0.24 us, then as above | Does not know | lesson 18 |
| Host silent, cable still powered (software hang, broken CANH/CANL wire) | Nothing | 10.2 ms after the last heartbeat: link lost. Above base speed it brakes at 10 A until field weakening lets go, then ramps the current to zero (0.30 A per period, about 10 ms from 60 A; at most 100 ms) and switches off. `fault_link` is latched; 'clear faults' then 'run' is needed | lesson 21 part 4 (all PASS: 10.2 ms vs 10.0 ms; 15,490 to 12,380 rpm in 73 ms vs 72 ms by hand; bus 50.83 V); `safety.v` |
| FPGA stops (hung, clock lost) | Kicks stop, watchdog says stop after 1.0 to 1.1 ms, then ENABLE as above: 1.94 ms to gates off in lesson 21 | Nothing (it is the thing that failed) | lesson 21 part 3; lesson 14 (watchdog 0.94 ms with the rig's ENABLE delay at zero) |
| **Stop line, watchdog or cable comes back** | ENABLE rises; the gate driver wakes within 1 ms (tWAKE, p12) | Stop line or watchdog: was still "running" with its current loop wound up against a dead bridge. Cable: the same only while the FPGA has not yet reached OFF (before the 10 ms time-out and its ramp, or at any time while `fast` holds the ramp: audit finding 7); once in OFF, `fault_link` keeps it off | lesson 21 part 3: **the bridge starts by itself and trips at 83 to 84 A, 51 to 73 us later (three FAIL lines: stop line at speed, stop line with the rotor still, watchdog line)**. A re-plugged cable was not simulated; audit 2026-12-10 findings 0 and 7 |

Two things follow.

1. **On a pulled cable the motors coast at once; the 10 A brake never acts.** The brake only acts when the host
   goes silent but the cable keeps its 5 V. That is the reverse of what decision 31 e / 36 b say ("a lost CAN link
   is seen by the FPGA (10 ms) and it ramps down"), and has been waiting for the owner's word since 2026-12-09
   (`features.md`, block 7 cost paragraph; `decisions.md`, 38).
2. **Releasing a stop restarts the motor without a new command, with a full-voltage hit.** This is the item
   `FPGA_MUST["sys_ok"]` in `circuit.py`.

## Why it matters (plain words)

- An emergency stop that restarts the machine on its own when released is the most dangerous kind: the person
  who pressed it expects the machine to stay stopped. (This is the usual expectation for an emergency stop; no
  machine-safety standard was read for this study, so none is cited.)
- On each such restart the twelve MOSFETs take a pulse until the 80 A trip acts, 83 to 84 A at its peak in
  lesson 21 part 3, and the motor jerks (audit finding 7: up to about 2.4 N m at standstill).
- On a cable loss the choice between coasting and braking decides how a fast load spins down and what the bus
  sees. Neither choice holds a joint still: the board has no holding brake (`features.md`, cut 5: holding brake
  and brake resistor off the board). A braked arm also falls once the brake ends.

## Decision 1: what to do when the CAN cable is lost

### Option 1A. Coast at once, by hardware (what is drawn today)

- **Numbers.** RUN is low 0.32 us after the cable leaves (lesson 18); the gates are off up to the gate driver's
  tSLEEP later, at most 1 ms (p12). With the battery connected, both channels at top speed (15,480 rpm, 30 A of field weakening): the
  MOSFETs' diodes push about 12.7 A back into the battery and the bus sits at 51.04 V (lesson 21 part 3, PASS).
  With the battery's lead also open (a second fault) the bus rises to the motor's own voltage less two diode drops:
  55.0 V at that speed (lesson 21 part 2), 60.3 V (the trip) at 16,650 rpm, 64.4 V (surge diode starts) at
  17,770 rpm (lesson 21, "the rule"; 3.70 mV per rpm for the D5065).
- **Cost.** None. It is drawn and simulated (`sim/18_can`, 21 lines pass).
- **Board area.** None more.
- **What it needs.** The speed ceiling already listed in `FPGA_MUST["back_emf_line_peak_V"]` (58 V, 15,660 rpm for
  the D5065), so that a cut at any speed cannot lift the bus past the surge diode (lesson 21 finding 1, proposal A).
- **Blocks / unblocks.** Unblocks: nothing to redraw; lesson 18's proof stands. Blocks: no braking on a cable
  pull, ever. A load above base speed sheds its energy into the battery through the diodes, not under control.

### Option 1B. Brake first, then cut (the owner's original choice of 2026-11-28, decision 31 e)

The hardware cut on "far side lost" would have to be **delayed** while the FPGA brakes, and the FPGA told at once.

- **Numbers.** Lesson 21 part 4: braking at 10 A from 15,490 to 12,380 rpm, then the ramp to zero, took **73 ms**
  from the link being counted lost to the bridge off, with an assumed rotor inertia of 1e-4 kg m2, friction of
  1e-4 N m s/rad and no other load (decision 36 v; `sim/14_closed_loop/sim.cpp`, J and B). A real load's inertia is unknown, so the delay cannot be
  sized from anything we have. The old board's delay was 13 to 18 ms (decision 31 e), far too short for that. A
  delay long enough for any load means a broken cable leaves the bridge switching for that long on the FPGA's word
  alone.
- **A further problem found in this study.** Because the stop line crosses upside down, a dead far side shows as
  **both** STOP_ISO and FAR_LOST high. To delay only the "far side lost" case, the battery side would have to tell
  "stop wire low" (STOP_ISO high, FAR_LOST low: cut at once) from "far side dead" (FAR_LOST high: cut later).
  Between 1.7 and 2.25 V of far-side supply each isolator output is "undetermined" (TI ISO776x SLLSER1H p29,
  note 1, as recorded in `circuit.py` block 7). On a pull, either output may reach its default first. So a pulled
  cable would sometimes cut at once and sometimes brake first: the behaviour is not determined by the design.
- **Cost.** By estimate (not drawn): an RC and Schmitt stage on FAR_LOST, one or two gates, their capacitors, so
  about 4 to 6 parts; FAR_LOST to an FPGA pin (the FPGA otherwise waits 10 ms for the heartbeat), and decision 41 a
  records that channel 1's connector has no free pin without a start-up job, so a pin may not exist. Lesson 18 and
  `check.py` part 7 would have to be redone.
- **Board area.** Roughly 30 to 50 mm2 (estimate from SOT-23-5 parts at 2.9 x 2.8 mm, SN74LVC1G08 SCES217 p1,
  plus 0603 parts), on the battery side near the isolator.
- **Blocks / unblocks.** Unblocks controlled braking on a pulled cable (sometimes). Blocks: the clean "run only if
  the isolator works" rule of decision 40 b; adds a window in which a dead cable does not stop the bridge.

### Option 1C. Keep 1A for the cable, keep the FPGA's brake for a silent host (confirm today's split)

This is 1A plus what the FPGA already does: if the cable keeps its 5 V but the heartbeats stop, the FPGA brakes
(10 A above base speed), ramps down and switches off (lesson 21 part 4, all PASS). Same cost as 1A. It replaces
the words of decision 36 b with what the board actually does.

## Decision 2: what happens when the stop line, the watchdog or the cable comes back

### Option 2A. Restart by itself (today)

Fails lesson 21 part 3 three times (trips at 83 to 84 A within 73 us). Not a real option; listed for completeness.

### Option 2B. The FPGA latches a stop on `sys_ok` low (lesson 21 proposal B; audit findings 0 and 7; FMEA H21, H23; FMEA H13 asks the same for TRIP)

- **What.** In `channel_core.v`: synchronise `sys_ok` through two flip-flops like `nfault` and `trip`. While the
  channel is not OFF and `sys_ok` is low, go **straight to OFF** (not to the brake/ramp state: the bridge is
  already gone) and set a fault bit that only 'clear faults' in OFF clears. In OFF, 'run' needs `sys_ok` high.
  Going to OFF drops `run`, which already clears `awake` (the 1.2 ms wake hold), zeroes the paced current and
  holds the loop's sums, so a later 'run' starts from zero voltage. Also gate `fast` with `sys_ok` (lesson 21
  proposal D gates it with `!t2 && nf2`), so the "too fast to switch off" branch can never hold the state machine
  while the bridge is cut (audit finding 3).
- **Why straight to OFF and not a ramp.** With the bridge off the loop reads zero current and winds up (audit
  finding 7: `vd = -32768, vq = 30747` held for 3 s with 30 A of field weakening). FMEA H13 asks the same for TRIP.
- **Pin pull.** `make_cst.py` gives every input a pull-up; `sys_ok` must have PULL_MODE=DOWN, so an open R158 or
  socket contact reads "stop" (FMEA H23). DOWN is one of the PULL_MODE values `make_cst.py` lists (from Gowin
  UG304 3.5.4), and Gowin DS1103 table 3-16 gives the pin's pull-down current, 400 uA at most.
- **The gate driver's settings.** The DRV8353 resets its registers in sleep mode, which it enters tSLEEP after
  ENABLE falls (SLVSDY6A p53, 8.4.1.1), so every return from a stop must also rewrite them.
  `fpga/dual/DRV8353.md` section 6 (hunks not yet applied) writes them after every rise of the FPGA's own `run`,
  not of ENABLE itself, and its section 7 names this very hole: a SYS_OK cut while `run` stays high leaves the
  driver with reset registers. The latch closes it, because every rise of ENABLE then comes from a fresh 'run'.
- **Numbers.** The FPGA sees `sys_ok` 2 to 3 clocks after SYS_OK falls (27.8 ns each at 36 MHz). Cost: a few
  flip-flops; no board part (the pin and R158 exist).
- **Blocks / unblocks.** Unblocks `FPGA_MUST["sys_ok"]` and lesson 21's three FAIL lines. Cost to the host: after
  any stop, cable bounce or watchdog event, the host must send 'clear faults' then 'run'. A contact bounce shorter
  than 10 ms, which today passes unnoticed by the FPGA, will now stop the channel. That is the safe side.
- **What it cannot tell.** The FPGA sees only SYS_OK, so it cannot say whether the stop wire, the cable, the
  watchdog or the 3.3 V rail caused it (RUN and WDT_OK separately would cost one more pin: decision 41 a).

### Option 2C. A hardware latch on SYS_OK, cleared by the FPGA

A flip-flop (as the trip latch, SN74LVC1G74) set by SYS_OK low, cleared by a pulse from the FPGA. It would keep
the bridge off after a release even if the FPGA logic were wrong.
- **Cost.** 2 to 3 parts and one more FPGA output pin, which the board may not have (decision 41 a). At power-up
  WDT_OK is low, so the latch would always start set and need a clear sequence, as the trip latch does.
- **Still needs 2B.** The FPGA's loop must restart from zero anyway, so this adds to 2B rather than replacing it.

## Decision 3: SYS_OK into the trip gates (lesson 21 proposal B, "better still")

Today SYS_OK reaches the bridge only through ENABLE. The gate driver then takes up to 1 ms to stop (tSLEEP,
SLVSDY6A p12), and lesson 21 assumes it keeps obeying its commands until then. Worse, an ENABLE low pulse of 5 to
40 us is the driver's **fault reset** (tRST, p12; the pin table, p5, says 8 to 40 us), so a brief stop may not stop
the bridge at all and may clear a driver fault instead.

### Option 3A. Leave it (ENABLE only)

Cost none. Stop to gates off: 0 to 1.0 ms; watchdog to gates off 1.94 ms (lesson 21 part 3). A hung FPGA with a
large command is still caught by the 80 A trip (lesson 14: 35 us, 84 A).

### Option 3B. One AND gate per channel: CMD_OK = TRIP_OK AND SYS_OK into the six trip gates' B inputs

- **Numbers.** SN74LVC1G08: 3.6 ns at most at 3.3 V (SCES217 p6). The trip gates: SN74LVC2G08, 4.7 ns at most
  (SCES198 p6). The gate driver passes the command on in 200 ns, typical; no maximum is given (SLVSDY6A p12).
  So commands are off about 0.2 us after SYS_OK falls, against up to 1 ms. The watchdog path becomes about 1.1 ms
  at most (the watchdog's own time) in place of 1.94 ms. The trip path gains one gate delay, a few ns against its 2 us.
- **Cost.** 2 x SN74LVC1G08DBVR and 2 x 100 nF: 4 parts, the same kind as the may-run gate already on the board,
  so no new part type and no new datasheet. ENABLE stays as it is, so the two paths stay independent: the stop
  still acts through ENABLE if the new gate fails, and through the commands if the enable gate fails.
- **Board area.** About 25 mm2 for both channels, by estimate (SOT-23-5 2.9 x 2.8 mm, SCES217 p1, and two
  0603 capacitors), in the trip-gate area of each channel. The layout does not yet hold the audit's 22 parts
  either (`features.md`), so these would go in with them.
- **Blocks / unblocks.** Unblocks a stop that does not depend on the gate driver's sleep timing and cannot turn
  into a fault reset. Needs the lesson 14 netlist, `check.py` and the layout to learn the new net.

### Option 3C. The same, with no new part: rewire the existing enable gate

The enable gate (SN74LVC2G08) would compute CMD_OK = TRIP_OK AND SYS_OK in its first half and EN = FPGA_EN AND
CMD_OK in its second, and CMD_OK would feed the trip gates. Zero parts. **But** one gate output would then carry
both the trip and the stop to both the commands and ENABLE: a single failure of it loses all four, the same kind of
single point FMEA H13 warns about for TRIP_OK. Not recommended for that reason.

## Supporting changes the review files already ask for

These are not separate choices; each makes the chosen behaviour checkable or keeps it from failing silently.
- A pull-down on SYS_OK at each enable gate input, 10 to 47 kohm (FMEA H22's corrected fix; the first fix said 10
  to 100 kohm), so an open U44 output reads "stop". One or two 0603 parts. H22 also asks for 100 kohm pull-downs on
  RUN and WDT_OK.
- `sys_ok` pin pulled DOWN in `make_cst.py`, with a `test_cst.py` case (FMEA H23).
- A start-up self-test (FMEA H24's corrected fix): with both FPGA_EN low, first wait for `sys_ok` high (so RUN is
  known high), stop the kicks and require `sys_ok` to fall about 0.85 to 1.3 ms after the last kick's rising edge
  (bounds to be worked by hand), then return. Catches a dead watchdog and a stuck-high may-run gate; an open R158
  only with the pin's pull-down above.
- Report the `sys_ok` latch as its own status bit, so the host can tell it from `fault_link`.
- Starting into a turning motor still trips within 60 us (lesson 21 finding 3). After a pulled cable the motor
  coasts, so a quick re-plug, 'clear faults' and 'run' meets exactly that case. Until lesson 21 proposal C is
  tried, the FPGA (or at least the host) should refuse 'run' while the encoder says the rotor is turning. This is
  this study's proposal; it is not tried.

## Recommendation

**1C + 2B + 3B, with the supporting changes.**

- **1C (coast at once on a pulled cable; the FPGA brakes only for a silent host).** The hardware cut is the one
  stop that works when nothing else does, and lesson 18 proved it in every corner of the isolator's undetermined
  band. Braking first (1B) needs a delay that cannot be sized without knowing the load (73 ms for a bare motor),
  needs a pin the board may not have, and the isolator would make it happen only some of the time. With the
  battery connected, coasting from top speed puts the bus at 51 V (lesson 21). The one case where coasting harms
  the board, a cut above about 16,650 rpm with the battery's lead open, is closed by the speed ceiling that is
  already a FPGA_MUST item, and it needs doing for the trip anyway. `decisions.md` 36 b should be reworded to say
  what the board does.
- **2B (latch in the FPGA, straight to OFF).** It is the only option that fixes the self-restart, it costs no
  board part, and the reviews ask for it (audit 0 and 7, FMEA H21, H23, lesson 21 B; FMEA H13 the same for TRIP). 2C adds parts and a
  pin for protection against a bug that the checks below are meant to catch.
- **3B (one AND gate per channel).** Four small parts of a kind already on the board buy a stop that does not
  depend on the gate driver's 1 ms sleep, and close the trap where a short stop resets driver faults instead of
  stopping. Keeping it separate from the enable gate (not 3C) keeps two independent paths.

## What would confirm it after the choice

1. **Lesson 21 run again with the FPGA change:** the three "starts by itself" lines must pass: after the stop line,
   the watchdog line and a re-plugged cable come back, no ENABLE and no phase current until 'clear faults' and
   'run'; the first pulses then start from zero voltage. A planted case with `sys_ok` tied high must fail
   (audit finding 0, fix 5).
2. **A lesson 14 / 21 case for 3B:** stop line low at top speed; the six commands at the driver are low within
   0.25 us (3.6 + 4.7 ns + 200 ns typical, against a 0.25 us tolerance), whatever `drv_sleep` is set to; and a
   5 to 40 us stop pulse also cuts the commands.
3. **`check.py`:** a part 7 case that each channel's trip-gate B input is TRIP_OK AND SYS_OK, and a planted
   circuit with SYS_OK taken off it that the check must catch.
4. **`test_cst.py`:** `sys_ok` has PULL_MODE=DOWN; a planted UP is caught.
5. **A formal or test-bench check of `safety.v` / `channel_core.v`:** `sys_ok` low in RUN or in the brake state with
   `fast` high reaches OFF within a few clocks, and OFF is left only after 'clear faults' then 'run'.
6. **The cable-loss behaviour itself:** lesson 21 part 4 (silent host, cable powered) passes unchanged, and a new
   line with the cable's 5 V removed at top speed shows coasting at once and a bus at the hand figure
   (50.4 V + current x 0.05 ohm, as lesson 21 part 3).

## What this study does not cover

- Nothing was simulated for it; every figure is from lessons 14, 18, 21 and 22 as recorded, or from datasheets.
  Lesson 21 and its rig changes are on an unmerged branch (`worktree-agent-a5f06cdf5fdd45424`).
- The areas of 1B and 3B are estimates from package sizes, not from a layout.
- The 73 ms brake time uses an assumed rotor inertia and no load.
- Whether any spare FPGA pin exists for 1B or 2C was not checked beyond decision 41 a's remark.
- The DRV8353's behaviour during tSLEEP (whether it still obeys commands) is not stated in the datasheet; lesson 21
  assumes it does.
- How VESC firmware handles a CAN time-out was not looked up, so no comparison with the VESC 6 is made.
- Lesson 22's finding (on a corner board the hardware trip can act at 77.6 A, below the 78.5 A a winding reaches
  for a moment with perfect parts at the most the FPGA may ask for) does not touch this choice: the 10 A brake is
  far below either.

## Reviewed (2026-12-10)

Every number and citation was checked against its source: `channel_core.v` (lines 32, 41, 263 to 324),
`safety.v`, `circuit.py` (trip gates, enable gate, watchdog, block 7, FPGA_MUST, OPEN), lessons 14 and 18, lesson 21
(`git show` of its README and `run.py`), lesson 22's README, `decisions.md` 31 e, 36 b, 36 v, 38, 40 b, 41 a,
`features.md`, the audit and FMEA files, `DRV8353.md`, and the datasheets (DRV8353 SLVSDY6A p5, p12, p53; ISO776x
SLLSER1H p29; SN74LVC1G08 SCES217AA p1, p6; SN74LVC2G08 SCES198N p6; SN74LVC1G123 SCES586E p7; Gowin DS1103
table 3-16). Nothing was run except small arithmetic. Corrected:

1. DRV8353 fault-reset pulse: the pin table is on p5, not p3, and says 8 to 40 us; p12's tRST row says 5 to 40 us.
2. DRV8353 registers: they reset in sleep mode, which follows tSLEEP after ENABLE falls (p53), not whenever ENABLE is
   low. `DRV8353.md` section 6 rewrites them after a rise of `run`, not of ENABLE; its section 7 names the SYS_OK hole.
3. The "comes back" row: lesson 21's three FAIL lines are the stop line twice and the watchdog line; a re-plugged
   cable was not simulated and restarts the bridge only while the FPGA has not reached OFF.
4. The cable-pulled row: with field weakening the FPGA can stay in its ramp with `fpga_en` high (audit 3 and 7).
5. The restart pulse: 83 to 84 A at its peak (lesson 21 part 3), not "up to the 80 A trip level".
6. 1A: 0.32 us is RUN low, not the bridge cut; the gates follow up to tSLEEP later.
7. 1B: 73 ms runs from the link being counted lost to the bridge off (brake then ramp), and the rig also has
   friction of 1e-4 N m s/rad.
8. FMEA H22's corrected fix gives 10 to 47 kohm for the SYS_OK pull-down, not 10 to 100 kohm.
9. FMEA H24's corrected fix gives 0.85 to 1.3 ms, needs `sys_ok` high first, and catches an open R158 only with the
   pull-down.
10. FMEA H13 asks for a straight-to-OFF on TRIP, not on `sys_ok`; the 2B heading and the recommendation said it asked
    for the `sys_ok` latch. "Every review" softened.
11. The pull-down: DS1103 table 3-16 gives the pull-down current; the PULL_MODE=DOWN option is from UG304 3.5.4, as
    `make_cst.py` lists it.
12. Lesson 22's 78.5 A is what a winding reaches with perfect parts, not an FPGA limit.
13. Smaller: the trip gates are `circuit.py` lines 306 to 312; the watchdog's 1.0 to 1.1 ms is now also cited to
    SN74LVC1G123 p7; the 3B watchdog path is 1.1 ms "at most".

Checked and found right: I_BRAKE = 1986 is 10.0 A (Q15 of 165 A); 0.30 A per period, about 10 ms from 60 A, and
100 ms at most; TIMEOUT 200 periods = 10 ms; lesson 18's 0.24 us, 0.32 us and 21 PASS; lesson 21's 51.04 V, 12.7 A,
55.0 V, 16,650 and 17,770 rpm, 1.94 ms, 10.2 ms, 50.83 V, the 83 to 84 A and 51 to 73 us; lesson 14's 0.94 ms, 35 us
and 84 A; the 1.7 to 2.25 V band (ISO p29 note 1); the 3.6 ns, 4.7 ns and 200 ns typical (with no maximum) delays; the
2.9 x 2.8 mm package; 27.8 ns at 36 MHz; decision 31 e's 13 to 18 ms and 36 b's wording; audit 7's vd and vq figures,
3 s and 2.4 N m; J1 pin 18 and R158. The area figures stay estimates; the 2C power-up remark (WDT_OK low at power-up)
was not checked against the SN74LVC1G123 datasheet.
