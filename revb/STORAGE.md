# Diode recovery sensitivity

The source-return simulations omit body diode storage. [Infineon IPB029N15NM6 revision 2.0, Table 7](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipb029n15nm6-datasheet-en.pdf#page=5) gives design values at 50 A and 75 V. At 500 A/µs the typical and maximum recovery charges are 220 and 440 nC with times of 44 and 88 ns. At 1,000 A/µs they are 410 and 820 nC with times of 40 and 80 ns. The table identifies these as design figures without production testing.

The [isolated model](diode_storage.py) fits a transit time from a linear falling current, starting with equilibrium stored charge. For slope s and time x beyond the current zero, charge depletion occurs when x = τ(1 − exp(−(50/s+x)/τ)). A triangular reverse current then gives charge s x²/2. Fitting total charge in this model does not also fit recovery duration. There is no evidence here for a maximum at different temperatures, currents or slew rates. The model has no calibrated soft recovery tail. Treat the full charge as a sensitivity when added to nonlinear output capacitance because measured recovery can include displacement current. Never use this fit to claim safe operation.

The numerical check uses an isolated diode with a 50 A initial current and a programmed current ramp. A separate clamp begins to conduct beyond 75 V reverse bias. Compare integrated reverse charge at two time steps to the fitted triangle, and retain the voltage zero crossing separately from the manufacturer's recovery time. The analytical fits are 30.07 and 43.64 ns at 500 A/µs and 31.12 and 47.61 ns at 1,000 A/µs. They are model parameters.

The [eight isolated runs](evidence/storage.csv) at 244751f agreed with the analytical target within 0.13% at a 0.1 ns step. Halving the step from 0.2 ns changed charge by at most 0.81 nC. The voltage crossed zero within 0.04 ns of the predicted depletion time. For the 820 nC fit the crossing was 40.53 ns, while the data sheet lists an 80 ns maximum recovery time. Those two timing definitions are different. This verifies the numerical charge fit only.

The [bridge experiment](diode_bridge.py) brackets that sensitivity with 30 and 48 ns versus zero added transit time. It uses the same nominal 50.4 V conditions as the [gate return comparison](RETURNS.md#ordinary-operation-at-504-v), retaining both signs, both currents, both resistors, two total inductances and the outer two tap positions. The ideal current monitor is in the idle diode alone. Its reverse charge integral includes all reverse excursions before the turn-off command. The diode energy column is net terminal work over the complete record. It includes reversible storage and is not a calorimetric loss measurement. Require comparison with the zero-storage baseline, convergence across step and method and a separate check on actual recovery shape before design use. The [288 trials](evidence/diode.csv) at 4d2e7e4 had 41 transient failures, 39 with negative load. The [group comparison](evidence/diode-summary.csv) retains every failure.

| Transit time | Consistent | Disagree | Incomplete | Complete groups at or above 150 V |
|---|---|---|---|---|
| 0 ns | 32 | 0 | 0 | 0 |
| 30 ns | 0 | 17 | 15 | 2 |
| 48 ns | 0 | 14 | 18 | 10 |

**Reopen the ordinary switching question.** All 32 zero-storage groups reproduced the earlier comparison. All 31 complete groups with storage failed recovery charge agreement even though voltage spreads stayed below 0.13 V. At 10 Ω with 5 nH and a 0.25 nH shared return, the 48 ns sensitivity reached 193.82 V at 30 A and 222.18 V at 60 A. Those voltage demands exceed the modeled device rating even without a branch fault. The circuit omits breakdown and the recovery shape is uncalibrated. They indicate a design risk, not predicted physical peaks. Keep [prior ordinary results](RETURNS.md#ordinary-operation-at-504-v) as a zero-storage comparison only. Do not use them as evidence of margin or as a bound on heating.

## Testing damping across each switch

The first 10 Ω, 30 A, 48 ns bridge case gave peak voltages near 167 V in all three solves. Integrated reverse charge ranged from 937 to 21,834 nC. **The case fails numerical agreement.** Rectifying every excursion amplifies the impact of numerical oscillations. A repeated voltage excursion is a warning even when charge cannot be trusted.

The [separate trial](snubber.py) keeps the original local rail damping, 2 nH source, 0.25 nH shared return and 48 ns storage assumption. It tests a series resistor and capacitor across each switch at the external terminals, with 1 nH connection inductance. Three alternatives share the same drivers and load conditions. They use no added components, 2 Ω and 2.2 nF, or 2 Ω and 4.7 nF. The test counts added resistor heat, branch current and capacitor voltage and checks charge balance at each added capacitor.

Repeat with Gear at 0.1 and 0.05 ns and trapezoidal integration at 0.05 ns with XMU 0.495. The ngspice 46 manual section 11.1.4 describes this slight numerical damping and the risk of hiding physical ringing. The installed solver is version 47. Retain the original undamped failures. Require the same 0.2 V, 0.2 A and 2 µJ spread limits including new channels, 0.5% charge and flux residuals, 0.5 V final gate magnitude and recovery charge spread at most the larger of 1 nC or 1%. This experiment is pending and cannot qualify the hardware.

The [first damping run](evidence/rc.csv) at 3268b4d left [all 24 groups incomplete](evidence/rc-summary.csv). Many solves aborted during the artificial initial load ramp before the gate pulse. Recheck with a direct loaded DC starting point, retaining the exact initial gate, current and freewheel checks.

## Solver diagnosis

Of 72 runs per condition, the initial series failed 60, [alternate normalization and settling](evidence/rc2.csv) failed 72 and [direct DC](evidence/rcdc.csv) failed 63. Their [combined evidence](evidence/rc-retry.csv) leaves 23 missing groups and one with disagreement. Individual probes varying current and relative tolerances, diode resistance, integration step, bypass, matrix solver and charge representation did not reliably converge. No results from those probes are used for selection.

To test sensitivity to subtracting two voltages near 50 V at a conducting junction, the [next deck](diode_bridge.py) takes the idle diode anode or cathode as numerical zero. The old ground becomes a floating return with all physical connections preserved. The auxiliary charge integrators use only voltage differences. The gate and source probes, local capacitor and added capacitors are still measured differentially. A DC starting hint dependent on the previous ground is omitted. Every initial-state check is retained.

Use Gear at 0.1 and 0.05 ns and a distinct 0.05 ns trapezoidal trial with XMU 0.475. The stronger numerical damping could suppress real ringing, so keep the earlier failures separate. Within this new family compare all completed trials, requiring both methods, both steps and unchanged numerical agreement limits. No such numerical comparison validates actual device recovery.

## First matched comparisons

With the numerical reference at the [anode](evidence/anode.csv), [cathode](evidence/cathode.csv) and [cathode at five times integrator scale](evidence/cathode5.csv), 144 of 216 attempts passed initial and solver checks. Nine attempts failed the initial bias check and 63 failed during simulation. Pooling all successful observations produced [20 consistent groups](evidence/relative5.csv) and four incomplete groups. Below are separate maxima over **both directions of 60 A** for groups with all three solver settings available.

| Gate Ω | Added nF per switch | Drain V | Idle gate V | Driven channel A | Channel µJ | Both added resistors µJ |
|---|---|---|---|---|---|---|
| 10 | 0 | 189.36 | 3.15 | 136.34 | 160.57 | 0 |
| 10 | 2.2 | 137.70 | 3.03 | 138.71 | 154.31 | 20.58 |
| 10 | 4.7 | 132.21 | 3.13 | 139.71 | 150.90 | 29.73 |
| 15 | 2.2 | 119.86 | 2.82 | 128.38 | 213.71 | 14.51 |
| 15 | 4.7 | 115.03 | 2.91 | 129.29 | 210.22 | 22.14 |

The 15 Ω no-addition case lacks the positive direction here. **Keep 2.2 nF with both gate values for sensitivity testing.** At 10 Ω it reduced modeled peak stress by about 52 V. Increasing to 4.7 nF gained another 5.5 V but raised peak current in the added branch from 31.91 to 38.72 A and added about 9 µJ per event in its resistors. This is a real cost and routing question for six switches per axis. Energy excludes any change to driver demand and cannot bound physical dissipation. Peak channel current is a transient, distinct from phase or battery current. The model has no verified hot idle threshold, device avalanche or actual clamp response. No candidate is approved.

## Closing the numerical gaps

The [four repeated groups](evidence/relative-all.csv) used three more charge normalizations, repeating all methods and steps in each. Three cases still lacked evidence, all at −30 A. The [last nine runs](evidence/hint.csv) used a DC starting guess for Newton iteration. With the upper drain as the numerical reference, the return is initially about −50.445 V because 30 A flows back through 1.5 mΩ. The diode raises the phase terminal and idle upper gate to about +0.86 V. These hints impose no transient voltage. The original current, gate and freewheel checks still apply.

[All 24 groups](evidence/relative-final.csv) now agree numerically **within the re-referenced study**. Of 261 attempted solves, 163 completed and 98 failed validation or simulation. The largest spreads were 0.085 V, 0.027 A, 0.118 µJ and 8.80 nC rounded up. The largest charge or flux residual was below 0.020%. No earlier failure was reclassified. Six of eight cases without the switch network still exceeded 150 V. The positive 60 A case at 15 Ω reached 164.59 V. Neither capacitor value exceeded 150 V in these sixteen damped cases. This is a model comparison under one layout assumption. It does not clear the original storage disagreements, hot switching, fault operation, actual layout or component stress.

## Local heating in the switching transistor

The earlier thermal budget put estimated switching losses on the shared plate but omitted their local temperature rise at the transistor. [The revised model](thermal_policy.py) adds a local term without counting the same power twice at the plate. [The comparison](snubber_heat.py) uses the highest driven-channel µJ/A ratio across the four 30 and 60 A cases per network. Assume one such event in the hottest phase each cycle at 20 kHz. The shared term uses the largest sum of channel, rail damping and switch resistor energies per amp and twice phase amplitude. This follows the earlier absolute sine sum estimate.

[Steady and transient results](evidence/snubber-heat.csv) for the 2.2 nF case below use 45 °C ambient, 1.4 times channel resistance, both axes active, a 3 K/W local path and the provisional 110 °C comparison point.

| Gate Ω | Added local rise at 30 A | Dual 30 A on 2 K/W frame | Dual 30 A on 1 K/W sink | Shared path at 30 A crossing | Dual 60 A from cold on frame |
|---|---|---|---|---|---|
| 10 | 4.63 °C | 122.17 °C | 93.46 °C | 1.58 K/W | 142 ms |
| 15 | 6.41 °C | 127.57 °C | 97.05 °C | 1.42 K/W | 130 ms |

At the original resistance the frame estimates are 109.21 and 114.61 °C. With the hotter resistance and a degraded 5 K/W path, even the 9 N·m holding example crosses 110 °C in steady state. A guaranteed independent support path remains essential. Cooling, 2 s plate and 0.1 s local time constants, equal phase duty, load, timing and energy scaling are assumptions. The local screen assigns peak conduction and switching to the same device. The recorded channel heat includes some conduction already. The model omits diode loss, driver demand, thermal coupling at the small resistors and low-current deviations from linear scaling. No new current or time rating follows.

## Can the other switch turn on?

[Infineon Table 4](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipb029n15nm6-datasheet-en.pdf#page=4) gives 3.0, 3.5 and 4.0 V minimum, typical and maximum threshold at 25 °C and 276 µA. This is a small-current test. In the [idle-side experiment](idle.py) only the idle transistor's square-law threshold changes, keeping the driven device, 2.2 nF network, 0.25 nH shared source path and 48 ns storage fixed. The 2.5 V case is hypothetical and does not represent a specified hot limit.

[Anode](evidence/idle-anode.csv) and [cathode](evidence/idle-cathode.csv) referencing produced 137 successful runs and seven failures. [All 24 combinations](evidence/idle-summary.csv) met the numerical comparison criteria. The original 3.5 V model gave zero idle channel current. With 1 nH at the gate clamp and the 3.0 V threshold, 10 Ω reached 9.86 mA and 15 Ω gave zero. With 2.5 V, the modeled peak rose to 3.50 A and 1.36 A respectively. Reducing clamp inductance to 0.25 nH did not fix this. Those peaks rose slightly to 3.64 and 1.48 A. The largest estimated idle-channel energy in a record was 1.56 µJ. This isolates a sensitivity in the simplified transfer curve. It cannot specify real cross-conduction, dead time or acceptable peak current.

## A smaller voltage spike can hide unwanted turn-on

**Keep the shared gate return short even with switch damping.** With the 3.0 V idle threshold, 10 Ω drive, 1 nH clamp and the same 2.2 nF components, increasing the shared portion of each 2 nH source connection reduced peak drain voltage but increased unwanted conduction. At ±60 A the largest peak went from 137.70 V at 0.25 nH shared to 125.84 V at 0.5 nH and 106.13 V at 1 nH. Over those same steps the largest modeled idle current rose from 0.010 A to 18.36 A and then 70.84 A. Increasing drive resistance to 15 Ω still gave 54.72 A at 1 nH. A conducting second device is an unacceptable way to absorb a spike.

The [anode](evidence/tap-anode.csv) and [cathode](evidence/tap-cathode.csv) trials had seven solver failures. [Seven groups agreed](evidence/tap-summary.csv). The 15 Ω negative case at 0.5 nH was incomplete. All four 1.5 nH cases exceeded the 0.2 A agreement tolerance. None is counted as passing. These assumed inductances require physical verification. The earlier zero-storage curves do not bound this effect.

## Bias on the idle transistor

For the 2.5 V threshold sensitivity, drive only the idle gate toward −2 V with its clamp tied to that same supply. Leave the switching device at 0 to 12 V. With the 0.25 nH shared source path, the calculated unwanted channel current disappeared for both resistors and polarities. At 1 nH the idle device still carried 37.62 A with 10 Ω in the positive case and up to 22.41 A with 15 Ω. Do not use a negative supply as a substitute for reducing shared inductance.

The [anode](evidence/bias-anode.csv) and [cathode](evidence/bias-cathode.csv) studies had 21 solver failures. [22 comparisons](evidence/bias-summary.csv) agreed. Two 10 Ω, −60 A cases at −2 V were incomplete, with 0.5 and 1 nH shared. This is an ideal supply sensitivity, without a design for creating or monitoring that rail. It excludes the change in drive timing that would occur if both gates used that supply.

## How much does the low-current loss assumption matter?

[Eight additional light-load groups](evidence/light-full.csv) used the original 0 to 12 V drive, 3.5 V threshold, 1 nH clamp and 2.2 nF switch network. The [first comparison](evidence/light-summary.csv) was missing both 10 Ω cases at 5 A. Two repeats with different charge scaling completed the grid. Across 96 attempts 51 succeeded. The 10 Ω channel, damping and added resistors consumed about 30 µJ per recorded event at 5 A. Scaling the 60 A result down linearly would predict only 21 µJ.

The [angle sweep](snubber_heat.py) interpolates the larger loss from the two polarities at 5, 15, 30 and 60 A. Below 5 A the alternatives taper to zero or retain the 5 A loss. One channel carries the hottest phase and its peer independently maximizes plate heating. Comparing 0.5° and 0.05° grids changed peak temperature by less than 0.005 °C.

[Steady temperatures](evidence/phase-heat.csv) use the 2 K/W frame, 45 °C ambient and 1.4 resistance factor. At 5 A the two assumptions raise the estimate by 1.54 to 4.31 °C over the earlier linear screen. At the example holding current the increase is 0.45 to 1.35 °C. At 30 A the angle results are 121.68 and 126.08 °C for 10 and 15 Ω. Both exceed the provisional 110 °C point. For sustained 60 A even the local rise alone exceeds available headroom, so the required cooling path is blank. The extreme temperatures are mathematical extrapolations outside useful operation. The 60 A goal is a burst goal.

## Both gates on the same supplies

Give both drivers the same ideal −2 to 12 V range. Retain the 2.5 V idle threshold, 2 nH total source path, 1 nH idle clamp connection, 48 ns transit time and the 2 Ω, 2.2 nF, 1 nH network across each transistor. Test ±60 A with 0.25 and 0.5 nH shared paths. The 50.4 V case represents a full pack and 60.3 V is elevated link stress.

[Eleven of sixteen groups agreed](evidence/dual-full.csv). The 10 Ω model reached 156.62 V under stress. With 15 Ω all four full-pack cases stayed below 120 V and both positive stress cases stayed below 139 V. Those six groups showed no idle channel current. Neither resistor has complete reverse-current stress coverage. The [first comparison](evidence/dual-summary.csv) and a repeat with different charge scaling and DC starting guesses have the same five gaps. Across 144 solves 65 failed. A missing comparison gives no margin credit.

The slower edge warrants further study. Its costs include additional heat and a separate negative supply with startup, undervoltage and loss-of-bias behavior to validate. The phase temperature estimates above still use 0 to 12 V. No timing, cooling or voltage rating changes follow from this screen.

## Branch fault with both gates biased

[The combined trial](storage_trip.py) uses the same component assumptions as the two-rail comparison above. The gate command rises after 500 ns and the 0.5 µH branch connects after 1.5 µs. The mask path is unavailable. The surviving active driver shutdown uses the late detector threshold, 40 ns filter and 55 ns transport delay. Compare the largest voltage over the entire simulation with the maximum from branch closure onward. The fault current column uses the imposed 60 A plus the new branch current. The detector sees this sum only. It cannot establish immunity to recovery pulses at a real shunt.

The moving numerical reference preserves the reflected power branch and its voltage sense together. Keep the existing branch flux, initial ramp, pre-fault conduction, latch, delay and transfer checks. Compare voltage, current, time, channel energy and rail damping with the same tolerances as the earlier source trip study, checking final gate voltage relative to −2 V. This trial does not check the added capacitors' loss or recovery charge agreement. Shutdown ends channel conduction while residual branch current can still flow.

The [first 96 runs](evidence/trip-summary.csv) gave three comparisons. Two repeats with alternate charge scaling brought the [combined count](evidence/trip-full.csv) to six of sixteen. There were 126 solver failures in 192 attempts. No elevated-link group completed. At 50.4 V with 0.25 nH shared, both directions agreed for each resistor. The largest voltage came at ordinary turn-on. The maxima below include only those matched cases.

| Gate Ω | Whole record V | During fault V | Sensed A | Time to transfer ns | Driven channel fault µJ | Residual branch A |
|---|---|---|---|---|---|---|
| 10 | 137.68 | 109.50 | 89.61 | 334.0 | 96.82 | 25.48 |
| 15 | 119.85 | 100.64 | 92.31 | 373.0 | 139.49 | 28.15 |

These are rounded upward. Both exceed the ±80 A measurement range. The slower drive reduces voltage at the cost of more fault energy and current. Keep [wider sensing](RECOVERY.md#separate-detection-speed-from-measurement-range) as a diagnostic option. It cannot protect a switch against the additional energy. No evidence here establishes survival or independent interruption. Retain the unresolved [anode](evidence/trip-anode.csv), [cathode](evidence/trip-cathode.csv), [rescaled](evidence/trip-anode5.csv) and [DC hint](evidence/trip-hint.csv) attempts.

## Does repeated boost leave enough holding current?

With both motors demanding 60 A for the first 240 ms of each second and 30 A otherwise, **every fixed schedule exceeded the provisional 110 °C point**. The [adaptive comparison](evidence/heat-reserve.csv) used 45 °C initial and ambient, 1.4 times resistance, 2 s plate and 0.1 s junction constants, and a 9 N·m holding example. Over ten seconds the 15 Ω, 1 K/W example first reduced current at 155 ms and supplied full boost for a total of 373 ms. Its average amplitude was 32.66 A. At 2 K/W it first reduced at 128 ms, averaged 25.81 A and spent 8.46 s below 30 A.

The [loss envelope](heat_reserve.py) uses 5 A switching loss as an intercept on each phase, even at zero, and a slope covering all four interpolated load points. It bounds the assumed interpolation without relying on a particular rotor angle. It does not bound actual device losses. The separate local and plate maxima can overestimate heating. The original 0 to 12 V drive, idealized cooling and loss exclusions still apply. The 5 and 2.5 ms calculations agreed within 0.01 °C and 0.05 A mean. The allocator now returns an immutable ceiling. Editing a submitted request previously changed an already granted ceiling. No operational boost duration, unlimited holding or unpowered support follows from this study.

## Reverse stress with smaller numerical integrators

**Keep the slower 15 Ω candidate for comparison.** Both directions of current now have matched simulations at both link voltages and both shared inductances for this option. At 50.4 V its worst ordinary switching peak is 119.89 V rounded up. At 60.3 V it rises to 138.46 V, leaving only 11.54 V to the device rating in this model. The 10 Ω alternative exceeds 150 V in both directions at the elevated link and 0.25 nH shared. That excess already appears at ordinary turn-on before a fault can trigger shutdown. The elevated link is a stress case, not the operating target.

**Why more runs completed.** Starting with 15fe641, change only how the [charge calculation](commutation.py) is represented. For a nonlinear charge Q in nanocoulombs, drive a separate numerical capacitor of s nanofarads to Q/s volts. Its current is still dQ/dt. The large voltages in this separate calculation are numerical variables only. Earlier s values of 1, 3 or 5 sometimes exhausted the solver at the first gate edge. A smaller maximum step and tighter relative tolerance also failed in spot checks. Use 0.1 and 0.01 for both full grids with the idle diode anode at numerical zero. Keep the circuit, physical capacitors and acceptance tolerances unchanged. Compare **all** completed solutions with the original runs, including overlaps and every earlier unresolved group.

[Ordinary switching](evidence/dual-reduced.csv) improved from 11 to 14 of 16 comparisons. Nine of 96 new attempts failed across [0.1](evidence/dual-0.1.csv) and [0.01](evidence/dual-0.01.csv). The two remaining missing groups both use −60 A and 10 Ω, at 50.4 V with 0.25 nH shared and at 60.3 V with 0.5 nH. The largest matched voltage was 156.80 V. For 10 Ω and 0.5 nH the positive stress case also had 0.202 A of unintended idle channel conduction. All eight 15 Ω groups showed zero in the modeled idle channel.

[Combined branch faults](evidence/trip-reduced.csv) improved from six to all 16 numerical comparisons, with ten failed attempts in the additional [0.1](evidence/trip-0.1.csv) and [0.01](evidence/trip-0.01.csv) runs. The following are maxima across both directions and both shared paths, rounded up. Different rows can supply different column maxima. The whole-record peak came before the fault in every case.

| Link V | Gate Ω | Whole record V | During fault V | Sensed A | Transfer ns | Driven channel fault µJ | Branch current at end A |
|---|---|---|---|---|---|---|---|
| 50.4 | 10 | 137.68 | 109.50 | 89.61 | 336.4 | 103.84 | 25.48 |
| 50.4 | 15 | 119.85 | 100.64 | 92.31 | 375.2 | 146.53 | 28.15 |
| 60.3 | 10 | 156.80 | 120.23 | 93.17 | 315.2 | 114.70 | 28.87 |
| 60.3 | 15 | 138.43 | 111.75 | 96.45 | 354.0 | 164.29 | 32.10 |

At the elevated link the 15 Ω option increases the largest simulated channel fault energy by about 43%. In neither option does ending conduction isolate the branch. Check that return current and its remaining magnetic energy have a real path. No comparison validates the clamp, actual sensing, device breakdown, energy limit or component survival. The model omits temperature dependence of the recovery charge and does not establish physical independence of either protection path.

[Four additional repeats](evidence/dual-gaps.csv) covered all three methods for both missing groups using the cathode reference, with and without an initial voltage hint. Seven of 24 solves failed. The 50.4 V group now agrees at 137.74 V rounded up. The 10 Ω negative 60.3 V, 0.5 nH group is still missing. Keep its ordinary switching record separate from the completed branch-fault comparison.

## Damping connection length

**Prioritize a short connection before adding capacitance.** In the 15 Ω model the extra path from each transistor to its damping resistor and capacitor can consume almost all the voltage margin. [The comparison](damping_lead.py) fixes the shared source path at 0.25 nH and the idle clamp at 1 nH. Vary the series path in each 2 Ω damping branch from 1 to 3 to 5 nH with ±60 A. The numbers describe assumed inductance. There is no tested board length or extracted routing here.

All positive-current groups in the [first pass](evidence/lead-summary.csv) agreed. At 60.3 V the 2.2 nF example went from 138.25 to 143.43 to 148.80 V. With 4.7 nF it went from 133.19 to 141.01 to 147.52 V. At 5 nH the larger capacitor saved only 1.28 V while the energy in the pair of damping resistors rose from 22.04 to 33.18 µJ per modeled switching event. At 1 nH it saved 5.06 V and peak damping current rose from 32.10 to 39.05 A. Larger capacitance also needs a pulse-current and heat budget. The gate driver and damping path still need device-specific models and measured waveforms.

[All 24 comparisons](evidence/lead-full.csv) agreed after repeating all six incomplete groups at three charge scales with the cathode reference. Twelve of 126 attempts failed. All 12 original 2.2 nF, 1 nH control traces matched the corresponding 0.1 scale outputs. At −60 A and 60.3 V, increasing the path from 1 to 5 nH raised the 2.2 nF peak from 138.42 to **148.99 V**. Even 4.7 nF reached 147.72 V at 5 nH. This small modeled gap to 150 V cannot establish a safe maximum. Retain the earlier 246 V fault case with different assumptions. Next extract the full connection loop including returns and capacitor parasitics from a candidate layout before sizing the damping parts.
