# Challenge the calibration with an unfamiliar converter

**The alternative converter agrees with a separate bit-by-bit implementation on 2,492,496 cases.** It includes missing digital values and abrupt changes in step width. The check establishes algorithm agreement. Device measurements still need to establish which error patterns matter on a finished channel.

## A large change in the internal circuit can occur between neighboring numbers

A successive approximation register (SAR) converter tries the largest binary weight first and keeps it if the input is high enough. It repeats the comparison with progressively smaller weights. The [ST application note AN5346, sections 2.1–2.3](https://www.st.com/resource/en/application_note/dm00625282.pdf#page=3) describes the principle for the G4 family. [AN2834, figure 1](https://www.st.com/resource/en/application_note/an2834-how-to-optimize-the-adc-accuracy-in-the-stm32-mcus-stmicroelectronics.pdf#page=6) and [Analog Devices' converter article, figure 3](https://www.analog.com/en/resources/technical-articles/successive-approximation-registers-sar-and-flash-adcs.html) explain the capacitor array.

Moving from 2,047 to 2,048 changes all twelve bits. A slight weight error can make one output code very wide or another disappear. A smooth interpolation fitted every 16 codes need not recover that difference. Noise may smooth a transition after averaging. The controller still receives individual integer readings.

## Test the algorithm without assuming an internal chip design

The [plant](../../reve/lab/sar.py) uses 12 binary weights and a dummy unit. It gives N unit capacitors a total mismatch drawn with standard deviation 0.019√N in units of the smallest capacitor. It renormalizes by total capacitance and reduces variation if the largest raw carry-width error exceeds 1.7 counts at 25 °C. Thermal changes use 9% of a new mismatch pattern per 35 °C. Sensor, gain and linear drift remain paired with the [reference case](CALIBRATION.md).

These are stress hypotheses. [ST DS12288, pages 142–150](https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=142) gives context. A fast, single-ended input using one converter at 3 V and 25 °C has 1.1 counts typical differential linearity error, 1.9 maximum under the table conditions. Multiple converters together have different conditions. The internal trimming, bit grouping and actual population are unknown. Neither the weights nor the occurrence of skipped values can be attributed to the manufacturer.

## Check both sides of every transition

1. Execute twelve comparisons, largest first. The independent implementation computes the minimum input needed to reach each possible output from the bottom bit up. A required one needs both a successful comparison and sufficient remaining input. A required zero allows a larger leading choice to meet the target immediately. Taking the larger and smaller threshold respectively preserves a skipped code at a carry.
2. In the [compiled winding experiment](../../reve/lab/meter.cpp), store differences between these thresholds and ideal half-count crossings to the nearest 1/524,288 of a count. Starting at the ideal integer output, walk to the matching interval. Apply actual gain, offset and noise **before** the decision. Only the resulting integer goes to the controller. Commissioning takes individual, normally distributed noisy readings. Moving trials use the existing correlated, bounded noise approximation.
3. Use 16 development devices, 3 channels, 3 temperatures, 4,095 edges sampled on both sides at a distance of 0.00001 count, and a separate 9,119-point ramp. The [144 channel and temperature cases](../../reve/evidence/sar.csv) include 110 missing values counted across channels and temperatures. The largest edge deviation was 1.5562 counts and largest excess width 1.853 counts. Packed edges moved by less than 0.000001 count. All three methods produced identical outputs at the check points. A second run of the original 7,872 [feedback tests](CLOSED.md) reproduced the recorded rows exactly.

The [receipt](../../reve/evidence/sar.json) records compiler and inputs. [The source inventory](../../reve/evidence/conversion-sources.json) identifies two locally verified ST documents and three online-only sources. The [calibration comparison](MATCHED.md) explains why the new model matters.
