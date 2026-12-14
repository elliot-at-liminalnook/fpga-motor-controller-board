# Temperature shutdown needs a noise check at U1401

**A valid cold motor could look like a disconnected temperature sensor.** On the routed board `e631886711e3`, the long data pattern raises the simulated input **10.09 mV above** the broken-wire threshold. Across the selected 55.56 ns bit period it spends 0.378 ns in total above that threshold. A real false trip would interrupt motion. The model cannot tell whether the chip will respond to such brief excursions.

**Keep the hardware trip and the fitted 33 Ω resistor R121.** The model predicts a risk at a comparator input. It does not predict a latched shutdown. Check both the input and the shutdown path with the real edge speed, input capacitance and comparator response before relying on the result. Any physical work needs separate authorization.

## The long temperature trace picks up the current data

The [independent signal check](../independent/SI.md) identified AU_SD as the largest neighbor of AU_TEMP. Its screening estimate was 2.85% near the driving end. That percentage describes a line model. The voltage that matters is at pin 6 of comparator U1401, which tests whether sensor TH101 is connected.

The [circuit model](temp_noise.py) checks the actual connections from U105 pin 6 to the FPGA module socket J2501 pin 10 through R121. It checks the temperature divider, C1403, the 590 kΩ measurement tap and both comparator inputs. The data route after R121 measures 225.29 mm. The branched temperature connection measures 235.74 mm. Nine neighboring sections total 46.06 mm, including 16.26 mm at a gap of 0.264 mm.

[The field calculation](coupled_line.py) estimates 0.080 pF of mutual capacitance. Spreading that charge instantly over C1403's nominal 100 nF would predict just 2.64 µV at 3.3 V. The signal takes time to reach the capacitor. Inductance in the connection lets a much larger brief voltage appear at the comparator.

## A negative pulse cannot trigger the high threshold

[The four-bit model](temp_train.py) considers all 16 histories at 18 MHz after an initial low. It reconstructs the responses from the unit step and replays the selected patterns in ngspice 47. The absolute peak at the open-wire input rises from 7.13 mV in the reference case to 44.80 mV in the faster cold case. That peak includes both directions. A negative disturbance would move the signal away from this threshold.

[The signed comparison](temp_margin.py) uses the actual modeled driver supply for each of 114 operating conditions on motor A, phase U. It tests the positive change only. The smallest static margin for this sensor is 38.425 mV. The simultaneous 38.393 mV pulse leaves 0.032 mV. The limiting case combines the low supply, high assumed load and the `swap120` fault study with 60 A from each motor into the two brake branches. This is a sensitivity test. It sets no limit for normal operation.

Do not subtract a disturbance on motor A from a margin on motor B. Across all 684 static fitted cases on this board, motor B phase U has the least cold margin at 37.669 mV. The [earlier static study](TEMPERATURE.md) used a different board.

## A longer history changes the conclusion

**Keep the pickup risk open.** The earlier four-bit ngspice estimate used 5 mm sections of line. It ended just below the threshold. The [separate time solution](temp_modes.py) divides the trace into sections as short as 0.625 mm and accounts for charge left from 64 bits. It uses the same linear circuit. It checks how the numerical method, line resolution and earlier bits affect the result.

At each candidate instant the model chooses a high bit if its contribution raises the voltage and a low bit otherwise. This bounds the sampled peak for any binary pattern of that length. The chosen pattern is retained in `modes.csv`. A bound on earlier history adds less than 0.003 mV to the fitted case. The actual current modulator may never emit that particular pattern. Treat the result as a stress test.

At the limiting supply condition for the long pattern the static margin is 40.507 mV. With the finest line model, four bits can add 47.224 mV there and 64 can add 50.593 mV. The change from the four-bit ngspice case includes a different supply condition and line resolution. Subtracting the two minima cannot isolate the effect of pattern length.

## A local capacitor is worth checking before changing the driver

**Increasing R121 to 68 Ω alone gives no dependable margin.** The finer study crosses the threshold by 0.063 mV in the limiting trial. That sign changes with line resolution. A local capacitor or greater separation gives more margin in every tested case.

The four-bit and 64-bit columns show the lowest remaining cold margin across 114 matched supply and load combinations each. A negative value means that the model crossed the threshold. The delay is the time in the four-bit model until the received edge stays above 70% of the logic supply. It excludes source clock delay and setup time.

| Trial | Four bits, 5 mm | 64 bits, 0.625 mm | Receiver delay |
|---|---:|---:|---:|
| Fitted 33 Ω | +0.032 mV | −10.086 mV | 2.42 ns |
| Replace R121 with 47 Ω | +3.51 mV | −5.17 mV | 2.71 ns |
| Replace R121 with 68 Ω | +7.11 mV | −0.063 mV | 5.06 ns |
| Add 470 pF by U1401 | +31.21 mV | +31.16 mV | 2.42 ns |
| Give the two closest sections a 0.54 mm gap | +24.55 mV | +20.77 mV | 2.42 ns |

The 470 pF trial adds a local branch at pin 5 with 1 nH and 1 Ω in series. Check the effect on a genuine sensor break before considering a change. The spacing trial substitutes the local field profile with the route lengths fixed. Neither trial changes the board or its parts list.

## The source edge is plausible, the exact pickup is unknown

The [Texas Instruments AMC1306M05 data sheet](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf), SBAS734D page 12, lists a 10–90% rise time of 0.8 ns typical and 3.5 ns maximum at a 15 pF load for a 2.7–3.6 V supply. The fast model's 0.4 ns internal ramp through 22 Ω gives 0.803 ns on that fixture. The reference 1 ns ramp through 35 Ω gives 1.425 ns. The fixture calculation and transient solution agree within 0.0002 ns. Matching one test does not establish the actual output resistance.

The fast case combines a −40 °C sensor, 12 pF receiver, 2 pF per comparator input and 3 nH and 0.12 Ω in series with the 100 nF capacitor. The reference uses 100 °C, 5 pF, 4 pF, 1 nH and 0.05 Ω respectively. These assumed combinations do not have assigned probabilities. The model omits other simultaneous signals, shared return noise, common-mode switching and comparator pulse rejection.

## The two solutions miss one numerical criterion

**Retain a disagreement.** The largest difference in single-edge voltage at corresponding times was 2.00635 mV on the 22 Ω source and 5 pF receiver trial. The limit was 2 mV. Matched four-bit absolute peaks on the 5 mm line grid differ by at most 0.523 mV. Halving line sections from 1.25 to 0.625 mm changed the 64-bit margins by at most 0.639 mV. Halving the time spacing from 5 to 2.5 ps changed the peak by at most 0.011 mV against 0.1 mV allowed.

The fitted trial combines a cold sensor with an assumed 3.342 V driver, high load and `swap120` current paths. This combination bounds one fault case. Normal operation needs its own measured waveform. The initial modal run stopped because the reader accepted only picofarads for C1403. The corrected code preserves nanofarads for that capacitor, picofarads on the line and kiloohms for the bias resistors. A known divider and time constant check the conversions.

## Reproduce the numerical checks

Run `python3 -B qualification/rebuild.py --from-stage signals --through signals` from `board/rev-b` after the board and supply stages. The independent signal scan reports disagreement. The workflow keeps its nonzero result and completes the comparison. The data and input hashes are in `out/fields/sensor-noise`.

- The [field tests](tests_temp_noise.py) check polarity, reversed trace direction, an isolated line, connection mistakes and a floating segment.
- The [sequence tests](tests_temp_train.py) exercise history selection and accumulation. Direct replay changed the selected peak by up to 0.706 mV. The 4.61 mV change with refinement exceeds the 2 mV numerical comparison criterion.
- The [signed tests](tests_temp_margin.py) reject an inverted result and an invalid connection. They check the [separate time solution](temp_modes.py) against known resistor, inductor and capacitor responses. Both methods use the same passive line equations. Agreement could validate the numerical solution only.
