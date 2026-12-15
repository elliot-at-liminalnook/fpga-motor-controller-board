# Control speed when the object leaves its support

**A grip that can hold a 330 g object can still lose it during pickup.** At 4 N per finger, one simulated 20 mm lift lost 5.16 mm to sliding. Taking up just 0.35 mm slowly before accelerating prevented that slip in the same 320 ms movement. Changing the slow distance by 35 micrometers brought it back. Use this as a test case for feedback. A fixed distance would depend too much on the object.

## A small difference at the table can have a large effect

Two independently driven fingertips squeeze a vertically guided block. Each executes the [progressive spring control](SPRING.md) from a 20 mN initial request to 4 N in 120 ms. The arm begins 60 ms later. The experiment assumes two 29.42 N full-scale channels at 10 mV, a 12 V drive and [simulated current control](CURRENT.md). The gripper, motor and load vary between fingers. We keep the same two axes for every row. **Height** is the object's actual rise, measured at 750 ms. The arm rises 20 mm in all cases. A small height difference can be elastic pad stretch.

| Arm path | Speed at lift-off | Peak arm speed | Maximum sliding | Height |
|---|---:|---:|---:|---:|
| Cubic throughout | 26.49 mm/s | 93.75 mm/s | 5.16 mm | 14.50 mm |
| Smooth quintic throughout | 23.03 mm/s | 117.19 mm/s | 7.49 mm | 12.15 mm |
| 0.315 mm in 50 ms then quintic | 5.23 mm/s | 136.70 mm/s | 7.33 mm | 12.31 mm |
| 0.350 mm in 50 ms then quintic | 1.63 mm/s | 136.46 mm/s | below 1 µm | 19.64 mm |
| 0.350 mm in 75 ms then quintic | 0.95 mm/s | 150.38 mm/s | below 1 µm | 19.63 mm |

Both the approach speed and what the arm does immediately afterward matter. The short first stage starts the next acceleration before the object has settled. The 0.35 mm change also raises the peak acceleration from 1.17 to 1.56 m/s² relative to the cubic. The results compare equal total time and grip. We did not equalize peak acceleration or include arm dynamics. [Full comparison](../../../revc/force/evidence/transfer.csv).

The example uses a trial friction coefficient of 0.50 and sliding friction 85% as large. Each nominal pad has 4,600 N/m tangential stiffness and 2.5 N·s/m damping limited by available grip. A small zone carrying 12% of each pad’s normal load starts sliding at 55% of the displacement of the rest. These are hypotheses to test. [Measured human loading curves](TRACTION.md) differ in both shape and scale. The example does not establish a robot friction coefficient or a universal slip threshold.

## A simple case gives an independent answer

Let K be the combined shear stiffness of two linear pads, m the mass, g gravity, v constant upward arm speed and C the maximum upward force. Ignore damping. Before lift-off the load on the pads grows as Kvt. At time `mg/(Kv)` the table stops pushing up. The object is still stationary. As it starts moving the force oscillates about its weight, with amplitude `v√(Km)`. The available margin is `C − mg`. The first speed that uses it all is

```text
v = (C − mg) / √(Km)
  = (4 N − 0.330 kg × 9.80665 m/s²) / √(9,200 N/m × 0.330 kg)
  = 13.862 mm/s
```

The simulator held at 99.9% of that speed and slipped at 100.1%. For the faster case it reported sliding at 34.500 ms. The prediction was 34.490 ms. [Five independent boundary tests](../../../revc/force/evidence/constant_speed.csv) retain two timing measurements. Force samples use the center of the 50 µs frame. Positions use its end. Comparing them as if both were instantaneous produced an apparent delay.

## The solver accounts for where the energy goes

Two normal control loops move opposed surfaces. Their force difference also moves the block sideways. A separate implicit midpoint solver balances gravity, shear, any added load and a rigid floor. Landing removes kinetic energy. Each parallel spring stores energy before it slips. The sliding elements and a damper dissipate energy. The block records work from the moving arm and any external load. Sliding means irreversible motion at the final spring, including the possibility of reverse slip. First-zone motion and total elastic movement are tracked separately.

Increasing the vertical update rate eightfold shifted the direct lift's sliding distance from 5.155 to 5.158 mm and retained zero bulk sliding in the staged case. Vertical energy discrepancies stayed below 0.1 nJ. The checks also cover free fall, landing, reversing slip, unloading, a partially contacting pad, a frictionless guide and exact agreement with standalone normal axes. Numerical consistency is separate from agreement with a physical gripper.

**Limitations.** The guide prevents rotation. The contact planes stay parallel and can extend indefinitely even if the block would have fallen past a real pad. The experiment does not include contact area loss, an edge rolling away, crush damage, pad heating or the dynamics of a robot lifting the gripper. A large slip is a failed lift even if the simulated block eventually recovers.

[Reproduction](../../../revc/force/README.md#test-the-grip-during-lift)
