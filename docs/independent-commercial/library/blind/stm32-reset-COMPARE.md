# Compared: reset pin to transistors off, blind value against ours

**The two agree. Once the reset pin is low, the blind estimate is 3.45 µs and ours is 2.8 µs.** From the outside switch closing, the blind arithmetic gives about 15.5 µs and ours gives 14.9 µs.

- **Keep our 15 µs typical and 61 µs worst case.** Ours is better supported for these boards, because it uses the traced wiring and includes leakage.
- **The agreement is not a measurement.** Both rest on the same two data sheets, and both assume the stray capacitance.
- **One small gap found in our joint model.** Its reset time stops when the processor accepts the reset, about 2.6 µs before the gates are empty. It changes no conclusion.
- **The blind page's pull-up warning does not apply to the moteus boards.** Their driver inputs use other pins.

Nothing here was measured. "Ours" means our simulation and hand calculation in [RESETSTOP](../../topics/RESETSTOP.md). "Blind" means the estimate in [stm32-reset](stm32-reset.md).

## The headline numbers start at different moments

The blind clock starts when the reset pin (NRST) crosses 0.3 x VDD, the level the processor must accept as low. Ours starts earlier, when the outside switch closes. The 0.1 µF capacitor on the reset pin has to drain in between, so 3.5 µs and 15 µs are not rivals.

| From the switch closing, typical | Blind | Ours |
|---|---:|---:|
| Capacitor drains to 0.3 x VDD through 100 Ω | 12.0 µs | 12.07 µs |
| Everything after that | 3.45 µs | 2.79 µs |
| **Total** | **15.5 µs** | **14.9 µs** |

The blind page gives the 12 µs as a side example and leaves it out of its headline.

## The same clock, step by step

Ours is taken from `independent/commercial/studies/resetstop/electrical.json` (hand values), minus the capacitor time.

| After NRST reaches 0.3 x VDD | Blind best | Ours typical | Why they differ |
|---|---:|---:|---|
| Reset filter | 0.35 µs | 0.20 µs | ST gives only 70 ns (ignored) and 350 ns (accepted). We took a middle value |
| Released wire drains to 0.8 V | 2.8 µs | 1.42 µs | Wiring, see below |
| Driver delay | 0.2 µs | 0.2 µs | Same TI typical figure |
| Gate discharges | 0.1 µs | 0.98 µs | Transistor and drive current, see below |
| **Total** | **3.45 µs** | **2.79 µs** | |

| Range, same clock | Low | High | High, with leakage |
|---|---:|---:|---:|
| Blind | 0.85 µs | 8.85 µs | Not considered |
| Ours | 0.63 µs | 18.7 µs | 45.5 µs |

The typical totals differ by 0.66 µs, or 19% of the blind value. Part of that is luck: our wire is faster and our gate is slower.

## Which is better supported

**Ours, for four reasons:**

1. **The wiring is known.** One processor pin feeds all three all-off inputs (INLA, INLB, INLC) of the driver, traced in `studies/resetstop/nets.json`. Three 100 kΩ pull-downs in parallel make 33.3 kΩ. So 33.3 kΩ x 30 pF x 1.417 = 1.42 µs. The blind page assumed one input per wire: 100 kΩ x 20 pF x 1.417 = 2.8 µs.
2. **The gate step uses a slower setting.** Ours is 195 nC / 0.2 A = 0.98 µs, down to an empty gate. The maker's code asks for 200 mA on the high side of two board families (`vendor/moteus/fw/drv8323.h:256-265`). The blind page used another transistor, 600 mA, and stopped at the switching threshold.
3. **Leakage is included.** Leakage is a small unwanted current that holds the wire up. TI allows 5 µA per input ([DRV8353 data sheet](https://www.ti.com/lit/ds/symlink/drv8353.pdf), SLVSDY6A p. 12). ST allows 0.15 µA for the pin ([DS12288](https://www.st.com/resource/en/datasheet/stm32g474re.pdf) p. 128).
4. **Simulation and hand calculation agree within 2%.**

**Leakage explains most of the gap at the slow end.** Put into the blind page's own slow case, it lifts the wire by 130 kΩ x 5.15 µA = 0.67 V. The wire then needs 5.2 µs x ln((3.3 - 0.67) / (0.8 - 0.67)) = 15.6 µs, not 7.4 µs. The blind high total becomes about 17 µs.

The rest is our 200 pF slow-case capacitance, against 40 pF. That is a stated guess, well above the 30 pF estimated from the layout.

**So one blind claim is too strong for our purpose.** It gives high confidence to "under 20 µs". Our leakage case takes 45.5 µs on the same clock. TI states that leakage at 0 V, so using it near 0.8 V is our pessimistic choice.

**The blind page is better on one point.** It says plainly that reading ST's pulse widths as a delay is an inference. RESETSTOP uses 200 ns without that warning. The effect is under 0.3 µs.

## The pull-up warning does not reach these boards

The blind page warns that PA13, PA15 and PB4 are pulled up after reset, which could hold a driver input high. DS12288 p. 72, note 5, confirms the pull-ups.

| Signal | r4 family | n1, c1, x1, r5 families |
|---|---|---|
| All-off (INLx) | PB7 | PC15 |
| Enable | PA3 | PC14 |
| PWM (INHx) | PA0, PA1, PA2 | PA0, PA1, PA2 |

Source: `vendor/moteus/fw/moteus_hw.cc:299-300, 398-399` and `moteus_hw.h:40-42`, code reading. The x1 pins also match our copper trace. Confidence: high for the design files, unknown for a sold board.

Check this again for any other drive, including ODrive, VESC and our own Revision E. This page did not.

## Should our value change

**No change to 15 µs or 61 µs.** The blind work supports the typical value and gives no reason to lower the worst case.

**One model input is short.** `joint/drives.py:13` sets `RESET_S = 11.28e-6`, described as order to reset *accepted*. The model turns all transistors off at that moment (`studies/capstone/joint.hpp:91`). The steps after acceptance are missing:

| Stop board case | Reset accepted | Missing steps | Gates empty |
|---|---:|---:|---:|
| Typical | 11.28 µs | 1.42 + 0.2 + 0.98 = 2.59 µs | **13.9 µs** |
| Slow parts, default-on path | 27.67 µs | 18.4 µs | 46 µs |
| Same, with leakage | 27.67 µs | 45.2 µs | **73 µs** |

The default-on path is the slower route, where the board's own stop transistor turns on by itself because its driver let go. The two halves come from separate studies, so the sums are hand estimates.

**What it would move: almost nothing.** RESETSTOP gives 0.025 rad/s gained in 100 µs on a falling heavy joint, or 0.00025 rad/s per µs.

- 2.6 µs adds 0.0007 rad/s.
- 73 µs in total adds 0.018 rad/s, against 3.8 rad/s for 15 ms of not noticing the fault.
- The brake needs 24 to 32 ms, over 300 times longer than 73 µs.
- The 3 ms wait between reset and supply cut still covers it 40 times over.
- RESETSTOP's bench pass limit of 100 µs still holds.

**Suggested edits, for the page owners:**

1. In `joint/drives.py`, use about 14 µs, or relabel the value as "accepted, gates follow 2.6 µs later". No rerun is needed for this alone.
2. In [STOPBOARD](../../topics/STOPBOARD.md), say that `reset_acts` ends at acceptance, and that gates empty at about 14 µs typical and 73 µs worst.
3. In RESETSTOP, add that the 70 to 350 ns filter time is inferred from pulse widths.

## How sure

- The two estimates agree on typical time: **high**. The steps match one by one and the differences are explained.
- True typical value between 10 and 25 µs with a 100 Ω switch: **medium**. No one has measured it, and the switch resistor dominates. Our own table gives 8.5 µs at 47 Ω and 21 µs at 150 Ω.
- 61 or 73 µs as a true maximum: **low**. TI publishes no limits for the pull-down resistor and no maximum driver delay.

## Experiment card

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

- **Question:** how long after the switch closes are all six gates below their threshold on a real x1?
- **Why it matters:** it replaces the assumed capacitance, the inferred filter time and TI's missing maximum.
- **Method:** the bench test already in RESETSTOP, no motor, current-limited supply. Also record NRST and the all-off wire, so each step is seen separately. A 10 pF probe on that wire adds 33.3 kΩ x 10 pF x 1.417 = 0.5 µs.
- **Expected by hand:** reset accepted at 12.3 µs, all-off low at 13.7 µs, gates empty at 14.9 µs, with a 100 Ω switch.
- **Would change our minds:** any gate still on after 100 µs, or an all-off wire that settles above 0.8 V.
- **Load:** hardware. **Priority:** high, because the stop board relies on it.
