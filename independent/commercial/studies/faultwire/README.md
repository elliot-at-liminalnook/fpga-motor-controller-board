# A health wire and a stop wire for moteus, in firmware only

What it means: [FAULTWIRE.md](../../../../docs/independent-commercial/topics/FAULTWIRE.md). Nothing here was run on hardware.

| Path | What it is | Licence |
|---|---|---|
| `patches/0002-health-wire.patch` | setting `ext_wire.health_pin`: a pin changes at every healthy control step | Apache-2.0 |
| `patches/0003-stop-input.patch` | setting `ext_wire.stop_pin`: the motor runs only while this pin is held low | Apache-2.0 |
| `build.py` | applies them to a copy in `build/faultwire/moteus` and links four programs with the vendor's flags | Apache-2.0 |
| `prepare.py`, `wire.rs`, `cargo.sh` | the emulator of `../watchdog` plus a log of the health pin, a stop pin driven from outside, and the measurements | Apache-2.0 |
| `study.py` | firmware measurements | Apache-2.0 |
| `joint.py`, `joints.sh` | the falling joints of `../watcher`, imported unchanged, with the measured times | MIT |
| `live.py`, `live.sh` | full voltage with the program alive, and a stuck main loop: a copy of `../watcher`'s simulator with the listed substitutions, about 15 min | MIT |
| `check.py`, `check.sh` | a current check that is **not written in firmware**, on the same joints, about 3 min | MIT |
| `results/` | everything the report quotes; each file names its command | |

Both patches go on moteus `dfd74db`, after `../watchdog/patch` (30 ms version, sha256 of the patch in `results/build.json`) or alone.

## Repeat it

From `independent/commercial`, after the build steps in [../watchdog/README.md](../watchdog/README.md):

```
python3 -B studies/faultwire/build.py                       # four programs, one minute
studies/faultwire/cargo.sh build --release --locked         # emulator
WORKERS=3 bin/heavy python3 -B studies/faultwire/study.py   # firmware
studies/faultwire/joints.sh                                 # joints, three slices at a time, about 25 min; `heavy-reset` and `arm-reset` are the runs without the watchdog patch
studies/faultwire/live.sh ; studies/faultwire/check.sh       # the faults that a pulse does not report
bin/light python3 -B -m unittest tests.test_faultwire -v
```

Settings used, on c1, n1 and x1: `aux1.uart.mode 0`, `aux1.pins.3.mode 0`, `aux1.pins.4.mode 0`, `ext_wire.stop_pin 13`, `ext_wire.health_pin 14`.

## What is ours in the emulator

`prepare.py` lists every substitution. A chip reset lets the pin go, which the log records as one last change if the pin was high.
Pins change without delay. The receiver of the health wire is not simulated: results give the moment of the last change.
