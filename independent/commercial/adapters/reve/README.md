# Revision E current controller on the shared bench

**This runs the project's own control code, not a model of it.** `build.py` extracts five headers from commit `b4a964611aa18faf94900b588df1fafdd03a2535`, checks their Git hashes and compiles them unchanged behind [the bench interface](../../bench/README.md). Label: **project code**. Plant results are our simulation.

```sh
bin/light python3 adapters/reve/build.py
bin/light python3 -m unittest tests.test_bench_reve
```

| Used from the pin | Purpose |
|---|---|
| `current.h`, `observe.h`, `vector.h` | Current loop and the 75-reading weighted average |
| `angle.h`, `track.h` | Encoder record check, angle and speed estimate |

## Board assumptions

There is no Revision E board. These are the study's assumptions, with their source at the pin.

| Item | Value | Source |
|---|---|---|
| Carrier / control | 60 kHz / 20 kHz | `docs/rev-e/CLOSED.md`, setup list |
| Samples | 75 per update, last at 32.8 µs, duty applied at 50 µs | `reve/lab/feedback.py` `fixture`, `aperture.py` `PHASE` |
| Timer | 1,400 counts per half period, 8% kept free at each rail | `reve/lab/dynamometer.hpp` `drive()` |
| Current range | 12 bits, gain 50, 5 V: ±100 A (`reve_heavy`), ±10 A (`reve_small`, motor P) | `docs/rev-e/CLOSED.md` |
| Shunt | 0.5 and 5 mΩ | `revb/profiles.json` |
| Gain | 1,100 Hz: `2*pi*1100*L` and `2*pi*1100*R*50 us` | `docs/rev-e/DYNAMOMETER.md` |
| Features | rotation correction, timer carry, decoupling | `reve/lab/feedback.py` default |
| Position filter | quadratic, 0.125 | `reve/evidence/tracking.json`, first configuration |
| Dead time | **none**, as in the pinned studies | set `bridge.deadtime_s` for any fair comparison |
| Bus reading | 20 V per volt | our choice; no pinned value |

## What differs from the study

- The study's fixture had a perfect angle and speed. Here they come from a 14-bit word through `track.h`. We assume the first tracking configuration (`core`) suits this encoder type; the pinned files read here do not say so directly.
- The new-vector-per-carrier option is refused. The interface carries one duty set per update.
- `track.h` needs 20 updates of history, so output starts 1 ms after the first sample. A stop, a missed word, a clipped reading or an expired command latches off until a stop command and a new request.
- The curve correction, field correction, motion estimator and independent safety monitor are **not** included. A frozen encoder, a dead current channel, a halved gain and an open phase all went unnoticed in a trial. That describes this subset, not a complete Revision E.
- Position, velocity, impedance and nonzero d current are refused. The pinned current controller has none of them.

Options: `gain_hz track_rate track_algorithm mode enc_delay_s`.
