# Revision B component qualification

**[Keep the Ethernet assembly hold](LEADS.md).** The lead-width study covers 1,681 contacts. TI's narrowest leads at U2401 and U2402 can miss paste under the 50 µm placement assumptions. The [updated comparator envelopes](MOLD.md) use controlling inch dimensions at U1103 and U1203.

**[Identify the Ethernet protection chip's underside](ETHERNET.md) before assembly.** At U2402 the ground stencil follows one TI example. A second construction shows a 0.400 mm high center and a 0.200 mm hole. The export check compares both.

**[Check for contact with neighboring pads](NEIGHBORS.md) at all 145 order codes.** The modeled cases include a 15 V terminal reaching a ground print on an isolated converter and a supply terminal reaching the Ethernet reset. Hold assembly until the land, terminal and placement limits are reconciled.

**[Check manufacturer changes by exact order](CHANGES.md).** The assembly site selects the center pad on U801. Check the lot before choosing stencil volume. A disconnected, terminated encoder pair also needs separate fault detection. The manufacturer change review covers all 145 codes and identifies which lack evidence.

**[Check 128 recessed transistor leads and both module sockets](CONTACTS.md).** CadQuery read 24 solids from the supplier model. The old check counted empty space at each tip. The corrected comparison still finds contact under the loose placement assumptions. J2501 pin 52 can miss the paste in a separate trial.

**[Packing checks](PACKING.md) cover all 145 order codes.** Confirm two reel discrepancies and the supply format for U2103. The drawing comparison flags 66 positions for feeder review. Keep the [cleaning process under C2412](SHIELD.md) open.

**[C2412 needs a cleaning and coating review](SHIELD.md).** The 1.85 mm gap between pads hides a 0.4205 mm gap between the shield fill and ground. Keep the mask intact until the assembly process is confirmed.

**The [60 A objective needs a trip and calibration check](SHUNTS.md).** The two solder joints and board copper change the voltage seen by both detectors. A single gain adjustment at room temperature can miss the proposed accuracy even before converter drift.

**The [jack holes agree with Würth's drawing](FIT.md).** A 0.05 mm lateral shift and 0.25° yaw can consume the panel margin. The ten smaller flexible capacitors need the wider gap. Check the [gate diode mask openings](MOLD.md#keep-the-diode-stencil-and-verify-mask-registration) with the proposed assembly process.

**Use PCB `e6318867` after the [voltage reference clearance correction](MOLD.md).** Keep the terminal markings, packing checks, population and actual extracted archive tied to this revision. Older results below explain the changes.

**[Brake current concentrates in an unmatched capacitor](BANK.md).** The 16-position study found 4.36 A in one mixed-age case. Keep the fitted part under review. Compare the actual frequency range with the manufacturer's heating limits.

**The [packing and dimension checks](CARRIERS.md) cover all 37 TI codes.** Corrected dimensions at 12 positions leave the terminal study unchanged. Confirm the actual carrier at six order codes.

**The [five input contacts](SOCKET-POWER.md) can share 1 A only under favorable assumptions.** Unequal path resistances and circulating ground current merit separate review. The [JST header check](ALIGNMENT.md#the-jst-plugs-stand-73-mm-high-in-the-reference-drawing) corrects the mated height on all ten placements.

**The revised [FPGA socket layout](SOCKETS.md) clears 120 contact areas.** Verify the top artwork independently and keep the two-connector mounting exception open.

**A [short on any floating sensor supply](ISOLATED.md) can exceed 6.5 V.** Keep the six modulator supplies on hold. Model the local input capacitor as a separate source of fault energy.

**A missing 3.3 nF part pushed a model above the transistor rating.** [The switching study](SWITCHING.md) links 3,584 waveform comparisons to 132 components. Use the 36-position gate inspection list when reviewing assembly. The physical checks remain open.

**Review [Ethernet and socket alignment](ALIGNMENT.md) with the package drawings.** The dimensional study now covers placement error at 3,900 contacts. Another 128 named pads have separate checks for hole size, placement space, terminal envelope or copper attachment. Keep the manufacturing hold.

**Keep the module power hold.** The [supply check](SUPPLIES.md) covers 385 pin pairs. The [shorted regulator test](CUTOFF.md) shows the 3.3 V supply can exceed the FPGA limit. The [permission check](PERMISSION.md) now includes wiring delay and open-line discharge.

**PCB `741df113` retains 145 component order codes and 1,131 component positions.** The [permission wiring](PERMISSION.md) now keeps the default resistor with an isolated input. Keep the external load support requirement.

**Engineering evidence only.** The acceptance unit is a manufacturer plus its complete order code. Count distinct uses of the same part separately when the circuit changes the relevant voltage, current, timing, cooling or mounting conditions. The [owner scope](../../../REV-B-PLAN.md#component-qualification-for-every-ordering-code) includes the extracted archive. A checked circuit model or catalog match cannot authorize operation.

## The revised board clears a flat Ethernet panel

PCB `7cf915ddb1ef53346ec36cd5e9f12f9f4bba0facf24a311f92f055698d37e8bf` retains the inventory below. The [body check](../independent/CLEARANCE.md) covers all 145 codes. Keep the jack alignment, plug access and [solder process](PRINT.md) open until the case and assembly process are specified.

## Standard resistor values cut the total to 145 ordering codes

PCB `687ca4ddcd1b0acab962263c9b998e04c72c53663b7dbc3fa5b5fd90e2778937` passed the source comparison at all 1,157 electrical references. The 1,177 board positions include 20 mounting holes. The 1,131 components comprise 1,130 fitted parts and R2304 left open. The 4,054 named or connected pads map to 4,053 symbol pins. The 26 test and wire lands account for the two other codes in the parts list. The [logic supply check](LOGIC.md) uses two resistor values already on the board. Check availability of C911 at 130 pF.

The 145 codes comprise 81 small passives, 37 Texas Instruments parts and 27 other components. All 854 small parts have electrical roles. The count includes 78 positions needing event-duration checks and 27 needing repetitive-power checks. Keep the unbounded chassis stress separate. Repeat the comparison on the extracted archive.

## The replacement regulator adds eight positions

PCB `442871826acfaaa6c500f4e6bd2949062f6617484f9fb244b327fa994c7ab2e9` matched 1,157 schematic references, 4,053 pin assignments and 1,177 board positions. The 1,131 component references include one optional termination. The two feature codes and 20 mechanical holes remain separate. The [new regulator](LOGIC.md) uses a small top-side package with eight pads and a dedicated start detector. These additions keep the count at 146 distinct component codes for this trial.

[All 854 small parts](STRESS.md) now have an individual electrical use, a nominal design target and a manufacturer book comparison. The 37 TI codes cover 140 positions and 1,681 pins. The 27 remaining codes cover 137 positions and 639 physical contacts. The [module](MODULE.md) adds a functional comparison of the two sockets. These scopes overlap. The terminal counts also differ from symbol pin totals where a connector uses extra lands. Check the extracted package separately.

## Initial inventory, December 14

For PCB `2b3b2ac82c0eac128a84165e3b2f706b2111746111d6acc449b69e7609072247` the schematic parts list contains 171 grouped rows with 1,149 references. It has 148 distinct manufacturer and identifier pairs. **146 are orderable part identifiers to check.** Two describe board features, covering 14 wire lands and 12 test pads. Keep those features in the reconciliation. Also track 20 mechanical holes outside the electrical bill. The remaining 1,123 component references include one omitted termination, R2304. The same order code is fitted elsewhere. Quantities and identities must be recalculated against the final artifacts.

## Evidence standard

- Use original maker sources for expected order codes, revision, view, dimensions, pin functions, assembly details and limits. Record URL, page or figure and SHA-256. A design symbol can provide an observation only.
- Retain the distinction between recommended operation, a conditional or absolute limit, an assumed stress, a predicted result and a physical measurement. Follow the assumptions and hold points in [the decision record](../../../DECISIONS.md) and [the handoff](../HANDOVER.md).
- Classify each question as verified within scope, partial, discrepancy, unverified or N/A. State the reason and action for gaps, including unavailable drawings, uncertain revisions and inaccessible stress data. Show the omitted population separately.
- Review the [source log](../datasheet-log.md), [passives](../passives.md), [independent drawing checks](../independent/ORIENTATION.md) and [secondary suite](../independent/README.md). These are inputs to the audit. Every archive comparison must use the actual unpacked files.

## The routed board and assembly records agree

PCB `161302fec85f4fd3def8f3c4bf55e32ddfb5f7359682350d2b69f738db0fd7cd` retains the counts above. The live design check matched 4,031 pin assignments including 154 intentional opens. The physical pad count is 4,032 because the Ethernet jack has two shield clips. It compared both assembly options, coordinates, orientation, footprint name, value, full code and each pin to a fresh KiCad export. This checks internal consistency. Independent manufacturer evidence and the final archive comparison are separate steps.

Run these commands from `board/rev-b` with freshly generated schematic, board and electrical reports. Keep the local PDF cache described in [the parts register](../passives.md) and [the solder-pad notes](LANDS.md). All measurements use millimeters except where labeled.

~~~sh
(
  set -e
  source geometry_env.sh
  export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
  python3 -B qualification/inventory.py
  python3 -B qualification/chips.py
  python3 -B qualification/order_families.py
  python3 -B qualification/chip_circuits.py
  python3 -B qualification/bias.py
  python3 -B qualification/rail_caps.py
  python3 -B qualification/logic_supply.py
  python3 -B qualification/ti_audit.py
  python3 -B qualification/outline_read.py
  python3 -B qualification/carriers.py
  python3 -B qualification/module_audit.py
  python3 -B qualification/stencil.py
  python3 -B fields/metal.py
  python3 -B qualification/thermal_pad.py
  python3 -B qualification/disconnect.py
  python3 -B qualification/toll.py
  python3 -B qualification/device_audit.py
  python3 -B qualification/envelope.py
  python3 -B qualification/mold.py
  python3 -B qualification/legend_plot.py
  python3 -B qualification/header_fit.py
  python3 -B qualification/alignment.py
  python3 -B qualification/corner_fit.py
  python3 -B qualification/corner_layout.py
  python3 -B qualification/corner_process.py
  python3 -B fields/rail_budget.py
  python3 -B fields/rails.py --h .14 .07
  python3 -B fields/rails.py --h .05 --nets 3V3 5V DRV15 SAFE12 LINK
  python3 -B fields/rails.py --h .05 --nets GND
  python3 -B fields/rail_result.py
  python3 -B fields/guard_screen.py --strict
  python3 -B fields/inrush.py
  python3 -B qualification/divider_choice.py
  python3 -B qualification/supply_points.py --solve
  python3 -B qualification/fanout.py
  python3 -B qualification/alarm_gap.py
  python3 -B qualification/alarm_options.py
  python3 -B qualification/shorted_buck.py
  independent/run.sh clearance
  independent/run.sh orientation
  python3 -B -m unittest discover -s qualification -p 'tests_*.py'
)
~~~

Read `out/qualification/live/reconciliation.json` first. The [pad comparison](LANDS.md) now uses 81 maker sheets for 854 placements. The [voltage correction](BIAS.md) covers all 310 X7R capacitor uses. The [TI package and connection checks](TI.md) cover 37 codes and 1,681 pins. The [27 remaining device codes](DEVICES.md) account for 639 more contacts. The [module audit](MODULE.md) links both physical sockets to the Sipeed and Gowin pin lists. The [print study](PRINT.md) checks the entire stencil. The [power transistor check](TOLL.md) reads Infineon's drawing vectors and compares the actual copper. Read the pin-level exceptions and printing limits before considering an assembly process. All evidence here is calculated or read from drawings. Real parts and process tolerances remain untested.

## Check the complete brake capacitor bank

Start from the current filled geometry and inventory. Run these commands from `board/rev-b` in the same geometry environment as the main suite. Use one heavy process at a time.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for h in .14 .07
do
  for rail in LINK GND
  do
    python3 -B qualification/bank_ports.py --rail "$rail" --h "$h" || exit 1
  done
done
for step in tests_bank brake_margin bank_ripple bank_motion tests_spectrum bank_spectrum bank_mix bank_choices
do
  python3 -B "qualification/$step.py" || exit 1
done
~~~

Use [the modeled stop cases and limits](BANK.md) to interpret the results. The two simulated component populations do not authorize a substitution.
