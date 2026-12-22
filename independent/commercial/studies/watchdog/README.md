# A watchdog for moteus, in firmware only

What it means: [WATCHDOG.md](../../../../docs/independent-commercial/topics/WATCHDOG.md). Nothing here was run on hardware.

| Path | What it is | Licence |
|---|---|---|
| `patch/0001-watchdog.patch`, `patch/ext_watchdog.h` | every change to moteus `dfd74db` | Apache-2.0 |
| `build.py`, `bazel.sh`, `quick.sh`, `flags.in` | patch a copy in `build/watchdog/moteus` and build it | Apache-2.0 |
| `prepare.py`, `wd.rs`, `listing.rs`, `cargo.sh` | a copy of the vendor's emulator with the two watchdogs, timer 6, flash busy times and the stops they cause, chip reset and stuck processors | Apache-2.0 |
| `vesc/` | runs VESC's own `timeout.c`, unmodified, on a simulated clock | GPL-3.0-or-later |
| `study.py` | firmware measurements; `study.py listing` lists all settings on a holding motor | Apache-2.0 |
| `clean_check.py` | the vendor-built image against the development image | Apache-2.0 |
| `joints.py` | three joints on the bench | MIT |
| `results/` | output the report quotes; each file names its command | |

## Repeat it

From `independent/commercial`, after the build steps in [emulator/README.md](../../emulator/README.md):

```
python3 studies/watchdog/build.py --quick                 # patched firmware, development link, 15 s
python3 studies/watchdog/build.py                         # the same with the vendor's build system (heavy queue)
studies/watchdog/cargo.sh build --release --locked        # emulator
B=build/watchdog/vesc; mkdir -p $B/shim; cp vendor/bldc/timeout.[ch] $B/; cp studies/watchdog/vesc/shim.h $B/shim/
for h in ch chtypes chsystypes datatypes mc_interface stm32f4xx_conf shutdown utils main; do echo '#include "shim.h"' > $B/shim/$h.h; done
gcc -O2 -Wall -I$B/shim -I$B -o $B/vesc_wd $B/timeout.c studies/watchdog/vesc/main.c
python3 -B studies/watchdog/study.py                      # short light jobs, about 90 min
python3 -B -m studies.watchdog.joints                     # twelve light jobs, about 5 min
for t in watchdog watchdog_flash watchdog_listing; do bin/light python3 -B -m unittest tests.test_$t -v; done
```

To change the patch, edit `build/watchdog/moteus/fw/`, then run `build.py --diff` before building.

## What is ours in the emulator

`prepare.py` lists every substitution. With nothing injected, the timing report is byte-identical to the vendor emulator's (tested).
The watchdog model reproduces the examples in DS12288 Rev 6 Tables 85 and 86 and RM0440 Rev 9 p. 1568 (tested).
Assumed, not documented: the independent watchdog's prescaler runs freely, so its first count can be short;
pins fall to "off" at the instant of reset (RESETSTOP.md gives about 15 us for the real pins).

**Flash.** While a page is erased or a word written, reading the same bank stops the processor (RM0440 Rev 9 p. 103).
The first version of this emulator left that out and also erased the wrong page, because the register which says that
the flash has two banks read as zero. Both hid a fault which made our first patch lose a drive's settings.
Assumed: the whole processor waits until the operation ends, the slowest times of DS12288 Rev 6 p. 124 apply,
and neither cache helps (letting the data cache help changed nothing in the two cases tried).

`first-layout.elf` is our patch with the vendor's linker script. It keeps that fault alive as a test.
`fivems.elf` (`quick.sh fivems`) is the patch with its earlier 5 ms limit for a stalled main loop, which stopped a healthy motor
when all settings were listed. The patch is otherwise the same file for file as `../image/patches/0001-watchdog.patch` (tested).
`study.py words` makes erases instant, which no real chip does, to show the word writes alone.
`study.py unlucky` stops the clock while the three outputs differ, instead of at a random moment.
`build.py` also searches the finished program for anything in bank 2 which the control interrupt can reach.

`quick.sh` links the changed files with the objects of the finished stock build. The same recipe on stock objects gives the stock image
in another link order, 64 bytes smaller of 285 kB.

The measured image is the one in `results/build.json` (`f9dff27b8165...`), measured again on 2026-12-22 after the limit changed from 5 to 30 ms. `results/clean_30ms.json` is the vendor build system's image of the same sources.
`results/clean.json` is the older one with the 5 ms limit. It is kept because the first merge of all additions, which did not fit, was made from it (`tests/test_image.py`).
