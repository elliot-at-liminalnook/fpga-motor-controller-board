# From power-on to the first PWM pulse, on the real module

Written 2026-12-10. It covers what the simulations leave out: the time before the FPGA's design runs, when the pins
are set by the chip and the board's resistors, not by `tang25k_top.v`.

## What to take away

- **No gate can be driven at any point before the host has asked a channel to run.** Up to then each channel's
  gate driver is asleep (its ENABLE pin is low), and all twelve gate commands are low. Two independent things keep
  ENABLE low before the design runs: the board's 1.5 kΩ pull-down on FPGA_EN, and SYS_OK, which needs the watchdog
  to be fed, and only a running design feeds it.
- **While the FPGA loads, its pins either float or are pulled up weakly.** Gowin's documents say both, for
  different moments. The board's 1.5 kΩ pull-downs hold every line low in either case: 0.6 V at most, against the
  0.8 V the gates and the gate driver need to read a low.
- **Two times are not known:** how long the module's supplies take to come up, and how long loading from flash
  takes. Neither changes the answer above. Both only make the start later.
- **One known gap, not about power-up:** the FPGA counts the gate driver's 1.2 ms wake-up from its own FPGA_EN, not
  from the driver's ENABLE. If SYS_OK comes later than FPGA_EN, the count can run out before the driver is awake.
  The 2026-12-10 audit's findings 0 and 7 cover this. Another change is adding SYS_OK as an FPGA input.

## Terms

- **Configuration (loading):** the FPGA is a memory-based part. At each power-on it reads its design ("bitstream")
  from the module's flash chip. Until that is done, nothing in `tang25k_top.v` runs.
- **GSR (global set/reset):** a chip-wide signal that holds every flip-flop at its initial value while the FPGA
  wakes up.
- **GOE (global output enable):** the chip-wide signal that lets the pins leave their floating state.
- **PUDC_B:** a configuration pin of the GW5A. When it is low, every pin has a weak pull-up during configuration.
- **ENABLE (DRV8353):** the gate driver's on/off pin. When it is low the driver sleeps, and every MOSFET is held
  off.

## The board's side, which holds through every interval

Every claim in this section comes from `board/dual/circuit.py` and the data sheets it cites. They are repeated here
only where this document relies on them.

- The 12 gate commands (INHx, INLx), FPGA_EN, TRIP_RESET and WDT_KICK each have a 1.5 kΩ pull-down. The chip
  selects have 2.2 kΩ pull-ups.
- The driver's ENABLE pin, M<n>_EN = M<n>_FPGA_EN AND M<n>_TRIP_OK AND SYS_OK. This is two SN74LVC2G08 gates, with
  a 10 kΩ pull-down at the driver.
- SYS_OK = WDT_OK AND RUN. WDT_OK comes from the SN74LVC1G123 one-shot, which a rising edge of WDT_KICK keeps high
  for 1.0 to 1.1 ms. RUN is held low by the 3.3 V regulator's power-good output until the rail is above 95 %
  (circuit.py [18]; TLV62569, SLVSDG1C p7).
- The one-shot's outputs start low: "Glitch-free power-up reset is on all outputs" (SN74LVC1G123, SCES586E p12,
  7.3). So WDT_OK, and with it SYS_OK, is low from the moment the board's 3.3 V comes up until a running design
  kicks the watchdog.
- Gate driver, DRV8353 (SLVSDY6A):
  - With ENABLE low it sleeps. "All gate drivers are disabled, all external MOSFETs are disabled", and the gate
    pins are pulled to their sources by internal resistors (8.4.1.1, p53).
  - It needs up to 1 ms to wake (tWAKE, p12).
  - Its INHx/INLx inputs read 0.8 V or less as low and have a 100 kΩ pull-down each (p12).
  - With all six commands low, both MOSFETs of every leg are off in its 6x mode (table 1, p30). 6x is the reset
    value of PWM_MODE (table 14, p59), and the registers return to it in sleep (p53).

## The sequence

`n` counts clocks of the module's 50 MHz. One clock of `clk36` is 27.8 ns.

| # | Interval | How long, and the source | What the pins do | Can a gate be driven? |
|---|---|---|---|---|
| 0 | Supplies coming up, before the FPGA's power-on reset (POR) lets go | **Not known.** Set by the module's own regulators (Sipeed schematic 52300) and the board's 5 V and 3.3 V. Gowin limits only the ramp rate (DS1103 table 3-7, p48) | No FPGA output is driven. A pin may leak up to 150 µA while its supply is below the threshold: "IHS, Input or I/O leakage current" (DS1103 table 3-8, p49). 150 µA × 1.5 kΩ = 0.23 V | **No.** ENABLE is low: FPGA_EN is pulled down, and SYS_OK is low (the one-shot starts low; RUN is held low until the 3.3 V is good) |
| 1 | POR to READY rising: the chip clears its memory | **5 ms typical, 23 ms at most** (Tportready, UG714 table 4-1, p51) | "The POR circuit ensures that the external I/O pins are in a high-resistance state" (UG714 4.2.1, p53) | **No**, as in 0 |
| 2 | Configuration: the bitstream is read from the module's flash (master SPI) | **Not known.** It is the bitstream's length divided by the SPI clock. The clock may be 2.5 to 105 MHz, one data line by default ("MSPI x1 frequency range: 2.5Mhz~105Mhz"; "The default configuration is MSPI x1", UG714 figure 3-33 notes, p40). The rate is a setting in the bitstream that apicula's `gowin_pack` writes, and this document has not read which setting that is | "All GPIOs output high resistance state before FPGA is waken up" (UG714 4.1, p50). PUDC_B is grounded inside the MG121N package (UG985 MG121N pin list, IOT29A/PUDC_B "GND", p15), so "all GPIOs except PUDC_B weak pull-up" (UG985 pin definitions, p6). The pull-up is "Medium" on the 25K (UG714 table of configuration pins, PUDC_B, p11; UG987 3.3.1, p8): 150 µA at most. The largest figure in the data sheet is 400 µA (DS1103 table 3-16, p53). Against 1.5 kΩ: 0.23 V, or 0.6 V at 400 µA | **No**, as in 0 |
| 3 | Wake-up | **Not given** in the documents read | In order (UG714 4.2.4, p54): (1) GOE turns on and "the FPGA I/O exits the high resistance state and takes on its programmed functions", while GSR holds every flip-flop at its initial value; (2) GSR is released. In `tang25k_top.v` every flip-flop starts at 0 (`seen`, `ok`, `ok36`, `pll_reset`, `waited`), so `go` = 0. The 17 pulled-down lines and the converters' clock and data are `d_x & go`, which is driven low. The chip selects and CAN_TX are not driven. Each pin's own pull is now the one in `tang25k.cst`: none on outputs (UG304 p5) | **No.** FPGA_EN is driven low, and WDT_KICK too |
| 4 | Waiting for the PLL: lock, then 2^19 clocks of unbroken LOCK | **6 ms at most to lock** (TLOCKMAX, DS1103 table 3-37, p72), **plus 10.49 ms** (tang25k_top.v section 3). New on 2026-12-10: if `ok` has not come after 2^20 clocks (20.97 ms), RESET is pulsed for 320 ns and the wait starts again (section 3a). Gowin asks for this (UG306 p74); `tests/test_pll_reset.py` checks it | As in 3: `go` = 0. `dual_top.v` is held in reset (`hold = !go`). Checked in simulation by `test_cst.py` part 5, `tests/test_tang25k_top.py` and `tests/test_pll_reset.py` | **No.** The gating holds FPGA_EN low. With WDT_KICK held low, the watchdog is not fed, so SYS_OK stays low as well: a second, independent barrier |
| 5 | `go`: `dual_top.v`'s own reset | **256 clocks = 7.1 µs** (dual_top.v, `por`) | Every output low, or not driven (`tests/test_tang25k_top.py` P3) | **No** |
| 6 | Startup with the bridges off | Allow at least 25 ms after the converters and supply settle. There is no fixed upper bound. Check register 33 rather than assuming a delay guarantees success. See [the latch test](../../board/dual/TRIP.md). | The PWM timer runs. Two eight-clock clear pulses bracket the forced trip. The watchdog needs both loops to keep completing. | **No.** FPGA_EN stays low. |
| 7 | Wait for manual restart | Exercise the physical stop and confirm release. Both converters, references, the stationary checks, trip and multiplier tests must pass. Each channel needs its own clear while off, a heartbeat and a separate run request. | The logic independently checks the physical stop input and the local proof state. | **No** |
| 8 | Driver wake and setup | After 24 PWM periods (1.2 ms), program and read back the driver registers. The ADCs share the serial bus and must become ready again. See [driver setup](DRV8353.md). | FPGA_EN can rise only after the checks. The logic waits for configuration and the hardware fault input. | **No.** Gate commands are still low. |
| 9 | **First PWM** | At the end of 8 | `pwm3` runs. For the first periods all three legs get the same compare value (channel_core.v: "periods driven alike before the zero readings are taken"; `foc_core2` is open with no voltage asked for). That is switching with no voltage across the motor | **Yes, from here.** This is the first gate pulse |

## What this does not cover

- **No measurement.** Nothing here has been seen on a module. The pull-up currents and the leakage figure are data
  sheet maxima at one voltage. The 1.5 kΩ margin (0.6 V against 0.8 V) was worked out for the largest of them.
- **Which of Gowin's two statements applies during POR and initialization.** UG714 says the pins float. UG985 and
  UG987 say they are pulled up "during configuration". The answer is safe either way, so it was not pursued.
- **A glitch as GOE turns on.** Gowin does not say whether a combinational output can pulse in that instant. In this
  design every gate-related output is an AND with `go`, a flip-flop held at 0 by GSR at that moment, so none is
  expected. That rests on the netlist, not on a document. With any pulse on FPGA_EN, SYS_OK is still low there (no
  watchdog kick yet), so ENABLE cannot rise.
- **How long intervals 0, 2 and 3 take.** Two figures are still to find: the master-SPI clock that `gowin_pack`
  writes, and the bitstream's length.
- **The driver's registers.** No interval writes them. They are the reset values (`cs_drv_n` is held high, and
  `drv8353_cfg.v` is not connected). That is the audit's findings 9 and 10.
- **SYS_OK coming after FPGA_EN** (interval 8): see "What to take away".
- **Loading again in mid-run** (a JTAG load, or RECONFIG_N). In that state "all GPIO outputs are high-impedance"
  (UG714 glossary, "Edit Mode", p5). So the board's pull-downs take the commands, FPGA_EN and WDT_KICK low at once,
  and the bridges switch off, as in interval 2. That is not a power-up, and it is not simulated.
- **The module's own power sequence** (its 0.9, 1.2, 1.8 and 3.3 V regulators), and how its I/O supply's ramp
  relates to the board's 3.3 V. The 150 µA leakage figure is what covers the case where the board's rail comes up
  first.

## Sources

| Document | Version | Where it is |
|---|---|---|
| Gowin UG714, "Arora V 25K FPGA Products Programming and Configuration Guide" | UG714-1.0.6E, 08/27/2026, sha256 f398e179b98ef6af… | downloaded 2026-12-10 from Gowin's site (cdn.gowinsemi.com.cn/UG714E.pdf, a maker's document); `gowin_ug714e.pdf`, logged in `board/datasheet-log.md` |
| Gowin DS1103, GW5A data sheet | DS1103-1.1.1E | `gowin_ds1103e.pdf` |
| Gowin UG985, GW5A-25 pinout | UG985-1.9.5E | `gowin_ug985e.pdf` |
| Gowin UG987, GW5A schematic manual | UG987-1.3.3E | `gowin_ug987e.pdf` |
| Gowin UG306, Arora V clock guide | UG306-1.0.9E | `gowin_ug306e.pdf` |
| Gowin UG304, Arora V GPIO guide | UG304-1.3.8E | `gowin_ug304e.pdf` |
| TI DRV8353 | SLVSDY6A | `drv8353.pdf` |
| TI SN74LVC1G123 | SCES586E | `sn74lvc1g123.pdf` |

### Rev A converter startup and timing checks

[TI SBAS979C](https://www.ti.com/lit/ds/symlink/ads7038.pdf), pp. 6–7,
allows 5 ms for power-up with AVDD ≥ 2.35 V and 1 µF at DECAP.
The earlier 2.62 ms lock guard alone was too short. With 524,288
consecutive 50 MHz edges the minimum span is 10.48574 ms at nominal
clock frequency. Even if the last converter reaches its operating
voltage 5 ms after LOCK, setup still has over 5 ms of settling time.
Measure AVDD, DVDD and chip select during startup, brownout recovery
and module reset. There is no guarantee that the rails meet this
assumption. The lock counter only knows about the clock.

At 36 MHz the converter clock divides by four. Each half is 55.56 ns.
The maximum 16 ns clock-to-data delay leaves 39.56 ns for both pin
paths, board flight time, receiver setup and skew. For the first bit
use 15 ns enable time. Check at the pins that clock duty remains
45–55%, data setup and hold exceed 1.5 and 2 ns, select precedes
capture by at least 3.5 ns, and select rises at least 6 ns after the
final falling edge. The nominal 22-clock conversion gap gives 611.11 ns
against 600 ns maximum. Confirm the 10 ns quiet time and the long
select-low interval in the actual sampling sequence. The internal
clock report does not cover external timing. Keep the routed SDF and
scope both data paths on each channel before authorizing PWM.
