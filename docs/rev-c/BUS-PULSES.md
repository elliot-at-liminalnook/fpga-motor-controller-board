# Ripple can set the size of the drive

**Price both storage and repeated current.** One 1,000 µF capacitor satisfies the study's disconnect energy calculation for a heavy motor. The same candidate needs five units in parallel to carry the alternating current from normal switching. A 24-axis robot can save about $87 in these parts by accepting roughly 206 cm³ of additional capacitor bodies, higher stored energy and a different assembly process. Verify [current in each unit](SHARING.md) before accepting either count.

## The battery and the capacitors see different currents

Each motor phase repeatedly connects to the supply and disconnects. The motor current keeps flowing through this sequence. A local capacitor can deliver a large part of the pulsed demand while the battery provides the average. The alternating component is called ripple. Its heating effect depends on root mean square (RMS) current, including the intervals when the capacitor charges.

The example uses an 8 to 1 heavy joint at 12 rad/s and 23.2 V with a 60 kHz bridge. Each drive has its own energy storage. Numbers in the last four columns are AC amperes RMS under the assumption that the source provides only the mean.

| Phase peak | Mean supply, periodic model | Published equation | Exact constant-current pulses | With winding ripple | Executed processor and switching model |
|---|---:|---:|---:|---:|---:|
| 30 A | 12.62 A | 13.725 | 13.725 | 13.729 | 13.721 |
| 60 A | 30.62 A | 27.336 | 27.336 | 27.339 | 27.254 |

The 12 to 1 alternative needs 20 A for the same ideal torque at the requested speed. Its calculated ripple at 23.2 V drops to 8.99 A. This changes motor speed, reflected inertia and the response to a fault. Keep the [disconnect fault](ISLAND.md) at 72 A until a different independent limit is established. Do not count this reduced-load comparison as meeting the 60 A controller goal.

### Three calculations expose different errors

1. The [analytical model](../../revc/bus_pulses.py) sorts the three pulse widths and integrates current and charge through the seven switching intervals. It checks mean current against the time-weighted sum of all three phases. [Kolar and Round, equation 28](https://www.ams-publications.ee.ethz.ch/uploads/tx_ethpublications/round_JournalIEE_2006.pdf#page=5) gives an independent result with sinusoidal phase currents. The two agree within 50 µA on the fine angular grid.
2. The next calculation solves the periodic resistance and inductance equations between transitions at a fixed rotor angle. It checks winding power separately by quadrature. A moving case averages over one electrical revolution. A hold uses the highest RMS angle. Changing from 720 to 2,880 angles changes the scored ripple by less than 1 mA. The peak of a single pulse can be much larger.
3. A [disposable supply recorder](../../revc/supply_trace.py) samples delivered charge inside the [emulated Cortex-M4 motor simulation](PROCESSOR.md). The compiled controller runs unchanged. The program compares every original output byte with an uninstrumented run. All 70 runs completed with matching logs. The switching plant, fixed speed, feedback, power devices, source and scheduler are simulated. No complete FPGA or physical sensor path is involved here.

The comparison spans [192 operating points](../../revc/evidence/bus-pulses.csv) from 22.04 to 42 V, each at one of two loads and in motion, braking or holding. Each phase includes a 3 mΩ wire, the [sensor and trace allowances](RAIL-POWER.md) and a fixed conducting switch resistance. The supply is ideal. The pulse calculation omits device capacitance, switching delay and pulse rounding.

The [70 processor comparisons](../../revc/evidence/supply-pulses.csv) use a 10 ms warmup then a turn rounded to whole control intervals, or 100 intervals in a hold. In a hold the current vector leads the rotor by 90 electrical degrees. A regression prevents comparing these two angles as if they were equal. The largest difference is 0.111 A on the returning arm at 33.6 V. Binning every 27.8 ns gives 0.718 A there against 0.829 A from the periodic model. At 55.6 ns it falls to 0.669 A. Averaging across a transition can hide current. Halving the plant step on the heavy 23.2 V subset changed the finest-bin result by less than 0.7 mA. Pulse timing and actual impedance remain uncertain. The sizing screen uses the larger demand across the sampled trials.

## Equal sharing gives a starting count

The [bank calculation](../../revc/reservoir.py) compares four 63 V Panasonic families. It requires enough capacitance at the −20% tolerance limit to stay inside an illustrative local voltage budget with a 5 µs response. With eight series cells the delayed trip and terminal target are 38 V and 46 V. With ten they are 47 V and 55 V. These are study assumptions. The disconnected arm and light-joint examples start at 36 A and 6 A. A larger shared energy sink cannot take credit across a broken lead.

For the eight-cell heavy motor the screen uses 13.769 A continuous and 27.461 A during boost. It applies the 60 kHz comparison factor to all ripple. It treats the published 100 kHz impedance or equivalent series resistance as a lumped resistor. The estimate does not bound behavior at another frequency or temperature.

| Series | Nominal each | Minimum for energy | Minimum for ripple | Installed in this screen | Voltage bound | Illustrative boost fraction |
|---|---:|---:|---:|---:|---:|---:|
| FS | 1,000 µF | 1 | 5 | 5 | 39.36 V | 4.4% |
| ZT | 82 µF | 7 | 6 | 7 | 45.84 V | 21.5% |
| ZS | 150 µF | 4 | 5 | 5 | 44.17 V | 10.4% |
| ZL | 220 µF | 3 | 4 | 4 | 43.36 V | 23.8% |

The last column blends the two squared RMS currents until their average reaches the squared bank rating. It assumes equal sharing, many cycles and a continuous background load. It cannot determine a permitted pulse length, recovery interval or service life. [Unequal paths and high frequency bypass capacitors](SHARING.md) can invalidate that estimate.

## Count energy, volume and assembly along with price

Each robot here has eight light joints, eight intermediate arms and eight heavy drives with an 8 to 1 reduction. There is no electrical credit for pulse cancellation between them. The table lists body cylinders, excluding connections and keepouts. Stored energy uses +20% tolerance at 33.6 V for precharge planning.

| Family | Per light / arm / heavy | Parts per robot | Indexed parts | Body volume | Stored energy |
|---|---|---:|---:|---:|---:|
| FS | 1 / 2 / 5 | 64 | $102 | 322 cm³ | 43.35 J |
| ZS | 1 / 5 / 5 | 88 | $189 | 116 cm³ | 8.94 J |
| ZT | 2 / 8 / 7 | 136 | $237 | 112 cm³ | 7.55 J |
| ZL | 1 / 3 / 4 | 64 | Unknown | 84 cm³ | 9.54 J |

The FS is a 25 mm tall leaded part. ZS and ZL bodies are 16.8 mm high. Full mounting and vibration allowances remain open. ZL would match the ZS parts total near $2.96 each at quantity 64. Verify the exact variant and price. The [source record](datasheet-log.md) and [price tiers](../../revc/reference/interface-prices.csv) identify the comparisons.

The [160 bank checks](../../revc/evidence/reservoir.csv) include unequal current, further 20% capacity loss with doubled resistance, one disconnected unit and a late 50 µs response. These are sensitivities. Combining the capacity change, doubled resistance and 25% unequal sharing raises the FS robot to $115 and the ZS robot to $222. The [280 inventories](../../revc/evidence/reservoir-robot.csv) retain missing prices explicitly. A future selection needs frequency-dependent losses, aged impedance, mounting vibration, temperature, source and branch protection, actual duty and local braking requirements.
