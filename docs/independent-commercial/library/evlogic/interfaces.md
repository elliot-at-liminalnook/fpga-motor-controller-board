# Revision E logic at its edges: clocks, reset, sensor readers, bus and gate-drive interfaces

*2026-12-23. Desk review: source code and data sheets were read. Nothing was compiled, simulated or measured. The logic is a design study, not a board.*

**Terms.** A *clock domain* is all the logic that moves on one clock. A signal from outside is *asynchronous*: it can change at any moment. A *flip-flop* stores one bit at a clock edge. If its input changes at that edge, the output can hang between 0 and 1 for a short time. That is *metastability*. A *synchroniser* is two or more flip-flops in a row that give the bit time to settle. *Configuration* is the time in which an FPGA loads its design after power-up.

## The answer

**The logic fails to "no permission" in almost every case we could trace. Three gaps at the pins remain.**

1. **Power-up can look like permission.** The `permit` output is active high. An unconfigured iCE40 UltraPlus pulls its pins up. An unconfigured ECP5 pulls them down. Our pages treat the two chips as alternatives and do not mention this. A resistor to ground of 4.7 kΩ fixes the level on paper.
2. **The stop works, but its reason can be lost.** A veto that lands just before a clock edge can clear the running state while the reason register misses it. Permission is still removed. The record then says that nothing happened. Our simulation cannot show this, because it gives every path zero delay.
3. **Eight control pins have no synchroniser.** The code says that some of them must arrive already synchronised. We found no file or page that supplies that part.

Metastability itself is a small risk at 24 MHz, because there is time to settle. The larger risk is two registers reading the same late signal differently.

## What it would change in our design

These are proposals for the written Revision E design. The first three also deserve a check on any stop board that uses an FPGA or a processor.

| Change | Why | Cost |
|---|---|---|
| 4.7 kΩ from `permit` to ground, close to the part it drives | Finding 1 | One resistor. 0.7 mA at 3.3 V when high |
| Gate `permit` with a sign of life that an unconfigured chip cannot give, such as a pulse train or the external veto | Finding 1. A resistor does not cover a wrong or stuck output | One small logic part, plus a timer if pulses are used |
| Supply watcher that holds the FPGA in reset below its minimum core voltage | Finding 2 | One supervisor part |
| Two flip-flops on each slow control pin, and on the release of `reset` | Findings 4 and 5 | About 16 flip-flops for eight pins, and two clocks (83 ns) of delay |
| Record the stop reason from one registered copy of the veto, held until it is stored | Finding 3 | A few flip-flops. Permission must still fall without a clock |
| Debounce the restart button outside the FPGA, for longer than the chosen switch bounces | Finding 6 | A filter and a Schmitt-input gate, or a counter |
| Make `qualified`, `consent` and `hard_ok` prove at start-up that they can go low | Finding 7 | Start-up sequence and a few flip-flops |

None of this changes the main advice to buy moteus drives. It adds small items to the list of work that a custom drive still needs.

## What each pin has today

This is the largest combined design, `reve/controller/rtl/observer.sv`. It has 19 inputs besides the clock.

| Treatment | Inputs | Count |
|---|---|---:|
| Synchroniser of two or more flip-flops | `marker`, `beam_a`, `beam_b` | 3 |
| Clears permission without a clock, two-stage release | `hard_ok` | 1 |
| Data, safe only if the sender keeps to the timing | `driving`, `watching`, `incoming`, `serial_id`, `shaft`, `identity`, `rx` | 7 |
| No treatment inside the design | `reset`, `consent`, `qualified`, `proof`, `ack`, `test_start`, `idle`, `offer` | 8 |

`idle` and `offer` belong to the recorder. An earlier project check found no path from the recorder controls to permission (`docs/rev-e/OBSERVER.md:28`).

The separate encoder listener, `travel.sv`, does synchronise its serial line (lines 11–21) and both optical inputs (lines 117–126). Its `reader` strap is not synchronised, but any change of it only causes a stop.

## Findings

### 1. An unconfigured iCE40 can drive `permit` high

- **Claim.** Before configuration, iCE40 UltraPlus pins float with a weak pull-up. The pull-up supplies 11 to 128 µA at 3.3 V. The maker's note says that pull-ups are on at the start of configuration and that outputs go live at the end.
- **What that does to a gate driver.** The DRV8353 enable pin has a typical 100 kΩ pull-down, reads low below 0.8 V and high above 1.5 V. This is only an example: no Revision E page read here connects `permit` to it.
  - Weakest pull-up: 11 µA × 100 kΩ = 1.1 V. That is neither a sure low nor a sure high.
  - Strongest pull-up: 128 µA × 100 kΩ = 12.8 V, so the pin simply rises towards 3.3 V. That is high.
- **Resistor by hand.** Add 10 µA of leakage: 138 µA in all. The largest safe value is 0.8 V ÷ 138 µA = 5.8 kΩ. With 4.7 kΩ +1% the pin sits at 138 µA × 4.75 kΩ = 0.66 V. That leaves 0.14 V.
- **When it matters.** At every power-up, after every reset of the FPGA, and without end if the configuration memory is bad.
- **The other chip is opposite.** ECP5 pins have a pull-down during configuration, of up to 150 µA. There `permit` rests low, but active-low lines such as `ss_n` and `selected_n` rest in their active state.
- **Sources.** [Lattice FPGA-DS-02008 2.0](https://pages.hmc.edu/brake/class/e155/fa23/assets/doc/FPGA-DS-02008-2-0-iCE40-UltraPlus-Family-Data-Sheet.pdf), p. 26 and Table 4.5, p. 32. [Lattice FPGA-TN-02001 3.4](https://iot-kmutnb.github.io/blogs/fpga/ice40_foss_tools/iCE40_Programming_Configuration_2022.pdf), p. 9. Lattice FPGA-DS-02012 3.4 (ECP5), Table 3.7, pp. 53–54, and pin table, p. 93. [TI SLVSDY6A](https://www.ti.com/lit/ds/symlink/drv8353.pdf), p. 12.
- **Evidence.** Maker's specification, plus our arithmetic. **Confidence:** high for the pin state. Medium for the effect, because no `permit` circuit exists yet.
- **Affects.** `docs/rev-e/MONITOR.md`, `docs/rev-e/OBSERVER.md`, any future schematic.

### 2. A sagging supply can leave the FPGA running outside its limits

- **Claim.** The iCE40 UltraPlus core needs 1.14 to 1.26 V. Its own reset is only stated to act by 0.79 V on the way down. Between 0.79 and 1.14 V the chip may run without being guaranteed.
- **Value.** A band of 1.14 − 0.79 = 0.35 V. The chip also does not watch the supplies of two of its pin banks (VCCIO0 and VCCIO2).
- **Source.** FPGA-DS-02008 2.0, Table 4.2, p. 29, section 4.4, p. 30, and Table 4.4, p. 31. Lattice calls the trip points guidance only.
- **Evidence.** Maker's specification. **Confidence:** high for the numbers. The behaviour in the band is unknown.
- **Affects.** `docs/rev-e/VERIFICATION.md` gate V1, which already lists unpowered behaviour as open.

### 3. A veto close to a clock edge can lose its recorded reason

- **Claim.** `hard_ok` clears the register `safe` at once, without waiting for the clock (`rearm.sv:19–23`). `safe[1]` then feeds two places: the clearing of `running` (line 43) and the capture of `reason` (lines 35 and 42). The two paths have different delays.
- **The bad case, step by step.**
  1. `safe[1]` falls just before a clock edge.
  2. `running` sees the change in time and clears.
  3. `reason` does not see it in time and stays at zero.
  4. At the next edge `running` and `pending` are zero, so line 35 no longer marks the veto as an interruption.
  5. The reason is never stored.
- **Second loss.** The recorder raises an incident from the reason, a sensor alarm or a missed frame (`capture.sv:98–100`). A bare veto then creates no incident.
- **Safety effect.** None on the stop itself. `permit` includes `hard_ok` directly (line 33) and stays low afterwards.
- **How often, by hand.** One clock is 1 ÷ 24 MHz = 41.67 ns. For each nanosecond by which the `reason` path is slower, 1 ÷ 41.67 = 2.4% of randomly timed vetoes lose their reason. If the `reason` path is the faster one, the loss does not occur. The real difference depends on routing and we have not read it.
- **Same pattern.** `consent` and `proof` can lose their reasons in the same way if they arrive unsynchronised.
- **Why our checks passed.** The bench tries a short veto at each of 400 clock positions and does check the reason (`reve/lab/monitor.cpp:110–115`). It moves the veto between clock steps, with no path delay. The formal properties require the reason to be stored for sensor alarms, not for a lost `hard_ok` (`reve/lab/formal/restart.svh`).
- **Outside support.** A paper on clock-crossing checks states that ordinary logic simulation usually cannot detect setup and hold violations ([arXiv 2406.06533](https://arxiv.org/pdf/2406.06533), "Causes of Metastability").
- **Evidence.** Code reading and estimate. **Confidence:** high that the path exists. Low for the rate.
- **Affects.** `reve/controller/rtl/rearm.sv`, `reve/controller/rtl/capture.sv`, `docs/rev-e/MONITOR.md:45–47`.

### 4. Metastability is a small risk; disagreement between registers is the real one

- **Claim.** A signal that feeds several registers without a synchroniser can be read as 1 by some and 0 by others. The FPGA paper cited below names this as the way metastability turns into a failure. Its rule is that each flip-flop in the chain feeds only one other, except the last.
- **Where we break the rule.** `proof`, `ack`, `consent` and `test_start` each reach several registers through logic (`rearm.sv:37–66`). `qualified` reaches both `expired` and the permission path in the same clock (`renewal.sv:44–52`, `renewed.sv:19`).
- **What we traced.**
  - A late `ack` can lose a button press or accept it. Losing it only needs another press.
  - A late fall of `proof` or `consent` that persists clears everything by the next clock, 41.67 ns later.
  - A pulse shorter than one clock on these pins can be missed.
- **How rare true metastability is.** The usual formula is MTBF = e^(t/τ) ÷ (Fc × Fd × T0). Here t is the settling time, τ is the flip-flop's time constant and Fc and Fd are the clock and signal rates. We found no Lattice value for τ or T0, so this is only an example with **assumed** values:
  - t = 35 ns, τ = 1 ns, T0 = 1 ns, Fc = 24 MHz, Fd = 120,000 edges/s for the 60 kHz marker.
  - e^35 = 1.6 × 10^15. The divisor is 24 × 10^6 × 120,000 × 10^-9 = 2,880 per second.
  - MTBF = 5.5 × 10^11 s, about 17,000 years, for one synchroniser.
- **Source.** [Chen and others, FPGA 2010](https://www.eecg.utoronto.ca/~vaughn/papers/fpga2010_metastability.pdf), section 1 with Fig. 2, and Eq. 8 and 15. Their form differs by a factor of 2 for a single latch. They measured other makers' chips, not Lattice's.
- **Evidence.** Code reading, published theory, our estimate. **Confidence:** high for the missing synchronisers. Low for the 17,000 years.
- **Affects.** `reve/controller/rtl/rearm.sv`, `renewal.sv`, `ARCHITECTURE.md:185`.

### 5. The design depends on a clean reset that nothing supplies

- **Claim.** No file in `reve/controller/rtl` has an `initial` block or a reset generator. `reset` is a bare pin. All registers except `safe` need a running clock to be reset.
- **All zeros is safe for permission.** Lattice says iCE40 flip-flops are cleared right after configuration (FPGA-DS-02008 2.0, logic cell table). With every register at zero, `running` is 0 and `permit` is 0.
- **All zeros is not the reset state elsewhere.**
  - `renewal.sv` resets to `first`=1, `rejected`=1 and `phase`=1536 (line 49). At zero it would start shifting bits at once and would check the first message against its own memory, not against the installed reference.
  - `reader.sv` resets `ss_n` to 1 (line 24). At zero, the drive is selected.
- **Uneven release.** If `reset` ends close to a clock edge, blocks can start one clock apart. The recorder would mark a fault, and the rim reader would latch a protocol error (`capture.sv:82`, `rim.sv:85–97`). We found no unsafe result, but the board would refuse to start until the next reset.
- **Memory.** Lattice states that the read register of an iCE40 memory block is undefined after configuration until the first read ([FPGA-TN-02002 1.7](https://git.m-labs.hk/sinara-hw/Syrostan/raw/commit/9f7ffb77543082aeca68467ac170b4ccbaa33201/docs/iCE40/FPGA-TN-02002-1-7-Memory-Usage-Guide-for-iCE40-Devices.pdf), section 3.6.1). A user report on another iCE40 found reads of zero up to cycle 36 after configuration, and correct reads from cycle 37 ([icestorm issue 76](https://github.com/YosysHQ/icestorm/issues/76)).
- **Do we depend on it?** Not in the three uses we traced. The comparison history ignores entries until enough are written (`checker.sv:28`). The first message read starts at the 48th period, about 0.8 ms after reset. The recorder counts how much history is valid.
- **Evidence.** Code reading, maker's specification, one user report. **Confidence:** high for the code. Medium for the consequences, which we traced by hand.
- **Affects.** All files in `reve/controller/rtl`, `docs/rev-e/VERIFICATION.md` gate V1.

### 6. Letting go of a stuck button can start the drive

- **Claim.** The restart logic waits for `ack` low and then high (`rearm.sv:56–61`). It has no time limit between the two. Suppose the button is held while the drive becomes eligible. On release, a contact bounce gives low, then high. The logic accepts that as a new press.
- **Value.** One low sample is enough: 41.67 ns. In one test of 18 switches, 16 bounced for 1.557 ms on average and at most 6.2 ms. One of the other two bounced for 157 ms on opening.
- **Then.** Permission would rise at the next period boundary, at most 16.7 µs later.
- **Boundary.** `rearm.sv:2–3` says that button conditioning lives elsewhere. This is therefore an unwritten requirement, not a coding error. The bench releases the button cleanly (`reve/lab/monitor.cpp`, restart cases).
- **Source.** [Ganssle, "A Guide to Debouncing"](https://my.eng.utah.edu/%7Ecs5780/debouncing.pdf), p. 4 of the PDF.
- **Evidence.** Code reading, plus one author's measurements. **Confidence:** high for the logic. Medium for bounce times, which depend on the switch.
- **Affects.** `reve/controller/rtl/rearm.sv`, `docs/rev-e/MONITOR.md:45`.

### 7. Three permission inputs can be stuck high without anyone knowing

| Input | Stuck low | Stuck high |
|---|---|---|
| `driving`, `watching` | Rejected: fixed bits must read 0xA and 0x28 (`reader.sv:51`) | Rejected for the same reason |
| `shaft` | Rejected: fixed bits must read 0xC (`rim.sv:84`) | Rejected |
| `marker` | Stop at count 19 (`monitor.sv:47–48`) | Same |
| `incoming` | Fails the message check, so permission expires | Same |
| `ack` | No start | No start, but see finding 6 |
| `test_start` | No start | No start, and a running drive stops |
| `proof` | No start | Blocks the next start. Not noticed while running |
| `beam_a`, `beam_b` | Found once the wheel moves | Same |
| **`hard_ok`** | No start | **Not noticed by this logic** |
| **`consent`** | No start | **Not noticed** |
| **`qualified`** | No start | **Not noticed** |

- **Claim.** `renewal.sv:44–52` acts when `qualified` goes low, but never asks to see it low first. `e_age` treats `consent` the same way (`rearm.sv:82–91`).
- **Contrast.** `proof` and `renew` must both be seen low. The same idea would cover the other three.
- **Limit.** A wire broken on the board floats, and its level is unknown. Each active-high permission input therefore needs its own pull-down.
- **Evidence.** Code reading. **Confidence:** high for the logic. An outside circuit might test these lines, but none is described in the pages read.
- **Affects.** `reve/controller/rtl/renewal.sv`, `rearm.sv`, `docs/rev-e/RENEWAL.md`.

### 8. The sensor reader's hold time may be fine, but by very little on paper

- **Terms.** *Hold time* is how long data must stay unchanged after the clock edge.
- **Claim.** Our pages list hold as unknown. The two data sheets allow a first estimate. The STM32G474 keeps its old bit for at least 6 ns after the clock edge. The iCE40 input register needs up to 5.55 ns.
- **By hand.** 6.00 − 5.55 = 0.45 ns, before adding the clock's output delay and the board, which both help. Lattice gives no minimum for that output delay, only a 10.0 ns maximum.
- **Limit.** The 5.55 ns is for the register inside the pin. Our design captures in ordinary logic behind it, which has different timing. This supports "probably fine", not "passed".
- **Source.** [ST DS12288 Rev 6](https://www.st.com/resource/en/datasheet/stm32g474re.pdf), Table 89, p. 173. FPGA-DS-02008 2.0, Table 4.21, p. 37.
- **Evidence.** Maker's specification, plus our arithmetic. **Confidence:** medium.
- **Affects.** `docs/rev-e/WIRETIME.md:29`, `docs/rev-e/OBSERVER.md:23–28`.

### 9. The place-and-route tool does not check asynchronous inputs

- **Claim.** In nextpnr's current source, paths that start at an asynchronous input are left out of the maximum clock figure and out of the hold check. Different unrelated clocks get no common period.
- **Meaning.** "All three routes passed" says nothing about the eight untreated pins. Nothing in the tool warns that a synchroniser is missing.
- **Source.** [nextpnr `timing.cc`](https://raw.githubusercontent.com/YosysHQ/nextpnr/master/common/kernel/timing.cc), functions `get_min_delay_violations` and `build_crit_path_reports`.
- **Evidence.** Code reading, through an automatic summary of the file. We did not compare it with the older version that the project pinned. **Confidence:** medium.
- **Affects.** `docs/rev-e/OBSERVER.md`, `docs/rev-e/RENEWAL.md`, `docs/rev-e/PACING.md`.

### 10. The recorder port needs a host on the same clock

- **Claim.** The recorder reads one request bit per internal clock, at counts 16 to 111 (`capture.sv:62–66`). That is 24 Mbit/s. The port has a `trigger` output but no clock output.
- **Agreement.** `docs/rev-e/CAPTURE.md` calls this a dedicated synchronous wire, so it is intended. The page does not say how the clock is shared.
- **Meaning.** The host must share the monitor's clock or stay within a fraction of 41.67 ns for 96 bits. A separate host clock 200 ppm away drifts only 96 × 200 ppm = 0.02 clocks in that time, so the starting phase is the main problem.
- **Effect.** Diagnostics only. A damaged request fails its check code.
- **Evidence.** Code reading. **Confidence:** high for the timing. Medium that the clock sharing is undesigned.
- **Affects.** `reve/controller/rtl/capture.sv`, `docs/rev-e/CAPTURE.md`.

### 11. Pulling only the gate driver's enable pin is a slow stop

- **Claim.** On the DRV8353, sleep mode disables all gates. The data sheet allows up to 1 ms after enable goes low before sleep mode is reached. A low pulse of 5 to 40 µs instead clears latched faults.
- **Meaning.** `permit` should not drive this pin alone. A short dip could also erase the driver's own fault record.
- **Agreement.** Our commercial page reaches the same advice for the related DRV832x (`docs/independent-commercial/VETO.md:17`).
- **Source.** TI SLVSDY6A, p. 12, and sections 8.4.1.1 and 8.4.1.3, pp. 53–54. What the gates do inside that 1 ms is not stated there.
- **Evidence.** Maker's specification. **Confidence:** high for the numbers.
- **Affects.** `docs/rev-e/GATES.md` and any future `permit` circuit.

## What is already good

- `permit` falls without a clock when `hard_ok` or `reset` acts (`rearm.sv:19` and `33`).
- After a veto, `safe` needs two clean clocks to return, and the whole start sequence must be repeated.
- The marker, the wheel beams, the encoder line and the optical inputs are all synchronised.
- A stuck serial line cannot pass as data.
- The pages already admit several of these limits. `docs/rev-e/PACING.md:17` lists synchroniser reliability and clock start-up as open. `docs/rev-e/RAW.md:11` says that no metastability test ran.

A stopped monitor clock is covered by the neighbouring page, [monitor.md](monitor.md).

## Contradictions with our pages

| File and line | It says | What we found |
|---|---|---|
| `ARCHITECTURE.md:185` | Use synchronisers for levels, and check crossings formally and dynamically | Eight level inputs have none. No check of a crossing was found for them |
| `docs/rev-e/MONITOR.md:45` | The stored indication survives until an authorised restart or reset | True once stored. A veto near a clock edge may never be stored (finding 3) |
| `docs/rev-e/MONITOR.md:47` | Vetoes were exercised at all 400 clock positions | True in a model without path delay. It does not cover positions inside a clock |
| `docs/rev-e/OBSERVER.md:23–28` | Compares the two FPGA types by size and speed | They also rest at opposite levels before configuration (finding 1) |
| `docs/rev-e/OBSERVER.md:23–28` | Hold is unknown | Still unproven, but the data sheets allow a first estimate of +0.45 ns or more (finding 8) |

`REQUIREMENTS.md:343` asks for clock-crossing logic to be included in the fitted build. The fitted builds contain only the synchronisers listed above.

## What remains unknown

- **τ and T0 for iCE40 or ECP5.** One web search for Lattice values returned reports on other makers' parts only. This is not proof that none exist.
- **The delay difference behind finding 3.** It needs the routed timing report.
- **The shortest `hard_ok` pulse that clears `safe`.** We did not find an asynchronous reset pulse limit in the parts of the data sheet we read.
- **The circuit after `permit`.** No page read names the part, its threshold or its pull resistor.
- **Who produces `proof`, `qualified`, `consent` and `reset`.** They are inputs with a meaning but no designed source.
- **Newer data sheets.** Lattice lists newer versions of the iCE40 documents than those read here. Check the numbers against them before use.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Card 1. Does the veto lose its reason?**
- Question: can `reason` stay zero after a veto?
- Why: an incident without a cause cannot be investigated.
- Method: in a formal check, let `running` and `reason` see `safe[1]` change up to one clock apart. Assert that a veto during running always leaves bit 12 set.
- Expected by hand: the check fails on today's code within a few clocks, and passes with one registered copy of the veto.
- Would change our minds: a proof that passes on today's code.
- Load: light. Priority: high.

**Card 2. Which path is slower?**
- Question: what is the delay from `safe[1]` to `running` and to `reason` in each saved route?
- Why: it turns 2.4% per nanosecond into a rate.
- Method: read both paths from a detailed timing report for the three routing seeds.
- Expected by hand: the `reason` path is slower, because it passes through more logic. A few nanoseconds would mean several percent of vetoes.
- Would change our minds: `reason` faster in all routes.
- Load: heavy, because the routes must be repeated. Priority: medium.

**Card 3. Random synchroniser delay on every raw pin.**
- Question: does any one-clock disagreement on the eight pins produce permission that should not exist?
- Why: our hand trace covered single events, not combinations.
- Method: feed each register that reads a raw pin a value that is randomly old or new for one clock after each change. Repeat the restart and stop cases.
- Expected by hand: no wrong permission, some lost reasons and lost button presses.
- Would change our minds: one case of wrong permission.
- Load: light for the permission block alone, heavy for the whole observer. Priority: high.

**Card 4. Button bounce on release.**
- Question: does releasing a held button start the drive?
- Why: a person may be releasing it because something is wrong.
- Method: hold `ack` high until eligible, then apply low for one clock, high for 1 ms, then low.
- Expected by hand: `permit` rises at the next period boundary.
- Would change our minds: no permission.
- Load: light. Priority: high.

**Card 5. Level of `permit` through power-up.**
- Question: does the pin stay below 0.8 V with 4.7 kΩ to ground?
- Why: finding 1 rests on data sheet limits.
- Method: an evaluation board with no motor, no gate driver and no power stage. Record the pin, the core supply and CDONE (the pin that signals a finished configuration) while the supply rises, falls and dips, and with an empty configuration memory.
- Expected by hand: up to 0.66 V with the resistor, and close to 3.3 V without a load.
- Would change our minds: a level above 0.8 V with the resistor.
- Load: hardware. Needs the owner's approval. Priority: medium, and only if Revision E is built.

**Card 6. Start without reset.**
- Question: what does the full observer do if `reset` is never asserted and all registers start at zero?
- Why: a broken reset wire is a single fault.
- Method: start the simulation with all registers at zero and `reset` low.
- Expected by hand: no permission without the full start sequence. The first message is checked against zeros rather than against the installed reference.
- Would change our minds: permission from a message that the installed reference would have refused.
- Load: light. Priority: medium.

## Sources opened

| Source | What we read in it |
|---|---|
| `reve/controller/rtl/`, all 16 files | Every line |
| `reve/lab/monitor_bench.hpp`, `reve/lab/formal/restart.svh` | Every line, for what the checks cover |
| `reve/lab/monitor.cpp`, `monitor_proof.py`, `pacing.py`, `observer.py` | Parts: stop and restart cases, proof list, generated changes |
| `reve/HANDOVER.md`, `docs/rev-e/VERIFICATION.md`, `MONITOR.md`, `WIRETIME.md`, `OBSERVER.md`, `PACING.md`, `RENEWAL.md`, `RAW.md`, `LOGIC-TEST.md`, `INTERLOCK.md`, `CLOCK.md` | Whole pages |
| `docs/rev-e/FINDINGS.md`, `REQUIREMENTS.md`, `ARCHITECTURE.md`, `docs/independent-commercial/VETO.md` | Opening section or matching lines only |
| Lattice FPGA-DS-02008 2.0, iCE40 UltraPlus | Power-up, reset, pin current, supply and pin timing sections |
| Lattice FPGA-TN-02001 3.4, iCE40 configuration | Pin state during configuration |
| Lattice FPGA-TN-02002 1.7, iCE40 memory | Section 3.6.1 |
| Lattice FPGA-DS-02012 3.4, ECP5 (project copy) | Power-up, pin current, pin table |
| TI SLVSDY6A, DRV8353 (project copy) | Logic inputs, sleep mode, reset pulse |
| ST DS12288 Rev 6, STM32G474 (project copy) | SPI timing, Table 89 |
| Chen and others, FPGA 2010 | Sections on synchronisers, the failure model and the measurements |
| arXiv 2406.06533, clock-crossing verification | Causes and effects of metastability |
| Ganssle, "A Guide to Debouncing" | Test results |
| icestorm issue 76; nextpnr `timing.cc` | Read through an automatic summary, not line by line |

**Could not open.** Ginosar's synchroniser tutorial (two addresses gave no answer). Cummings' two papers on clock crossing and on resets (connection failed). Microchip's RTG4 metastability report and a Technion paper on voltage effects (access check refused). Nothing here relies on them.
