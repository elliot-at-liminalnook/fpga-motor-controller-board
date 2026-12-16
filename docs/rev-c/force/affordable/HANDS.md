# Inexpensive hands can grasp strongly. Fine regulation needs a separate test.

**Buy travel and force cheaply where possible. Charge extra for actually knowing the contact force.** A motor encoder measures the motor. The cable, gearbox, pad and object can each move without an identical change at that encoder. The following physical results inform our choices. None is our own measurement or a price for a finished, supported robot.

| Physical hand | What the team demonstrated | What we should learn |
|---|---|---|
| N. Wang et al., [Aero Hand Open](https://arxiv.org/pdf/2608.28578v2), pp. 3–5, 12–13 | $314 bill of materials, including $208.81 for seven Feetech HLS3606M servos. The 374 g hand has 16 joints, makes 33 grasp types and reports about 12 N per finger and 400,000+ open/close cycles. Four finger cables track to 0.29–0.45 mm root mean square error on the selected windows. | Return springs and a shared microcontroller are credible. The paper compares simulation with cable travel derived from encoders. That cannot establish fingertip force accuracy, especially with slack. Seven active axes average $44.86 of materials each before labor, calibration or extra sensors. Its 0.59 N·m stall torque on a 9 mm radius limits one cable to about 66 N. Recheck moment arms before transferring the 12 N result. |
| H. Wu et al., [DexLink Hand](https://arxiv.org/pdf/2606.17418v1), Table II and Fig. 6 | A 320 g hand uses small brushed motors and linkages. Two index-finger motors produced peaks above 6 N in eight roughly one-second presses. The 10 kg headline concerns passive load bearing. | The $390 table includes $50 for ten small motors, $140 for four servos and $130 for printed and machined parts. Its listed motor quantities add to 15 including one other motor, while the text calls out 16 actuators. Treat the total as the authors' prototype estimate. Passive locking complicates gentle release. |
| Q. Zhang, X. Zhang and J. Ichnowski, [PropHand](https://cmuxilinzhang.github.io/files/prophand.pdf), pp. 2–7, Algorithm 1 and Table IV | A 6:1 printed transmission, 4 kHz motor control and current calibration support a hand below $1,000. Independent weight tests over 1.47–3.43 N give 6.81% average error and a separate fixed-load test has 0.08 N standard deviation. | That spread is 8.16 gf. The reported 2.94% regulation result compares the converged estimate with the request. The algorithm uses motor current. Settling takes about two seconds. Test our speed and force against independent contact truth. |
| A. Zhu et al., [MIDAS Hand](https://arxiv.org/pdf/2607.14487v1), pp. 1, 4–5, Table III | Under $3,000 for a 700 g hand with 13 driven axes and 283 three-axis sensing sites. Disabled joints start to move at roughly 0.02 N·m. The skin specifications give 0.1 N minimum recognition and up to 83.3 Hz. | Even low resistance to external movement can correspond to 0.57 N on a 35 mm lever. That is an illustrative conversion. It does not set a powered servo's minimum force. A separate soft approach and local feedback can matter more than how many spots a glove can sense. |

We checked the published papers on December 16, 2026. The [Aero repository](https://github.com/Chestnut-Robotics/aero-hand-open) offers build and simulation materials. The [PropHand site](https://prophand.github.io/) had placeholder paper and hardware links when checked. The author-hosted paper supplies the experimental details. We did not validate assembly time or replicate hardware.

SHA-256 in table order

```text
0f04d2f62040c189e73b71944ae39a7586f571f4f6f597a009adcef173b0b237
f0b2cf00062881f8472e8e6298918229301a0c69972f5aecf814a21b2a632d35
71c3d1d622e7da59c2cc643ea156a3458348193ba5953e2a6720e5631db0039e
e8e04a0bdb058a47ba9b4a4064c34a816b9dc1fdb8857bb2bae3fb5800b4c08d
```
