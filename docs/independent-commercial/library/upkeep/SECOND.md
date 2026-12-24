# Upkeep: what survived the second reviews

*2026-12-23. Reading and hand sums only. A change stands with two of three votes ([1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md)).*

**Update drives on the bench, identify programs by checksum, and test the brake before any rubbing in. The stop board's update state can wait.**

## Changes that stand

*Proposals only. No bench step here is approved for use. Each needs the owner's written yes first.*

|Final wording|Votes|Evidence|File|
|---|---|---|---|
|1. Until the stop board has an update state, update drives on the bench without it, debug plug in reach.|3|Findings 1, 2|`topics/PATCHREVIEW.md`|
|2. Add that state **later**, not for the first joint. Enter it before tool traffic, hold neighbours in reset, let an emergency stop win.|2 (3: not now)|`decide.h`, `stopboard.c`|`topics/STOPBOARD.md`|
|3. Give drives and stop boards our own build number and program checksum. Start only if all match.|3 (3: checksum is enough)|`wire.elf` carries the maker's hash|`topics/PATCHREVIEW.md`, `library/field/`, `library/open/REPORT.md`|
|4. Always name the drive with `--target`.|2|`moteus_tool.py`|`topics/PATCHREVIEW.md`|
|5. Record the brake's release current as a trend for that brake, first on the bench, cold and warm. Not a pass limit. Low priority.|3|B.8981.EN, pp. 15, 26|`library/brakes/detect.md`|
|6. Push-test at 1.3 times the load (1.5 N·m at the brake, gravity included), at each start and within 8 hours. Allow 5° at the rotor, 0.33° at the joint.|3 (3: not new)|DGUV FBHM-005; mayr test sheet, p. 1|`topics/STOPBOARD.md`|
|7. State how the robot computer gets the joint angle. Try the drive's second sensor input first; add a board message only if sharing fails.|Need 3, order 2|moteus registers 0x052, 0x054|`topics/STOPBOARD.md`|
|8. Measure play and stiffness together, as a bench experiment only.|3|No tested gear is like ours|`topics/TELEMETRY.md`|
|9. Save one cold and one warm recording, with temperature.|3|I-RIM 2022, p. 2|`topics/TELEMETRY.md`|
|10. Stock screws and cables first: a priority, not a failure rate.|3|Tickets, safety notice|`topics/SUPPLY.md`|
|11. 4 to 8 ms is the time *until* the current dip. Its width is unknown.|3 (3: patent not reopened)|US10994412B2|`library/brakes/detect.md:86`, `:89`|

## Clashes I settled at the source

- **Plug life: both numbers are right, for different halves.** The x1's own plug, XT30PW-M, is given 1,000 uses ([Amass sheet V1.2, seller's copy](https://store.comet.bg/download-file.php?id=30571)). Our XT30U sheet gives 100, and moteus names the XT30U-F as the cable half. Count the cable end's matings and use a short sacrificial lead.
- **Writing takes at least 11.8 s, not 5.7 s.** The 5.7 s is bus time only. The code also waits for each erase and write (`can_bootloader.cc`, `Wait`). From the STM32G474 sheet, table 47: 36,310 × 81.7 µs = 3.0 s, plus 142 × 22.02 ms = 3.1 s. Writing alone outlasts the board's 10 s limit.

## Changes that fell

- **"Rub in the lining, then push-test."** Two votes against; the third wants no routine before mayr gives a procedure. Rubbing first hides the fault. mayr's test sheet, p. 2, lists it only after a failed test. Still ask mayr.
- **"The stop board sends the joint angle", as the only way.** See row 7.
- **"Plan drive plugs around 100 matings."** Wrong half of the connector.

## Undecided: one vote each

|Point|What I checked|What would settle it|
|---|---|---|
|A paused joint is no safe place to update: reset after about 32.8 s|Counters stop at 65,535 × 0.5 ms; the full chain is unproven|Card A, replayed for 40 s|
|A start check asking only for identity counts as silence|`hear` needs five other values; effect unproven|Reviewer 3's card|
|On the bench, unplug the reset lead and keep one drive per bus|An unpowered board means reset; the default bus number is 1|A second reader. Cheap enough to do anyway|
|The update state must keep the movement check|The check exists in "ready"|A second reader, before design|
|From release 1.2.1, `servo` settings start at defaults (`library/patches/whole.md:100`)|Settled later the same day, by code reading: the header at tag `firmware/v1.2.1` has no `default_jerk_limit`, the pin has it, and a changed layout is skipped on loading|Settings compared after a bench update would confirm it|

Also open: whether one sensor board can feed drive and stop board together (read its schematic), and our brake's hottest temperature, release current and dip width (card C).
