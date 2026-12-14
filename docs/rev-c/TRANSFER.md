# Verify that the motor carries the load before opening the brake

**Use a measured handoff on a supported joint. Keep an independent way to carry the load if the drive fails.** A timer assumed the joint still carried 17.28 N·m after the load fell to 8 N·m. At release, the motor pushed 9.32 N·m too hard. Measuring the load and taking it up gradually reduced the imbalance to 0.020 N·m. Neither method prevented a fall after a subsequent power cut.

## A gradual handoff took up the clearance

The [heavy joint](MOTION.md) started horizontal, at rest and supported directly at the output. The gears had 0.33° of free movement before the teeth took load from one side to the other. The drive first had to move its own rotor, take up that play, twist the shaft and then carry the weight. A motor that already produced current could still be doing the first part.

| Trial | Opening | Peak torque in the drive train before opening | Imbalance at opening | Largest movement in 120 ms |
|---|---:|---:|---:|---:|
| Open at the start of the 8 ms rise | 4 ms | 0 N·m | +17.28 N·m | 19.07° |
| Stay supported during the same rise | Inhibited | 43.89 N·m | — | 0° |
| Assume 17.28 N·m and take 50 ms | 59 ms | 17.85 N·m | −0.041 N·m | 0.00230° |
| Same timer with 8 N·m present | 59 ms | 17.85 N·m | −9.321 N·m | 0.44711° |
| Check both sensors at 17.28 N·m | 64 ms | 17.85 N·m | −0.037 N·m | 0.00021° |
| Check both sensors at 8 N·m | 64 ms | 14.20 N·m | −0.020 N·m | 0.00015° |

Positive imbalance means the brake still held some weight. The 16-bit position reading resolves only 0.00549° per count. The smaller movements in the table come from the independent mechanical model. A real encoder of that resolution cannot demonstrate them. The drive stopped during the fast rise at 11.33 ms. The slower rise kept the existing position disagreement test intact.

## Check how the load moves between the two paths

The [proposed policy](../../revc/plant/transfer.hpp) reads one sensor under the brake and one in the transmission. Before the joint moves, their sum should remain equal to the initial load. This uses a stationary joint and a single direction of gravity. It needs another model for a moving joint.

1. At 4 ms, weigh the supported load. Require 4 to 21 N·m and at most 0.2 N·m already on the shaft. These are experimental bounds.
2. Raise the motor target smoothly over 50 ms. Every 50 µs check both fresh readings, the position, support indication, drive permission and current feedback. Reject a sum that differs from the initial load by more than 3%. Require the same delivery time on both readings and reject data older than 208.33 µs since delivery. Filter delay adds to that age.
3. Every 500 µs after the rise, trim the motor target by 8% of the remaining load, with the accumulated trim limited to ±22%. Require the brake within 4% of zero relative to the initial load and the shaft within 5% of the goal. Require 11 consecutive checks spanning 5 ms. Stop trimming once the request goes out.
4. Continue checking before the modeled opening. A missed software deadline, veto or motion bigger than one count cancels permission. If the load never settles within the extra 25 ms allowance, keep support in place. A failure latches.

**Checking only the final readings let three injected faults through.** A brake sensor stuck at zero, a shaft sensor stuck at its target and a pair of complementary false readings each satisfied that test. The last case left a real 3.79 N·m on the brake. Checking the sum during the rise rejected all three and either sensor alone reading 20% low.

Two failures still escape. Both sensors reading 20% low give a consistent but incorrect weight of 13.82 N·m. A payload removed at 61 ms cancels the opening. Removal at 63.95 ms occurs too late for the sensors to report it before 64 ms. The latter joint moved 1.09° and was still moving at 0.337 rad/s at the end. A real actuator needs an independently protected load path through this interval.

## A powered handoff back to the brake covers one narrow failure

**A missing auxiliary force signal can leave the current and position loops intact.** At 80 ms both extra readings disappeared. The controller recognized that at 80.1 ms. Immediately commanding zero current let the load fall 17.09°. In a separate trial the servo held the last load target while the brake closed. It kept regulating position and checked drive permission independently.

| Event after a good transfer | Peak movement | What the modeled support could do |
|---|---:|---|
| Closing signal falsely high, trust it immediately | 17.09° | Motor let go before the brake applied |
| Keep carrying for at least 115 ms, then honor the closing signal | 0.00023° | Normal closing time |
| Signal stuck high or missing, brake 20% slower | 0.00023° | Time guard covered the delay |
| Signal high, brake twice as slow | 0.294° | Time guard expired early |
| Power cut 10 ms into sensor loss, brake 20% slower | 19.37° | Electrical veto overrode the hold |
| Power cut alone at 80 ms | 17.50° | Only the closing brake remained |
| Broken shaft at 80 ms | 20.30° | Motor could no longer reach the load |

The simulated brake develops full torque in 94.375 ms. The 115 ms guard rounds up the 113.25 ms example with 20% slower closure. The software stops issuing hold commands by 130 ms even if the contact never closes. An interruption of permission ends eligibility permanently, including a pulse between servo updates. Independent electrical shutdown takes precedence. The controller cannot rely on extra powered time during a stop, lost position, lost current feedback or power failure. A weak 13.5 N·m brake moved 7.64° even with release inhibited.

## These are fixture tests with an idealized mechanical path

The [49 traces](../../revc/evidence/transfer.csv) run the two current loops in Verilator. Axis A carries the load. Axis B receives fresh zero commands. The [software experiment](../../revc/tools/transfer.cpp) runs the servo, acquisition and simulated fixture. It never drives either physical brake release output. The brake status before release is ideal. The abrupt opening 5 ms after request is a test assumption. Real brake opening, contact delay, mechanical wear and overlap need direct evidence.

The [Classic 140 example](SUPPORT.md) contributes 0.00043896 kg·m² to the 0.18 kg·m² output. The reflected rotor adds 0.02 kg·m². The output sees gravity proportional to the cosine of the angle and the nominal 21,762 N·m/rad connection. A 54 N·m holding limit assumes 90% of nominal torque. The closing ramp fits the 10% and 90% torque times of 55 and 90 ms. The 4.37 kg and 43 W open-state burden make this a reference for comparison. The trace's `coil_J` column records motor winding heat only.

Each [modeled strain channel](FORCE.md) has 50 N·m range, 100 µV per N·m, 0.37 µV typical noise, 7,200 samples/s and 20 µs delivery after filtering. There is no validated pair of transducers, load path, serial transport or timing guarantee. Simultaneous samples, bounded noise and matching clocks favor the proposal. Test drift, unexpected force at release, continuing support during a break and actual contact timing before crediting any architecture with independent holding.

A [separate stop calculation](../../revc/test/test_tactile.py) checks the shaft break. The load initially accelerates at 17.28 / 0.18043896 = 95.77 rad/s². The servo recognizes the separation after 1.23 ms. Add 50.625 ms before braking starts. Holding the initial gravity constant through deceleration predicts 20.56° of travel. Using the smaller gravity at 21° gives just over 18°. The observed 20.30° is inside those estimates. This check assumes near-zero starting speed in the simulation.

The [policy tests](../../revc/evidence/transfer-test.json) inject 20 failures and challenge eight restart conditions. Tripling the mechanical and electrical substeps changed the nominal peak shaft torque by 0.0017 N·m and the release value by 0.00055 N·m against a 0.2 N·m numerical comparison limit. The [run index](../../revc/evidence/transfer.json) records inputs and source hashes. Use the [reproduction commands](../../revc/README.md).
