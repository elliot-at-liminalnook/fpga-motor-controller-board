# A stranger should be able to run the benchmark from our branch, but not yet check all of it

Written 2026-12-22 07:38 UTC, corrected 09:04 UTC after an independent review ([what changed](#what-the-review-changed)). **Corrected on 2026-12-22, 10:37 UTC:** the three suites that failed in every copy are repaired, and the trial was repeated. **Corrected on 2026-12-23:** the folders are now committed.

**Finding.** From a copy on Arch Linux, one script sets up the benchmark in 1 to 3 minutes, and the recorded numbers come back exactly: 10 and 12 of 12 with the first settings, 12 and 12 with the newer ones, 47 and 46 of 48. **Since 2026-12-22, 19:14 UTC, both folders are committed on the branch `independent-commercial`.** `main` does not contain them. The trials below were made before that, from clones we filled up by hand. This page has no trial of the public branch itself.

**The first example we gave was unfair to moteus.** It used settings that a later study replaced. On 48 fresh joints:

| Tendon finger, both at small assumed noise | moteus passed | Revision E passed | Middle error, N/1000 | Chance of such a split between equal drives |
|---|---:|---:|---:|---:|
| First settings | 36 of 48 | 46 of 48 | 4.37 against 3.03 | 0.0063 |
| First settings, moteus at its finest current range | 35 of 48 | 46 of 48 | 4.03 against 3.03 | 0.00098 |
| Newer settings, the same for both | 47 of 48 | 46 of 48 | 2.46 against 2.49 | 1 |
| Newer settings, moteus at its coarse range | 48 of 48 | 46 of 48 | 2.42 against 2.49 | 0.5 |

Vendor or project code executed on our simulated motor. Stored in [`ranked.json`](../../../independent/commercial/studies/fresh/ranked.json). So 12 joints were too few to see a difference, and 48 joints show one that goes away with better **settings**. Revision E scored the same with either set, so it was the more forgiving drive here. The newer settings are [Showdown](SHOWDOWN.md)'s: a stronger force correction, twice the damping and a slower speed filter. They were fixed before we opened these joints. We kept the noisier fingertip pad of the older study, so this repeats Showdown's tie on a harder test and in the slower, fuller simulation. **It does not show the drives are equal.** With clearly more slow noise on moteus, Showdown finds Revision E ahead.

One surprise: the finest current range alone did not help on these 48 joints. It had helped on 18 earlier joints in this same simulation (15 passes against 10), and in Showdown's faster one.

**In our newest copy, 93 of 94 test suites ran without a failure, but 31 of those skipped some tests.** The one failure, `stepping`, belongs to a study that was still being written: its report and one result file did not exist yet. It fails in the owner's folder for the same reason. `mincustom`, `multiaxis` and `showdown`, which had failed in every copy since the set-up script, no longer do ([the repairs](#repaired-on-2026-12-22)). These counts are moments, not the state of the project.

Start with the [README](../../../independent/commercial/README.md).

| State of the copy | Suites | Pass | Pass, some skipped | Every test skipped | Fail |
|---|---:|---:|---:|---:|---:|
| Only our two folders, nothing fetched or built | 73 | 11 | 15 | 3 | 44 |
| Whole repository, five drives built from their own guides | 73 | 44 | 23 | 0 | 6 |
| Later copy, after the new set-up script, 07:38 UTC | 75 | 48 | 23 | 0 | 4 |
| Reviewer's own `git clone` plus our files, 08:15 UTC | 86 | 54 | 25 | 0 | 7 |
| Our own `git clone` plus our 1,515 files, signed Boost package, 09:04 UTC | 89 | 57 | 27 | 0 | 5 |
| New `git clone` plus our 1,678 files, after the repairs, 09:58 to 10:06 UTC | 93 | 60 | 31 | 0 | 2 |
| The same clone with our 1,710 files of that minute, 10:31 to 10:36 UTC | 94 | 62 | 31 | 0 | 1 |
| The owner's own folder, everything built, 08:55 UTC | 89 | 86 | 0 | 0 | 3 |
| The owner's own folder, one suite at a time, 10:06 to 10:26 UTC | 93 | 91 | 0 | 0 | 2 |

Source: [`runs.json`](../../../independent/commercial/studies/fresh/runs.json), made by `studies/fresh/suites.py`. It lists every skip and its reason, except for the reviewer's row, where we have only the totals. The two failures at 09:58 were `shake` and `stopspec`. Those in the owner's folder at 10:06 were `falsestop` and `firstjoint`. All four were being edited, and all four passed when run again at 10:26 UTC.

## What stopped a stranger, now fixed

- **No starting page.** There is a README and `studies/fresh/setup.sh`.
- **`bin/check` prints `pass` for a suite that skipped every test.** `studies/fresh/suites.py` prints `NOTHING TESTED`, and names each skip.
- **No single command to compare two drives.** `studies/fresh/compare.py` does it, stores results with `--out`, and accepts your own controller.
- **No licence texts.** Apache-2.0 and GPL-3.0 are now in `studies/fresh/licences/`.

## Repaired on 2026-12-22

| File | Was | Now |
|---|---|---|
| `studies/multiaxis/build.py` | Named a compiler folder that exists only for one checkout | Looks for it. Tried in the copy under another folder name |
| `studies/multiaxis/count.py` | Read a package from a folder that Git ignores | `count.py fetch` gets it from the Arch archive and refuses any other hash. Tried in the copy |
| `tests/test_multiaxis.py` | Stopped with an error when either was missing | Skips the 4 tests that need them and names what to build. Three tests that need neither now always run. With both present in the copy, all 27 ran and passed |
| `tests/test_mincustom.py` | One test needed a data sheet and did not say so | It reads the tracked record of that sheet. Another test holds the record to the sheet wherever the sheet is present |
| `studies/showdown/extra.py`, `tests/test_showdown.py` | Two tests read settings from `build/` | They read the tracked `extra.json`. A search still may not, because that once hid stale settings. A new test checks both |
| `openstack/demo/run.py` | Every run replaced the stored report | Writes to `build/openstack/demo/`. `--save` replaces the stored one |

No check was removed or loosened. The compiler and the ready-built Rust runner were lent to the copy for that one trial. We did not build the processor model again from nothing.

## Still broken, with the exact change

We do not own these files. "Tried" means the change worked in the copy.

| File | Fault | Change |
|---|---|---|
| `adapters/moteus/build.sh:7` | Looks for Boost in the owner's home folder. The set-up script works around it | `BOOST="${BOOST_INCLUDE:-$C/build/inc}"; [ -e "$BOOST/boost" ] \|\| { mkdir -p "$C/build/inc"; ln -sfn /usr/include/boost "$C/build/inc/boost"; BOOST="$C/build/inc"; }` Tried. The owner's computer has no system Boost, so set `BOOST_INCLUDE` there |
| `adapters/moteus/build_vendor_tests.sh:12`, `studies/quietfw/build.sh:7`, `studies/commission/build.py:55` | Same path | Read `BOOST_INCLUDE`, else `build/inc` |
| `tests/test_quiethw.py`, class `Drive` | Needs `studies/tasks/build.sh`. Without it, stops with `KeyError: 'F'` | Skip unless `build/tasks/task_moteus.so` exists |
| `emulator/vendor-bazel`, `firmware/bazel.sh` | Need `bazel`, which no document mentions | Replace `bazel --batch` with `tools/bazel --batch`, the maker's own launcher. It fetches its pinned version and checks the hash. Tried on the first |
| `emulator/README.md`, section 8 | The build line makes no firmware image unless the 4-minute test ran first. Rust and `systemd-run` are not named | `emulator/vendor-bazel build //fw/emulator:emulator //fw/emulator:firmware`. Tried |
| `openstack/robot/README.md:17` | `cd` to the owner's folder | "From the repository root" |
| `studies/smoothfinger/logic.py:25,47`, `skew.py:18` | Re-running needs Verilator in the home folder and ignored files in `revc/out/`. Stored results still test | State it in the report |
| `replication/stock-faults/vesc/shim/*` | Compiled with VESC, no licence line | Add `SPDX-License-Identifier: GPL-3.0-or-later` |
| `bin/check` | Hides skips | `grep -oE '^Ran .*\|skipped=[0-9]+' ... \| tr '\n' ' '` in place of `grep -E '^Ran' ...` Tried. We left it, because it is more than a path fault |

## Other dependences

- **Full Git history is required.** Many programs read the Revision E code from two old commits. A shallow clone or a zip file fails, and the set-up script says so.
- **Boost.** The set-up was tested with Arch's own package, 1.92.0-2, signature checked, unpacked in a side folder and not installed.
- **Arch Linux is required for ODrive.** Its build checks a package with `pacman-key`.
- **Some suites use more programs:** `ngspice`, `kicad`, `poppler`, `python-pillow`. Those that need a missing program mostly skip.
- **Three smaller demonstration programs still replace stored files:** `demo.limits`, `demo.pace` and `path.realtime`. The [guide](../../../independent/commercial/openstack/README.md) says so.
- **The processor model needs 6.3 GB** of build folder in all, about 10 minutes of building, and Rust. After that, all 27 emulator tests passed. The firmware image differs from ours in 3 bytes out of 6.5 million; we did not find out why.
- **Other team:** no file here names one of their uncommitted files, and nothing failed for want of one.
- **Links:** none broken in our Markdown files.

## What a commit would hold

At 07:38 UTC, 1,381 files and 32 MB. By 10:31 UTC, 1,710 files. **No file is over 5 MB**; the largest is 1.5 MB. On 2026-12-23 the branch holds 2,291 files from the two folders, still none over 5 MB. 289 of 742 code files carry no licence line. The repository's own MIT licence covers ours, but a line in each file would survive copying. List: `studies/fresh/audit.py`.

## Repeat it

```sh
cd independent/commercial
python3 -B studies/fresh/audit.py             # files, sizes, personal paths, licence lines
python3 -B studies/fresh/suites.py            # every suite, with skips, 4 to 11 minutes with four jobs
bin/light python3 -B -m unittest tests.test_fresh
```

**Hand check.** On a finger without friction, 1 N needs 1 × 0.035 / (10 × 0.02) = 0.175 A in the motor. The simulated Revision E run agrees within 2%.

## What the review changed

| Objection | Outcome |
|---|---|
| 48 joints rank Revision E clearly better, so "too few to rank" was unfair to it | The count is right: we got 36 against 46 on other joints. **The conclusion we reject in part:** the gap vanishes with the newer settings, on the same 48 joints |
| The first command was unfair to moteus | Valid. It now uses the newer settings for both |
| "48 of 75" is not the state of the project | Valid. Times added |
| A stranger cannot do it yet | Valid then. Committed since, see the finding |
| The demonstration rewrites tracked files | Valid. Repaired on 2026-12-22 |
| Run times too short | Valid. Ranges given, with four jobs at once |

## What this does not show

- **No clean computer was used.** The copy ran in a sandbox on the same Arch Linux system, so a package we did not notice could still be missing from the list. We noticed packages by logging what the tests loaded and started.
- Our clone was filled up with uncommitted files by hand. It cannot show that the commit made later contains everything.
- A stand-in replaced `systemd-run`, which cannot work in the sandbox.
- We did not run any `fetch` script for data sheets or recordings, nor build the patched firmware. Those skips are untested.
- Other people were editing the folder. The rows above are different moments. Rerun `suites.py` on a copy when editing stops.
- **The comparison covers one task at one assumed noise.** The other 23 task cells still use the first settings.
- Matching our own recorded numbers shows the program repeats. It does not show that the model is right.
