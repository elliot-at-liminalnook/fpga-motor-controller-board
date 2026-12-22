# One moteus image with every addition

What it means: [IMAGE.md](../../../../docs/independent-commercial/topics/IMAGE.md). Nothing here was run on hardware.

| Path | What it is | Licence |
|---|---|---|
| `patches/` | eight patches for moteus `dfd74db`, applied in order, one addition each. **Read these.** The last can be left out | Apache-2.0 |
| `settings/` | the lower trip level of the gate driver, for `moteus_tool --write-config` | Apache-2.0 |
| `master.patch`, `patchset.py`, `messages/` | the marked source from which the patches and the smaller images are made | Apache-2.0 |
| `build.py`, `bazel.sh` | builds images with the maker's build system in `build/image/moteus` | Apache-2.0 |
| `prepare.py`, `image.rs`, `cargo.sh` | the emulator of [the watchdog study](../watchdog/README.md) with one more program | Apache-2.0 |
| `study.py` | all measurements | Apache-2.0 |
| `results/` | output the report quotes; each file names its command and the images it used | |

The patches come from `../../firmware/patches` and `../watchdog/patch`. New here: the control step counter, the
700 ms recorder, and rarely run code moved out of the fast memory. moteus is copyright mjbots Robotic Systems, LLC
and its contributors, Apache-2.0. If you pass a patched build on, include that licence and mark the changed files.

## Repeat it

From `independent/commercial`, after the build steps in [emulator/README.md](../../emulator/README.md):

```
python3 -B studies/image/build.py                                  # full, none, counter, lowtrip, nocheck, fivems; results/size.json
studies/image/cargo.sh build --release --locked                    # emulator
python3 -B studies/image/study.py                                  # about 210 short light jobs, one after another
WORKERS=4 bin/heavy python3 -B studies/image/study.py              # or four at a time
bin/light python3 -B -m unittest tests.test_image -v
```

To change something: `patchset.py --edit`, edit `build/image/master/fw`, `patchset.py --write`, build again.
Lines between `#if MOTEUS_EXT_NAME` and `#endif` belong to one addition. These markers never reach the compiler.

## Registers

As in [firmware/README.md](../../firmware/README.md), and:

| Register | Use |
|---|---|
| 0x1e0 | read: control steps completed, as 8, 16 or 32 bits |
| 0x190 | read: 0, or number of the record << 16 and its cause. Write that number to give the record back |
| 0x191 | write: which sample 0x1a0 starts at |
| 0x192 | read: events missed while a record was being made or waiting |
| 0x193 | read: samples in the record |
| 0x194 | write anything: record now, cause 199 |
| 0x1a0–0x1bf | read: sample words, five to a sample, so fifteen in one frame are three samples |

A sample is 20 bytes, little endian: tick, wanted current, q and d current (10 mA), d and q voltage (10 mV),
position (1/65536 turn), speed (0.01 turn/s), supply (10 mV), then one byte each of mode and fault.

Fault codes 60 to 65 are new: 60 to 62 as in firmware/README.md, 63 to 65 as in `fw/ext_watchdog.h`.

## Kept failures

- `results/first_merge.json`: the parts put together as they were did not fit.
- Image `lowtrip`: lowering the trip level by changing the default makes a drive drop its other saved gate driver
  settings. The settings file does not. `results/save.json`, rows `update_from`.
- `results/asked.json`: on c1 at 30 kHz with everything on, 496 of 500 replies are late, and with a lease and a clock
  in each message the drive's receive queue fills up (`queue full`).
- Image `fivems`: the same image with our first limit, 5 ms, for a silent main loop. Listing all settings to the end stops a
  holding motor on every board (fault 64). `results/listing.json`. The limit is now 30 ms. `results/nuisance.json` reads only
  the first 3 kB of that list, as our first test did, and shows nothing.
- `results/rate.json`: at 30 kHz with everything in the image, c1 cannot take a torque command every 0.33 ms or faster.
- `results/script.json`: with everything switched off, commands act up to 0.23 ms later than with stock firmware.

## Is the measured image made from these patches?

`build.py` hashes the source tree just before the compiler starts and stores it in `results/size.json` beside the hash of the
image. A test compares it with the patches as they are now, and another compares each result with the image.
