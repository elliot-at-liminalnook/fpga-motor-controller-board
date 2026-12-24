# Second opinion 3: do the proposed changes help a builder?

**Five changes deserve action, all cheap. The main gap: the report corrects many pages, but not [FIRSTJOINT](../../topics/FIRSTJOINT.md).** That checklist runs a loaded moteus n1 first, and it has no firmware step and no light cover.

Desk review of [REPORT](REPORT.md), 2026-12-23. I assumed each finding was true and asked what the change does. I read our pages and the pinned maker's source, commit `dfd74db`. I opened no web page. Nothing was run or measured. I did not read the other second opinions.

## Verdicts

| Finding | Proposed change | Verdict | Short reason |
|---|---|---|---|
| 1, 2, 9 | Three firmware floors; the pin for joints with our wires; record the hash | **Uphold with correction** | One floor does the work of three: 1.2.1, or our pin. The rule leaves out the first joint |
| 3 | n1 at 1.1.2 or newer | **Uphold with correction** | The version alone is not enough. Two of our own repair steps can leave or bring back the old setting |
| 4 | Leave the regen limit off, correct the reason | **Not upheld as a design change** | The setting stays as it is. Correct the sentence |
| 5 | Series diode in the bench-day plan | **Uphold with correction** | It moves where the voltage must be measured |
| 6 | Cover every n1; ask for r1.3 | **Uphold with correction** | The first joint uses an n1. The cover must not block its fan |
| 7 | Meter pin 2 on every board | **Not upheld as a change** | Already in four pages |
| 8 | Refuse n1 r1.2 | **Uphold with correction** | The drive reports its own revision, so read it |
| 10 | c1 AUX1 needs soldering; AUX2 is the other way | **Not upheld for the first tests** | True, but the AUX2 route costs the output sensor's connection |
| 11 | Start check for four set-up faults | **Not upheld yet** | No test or limit is given, and part of it exists |
| 12 | List three lost boards | **Not upheld as a change** | No known cause, so nothing to do differently |
| 13 | Surge part passes 54 V | **Not upheld as a change** | The stop order already avoids relying on it |

## Upheld, with corrections

### Firmware: one floor, and put it in the first checklist (findings 1, 2, 9)

- **One rule is simpler.** 1.2.1 is later than 0.1-20260505, 1.1.2 and 1.2.0. It therefore covers the crash fix, the n1 fix and the lost-reply fix. Three separate floors only add ways to get it wrong.
- **The rule has a hole.** The report gives 1.2.1 to unloaded tests and the pin to joints with our health and stop wires. The first joint is loaded and has no such wires, so neither case fits.
- **My proposal:** use 1.2.1 there. The pin is needed for our patches. It also carries new features that no release has had.
- **What that costs:** a possible current step near zero. By the report's own sum, one count at our heavy joint is 0.067 N·m. Against the 17.3 N·m load that is 0.067 ÷ 17.3 = 0.4%. It matters for a light touch, not for holding an arm. The real step is "multi-count", size unpublished. I did not work it out for the n1.
- **Not handled today:** I searched FIRSTJOINT, BENCHDAY, MEASURE and STARTER for an update step and found none.
- **Recording the hash** costs one command. The tool already reports it (`moteus_tool.py:1248`).

### n1 gate setting: read it back, do not trust the version (finding 3)

The repair is done by the update tool on the computer, not by the firmware. `do_flash` passes the old settings through `fix_config` (`moteus_tool.py:1390-1391`). Two steps in [PATCHREVIEW](../../topics/PATCHREVIEW.md) go around it:

- **Programming through the SWD plug** leaves the saved settings alone. An old n1 keeps its old values.
- **`--restore-config before.cfg`** writes each line as it stands (`moteus_tool.py:1273-1294`). If that file was saved under old firmware, the old values come back.

**Do instead:** after every flash or restore of an n1, read `drv8323_conf.idriven_hs_ma` and `idriven_ls_ma`. They should be 200 and 100 (`moteus_tool.py:183-188`). This also catches a setting that somebody changed by hand. Save a new `before.cfg` after the first update.

Confidence: high on the code path. No board was tried.

### Bench diode (finding 5)

- **The gap is real.** MEASURE safety step 4 and FIRSTJOINT step 8 name the diode. BENCHDAY and its program `steps.py` name only the clamp.
- **It fixes the supply trip.** Returned current can no longer reach the supply. The clamp then has to take the energy, so the plan must keep both.
- **New failure.** After switch-off the drive side stays charged behind the diode, while the supply's display can read 0 V. BENCHDAY tells people to wait until "the meter reads close to 0 V". It must say: measure at the drive's terminals. Fit the discharge resistor there too.
- **Place matters.** Put the diode at the supply's output, before the stop board. The stop board's switch conducts backwards by itself (STOPBOARD, "Supply branch"), so it does not block returned current.
- **Do not copy the 30 V setting as the main cure.** It works only while the drive's program runs. The report's own sum shows it burns just 21 W at 27.6 V in our motor.
- The bench report in this library asks for the same diode. Count it as one change.

### n1 light cover (finding 6)

- **No page outside this library mentions it.** The maker's text is plain (`docs/guides/mechanical-setup.md:28-32`).
- **It affects the first joint,** which uses an n1. The report names only PACKAGE.
- **New failure:** PACKAGE gives the n1 a fan. A closed cover can stop the air. Use an opaque housing with a shaded air path, or the maker's other option, opaque epoxy on the regulator chip alone.
- Covering every n1 is right whatever the part is. The ADP5301 argument is not needed.

### n1 revision (finding 8)

- **The start test already refuses an r1.2.** It opens the stop wire and wants the pulses to end. The remaining loss is a wire that breaks while running.
- **Cheaper check:** the firmware measures the revision. It reports `hwrev` 0 for r1.2 and 1 for r1.3 (`fw/moteus_hw.cc:243-253`, `fw/firmware_info.cc:35-36`). Read it on arrival, before any wiring.
- **It is not a first-build matter.** The first joint has no health or stop wires.

## Not upheld

**4, regen limit.** PACKAGE already has the setting off, and it stays off. The stated reason is wrong and should be corrected. The 85 A case through flux braking needs more than 44.8 V, and the clamp is designed to hold 42.3 V. It is therefore a case for a failed clamp. MEASURE step 5 suggests a limit near 0 for a bench supply. That can stay: with a low current limit I, the total is at most √2 × I.

**7, pin 2.** VETO line 77, RESETSTOP line 165, STOPBOARD line 77 and FIRSTJOINT step 11 already ask for the meter check. Keep them.

**10, c1 connector.** The c1 is undecided, and its first test uses AUX2 for the serial wire. Nothing changes now. Add one warning to FAULTWIRE: on AUX2 only pins A, B and C carry the fast sensor bus, SPI (`fw/moteus_controller.cc:469-479`). Moving the wires to A and D takes pin A. The MA600 output sensor that FAULTWIRE puts on AUX2 then probably cannot use SPI. So a c1 with both needs the soldered AUX1.

**11, start check.** The four faults are real on one arm. But the report gives no test, limit or false-alarm rate. Its own log shows one resistance rising 32% with no cause found, so a resistance limit could refuse good joints. GUARDPACK already treats small slips and slow wear as set-up tests. The report's light experiment should come first. The library's angle report already asks for a magnet that is held by shape, not glue alone.

**12, lost boards.** Worth a line in the evidence page. No cause is established, so no builder can act on it.

**13, surge part.** The report itself says the rule stands: reset first, cut the supply later. RESETSTOP already shows the voltage passing 54 V when that order is broken.

## What I could not check

- Which firmware or board revision shops ship today.
- The web sources behind findings 1, 3, 5, 6, 9, 11 and 12. I took them as true, as this review asks.
- Whether 1.2.1 really holds everything claimed. It is not in our saved copy, so I relied on the report.
