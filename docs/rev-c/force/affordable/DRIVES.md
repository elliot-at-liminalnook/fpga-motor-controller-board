# Low-cost motors can make the squeeze. Reversing it precisely is harder.

**Compare a small brushed gearmotor, a direct brushless cable drive and an integrated motor module.** On paper the 11 g geared motor and 51 g brushless motor each make about 6.2 N at the working currents we chose. The small motor's rotor presents about 22 times the resistance to acceleration at the fingertip. That ratio depends on estimated rotor inertia and the cable drums, so vary both. Motor price alone misses assembly and the cost of the independent stop.

These [price references](../../../../revc/force/affordable/prices.csv) were checked on December 16. Use ordinary prices before shipping or duty. The [calculation](../../../../revc/force/affordable/motors.py) separates source checks from operating hypotheses. Run `python3 -B -m revc.force.affordable.motors`. All loads, currents and heating below are calculations for exploration, not ratings.

## Check the speed and torque claims against energy

A simple permanent-magnet brushed motor uses the same constant for torque per ampere and voltage per radian per second in consistent units. Let v be supply voltage, i current and w₀ the unloaded speed. With fixed gearing and positive resistance the ideal converted power at speed w below w₀ cannot exceed v i w/w₀. Gears and friction reduce the available power further. This check assumes fixed flux, fixed voltage and comparable tests.

- [DFRobot FIT0483](https://www.dfrobot.com/product-1433.html) lists 155 rpm unloaded at 6 V and 60 mA. Together 90 rpm, 0.7 kgf·cm and 170 mA would give 0.647 W at the shaft against a 0.592 W ideal conversion ceiling. Either the conditions differ or an entry needs correction. A [forum](https://www.dfrobot.com/forum/topic/3086) concerns other gear ratios. We cannot assign those measured currents to this motor. Model a 12 Ω example with 60% drive efficiency. The two listed speed/current points would instead imply 18.6 Ω. Challenge the example at both values.
- The much heavier [DFRobot FIT0522](https://www.dfrobot.com/product-1618.html) lists 1 kgf·cm at 80 rpm, which yields 0.822 W at the shaft. The adjacent 1.7 W cannot also be shaft power at that operating point. Estimate resistance from its 3 A stall figure. The assumed 44% efficiency models the gearbox in the direction of drive.
- [Pololu 5219](https://www.pololu.com/product/5219/specs) has a more useful [measured running curve](https://www.pololu.com/file/0J1487/pololu-micro-metal-gearmotors.pdf), revision 6.2, pp. 3–4, 61. For output torque x in kgf·mm it fits 220 − 12x rpm and 0.066 + 0.036x A at 12 V. Solving both gives 16.53 Ω and 57.5% effective transmission efficiency. The efficiency term is additional to the empty running current. The graph differs from the rounded listing and visibly departs from the fit at high load. Use 0.18 A as a working screen from its [one-quarter stall guidance](https://www.pololu.com/product/5219/faqs). Preserve the 20 kgf·mm instantaneous gearbox ceiling. Even a short stall may damage it. The running curve gives no evidence for prolonged zero-speed holding.

See [numerical power checks](../../../../revc/force/affordable/evidence/motor_bounds.csv) and the [working points](../../../../revc/force/affordable/evidence/drives.csv). The effective radius is contact travel per radian of output motion. It combines the drum and joint geometry. Divide by gear reduction to get travel per radian of rotor motion. Rotor inertia divided by the square of that distance gives equivalent mass. An 8 mm working stroke does not by itself make a full hand.

## Preserve the uncertainties of small brushless drives

The [iPower GM2804](https://shop.iflight.com/index.php?product_id=288&route=product%2Fproduct) includes an AS5048A magnetic encoder for $38.99 before promotions. The [bare motor](https://shop.iflight.com/index.php?product_id=1153&route=product%2Fproduct) lists $21.99. The maker reports 250–350 gf·cm at 10 V, 0.8 A, 9 Ω internal resistance, 12 slots and 14 poles. For the [GM3506](https://shop.iflight.com/index.php?product_id=1155&route=product%2Fproduct) the corresponding figures are 600–1,000 gf·cm at 12 V, 1 A, 5.6 Ω, 24 slots and 22 poles. Its encoder version showed preorder. Neither listing establishes winding connection, continuous hold duty or whether load current means supply or phase current.

We assume those resistances are line to line and use half per phase. Peak sinusoidal phase current is the control convention. The electrical power term is 1.5 times the current component times the corresponding phase voltage. The torque constants of 0.043 and 0.064 N·m/A are estimates. The [previous GL30 study](../SPIN.md) explains this convention. The model assumes separate losses while moving, provisional inductances and inertias, thermal screens and working lever ratios. The GM2804 drum needs an axial extension or mechanical leverage because its shaft is 8 mm across. Include that interface.

## A $43.90 integrated drive still needs independent protection

The [M5Stack U188](https://shop.m5stack.com/products/rollercan-unit-with-bldc-motor-stm32) combines a brushless motor, controller, magnetic encoder and controller area network interface. The [manufacturer](https://docs.m5stack.com/en/unit/Unit-RollerCAN) specifies 0.5 A continuous phase current without forced cooling and 1 A briefly. It reports 0.065 N·m at 16 V and 927 mA. Do not transfer that current directly to the phase model. We screen a nominal 200 rpm/V winding, 12 V bus and explicitly assumed electrical losses. No firmware execution or hardware measurement.

- On the [main schematic](https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/779/sch_Unit-RollerCAN_V1.0.pdf), U6 runs the loop and controls U9 through DRV_EN and PWM_EN. The shown connectors do not expose a separate stop input. External source isolation alone does not demonstrate fast phase cutoff, protection during regeneration or mechanical support.
- We read M5Stack Technology's MIT-licensed [internal firmware at 5410e37](https://github.com/m5stack/M5Unit-RollerCAN-Internal-FW/tree/5410e37b6910eb3a80c7446bdfbdd3ce93893389/code/Unit-RollerCAN/Core). [CAN commands](https://github.com/m5stack/M5Unit-RollerCAN-Internal-FW/blob/5410e37b6910eb3a80c7446bdfbdd3ce93893389/code/Unit-RollerCAN/Core/User/can/can_protocol.c#L618-L627) and the [motor routine](https://github.com/m5stack/M5Unit-RollerCAN-Internal-FW/blob/5410e37b6910eb3a80c7446bdfbdd3ce93893389/code/Unit-RollerCAN/Core/User/motordriver/motordriver.c#L517-L530) allow requests up to 1.2 A. [Timer initialization](https://github.com/m5stack/M5Unit-RollerCAN-Internal-FW/blob/5410e37b6910eb3a80c7446bdfbdd3ce93893389/code/Unit-RollerCAN/Core/Src/tim.c#L90-L100) disables both timer break inputs. A request limit does not promise physical current. The shipping version and other driver protections remain untested. We read source only and redistribute none.
- Do not inherit the module's limits as our protection design. Independent latched permission, current monitoring, fault handling, fresh commands and mechanical support still need implementation and evidence.

## What could move just the last fraction of a millimetre

The [Dayton CE32A-8](https://www.daytonaudio.com/product/1137/ce32a-8-1-1-4-mini-speaker-driver-8-ohm) lists $8.99 suggested retail. Its [specifications](https://www.parts-express.com/pedocs/specs/285-101-dayton-audio-ce32a-8-specifications.pdf) give 2.2 N/A, 7.01 Ω, 0.29 mH, 0.49 g moving mass including air, 0.68 mm/N suspension compliance and 0.7 mm linear excursion. The [Tectonic TEBM28C10-4B](https://www.parts-express.com/pedocs/specs/297-2173--tectonic-tebm28c10-4b-spec-sheet.pdf) offers 2.9 N/A, 3.8 Ω, 0.1 mH, 1.19 g, 1.0 mm/N and 2.8 mm peak to peak. Both are audio transducers. A static load path would need its own guide and support. Neither has an established robotic load or direct-current rating. Compare the [earlier second-drive result](../BALANCE.md).

SHA-256 for the Pololu curve, M5Stack main schematic, Dayton parameters via Parts Express and Tectonic sheet in that order

```text
fb949beb58a92c4dff4d6e1849c8989761ddabe3a3224075755ad71561520ed0
d9656db1a9073a87c1fb7d6555bd42aa372b656fd9c8568356c508e9d116383f
e0c12b6e9027f9bf40fb35859322c2748c9d75c3cea4a0eb204f7bde7143618d
885b0f843d1c75f4eaafd210b32ab2bb5450eae31673182f6762c533c5c900b3
```
