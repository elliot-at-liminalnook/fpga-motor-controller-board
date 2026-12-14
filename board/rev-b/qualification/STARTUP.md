# Reset release has little voltage margin

**Keep the startup hold on PCB `e6318867`.** The 3.3 V supply can be high enough for an already running controller yet barely clear the threshold for starting it. At idle, U1501 has about **1.6 mV** of margin against the modeled high release threshold on the 0.05 mm grid. Verify startup under the actual module load, including ripple and temperature. The powered voltage and charging checks in [LOGIC.md](LOGIC.md) answer different questions.

Do not raise the voltage without reviewing the upper alarm, fault isolation and component ratings. The installed feedback resistors remain R903 at 56.2 kΩ and R904 at 10.2 kΩ. [A shorted U902](CUTOFF.md) remains an independent fault.

## A running load cannot by itself explain a startup failure

U1501 is a voltage supervisor. It keeps the controller in reset while power comes up. [TI SBVS050N pp. 3, 6–7](https://www.ti.com/lit/ds/symlink/tps3808.pdf#page=6) gives a nominal 3.070 V threshold for TPS3808G33DBVR. The upper falling threshold at +1.5% is 3.11605 V. The release threshold can be higher because of hysteresis, the separation between turning off and turning back on.

The study multiplies the upper falling value by 1.025 to test 3.193951 V. Adding 2.5% of the nominal voltage instead gives 3.1928 V. Using the higher figure leaves 1.56 mV at idle. Using the other leaves 2.71 mV. Both are static calculations.

| Upper and lower resistance | Margin to release at idle | Margin to remain running | Margin to restart with the operating load still present | Smallest other operating or alarm margin |
|---|---:|---:|---:|---:|
| 56.2 and 10.2 kΩ fitted | 1.56 mV | 74.26 mV | −3.64 mV | 46.63 mV |
| 55.6 and 10.0 kΩ | 26.25 mV | 98.96 mV | 21.06 mV | 49.34 mV |
| 56.0 and 10.0 kΩ | 45.87 mV | 118.58 mV | 40.68 mV | 28.78 mV |
| 113 and 20.5 kΩ | −1.23 mV | 71.47 mV | −6.43 mV | 43.85 mV |

The table uses 38 solved load and return cases at 0.05 mm. The earlier 0.07 mm calculation left 1.59 mV at idle. The largest voltage change in the divider comparison was 0.097 mV or less. Only the idle cases represent initial release. The loaded restart case explores what might happen if a load persists across a brief interruption. Some loads require the motors to have been enabled. Confirm which loads persist during a real reset.

The [divider model](divider_choice.py) uses the extracted ground drops, 495/500/510 mV regulator references, ±0.35% per resistor and ±70 nA feedback leakage. The alternatives reuse the original copper and loads. Any adopted change needs a new load and protection assessment.

## The Ethernet clock has time to start in the linear model

**Check the power ramp itself.** [TI SNLS638C pp. 7–12](https://www.ti.com/lit/ds/symlink/dp83825i.pdf#page=8) calls for 0.5–40 ms ramps from zero to full voltage, digital before or simultaneous with analog, up to 200 ms separation and no more than 0.3 V residual supply. The analog input connects through FB2401. Both local voltages need checking.

- [U902, SLVSG98B p. 6](https://www.ti.com/lit/ds/symlink/tps628302.pdf#page=6) gives 530–1,300 µs to 95%. Linear extrapolation gives 0.558–1.368 ms to full voltage. The shorter ramp clears the lower bound by only 58 µs. This extrapolation misses startup curvature and the bead and capacitor transient.
- [Y2401, SiT1602B rev. 1.08 pp. 1–2](https://www.sitime.com/datasheet/SiT1602) is the 25 MHz reference. The trial allows 5 ms to start after reaching 2.97 V. If the clock arrives after power, hold reset low until at least 100 µs after clock stabilization. The minimum reset pulse is 25 µs.
- The open timing pin on U1501 gives a 12–28 ms trial. The earliest release leaves 6.91 ms beyond the 100 µs clock condition. TI's timing test used 100 kΩ and 50 pF. Actual loads differ. Wait at least 50 ms after stable power and 2 ms after reset before starting a management transaction. Enforce both conditions.

## The configuration pull can change a mode bit

**Check the field-programmable gate array (FPGA) pin settings before relying on the external resistors.** An input sampled during startup selects the Ethernet mode. The FPGA can pull that wire high before the programmed logic takes over. The table includes the actual drop in the return path.

| Powered state at medium internal pull | Highest modeled input | Comparison level | Wrong strong pull |
|---|---:|---:|---:|
| Six Ethernet configuration pins | 373 mV | 600 mV | 904 mV |
| Two transmit and management inputs | 613 mV | 800 mV | 1,489 mV |
| Six enable and scan controls | 405 mV | 800 mV | 966 mV |
| Twelve motor switching inputs | 389 mV | 550 mV trial | 950 mV |

The management clock MDC relies on the Ethernet chip's internal pull-down. Without it the test reaches 840 mV. The wrong strong pull exceeds every comparison level in at least one case. Verify pin configuration at reset and after programming. Never depend on a software command to establish these startup levels.

The reset line sees a further load from the 10 kΩ pull-up R1501, the Ethernet reset input and the FPGA readback through R2618. With the medium configuration pull the model requires 845.2–848.2 µA at 0.4 V. U1501 specifies 1 mA there with its supply at or above 1.8 V. Immediately below 1.8 V, the corresponding trial needs about 520 µA at 0.3 V against 400 µA specified. Excluding the FPGA contribution reduces demand to 360 µA. The actual point at which the module pull becomes active is unverified. Check brownout, early ramp, partial supply and a readback pin mistakenly driven high separately.

## Evidence and replay

The following are model inputs. They do not certify readback voltage while supplies are absent.

- [Gowin UG985-1.9.5E p. 15](https://cdn.gowinsemi.com.cn/UG985E.pdf#page=15), [UG987-1.3.3E §3.3.2](https://cdn.gowinsemi.com.cn/UG987E.pdf#page=15) and [DS1103-1.1.1E table 3-16](https://cdn.gowinsemi.com.cn/DS1103E.pdf#page=63) support the configuration study. Compare no pull, 50, 150 and 400 µA plus 10 µA leakage. Treat the current as a constant upper trial at low voltage. Its published test conditions do not cover every supply and pin voltage.
- The [Ethernet pin table and strap thresholds](https://www.ti.com/lit/ds/symlink/dp83825i.pdf#page=3) support the internal 13 kΩ pull-down and 15 µA leakage trials. Use 1% and another 1% over 100 °C for the external Yageo pull resistors. The [SN74LVC244A](https://www.ti.com/lit/ds/symlink/sn74lvc244a.pdf#page=6) uses 20 µA per input. The [HCS08](https://www.ti.com/lit/ds/symlink/sn74hcs08.pdf#page=5) and [HCS27](https://www.ti.com/lit/ds/symlink/sn74hcs27.pdf#page=5) use 1 µA each. Their 550 mV falling threshold is the 2 V comparison. Confirm thresholds at 3.3 V.
- The [HCS21](https://www.ti.com/lit/ds/symlink/sn74hcs21.pdf#page=5) and [LVC1G123](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf#page=5) each connect two inputs to the reset line. The model uses 1 µA per input and 4 µA in total. The exact input files and revisions are hashed.

Run after the [rail probes](SUPPLIES.md) using the same geometry environment. Keep numerical jobs serial.

~~~sh
source geometry_env.sh
python3 -B qualification/startup_probes.py
python3 -B qualification/tests_startup.py -v
python3 -B qualification/startup.py
~~~

The 0.07 and 0.05 mm grids observe the supervisor sense pin, pull-up and 26 return paths without changing loads. Adding the probe locations left every earlier voltage unchanged on both grids within 0.000001 mV. See `out/qualification/live/startup.json` for the voltage changes between grids, `startup-dividers.csv` for resistor choices, `startup-reset.csv` for drive strength and `startup-pulls.csv` for every control input.
