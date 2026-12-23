# Whose work is in this folder

**Our own files are MIT. The makers' own source is not here: a script downloads it. What we changed or compiled with it keeps the maker's licence.** This page covers `independent/commercial` and `docs/independent-commercial`. It is our own reading of the licences, not legal advice.

- **Patch:** a list of changed lines. It quotes a few of the maker's lines, so it carries the maker's licence.
- **Copyleft:** a licence such as the GPL. If you hand out a program that contains the code, you must offer its source under the same licence.

## If you pass something on

| You hand out | You must |
|---|---|
| Our files alone | Keep the [MIT licence](../../LICENSE) and its copyright line |
| A patched moteus program, or `joint_x1.so` built here | Include the [Apache-2.0 text](studies/fresh/licences/Apache-2.0.txt), keep the makers' notices, and say that you changed the files |
| **Anything compiled with VESC,** including `libvesc*.so` | Offer the whole source under [GPL-3.0-or-later](studies/fresh/licences/GPL-3.0-or-later.txt) |

moteus, VESC, ODrive and the other names belong to their owners. None of them has approved this work.

## Source that a script downloads

Exact versions are in [`vendor.lock`](vendor.lock). None of it is stored here, and we do not change the downloaded copy.

| Project | Made by | Licence |
|---|---|---|
| moteus, with its `zmu_cortex_m` processor model | mjbots Robotic Systems and contributors | Apache-2.0 |
| mjlib | mjbots, Josh Pieper and contributors | Apache-2.0 |
| bldc, the VESC firmware | Benjamin Vedder and contributors | GPL-3.0-or-later. Parts inside it, such as ChibiOS, have their own licences |
| Arduino-FOC | SimpleFOC contributors | MIT |
| ODrive, version 0.5.6 | ODrive Robotics | MIT |
| bam, friction models | Rhoban | Apache-2.0 |

The processor-model build also downloads these Rust packages, named in each `Cargo.lock`. None is copied here. The licences are the ones their own package files state:

| Package | Licence |
|---|---|
| `num_enum`, `num_enum_derive` | BSD-3-Clause, MIT or Apache-2.0, your choice |
| `proc-macro2`, `quote`, `rustversion`, `syn` | MIT or Apache-2.0, your choice |
| `unicode-ident` | MIT or Apache-2.0, and also Unicode-3.0 |

The maker's full build downloads many more, listed in [`emulator/dependencies.tsv`](emulator/dependencies.tsv). **We have not checked each of those licences.** Check them before you hand out anything that this build made.

## Files here under Apache-2.0

Patches of moteus, code compiled into it, and programs written against its interfaces:

- `adapters/moteus`, `emulator`, `firmware`, `joint/image`
- `joint/drives.py`, `openstack/interface`, `openstack/path`, `openstack/twin`
- `replication/stock-faults/moteus`
- `studies/benchday`, `studies/boardfirmware`, `studies/brushed/onejoint`, `studies/commission`, `studies/currentcheck`, `studies/faultwire`, `studies/fingers`, `studies/firstjoint/probe`, `studies/fleet/probe`, `studies/forcesensor/probe`, `studies/forkspec`, `studies/image`, `studies/multiaxis`, `studies/package`, `studies/patchreview`, `studies/quietfw`, `studies/recover`, `studies/resetstop/emu`, `studies/telemetry/probe`, `studies/thermal`, `studies/watchdog`, `studies/weakout`

Also `tests/test_faultwire.py`, `tests/test_image.py`, `tests/test_patchreview.py`, `tests/test_thermal.py`, `tests/test_watchdog.py`, `tests/test_watchdog_flash.py` and `tests/test_watchdog_listing.py`.

A file in these folders that says MIT is MIT. **These patches do not state a licence for the whole patch. They are Apache-2.0 too:** all seven in `firmware/patches`, `studies/watchdog/patch/0001-watchdog.patch`, `studies/quietfw/oversample.patch`, `studies/image/master.patch`.

## Files here under GPL-3.0-or-later

They are compiled with the VESC firmware or written for it:

- `adapters/vesc`, `openstack/second`, `replication/stock-faults/vesc`, `studies/watchdog/vesc`
- `studies/brushed/vesc_vectors.py`, `studies/regen/vesc_cut.c`, `studies/telemetry/vesc_scope.py`, `studies/ripple`
- `tests/test_vesc.py`, `tests/test_vesc_detect.py`, `tests/test_brushed_layer.py`

## Drawings and measurements that we worked from

| What is here | Made from | Terms |
|---|---|---|
| `studies/thermal/board_x1.npz`, `board_r5.npz`, `board_c1.npz` | Copper areas read from mjbots' published circuit boards | Apache-2.0, changed by us |
| `external/drives/noise.json` | Points read off a plot on the [mjbots blog](https://blog.mjbots.com/) | Blog: CC BY-NC-SA. We keep numbers, not the picture. **Do not assume that commercial use is allowed** |
| `external/mechanics/dxl_result.json` | dxl-bench, [doi:10.5281/zenodo.25367741](https://doi.org/10.5281/zenodo.25367741) | CC BY 4.0. We fitted our own model |
| Fits in `external/mechanics` | Low-cost servo set, [doi:10.5281/zenodo.23872294](https://doi.org/10.5281/zenodo.23872294) | CC BY 4.0. We fitted our own model |
| Gear ripple figures | hd-ripple, [doi:10.5281/zenodo.23874408](https://doi.org/10.5281/zenodo.23874408) | CC BY 4.0. We worked out our own figures |
| `external/mechanics/ergocub_result.json` | ergoCub recordings and `actuator_net`, Italian Institute of Technology (ami-iit) | BSD, as their pages state |
| `external/motors/results.json` | Zenodo records 13889418, 24274994 and 14482932; motulator (Aalto University); Paderborn motor temperatures; T-Motor U8 bench recordings (thhsieh) | Our own results only. Terms are on each page. **We did not find or check a licence for the U8 set** |

The recordings themselves are not here. `sources.tsv` and the fetch scripts give their addresses.

## Numbers and short quotes from makers

Ratings, prices and times from data sheets, shops and papers are facts, given with a link. Quotes are short. No data sheet page, picture or drawing is copied into these two folders.

The Revision E controller belongs to this repository and is under its [MIT licence](../../LICENSE).

## What this does not show

- The check `python3 -B studies/fresh2/licences.py` looks for a licence line in each code file and compares it with this page. **It cannot find copied text that has no licence line.**
- It covers only these two folders, not the rest of the repository.
- Nobody with legal training has read this page.
