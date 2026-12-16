# Checking the output revealed a live coil after shutdown

**Keep an independent way to remove energy from the tool.** At a 1 gram-force (gf) hold the new observer detected an extra 80 mV in 0.15 ms. The coil still saw 80 mV throughout the rest of the run. The previously missed three pressure and position faults became manageable at steady contact. The same position reversal during approach led to 4.41 gf at the surface.

## Look for wrong changes as well as excessive force

The [moving arm](ON_ARM.md) runs two emulated joint drives. Its tip has a separate, host-executed controller and a simulated moving coil. An optical signal controls the tip pressure. A different light path can veto motion at excessive spring travel or rate. The [new observer](../../../revc/force/wrist/guardian.hpp) can withdraw drive permission on four additional conditions.

| Check every 50 µs | What it can catch | Remaining blind spot |
|---|---|---|
| A position change over 50 µm | Reversing a large position reading | At zero, both signs look the same |
| A pressure decrease over 0.45 gf in one sample during a press | A sudden loss or sign change | Slow drift, and a real abrupt separation could also trip |
| An independent strain conversion compared with optical pressure | Disagreement while one channel keeps reporting a plausible value | Two channels can fail together |
| Measured terminal voltage compared with the earlier request | An uncommanded drive voltage | The same bad report on both paths can hide it |

The pressure comparison filters the difference over 0.6 ms. Six consecutive differences above 0.65 gf in magnitude cause a veto. The extra strain conversion has its own freshness and overload checks. Voltage uses a simulated 12-bit converter over ±6 V with 2 mV nominal noise and 3 mV per count. Compare the most recent completed drive interval with the request that should have produced it, allowing one frame of output latency. The voltage tolerance is 22 mV plus 3% of the expected magnitude. Three successive violations cause a veto. This timing uses held voltage. Switching edges, common-mode interference and real sample alignment remain open.

These thresholds are experiments with observed motion and simulated errors. We have no independent hardware or proof that two channels remain separate under a common fault.

## Compare faults during a steady press

In the [fault tests](../../../revc/force/evidence/listen_fault.csv) the separate travel limit was already stuck bright when we changed the main signal at 460 ms. All three cases had held actual force within 0.25 gf of the request for at least 18 ms. Each peak includes the initial approach. A zero detection time means denial during the frame in which the fault first appears in the samples.

| Main fault | Previous peak | Additional strain comparison alone | Delay with strain alone | All new checks |
|---|---:|---:|---:|---:|
| Pressure reads zero | 47.62 gf | 1.01 gf | 0.80 ms | 1.01 gf in same frame |
| Pressure sign reversed | 110.50 gf | 1.01 gf | 0.45 ms | 1.01 gf in same frame |
| Position sign reversed | 63.99 gf | 1.32 gf | 0.70 ms | 1.01 gf in same frame |

The new checks caught all eight single injected faults at steady touch. Disabling only the new checks reproduced all saved traces for eight earlier cases. Enabling them left all physical and controller traces unchanged for [18 comparisons](../../../revc/force/evidence/listen_press.csv) with varied assemblies, illumination, integration steps, play and contact law. This includes the original **5.14 gf abrupt hit**. A monitor can accept every command in a failed contact.

## Counterexamples that change the recommendation

1. With both pressure paths set to zero, the strain comparison alone let the tool reach 47.62 gf. The separate travel detector was stuck bright. Loss of physical independence is consequential.
2. In case 29 the position sign changed 1.5 ms before the search. The measured position was about 0.5 µm. The controller saw negative movement and pushed harder. The additional strain comparison acted 27.15 ms later. Actual contact had already reached 4.41 gf. This case has no pre-fault hold to score.
3. In cases 16, 39 and 41 an 80 mV error persisted **after** the stop. The final current in case 16 was 12.3 mA. The detector worked with the two additional gain and offset pairs, 0.992 with −6 mV and 1.008 with +6 mV. Making its terminal measurement repeat the requested value hid the fault again.

The trial does not cover all smaller errors or simultaneous failures. It checks abrupt sample substitutions. Detecting them in the same frame leaves converter and drive delays outside the result.

## Wait for the actual press to settle

**Use a 64 ms minimum after the first optical indication before the quarter-gram adjustment in this test.** The [52 timing trials](../../../revc/force/evidence/listen_timing.csv) keep the 18 ms check for steady force and slow motion. The previous 45 ms minimum let a tool that was still approaching 1 gf overshoot the requested increase. The longer wait costs a median 10.18 ms in 18 new paired trials. The original check already took longer than 45 ms on each of them.

| Complete approach, hold, adjustment and release | Earlier rule | Longer wait |
|---|---:|---:|
| Twelve tools that motivated the change | 8/12 | 11/12 |
| Fifteen fresh tools with smoothly rising contact | 12/15 | 15/15 |
| Three more with an abrupt force at first touch | 0/3 | 0/3 |

For fresh tools 47, 50 and 57 the actual increases changed from 0.323–0.326 gf to 0.225–0.254 gf. On abrupt contact, tools 42, 48 and 54 still peaked at 9.83, 4.84 and 10.07 gf. The first impact precedes the decision to wait.

One earlier tool, number 2, failed to authorize the change at the original integration step. With twice as many plant steps it authorized the change and passed. Its initial contact shifted by 8.2 ms. Treat this case as unresolved. The three other replays with finer integration kept their passes. The result supports the timing change for this simulated press. It cannot certify the first impact or guarantee a hold.
