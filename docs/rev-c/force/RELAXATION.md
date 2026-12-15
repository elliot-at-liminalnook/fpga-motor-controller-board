# Slow compression changes the result of a light grasp

**Test the history of the contact as well as its stiffness.** A simple spring set to either the instant or the eventual stiffness of one fingertip model passed 24 out of 24 precision trials. Letting that same surface relax with time left five passes. These tests use published parameters for human skin, a useful challenge for a robot touching someone. A molded robotic pad needs its own data.

## The sustained load can move a surface after apparent contact

When the finger first touches, part of the load comes from material that slowly deforms. With fixed indentation the force falls. A force controller must move farther into the pad to keep pressure steady. A damping law that resists every slow movement can obstruct that correction.

| Material test | Instant spring passes | Relaxed spring passes | Changing material passes | Worst average error with history in gf |
|---|---:|---:|---:|---:|
| Wu series A | 24 | 24 | 21 | 0.184 |
| Wu series B | 24 | 24 | 5 | 0.272 |
| Mixed human model | 18 | 24 | 12 | 0.151 |

Each [comparison](../../../revc/force/evidence/relax.csv) uses 24 angles, 1 N s/m drag, a 60 ns average switching gap estimate and the same [0.1 N hold and 1 gram-force steps](TOUCH.md). The pass requires every frame in the final 45 ms of each plateau to stay within 0.25 gram-force (gf). Series B passed both changes in the **mean** for all 24 angles with history. The hold test is harder.

## The published force curves can disagree with their own fits

[Wu and colleagues](https://stacks.cdc.gov/view/cdc/199627/cdc_199627_DS1.pdf) give instantaneous load and relaxation equations for index fingers. I compared the implementation to an independent numerical integral and to six ranges read from their measurements in Fig. 4a,c. These data informed their fit. Agreement here checks transcription and scale. It cannot validate another subject.

- The two numerical methods differ by less than 0.003 μN at six ramp endpoints and 500 ms later.
- Four predicted endpoints fall inside the plot readings. Series B at 2.8 mm and 2.3 mm/s predicts 2.42 N against about 2.63–2.84 N. At 4.0 mm/s the prediction is 2.61 N against roughly 2.66–2.87 N. The first disagreement exceeds **21 gf** even at the nearest edge of the estimated marker range.
- The [raw comparison](../../../revc/force/evidence/ramp.csv) records the ranges. They allow for overlapping lines and marker width. Trial variation and tissue inertia remain unmodeled. Wu explicitly excludes impact prediction. Here the robot has inertia and its contact material is massless.

## How to reproduce or replace the material model

Use [the source tables](SOURCES.md#contact-depends-on-time-and-past-loading) and [the script](../../../revc/force/relax.py). Instantaneous pressure integrated over area gives force `F0 = A (x / 1 mm)^b`. For each material time constant `t`, a state `z` follows `t dz/dt = F0 − z`. Subtract the weighted states from the instantaneous force. When separated, the unloaded surface recovers at zero force. The [pad implementation](../../../revc/force/bench/pad.hpp) checks that energy is dissipated as each state changes. No tensile adhesion is assumed.

Series A relaxes on 0.1182 and 5.45 s time scales. Series B uses 0.1802 and 5.45 s. The mixed model combines the Hiramatsu slow contact curve with the normalized mean weights of [Pawluk and Howe](https://bpb-us-e1.wpmucdn.com/sites.harvard.edu/dist/1/512/files/2024/05/Dynamic-Contact-of-the-Human-Fingerpad-Against-a-Flat-Surface.pdf). Their time constants are about 4.7 ms, 100 ms and 1.56 s. It deliberately changes the surface response much faster. Treat fast grasps and large forces outside the source protocols as extrapolations.

For a candidate robot pad, measure force against displacement at several speeds with an external reference. Repeat after conditioning, loading, resting and heating. Capture repeated release and the very first touch. A single slowly recorded force curve misses the effect responsible for the failure above.
