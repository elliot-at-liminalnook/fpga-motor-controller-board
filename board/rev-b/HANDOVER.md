# Revision B remains on engineering hold

**December 14, 2026 · Revision B stopped on engineering hold.** The independent readback matched the archived board to the source at export. We cannot establish safe shutdown, sustained current, assembly yield or operation with a moving motor. Keep all ten [release gates](../../VERIFICATION.md#acceptance-matrix-for-the-next-run-and-later-qualification) open. No hardware was built, programmed or powered.

## Start with the component report

[Read the findings](out/qualification/report-00381bf9d8ec/SUMMARY.md) · [Search for a part or pin](out/qualification/report-00381bf9d8ec/index.html) · [Filter the audit](out/qualification/report-00381bf9d8ec/checks.csv) · [See the sources](out/qualification/report-00381bf9d8ec/sources.csv) · [Working secondary results](out/independent/results/SUMMARY.md)

Use the [outer checkpoint](out/checkpoint/RevB-H-checkpoint-HOLD-00381bf9d8ec-ee066499d410.zip) for the preserved record. Extract it locally and open `READ-ME-FIRST.md`. The [inner manufacturing ZIP](out/manufacturing/RevB-H-manufacturing-review-HOLD-e631886711e3-00381bf9d8ec.zip) is also available separately. The standalone reader verified that both copies of this ZIP match byte for byte. This is the existing reviewed export retained at the owner's early stop. No later export replaced it.

| Reviewed item | SHA-256 |
|---|---|
| Outer checkpoint, 338 files including its manifest | `ee066499d410472d3a0d38c2bf21b45935e8e919d3682d9b62e8363a4b626c67` |
| Manufacturing review, 169 files including its manifest | `00381bf9d8ec8c7447da411b55bab3c8e160624ffb09b37a10941b5be3a26e93` |
| [Routed board](kicad/RevB-H.kicad_pcb) | `e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6` |

The export used commit `fba1162a5c1467694ce5810fc52523cfffa56d95`. Follow the [archive checks](manufacturing/README.md) to verify either copy. The [component guide](qualification/REPORT.md) explains the records and rebuild. Historical studies describe the revisions they name. Use the evidence in the outer ZIP for this board. Read the [work log](WORKLOG.md) for earlier decisions.

### Coverage and exceptions

- **Assembly.** All 1,157 electrical references and 20 mechanical positions reconciled. The 145 order codes cover 1,130 fitted parts and R2304, which is omitted. The other 26 electrical references identify wire and test pads.
- **Part evidence.** Of 21,489 checks, 7,788 verified the stated scope, 9,347 were partial, 2,064 remain unverified and 2,140 do not apply. The other 150 discrepancies affect 130 positions across 27 codes. Each open row has a next action. These counts include model and document conflicts. They do not estimate assembly yield.
- **Independent checks.** Nine passed within scope. The thermal, signal and motor studies found disagreements. The detector comparison could not finish all simulations. Across 162 individual cases there were 150 passes, nine disagreements, two execution failures and one unsupported calculation at the Ethernet jack holes. The primary [coupled fault study](fields/DETECTOR.md) again solved 20 of 32 cases.
- **Logic.** Six of seven [routing tests](../../revb/evidence/sensor-routes.json) met the checks. The high-power correction fixture had seven calibrated wire segments. The test requires ten. All seven results reproduced the stored record. The complete board interface still needs timing verification.
- **Report limits.** The standalone reader checked the embedded part data against the tables. A syntax check covered the viewer script. The interactive page was not tested in a browser.

## What stopped before delivery

The owner closed B early on December 14 at 17:25 UTC. The earlier 19:48 UTC deadline and the remaining B work were superseded. Use the ZIP pair above as the record of the reviewed design. The copy of `independent/SUMMARY.md` inside the outer ZIP belongs to that export. The standalone reader and eight altered-archive tests ran on this pair before the stop.

Later verification on the same board reached commit `fa4bb8a`. Keep [board checks](out/stabilize-board.log), [supply and current results](out/stabilize-supply.log), [logic tests](out/freeze-logic.log) and [independent results](out/freeze-compare.log) separate from the sealed export. The last two batches returned failure. The routing calibration, detector execution gaps and engineering disagreements remain open. The last runs regenerated and checked a live component report without archive coverage. The [preserved local files](out/checkpoint/close-20261214T1725Z/SHA256SUMS) include the original archives, logs, independent results and later draft.

**Omitted at the owner's direction.** No new manufacturing export, fresh archive comparison, final component report tied to that new export, replacement outer ZIP or post-export verification of those files. The preserved pair predates the final documentation, readme and provenance updates. Use the [standalone reader](manufacturing/read_sealed.py) for it. Comparing it against regenerated live files can reject changed input hashes. Do not treat such a rejection as new verification.

The open issues include a voltage spike above the transistor rating in a missing-capacitor simulation, unresolved reset and supply faults, poor thermal margin, possible early trips below 60 A, low-current offset, [clock return gaps](independent/SI.md), contact and alignment risk, and unpowered load support. A fitted gate at +72 A and 60.3 V reached about 104 V. Removing its 3.3 nF capacitor raised the modeled peak above 200 V. That fault study does not determine the normal operating limit.

## Seven part numbers still need dimensional confirmation

The [component audit](qualification/REPORT.md) verified nominal body and land dimensions within scope for **138 of 145 codes**. The other **32 positions** have the issues below. These counts exclude checks of solder joints, component stress and mechanical fit. No component has complete qualification.

| Full order code | Positions | What would resolve the gap |
|---|---:|---|
| [IPT067N20NM6ATMA1](qualification/CONTACTS.md) | 16 | Confirm the switch lead frame. The device drawing limits H1 to 6.75 mm. The package drawing allows 6.95 mm. Verify the solderable tab and the body position. |
| [C0805J104K1RACAUTO](qualification/LANDS.md) | 10 | Check the edge of the end plating against the pad. The pitch differs from the example by 0.12 mm. A placement model allows 0.14 mm of side overhang. |
| [DF40C-60DS-0.4V(51)](qualification/PACKING.md) | 2 | Resolve the unmated socket height tolerance. The reference drawing allows ±0.20 mm around 1.45 mm. The catalog gives ±0.15 mm. Confirm both connectors can seat together. |
| [LM5013DDAR](qualification/DDA.md) | 1 | Match U701 to its exposed metal pad. Older and current drawings give different sizes. Check the stencil against the supplied version. |
| [LM5164DDAR](qualification/CHANGES.md) | 1 | Confirm the assembly site for U801. TI ties two different underside dimensions to the factory. Identify which applies before deciding on the paste opening. |
| [DP83825IRMQR](qualification/LEADS.md) | 1 | Confirm how far the plastic and solderable corners can extend on U2401. The 50 µm placement trial put reset pin 5 up to 17.25 µm short of the paste. |
| [TPD4E05U06DQAR](qualification/ETHERNET.md) | 1 | Identify which ground pattern U2402 uses. The board has no central drill. Compare the supplied underside with the copper, mask and stencil. |

Two other codes have partial identity evidence. Confirm the 130 pF order `CC0603JRNPO9BN131` and retain the original order declaration for `BAT54H,115`. All identity and size results refer to documents. Nothing was measured on a physical part.

## What could prevent this board from working

| Risk to the robot | Evidence to retain |
|---|---|
| A supply fault reaches the logic even when motor commands stop | [U902 short](qualification/CUTOFF.md), [sensor supplies](qualification/SUPPLIES.md), [reset margin](qualification/STARTUP.md) |
| An overload escapes detection or a healthy joint trips early | [Coupled fault detector](fields/DETECTOR.md), [independent circuit simulation](independent/XYCE.md), [shunt contacts](qualification/SHUNTS.md), [calibration](qualification/TRIM.md) |
| Switching damages a transistor or heats a local part | [Missing gate capacitor](qualification/SWITCHING.md), [brake capacitor bank](qualification/BANK.md), [frame and heatsink](fields/COOLING.md) |
| A small signal is corrupted or feedback stops changing | [Temperature input](fields/TEMP-NOISE.md), [encoder faults](qualification/ENCODERS.md), [motor delay](independent/MOTOR.md) |
| A module cannot seat or a placement misses solder | [Mating sockets](qualification/SOCKETS.md), [socket current](qualification/SOCKET-POWER.md), [lead sizes](qualification/LEADS.md), [potential bridges](qualification/NEIGHBORS.md), [shield cleaning](qualification/SHIELD.md), [changes by lot](qualification/CHANGES.md) |
| Power loss removes load support | [Power and support assumptions](../../revb/RECOVERY.md). Logic tests cannot establish mechanical capture. |

Keep the [logic and coupon studies](../../revb/RESULT.md) separate from the [routed board](README.md). The studies do not establish timing on the selected module or operation of an integrated machine. Keep the fuse, braking, insulation, mechanical support, thermal and assembly holds. Leave Revision A untouched. No purchases, distribution, fabrication, programming or powered work.

## Revision C is active

Continue the [24-hour architecture comparison](../../REV-C-PLAN.md) in this thread. Use the [integrated motor simulation](../../ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) to compare alternatives. Keep the B files, open issues and engineering holds intact.
