# Second look, counted: moteus in the field

**Eight changes stand, and all are cheap. Keep buying moteus.** Three proposals fall. Most urgent: do not put our stop wire on AUX1 of an n1 r1.2.

Counted 2026-12-23 from [REPORT](REPORT.md) and reviews [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md). Nothing was measured. "Pin" is maker's source `dfd74db`. "Checked" means I opened the source too.

## Stands

| Finding | Final wording | Votes | Evidence | Files |
|---|---|---|---|---|
| 1, 2, 9 | Load nothing older than 1.2.1. Joints with our health and stop wires need the pin, for our patches. Record the git hash | 3 of 3 | Code, release notes. Checked: 1.2.1 is the latest release | EVIDENCE-DRIVES, TELEMETRY, WATCHDOG, PATCHREVIEW |
| 3 | No n1 below 1.1.2. Old turn-off current was about **800 mA**, not 300. Now 200 high side, 100 low side | 3 of 3; 800 from two | Checked: wrong chip's table, `fw/drv8323.cc` | ARCHITECTURE, PACKAGE, EVIDENCE-DRIVES |
| 4 | Regen limit stays off on the battery. Correct the reason: it adds heating current and leaves braking current alone. On a bench supply it may stay, at the price of winding heat | 2 of 3; the third would only fix the sentence | Code, hand sums | PACKAGE:139, MEASURE:69 |
| 5 | Add a series diode to the bench plan. Keep clamp, capacitor and discharge resistor | 3 of 3 | One user's supply tripped. The diode is our design decision, not their cure | BENCHDAY:47 |
| 6 | Cover every n1 against light, without blocking its fan | 3 of 3 | Checked: maker's mechanical guide | PACKAGE, FIRSTJOINT |
| 8 | Ask for n1 r1.3. Never use r1.2 with our wires on AUX1 D and E | 3 of 3 | See below | FAULTWIRE |
| 10 | The c1's AUX1 connector is not fitted: solder it, or use AUX2 A and D. An SPI output sensor needs AUX2 A, so a c1 with both needs AUX1 | 2 of 3 | Design file. Checked: `fw/moteus_controller.cc:469-479` | FAULTWIRE, STOPBOARD |
| 11 | Start check for magnet slip, loose motor wire and unsaved settings. Correct resistance for temperature. No limits yet | 2 of 3 | One arm's log. 17 °C of warming looks like its loose wire | COMMISSIONING, RECOVER |

**Clash settled, finding 8.** Review 3 sees only one loss: a wire that breaks while running. Review 2 says an ordinary stop command fails too. On paper, review 2 is right. On r1.2, two 2 kΩ resistors join both pins through a net the firmware leaves floating (`fw/aux_port.h:840-845`). Our stop board stops by letting go of the wire. The pin then follows the health pulse. Our patch needs two high readings in a row, so it never acts. The start test should catch this, and the reset lead still works.

## One reviewer only, source checked

Details, not votes:

- After restoring settings on an n1, read back `idriven_hs_ma` 200 and `idriven_ls_ma` 100. `--restore-config` skips the tool's repair.
- An n1 reports `hwrev` 0 for r1.2 and 1 for r1.3 (`fw/moteus_hw.cc:243-253`).
- FIRSTJOINT runs an n1 but has no firmware step.

## Fell

- **7, meter pin 2** (2 of 3): right, but not a change. Checked: VETO, RESETSTOP, STOPBOARD and FIRSTJOINT already ask for it.
- **12, three lost drives** (none for a change): no known cause. Keep a line in EVIDENCE-DRIVES.
- **13, surge part** (none for a change): "reset first, cut later" already covers it.
- **Wording, "every release lacks the amplifier fix":** n1 firmware before 1.1.0 lacked that fault, but had the gate fault.
- **Wording, "1.0.0 drops replies":** the [issue](https://github.com/mjbots/moteus/issues/124) shows 1.1.2 bad, not 1.0.0. The correction pass then confirmed 1.0.0 by code reading, so the wording stays with that label.

## Undecided

**Hardware steps are proposals, not approved procedures** ([status](../procedures/README.md)).

| Question | What settles it | Load, priority |
|---|---|---|
| 1.2.1 or the pin on the first, unwired joint? | Unloaded slow sweep through zero current, 50 enables on each | Hardware, high |
| Does an n1 r1.2 ignore the stop command? | Bare board: release the stop wire, watch the health pin | Hardware, high if one arrives |
| Start-check limits? | Plant the four faults in the virtual joint; count false alarms | Light, high |
| Diode rating? One reviewer says 60 V or more | Check the 47.8 V drive limit against the diode's data sheet | Reading, before buying |
