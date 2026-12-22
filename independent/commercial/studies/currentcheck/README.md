# Current check for moteus

The finding is in [CURRENTCHECK.md](../../../../docs/independent-commercial/topics/CURRENTCHECK.md). This folder holds the patch, the programs and the results.

## What the patch does

`patches/0004-current-check.patch` (Apache-2.0) adds two settings. `ext_current.ratio` is the limit as a multiple of `servo.max_current_A`; 0 means off, the default. `ext_current.steps` is how many control steps in a row must be over it, 2 by default.

- It reads the converter codes before the program scales them, with its own copy of the zero points and the limit. In every step it also adds up the five numbers it works with: three zero points, the limit and the number of steps. If one bit of them, or of the sum, is wrong, it stops the motor, and goes on doing so until the power is switched off and on. A new setting or a new motor start does not hide the damage. The settings themselves are the maker's to protect.
- When it trips, the drive is off in the same control step, latched, with fault 68. (The first version used 67, which fix 0102 of `../patchreview` also uses.) The health pulse ends. The maker's usual 192 steps of braking to zero current are skipped, because they need the current loop.
- The limit is held inside the range the current amplifier can read: 35 A on c1 and 140 A on n1 and x1 at the maker's gain.
- It applies alone, or after `studies/watchdog` and `studies/faultwire`, or after `studies/image`. For a board, use `../patchreview/combined/first-and-check.patch`: there nothing is left to guess.

`patches/0005-one-more-settings-group.patch` is needed only with everything together. The maker's library holds 16 groups of settings. All our patches make 17, and the program then stops at start-up.

## Run it

From `independent/commercial`:

    python3 -B studies/currentcheck/build.py                          # eight images, three simulator libraries; about 2 min. First ../patchreview/hosts.py if a patch changed
    studies/currentcheck/cargo.sh build --release --locked            # our copy of the emulator
    WORKERS=3 python3 -B studies/currentcheck/study.py                # emulator results
    studies/currentcheck/joints.sh                                    # falling joints
    studies/currentcheck/partial.sh                                   # the same at less than full voltage, and at 15:1; about 8 min
    studies/currentcheck/stops.sh                                     # false stops
    bin/light python3 -B -m unittest tests.test_currentcheck -v

`build/faultwire`, `build/moteus` and `build/bazel` must exist first; see `../faultwire/README.md`.

## Hand calculations

- **Emulator, x1.** 0.95 of 24 V gives 13.2 V per phase. With 28.6 µH and 47 mΩ, 90 A takes 235 µs, or 280 µs when that phase carries only 87% of the current. One or two steps to be sampled and confirmed: 300 to 415 µs. Measured 279 to 344 µs. The emulator moves the motor a whole step at a time, so a planted output can act up to one step, 67 µs, early. Real times may be that much longer.
- **Heavy joint.** 0.95 of 42 V gives 23 V per phase. With 16 µH and 44 mΩ, 90 A takes 69 µs. Two steps of 66.7 µs later the current is 223 A. Simulated: 231 A at worst.
- **False stops.** No stop on n machines means at most about 3/n of machines, with 95% confidence.

## Machines used

| Stream | Numbers | For |
|---|---|---|
| development | 7000–7023 | Trying ratios and steps, once |
| selection | 7000–7039 | Choosing, once |
| confirmation | 7000–7199 | False stops on the bench, once |
| confirmation | 300–359 heavy, 300–314 arm | Full voltage on a falling joint, once |
| confirmation | 400–459 heavy, 400–429 arm | Healthy random moves, once |
| confirmation | 2400–2459, and 2500–2529 at 15:1 | Partial voltage on a falling joint, once |
| confirmation | 23000–23199 | x1 at 2 times again, because 2 was chosen after the first scores were seen |
| confirmation | 24000–24059 | Motors and boards exchanged |
| confirmation | 25000–25059 | M83 without the speed cap, then held to three lower speeds |

A first bench run on development machines was thrown away. Its machines had no eased work and one motor was set up wrongly, so it never ran.

## Two versions of the patch

A review found that damage to the number of steps blinded the first version, and that damage to the limit was accepted as correct at the next motor start. The first version also shared its fault number with another patch. The patch here is the repaired one.

- `results/build.json` and `build/currentcheck-r2`: repaired. `results/build_first.json` and `build/currentcheck`: first.
- The falling joints at full voltage (`joint*.json`) and the first false-stop counts (`stops.json`: `tune`, `choose`, `score`, `moves`) ran the first version. Rows there show fault 67. All emulator results ran the repaired one.
- `results/same_rule.json`: 240 bench runs and 12 falling joints with both. 49 of the bench runs stop. Every number is the same but the fault number.

## Substitutions

- `prepare.py` lists every change to the emulator: a planted output, a driver that ignores its off pin, and gain, offset and slow noise on each current channel.
- `joint.py` adds a driver-chip trip to the planted fault of `../faultwire/live.py`, taken once per control step.
- `partial.py` makes the planted output a share of full voltage. It imports `joint.py` and changes nothing there.
- `build.py` compiles the one changed library file for the full image and tells the linker script where to put it. The maker's own build would not need that.
- The false-stop bench runs the patched source compiled for this computer, not the emulator.

## Failures kept

- `results/start_up_stop.json`: the 17th settings group.
- First version of the check needed 80 bytes too much fast memory with everything in. The comparison now runs from flash.
- First version of the planted "amplifier reads half" clipped before halving, so x1 and c1 seemed blind to it. Corrected, and the runs with a wild output measured again. The runs without one stayed far below clipping, so they are the same either way.
