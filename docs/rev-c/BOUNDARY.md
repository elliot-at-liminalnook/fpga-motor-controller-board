# The existing controller needs real sensor and gate interfaces

**The board sends six streams of bits. The logic test accepted six ready-made signed numbers.** An accurate motor experiment must translate those bits, wait for the samples and pass the commands back through the circuit. It must also account for the opposite shunt polarity and the order of the second connector.

## How the simulator knows what is connected

Read [the preserved checkpoint](../../board/rev-b/HANDOVER.md) without executing anything in it. The [input reader](../../revc/held.py) checks both ZIP hashes, the board hash and the proposed pin constraint hash. It compares the KiCad schematic netlist with the PCB text, connection list and archived pin record. It found 4,053 pin assignments and 4,054 named copper contacts. The extra contact shares a pin. The 154 intentionally open assignments keep their unique names.

An independent [logic binding](../../revc/reference/terminals.txt) names each FPGA ball and carrier pin expected by the simulation. The [path check](../../revc/paths.py) compares it to the preserved constraints and [manufacturer mapping](../../board/rev-b/qualification/MODULE.md). It covers all 120 module contacts, including 64 assigned signals. The oscillator is separate. The 1,192 explicit device-pin checks on 260 parts and features test a subset in more depth against the expected circuit. These tests can find a mismatch across files or a change from the reviewed paths. Agreement does not establish real I/O timing or maker intent.

- The two phase sequences differ. J2501 lists motor A in U, V, W order. J2502 lists motor B in W, V, U order. The [current controller](../../revb/rtl/pair.sv) expects U, V, W for both. Each six-bit gate group has the low switches in bits 0–2 and high switches in 3–5. Reusing a connector index for phase order silently reverses two phases.
- J2501.34 sends the sample clock through U2201 and six series resistors. Each sensor returns one bit through a separate 33 Ω resistor. The [routed timing study](../../board/rev-b/README.md) warns that actual loading differs from the manufacturer timing fixture.
- Position A, B and index Z come from the motor plug. Serial position D comes from the output plug. Both sets of receiver pins share one chip per axis. The controller sees logic outputs. It cannot read the difference between the two cable voltages. See [eight receiver paths and known blind spots](../../board/rev-b/qualification/ENCODERS.md).
- A and B on the two independent permission chains identify safety circuits. Both chains apply to both motors. Either chain can prevent all twelve switches from conducting. The diagnostic scan has 40 ordered bits. It can miss a short pulse, so a controller polling it cannot replace the wired stop.

The [negative tests](../../revc/test/test_paths.py) alter copies in memory. They include a reversed current measurement, phase exchange, wrong pin assignments, crossed driver inputs, clock and encoder swaps, a different gate capacitor, a scrambled status word and all 1,192 individual breaks.

## Conversion signs and scale

At positive current from the switch to the motor, R101.1 is above R101.2. The sense pair runs from R101.4 into U105.2 and R101.3 into U105.3. With a nominal 500 µΩ shunt the input is **−0.5 mV/A**. At +30 A the ideal signal is −15 mV. Apply the same convention on all six phases.

[TI SBAS734D](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf) pp. 3–4 and 25–26 give the AMC1306M05 pins, ±50 mV specified linear range, ±64 mV clipping scale and output coding. In the linear range an ideal long stream has a fraction `0.5 + VIN / 128 mV` of ones. At +30 A that is 0.3828125. Missing analog power or excess common mode can drive an unchanging stream. At clipping there can still be one opposite bit in 128. Detect both kinds of invalid input. The [older range adapter](../../revb/rtl/range_h.sv) assumes ±165 A at full scale for a different design. The digital controller's signed 16-bit full-scale convention is 80 A. That is a third quantity.

At 18 MHz, the [TI switching table](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf#page=12) allows 0.5 ms for analog startup and 32 clock cycles for digital startup under its listed conditions. The digital timing numbers use 15 pF. The [shunt study](../../board/rev-b/qualification/SHUNTS.md) identifies gain errors from real current paths and solder. Do not assume nominal scale is calibrated.

## The circuit adds delay after the logic

For A-U high, R2623 carries the command to U107. The output needs both immediate permission and a delayed copy through R125 and C135. Their nominal product is 1 µs. The other path through U108 holds off the opposite driver while either copy remains high. Driver U101 additionally requires its enable, supply and fault inputs. R107 and R108 drive the same gate through different resistances. C101 stores charge at the gate. The [matched switching studies](../../board/rev-b/qualification/SWITCHING.md) show why removing that capacitor is consequential.

The [logic PWM](../../fpga/trial/rtl/pwm3.v) also separates complementary outputs. At 36 MHz its 24-clock interlock lasts 0.667 µs. The threshold delay, driver propagation, switching interval and diode conduction are distinct. Never add a measured or simulated total delay twice. Device limits and assumptions must be reported with the particular model that uses them.

| Evidence | Scope |
|---|---|
| [Bourns CSS2H-2512](https://www.bourns.com/docs/product-datasheets/css2h-2512.pdf) pp. 1–3 | Resistance and separate current and sense connection regions. The board labels the two sense nodes. |
| [TI SCLS778D](https://www.ti.com/lit/ds/symlink/sn74hcs08.pdf) and [SCLS781D](https://www.ti.com/lit/ds/symlink/sn74hcs32.pdf) pp. 3, 5–6 | Input and output assignments, switching thresholds and delays. The threshold tables have 2, 4.5 and 6 V rows. A 3.3 V interpolation is a model. |
| [TI SLUSD78C](https://www.ti.com/lit/ds/symlink/ucc21750.pdf) pp. 3, 8–9 | Driver polarities, desaturation delay and propagation. Output delay spans 60–130 ns under the printed test conditions. |
| [Infineon IPT067N20NM6](https://www.infineon.cn/assets/row/public/documents/24/49/infineon-ipt067n20nm6-datasheet-en.pdf) pp. 1, 3–5 | Gate, tab and seven source terminals, device limits and test conditions. |
| [TI SBASAB2B](https://www.ti.com/lit/ds/symlink/amc23c12.pdf) pp. 3, 8, 10 | Window comparator and reference. The 280 ns typical delay at 250 mV with 10 mV of overdrive cannot guarantee timing at the board's lower threshold. |
| [TI SLLS849E](https://www.ti.com/lit/ds/symlink/am26lv32e.pdf) and [SLLS848C](https://www.ti.com/lit/ds/symlink/am26lv31e.pdf) pp. 3–5 | Differential input and output mapping. The clock driver supply description on p. 3 conflicts with recommended conditions on p. 4. |
| [TI SCAS414AG](https://www.ti.com/lit/ds/symlink/sn74lvc244a.pdf) pp. 3–4 and [SCLS828A](https://www.ti.com/lit/ds/symlink/sn74hcs165.pdf) p. 3 | Clock buffers and parallel load with rising-edge serial shift. |

The archived [source register](../../board/rev-b/out/qualification/report-00381bf9d8ec/sources.csv) gives source hashes. The [machine record](../../revc/evidence/article.json) identifies the circuit, mapping and control source. No part has been tested on hardware.
