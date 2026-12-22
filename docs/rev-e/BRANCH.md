# A controlled motor can still overload its supply switch

**Compare three currents separately.** At a 42 V source, a 60 A winding request during a 24 rad/s move stayed under the 72 A phase comparison while a simulated external drop to 8 V drove **639 A backwards through a 0.1 µH feed** before isolation. In some shorter paths the calculation exceeded 1,200 A before the requested opening. Both are demands from the model. Real components may saturate, arc, fail or change those currents long before that point. An upstream fuse and the winding sensor cannot substitute for a locally fast, bidirectional branch response.

[Powered test](BRANCH-TEST.md) · [repeated duty](BANK-TEST.md) · [fault test](CABLE-TEST.md) · [voltage collapse at the local terminals](SAG.md) · [follow-on inductor study](CHOKE-TEST.md)

## The battery, capacitor and winding do different jobs

The bridge switches the connection between the winding and supply 60,000 times per second. The capacitor beside the bridge supplies much of each short pulse. The battery replaces charge over a longer interval. An abrupt source fault reverses this arrangement. The capacitor can discharge through the switch into the failed source independently of the controlled winding.

- In [480 ordinary runs](../../reve/evidence/feed-test.csv.gz) both the calibrated M83 and the low-inductance H example tracked current within the [existing comparison](OVERRUN.md) at 0, 12 and 24 rad/s with ratios of 8 or 12 to 1. Worst phase peak was 63.30 A. The independent speed screen at 40 V admitted 442. Keep the 38 outside it as challenges.
- Six [cable combinations](../../reve/lab/feed_load.py) cover 30 nH to 2 µH and 5 to 40 mΩ **including** the in-path electronics. They represent possible circuit parameters. No physical wire length is implied. At 42 V the [actual simulated line](../../reve/evidence/feed-sections.csv.gz) ranged from −48.52 to +44.39 A including steps. The local rail reached 39.89 to 44.15 V. Three healthy starts of braking at rest with the shortest line and three ZS capacitors crossed a possible 45 A magnitude trip. One remote case crossed the 40 V cut. All four passed the speed screen.
- The powered model solves the terminal voltage, cable current, capacitor charge and motor voltage together inside each switching interval. It uses the actual [carrier controller](PREPARED.md) with a one-control-period delayed terminal reading. For a fixed fraction of time each pole conducts, the midpoint winding equations are linear in rail voltage. [The circuit solver](../../reve/lab/feed.hpp) uses this to close the current balance. A separate 0.12 A auxiliary load continues while driven. Winding, switch and path resistance are present. Edge timing changes volt-seconds. Separate [switching and gate losses](HOT.md), clamp transients, line propagation, cell dynamics, fuse and independent phase-trip hardware are absent here. The motion source imposes speed. Results do not establish shaft stability or hold-up.
- Power balance at the link missed by at most 2.84 pJ before faults. With the cable removed, all 48 matched trials reproduced the original current histories exactly. Repeating 12 jobs with four times finer intervals changed minimum and maximum voltage by at most 2.47 and 3.57 mV, cable peaks by 31 mA, winding peak by 19 mA and bank root mean square (RMS) current by 15 mA. Energy conservation does not validate the assumed component models.

## Four ZL capacitors barely clear a two-second comparison

At 8 to 1, the 240 ms job at 12.12 rad/s gives up to **25.52 A RMS in the bank during the push** and 12.06 A in steady 30 A operation. Including both transitions, it gives 14.35 A over two seconds. The same stationary job gives 17.39, 6.30 and 8.44 A respectively. The feed carries only 8.91 A RMS on the moving two-second job. This is why sizing the capacitor from average battery current misses the harder condition.

The [192 simulated cycles](../../reve/evidence/feed_bank-cycles.csv.gz) use H, the 0.5 µH 20 mΩ line, four more assemblies, minimum capacitance, maximum specified equivalent series resistance plus 1 mΩ common, and a 30 to 60 A push. The 12 to 1 case uses 20 to 40 A for the same nominal torque. Integrate current squared over one 500 ms cycle and add the earlier steady mean square for longer periods. Each count changes actual simulated capacitance and resistance. Each entry shows the **fewest capacitors** clearing all eight speed and device combinations with equal currents / one part carrying 25% extra.

| Panasonic series and ratio | Every 0.5 s | 1 s | 2 s | 60 s |
|---|---:|---:|---:|---:|
| EEH-ZS1J151V at 8 | 7 / 8 | 6 / 7 | 5 / 6 | 4 / 5 |
| EEH-ZS1J151V at 12 | 5 / 6 | 4 / 5 | 4 / 5 | 3 / 4 |
| EEH-ZL1J221V at 8 | 5 / 6 | 4 / 5 | 4 / 4 | 3 / 4 |
| EEH-ZL1J221V at 12 | 4 / 4 | 3 / 4 | 3 / 3 | 2 / 3 |

[Counts](../../reve/evidence/feed_bank-counts.csv) · [all duty combinations](../../reve/evidence/feed_bank-tests.csv.gz) · [part limits and source hashes](../../revc/reference/capacitors.csv) · [sharing uncertainty](../rev-c/SHARING.md)

At the inherited 60 kHz frequency factors, ZS contributes 3.15 A per device and ZL 4.50 A. Four ZL give a 704 µF lower bound, 4 mΩ including mounting and 18 A. The heaviest part in the 25% test carries 4.49 A. Total model loss reaches 0.82 W, can volume 5.28 mL and precharge at +20% needs 0.93 J. Three ZL at 12 to 1 give 528 µF, 5 mΩ, 13.5 A, 0.53 W, 3.96 mL and 0.70 J. **These counts are initial comparisons.** Recheck the actual spectrum including slower beats, current distribution, transients, temperature, vendor pulse conditions and lifetime. A two-second electrical average supplies no permission to repeat a thermally restricted pulse.

## A small cable can impose a very large opening current

In [1,152 primary interruptions](../../reve/evidence/cable-shots.csv.gz) with **five ZS** (600 µF minimum), compare 42 V to 8 V during the push. A symmetric 50 A trip or 40 V local low-voltage alarm starts a 2 µs delay including interruption. Neither network nor controller polling participates. These are targets for independent circuits. Each row covers 16 jobs on new devices.

| Cable inductance / total resistance | Highest opening magnitude | Completed at or below 100 A |
|---|---:|---:|
| 0.03 µH / 5 mΩ | All truncated above 1,200 A | 0 |
| 0.1 µH / 8 mΩ | 638.80 A | 0 |
| 0.5 µH / 7 mΩ | 181.61 A | 0 |
| 0.5 µH / 20 mΩ | 174.77 A | 0 |
| 2 µH / 12 mΩ | 82.89 A | 16 |
| 2 µH / 40 mΩ | 80.26 A | 16 |

Initially 34 V across 0.1 µH changes the current by 340 A per microsecond before losses. A threshold alone cannot bound where it ends. Cutting in 0.5 µs raised the 100 A count from 32 to 64 of 96. Waiting 5 µs left none. Voltage alone managed 9. All 96 without either response hit a model limit. Stop codes 8001–4 denote withdrawal for current, low voltage, high voltage or advance request. Code 8005 truncates at 7 or 76 V or 1,200 A. A removal exactly at the crossing can record a higher current by one sample. Out-of-range currents have no device validity.

The 56 finer replays changed event timing by up to 43 ns and interrupted current by up to 21.41 A on the steepest completed comparison. The matched 50 A trials differed by up to 6.21 A. All 16 primary nominal tests on the 30 nH lead were truncated. Keep this precision in mind when comparing a threshold. [Waveforms](../../reve/evidence/cable-scope.csv.gz) include the cable, bridge, local voltage and phase current.

## Breaking a connection moves its stored energy

**Commanded isolation** leaves the source driving the wire until current decays. With 42 V still present, the largest of 96 normal opening jobs put 0.977 mJ in the lead and asked the suppressor to absorb 3.128 mJ. The difference includes continuing power from the source. [The integral](../../reve/lab/freewheel.py) uses L di/dt = source − clamp − Ri and the signed [ST SM30T56AY](https://www.st.com/resource/en/datasheet/sm30t56ay.pdf#page=3) positive pulse estimate. A separate negative path assumes 1 V plus 5 mΩ. Both are idealized at the switching instant. Removing 5 mΩ with the switch is a budget assumption. Recheck temperature, pulse shape, current transfer, inductance and gate limits in [the circuit test](INTERRUPT-TEST.md).

**An opened inlet during regeneration** strands up to 0.146 mJ outside the local clamp in these 192 cases. The local capacitor must handle the motor. In 48 cases each, a local 47 V trip with 2 µs delay allowed a 47.30 V maximum, 50 µs allowed 48.08 V, and an independent 15 µs notice held it to 43.16 V. All 48 missing alarms instead stopped at a software input-range fault (16). No isolated-tail result is credited to that group. After an actual interruption, the model transfers the exact winding state to the [passive solve](WITHDRAWAL.md) for 2 ms. No result establishes indefinite regeneration, mechanical support, separation on welded contacts, restart or the safety of an actual unplug.
