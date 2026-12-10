# Dry run: BRINGUP.md stage 3

**What to take away:** stage 3's logic table is right. Every state in it matches
the circuit and the datasheets. But the stage is not yet a procedure a newcomer can
follow safely. It never says how to set up and connect supply 2. It never names a
pad to touch, although the document says every probe point is a pad. It has no stop
condition except "RUN high in the wrong row". It gives no way to set the stop wire to
an in-between voltage, which rows 3.6 and 3.7 need. Six of its probe points are only
fine-pitch chip pins. Twenty-two gaps and errors are listed below, each with a corrected step. A
full corrected stage follows them.

Read-only dry run, 2026-12-10. Nothing was run except small sums. Sources: `board/dual/BRINGUP.md`
(lines 216 to 260), `board/dual/bringup_check.py` (lines 658 to 676, which writes the stage 3
tables), `board/dual/circuit.py` (block 7, the watchdog, the audit fixes), and the pads and nets
in `board/dual/kicad/dual.kicad_pcb` as saved at 15:04 today. The layout is not finished
(`LAYOUT.md`). The pads exist, but whether copper joins them yet is for DRC and the parity check
to say.

## 0. A mismatch in the task itself

The task calls stage 3 "supplies and power-on order". In `BRINGUP.md`, stage 3 is **"the stop line
and the watchdog, with a meter"**. The supplies are proved in stage 2 (rows 2.1 to 2.4), and the
order the rails start in is row 2.7. This dry run checks stage 3 as written. It treats "supplies and
power-on order" as the part of stage 3 that adds a second supply (the cable side) and the order in
which the two supplies are connected.

One thing seen in passing, outside stage 3: row 2.7 asks for four scope traces (bus, 12 V, 5 V,
3.3 V). The equipment table lists a **two-channel** oscilloscope. Either list a four-channel scope,
or split row 2.7 into two captures: bus with 12 V, then 12 V with 5 V and 5 V with 3.3 V, each
triggered on the same edge.

## 1. Words used here

- **Far side / cable side:** the part of the board on the CAN cable's side of the isolator (U45). Its
  supply is `+5V_F` and its ground is `GND_F`, and both come in on the cable.
- **Battery side:** everything else. Its ground is `GND`.
- **Pad:** a copper area on the board that a part's pin is soldered to. A probe touches the pad or the
  solder on it.
- **Fine pitch:** pins closer together than about 1 mm. A meter probe can slip and join two pins.
  On a powered board that is a short.
- **Default level:** the level the isolator's outputs go to when the side that feeds them has no power.
  For the ISO7763 without an F in its name, this is HIGH (ISO7763 SLLSER1H p29, table 7-2).

## 2. Where to touch: every stage 3 net, by pad

All the pads are on the top side. "Easy" means an 0603 or larger resistor or capacitor pad. "Hard"
means a chip pin only. Use a needle probe there, or work the value out from an easy pad. The reference
designators come from the PCB file and agree with those `BRINGUP.md` already uses (R6, R55, R102, R145).

| Net | What it is | Best pad | Other pads | Reach |
|---|---|---|---|---|
| `GND` (meter black lead, battery side) | board ground | R6 pad 2 (or R100 pad 2) | many | easy |
| `GND_F` (meter black lead, cable side) | cable ground | R102 pad 2 | R145 pad 2, C126 pad 2 | easy |
| `+5V_F` | the cable's 5 V on the board | R145 pad 1 | C126 pad 1, U45 pin 1 | easy |
| stop wire, `RUN_F_IN` | connector pin 5 | R102 pad 1 | R103 pad 1; J7/J8 pin 5 (1.25 mm GH) | easy |
| `RUN_F` | after the 10 kΩ, into the far-side inverter | R103 pad 2 | U54 pin 2, D2 pin 1 | easy |
| `STOP_F` | far-side inverter's output, into the isolator | U45 pin 3 (SOIC, 1.27 mm) | U54 pin 4 (SOT-23) | hard |
| `STOP_ISO` | isolator output B | U45 pin 14 (SOIC, 1.27 mm) | U55 pin 1 | hard (no passive on it) |
| `FAR_LOST` | isolator output C | U45 pin 13 (SOIC, 1.27 mm) | U55 pin 2 | hard (no passive on it) |
| `RUN_NOR` | NOR gate output, before the 10 kΩ | R159 pad 1 | U55 pin 4 | easy |
| `RUN` | after the 10 kΩ; also the 3.3 V regulator's PG | R159 pad 2 | U44 pin 2, U53 pin 5 | easy |
| `WDT_OK` | the watchdog's output | none easy | U43 pin 5 (0.65 mm), U44 pin 1 (0.95 mm) | hard |
| `SYS_OK` | RUN AND WDT_OK | R158 pad 1 | U44 pin 4, U21 pin 6, U42 pin 6 | easy |
| `M1_EN`, `M2_EN` | each gate driver's ENABLE | R6 pad 1, R55 pad 1 | U21 pin 3, U42 pin 3 | easy |
| 17 pulled-down lines | INH/INL ×12, FPGA_EN ×2, TRIP_RESET ×2, WDT_KICK | pad 1 of R7 to R12, R56 to R61, R49, R98, R48, R97, R100 | the socket | easy |
| 4 chip selects | CS_ADC, CS_DRV of each channel | pad 2 of R13, R14, R62, R63 | | easy |
| `M1_TRIP` / `M1_TRIP_OK` | channel 1 latch Q / Q̄ | U20 pin 5 / U20 pin 3 (0.65 mm) | TRIP_OK also on U13 to U15, U21 | hard |
| `M2_TRIP` / `M2_TRIP_OK` | channel 2 latch | U41 pin 5 / U41 pin 3 (0.65 mm) | U34 to U36, U42 | hard |
| encoder outputs A, B, Z | receiver outputs to the module | U48 pins 3, 5, 11 (motor 1); U50 pins 3, 5, 11 (motor 2), TSSOP 0.65 mm | socket pins, 0.4 mm | hard |
| encoder pin 1 (`M1_+5V_ENC`, `M2_+5V_ENC`) | encoder supply | R143 pad 2; R144 pad 2 (1206) | J10/J11 pin 1 | easy |
| encoder pin 9 (`M1_TEMP_MOTOR_IN`, `M2_…`) | motor thermistor input | R37 pad 2; R86 pad 2 | J10/J11 pin 9 | easy |

**What it means:** `RUN`, `SYS_OK`, the stop wire, `RUN_F`, `+5V_F` and `ENABLE` can all be read
from resistor pads. `STOP_ISO` and `FAR_LOST` can be read only on the isolator's SOIC pins
(1.27 mm, which a careful hand can manage). `WDT_OK`, `TRIP`, `TRIP_OK` and the encoder outputs
are reachable only on 0.65 mm pins. The blocked-work table already proposes test points. These six
nets are the ones that most need them.

## 3. Row by row

For each row: can the point be reached, is the expected value right, what limit and stop applies,
and what a wrong reading means.

### Setup paragraph (supply 2 "becomes the cable")

- **Reach:** the CAN connectors J7 and J8 are JST GH BM05B-GHS-TBT, vertical, with a 1.25 mm pitch. A
  bench lead cannot be pushed into them. The mating housing is GHR-05V-S with SSHL-002T-P0.2 crimp
  contacts (jst_gh.pdf p2, p3). **It is not in the equipment table.** The "CAN FD adapter with the
  cable's 5 V and stop wire brought out" would do the job, but stage 3 does not say to use it, and it
  must then be unpowered on its CAN side.
- **Expected:** not stated. It should be `+5V_F` at R145 pad 1 ≈ 5.0 V against R102 pad 2.
- **Limit:** the stage text gives none. The settings table gives **5 V, 40 mA**. Supply 1's limit for
  this stage is not stated either. It must stay at stage 2's 300 mA.
- **Stop condition:** none given.
- **Order:** "Supply 1 stays on", so the battery side is powered first and the cable side second. The
  design allows either order: rows 3.1 and "battery side unpowered" in `circuit.py` block 7. The order
  itself is not a risk. A **reversed cable supply** is: `circuit.py` OPEN says "the CAN cable's 5 V
  and ground swapped … Not survived by design". The isolator's supply may not go below −0.5 V
  (ISO7763 p6). The stage does not tell the user to check polarity on supply 2, although safety rule 2
  says it for supply 1.
- **A hidden join:** "keep supply 2 floating" is said, but not how to check it. A dual-output bench
  supply may join its two outputs' negatives, or join one to earth with a front-panel link. If it does,
  the board's ground and the cable ground are joined and the isolation is bypassed.

### Row 3.1: cable side unpowered → STOP_ISO high, FAR_LOST high, RUN low, SYS_OK low

- **Right.** With the far side unpowered, both outputs go to their default, HIGH (ISO7763 p29, table
  7-2, "PD / PU → Default"). The NOR gate gives low. SYS_OK = WDT_OK AND RUN = low.
- **"Stop wire: any"** cannot be tested with supply 2 disconnected: the wire is just open. There is one
  case worth testing, and the circuit was designed for it: **the 5 V wire broken with the stop wire
  high** (`circuit.py` block 7). Feed supply 2's + to pin 5 only, − to pin 2, and leave pin 1 open. The
  stop wire then feeds the far side through R103 and D2, and R145 holds `+5V_F` down. Sum at 5.0 V:
  at most 5.0 × 2.727 / (9.9 + 2.727) = **1.08 V** (1 % resistors the wrong way). The diode's drop
  and the chips' current only lower it. That is under the isolator's 1.7 V lower limit for its falling
  lock-out (ISO7763 p7), so the outputs stay at default: **RUN low**. Supply 2 draws about 0.9 mA. The
  stage does not have this row. It is the only bench test of that design fix.
- **Wrong reading:**
  - STOP_ISO and FAR_LOST both low → an ISO7763**F** has been fitted, whose outputs default low
    (ISO p29). Read the marking.
  - FAR_LOST low only → the far side is getting power from somewhere. Read `+5V_F` at R145 pad 1.
  - RUN high with both inputs high → wrong NOR part, U55 turned round, or RUN shorted to 3.3 V.
  - **Any RUN high in this row: switch both supplies off and stop.** That is the stop line failing in
    its safe state.

### Rows 3.2 and 3.3: 5 V present, wire open / to cable ground → STOP_ISO high, FAR_LOST low, RUN low

- **Right.** With the wire open, R102 (10 kΩ) pulls `RUN_F_IN` low. `RUN_F` rises at most 0.70 V
  (the inverter's 5 µA and the diode's 30 µA through 20 kΩ, from `circuit.py`). That is under the
  inverter's lowest falling threshold, 1.41 V (SN74LVC1G14 p7). So `STOP_F` is high, `STOP_ISO` is
  high, and `INC` is tied to `GND_F` so `FAR_LOST` is low. NOR(high, low) = low.
- **Reach:** the wire state is set on the hand-made lead, not on the board.
- **Missing:** the in-between nets for diagnosis. `RUN_F` at R103 pad 2 should be about 0 V (at most
  0.70 V). `STOP_F` at U45 pin 3 should be near 5 V: VCC − 0.1 V at 100 µA (SN74LVC1G14 p7).
- **Wrong reading:**
  - FAR_LOST high with 5 V present → the far side is under 2.25 V. Read `+5V_F`. Supply 2 may be in
    its current limit, or a lead may be open.
  - STOP_ISO low → read `RUN_F`. If it is high, R102 is open or the lead's pin 5 is touching 5 V. If
    `RUN_F` is low but `STOP_F` is low too, U54 is faulty or turned round. If `STOP_F` is high but
    `STOP_ISO` is low, the fault is in U45.
  - **RUN high: switch both supplies off and stop.**

### Row 3.4: wire to the cable's 5 V → STOP_ISO low, FAR_LOST low, RUN high, SYS_OK low

- **Right.** The wire is at 5 V, so `STOP_F` is low and `STOP_ISO` is low. NOR(low, low) is high
  through R159. The 3.3 V regulator's PG is open while the rail is above 95 % (TLV62569 p7, table 1).
  Its leakage is 0.01 µA (p4), so RUN reads the same as RUN_NOR, about 3.3 V. SYS_OK stays low because
  WDT_OK is low: no kick arrives, WDT_KICK is held low by R100, and with B low the output is low
  (SN74LVC1G123 p13, table 7-1). Its outputs also reset at power-up (p1, p12). The source in row 3.8
  should cite table 7-1 as well as p1.
- **Missing:** a reading of RUN_NOR (R159 pad 1) next to RUN, which tells a PG fault from a NOR fault.
- **Wrong reading:**
  - RUN low, RUN_NOR high → PG is holding RUN. Either the 3.3 V rail is under about 95 %, or a
    TLV62569 with PG has a fault. If a non-"P" TLV62569 was fitted, pin 5 is something else: check the
    marking (TLV62569 p3).
  - RUN low, RUN_NOR low → follow STOP_ISO and FAR_LOST as in rows 3.2 and 3.3. With 5 V on the wire,
    `RUN_F` (R103 pad 2) should read ≈ 5.0 V.
  - SYS_OK high → WDT_OK is high with no kicks: U43 is faulty, CLR has been wrongly triggered, or U44
    is wrong. **Switch off and stop.** The watchdog is the second layer of protection.
- **SYS_OK's slow edge** (`circuit.py` OPEN, the may-run gate has no hysteresis) cannot be seen here,
  because WDT_OK holds SYS_OK low. Say so, so that a steady SYS_OK here is not read as proof the edge
  is clean.

### Row 3.5: cable-side current, about 12 mA, at most 19.3 mA

- **The sum is right.** It adds ISO7763 5.7 / 8.6 mA (p14, the larger DC row, inputs low), TCAN1044A
  recessive 4.5 / 7.5 mA (p5), R145 at 1.85 mA, SMBJ5.0A leakage up to 800 µA at 5 V (vishay_smbj
  p2), and the 0.5 mA in R102 when the wire is at 5 V. That makes 19.25 mA. The pieces left out (the
  CAN chip's VIO 48 µA, p5; the inverter's 10 µA, p7) add under 0.1 mA.
- **Errors:**
  1. The table's header says "cable side unpowered unless said", but rows 3.5 to 3.7 need it powered,
     and row 3.5 does not name a wire state. The typical 12 mA leaves out R102's 0.5 mA, so it fits
     rows 3.2 and 3.3. In row 3.4 expect about 12.6 mA.
  2. The ISO7763 figures are from the table where both sides are at 5 V (p13 to p14). Here the battery
     side is at 3.3 V. The datasheet has no mixed-supply table. Using the 5 V table is the cautious
     choice, but it should say so.
- **Limit and stop:** the 40 mA limit is fine. Missing stop: **"over 19.3 mA, or supply 2 shows it is
  in its current limit (its voltage below 5 V): switch supply 2 off"**.
- **Wrong reading:**
  - Near 0 → open lead or connector joint.
  - 20 to 40 mA → a far-side chip is drawing too much, the surge diode is leaking, the CAN driver is
    dominant (pins 3 and 4 shorted), or the lead is reversed through a diode.

### Supply 1 during stage 3 (no row)

- With the far side powered, the isolator's battery-side current moves between its DC rows. On 3.3 V
  those are 2.4 / 4.6 and 5.7 / 8.4 mA (ISO7763 p16). That is at most about 6 mA at 3.3 V. Through
  three regulators at 85 % each, it shows on supply 1 at 24 V as **about 1.3 mA or less**. That is
  this dry run's own sum, using the 85 % efficiency allowance from row 2.1. Add: "supply 1's current
  stays within about 1.5 mA of row 2.1; a larger rise, switch both off".

### Rows 3.6 and 3.7: the levels that read "run" and "stop"

- **The figures are bounds, and right as bounds.** The wire reads high by 3.33 V at the latest
  (SN74LVC1G14 p7, highest VT+ at 5.5 V). It reads low by 1.41 V at the earliest (lowest VT− at
  4.5 V). Add 0.05 V for the inverter's 5 µA through R103 (`circuit.py`).
- **Gap: there is no way to set the level.** Stage 3 has no adjustable source on the cable side. Add a
  10 kΩ potentiometer across supply 2's output, with its wiper to pin 5. That draws 0.5 mA more,
  well inside 40 mA.
- **With one meter:** put the meter on RUN (R159 pad 2 against GND). Turn the pot up slowly until RUN
  goes high, and stop turning. Then move the meter to pin 5 (R102 pad 1 against **R102 pad 2**, the
  cable ground) and read the wire. The inverter's hysteresis holds the state while the meter is moved.
  Do the same turning down.
- **What to expect at 5.0 V:** the datasheet has rows only at 4.5 V and 5.5 V. Between those, RUN
  should go high somewhere from 2.16 to 3.33 V and low somewhere from 1.41 to 2.29 V (p7).
  Interpolating between the two rows is a guess, and is not done here.
  - Pass: RUN goes high at or below 3.38 V on the wire, and low at or above 1.36 V.
  - Fail: a switch point outside 2.1 to 3.4 V going up, or no gap between the up and down points.
    Either means a non-Schmitt part, the wrong part, or a fault in the R103 / D2 path.
- **Error:** row 3.7's "RUN is low 0.11 µs after the wire is driven low" cannot be seen with a meter,
  and stage 3 is "with a meter". Move it to stage 4 as a scope row, or mark it "simulated (lesson 18),
  not measured here".

### Row 3.8: WDT_OK and SYS_OK low without the module

- **Right** (see row 3.4).
- **Reach:** WDT_OK has no easy pad: U43 pin 5 (0.65 mm) or U44 pin 1. Corrected step: **do not probe
  WDT_OK.** In row 3.4, RUN high and SYS_OK low together prove that WDT_OK is low, through the AND
  gate. Probe WDT_OK only if that reading is wrong, and then with a needle probe.

### Row 3.9: ENABLE of each driver low

- **Right.** FPGA_EN is pulled low (R49, R98), so EN_REQ is low and ENABLE is low, whatever TRIP_OK
  and SYS_OK do. R6 and R55 also pull ENABLE down.
- **Reach:** R6 pad 1 and R55 pad 1. Easy, but the stage does not name them. It should say "read in row
  3.4", the one state where SYS_OK's other input, RUN, is high.
- **Wrong (ENABLE high): switch off and stop.** The drivers would be awake. Look for a short to 3.3 V,
  or U21 / U42 fitted wrong.

### Row 3.10: 17 pulled-down lines at 0 V, 4 chip selects at 3.3 V

- **Right.** **Reach:** the resistor pads in section 2, which the stage does not list.
- **Wrong reading:**
  - A pulled-down line high → it is shorted to a 3.3 V neighbour, or its resistor is missing. Compare
    with stage 1 row 1.9.
  - A chip select low → its 2.2 kΩ pull-up is missing, or the chip select is shorted to ground.

### Row 3.11: TRIP and TRIP_OK, one high and one low, which is not defined

- **Right.** PRE_N (OC_N_CLEAN) is high when nothing is tripping and CLR_N is tied high. The flip-flop
  holds whatever state it powered up in (SN74LVC1G74 p10, table 8-1). The hazards table says the same.
- **Reach:** U20 pins 3 and 5, U41 pins 3 and 5: SSOP-8, 0.65 mm. Hard. **No easy pad.**
- **Missing, optional:** the latch can be cleared by hand without the module. Clip a lead with a
  100 Ω resistor in it to a 3.3 V pad (R13 pad 1). Touch the other end to R48 pad 1 (M1_TRIP_RESET),
  then R97 pad 1 (M2). That gives 3.3 × 1500 / 1600 = 3.09 V, over the 2 V the chip needs to see a high
  (SN74LVC1G74 p6). The rising edge loads D = GND, so TRIP goes low and TRIP_OK high (p10). The
  resistor holds a slip onto the GND pad next to it to 33 mA. Afterwards TRIP must read low.
  - If TRIP stays high, PRE_N is being held low: read M1_OC_N_CLEAN at U20 pin 7, which should be
    3.3 V. A comparator is tripping, so go back to stage 2 rows 2.9 to 2.11.
- **Wrong reading:** both high or both low → the wrong part, or the flip-flop turned round.

### Row 3.12: encoder outputs high with nothing plugged in

- **Right.** The AM26LV32E gives a high output on open inputs: "open circuit fail-safe … a high state
  is produced" (am26lv32e p1, p8). It is enabled: pin 4 (G) is at 3.3 V and pin 12 (Ḡ) is at ground
  (pin table p3; PCB U48, U50).
- **Reach:** U48 and U50 pins 3, 5, 11, TSSOP 0.65 mm. Hard. The row should name the pins, or move to
  stage 4, where the FPGA can report them.
- **Wrong (low):** a termination jumper is fitted and the open-circuit fail-safe does not cover it.
  Since revision E the datasheet promises fail-safe for an open circuit only (p2, revision history).
  Or a solder bridge on the inputs. Check that the jumpers are open as delivered.

### Row 3.13: encoder connector pin 1 = 5 V rail, pin 9 = 3.3 V rail

- **Right.** The TPS2553's EN (pin 3) is wired to +5V, and its EN is active high, so the switch is
  always on (tps2553 p3, p4; PCB U47, U49). With no load, pin 1 reads the 5 V rail. Pin 9 is pulled to
  3.3 V by its 10 kΩ, with only clamp-diode and converter-input leakage against it.
- **Error:** the source column names only motor 1's parts (R143, R37). Motor 2's are **R144** and
  **R86**, on connector J11. Probe the resistor pads, not the 1.25 mm GH pins.
- **Wrong:**
  - Pin 1 at 0 V → U47 / U49 is not switching on or is in its current limit, or R143 / R144 is open.
  - Pin 9 low → a short at the connector, or the clamp-diode pack is wrong.

### End of stage (no step given)

The stage does not say how to finish. Add: switch supply 2 off first. RUN must fall, which repeats row
3.1. Then unplug the lead. Supply 1 stays on only if stage 4 follows at once. Otherwise switch it off,
and discharge and measure the bus before touching the board (safety rule 1).

## 4. Every gap or error, with the corrected step

| # | Kind | Found | Corrected step |
|---|---|---|---|
| G1 | gap | Supply 2's setting is not in the stage: voltage, limit, output off while connecting | "Set supply 2 to 5.0 V, limit 40 mA, output off." |
| G2 | gap, safety | No polarity check for supply 2. A swapped cable supply is not survived (`circuit.py` OPEN; ISO7763 p6, −0.5 V) | "With supply 2's output on and the lead not plugged in, meter the lead: pin 1 wire +5.0 V against the pin 2 wire. Switch off, plug in, switch on." |
| G3 | gap, safety | Nothing checks that the two supplies are really separate (a shared negative or an earth link joins `GND` to `GND_F`) | "Before switching on, with both leads connected: ohms between supply 1's − and supply 2's − reads no path. If it reads a path, separate them (remove any earth or common link) before going on." |
| G4 | gap | Supply 1's limit for stage 3 is not stated | "Supply 1 stays at 24 V, 300 mA (stage 2's setting)." |
| G5 | gap | No stop condition for the supplies | "Switch supply 2 off if it draws over 19.3 mA or its voltage falls below 5 V (in limit). Switch both off if supply 1 rises more than about 1.5 mA above row 2.1." |
| G6 | gap, equipment | No mating plug for the 1.25 mm GH connector in the equipment table | Add: "A JST GHR-05V-S housing with SSHL-002T-P0.2 contacts and flying leads (jst_gh p2, p3), with a three-way choice for pin 5 (open / pin 2 / pin 1), and a 10 kΩ potentiometer." |
| G7 | gap | The tables name nets only, but the document says every probe point is a part's pad | Add the pad table in section 2, or a "Touch" column in the stage 3 tables. |
| G8 | gap | The meter's black lead is not said: the battery-side nets need `GND` and the cable-side nets need `GND_F` | "Black lead on R6 pad 2 for battery-side nets; on R102 pad 2 for pin 5, RUN_F, STOP_F and +5V_F. A reading taken against the wrong ground means nothing." |
| G9 | gap | Row 3.1 "any": the broken-5 V-wire case (a designed fix) is never tested | New row 3.1b: "Supply 2 + to pin 5 only, − to pin 2, pin 1 open: +5V_F at most 1.08 V; STOP_ISO, FAR_LOST high; RUN low; about 0.9 mA." |
| G10 | gap | No in-between readings for finding a fault (RUN_F, STOP_F, RUN_NOR) | Add to rows 3.2 to 3.4: RUN_F (R103 pad 2) ≈ 0 V (at most 0.70 V) / ≈ 0 V / ≈ 5.0 V; STOP_F (U45 pin 3) ≈ 5 V / ≈ 5 V / ≈ 0 V; RUN_NOR (R159 pad 1) equal to RUN. |
| G11 | error | Row 3.5's header says "unpowered unless said", but the row needs power and names no wire state | Header: "Measure (no module)". Row 3.5: "about 12 mA with the wire open or low; about 12.6 mA with it high; at most 19.3 mA". Note that the 5 V/5 V table is used because there is no mixed-supply table. |
| G12 | gap | Rows 3.6 and 3.7 have no way to set the wire level | The potentiometer method in section 3, with pass bands: high at or below 3.38 V, low at or above 1.36 V, with hysteresis. |
| G13 | error | Row 3.7's 0.11 µs cannot be measured with a meter in a meter stage | Move it to stage 4 as a scope row, or mark it "lesson 18's simulation, not measured here". |
| G14 | gap | WDT_OK is only on 0.65 mm and 0.95 mm pins | "Do not probe WDT_OK. Row 3.4's RUN high with SYS_OK low proves it is low." |
| G15 | gap | Row 3.9 names no pads and no row to read in | "R6 pad 1, R55 pad 1, read in row 3.4. If high: switch off and stop." |
| G16 | gap | Row 3.10 names no pads | List: pad 1 of R7 to R12, R48, R49, R56 to R61, R97, R98, R100; pad 2 of R13, R14, R62, R63. |
| G17 | gap | Row 3.11 is on 0.65 mm pins only, and says nothing to do | Name U20 and U41 pins 3 and 5. Add the optional hand clear through 100 Ω to R48 / R97 pad 1, after which TRIP must be low. If it stays high, read OC_N_CLEAN (U20 / U41 pin 7). |
| G18 | error | Row 3.13 names only motor 1's resistors | "Pin 1 at R143 pad 2 (motor 1), R144 pad 2 (motor 2); pin 9 at R37 pad 2, R86 pad 2." Fix in `bringup_check.py`, which writes it from M1 only. |
| G19 | gap | No "what a wrong reading means" or "what to do" except for RUN in the wrong row; no ending step | Add a diagnosis column (section 3). Add the ending: supply 2 off first, RUN falls, then supply 1 off and the bus discharged, or straight on to stage 4. |
| G20 | gap | Only one of the two CAN connectors is tested | "Repeat row 3.4 with the lead in the other connector": that proves J8's (or J7's) pins 1, 2 and 5 are soldered. Probing a pin of the other connector does not prove it, because the nets are shared. |
| G21 | small | Row 3.8's source cites only p1 for "low without kicks" | Add SN74LVC1G123 p13, table 7-1 (B low → Q low). |
| G22 | small | Row 3.12 relies on the end-resistor jumpers being open, and fail-safe is now promised only for open inputs (am26lv32e p2) | "With the encoder end jumpers open." |

**For whoever edits:** the stage 3 tables are written by `board/dual/bringup_check.py` (lines 658 to
676). Rows 3.1 to 3.4 there are typed in by hand, not worked out from the netlist. `check.py`
part 7 is what works the logic through the parts. Row changes belong in that script, not in
`BRINGUP.md` by hand, or the next `--write` will undo them.

## 5. Stage 3, corrected (proposed text)

**Stage 3: the stop line and the watchdog, with a meter.** Still no module. Supply 1 stays on at
24 V, 300 mA.

You need: the GH lead (GHR-05V-S housing, wires on pins 1, 2 and 5, with pin 5 able to go open, to
pin 2, to pin 1, or to a 10 kΩ potentiometer wiper across pins 1 and 2).

1. Set supply 2 to 5.0 V, limit 40 mA, output off. Switch its output on with the lead unplugged.
   Meter the lead: the pin 1 wire reads +5.0 V against the pin 2 wire. Switch the output off.
2. Ohms between supply 1's − and supply 2's −: no path. If there is one, stop and separate the supplies.
3. First, with pin 5 open and pin 1 not connected: rows 3.1 and 3.1b (below).
4. Plug the lead into J7, pin 5 open. Switch supply 2 on. Read: supply 2 about 12 mA, at most
   19.3 mA, and its voltage stays at 5.0 V; `+5V_F` (R145 pad 1 against R102 pad 2) about 5.0 V;
   supply 1 within about 1.5 mA of row 2.1. If not, switch supply 2 off.
5. Rows 3.2 to 3.4, each with the in-between readings. The **stop rule:** RUN (R159 pad 2) high in
   any row but 3.4, or SYS_OK (R158 pad 1) high, or ENABLE (R6 / R55 pad 1) high in any row → switch
   supply 2 off, then supply 1, and do not go on.
6. Rows 3.6 and 3.7 with the potentiometer.
7. Rows 3.10 to 3.13 by pad. The TRIP clear is optional.
8. Repeat row 3.4 with the lead in J8.
9. Supply 2 off: RUN falls (row 3.1 again). Then stage 4, or supply 1 off and the bus discharged
   (safety rule 1).

| # | Cable side | Pin 5 | STOP_ISO (U45 pin 14) | FAR_LOST (U45 pin 13) | RUN (R159 pad 2) | SYS_OK (R158 pad 1) | Also read |
|---|---|---|---|---|---|---|---|
| 3.1 | unplugged | open | high | high | low | low | — |
| 3.1b | pin 1 open, supply 2 + on pin 5, − on pin 2 | driven 5 V | high | high | low | low | +5V_F at most 1.08 V; supply 2 about 0.9 mA |
| 3.2 | 5 V | open | high | low | low | low | RUN_F about 0 V (at most 0.70 V); STOP_F about 5 V |
| 3.3 | 5 V | to pin 2 | high | low | low | low | the same |
| 3.4 | 5 V | to pin 1 | low | low | **high** (RUN_NOR the same) | low | RUN_F about 5.0 V; STOP_F about 0 V; ENABLE (R6, R55) 0 V |

## 6. What this dry run does not cover

- Whether copper joins the pads named here. The layout is not finished. DRC and the schematic parity
  check answer that, not this dry run.
- The order the rails start in, which is stage 2's row 2.7 (but see the note on the two-channel scope
  in section 0).
- Anything that needs the scope: SYS_OK's slow edge, the 0.11 µs stop delay, PG holding RUN during
  power-on.
- How the isolator's outputs behave between 1.7 and 2.25 V of far-side supply. The datasheet says only
  "undetermined" (p29). Row 3.1b stays under 1.08 V, well clear of that band.
- The supply 1 figure (about 1.3 mA) and the "about 0.9 mA" in row 3.1b are this dry run's own sums.
  They are not in `bringup_check.py`, and no test checks them yet.
