# A slower search reaches the wall, but a silent sensor still allows a sustained push

**Use a separate approach speed when contact is possible. Check for a failed force reading independently.** In this simulated arm, a 0.12 m/s search reached all five obstacles with peak forces of 8.28–9.34 N. With the sensor stuck at zero, the same motion kept pushing at about 70 N. The joint monitors allowed that push. None of these figures establishes a safe speed or force.

## The speed at first contact matters more than the final position

The [40 cases](../../revc/evidence/approach-results.csv) use the [wired shoulder installation](ROUTED-ARM.md), two motor processors and the [flexible arm](FLEX-ARM.md). A horizontal barrier above the starting point stops the rising hand. The controller does not know the barrier height. The first two commands follow smooth point-to-point moves. The other two ramp speed over 20 ms at each end of a 38.4 mm nominal stroke. All four use the same contact response.

| Command | First contact speed | 12 mm wall | 18 mm | 24 mm | 30 mm | 36 mm | Shoulder stops |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full stroke in 97 ms | 0.26–0.74 m/s | 66.56 N | 73.25 N | 65.09 N | 47.72 N | 14.30 N | 4 of 5 |
| 25.7 mm in 150 ms | 0.13–0.32 m/s | 25.91 N | 21.94 N | 8.87 N | Miss | Miss | 2 of 5 |
| Search in 212 ms | 0.20 m/s | 14.75 N | 14.06 N | 15.82 N | 15.41 N | 15.01 N | 3 of 5 |
| Search in 340 ms | 0.12 m/s | 9.34 N | 9.13 N | 8.95 N | 8.64 N | 8.28 N | 0 of 5 |

Each force is the peak in the plant. The model samples a sensor every 0.5 ms in 0.05 N steps and clips the reading at 50 N. At 2 N, the host requests a 3 mm withdrawal from the last delivered joint readings. The hand meets a 25 N/mm spring with 18 N of resistance for each m/s of approach. The initial release after 12 ms, stiff 26.1 V supply and 25 ms final dwell are test assumptions. Drive trips can change motion after contact.

## The sensor can hide both the size and the existence of the push

At 24 mm, adding 4 ms of delay increased the slower search peak from 8.95 to 16.67 N. Multiplying barrier stiffness by four raised it to 28.32 N. Together the changes gave 41.06 N. With no signal the force reached 70.79 N and averaged 69.80 N over the last 5 ms. The existing shaft check detects a disagreement across a transmission. Both ends can agree while pressing on a wall.

An unmodeled 250 g load raised the slower search peak to 9.40 N. Increasing shoulder play from 0.05° to 0.15° or reducing stiffness from 22,000 to 12,000 N·m per radian tripped the shoulder after detection. Keep these failures when testing alternate responses. A backup should recognize a jam without relying on the same force sample.

## Reproduction and uncertainty

Run `python3 -B -m revc.approach`. The [test](../../revc/approach.py) checked 905,200 emulated capture and motor-control calls. The host, spring, contact sensor and braking response are models. Independent integration checks the position targets against the commanded speeds. The test reconstructs quantization, delay, latch and reference timing and checks shaft energy balance. [Selected traces](../../revc/evidence/approach-traces.csv) sample every 0.25 ms with additional events. [Inputs and build](../../revc/evidence/approach.json) identify the circuit and code assumptions.

At 24 mm, halving the integration step changed each search peak by less than 0.04 N. On the faster search it also removed the shoulder trip. The maximum shaft discrepancy fell from 2,660 counts to exactly the 2,548-count allowance. That trip count depends on numerical resolution. The slower search remained below the threshold. Real contact geometry, sensor calibration, mechanism stiffness and acceptable forces still need independent evidence.
