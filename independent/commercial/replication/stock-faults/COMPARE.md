# Stock drive faults: blind answer against ours

Written 2026-12-21T23:19Z. No hardware was used and we have no measurements of our own.

**Finding.** The two answers agree wherever both tested the same quantity under the same conditions. Nearly all differences are things our documents left out, or conclusions we stated too widely. Four matter:

1. **The moteus encoder limits work only in position-type modes.** We said they catch every encoder fault on a moving motor. In current mode they are never evaluated.
2. **Shipped VESC firmware misses frozen and slipped encoders too.** Our VESC page described only a failed check code, which it does catch.
3. **One bad current channel can triple the real current without a fault**, on both products. We wrote "no fault noticed" and gave no size.
4. **A silent processor hang was missing from all four of our documents.** moteus starts no watchdog. VESC resets after 12 to 33 ms.

The blind answer also needs three corrections, listed below.

Terms. *Watchdog*: a timer that resets the processor unless firmware keeps feeding it. *Position-type modes*: moteus position, velocity and torque-through-position commands, plus stay-within. *Flux braking*: turning returned energy into heat in the winding. *ERPM*: electrical turns per minute. *Slip*: the encoder magnet turns on its shaft; here by half an electrical turn, which reverses torque.

Sources: moteus `dfd74db6`, bldc `87253a99`. `bsc` is `fw/bldc_servo_control.h`. Neither project commit was needed. **[X]** vendor code executed on our simulated motor. **[S]** source reading. **[E]** estimate.

## Same question, same definition

"New run" is the script at the end of this page: our adapters and motor, set to the blind answer's conditions.

| Quantity | Blind | Ours before | New run | Verdict |
|---|---|---|---|---|
| moteus host silent, position mode | 100.0 ms | 100–101 ms | – | Agree |
| Frozen, 0.1 rev limit, 5 rev/s | 20.0 ms | not run | 19.8 ms | Agree |
| Frozen, 2 rev/s limit | 1.4 ms | 0.6 ms (3 rev/s limit at 6.4 rev/s) | 1.33 and 0.53 ms | Agree. The speed filter differs: 400 or 1,000 Hz. Hand 1.36 and 0.54 ms |
| Fault to bridge off | 192 steps | 6–13 ms | 6.47 ms on c1 | Agree: 192 steps is 6.4, 9.6 and 12.8 ms at 30, 20 and 15 kHz |
| Frozen, 0.05 rev limit, 2 rev/s, until bridge off | – | 31, 35, 38 ms | – | Matches 25 ms plus 192 steps |
| Slip, no limits, position mode | about 100 rev/s | 103–128 rev/s | – | Agree. Board limits differ |
| Encoder frames flagged missing | fault at 200 ms | 200 ms | – | Agree |
| moteus, current channel at 0 or half, 5 A asked | 15.0, 7.5 A | not given | 15.0, 7.5 A | Blind right, ours incomplete |
| VESC failed encoder check | 50 ms (AS5047) | 51.7 ms (MT6835) | – | Different sensors and tests. Both hold |
| VESC 1 V or 3 V over the bus limit | 3, 1 interrupts | 3 V: 1. 0.5 V: 6 | – | Agree |
| VESC host silent | 1,000 ms, coasts | same, plus up to 10 ms | – | Agree |
| moteus hang from 10 rev/s, steady current | 28.1 A | not run | 25.7 A | Agree. Resistance is 47 against 52 mohm. Hand 25.9 A |

## Where the answers differ, and who is right

**1. moteus encoder limits: blind right.** Both checks sit inside the position routine (bsc:1365-1378), which current mode never calls. With both limits on, a freeze and a slip in current mode raised nothing **[X]**.

**2. moteus modes without a command timeout: blind right, ours too narrow.** The timeout tests for position and stay-within only (bsc:1805-1809). We named current mode. PWM, the three voltage modes, zero-velocity, inductance and brake also run on for ever.

**3. VESC encoder: blind right, ours incomplete.** The blind run assumed a perfect angle estimate. We repeated it with the firmware's own estimator. At 1,000 and 2,500 ERPM a slip turned +5 A into −5 A while the drive reported +5 A, with no fault. At 5,000 ERPM it carried on correctly **[X]**.

**4. VESC current channel: blind right, ours silent.** On VESC 6 with a dead channel, 10 A asked gave 30 A real and no fault. 30 A asked gave 90 A and tripped after 550 ms. A half-reading channel at 30 A gave 45 A and no trip **[X]**. This fits the blind thresholds of about 46 and 92 A real.

**5. moteus watchdog: blind right, and now firmer.** They had searched only `fw/`. We searched the built firmware image (sha256 `425d8948c9fe…`): the watchdog's register address, 0x40003000, appears nowhere in its 288,184 loaded bytes, as a constant or as an instruction pair. The vendor's option-byte script changes only the boot-pin bit (`fw/program_option_bytes.sh`). What the chip's factory setting is remains **unverified**.

**6. Does flux braking hold the bus? Both are right, for different stops.** The blind case peaked at 27.4 V. Ours reached 83 V with flux braking on as shipped.

| c1, 300 rad/s, supply cannot absorb energy | Trip | Bus peak |
|---|---|---|
| 200 uF, hard stop (5,000 rev/s²), as shipped otherwise | 3.2 ms | 83.0 V |
| 500 uF, hard stop, flux braking on or off | 6.1 ms | 67.0 V |
| 500 uF, hard stop, flux braking from 34 V | 6.5 ms | 67.1 V |
| 500 uF, hard stop, `max_regen_power_W` 0 | 6.9 ms | 66.8 V |
| 200 uF, shipped 50 rev/s² limit, flux braking off | yes | 55.1 V |
| 200 uF, shipped 50 rev/s² limit, flux braking on | none | 51.2 V |

So flux braking works with the shipped acceleration limit and not with a hard stop. "Settings fix bus rise" is too strong without that condition.

**7. Current left after an overvoltage trip: the blind mechanism is right, its formula is incomplete.** Braking current does continue after the trip, which is why our bus climbed from 54 to 83 V. Their value, E/(R+kp), overstates it when the bus has jumped. The firmware scales its output by a bus reading filtered at 2 per second (bsc:871, 1901), so the loop acts stiffer by the ratio of real to filtered bus. With that term the hand values are 26.4, 16.5 and 8.5 A at 200, 400 and 1,000 Hz loop settings. The runs gave 23.1, 14.9 and 7.8 A.

**8. VESC with an MT6835 encoder: both incomplete.** The blind table lists its error-rate check as cover for a dead line. A line stuck low passes: the reply is all zeros, the check code of zeros is zero, and the status bits are clear (`encoder/enc_mt6835.c`, `mt6835_crc8` and `enc_mt6835_routine`). The drive then holds a fixed angle with no fault **[X]**. Stuck high fails the status bits and should trip at about 51 ms **[S]**.

**9. VESC with an AS5047: right result, wrong file.** The blind page points to `AS504x_USE_SW_MOSI_PIN` in `conf_general.h:136-139`. That macro is used only for another sensor (`encoder/encoder_cfg.c:60`). The AS5047 needs `AS504x_MOSI_GPIO` (`encoder/encoder_cfg.c:43-47`), and **no board header in the source defines it**. Catching a dead line there needs a custom build.

**10. After a trip.** Ours shows VESC drives again about 0.5 s after an overcurrent fault while commands continue. The blind page omits this. The same stop timer serves every fault (`motor/mc_interface.c:2984-3078`), so a slip trip should not keep a VESC off **[S]**.

## What this means for custom hardware

It narrows the case and does not close it. Settings and modest firmware could cover moving-encoder faults, silent hosts and bad current channels, though nobody has written or tested that firmware. Hardware outside the processor is still needed to stop the bridge faster than a watchdog, to hold gates off during reset, and to absorb energy with the bridge off. An outside cut-off input and a bus clamp do those jobs. Nothing here needs an FPGA.

## Corrections to our documents

Each line gives the sentence to change, then its replacement.

**`docs/independent-commercial/STATUS.md`**

1. "What purchased robot drives still lack is a way to cut motor power that does not rely on their own processor."
   → "Low-cost robot drives still lack an outside input that cuts motor power whatever their own processor does. Drives with a certified one start near €316."
2. "With default settings moteus kept driving with a frozen encoder, and a slipped one ran away. Changing two settings caught every encoder fault we tried on a moving motor, but not an encoder frozen at rest."
   → "With default settings moteus kept driving with a frozen encoder, and a slipped one ran away. In its position modes, two settings caught the three moving-encoder faults we tried with them, but not an encoder frozen at rest. In current mode those settings do nothing. VESC as shipped also missed frozen and slipped encoders at 1,000 and 2,500 electrical rpm."
3. "The moteus boards we checked have no separate hardware cut-off."
   → "The moteus boards we checked have no outside cut-off input, and their firmware never starts a watchdog, so a silent processor hang leaves the last switching pattern running with no time limit. VESC resets itself 12–33 ms after its watchdog was last fed. We have not modelled either gate driver's own overcurrent trip."
4. Add after "so the supply still needs its own voltage clamp.": "In our runs one dead current channel tripled the real current on both products. moteus c1 raised no fault at 5 A asked. VESC 6 raised none at 10 A and tripped after 550 ms at 30 A."

**`independent/commercial/emulator/README.md`**

5. "Setting two limits that ship switched off catches the cases where the motor is moving."
   → "In position mode, setting two limits that ship switched off catches the moving cases we tested. In current mode the limits are never evaluated."
6. "The drive enters its timeout state 100 to 101 ms after the last command, in all 24 cases."
   → "In position mode the drive enters its timeout state 100 to 101 ms after the last command, in all 24 cases. Only position and stay-within modes have a timeout; every other mode runs its last command for ever."
7. "| frozen while holding 0.1 Nm | held for 0.3 s | slipped 1.2 rev | slipped 1.1 rev | none |"
   → keep the row and add below the table: "The c1 result is not a safe hold. With a new 0.05 Nm push after the freeze, all three boards turned 10 to 13 rev in 1 s with both limits on (shared bench)."
8. Add to section 11: "A processor hang, a wrong current channel and any mode other than position were not run here."

**`independent/commercial/adapters/moteus/README.md`**

9. "**current mode has no command timeout**"
   → "**only position and stay-within modes have a command timeout; current, voltage, PWM, zero-velocity and brake modes do not**"
10. "| Encoder frames flagged missing | code 43 after 200 ms, 19 A peak on the way |"
    → "| Encoder frames flagged missing | code 43 after 200 ms, 19 A peak on the way. The last duty then stays on the bridge for 192 more steps, 6.4 ms on c1 |"
11. "| Frozen, with `servo.fault_velocity_error` = 3 | code 50 in 0.6 ms, 5.8 A peak |"
    → "| Frozen, with `servo.fault_velocity_error` = 3, position-type modes only | code 50 in 0.6 ms, bridge off at 7.1 ms, 5.8 A peak. In current mode: no fault |"
12. "| Current channel stuck at zero, or one phase open, light load | no fault noticed |"
    → "| Current channel stuck at zero | no fault. True current reaches 3 times the request at the worst angle, 1.5 times if the channel reads half |" and "| One phase open, light load | no fault noticed |"
13. "| Supply refuses braking energy, 200 uF | code 34 in 3.2 ms, simulated bus still reached 83 V |"
    → "| Supply refuses braking energy, 200 uF, 5,000 rev/s² stop | code 34 in 3.2 ms. Braking current continues for 192 steps after the trip, and the simulated bus reached 83 V. At the shipped 50 rev/s² limit it peaked at 51 V with no trip |"
14. Add a row: "| Processor hang, timers still running | no watchdog in the firmware image: the last duty repeats with no time limit. From 10 rev/s, 35 A peak, then a steady 26 A |"

**`independent/commercial/adapters/vesc/README.md`**

15. "Every fault we triggered turned all transistors off, so the motor coasts."
    → "Every fault the firmware detected turned all transistors off, so the motor coasts. It did not detect a frozen encoder, a half-turn slip, or an MT6835 data line stuck low."
16. "**An encoder failure is the serious one.** For 51 ms the drive keeps using the last angle."
    → "**An encoder failure is the serious one.** If the reply fails its check, the drive uses the last angle for 51 ms and then trips. If the reply is well formed but wrong, it never trips as shipped: at 1,000 and 2,500 electrical rpm a half-turn slip reversed the torque while the drive reported the requested current. An optional slip check (`l_additional_faults` bit 0) takes 0.5 s and works only between 1,650 and about 3,675 electrical rpm."
17. "| Encoder data fails its check | Off after **51.7 ms** | 51.3 ms |"
    → "| Encoder data fails its check (MT6835) | Off after **51.7 ms** | 51.3 ms |" and add "| MT6835 line stuck low | **No fault.** An all-zero reply passes its own check | |"
18. "| Angle source | Encoder below 3500 electrical rpm, flux observer above (`mcconf_default.h:386`). |"
    → "| Angle source | Encoder until speed passes 3,675 electrical rpm, then flux observer until it falls below 3,325 (`mcconf_default.h:386`, `foc_math.c:587-604`). |"
19. Add two rows to the fault table: "| One current channel at zero | True current up to 3 times the request. 10 A asked: no fault. 30 A asked: off after 550 ms | |" and "| Processor hang | Not run. By source, the watchdog resets 12 to 33 ms after its last feed and the last duty stays on until then (`timeout.c:51-80`) | |"

**Also wrong, outside the four documents:** `docs/independent-commercial/CLAIMS.md`, section 9.

20. "moteus stops after 0.1 s without commands by default (`fw/bldc_servo_structs.h:644`)."
    → "In position modes, moteus switches to holding zero speed after 0.1 s without commands by default (`fw/bldc_servo_structs.h:644`, `fw/bldc_servo_control.h:1805`). Other modes run on."

## Corrections to the blind page

- VESC "AS5047 line dead": replace the `conf_general.h:136-139` citation with `encoder/encoder_cfg.c:43-47`, and say no supplied board defines the pin.
- VESC "Line dead, other sensors": remove MT6835 from the covered list for a line stuck low.
- "Bus rises" under Settings: add "at the shipped acceleration limit; not in a hard stop".

## Not settled

- Gate-driver overcurrent trips. They may end the worst channel and hang cases, and nobody has modelled them.
- What a dead line really reads. It depends on the board's pull resistors.
- The VESC slip check and AS5047 results rest on the blind run alone. Our adapter has no option for them.
- The VESC watchdog, crash path and 32 s flash-write window were read, not run.
- The moteus result for a lost commutation encoder with a separate output encoder was confirmed in source (`fw/motor_position.h:846-859, 946-956`), not rerun.
- Gate pull-downs during reset. We did not reopen the DRV8301 datasheet.
- moteus code 51 with a channel stuck high (16 ms, 196 A simulated) has no blind counterpart.

## Rule missed

Some short file reads, listings and text edits ran without `bin/light`. Every simulation used it and finished in under 60 s.

## Run it

From `independent/commercial`, about 12 s, one thread. It needs the libraries already built by the adapters. Every line prints the run, a hand value and pass or fail. It is embedded here because this page is the only file this comparison may write.

```sh
sed -n '/^```python$/,/^```$/{/^```/!p}' replication/stock-faults/COMPARE.md | bin/light python3 -B -
```

The watchdog search of the image:

```sh
bin/light python3 -I -c "
import struct; b=open('build/firmware/moteus.elf','rb').read(); o,=struct.unpack_from('<I',b,28); e,n=struct.unpack_from('<HH',b,42)
s=[struct.unpack_from('<8I',b,o+i*e) for i in range(n)]; d=b''.join(b[x[1]:x[1]+x[4]] for x in s if x[0]==1)
m=lambda op,v: sum(d.count(struct.pack('<HH',op|(v>>11&1)<<10|v>>12,(v>>8&7)<<12|r<<8|v&255)) for r in range(15))
print(len(d), d.count(struct.pack('<I',0x40003000)), m(0xF240,0x3000), m(0xF2C0,0x4000), 'control TIM1:', d.count(struct.pack('<I',0x40012C00)))"
```

It prints `288184 0 0 0 control TIM1: 30`. The control shows the search finds a peripheral the firmware does use.

```python
"""Tie-breaks for COMPARE.md. Vendor code executed (moteus c1, VESC 6) on our simulated motor. Fails outside each tolerance."""
import math, sys
sys.path.insert(0, '.')
from bench import bm
import numpy as np
bad = 0; TAU = 2 * math.pi
def ok(what, got, hand, tol):
    global bad; good = got == hand if tol is None else got is not None and abs(got - hand) <= tol; bad += not good
    f = lambda v: 'none' if v is None else f'{v:.2f}'
    print(f"{'ok  ' if good else 'FAIL'} {what:66s} got {f(got):>8s}  hand {f(hand):>8s}")
def run(lib, motor, cmd, fault, dur=.6, **more):
    r = bm.run(bm.case(lib, motor, duration=dur, more=bm.merge({'commands': cmd if isinstance(cmd, list) else [cmd], 'faults': fault if isinstance(fault, list) else [fault]}, more)), trace=True)
    assert r.ok, r.err
    r.t = np.array(r.tr['t']) - .3; r.amp = np.hypot(r.tr['id'], r.tr['iq']); r.code = r['tele_fault'] or None
    r.ms = None if r['tele_fault_t'] is None else 1e3 * (r['tele_fault_t'] - .3); r.off = None if r['disabled_t'] is None else 1e3 * (r['disabled_t'] - .3)
    return r
J = 1e-4; FREE = {'mode': 'free', 'rotor_j': J, 'friction': {'viscous': 1e-4}}
def mot(cmd, fault, opt=None, **k): return run('libmoteus', 'mj5208', cmd, fault, **bm.merge({'config': {'watchdog_s': .02}, 'options': opt or {}, 'mech': FREE}, k))
def vel(w): return {'t': 0, 'mode': 'velocity', 'vel_rad_s': w}
def amps(a, t=0): return {'t': t, 'mode': 'current', 'iq_a': a}
FZ = {'t': .3, 'type': 'enc_freeze'}; SLIP = {'t': .3, 'type': 'enc_jump', 'value': math.pi / 7}
PE, VE = 'servo.fault_position_error', 'servo.fault_velocity_error'

print('moteus: encoder limits, blind settings, 5 rev/s')
r = mot(vel(5 * TAU), FZ, {PE: .1}); ok('frozen, 0.1 rev limit: ms to fault', r.ms, 20, 1.5); ok('  ms from fault to bridge off, 192 steps', r.off - r.ms, 6.4, .15)
for hz in (400, 1000):  # 1 - (1 + x)exp(-x) = 2/5 at x = 1.376; the speed filter's pole is its setting / 2.48
    r = mot(vel(5 * TAU), FZ, {VE: 2, 'motor_position.sources.0.pll_filter_hz': hz}); ok(f'frozen, 2 rev/s limit, {hz} Hz speed filter: ms to fault', r.ms, 1e3 * 1.376 * 2.48 / (TAU * hz), .1)
for n, f in (('frozen', FZ), ('half-turn slip', SLIP)):
    ok(f'current mode, both limits on, {n}: fault code', mot(amps(2), f, {PE: .05, VE: 3}).code, None, None)
for b in ('', '_n1', '_x1'):
    r = run('libmoteus' + b, 'mj5208', vel(0), [FZ, {'t': .35, 'type': 'ext_torque', 'value': .05}], dur=1.35, config={'watchdog_s': .02}, options={PE: .1, VE: 2}, mech=FREE)
    ok(f"{b[1:] or 'c1'} frozen at rest, limits on, 0.05 Nm push: fault code", r.code, None, None); print(f"      shaft turned {(r.tr['th'][-1] - r.tr['th'][0]) / TAU:.1f} rev in 1 s")

print('One current channel wrong; shaft turned slowly so every angle is met; worst true current')
for g, k in ((0, 3), (.5, 1.5)):
    r = run('libmoteus', 'mj5208', amps(5), {'t': .3, 'type': 'gain_step', 'ch': 0, 'value': g}, mech={'speed_rad_s': 5.}); ok(f'moteus 5 A, channel x{g}: A', r.amp.max(), 5 * k, .3); ok('  fault code', r.code, None, None)
for a, g, k, code in ((10, 0, 3, None), (30, 0, 3, 18), (30, .5, 1.5, None)):
    r = run('libvesc', 'H', amps(a, .05), {'t': .3, 'type': 'gain_step', 'ch': 0, 'value': g}, dur=1.3, mech={'speed_rad_s': 5.}); ok(f'VESC 6 {a} A, channel x{g}: A', r.amp.max(), a * k, 1.5); ok('  fault code (18 = unbalanced currents)', r.code, code, None)
    if r.ms: print(f'      tripped after {r.ms:.0f} ms')

print('moteus: processor hang, 0.1 Nm opposing load; steady current = frozen voltage / R')
R = .052; KE = .0273026 / 1.5; KT = .0273026
for rev in (2, 10):
    w = rev * TAU; i = (.1 + 1e-4 * w) / KT; r = mot(vel(w), {'t': .3, 'type': 'hang'}, mech={'load': {'torque_nm': -.1}})
    ok(f'from {rev} rev/s: steady A', r.amp[-200:].mean(), (w * KE + i * R) / R, .7); print(f'      peak {r.amp.max():.1f} A')

print('moteus: supply refuses energy at 300 rad/s, hard stop, stock 54 V limit; current 4 ms after the trip')
STOP = [vel(300.), {'t': .3, 'mode': 'velocity', 'vel_rad_s': 0.}]; REF = {'t': .3, 'type': 'bus_refuse'}; ACC = {'servo.default_accel_limit': 5000}
for hz in (200, 400, 1000):
    r = mot(STOP, REF, ACC | {'servo.pid_dq_hz': hz}, bus={'c_f': 200e-6}); v = np.array(r.tr['vbus']); f = 24.; fv = []
    for a, d in zip(v, np.diff(r.t, prepend=r.t[0])): f += (a - f) * d / .5; fv.append(f)
    k = int(np.argmin(abs(r.t - r.ms / 1e3 - 4e-3))); kp = TAU * hz * 28.6e-6; h = r.tr['w'][k] * KE / (R + kp * v[k] / fv[k])
    ok(f'loop {hz} Hz: A', r.amp[k], h, .2 * h); print(f"      trip {r.ms:.1f} ms, bus peak {r['vbus_max']:.1f} V")
for n, o in (('flux braking as shipped', {}), ('flux braking off', {'servo.flux_brake_margin_voltage': -100}), ('flux braking from 34 V', {'servo.flux_brake_margin_voltage': 20}), ('max_regen_power_W 0', {'servo.max_regen_power_W': 0})):
    r = mot(STOP, REF, ACC | o, bus={'c_f': 500e-6}); ok(f'500 uF, {n}: fault code', r.code, 34, None); print(f"      trip {r.ms:.1f} ms, bus peak {r['vbus_max']:.1f} V")
r = mot(STOP, REF, {'servo.flux_brake_margin_voltage': -100}, bus={'c_f': 200e-6}); ok('200 uF, stock acceleration limit, flux braking off: fault code', r.code, 34, None); print(f"      bus peak {r['vbus_max']:.1f} V")
r = mot(STOP, REF, bus={'c_f': 200e-6}); ok('200 uF, stock acceleration limit 50 rev/s2: fault code', r.code, None, None); print(f"      bus peak {r['vbus_max']:.1f} V")

print('VESC 6 as shipped, real observer, 5 A asked, shaft turned by a machine; true torque current at the end')
def ves(erpm, f, **k): return run('libvesc', 'H', amps(5, .05), f, dur=1., mech={'speed_rad_s': erpm / 7 * TAU / 60}, **k)
for erpm in (1000, 2500, 5000):
    r = ves(erpm, SLIP); ok(f'{erpm} ERPM, half-turn slip: A', np.mean(r.tr['iq'][-200:]), 5 if erpm > 3675 else -5, .2); ok('  fault code', r.code, None, None); ok(f'{erpm} ERPM, frozen: fault code', ves(erpm, FZ).code, None, None)
r = ves(2500, {'t': .3, 'type': 'enc_drop'}, encoder={'drop_word': 'zero', 'drop_silent': 1}); ok('2500 ERPM, MT6835 reply all zeros: fault code', r.code, None, None)
print('FAILED' if bad else 'PASS', bad); sys.exit(bad > 0)
```
