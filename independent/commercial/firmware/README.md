# Revision E algorithms inside moteus

Results and what they mean: [FIRMWARE.md](../../../docs/independent-commercial/FIRMWARE.md).
This page says how to repeat them. Nothing here was run on hardware.

| path | what it is | licence |
|---|---|---|
| `patches/0001-hooks.patch` | every line added to an existing vendor file, all inside `#if MOTEUS_EXT_...` | Apache-2.0 |
| `patches/ext_*.patch` | six new headers, one per addition | Apache-2.0 |
| `build.py`, `bazel.sh` | copy the vendor tree to `build/fwext/`, patch it, build one image per addition | Apache-2.0 |
| `prepare.py`, `crate/ext.rs` | the vendor's emulator with fault injection and our measurements | Apache-2.0 |
| `crate/more.rs` | measurements added after review: random-moment bus queries, the hard stop, all additions acting together | Apache-2.0 |
| `measure.py`, `summarize.py` | run everything, print the tables | Apache-2.0 |
| `reve/` | Revision E's own C as a small program for the same processor | MIT |
| `results/` | raw output that the report quotes | |

## Repeat it

From `independent/commercial`, after the build steps in [emulator/README.md](../emulator/README.md):

```
INSIDE_HEAVY=1 bin/heavy python3 firmware/build.py          # 8 images and results/size.json
firmware/cargo.sh build --release --offline --bin ext       # the test programs
firmware/cargo.sh build --release --offline --bin more
python3 -B firmware/measure.py                              # one short light job after another
bin/light python3 -B firmware/reve/run.py                   # Revision E's C
python3 firmware/summarize.py                               # tables
bin/light python3 -B -m unittest tests.test_firmware -v     # checks
```

All eight images come from `build.py`, so from the vendor's own build system. An earlier `all` image was
linked by hand. It was replaced on 2026-12-22 UTC, and every result that uses it was measured again.

**Revision E's C.** `reve/run.py` compiles the pinned headers unchanged. Our code around them holds the
motor model, the loops that add up readings, and the settings. "picked" settings are read from the pinned
evidence files by `studies/faceoff/build.py`. Each timed function is compiled on its own (`noipa`), because
the compiler otherwise tailored it to the test file, and unrelated edits moved one result by 6%.

To change an addition, edit `build/fwext/moteus/fw/`, then run `python3 firmware/build.py --diff`
**before** building. A build starts again from the vendor tree and the patches.

## Substitutions

`vendor/moteus` is read only and stays as downloaded. The emulator copy uses the substitutions listed
in `emulator/prepare.py`, plus those in `firmware/prepare.py`: dead time, current and encoder
noise, an off-centre encoder magnet, dry friction, and a way to write one memory word. All are off
unless a test turns them on. The emulator has no `SSAT`, `SMLAD`, `SSUB16` or `LDMDB` instruction, so our
code avoids them.

## Registers and settings

Additions are set through the vendor's normal configuration (`conf set ext_reflex.velocity_limit 10`)
and stay off until set. At run time they use registers 0x180 to 0x1d7, always 32 bit.

| registers | use |
|---|---|
| 0x180–0x182 | write a new number and a lease in ms; read what tripped and how often |
| 0x190–0x192, 0x1a0–0x1bf | recorder: status, sample to read, events missed, sample words |
| 0x1c0–0x1c3 | supervisor: ask for a self test, encoder movement seen, largest mismatch, current sum |
| 0x1d0–0x1d7 | host clock, time to act, clock error and rate, commands refused or late |

New fault codes: 60 the encoder disagrees with the motor, 61 the phase currents do not add to zero,
62 the encoder does not move when it should.

**Not checked against future vendor versions.** These numbers may collide with registers or codes that
a later moteus release uses.
