# Test robot motor controllers without owning any

**This runs the real code of several motor controllers on simulated motors, joints and faults, and shows what the joint does.** You can freeze a drive's program and watch the arm stop, compare two drives on one task, or test a 24-joint robot. Everything is simulation. No hardware was measured.

## Freeze a drive and watch the arm stop

On Arch Linux, with `git gcc patch diffutils fmt boost python-numpy python-scipy` installed. Use the address from this repository's own page:

```sh
git clone --depth 1 --filter=blob:none --sparse --branch independent-commercial <address> joint && cd joint
git sparse-checkout set independent docs/independent-commercial
python3 -B independent/commercial/studies/fresh2/start.py
```

**It took 34 seconds here, and 6 minutes on a day when the computer was very busy.** Your connection adds to that. The hand gets 102 mm further after the program freezes, and then the brake holds the arm. The motor maker's control source, with our repairs, really runs. The motor, gear, brake and safety boards are our models. What you see and why, more faults to try, and a tour: [From a fresh copy to a stopped arm](../../docs/independent-commercial/topics/USEIT.md).

## Compare two drives on one task

This and everything below needs `make curl python-yaml` too, and a **full clone, about 500 MB**. The pinned Revision E code is read from old commits, so the small copy above or a zip file will not work.

```sh
git clone --single-branch --branch independent-commercial <address> repo && cd repo
RTIMEOUT=1800 independent/commercial/studies/fresh/setup.sh          # fetch and compile, 1 to 3 minutes on a free computer
python3 -B -m independent.commercial.studies.fresh.compare force/tendon/pad "moteus, newer settings" "Revision E, newer settings"
```

`RTIMEOUT` is the time limit for one job, in seconds. Without it a slow or busy computer passes the usual 120 and the script ends **without a message**.

The last command takes 15 seconds to a minute. It presses a simulated tendon finger to four forces on twelve simulated joints, the same twelve for both. Expect 12 of 12 for each, and a note that twelve joints are too few to rank them.

**To rank two drives, add `--units 48 --first 48`** (one to three minutes). We ran it on 48 joints that no earlier search had used. Our simulation, maker's or project's code executed:

| Settings | moteus | Revision E | Joints where only one passed |
|---|---:|---:|---|
| First ones, `"moteus, own task loop"` and `"Revision E, 400 ns"` | 36 of 48 | 46 of 48 | 1 against 11, Revision E better |
| Newer, the same for both drives | 47 of 48 | 46 of 48 | 1 against 0, no difference shown |

**The settings decided this, not the drive.** The first ones came from a small search and suited moteus badly. Revision E passed 46 with either set, so it was less sensitive to them. The newer ones come from the wider search in [Showdown](../../docs/independent-commercial/topics/SHOWDOWN.md) and exist only for this task.

**Both drives use assumed current noise that nobody has measured.** Here it is small. With enough slow noise on moteus, Revision E wins this kind of task again. Showdown gives the limits. The other 23 task cells still use the first settings, so read a moteus loss there with care. Run without arguments for the list, and see [TASKS.md](../../docs/independent-commercial/TASKS.md).

## Run the robot test environment

```sh
independent/commercial/bin/light python3 -B -m independent.commercial.openstack.demo.run
```

The same test files run on a knee, a leg and a 24-joint robot, in 40 to 60 seconds. It writes its report to `build/openstack/demo/`, which Git ignores. The stored report that our documents quote stays as it is, unless you add `--save`. Guide: [openstack](openstack/README.md).

## Add your own controller

1. Copy [`bench/smoke_adapter.c`](bench/smoke_adapter.c), a complete 38-line example. Your code gets raw converter counts and encoder words and returns three duty values. It never sees the true current or angle. The rules are in [`bench/bm_api.h`](bench/bm_api.h).
2. Compile it: `gcc -O2 -shared -fPIC -Iindependent/commercial/bench mine.c -o mine.so -lm`
3. Give the library in place of a drive name: `... compare force/tendon/pad ./mine.so "moteus, newer settings"`

It must accept torque commands. It gets settings tuned for a perfect torque source, so a poor score may be the settings' fault. More tests, such as step response and faults: [bench guide](bench/README.md).

## Check everything

```sh
cd independent/commercial && python3 -B studies/fresh/suites.py
```

It runs every suite, four at a time, in 4 to 16 minutes. **It names every skipped test and why.** `bin/check` is faster but prints `pass` even when a suite skipped all its tests.

| Suites | What a pass proves | Built by `setup.sh`? |
|---|---|---|
| `test_bench*` | The motor and transistor simulation agrees with hand calculations, two or three other solvers, and catches 21 planted bugs | Yes |
| `test_moteus`, `vesc*`, `odrive`, `simplefoc` | Each maker's unmodified source runs on the bench and behaves as our notes on it say | Yes |
| `test_openstack_*` | The robot environment gives hand-calculated answers at each level of detail | Yes, except the processor model |
| `test_tasks`, `fingers`, `faults`, `capstone`, `faceoff`, `showdown` and other studies | Reports quote their own result files, and small known answers still hold | Mostly |
| `test_emulator`, `firmware`, `watchdog`, `image` | The maker's compiled firmware in a processor model. **Skipped until you build it** ([how](emulator/README.md)): about 6 GB and 10 minutes | No |
| `external/*`, `market`, `supply`, `robots`, `schematics` | Our arithmetic on other people's measurements. Checks against the originals are skipped until each `fetch` script has run | No |
| `test_measurement*` | The scoring program refuses bad recordings. Tested on made-up recordings only | Yes |

On 2026-12-23, in a fresh copy of the published branch, 109 of 116 suites had no failure. 35 of those skipped some tests. Of the 7 that failed, 6 belonged to unfinished studies, and `joint_cases` needs a library that `setup.sh` does not build.

A pass never means the model matches real hardware.

## Whose code this is

Every file that is not plain MIT is listed in [NOTICE.md](NOTICE.md). In short:

| Part | Licence | Where |
|---|---|---|
| Our own files, unless the file says otherwise | MIT | here |
| moteus and mjlib, by mjbots | Apache-2.0 | `vendor/`, fetched |
| Our moteus patches, emulator copy and moteus adapter | Apache-2.0 | `firmware/`, `emulator/`, `studies/{image,watchdog,quietfw}`, `adapters/moteus` |
| VESC firmware, by Benjamin Vedder | GPL-3.0-or-later | `vendor/bldc`, fetched |
| **Anything compiled with VESC**, including the built `libvesc*.so` | GPL-3.0-or-later | `adapters/vesc`, `replication/stock-faults/vesc` and files marked so |
| ODrive v0.5.6; SimpleFOC | MIT | `vendor/`, fetched |
| BAM friction models, by Rhoban | Apache-2.0 | `vendor/bam`, fetched |
| Published measurements | Each source's own terms | not copied here; addresses in `external/*/sources.tsv` |

If you hand out a patched moteus or anything built with VESC, include the matching licence text and source.

## What this does not show

- Nothing here was run on a real motor. A stop in the simulation does not make a real arm safe.
- The safety boards and the repairs to the maker's program are ours. Neither has been built or tried on hardware.
- Other Linux distributions were not tried. The small clone was tried from a copy on the same computer, not over the public address. That computer has no Boost package installed, so we laid the files of Arch's own package beside the system by hand.
- What broke on a fresh copy, and what still does: [FRESH.md](../../docs/independent-commercial/topics/FRESH.md).
