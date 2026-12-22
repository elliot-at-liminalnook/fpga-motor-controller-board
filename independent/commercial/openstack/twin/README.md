# Drive twin: a fast stand-in for a moteus drive, motor and gear

**The fast model can replace the maker's control code for whole-robot simulation, except when a joint is pushed to its limits.** On imperfect simulated joints it had not seen, it followed the maker's code within 0.34 mrad RMS of joint angle and 3.4% of peak gear torque. It fails when a joint sits at its torque ceiling, when the drive cuts current because it is hot, and below about 0.3 A. The model counts the first two itself and tells you.

24 joints take 0.24 s of processor time per simulated second for the drives, and 0.81 s with the 24-joint body from [`robot/`](../robot/README.md). That is one core of a busy shared computer (load about 34), where the second case took 1.0 s of clock time ([`speed.json`](speed.json)).

Everything here is **our simulation**. Levels 0 and 1 execute the maker's code; the motor, gear and arm around it are ours. **No hardware was measured**, so agreement between levels does not show that a real joint behaves this way.

Written 2026-12-22 03:21 UTC. Vendor source: moteus at `dfd74db6`.

## The three levels

A *level* is how much of the real drive is executed. They share one interface, so any joint can use any level.

| Level | What runs | Processor time per joint, per simulated second |
|---|---|---:|
| `chip` (0) | The maker's compiled firmware in the maker's processor model | about 20 s |
| `switch` (1) | The maker's control source, with every transistor edge simulated | about 1.1 s |
| `joint` (2) | Our short model | 0.01 s |

Level 2 holds the drive's position law, encoder steps, speed filter, current loop, torque, power and voltage limits, time-outs and fault guards. Around that: winding, dead-time loss (the pause between transistors), magnet saturation, supply sag, heat, cogging, gear friction that remembers its direction, play and spring. It computes the winding with the average voltage of each step. SPEC.md asked for a simple current lag instead, but the lag cannot show voltage limits, shorted windings or a frozen drive.

## Use it

```python
from independent.commercial.openstack import twin
t = twin.open([twin.example(f'j{i}') for i in range(24)])
t.command(0, 0., dict(mode='position', pos_rad=.9, ff_nm=.05))     # ROTOR side: joint angle x gear ratio
t.advance(50e-6, q, qd, tau)                                       # joint side: fills tau
t.limits_hit()                                                     # where this run left the trusted range
```

**The rule.** Trust a level 2 result when `limits_hit()` shows `at_ceiling` at or below 0.05, `heat_cutback` at or below 0.02 and `emf_above_supply` 0, and the current is above 0.3 A. All 121 such confirmation runs passed, on a single arm. **On light joints of a leg the rule does not cover peak torque:** there the gear teeth hit once across their play, and level 2 was off by up to 0.11 N·m, or up to 17%, at the ankle ([demonstration](../demo/report.md)). A reviewer saw the same in 2 of 31 leg runs. Above those limits, repeat the joint at level `switch`.

## When not to use level 2

| Do not use it for | Why | Use instead |
|---|---|---|
| Where an arm ends up while its motor is at the torque ceiling | Nothing corrects the position any more, so tiny torque differences add up: 1 to 27 mrad here | `switch`, and a stronger motor |
| Loads within a few percent of what the drive can hold | The answer flips between holding and sinking. It also flips between simulated units that differ slightly | A margin, not a simulation |
| A drive hot enough to cut its own current (board above 50 °C on n1 and c1, 90 °C on x1) | A 5–6% torque difference became a 68–84 mrad angle error | `switch` |
| Currents below about 0.3 A | Current error 12–99% of the current itself. Level 2 has no sensor steps or zero error. Joint angle still passed | `switch` |
| Where a joint stops after its processor or encoder freezes | The rotor falls into one of its magnet poles, 0.1 rad apart at this joint. Level 2 sometimes picks the next one | Only "it holds" is trustworthy |
| Motor spun past its no-load speed with the transistors off | Level 1 stopped with an error, so nothing checks it | Unknown |
| A dead current sensor | Not modelled: raises `KeyError` | `switch` |
| New firmware, bus code, start-up code | Level 2 is our reading of today's source | `chip` |
| Switching above 30 kHz, transistor heat limits by junction estimate, drive ripple on gear teeth | Never compared, or refused with an error | `switch`, where it applies |

The factory's transistor *junction* estimate is switched off in all runs here (`servo.fet_junction_hot_start` 0, as in the earlier studies). A factory-set drive may cut current sooner than either level shows.

## Validity table

Level 2 against level 1 on four confirmation units per scenario: imperfect electronics, friction and stiffness 50–150% and play 30–150% of nominal, all known to level 2. "New" scenarios were written after the model was first frozen. Pass means joint angle within 1 mrad RMS, peak gear torque within 10%, contact impulse within 5%, and the same event after a fault. SPEC.md fixed those limits before any result. For fault rows, angle and torque are scored before the fault and travel after it.

| Group | Scenario | New | Units passed | Worst angle error, mrad RMS | Worst peak gear torque error | Other |
|---|---|---|---:|---:|---:|---|
| motion | `swing`: slow swing, 0.3 rad |  | 4/4 | 0.15 | 2.2% |  |
| motion | `fast_swing`: 3 Hz swing |  | **3/4** | 1.01 | 1.6% | at the torque ceiling 19% of the time |
| motion | `saturated_swing`: the same with only 4 N.m allowed: the target runs away from the arm |  | **0/4** | 7.74 | 0.8% | at the torque ceiling 78% of the time |
| motion | `free_start`: slow swing, arm free to fall while the drive switches on |  | 4/4 | 0.59 | 3.1% | at the torque ceiling 7% of the time |
| motion | `creep`: 10 mrad back and forth inside the friction band |  | 4/4 | 0.29 | 2.1% |  |
| motion | `small_steps`: 20 mrad steps |  | 4/4 | 0.27 | 0.4% | at the torque ceiling 7% of the time |
| motion | `reach`: 0.9 rad in 0.3 s |  | 4/4 | 0.26 | 1.0% |  |
| motion | `sprint`: 1.2 rad in 0.12 s: beyond the motor, voltage and torque limits reached |  | **1/4** | 4.23 | 0.8% | at the torque ceiling 82% of the time |
| motion | `no_friction`: swing on a friction-free cable gear |  | 4/4 | 0.15 | 3.4% |  |
| motion | `stiff_gear`: reach, gear 13 times stiffer |  | 4/4 | 0.21 | 1.7% |  |
| motion | `top_speed`: light link told to go faster than the motor can |  | **0/4** | 24.32 | 1.6% | at the torque ceiling 92% of the time |
| motion | `soft_gear`: reach, printed-gear stiffness |  | 4/4 | 0.39 | 0.6% | at the torque ceiling 10% of the time |
| motion | `big_play`: reach, three times the play |  | 4/4 | 0.27 | 0.8% |  |
| motion | `cogging`: slow swing with 10 mN.m of cogging |  | 4/4 | 0.15 | 2.3% |  |
| motion | `random`: random motion, six sines up to 6 Hz, different for every unit | yes | 4/4 | 0.46 | 1.3% | at the torque ceiling 9% of the time |
| settings | `fast_loops`: reach, current loop 600 Hz, speed filter 600 Hz |  | 4/4 | 0.33 | 0.5% |  |
| settings | `soft_gains`: reach with a tenth of the stiffness |  | 4/4 | 0.26 | 0.5% |  |
| settings | `ring`: damping 0.6 with slow loops, no friction or play: the hidden shaking |  | 4/4 | 0.16 | 0.9% | at the torque ceiling 24% of the time |
| settings | `ring_real_gear`: the same with real friction and play |  | 4/4 | 0.19 | 2.2% | at the torque ceiling 55% of the time |
| gear | `harmonic`: ratio 100 strain-wave gear, 1 kg.m2 link | yes | 4/4 | 0.08 | 0.7% |  |
| gear | `hobby_gear`: hobby-servo gear, ratio 272, half the load lost, 0.02 N.m/A motor on c1 | yes | 4/4 | 0.01 | 0.5% | at the torque ceiling 10% of the time |
| board | `heavy_joint`: shoulder-size joint on the x1 board |  | 4/4 | 0.20 | 1.1% |  |
| board | `c1_board`: reach on the c1 board |  | 4/4 | 0.22 | 1.3% |  |
| board | `gimbal_motor`: 20 pole-pair motor on x1 with a capstan gear | yes | 4/4 | 0.34 | 0.6% |  |
| load | `heavy_load`: swing with 6 N.m of gravity |  | **1/4** | 26.80 | 1.6% | at the torque ceiling 95% of the time |
| load | `load_step`: 2.5 N.m pushed on while holding |  | 4/4 | 0.27 | 0.2% |  |
| load | `overload`: push beyond the torque limit: the arm gives way |  | **1/4** | 3.34 | 0.4% | at the torque ceiling 71% of the time |
| load | `low_supply`: reach on a sagging 14 V supply |  | 4/4 | 0.27 | 0.8% |  |
| load | `knife_edge`: 8 N.m of gravity against a drive that can hold 8.0 |  | **1/4** | 7.70 | 0.6% | at the torque ceiling 100% of the time |
| load | `random_load`: random motion with loads pushed on and off | yes | 4/4 | 0.46 | 0.7% | at the torque ceiling 9% of the time |
| load | `big_sag`: reach on a 0.5 ohm supply lead, as a long thin cable | yes | **2/4** | 5.89 | 1.5% | at the torque ceiling 77% of the time |
| load | `saturating`: magnet flux halved at 40 A, torque per ampere falling by a quarter at 24 A | yes | **1/4** | 5.77 | 0.8% | at the torque ceiling 95% of the time |
| temperature | `hot`: swing at 45 C, winding starting at 110 C, magnet weaker by 0.12 %/K |  | 4/4 | 0.28 | 0.8% | at the torque ceiling 13% of the time |
| temperature | `hot_board`: the same on a 60 C board: the drive cuts its own current and the arm sinks |  | **0/4** | 84.37 | 5.9% | at the torque ceiling 100% of the time; cutting current for heat 100% of the time |
| temperature | `heating`: winding with 50 times less heat capacity: resistance climbs during the run |  | **1/4** | 26.91 | 1.5% | at the torque ceiling 95% of the time |
| temperature | `cold`: -10 C | yes | 4/4 | 0.26 | 1.9% |  |
| contact | `touch`: soft arrival at a padded wall |  | 4/4 | 0.15 | 0.3% | contact impulse 0.3%; at the torque ceiling 54% of the time |
| contact | `hit`: fast arrival at the same wall |  | 4/4 | 0.14 | 0.5% | contact impulse 0.6%; at the torque ceiling 66% of the time |
| contact | `hard_hit`: fast arrival at a wall ten times stiffer |  | 4/4 | 0.14 | 0.3% | contact impulse 0.9%; at the torque ceiling 66% of the time |
| contact | `slam`: 1.2 rad in 0.12 s into a wall of 40 kN.m/rad | yes | **3/4** | 0.78 | 0.5% | contact impulse 5.8%; at the torque ceiling 83% of the time |
| bus | `late`: commands 3 ms old plus up to 2 ms of jitter, one in ten lost |  | 4/4 | 0.20 | 0.9% | at the torque ceiling 7% of the time |
| bus | `slow_host`: commands at 100 Hz |  | 4/4 | 0.25 | 0.7% | at the torque ceiling 5% of the time |
| bus | `old_10ms`: commands 10 ms old | yes | 4/4 | 0.26 | 1.2% |  |
| bus | `pause`: commands pause for 150 ms, longer than the 100 ms time-out, then come back | yes | 4/4 | 0.34 | 0.4% |  |
| fault | `enc_jump`: encoder slips 0.45 rad on the rotor |  | 4/4 | 0.20 | 0.7% | same event, code and end state; travel after it differs by 0.2%; at the torque ceiling 54% of the time |
| fault | `enc_jump_guard`: the same with the speed and position guards on |  | 4/4 | 0.20 | 0.7% | same event, code and end state; travel after it differs by 0.7% |
| fault | `enc_freeze`: encoder value frozen |  | 4/4 | 0.20 | 0.7% | same event, code and end state; **travel after it differs by 39.2%**; at the torque ceiling 54% of the time |
| fault | `enc_freeze_guard`: the same with the guards on |  | 4/4 | 0.20 | 0.7% | same event, code and end state; travel after it differs by 1.8%; at the torque ceiling 4% of the time |
| fault | `hang`: processor frozen, last outputs stay on |  | 4/4 | 0.20 | 0.7% | same event, code and end state; **travel after it differs by 80.8%** |
| fault | `gate_off`: external stop: all transistors off |  | 4/4 | 0.20 | 0.7% | same event, code and end state; travel after it differs by 1.2%; at the torque ceiling 53% of the time |
| fault | `supply_cut`: supply disconnected while moving |  | 4/4 | 0.20 | 0.7% | same event, code and end state; travel after it differs by 1.8% |
| fault | `silent`: robot computer stops, factory time-out (damping only) |  | 4/4 | 0.20 | 0.7% | same event, code and end state; travel after it differs by 1.8% |
| fault | `silent_hold`: robot computer stops, time-out set to hold position |  | 4/4 | 0.20 | 0.7% | same event, code and end state; travel after it differs by 0.2% |
| fault | `silent_brake`: robot computer stops, time-out set to short the windings |  | 4/4 | 0.20 | 0.7% | same event, code and end state; travel after it differs by 1.0% |
| fault | `small_slip`: encoder slips 0.1 rad on the rotor | yes | 4/4 | 0.20 | 0.7% | same event, code and end state; travel after it differs by 0.1%; at the torque ceiling 4% of the time |
| fault | `overspeed_off`: all transistors off while a load spins the motor past its no-load speed | yes | none | – | – | the vendor-code bench stopped with an error, so there is nothing to compare with |
| small | `finger`: friction-free tendon finger, 20 mN.m motor, soft gains |  | 4/4 | 0.33 | 1.7% | current error 13% of the RMS current |
| small | `tiny_current`: friction-free gear carrying 0.02 N.m: under 0.2 A | yes | **3/4** | 0.15 | 10.7% | current error 22% of the RMS current |

Units are the independent samples here; the runs of one unit are not. The spreads are our estimates, not anybody's tolerances.

## Not knowing the joint matters more than the model

Give level 2 the parts list instead of the unit's own friction, play and stiffness, and the error grows to 0.2–2.2 mrad and up to 26% of peak gear torque in motion away from the limits (`unknown` in [`validity.json`](validity.json)). At the torque ceiling it reaches 300 mrad. **Measuring each joint's gear is worth more than a better drive model.**

## Checks one level down

- **Full bench.** Seven cases through `bench/` and through this folder agree within 0.15 mrad and 1.3% of peak gear torque ([`bench.json`](bench.json)). This includes the cost of cutting the joint at the gear every 50 µs.
- **Compiled firmware.** Levels 1 and 2 follow level 0 within 0.18 mrad (limit 1) and 0.05% of the torque limit (limit 3%). `ring` shakes at 162 Hz at level 0 and at 160 Hz at levels 1 and 2 (limit 15%). `slip`, `freeze` and `silent` end the same way ([`gates.json`](gates.json)). Friction-free gear only.
- **Command delay.** From frame to current crossing zero takes 301 µs at level 0 and 195 µs at levels 1 and 2. The missing 106 µs is bus and background code: add it to command times at levels 1 and 2. The compiled firmware reports a fault up to one command period later than it happens, because the host only sees replies.
- **Step size.** Half the 50 µs step changes no pass or fail except in `sprint` and `top_speed`, both at the torque ceiling. **G8 is therefore missed in two of 58 scenarios.**

| Gate (SPEC.md) | Result |
|---|---|
| G1 level 1 against 0 | pass |
| G2 level 2 against 1, `swing` `hold` `hit` | pass, 12 of 12 (`load_step` stands in for `hold`) |
| G3 ring | pass |
| G4 slip, freeze, silent | pass on event and fault time. Final position can be one magnet pole off |
| G8 half step | **miss** in `sprint` and `top_speed` |

## Things we learned about the drive

- **It is slow to reach full speed after power-up.** The speed ceiling climbs from zero through two filters (`bldc_servo_control.h:665`, `:716`, `:1897`). By hand it allows 15% of top speed after 0.1 s, 40% after 0.2 s and 75% after 0.4 s. Wait a second after power-up before fast motion.
- **Resending an old command with a moving target holds the arm back.** The target jumps back to the old position each time. At 1 kHz resending of 500 Hz commands, the arm trailed by 0.5 ms.
- **With the factory's slow loops, damping raised to 0.6 shakes the motor even with real gear friction and play** (`ring_real_gear`, 0.25 N·m RMS at 123 Hz).

## Mistakes found on the way, each now a test

- Commands landing exactly on a control tick were taken one period early or late by rounding. The fitted delay came out 1.7 half-periods too long.
- The first version had one start-up speed filter, already full. A hand calculation of top speed caught it: 591 rad/s against 444 from the maker's code. All results on confirmation units 0–3 (195 of 224 runs passed) were thrown away, and the table above uses units 4–7. The rule above held on both sets, 121 of 121 each time. The fix also removed a 25 mrad start-up gap between levels 1 and 2, which `tests/test_openstack_path.py` had taken for a property of drives.
- The reported gear torque at level 2 was never divided by the 50 µs step, so it read 20,000 times too small. The torque passed to the robot was right, and no score uses the reported one. With the old formula put back, four scenarios give exactly the same scores.
- **The first stored scores could not be reproduced to the last digit**, even with the model they were made with. We do not know why. The study was run again on 2026-12-22, and two runs now agree exactly. No pass or fail changed. Angle errors moved by at most 0.01 mrad, and peak torque by at most 0.7 percentage points.
- Three scenarios were too hard when first written (short torque in `fast_swing`, falling at start-up, a 60 °C board). Easier versions were added and the hard ones kept: `saturated_swing`, `free_start`, `hot_board`.

## Limits you can hit

- **Exchange step.** The gear acts on the link through the 50 µs step. Keep gear damping × step ÷ link inertia well below 2, and link vibration slow against the step. Tiny links with stiff gears need a smaller step.
- **Levels 1 and 2 share the gear and friction law** (`bench/plant.hpp`), so their agreement says nothing about that law. Gear numbers and their weak sources are in `bench/joints.json`.
- Level 0 has the maker's small motor built in and refuses gear friction.
- Level 2 has no sensor noise, offset or encoder waviness. Estimators that must live with noise need level 1.
- `fit.json` was found on one motor at 25 °C with the link clamped. It was carried over to three other motors, checked only in the scenarios above.

## Reproduce

From the repository root, each under two minutes. A changed model refuses to mix with old results: move `validity.json` away first.

```sh
L=independent/commercial/bin/light; M=independent.commercial.openstack.twin
$L python3 -B -m $M.fit                                              # fit.json, from the maker's code
for n in $(python3 -B -m $M.study names); do $L python3 -B -m $M.study save confirmation 4 $n; done
$L python3 -B -m $M.study steps;  $L python3 -B -m $M.study unknown 4 swing reach sprint random hit hard_hit heavy_load ring heavy_joint enc_jump_guard gate_off silent
$L python3 -B -m $M.against_bench; $L python3 -B -m $M.speed
python3 -B -m $M.chip                                                # level 0, needs emulator/README.md done once
RTIMEOUT=400 $L python3 -B -m $M.gates delay swing hold ring quiet slip freeze slip_guard freeze_guard silent
python3 -B -m $M.table                                               # the table above
$L python3 -B -m unittest independent.commercial.tests.test_openstack_twin
```

Our files are MIT; `chip/src/main.rs` and level 1 build on moteus code under Apache-2.0.
