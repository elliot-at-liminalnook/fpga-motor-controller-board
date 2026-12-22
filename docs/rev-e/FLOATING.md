# Verify the small gate supply through braking

**Raising the local supply floor helped more than increasing the storage capacitor in these tests.** Under deliberately combined stress, the 470 nF case dropped below the [LMG1210's 3.8 V operating floor](https://www.ti.com/lit/ds/symlink/lmg1210.pdf#page=4) in 29 of 122 electrical episodes. Fourteen of those episodes belong to the original duty comparison. In each of the fourteen, the minimum on the worst phase occurred when torque reversed. A low average speed does not guarantee enough recharge time.

[Supply records](../../reve/evidence/floating-duties.csv.gz) · [near the minima](../../reve/evidence/floating-traces.csv.gz) · [assumptions and sources](../rev-c/REFRESH.md) · [unresolved speed fault](OVERRUN-TEST.md)

## Each upper switch needs power above the moving motor terminal

A bootstrap is a capacitor that travels electrically with that terminal. The driver uses its charge to hold the upper transistor on. A diode replenishes it while the lower switch holds the terminal low. Timing, gate leakage and the voltage lost on the charging path determine the minimum supply. A bigger capacitor helps with a single droop. It cannot cure a persistent shortage of charging voltage.

| Assumptions | Effective capacitance | Lowest across 68 ordinary drives | Lowest across 54 speed challenges | Drives below 3.8 V | Drives past diode current data |
|---|---:|---:|---:|---:|---:|
| BAT46WJ, 5.00 V nominal | 470 nF | 4.375 V | 4.375 V | 0 | 0 |
| BAT46WJ, combined, 4.75 V | 470 nF | 3.698 V | 3.547 V | 29 | 18 |
| BAT46WJ, combined, 4.75 V | 2.2 µF | 4.042 V | 3.785 V | 2 | 0 |
| PMEG10010ELR-Q, combined, 4.75 V | 1 µF | 3.859 V | 3.754 V | 3 | 0 |
| BAT46WJ, combined, 4.95 V | 1 µF | 4.089 V | 3.898 V | 0 | 0 |
| PMEG10010ELR-Q, combined, 4.95 V | 1 µF | 4.059 V | 3.954 V | 0 | 0 |

The combined cases use 34 nC gate charge, 3 nC recovery, 0.7 nC dynamic charge, 9 mA gate leakage, 0.85 mA bias, 0.5 mA back leakage, 0.7 Ω charging path, 2 mΩ lower channel and 53 ns lost opportunity. See the [recorded diode data](../../revc/reference/refresh.csv) and [source conditions](../rev-c/datasheet-log.md). The PMEG model keeps the first available forward drop below 100 mA. Effective capacitance includes any voltage and temperature loss. Neither diode is qualified. The upper-rail 5.25 V example left less than 1 mV nominal upper headroom and exceeded the BAT46WJ current table in all 122 episodes. Its first charge starts from a preset 4.45 V.

## Check the time sequence and preserve the bad cases

The [floating supply model](../../reve/lab/floating.py) reads each energized interval and the following fully conducting lower interval from the three-phase simulation. It subtracts gate and leakage charge before replenishment. The [integrator](../../reve/lab/floating.c) solves each piece of the diode curve in time, including low source voltage when the capacitor is initially charged higher. It estimates the conducting phase drop using average endpoint current between releases. Replacing that average with either endpoint gave the same 29 low-voltage outcomes. The lowest regulated PMEG estimate then ranged from 3.949 to 3.958 V.

The initial charge bypasses startup. Each phase ends at the last complete refresh interval. Actual motor voltage, current and control still use the commanded pulse after a modeled gate supply failure. The table counts suspect episodes and cannot predict that subsequent operation. Cases 1023 and 1041 stopped with a current-sample fault. Their earlier intervals remain. Of the 122 runs, 54 cover demanding motion through 36 rad/s at the joint. The other 68 include high winding temperature and 2 s pulses. These conditions have no field occurrence probabilities.

[189 repeating cases](../../reve/evidence/floating-fixed.csv) converged to the earlier independent fixed-point calculation from both 3.86 and 5.18 V. The complete-run charge residual stayed under 0.000000007 nC. An independent numerical integration checks a sequence crossing diode boundaries. These are numerical checks. Verify actual diode drop and reverse bias, simultaneous three-phase rail demand, contact bounce, cold and hot leakage, capacitor bias, shutdown, startup and measured voltage at the transistor. Gate permission still needs a separately observed ready state.
