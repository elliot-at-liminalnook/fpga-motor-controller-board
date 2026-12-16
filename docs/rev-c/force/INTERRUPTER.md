# Cut power before the soft spring runs out of travel

**How quickly the spring compresses can matter more than its present position.** In a simulated reversed pressure reading, watching compression speed as well as depth cut a 278 gram-force (gf) strike to 1.41 gf. The carriage then ran into its own stop. A stuck-bright detector restored the 278 gf failure. This channel needs a self-test, a separate power cutoff and a credible return mechanism.

## A moving tool carries energy past the switch

A spring behind the contact face compresses as the tool pushes. The nominal spring gives 60 N/m over 0.40 mm. At 1.25 gf it uses about 204 µm. Beyond 400 µm the backing adds 12,000 N/m. A tool moving at 100 mm/s can use up 100 µm in one millisecond.

An [optical slot](SOURCES.md#an-independent-view-of-spring-travel) looks at a flag on the moving face. The [simulation](../../../revc/force/wrist/interrupter.hpp) gives full light a value near one. The first rule cuts drive when the fast signal falls below 0.5. The second also cuts drive if a slowly averaged signal exceeds the fast one by 0.025. Rapid darkening can cross the second threshold while the spring still has travel left. Neither comparison uses the command or the pressure estimate.

I approximated light versus compression x, in micrometres, by `0.04 + 0.92 / (1 + exp((x − 285) / 55))`. The rate rule uses a 0.75 ms time constant. At the steepest point, 0.025 divided by the product of time constant and slope gives about 8 mm/s for a steady ramp. The local equivalent is about 18 mm/s near 180 µm. A real switch would depend on the entire recent motion, light gain and noise.

The fast signal has 9 µs rise and 16 µs fall times between 10% and 90%. I update the optical calculation on the first mechanical step at least 5 µs after the previous one and disable the coil on the next 50 µs drive frame after a violation. The two arm drives follow two frames later. This is a proposed circuit behaviour on a host computer. Actual operating point, electrical independence, self-test, shutdown propagation and winding state remain open.

## The two joint drives and the tool react to one another

The [coupled tests](../../../revc/force/evidence/optical_arm.csv) reproduce the [fast arm approach](FLIGHT.md) and damage a signal at 285.50 ms during a 1 gf hold. The first four rows reproduce the four original peaks with the optical path disabled. The table uses the 0.318 N spring return, 1.4 N·s/m damping and 0.75 mm parking depth. It reports actual peak contact across the entire trial.

| Signal changed | Original checks | Fixed threshold | Both thresholds | Time to disable coil with both | Compression at disable |
|---|---:|---:|---:|---:|---:|
| None | 1.260 gf | 1.260 gf | 1.260 gf | — | — |
| Pressure held at zero | 57.35 gf | 1.97 gf | 1.30 gf | 2.75 ms | 192 µm |
| Pressure sign reversed | 278.10 gf | 50.71 gf | 1.41 gf | 1.80 ms | 186 µm |
| Position sign reversed | 67.51 gf | 17.62 gf | 1.61 gf | 0.85 ms | 183 µm |

The fixed switch caught reversed pressure at 289 µm. The face still travelled 39 µm into the backing. With both thresholds the three faults avoided the backing, but spring recoil compressed the carriage stop by 26–27 µm. Removing the return avoided that second collision and increased the three contact peaks to 1.47, 1.75 and 2.34 gf. The return also determines whether the tool [retracts after an earlier fault](RETRACTION.md).

- Delaying the stop by twelve more frames raised the position-fault peak to 2.20 gf. Moving the fault earlier, to 235 ms before contact confirmation, let reversed pressure persist for 45.2 ms. A displacement switch cannot detect a wrong number in the absence of motion.
- Loss of light at 280 ms stopped the nominal tool at 280.05 ms. A stuck-bright detector let both sign failures through. A downstream addition of 80 mV escaped the combined checks and still passed the nominal force task.
- Doubling integration resolution changed the three peaks **after cutoff** by less than 0.025 gf. It also changed the approach. At 184.90 ms the gauge read 0.329 gf and the filtered estimate reached 0.252 gf in free space. The tool declared touch 15.1 ms early. The first impact reached 2.79 gf before any fault was injected. The approach has no numerical robustness claim.

## The initial hold fails on most varied tools

The [912 screening runs](../../../revc/force/evidence/beam_replay.csv) prescribe one saved housing motion. They integrate the winding, carriage and contact dynamics. In the narrow spring group, only 11 of 36 tools reached a credible 1 gf hold before fault injection. That same set qualified for each threshold and each injected fault. All 11 sign reversals of pressure hit the backing with the fixed switch, peaking as high as 83.52 gf. With both thresholds none did. The largest peak in that group after injection was 2.03 gf.

Using a wider 38–86 N/m spring range, the same comparison on 11 qualifying tools gave 111.22 and 2.70 gf. These are selected cases. Without injected faults the two-threshold rule still stopped 3 of 36 narrow and 7 of 36 wide tools. The narrow three had all declared touch early. One wide tool already hit 49.15 gf despite the veto. A screened housing trace cannot establish complete coupled performance. [Rebuild these comparisons](../../../revc/force/README.md#compare-a-position-stop-with-a-rate-sensitive-stop).
