# Bring-up dry run: stage 4 (module fitted and loaded, JTAG header J14)

**What to take away:** stage 4 of `board/dual/BRINGUP.md` can be followed
on the board as drawn: every point it needs has a reachable pad, and
several are on parts outside the module's outline. But the stage has five real gaps:

1. No check catches a module plugged in half a turn round. Read from
   `circuit.py`'s pin tables, that fit shorts both the 5 V and the
   3.3 V rail to ground, and an ohmmeter finds it before power.
2. There is no current figure at which to stop, and the supply is
   allowed 1250 mA (30 W at 24 V).
3. The steps never say when to power the cable side or plug in the CAN
   adapter. Rows 4.5 to 4.8 need them.
4. The watchdog kick is probably 10 kHz, not the 20 kHz the table says.
5. Two bands are missing or too narrow: the watchdog time ignores the
   capacitor's 10 %, and the bus code is taken at exactly 3.3 V. Row 4.8
   gives no band at all.

Method: read-only. `BRINGUP.md` stage 4 was checked against
`board/dual/circuit.py`, the footprints and pads in
`board/dual/kicad/dual.kicad_pcb`, the FPGA source in `fpga/dual/rtl/`,
`host/motorctl/` and the datasheets in `docs/datasheets/`. Nothing was
built, simulated or run. Some points rest on reading the source, not on
a datasheet or a simulation. Those are marked **derived**.

**What this dry run does not cover:**

- The layout is in progress: the PCB file holds 96 track segments. Pads
  and positions below are the footprints as placed today, and may move.
- The module's own regulators (TMI7003C, SY8089) were not read. No band
  is given for the module's 3.3 V output.
- Nothing here was measured.

## Words used

- **Pad:** the copper a part is soldered to. "R140 pad 2" means the
  second pad of resistor R140. On a 0603 part (1.6 × 0.8 mm) a pad can
  be touched with a fine probe tip.
- **Socket names:** in `circuit.py` the two module sockets are "J1" and
  "J2". On the PCB they are **J12** (`circuit.py`'s J1) and **J13**
  (`circuit.py`'s J2). The silkscreen prints both names, "J2 (J13)",
  inside the module outline. Every socket pin is under the module once
  it is fitted, so none of them is a probe point.
- **SRAM load / flash load:** an FPGA design loaded over JTAG either
  goes into the FPGA's working memory (SRAM), which is lost at power-off,
  or into the module's flash, which the FPGA reads at every power-up.

## Where each stage 4 point can be touched

All parts below are on the top side, outside the module's outline. The outline is
x 94.1 to 111.9 mm, y 81.6 to 104.4 mm: 22.86 × 17.78 mm (`circuit.py`,
DIM) centred between J12 and J13.

| Signal | Net | Best probe point | Other points | Note |
|---|---|---|---|---|
| board ground for the scope clip | GND | **J14 pin 2** (a through-hole pin) | | the handiest ground near the module |
| module's own 3.3 V | MOD_3V3 | J14 pin 1 | R139, R140, R142 pad 1 | |
| JTAG | JTAG_TCK, TDO, TDI, TMS | J14 pins 3, 4, 5, 6 | R141 pad 1 (TCK), R142 pad 2 (TMS) | matches `circuit.py` and row 4.0b |
| READY | MOD_READY | R139 pad 2 | | **not in stage 4's read table** |
| DONE | MOD_DONE | R140 pad 2 | | **not in stage 4's read table** |
| a pulled-down line | M1_INL_A | R8 pad 1 | U13 pin 5 | row 4.3 names "an INL line" but no part |
| watchdog kick | WDT_KICK | R100 pad 1 | U43 pin 2 | |
| watchdog output | WDT_OK | **U44 pin 1** (SOT-23-5, 0.95 mm pitch) | U43 pin 5 (0.65 mm pitch) | **no resistor or pad on this net**: an IC pin only. A slip onto U44 pin 2 (RUN) joins two outputs. Use a fine hook |
| may-run | SYS_OK | R158 pad 1 | U44 pin 4 | |
| what the FPGA reads | SYS_OK_R | R158 pad 2 | | |
| RUN | RUN | U44 pin 2 | R159 pad 2 | R159 is placed far from U44 today |
| driver ENABLE | M1_EN, M2_EN | R6 pad 1, R55 pad 1 | | |
| FPGA's request | M1_FPGA_EN, M2_FPGA_EN | R49 pad 1, R98 pad 1 | | |
| 5 V rail | +5V | R135 pad 1 | C146, C152 | |
| 3.3 V rail | +3V3 | R137 pad 1 | | |

Positions in the PCB file, in mm: J14 (96.65, 118); U43 (95.3, 71.8);
U44 (94.7, 77.1); R140 (94.1, 110.2); R139 (111.3, 107.8); R100
(111.9, 69.3); R158 (108.5, 71.1); R8 (74.5, 80.5).

## Step by step

### Step 1: fit the module

As written: supply off, discharge, measure the bus, fit the module
"marked corner to marked corner".

| Question | Finding |
|---|---|
| Reachable? | Yes. The board prints an outline, a dot and "J2 PIN 1" (`layout.py` `module_marks`). |
| Right? | **Gap.** Nothing says which corner of the *module* is its marked one. Sipeed's drawing (DIM) and the module schematic (SOM p5) are in `docs/datasheets/sipeed_tang_primer_25k/`; the module's own silkscreen was not checked. |
| Stop condition | **Missing.** There is no check after fitting. |

**Derived: what a half-turn does.** `circuit.py` says the plug has no key
and the hole pattern is symmetric. It also says the sockets are parallel,
the same way round, 13.97 mm apart, with the module centred between them.
Turning the module half a turn therefore swaps the sockets and puts
module pin *p* on board pin 61 − *p*. From `MODULE_OTHER`:

- the board's +5V on J13 pin 60 meets the module's J1 pin 1, which is GND;
- the board's +3V3 on J13 pin 2 meets the module's J1 pin 59, which is GND;
- the board's +3V3 on J12 pin 26 meets the module's J2 pin 35, which is GND.

So both rails are shorted to ground through the module's ground. The
board's 5 V regulator would push its current limit, 4.2 A at least
(BK5 p6, as quoted in `circuit.py`), through 0.3 A contacts (Hirose p5).

**Corrected step 1:**

> 1. Supply off. Discharge and measure the bus (under 1 V). Earth
>    yourself before handling the module. Find its J2 plug and pin 1 from
>    Sipeed's drawing. Fit it so that its J2 sits on J13, over the dot
>    marked "J2 PIN 1", on four 1.5 mm spacers.
> 1a. **Before any power,** repeat rows 1.3 and 1.4 with the module
>    fitted, using R135 pad 1 (5 V) and R137 pad 1 (3.3 V) against J14
>    pin 2.
>    - Expect each reading at or below its stage 1 figure. The module adds
>      its own regulators in parallel, so a lower reading is normal.
>    - **Near 0 Ω on either rail:** stop. The module is most likely half
>      a turn round. Take it off and do not power the board.
>    - The test is decisive because both rails short in that fit (derived
>      above). It was not tried on a real module.

### Step 2: power up with the cable side unpowered

| Question | Finding |
|---|---|
| Is the claim right? | **Yes.** With the cable side unpowered, the isolator's outputs fall back high (ISO p29, table 7-2, as quoted in `circuit.py`). So RUN = NOR(STOP_ISO, FAR_LOST) is low, SYS_OK = WDT_OK AND RUN is low (U44, SN74LVC1G08 p3: pin 1 A, pin 2 B, pin 4 Y), and each ENABLE = FPGA_EN AND TRIP_OK AND SYS_OK is low. In sleep "all gate drivers are disabled", and GLx and GHx are held by internal resistors (DRV8353 p53, 8.4.1.1). So gate commands from a design that is not ours do nothing. |
| Gap: SRAM or flash | The step says "until this project's own design is loaded". If it is loaded only into SRAM, the next power-up runs whatever the module's flash holds again. The step must say "**in the module's flash**". |
| Gap: lines the board drives | A design that is not ours may drive pins that the board's own chips drive, with **no series resistor**: ENC_A/B/Z (AM26LV32E outputs), TRIP (SN74LVC1G74 Q), MISO, MISO2. Two outputs then fight. SYS_OK_R and CAN_RX_R each have 1 kΩ in series and are safe. What a new module's flash holds is not known, so keep this time short. |
| Current limit | 1250 mA is given and matches the settings table: three times the 6 V start-up load with the module's allowances. |
| Stop condition | **Missing.** 1250 mA at 24 V is 30 W into a fault, against about 100 mA expected (row 4.1). The limit protects nothing once the rails are up. |
| Wrong reading | Not stated. |

**Corrected step 2:**

> 2. Cable side unpowered, no CAN cable. Connect the programmer's leads
>    to J14 now, with the board off. Its ground goes to pin 2. **Only its
>    voltage-sense (VREF) input** goes to pin 1: no programmer may feed
>    power into MOD_3V3. Set the limit to 1250 mA and switch the output on.
>    - Within a second the current must leave the limit.
>    - Once the rails are up: **over 200 mA, switch off.** That is twice
>      row 4.1's sum, the same rule as row 2.1.
>    - If the supply can lower its limit while on, turn it down to 250 mA
>      now. This is the procedure's own choice.
>    - Then read rows 4.A to 4.D below before loading anything.

**New rows** (before loading):

| # | Measure | Expect | Wrong reading means / do |
|---|---|---|---|
| 4.A | 5 V rail (R135 pad 1) and 3.3 V rail (R137 pad 1) | as rows 2.3 and 2.4: 4.85 to 5.17 V; 3.199 to 3.440 V | Out of band, or near 0 V: switch off. A half-turned module, a short in the module, or the module loads a rail too far. Go back to step 1a. |
| 4.B | MOD_3V3 at J14 pin 1 | about 3.3 V. **No band:** the module's regulator datasheet (TMI7003C) was not read (`circuit.py`, "THE MODULE'S CURRENT") | 0 V: the module has no 5 V. It is not seated, or is the wrong way round: switch off. |
| 4.C | READY (R139 pad 2), DONE (R140 pad 2) | READY high. DONE high if the flash held a working design; DONE low with a blank or failed flash. DONE is driven low during configuration and high once configured (Gowin UG987-1.3.3E p6) | READY low: the FPGA cannot load at all (`circuit.py`). Check MOD_3V3 and R139. DONE low is not a fault before our design is in. |
| 4.D | supply current | write it down. Over 200 mA: switch off | Higher than row 4.1 with a design that is not ours may be two outputs fighting (step 2): load ours next, without delay. |

### Step 3: build and load

| Question | Finding |
|---|---|
| The file (row 4.0) | `fpga/dual/build/tang25k.fs` exists and is 6,269,796 bytes, as the row says. A rebuild after any change to the source changes it. Writing down a checksum (`sha256sum`) is a firmer record than the size. |
| The header (row 4.0b) | **Right.** The PCB's J14 pads 1 to 6 carry MOD_3V3, GND, JTAG_TCK, JTAG_TDO, JTAG_TDI, JTAG_TMS, matching `circuit.py`. R141 (4.7 kΩ) pulls TCK down; R142 (4.7 kΩ) pulls TMS up to MOD_3V3. The order is the project's own, so any bought programmer needs its leads mapped by hand. |
| Loader | Still blocked: no tool and no programmer chosen. Found during this check: `openfpgaloader` 1.2.0 is in Arch's `extra` archive (Apache-2.0). Under CLAUDE.md it may be installed without asking. The blocked-table row says "ask the owner", which is stricter. Whether it supports the GW5A-25, and with which cable, **was not checked**: read its documentation before choosing. |
| Gap: ground | Not in stage 4 at all. `circuit.py` (programming header; OPEN, decisions 42 j) says a programmer on the computer's USB joins the computer's ground to the board's GND. On a desktop that is usually mains earth (not checked here). If the CAN adapter for row 4.7 is on the same computer and is not isolated, the cable side's ground joins the board's through the computer. The isolator is then bridged, and row 1.11 no longer holds. |
| Wrong reading | Not stated. |

**Corrected step 3:**

> 3. Load `fpga/dual/build/tang25k.fs` **into the module's flash**.
>    Switch off, wait for the rails to fall, and switch on again. Expect
>    DONE (R140 pad 2) high and WDT_KICK (R100 pad 1) moving (row 4.4).
>    - DONE low after loading: the design did not configure. Switch off
>      and check the file and the programmer's settings.
>    - DONE high but WDT_KICK still: the clock generator has not locked,
>      or the design is held in reset (`tang25k_top.v` gates the kick
>      with `go`). The bridges stay off either way.

### The read table (rows 4.0 to 4.8)

#### Row 4.1: supply current, loaded, nothing running

| Question | Finding |
|---|---|
| Expected | About 100 mA or less. **Right** as a sum: stage 2's 23 mA plus row 4.2's 77 mA. |
| Stop condition | **Missing.** Add: over 200 mA, switch off. |
| Wrong reading | Write the reading down: the module's figure is an allowance, not a datasheet worst case (`circuit.py`). |

#### Row 4.2: the rise from stage 2

Checked by hand from `circuit.py`'s allowances:

| Part of the rise | At 24 V |
|---|---|
| 200 mA at 5 V for the module, through two regulators at 85 % | 57.7 mA |
| 50 mA at 3.3 V for the module's banks, through three regulators | 11.2 mA |
| the 17 pull-downs all held high | 8.4 mA |
| **Sum** | **77.2 mA** |

The sum agrees with the row. Two corrections:

- In state OFF the 17 lines are driven low, so the 8.4 mA is not drawn.
  The expected rise is about 69 mA or less.
- The rule of thumb "module's current at 5 V ≈ rise × 24 × 0.72 / 5"
  takes all of the rise as 5 V current. Part of the rise is the 3.3 V
  bank current, and at these light loads the regulators may do worse
  than the allowed 85 %. So the rule gives an upper estimate, not the
  module's own figure.

#### Row 4.3: a pulled-down line during loading

| Question | Finding |
|---|---|
| Expected | 0.22 V is the **most** at the "Medium" pull-up the 25K uses while loading: 150 µA × 1.5 kΩ (Gowin UG987-1.3.3E p8, 3.3.1; DS1103-1.1.1E p53, table 3-16). It is not a typical figure. The worst at "Strong", 400 µA, is 0.60 V. If the module holds PUDC_B high, the pins float instead and read about 0 V (UG987 p8). So the band is **0 to 0.22 V expected, never above 0.60 V, and a fault above 0.8 V**: the LVC gates' "low", as `circuit.py` quotes it. |
| Reachable | Yes: R8 pad 1 for M1_INL_A. Ground the probe at J14 pin 2. |
| Gap: trigger | "Trigger on the 5 V rail" leaves the second channel unable to show when loading ends. Better: channel 1 on R8 pad 1, channel 2 on DONE (R140 pad 2). Use **normal** trigger on channel 1 rising through 0.8 V. A power-up that never triggers is a pass. For a JTAG reload there is no 5 V edge at all, so this trigger is the only one that works. |
| Gap: timing | Before our design is in flash, the design that loads may drive INL high after DONE rises. With the driver asleep that is harmless, and it is not a board fault: judge only the time before DONE rises. |
| Wrong reading | Over 0.8 V while DONE is low: a pull-down is missing or open (R8, or its line's resistor). Switch off and check row 1.9 for that line. |

#### Row 4.4: WDT_KICK once the design runs

| Question | Finding |
|---|---|
| Expected | **Probably wrong (derived).** In `dual_top.v`, `wdt_kick` toggles on `done[turn]` and then flips `turn`. Both channels are built with the same HALF = 900 and the same reset, and `ads7038_link.v` and `foc_core2.v` run fixed-length sequences. So both channels' `done` pulses (one clock each) should fall on the **same** clock. The `turn` logic then takes one of them per PWM period. The kick changes once every 50 µs: a **10 kHz** square wave, rising every 100 µs. If the two channels were ever a few clocks apart, it would instead be a 20 kHz train of narrow pulses, and the meter would read near 0 V. The test bench checks only that the kick never stands still for more than 50 µs (`fpga/dual/tests/test_tang25k_top.py`). That holds in both readings. |
| Reachable | Yes: R100 pad 1. |
| Corrected expected | 0 to 3.3 V, changing at least every 50 µs. Most likely a 10 kHz square wave, which a meter reads as about 1.65 V. Use the scope, not the meter, as the pass test. |
| Wrong reading | Still at 0 V with DONE high: the design is held (clock generator not locked) or a channel's sum has stopped. The bridges cannot be enabled (SYS_OK stays low). Read the status word (row 4.7). Still at 3.3 V: the same. |
| Follow-up | Fix the "20 kHz" in the stage4pins table and in row 4.4, or simulate `tang25k_top` and print the kick's period to settle it. The machine-load rule for today was respected: nothing was run. |

#### Row 4.5: WDT_OK, and how long it takes to fall

| Question | Finding |
|---|---|
| Reachable | Only at an IC pin: U44 pin 1 (best) or U43 pin 5. U43's pins (SCES586E p3) and the PCB nets agree: pin 2 B = WDT_KICK, 3 CLR = +3V3, 5 Q = WDT_OK, 6 Cext = WDT_C, 7 Rext/Cext = WDT_RC. Proposal: a test pad on WDT_OK. |
| Expected | "1.0 to 1.1 ms" is the chip's own figure with exactly 10 kΩ and 0.1 µF (SN74LVC1G123, SCES586E p7, table 5.8, 3.3 V). **Too narrow for the parts fitted:** the BOM gives C119 as X7R ±10 % and R99 as ±1 %. That widens the band to **about 0.89 to 1.22 ms** at room temperature (1.0 × 0.99 × 0.9 to 1.1 × 1.01 × 1.1). The X7R's change with temperature and voltage is not in that figure. Lesson 14's 0.94 ms would fail the row as written, and passes this band. |
| How to measure | B triggers on a **rising** edge only (table 7-1, p13). Measure from the **last rising edge** of WDT_KICK (R100 pad 1, scope channel 1) to WDT_OK falling (U44 pin 1, channel 2). Trigger on channel 2 falling. |
| Gap: how to stop the kicks | The text says "load the design again". This needs the programmer, and the cable side powered with the stop wire high, so that SYS_OK is high to begin with (row 4.6 first). It can be done with supply 2 as the cable and **no CAN adapter**, which keeps the computer's ground off the cable side. |
| Error in the text | "SYS_OK must fall, and both ENABLE pins with it" cannot be seen here. In stage 4 no run command is given, so both ENABLE pins are already low. Corrected: "SYS_OK must fall; both ENABLE pins stay low. That ENABLE follows SYS_OK down is shown in stage 5." |
| Wrong reading | WDT_OK high with no kicks for more than 1.3 ms: the watchdog is not timing. Check R99, C119 and U43. **Do not go on to stage 5.** Under 0.85 ms: check C119's value. |

#### Row 4.6: SYS_OK with the stop wire high, then low

| Question | Finding |
|---|---|
| Reachable | Yes: R158 pad 1 (SYS_OK). R158 pad 2 is what the FPGA reads. |
| Expected | High, then low. **Right:** SYS_OK = WDT_OK AND RUN. |
| Gap | The step never says to power the cable side. Step 2 says to leave it off "until this project's own design is loaded" and nothing turns it on again. Add: "Now set supply 2 to 5 V, limit 40 mA, on pins 1 (+) and 2 (−) of a CAN connector, still floating. Stop wire (pin 5) to the cable's 5 V." |
| Add | ENABLE (R6 pad 1, R55 pad 1) stays low in both cases: no run has been asked. |
| Wrong reading | SYS_OK low with the wire high: either WDT_OK is low (row 4.5) or RUN is low (check stage 3's rows). SYS_OK high with the wire low: **stop.** The stop line is broken; do not go on. Either ENABLE high: **switch off at once**: something asked for a run. |

#### Row 4.7: `motorctl status` on both channels

| Question | Finding |
|---|---|
| Expected | Converters ready (bit 8, `adc_ready`), multiplier bad no (bit 10, `!mul_ok`), gate driver ok (bit 5, nFAULT high), tripped no after a `clear` (bit 7), state OFF. These match `registers.py` and `channel_core.v`'s `status`. |
| "gate driver ok: yes" | **Not backed by the datasheet.** nFAULT is open-drain with a 10 kΩ pull-up to +3V3 (`circuit.py`; DRV8353 pin table, p7). In sleep the SPI bus and regulators are off (DRV8353 p53), but the datasheet does not say what nFAULT does in sleep. "No" while asleep would not by itself mean a fault. |
| Gap: equipment | `python-can` is not installed on this machine; it is in Arch's `extra` archive (4.6.1). The adapter must do CAN FD at 1 Mbit/s with 2 Mbit/s data (`transport.py`). The `ip link` set-up is not written (`host/README.md`, "What is not tested"). The board's end-of-bus resistor R104 is on a jumper (row 1.13): one board and one adapter need it on, and the adapter's own resistor on as well. |
| Gap: ground | See step 3: unplug the programmer's USB before plugging in the adapter, or use an isolated adapter. |
| Stale blocker | The blocked table says the host README "is not written". `host/README.md` exists (235 lines, committed in f89fa19). The adapter itself is still untested. |
| Command | As written. `--interface socketcan --bus can0` are the defaults. |
| Wrong reading | No answer: check the bit rate, the termination, the stop wire, and that DONE is high. Converters not ready: the converter link or AVDD (row 2.x). Multiplier bad: the DSP self-check failed; the channel refuses to run, so stop and report. Tripped after `clear`: the trip comparators see a fault; check row 2.9 to 2.11 levels. |

#### Row 4.8: bus voltage as the FPGA reads it (register 28)

| Question | Finding |
|---|---|
| Expected | "Code 1147 at 24 V" takes the 3.3 V rail as exactly 3.300 V. `VBUS_PER_CODE` = 3.3/4096 × 85.7/3.3 = 20.92 mV, and 24 / 0.02092 = 1147. **But the converter's reference is its AVDD**, the 3.3 V rail through 2.2 Ω (ADS7038 p3 and p14; `circuit.py`). At the rail's design value of 3.318 V the code is **1141**. Over the rail's band (3.199 to 3.440 V) it runs from 1100 to 1183. With 1 % divider resistors, from 1079 to 1206. |
| Corrected expected | Code = bus (meter) × 157.7 / 3.3 V rail (meter), within 2 %. The 2 % is the 1 % divider (1.9 %), plus ADS7038 gain error ±0.075 % FSR and offset ±2 LSB (p5). At 24.0 V and 3.318 V that is 1141, between 1116 and 1166. Note: the host's volts reading is off by the rail's own error. |
| Command | Not given. Add: `python3 -m motorctl --channel 1 read vbus_code` (`registers.py` names register 28 `vbus_code`); the same for channel 2. |
| Wrong reading | Outside the band on one channel: check that channel's R33, R34 and R35 (or R82, R83 and R84), and row 2.8's divider voltage. Near 0: the converter link is not reading. |

### Order of the stage, corrected

1. Fit the module; check it by ohms before any power (1a).
2. Programmer leads on J14 (sense only on pin 1); cable side off; power
   up at 1250 mA. Stop over 200 mA. Rows 4.A to 4.D.
3. Row 4.3 (scope, normal trigger) at this power-up.
4. Load our design **into flash**; switch off and on; DONE high; rows
   4.1, 4.2, 4.4.
5. Supply 2 on as the cable (floating, no adapter); rows 4.6, then 4.5
   by reloading over JTAG.
6. Switch off. Unplug the programmer's USB. Connect the CAN adapter
   (termination on) and power up. Rows 4.7 and 4.8.

## List of gaps and errors

| # | Where | Kind | Correction |
|---|---|---|---|
| 1 | step 1 | gap, safety | Add the ohms check of 5 V and 3.3 V against ground with the module fitted. Near 0 Ω means the module is half a turn round (derived from `circuit.py`'s pin tables: both rails short). Say how to find the module's J2 and pin 1. |
| 2 | step 2 | gap, safety | Add a stop: over 200 mA once the rails are up. 1250 mA is 30 W at 24 V and only suits the start. |
| 3 | step 2 | gap | Before loading, check the rails, MOD_3V3, READY and DONE (rows 4.A to 4.D). |
| 4 | step 2/3 | error | "Until our design is loaded" must say "loaded into flash". An SRAM load is lost at power-off. |
| 5 | step 2 | gap | A design that is not ours can fight ENC_A/B/Z, TRIP, MISO and MISO2, which have no series resistor. Keep that time short. |
| 6 | step 3 | gap | Programmer: sense only on J14 pin 1, never a supply. Fit the leads with the board off. |
| 7 | step 3 / 4.7 | gap | The programmer joins the computer's ground to the board's (`circuit.py` OPEN). A non-isolated CAN adapter on the same computer then bridges the isolator. Unplug one before using the other. |
| 8 | 4.3 | error, small | 0.22 V is the most at "Medium", not a typical. If PUDC_B is high the reading is about 0 V. |
| 9 | 4.3 | gap | Name the probe point (R8 pad 1) and use DONE on channel 2. Use a normal trigger at 0.8 V; the 5 V trigger does not work for a JTAG reload. |
| 10 | 4.4 and the stage4pins table | probable error (derived) | WDT_KICK most likely changes every 50 µs: a 10 kHz square wave, not 20 kHz. The pass test is "changes at least every 50 µs" on the scope. |
| 11 | 4.5 | band too narrow | 0.89 to 1.22 ms with C119 ±10 % and R99 ±1 %. The datasheet's 1.0 to 1.1 ms is for exact parts. Measure from the last rising edge. |
| 12 | 4.5 | reachability | WDT_OK has no pad: probe U44 pin 1. Proposal: a test pad. |
| 13 | 4.5 text | error | Both ENABLE pins are already low in stage 4. "SYS_OK falls; ENABLE stays low." Following SYS_OK down belongs to stage 5. |
| 14 | 4.5, 4.6 | gap | Say when to power the cable side and set the stop wire high. Supply 2 alone, no adapter, is enough for these rows. |
| 15 | 4.7 | unsourced | "Gate driver ok" while asleep: the DRV8353 datasheet does not say what nFAULT does in sleep. |
| 16 | 4.7 | gap | python-can (Arch `extra`), FD at 1 and 2 Mbit/s, `ip link` set-up, end-of-bus jumper R104 and the adapter's own resistor. |
| 17 | blocked table | stale | `host/README.md` now exists. The adapter is still untested. |
| 18 | 4.8 | error | Code 1147 takes the rail as exactly 3.300 V. Expect bus × 157.7 / rail, within 2 %: 1141 at 24.0 V and 3.318 V. Give the `read vbus_code` command. |
| 19 | 4.1, 4.2 | small | In state OFF the 17 lines are low, so the rise is about 69 mA or less. The ×0.72 rule gives an upper estimate. |
| 20 | every row | gap | Most rows give no "wrong reading means / do". These are supplied above. |
| 21 | 4.0 | small | Record a checksum of the file, not only its size. |
| 22 | blocked table | note | `openfpgaloader` is in Arch's `extra` archive. Its GW5A-25 support is not checked. CLAUDE.md allows archive installs without asking; the table asks the owner. |

## Sources read

- `board/dual/BRINGUP.md`, stages 1 to 5, the settings and the hazards
- `board/dual/circuit.py`: the system block, block 7, LOADS, the module's supplies, MODULE_IO and MODULE_OTHER, the programming header, R158 and R159
- `board/dual/kicad/dual.kicad_pcb`: footprints, pads and nets
- `board/dual/check.py` part 10; `board/dual/layout.py` `module_marks`
- `board/dual/out/bom.csv`: C119 and R99
- `fpga/dual/rtl/dual_top.v`, `channel_core.v`, `foc_core2.v`, `ads7038_link.v`; `fpga/trial/rtl/pwm3.v`
- `fpga/dual/tests/test_tang25k_top.py`; `fpga/dual/README.md`
- `host/motorctl/registers.py`, `cli.py`, `transport.py`; `host/README.md`
- Datasheets:
  - SN74LVC1G123 (SCES586E) p3, p7, p13
  - SN74LVC1G08 (SCES217AA) p3
  - DRV8353 p7, p53
  - ADS7038 p3, p5, p14
  - Gowin DS1103-1.1.1E p53 (table 3-16)
  - Gowin UG987-1.3.3E p6, p8
