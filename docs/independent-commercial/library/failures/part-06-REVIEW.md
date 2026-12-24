# Review of part 06: the drive's power stage and its capacitors

*2026-12-23. Code reading and hand sums only. Nothing was run, built or measured. Reviews [part-06](part-06.md).*

## Verdict

- **The two main gaps are real.** No simulated fault shorts one transistor. No rule sees a capacitor that leaks a few amperes.
- **"A lost capacitor lets the supply jump past 54 V" is not supported.** The sum leaves out the eight backup surge diodes that our design puts at each heavy drive. With them, by hand, the drive ends near 51 V cold and 54 V hot, not 61 V.
- **Slow charging is already designed.** Page 06 says it is not. The same circuit can find a leaking capacitor at start almost for free.
- **Four failures are missing from the page:** backup diodes lost, a wrong supply-voltage reading in the drive, battery voltage running back into the stop board, and the lost fault record after a reset.
- **Simulate three things first:** a leak, one shorted transistor, and a lost capacitor together with lost diodes.

## Corrections

| # | Page 06 says | What the files say | Result |
|---|---|---|---|
| 1 | Peak 61 V when the added capacitor is gone and the supply wire breaks | [PACKAGE](../../topics/PACKAGE.md) line 27 fits 8 SMCJ40A surge diodes at each x1. Sum below | **Wrong for our design.** Right only if the diodes are missing too |
| 2 | "Medium until slow charging exists". The switch chip was not checked | [STOPBOARD](../../topics/STOPBOARD.md): 15 Ω for 110 ms through Q9, then Q7. The TPS48111-Q1 data sheet lists a built-in pre-charge driver (features, p. 1) | **Wrong.** It exists on paper. Neither simulation contains it |
| 3 | A leak check and a capacitor check are not designed | The start test already reads the branch voltage after slow charging, and the walk model wants more than 20 V (`walk.py:284`) | **Half wrong.** The step exists. Its limit is too loose, and it does not time the charging |
| 4 | Board's 85 A limit handles 0.25 to 0.44 Ω | That limit closes the brakes and resets the drives after 3 readings, about 3 ms. **A reset does not end a short.** `boards.py` never uses the watcher's own cut order. The cut comes about 12 ms after the short if the joint keeps moving, or at 20 ms from the "20 A unexplained" rule | **Incomplete.** At 0.3 Ω: 4.8 kW × 12 to 20 ms = 57 to 95 J |
| 5 | A shorted transistor "should survive" today's design | [STOPBOARD](../../topics/STOPBOARD.md), "How a stop runs", has a row for it: push ends at 13 ms, by supply cut. That paper model assumes that the motor keeps pushing | **Two answers in our own pages.** One short with the other five transistors off can only drag, as page 06 says. STOPBOARD's row fits two shorts, or a dead driver chip |
| 6 | Several drives killed by overvoltage, 54 V after 2.1 ms | Healthy x1 drives quit at 47.8 V, after 1.11 J ÷ 900 W = 1.2 ms. The simulated neighbour is a fixed power and never quits (`supply.py`). Dead clamp with diodes: 52.9 V in PACKAGE | **Overstated.** It needs a dead clamp, a battery that refuses, **and** lost diodes or a drive that ignores its limit |
| 7 | Peak sum allows one 50 µs step after the trip | True only with `servo.cooldown_cycles` = 64, as `data.py` sets it. As delivered (256) the drive goes on controlling current for 192 periods (`bldc_servo_control.h:1565-1574`) | **Add the condition** |
| 8 | Up to 380 N·m at the joint, 220 through the gear | The joint model loses torque at high current: `flux_half_a` 258 A, an estimate. The sum uses 266 A and no loss | **Upper bound only.** Do not judge the gear by it |
| 9 | Surge diode SMBJ51D not opened | Now read (Vishay 87606, in our datasheet library): starts at 57.6 to 61.8 V, 81.2 V at 7.4 A | **Settled.** It cannot protect the 54 V limit |
| 10 | An open motor wire is the "cheapest to add" | The older bench has it (`open_phase`). The joint model's list of six drive faults does not (`openstack/twin/__init__.py:24`) | **Small code change,** not only a new line in the list |
| 11 | A leak needs a new fault, `supply.leak` | `short` already takes any resistance (`part.c`, `p[12]`) | **No new code** for a fixed leak |

**Upheld:** the count of 97 cases. "Nobody" for a leak above about 1.9 Ω. The 0.63 Ω fuse sum. The falling distances of 14 and 100 mm. The drag sum of 128 A and 160 N·m for three tied wires. The warning against tying the motor wires low.

### Sum for correction 1

- Eight SMCJ40A side by side: 49.1 V at the start of conduction, worst part, then (64.5 − 49.1) ÷ 23.3 ÷ 8 = 0.083 Ω.
- 750 W of braking at about 50 V is 15 A. Voltage = 49.1 + 15 × 0.083 = **50.3 V**.
- At 85 °C: 49.1 × (1 + 0.00101 × 60) = 52.1 V, plus 1.2 V = **53.3 V**. PACKAGE's simulation gives 52.9 V.
- For an instant the full 60 A of a winding can enter: 49.1 + 60 × 0.083 = 54.1 V cold, 57 V hot. That is at or just over the limit for microseconds. Lead inductance is ignored.
- **Trap in the model:** it puts all diodes at the branch, not at the drive. After `lead_cut` the simulated drive has none. Page 06's card would then show about 61 V, which is a modelling error, not a finding.

### Sum for correction 3: slow charging as a leak meter

The leak and the 15 Ω resistor share the voltage: V = 37.8 × R ÷ (R + 15).

| Leak | Heat in use | Branch settles at | Found today (needs over 20 V)? | Found with a 30 V limit? |
|---:|---:|---:|---|---|
| 2 Ω | 714 W | 4.4 V | Yes | Yes |
| 10 Ω | 143 W | 15.1 V | Yes | Yes |
| 17 Ω | 84 W | 20.1 V | **Just missed** | Yes |
| 50 Ω | 29 W | 29.1 V | No | Just |
| 100 Ω | 14 W | 32.9 V | No | No |

- The drives' own idle draw lowers the voltage too. At 5 W each, an estimate, two drives take about 0.3 A, or 4.5 V. So 30 V may be too strict. Measure a healthy branch first.
- The same step can time the capacitors: 15 Ω × 2.6 mF = 39 ms. With one 1.2 mF lost: 15 × 1.4 mF = 21 ms.
- **It works only at start.** A crack that begins to conduct during work stays unseen until the next start.

## "Who notices", checked against the board rules

| Failure | By the code in `boards.py` and `walk.py` |
|---|---|
| One transistor shorted | Health wire stops, brake closes. The board asks the drive for 3 ms, hears "fault", then resets. A loaded joint still moves 9 ms later, so **the whole branch is cut** and its healthy neighbour is braked too. Page 06 leaves this out |
| Leak, 0.44 to 1.9 Ω | After 20 ms: brake and reset **together**, cut 4 ms later. The arm falls free until the brake grips, about 14 mm when holding |
| Leak above 1.9 Ω | Nobody. Confirmed |
| Added capacitor lost | Nobody. Confirmed |
| Hard short | Branch switch at 140 to 180 A. The board then sees less than 20 V and closes the brakes. Confirmed |

**The 20 A rule rests on a gift.** The simulated board knows the neighbour's current exactly and at once. A real one gets it over the bus, late and with an error. So the 1.9 Ω edge is the best case.

## Failures the page missed

| Failure | Why it matters | Who notices | On the list of 97? |
|---|---|---|---|
| **Backup diodes open or missing** | They are what makes the lost capacitor and the dead clamp harmless. [REGEN](../../topics/REGEN.md) has them at 165 °C, over their 150 °C limit, from an 85 °C start | Nobody. No start test | No. `diodes_missing` exists in `supply.py`, but no case uses it. [Part 09](part-09.md) found this too |
| **Drive reads its supply voltage wrong** | It divides by this reading to set the motor voltage (`bldc_servo_control.h:871`), and its 47.8 V limit uses it. Too low: more voltage than asked, and no overvoltage trip | Board, if it compares its own reading with the drive's. That rule (2.5 V) is written in STOPBOARD but not simulated | No. `volts_share` covers only too little voltage, 0.1 to 0.7 |
| **A dying drive puts battery voltage on several stop wires at once** | Reset lead, 3.3 V lead, health and stop wire share one plug. STOPBOARD breaks one wire at a time | Unknown | No. A paper walk is enough. The limits of the board's input parts were not checked here |
| **The reset wipes the evidence** | Driver fault 33 usually means a damaged board, says the maker. After our reset the drive looks fresh and may be switched on again | Nobody, unless the board stores the answer it hears during those 3 ms | Not a joint fault. It needs a rule: after fault 33, refuse to restart that drive |

## Final short list worth simulating

| Order | Fault | How | Expected by hand | Would change our minds | Load |
|---:|---|---|---|---|---|
| 1 | **Leak on the branch** | Existing `short`, 0.5 to 100 Ω. One card together with part 09's "slow short" | Stopped below 1.9 Ω, never above. Score the heat, not the distance | Any stop above 2 Ω, or a miss below 1.5 Ω | Light |
| 2 | **One transistor shorted** | New fault. Three separate motor wires with diodes. Orders continue after the stop | Hand moves 14 mm when holding, 60 to 100 mm when lowering. Branch cut in most runs | Gear above 240 N·m, or over 100 mm | Heavy |
| 3 | **Capacitor lost, then supply wire cut,** with and without diodes | First move the diodes to the drive in the model. Then `c_f` = 93 µF | About 51 V with diodes, 61 V or more without | Above 54 V with cold diodes | Light |
| 4 | **Dead clamp, battery refuses, diodes missing** | Existing kinds. First let the neighbour quit at 47.8 V | Peak about 48 to 50 V, all joints on the branch limp, then braked | Above 54 V | Light |
| 5 | **Drive's supply reading wrong** | New fault: reading × 0.7 to 1.3 | Too high acts like `volts_share`. Too low is the open question | Any run not stopped | Light |
| 6 | **Motor wire open or flickering** | Connect the bench's `open_phase` to the joint model | Noticed in 13 ms, 76 ms at worst | A flicker that is never noticed | Light |

**Leave out of the simulation:**

- *Voltage jump at switch-on.* Use a hand sum and a better start test. The walk model accepts 20 V before Q7 closes. The step is then 17.8 V, and the peak 37.8 + 0.28 × 17.8 = 43 V. Ask for 95% instead.
- *Hot stage.* It is slow, announced by the drive, and already in the heat study.
- *Many drives killed by overvoltage.* Number 4 shows first whether the voltage can get there.

## Confidence and limits

- **High** for what the rules do: read directly in the code named above.
- **Medium** for the diode sums: data-sheet lines, no lead inductance, equal sharing between diodes assumed.
- **Low** for likelihoods. Neither page found a failure rate for this drive.
- The web sources of part 06 (NASA, Cornell Dubilier, TI, e-bike page) were **not** opened again.
