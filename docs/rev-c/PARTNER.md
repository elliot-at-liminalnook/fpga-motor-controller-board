# A second motor solver changed the controller's feedback in real time

**A load applied only inside the second solver changed the joint speed by −0.03985 rad/s.** A 2 Nm load on a 0.2 kg m² joint for 4 ms predicts −0.04 rad/s before feedback. The other joint changed by less than 0.00001 rad/s. This checks that motor state flows back to the running controller.

## The two solvers exchange voltages and state

[Verilator and the carrier model](INTEGRATION.md) run the controller and power stage every 27.78 ns. The [circuit predictor](PLANT.md) integrates through each switch transition. It sends the average winding voltages in stationary two-axis coordinates and the external torque to [motulator](https://github.com/Aalto-Electric-Drives/motulator/tree/9bd7eb1cb258334ce7fd6c4976a884aa613288a6). The [partner](../../revc/tools/coupler.py) uses the upstream synchronous-machine flux equations and mechanical-system equations. It integrates both with a fourth-order Runge–Kutta method. It uses seven pole pairs, flux linkage 0.08/(1.5 × 7) Wb and the joint inertia reflected through the gear.

On every exchange the partner replaces the three winding currents, shaft speed and position used to generate the next sensor signals. It never reads predicted state as an initial condition. Separate observations compare those predicted values with the response. [The pipe adapter](../../revc/plant/coupled.hpp) rejects a missing response and incomplete exchanges. The circuit prediction between exchanges remains an approximation. Both solvers share the same ideal motor constants, gear convention, controller, front end and switching sequence. This comparison cannot validate those shared assumptions.

## Smaller exchange intervals reduced disagreement

[Four live runs](../../revc/evidence/partner.csv) used +10 A on A and −10 A on B at 0.5 ms and reversed both requests at 6 ms. Each ran for 10 ms. Current reversed before the end. The joints had begun slowing but still had positive speed on A and negative speed on B at 10 ms. See the longer [motion run](CLOSED.md) for mechanical reversal.

| Exchange period | Exchanges per run | Largest phase correction | A current difference across all 200 periods, root mean square | A final speed |
|---|---:|---:|---:|---:|
| 1 µs | 10,000 | 0.619 mA | 42.2 mA | 0.05181 rad/s |
| 0.5 µs | 20,000 | 0.157 mA | 37.1 mA | 0.05183 rad/s |
| 0.25 µs | 40,000 | 0.039 mA | 27.2 mA | 0.05186 rad/s |
| 1 µs, added A load at 3–7 ms | 10,000 | 0.619 mA | Different load | 0.01196 rad/s |

A correction is the difference over one exchange. The accumulated trajectories include quantization, so their differences can be larger than any single correction. The [comparison](../../revc/partner_check.py) allows a 1% difference relative to the commanded current across all cycles and 20 mA for the last 2 ms mean. The speed comparison allows 0.001 rad/s, one fortieth of the added-load response. These are engineering cross-checks. They cannot establish 20 mA worst-case accuracy. The predictor energy balance excludes the injected partner-only load. Its nonzero residual on the last row is expected.

## Reproduction and attribution

The [record](../../revc/evidence/partner.json) lists the actual programs and environment. **Aalto Electric Drives, motulator v0.9.0**, commit [9bd7eb1](https://github.com/Aalto-Electric-Drives/motulator/commit/9bd7eb1cb258334ce7fd6c4976a884aa613288a6), is used unmodified under the [MIT license](https://github.com/Aalto-Electric-Drives/motulator/blob/9bd7eb1cb258334ce7fd6c4976a884aa613288a6/LICENSE). The [local verifier](../../revc/upstream.py) checks the approved repository tree, source digest and license, plus the signed Arch package for tqdm. The partner runs without network access in a separate filesystem namespace. No upstream software is redistributed here.
