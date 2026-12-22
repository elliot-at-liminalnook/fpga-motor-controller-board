# The installed wheel signals can balance the model. Losing both reverses torque.

**Carry the Hall-and-counter option forward for control. Keep shared loss as a blocker.** The original height correction failed every tall-mount challenge under every reader. Switching to the [slower correction](HEIGHT.md) recovered all of them with or without an extra shaft sensor. The same wheel still needs an independent way to notice that it is moving.

## Reader choice changed energy and startup angle

[Fixed test](WHEEL-CLOSED-TEST.md) · [224 complete and interrupted trials](../../reve/evidence/wheel_counters-cases.csv) · [Comparisons](../../reve/evidence/wheel_counters-compare.csv) · [Traces](../../reve/evidence/wheel_counters-signals.csv.gz)

Eight fresh simulated wheel pairs received the same 20 N push for 50 ms. The three Hall switches report one of six magnetic sectors. A relative encoder counts 3,200 steps per wheel turn. Neither gives exact initial position within the first sector. The extra absolute reader uses a new angle and calibration path. The current control, wheel, sensor and mounting draws remain paired across methods.

| Position for switching | Ordinary + tall recovered with slow correction | Largest tilt in either | Mean pair winding energy over 1.8 s, ordinary / tall |
|---|---:|---:|---:|
| Separate absolute reader | 16/16 | 7.56° | 2.118 / 2.400 J |
| Keep sector center as starting reference | 16/16 | 7.57° | 2.193 / 2.481 J |
| Correct reference as Hall states change | 16/16 | 7.56° | 2.126 / 2.413 J |
| Carry a marked approach into startup | 16/16 | 7.56° | 2.117 / 2.403 J |

Correcting the sector reference reduced the largest error from 26.61° to 2.14° after 5 ms beyond the first edge under the slower correction. A signed prior 8° unpowered approach brought peak error to 2.14° including startup, assuming the count is retained. These are electrical degrees. With 15 magnetic pole pairs, 15° means 1° of shaft rotation. No advantage is established for stationary absolute joint location, unknown starting posture, creeping contact or an unsupported body.

## A time stamp can conceal a dead reader

In the [fault trial](../../reve/lab/wheel_closed.py) a fresh time accompanied the old sensor words beginning 630 ms after start. The controller used the gyro program with Hall-based alignment corrected at each valid change.

| Failure | What the primary angle check noticed | Consequence |
|---|---|---|
| Stuck Hall word | 8/8, after 6.95–35.95 ms | Withdrawal. All crossed the tilt boundary |
| Stuck counts | 8/8, after 12.75–49.55 ms | Up to 56.72° of electrical error before refusal |
| Both frozen | **0/8** | Electrical errors crossed 90° in 56.4–107.3 ms and reached 157.43°. All fell |
| Hall reference moved 8.59° | 0/8 | All recovered the motion, with up to 10.80° error after the first edge settled |

All eight shared freezes produced physical model torque opposite to the command after the failure. At recorded sample times, torque reached **2.64 N m per wheel** against the request. The tilt check eventually quit, much too late. Brief opposing samples occur on healthy command reversals too. The archived counts of opposing samples span the whole run. The angle and sustained response matter more than an isolated sign test.

The [sensor adapter](../../reve/lab/hall_integrated.py) models the switches and relative encoder at 6 and 1 µs before capture, then an 8 µs transfer. The 20 kHz estimator passes a two-byte local counter observation through its own profile type. It assumes prior marked calibration. A separate lower-rate read of that same wheel feeds balance. The motion comparison uses [the switching model](WHEEL-BRIDGE.md) and its ideal straight-line and power-removal assumptions. It does not execute independent cutoff logic. A voltage-based observer may recognize motion despite static counts. It shares electrical faults and cannot by itself prove safety.
