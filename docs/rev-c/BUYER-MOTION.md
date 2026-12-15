# Corrected sensing time preserves normal motion and removes a fast option

**Use 15 kHz for the nine-cell x1 comparison at 12 to 1.** The example needs 12 radians per second at the joint. At its 40 A peak, the estimated speed ceiling across the pack range is 17.55 rad/s. The [repeated thermal test](REPEAT-HEAT.md) separately supports trying that combination with a fan. A functioning independent stop remains [unproven](BUYER-INTERFACE.md).

The correction matters to the alternative with eight motor turns per joint turn. Under the same nine-cell supply and at 60 A, the earlier measurement allowance predicted 25.63 rad/s. With the actual default allowance, even the best fixed switching rate within 15–30 kHz gives 23.49 rad/s. The optional double-speed trial now misses. This estimate uses a synthetic load.

## The motor needs voltage at low charge and power at full charge

A higher switching rate allows more power in the [published transfer model](https://mjbots.github.io/moteus/reference/hardware/). It also uses more of each cycle for current sensing. The lowest supply voltage reduces the speed the motor can reach. The highest supply voltage limits the drive's transfer allowance. The following table takes the lower speed from these two constraints and the default position command limit.

| Series cells | Gear | Current for peak joint effort | Highest joint speed across charge range | Switching rate there | Rates at 24 rad/s |
|---|---|---:|---:|---:|---:|
| 8 | 8 to 1 | 60 A | 20.85 rad/s | 15.29 kHz | None |
| 8 | 12 to 1 | 40 A | 15.30 rad/s | 15.00 kHz | None |
| 9 | 8 to 1 | 60 A | 23.49 rad/s | 18.93 kHz | None |
| 9 | 12 to 1 | 40 A | 17.55 rad/s | 15.00 kHz | None |
| 10 | 8 to 1 | 60 A | 24.74 rad/s | 28.04 kHz | 27.36–30 kHz |
| 10 | 12 to 1 | 40 A | 18.96 rad/s | 19.84 kHz | None |

The table describes only the electrical and command constraints at otherwise constant speed, with 0.10 m motor leads, 40 °C as the earlier ambient reference and no field weakening. Each cell ranges from 2.9 V under load to 4.2 V full. Allow a further 5% drop on the low supply. These peaks need not be sustainable. With ten cells the [warm 30 A stationary hold](BUYER-RATES.md) already misses the model temperature limit at 18 kHz with a 12 V fan. The 27.36–30 kHz range cannot satisfy that hold at the same fixed rate.

The speed ceiling could move for different motors or modes. Increasing resistance by 30%, torque per ampere by 10% and inductance by 15% drops the ten-cell, 8 to 1 result to 22.09 rad/s at the same joint effort. Changing the nine-cell drive to gain 10 could reach 24.65 rad/s at 8 to 1. Its converter then resolves about 161 mA per individual code and the same thermal questions remain. Neither change is a proposed operating setting.

## The hand calculation uses the wire chosen for each load

At 12 to 1, 40 A and 12 rad/s the motor turns at 144 rad/s. Each modeled path includes 39 mΩ of winding, 3 mΩ in the drive, 1 mΩ at contacts and 1.015 mΩ in 0.10 m of 2.5 mm² wire at 80 °C. The 8 to 1 example uses 6 mm² wire, so its path differs.

- The forward voltage is 40 A times 44.015 mΩ plus 7.68 V of motor-generated voltage. The perpendicular voltage is 7 pole pairs times 144 rad/s times 16 µH times 40 A. Together they require a vector of 9.46 V.
- At 15 kHz and gain 20, divide by 0.57735 times 0.91 to obtain 18.01 V at the supply. The low supply of 24.795 V leaves 6.78 V of headroom.
- At the full 37.8 V, the transfer limit is 887.5 W. Shaft power, winding loss and external motor cables need about 559 W. The table also [reports a sensitivity](../../revc/evidence/buyer-motion-best.csv) including internal resistance in that power calculation.
- The [default position controller](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_position.h#L659-L718) can also constrain speed. Use the calibrated motor constant and the [steady base speed](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_control.h#L657-L678) with [field weakening off](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_structs.h#L42-L47). At eight cells, 8 to 1 and 30 A the electrical ceiling is 24.04 rad/s. The command limit lowers it to 23.50 rad/s.

The [calculation](../../revc/buyer_motion.py) checks 216 combinations at 61 switching rates each. It computes speed directly from voltage and power, then independently solves for the even switching frequencies allowed at 12 and 24 rad/s. Both methods agree for every sampled point. A binary search refines the highest speed over all allowed even rates. Replacing it in the direct solution must agree within 0.000001 rad/s. See [the sweep](../../revc/evidence/buyer-motion-sweep.csv) and [input hashes](../../revc/evidence/buyer-motion.json).

## The earlier normal-load voltage screens still give the same decisions

The [historical comparison](../../revc/evidence/buyer-motion-history.csv) recalculates the voltage condition at the original settings with 1.50 µs at gain 20. It covers 7,730 checks, including overlapping excerpts, and leaves each thermal and power calculation unchanged. The smallest corrected margin was 1.11 V across the earlier 5,490 combinations. At groups of installed drives, conservatively combine the highest local supply and smallest earlier margin to bound any one drive's new margin. This lower bound remained positive for all 576 commercial groups checked.

Run `python3 -B -m revc.buyer_interface --local` first. Run `python3 -B -m revc.buyer_motion` for the comparison. The [source notes and license](../../revc/reference/mjbots/README.md) cover the review of mjbots' published inputs. The speed calculations do not execute that firmware. They omit changing load, magnetic loss, bus changes during a cycle, current ripple, actual temperature, overspeed response and support after a fault.
