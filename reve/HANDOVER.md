# Continue Revision E from the job, the signals and the independent stop

**Take one job through the entire stack before choosing a board.** Keep a motor-independent setup tool, a local response that can be checked, independent electrical permission, a time limit and an incident record. No controller, motion, power stage or catch is approved for physical use.

[Interactive review](../docs/rev-e/index.html) · [Technical findings](../docs/rev-e/FINDINGS.md) · [Gate status](../docs/rev-e/VERIFICATION.md) · [Reproduction commands](README.md) · [Decision record](../DECISIONS.md) · [Owner scope and time](../REV-E-PLAN.md)

## Use the right entry point

| Work | Start here | Boundary |
|---|---|---|
| Using your own motor | [Read-only planner](controller/review.py), [example file](examples/unfamiliar.json) and [guide](../docs/rev-e/BUILDER.md) | Answer a compatibility question without access to a device. No automatic limits or enable operation. |
| Controller implementation | [Control functions](controller), [logic](controller/rtl), [application requirements](../docs/rev-e/TRACE.md) | Deployment sees authorized configuration, timestamped measurements and bounded requests. No hidden plant state. |
| Reference actuator | [Example inputs](examples), [switched leg](../docs/rev-e/RESPONSE.md), [finger](../docs/rev-e/PORT-HAND.md) and [wheel](../docs/rev-e/RIM.md) | The examples challenge the controller. Users can replace their motors, jobs and mechanics. |
| Evaluation and cost | [Laboratory](lab), [reference data](reference), [saved evidence](evidence) and [review source](review) | Keep truth, future disturbances, reference instruments and scoring separate from control. Label any substituted subsystem. |

## Preserve the decisions that prevent false confidence

- **One axis owns an independent job.** Comparisons favor a fast processor per demanding axis, a separate short-circuit path and an independent veto. A small FPGA or a second Arm core each have useful roles. A shared processor or clock cannot supervise its own total failure.
- **Avoid assuming that a valid message means valid motion.** [Two healthy legs](../docs/rev-e/LAND-CHECK.md) needed currents 18.176 A apart under the same host command. The local integer checker recognized both. Freeze both sensors and it also approved the wrong action.
- **Capture the first event.** Record age, permission, proposed and applied command, raw observations, calibration identity and cause. Continue the counterfactual after a warning only in an explicitly labeled laboratory branch. Test actual withdrawal separately.
- **Keep the price and electrical profiles separate.** The $1,204 installed joint example is for an earlier 10:1 motor budget. The [12:1 alternative](../docs/rev-e/LEVER.md) traded speed for current margin. No complete installed price or component-qualified build exists for the revised controller.
- **Retain adverse trials.** A 0.39 gram-force offset, missing input power after cutoff, the wrong reference mass, slow clock error, impact above the tested speed and a shared sensor freeze all threaten a result that looked good in ordinary operation.

## Reopen work in this order when authorized

1. **Unify signal and timing contracts.** Connect an actual drive command, encoder receiver, current measurements, pulse decision, independent assertion and recorder under one clock and workload model. Include an error injected *after* the last comparison. Start with an independently supported virtual load. Block startup on a wrong installation, stale identity or missing witness. Require explicit reset after withdrawal.
2. **Close the power fault loop.** Integrate [drive return excursions](../docs/rev-e/RETURN-PATH.md), [minimum and maximum capacitance](../docs/rev-e/REPLACEMENT.md), [isolation](../docs/rev-e/SHOCK.md), the external lead and motor backfeed. Include the loaded inductance and total worst physical trip time. Reject any case needing a working processor to prevent a destructive current.
3. **Challenge observability.** Test an independent clock, motion witness and loss of each supply. Pair these with a lower-energy application, e.g. a small arm limited by speed, a replaceable contact surface and travel. Treat zero drift, wear, a changing fixture and a legitimate disturbance as separate cases. Test credible support before considering load-bearing motion.
4. **Decide what to buy or design with matched evidence.** Model a configured existing drive with the same sensors, independent supervisor, energy paths and duty. Include service parts, connector and assembly cost. Favor the existing drive if it meets the same task and independence tests at lower installed cost.
5. **Keep measurement requests separate from authority.** Bench work would need later, explicit authorization. The highest-value unknowns are loaded winding inductance and phase convention, detector and switch delays under disturbance, supply opening stress, independent motion timing, force drift under mounting load and actual stopping energy.

## What returned the same result

**Rebuild the native tests before trusting a short test run.** Use the [offline command](README.md#rebuild-the-report-and-run-the-tracked-tests-offline). The page at `2a3e95b6` reproduced byte for byte from Git history and saved data in a separate checkout. The [launcher](lab/verify_study.py) added in `cc70ea77` removes the dependency on a previous simulation run. The clean checkout used the original workstation's installed compilers and Python packages.

| Check | What it establishes |
|---|---|
| Clean checkout with the launcher | 548 tests passed. Two tests need local copies of the ODrive motor specification and moteus-n1 design. Plain discovery before compiling reported 20 skips including whole classes. |
| Original study workspace | 550 tracked tests passed. Broader discovery counted 569 with six expected failures in separate uncommitted tests. These cover missing, stuck or mis-scaled current readings, frozen angle and incorrect startup scale on the bare control path. Retain these as open failures even when a separate observer can detect some cases. |
| Offline report | The 5,492,434-byte page passed Chromium checks at ten widths from 320 to 1,680 pixels. Each run visited 13 screens, exercised 154 motor demand cases and checked seven custom input round trips. These checks compare the presentation to saved results. |
| Engineering results | Repeated 16 selected comparisons across landing, stopping, timing, sensing, motor review, current limits, finger response, personalization and cost. Verified 337 experiment receipts covering 2,489 distinct inputs and outputs. Other saved results retain their original evidence level. |

The earlier C documentation check passed with this workspace's held B sources. It failed in the clean copy on the missing B qualification source list. Keep that separate from E's portable check. The [verification matrix](../docs/rev-e/VERIFICATION.md) keeps all ten gates open.

## Preserve a reproducible baseline

Run the checks in [README](README.md) before changing the comparison. E started at `a16aeba982c757b4c649875311ef08153294c5ba`. Preserve held boards, Revision C at `f8a0dd4`, D, their archives and licenses. Keep the original comparison definitions and failure files. New selections need fresh devices. The landing studies through [support timing](../docs/rev-e/RACK-BUDGET-TEST.md) consumed devices up to 13671 in that sequence. Check the cohort keys and reserve distinct identifiers for subsequent work.

Use one heavy job at a time. Several programs generate files with the same name under `reve/out`. Avoid concurrent runs even when the processor is idle. The report works from disk. Linked research files require the project tree. The signed historical tool cache, original source downloads and held files are local dependencies. Missing sources require an explicit skip or a verified reacquisition. Never substitute a current vendor page for a dated price without recording a new comparison.

The authorization ended with the fixed research window. No automatic continuation, hardware activity, PCB development, fabrication, orders, purchases, programming or external distribution.
