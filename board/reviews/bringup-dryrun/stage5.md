# Dry run: `board/dual/BRINGUP.md`, stage 5 (CAN, host talking; gate drive, no motor)

**What to take away.** Every probe point in stage 5 is a real pad on the
board as `dual.kicad_pcb` now stands. But the stage leaves out its whole
CAN and host setup. Its command does not run as written. One supply
current figure is about half what the datasheet gives. One measurement
needs three scope channels on a two-channel scope. The corrected steps
are in the last section.

Done read-only on 2026-12-10. Nothing was built, simulated or run. The
pads were read from `board/dual/kicad/dual.kicad_pcb` by a small parser
kept outside the project. The nets come from `board/dual/circuit.py`, the
behaviour from `fpga/dual/rtl/*.v` and `host/motorctl/*.py`, and every
rating from the datasheet PDFs in `docs/datasheets/`.

**A naming mismatch first.** The document's stage 5 is called "gate drive,
no motor". CAN and the host first appear in stage 4 (rows 4.7 and 4.8).
Stage 5 depends on them but never sets them up ("The CAN adapter is
connected, with the stop wire high"). This dry run covers both parts:

- the CAN and host steps stage 5 needs, numbered 5.0a to 5.0h below;
- the eleven table rows, 5.1 to 5.11.

Words used:
- **Pad 1, pad 2:** the two ends of a two-ended part, as KiCad numbers them.
- **Cable side:** the CAN connector's side of the isolator, with its own
  ground (`GND_F`).
- **Recessive, dominant:** the two states of a CAN bus. Recessive is idle,
  with the two wires at the same voltage. Dominant means a transceiver is
  driving them apart.
- **Termination:** a 120 Ω resistor across CANH and CANL at each end of
  the bus.

## 1. Where each point is on the board

Every point below is a pad or lead on the top side (`F.Cu`). None lies
under the module. The module's outline from `layout.py` (MODULE_SIZE
17.78 × 22.86 mm, centred between J12 and J13) covers about x 94 to
112 mm and y 82 to 104 mm. None of the parts below falls inside it.

| Signal | Motor 1 | Motor 2 | Notes |
|---|---|---|---|
| ENABLE (`M<n>_EN`) | R6 pad 1 | R55 pad 1 | 0603; pad 2 is GND |
| DVDD | C18 pad 1 | C77 pad 1 | 0603 beside the driver |
| VGLS | C16 pad 1 | C75 pad 1 | 0603 |
| INH_A / INL_A (the FPGA's side of the trip gates) | R7 / R8 pad 1 | R56 / R57 pad 1 | pad 2 of each is GND: a handy ground |
| INH/INL, phases B and C | R9, R10 / R11, R12 | R58, R59 / R60, R61 | |
| nFAULT | R4 pad 2 | R53 pad 2 | 10 kΩ pull-up to 3.3 V |
| FPGA's run request (`M<n>_FPGA_EN`) | R49 pad 1 | (the matching 1.5 kΩ) | for working out why ENABLE stays low |
| Phase A high-side MOSFET | Q1: pin 1 gate, pin 3 source (`PH_A`), tab drain (VBUS) | Q7 | PG-TO263-3: pin 1 gate, pin 2 and tab drain, pin 3 source (IPB027N10N5 p1) |
| Phase A low-side MOSFET | Q2: pin 1 gate, pin 3 source (GND), tab drain (`PH_A`) | Q8 | |
| Phases B and C, high / low | Q3/Q4, Q5/Q6 | Q9/Q10, Q11/Q12 | |
| Motor pads | J1, J2, J3 | J4, J5, J6 | 3.5 mm solder-wire holes, after the shunt |
| Board ground for clips | J16 (BATTERY −), any low-side source lead, R7 pad 2 | | there is no ground test point |
| SYS_OK | U44 pin 4, or R158 pad 1 | | high = the board may run |
| RUN | R159 pad 2 (U44 pin 2) | | |
| Stop wire at the connector | R102 pad 1 (pad 2 is `GND_F`) | | cable side |
| Cable 5 V | R145 pad 1 (pad 2 is `GND_F`) | | cable side |
| CANH / CANL | J7, J8 pins 3 and 4; R104 pad 1 (CANH); J9 pin 2 (CANL) | | cable side |
| Termination jumper | J9 (2.54 mm header) across R104 | | |

Gaps in reachability:

- **No ground point for the scope clips.** The nearest grounds are the
  battery − hole J16, a low-side source lead (Q2 pin 3), or a pull-down's
  pad 2. Name one in each row.
- **The gate leads are reachable, but probing them is risky.** On a
  TO-263 the gate lead sits beside the tab, which is the drain. If a probe
  tip slips from Q2's gate onto its tab, the gate sees the phase node's
  24 V. The gate's rating is ±20 V (IPB027N10N5 p3). Fix: with the power
  off and the bus discharged, solder a short wire loop to each gate lead
  and source lead you will probe. Use the probe's ground spring on the
  source lead, not the long clip.
- **The CAN connectors are 1.25 mm JST GH** (`JST_GH_BM05B-GHS-TBT`).
  With a cable plugged in, nothing can be probed at the connector. Use the
  cable-side pads above (R102, R145, R104, J9) with a meter, which floats.

## 2. The CAN and host steps stage 5 leaves out (5.0a to 5.0h)

| # | Step | Expect | Stop if | A wrong reading means |
|---|---|---|---|---|
| 5.0a | **Make the cable.** Connector pin 1 to supply 2's + (5 V, limit 40 mA). Pin 2 to supply 2's − **and to the adapter's CAN ground**. Pins 3 and 4 to the adapter's CANH and CANL. Pin 5 to pin 1 through a switch you can reach: the **stop switch**. Pin order from `circuit.py` block 7 (J7/J8: 1 +5V_F, 2 GND_F, 3 CANH, 4 CANL, 5 RUN_F_IN). Check which end of the housing is pin 1 against `jst_gh.pdf` before crimping. | — | — | The stage never says where the cable side's 5 V comes from, or that the stop wire must come from that 5 V. Row 3.6: a stop wire driven from 3.3 V logic may not read "run": it must reach at least 3.33 V (SN74LVC1G14 p7, VT+ at 5.5 V). |
| 5.0b | **Termination**, power off: meter across J7 pins 3 and 4 (or R104 pad 1 to J9 pin 2) | 60 Ω: J9 fitted and the adapter's own 120 Ω on | — | 120 Ω: only one end is terminated; turn on the adapter's terminator or fit one at its end. No path: J9 is not fitted. A two-node bus needs both ends. |
| 5.0c | **The adapter's interface on the PC.** Something like `ip link set can0 type can bitrate 1000000 dbitrate 2000000 fd on`, then `ip link set can0 up`. **Never tried** (`host/README.md`, "What is not tested"). | `ip -details -statistics link show can0` reports ERROR-ACTIVE | — | The rates come from `fpga/can/can_fd.v`: 36 clocks a bit at 36 MHz is 1 Mbit/s, sampled at clock 29 (81 %). The data phase is 2 Mbit/s, though this protocol does not switch rate. FD must be on: the board's frames are CAN FD frames (`host/README.md`, "The protocol"). With Linux's SocketCAN, `python-can` does not set the rate itself; the README says so. |
| 5.0d | `python-can` installed | `python3 -c "import can"` runs | — | If it is not in Arch's own archive, ask the owner before installing it (CLAUDE.md, Tools). The host tool exits with "the python-can package is not installed". |
| 5.0e | Power up: supply 1 at 24 V with the stage 4/5 limit of **1250 mA** (settings table). Supply 2 at 5 V, limit 40 mA. **Stop switch open.** | Supply 2 draws about 12 mA (row 3.5) | Supply 1 sits in its limit; supply 2 sits at 40 mA | Neither limit is restated in stage 5. Supply 2 pinned at 40 mA: the CAN transceiver is stuck dominant. It draws 45 mA typical, 70 mA at most, while dominant into 60 Ω (TCAN1044A-Q1 p5). |
| 5.0f | **The host talks, with the bridge off.** `cd host; python3 -m motorctl --interface socketcan --bus can0 --channel 1 status`, then `--channel 2` | State OFF; converters ready yes; multiplier bad no; gate driver ok yes; tripped no after a `clear`; bus about 24 V (rows 4.7, 4.8) | — | "no reply": check, in order: supply 2's current (row 3.5); termination (5.0b); the interface is up with FD on (5.0c); the module is loaded (DONE high, R140); CAN_TX idle high at U45 pin 12. The adapter going ERROR-PASSIVE or BUS-OFF means nobody acknowledges its frames: wrong bit rate, a missing termination, or an unpowered cable side. A meter between CANH and cable ground (J7 pin 3, pin 2) should read 2 to 3 V when idle (TCAN1044A-Q1 p6, recessive output), and CANH − CANL near 0 V. |
| 5.0g | **Close the stop switch.** Meter or scope on SYS_OK (R158 pad 1) | RUN (R159 pad 2) high; SYS_OK high, about 3.3 V. Both ENABLEs (R6, R55) still low | SYS_OK high with the switch open | SYS_OK low with the switch closed: work back through RUN, WDT_OK (U44 pin 1) and the stop wire at R102 pad 1. The stop wire must be at least 3.33 V there. **The host cannot see this:** the FPGA does not read SYS_OK (blocked table, finding 0). If the switch is open, `torque 0` reports RUN and "awake" while nothing switches. |
| 5.0h | **Know how to stop before starting.** Fastest: open the stop switch. SYS_OK falls, and both ENABLEs with it, without the FPGA or the host. Then Ctrl-C in the host. Its `finally` writes "stop", and a dead host stops the board through the 10 ms heartbeat time-out. **Before closing the stop switch again: `clear` (rule 6).** | — | — | — |

## 3. The eleven rows, checked

The command first: `torque 0` without `--seconds` fails. The CLI makes
`--seconds` required (`host/motorctl/cli.py`), so it exits with status 2.
There is no `run` command either, though row 5.1 says "after `run`". The
command that works:

    cd host
    python3 -m motorctl --interface socketcan --bus can0 --channel 1 torque 0 --seconds 30

Thirty seconds rather than "a few", so there is time to move probes. At
zero target with no motor, nothing heats except the drivers.

**Why 50 % duty is the right expectation.** After power-up the FPGA holds
kp = ki = 0 and kff = 0 (`can_regs2.v`, `if (rst)`). The loop's output is
then exactly zero, so all three phases sit at 50 % duty, in step. If a
motor file was loaded earlier (`load`, stage 7), kp and ki are not zero.
With no motor the current never answers, so the loop's integrator wanders
and the duties drift apart. **Power-cycle the board before stage 5**, or
`write kp 0` and `write ki 0`. The stage does not say this.

| Row | Point reachable? | Expected reading right? | Current limit / stop given? | Findings and correction |
|---|---|---|---|---|
| 5.1 ENABLE high after run; PWM starts 1.2 ms later | Yes: R6 pad 1 (R55 pad 1). Not named in the row | Yes. WAKE = 24 periods × 50 µs = 1.2 ms (`channel_core.v`); the driver needs at most 1 ms (DRV8353 p12, tWAKE). High is about 3.3 V from U21, over the 1.5 V the driver needs (DRV8353 p12, VIH) | No | Measure with the scope: channel 1 on R6 pad 1, channel 2 on R7 pad 1, triggered on channel 1 rising. **Stop if** INH pulses start less than 1 ms after ENABLE. That is the fault `channel_core.v` was changed to prevent: the first pulses at full voltage. **ENABLE stays low:** check SYS_OK (5.0g), then M1_FPGA_EN at R49 pad 1 (the FPGA's request), then TRIP_OK at U20 pin 3 (the latch). **ENABLE pulses high then low again**, and the host says "did not start … gate driver fault": nFAULT went low during wake-up. The FPGA drops its request whenever nFAULT is low (`channel_core.v`, `run_req && nf2`). Whether the driver pulls nFAULT low while its supplies start is not stated in the parts of the datasheet read here: see 5.11. |
| 5.2 DVDD 5 V, 4.75 to 5.25 V | Yes: C18 pad 1 (C77) | Yes (DRV8353 p12, VDVDD, 0 to 10 mA) | No | **Stop if** it is outside the band: the driver's logic supply is wrong. Turn off and check C18's value and solder joints. |
| 5.3 VGLS 14.5 V, 13 to 16 V | Yes: C16 pad 1 (C75) | The figure is right, with a caveat. The datasheet gives it at VM = 15 V. It has no row for 24 V, so "VM at 15 V or more" reads more into p12 than it says | No | **Stop if** above 16 V: C16 is rated 25 V, so it is not at risk, but the driver is out of its specification. Below 13 V: a weak regulator or heavy gate load. The low-side gates (5.6) will be low too. |
| 5.4 INH, INL at 20 kHz, about half each, never both high | Yes: R7, R8 pad 1; clip on R7 pad 2 | Yes. HALF = 900 gives 1800 clocks at 36 MHz, 50 µs. Each line is high for 885 clocks, 24.6 µs | No | Add: the other channel's INH/INL (R56 to R61) and ENABLE (R55) stay at 0 V while channel 1 runs. This shows the two channels are separate. **Stop if** both are ever high together, or the other channel switches. |
| 5.5 Gap 417 ns | Same points | Yes. 15 clocks × 27.78 ns = 416.7 ns (`dual_top.v` DEAD = 15). This is the FPGA's gap only. The driver adds its own: a handshake on the gate voltages plus a digital 100 ns at reset (DRV8353 p36; p62, DEAD_TIME 01b) | No | Under 389 ns (one clock short): the FPGA's dead time is wrong. **Stop, and do not run a motor.** |
| 5.6 Low-side gate 0 V and 11 V; 9.5 to 12.5 V; never over 20 V | Yes: Q2 pin 1, ground on Q2 pin 3 (Q4, Q6; Q8, Q10, Q12) | Yes (DRV8353 p13 VGSL at VM = 15 V; IPB027N10N5 p3, VGS ±20 V) | No | Use the soldered loops (section 1). **Stop if** any peak is near 20 V. A gate under 9.5 V: compare with VGLS (5.3). |
| 5.7 High-side gate minus source 0 V and 10.5 V; 9 to 12 V | Yes, but use Q1 pin 3 (the source) rather than the motor pad: with no current they are the same, and pin 3 is the true reference | Yes (DRV8353 p13, VGSH at VM = 15 V) | No | Subtracting two ×10 probes is only as good as their match. First touch both probes to the same point (Q1 pin 3) and adjust until the difference reads about 0 V. Read only the flat parts: the 24 V edges show as spikes in the difference. **Stop if** the flat level is over 12 V or under 9 V. |
| 5.8 Both gates under threshold for about 409 ns; never both above 2.2 V | Points yes, but **this needs three channels** on the two-channel scope the equipment table lists: the low gate, plus two for the high gate | The figures are from lesson 08. 2.2 V is the lowest threshold at 25 °C (IPB027N10N5 p4) | Partly: "if 5.10 reads high, stop" | Two-channel method: channel 1 on the low gate (Q2 pin 1), channel 2 on the phase node (Q2's tab, or Q1 pin 3). With no motor the node rises only when the high-side switch turns on, and falls only when the low-side switch turns on. Check that the low gate is under 2.2 V before the node starts to rise, and that the node is back at 0 V before the low gate passes 2.2 V. **Stop if** they overlap. |
| 5.9 Motor pad: square wave, 0 V to the bus, 20 kHz | Yes: J1 to J3 (J4 to J6) | Yes, and more can be said: at 50 % all three pads of a channel switch **together**, each high about half the time. Each edge comes about 0.2 µs after the INH or INL edge that causes it (DRV8353 p12, tPD 200 ns typical) | **No band and no source** | Add a band: low within 0.2 V of 0; high at the bus voltage on supply 1's display. Write down the overshoot. **Stop if** any peak passes 40 V (a judgment, no reference: 60 V of margin under the 100 V breakdown, IPB027N10N5 p4). With no current flowing, a large spike points to a layout or probe-ground problem. |
| 5.10 Rise in supply current, both channels, about 69 mA or less | Supply 1's display | **Wrong in two ways.** (1) The stage runs one channel at a time, but the row is for both. (2) The gate-charge term is counted once per driver. TI's sum applies to each of the two gate supplies (DRV8353 p68, equations 11 and 12: "IVCP/VGLS > 3 × Qg × fPWM"). Three high-side switches draw from VCP and three low-side switches from VGLS, both fed from VM. Per channel: 17 mA awake (p12: IVM 13 plus IVDRAIN 4, at most) + 2 × 9.9 mA of gate charge + 7.5 mA for three phase nodes (3 × 5.22 nF × 24² V² × 20 kHz / 24 V) = **about 44 mA per channel, 89 mA for both.** Not covered: how much VM current the charge pump takes for each mA it delivers; the datasheet read here gives no figure | The stop condition is vague ("several times that") | Correct it to: one channel about 44 mA; **stop if over 90 mA**, or still climbing after 5 s. Point: the 1250 mA limit does not stop current flowing straight through both switches of a pair (shoot-through). The bus capacitors feed those pulses, not the supply, so a shoot-through shows only as a raised average, and as heat. Optionally, once the rails are up, turn supply 1's limit down to the stage 4 reading plus about 150 mA before the first `torque 0`. That is a judgment, not from the settings rule, which is about start-up at 6 V. |
| 5.11 nFAULT high | Yes: R4 pad 2 (R53 pad 2); also host status bit 5 | Yes: open-drain, released when there is no fault (DRV8353 p8, pin table: "requires an external pullup resistor") | No | "Read status" cannot say which fault. The status word has one bit, driver_ok, and the FPGA never reads the driver's fault registers (`dual_top.v`, `assign cs_drv_n = 2'b11`). Diagnose from 5.2, 5.3 and 5.6 instead: a low VGLS or a missing charge-pump voltage is an under-voltage fault (DRV8353 p53, the fault table). `clear` from the host lets the driver sleep, which resets it (p53, sleep mode). **Stop if** nFAULT is low and does not clear. |

## 4. Gaps and errors in the stage as a whole

1. **The CAN and host setup is missing** (5.0a to 5.0h): the cable, the
   cable-side supply and its limit, termination, the interface's rate and
   FD setting, python-can, a status check with the bridge off, and a
   stop switch.
2. **The command is wrong.** `torque 0` needs `--seconds`, and there is
   no `run` command (row 5.1).
3. **The stop condition is missing in every row except 5.10**, and there
   is no "how to stop". The stop switch on the stop wire is the fastest
   stop, and it needs neither the FPGA nor the host. Then `clear` before
   closing it again (rule 6).
4. **The current limit is not restated** in stage 5. It is 1250 mA (settings
   table, "stages 4 and 5"). The supply 2 settings are not restated either.
5. **The host cannot see a stop wire that is low.** The FPGA ignores SYS_OK,
   so it reports RUN and "awake" with the bridge asleep. Check SYS_OK
   with a meter (5.0g) before every run.
6. **Row 5.10 is for both channels, though the stage runs one at a time,
   and it counts the gate charge once per driver instead of twice:** about 44 mA
   per channel, not about 35. The table is written by
   `board/dual/bringup_check.py` (line 482: `I_PWM_RISE = len(CH) *
   (DRV_AWAKE_MA[1] + QG_MA) + ...`). Fix it there: `2 * QG_MA`, and add a
   one-channel figure.
7. **Row 5.8 needs three scope channels**; the equipment table gives two.
   Use the two-channel method in the table above, or list a four-channel
   scope.
8. **Row 5.9 has no band or source.**
9. **No probe points are named.** Each row should give the part and pad from
   section 1. The script that writes the tables could read them from
   `circuit.py`, as it already does for R43 and R92.
10. **Gate leads sit beside the drain tab.** A probe that slips puts up to
    24 V on a ±20 V gate. Solder probe loops first.
11. **50 % duty holds only while kp = ki = 0**, which is true only straight
    after power-up. Say so, or zero the two registers.
12. **The end of the stage is missing:** `clear`, open the stop switch,
    switch the supplies off, discharge the bus and measure under 1 V
    (rule 1). Then do channel 2.
13. **Supply 2's 40 mA limit** is under the CAN transceiver's own dominant
    current: 45 mA typical, 70 mA at most into 60 Ω (TCAN1044A-Q1 p5).
    The board's capacitors carry the short dominant bits, so it should
    work. But supply 2 reads higher in stage 5 than row 3.5's figure,
    which has no CAN traffic. Say so, and say that a supply 2 pinned at
    40 mA means a transceiver is stuck dominant.
14. **Ground clips.** Rule 5 says "one ground clip"; stage 5 says "both
    ground clips stay on the board's ground". The intent is the same
    (every clip on board ground, none on the cable side), but the words
    conflict. Also: a USB CAN adapter on a desktop PC usually ties the
    cable ground to mains earth. With a scope clip on board ground, the
    isolator is then bridged through earth. That is harmless on the
    bench, but stage 5 does not test the isolation. A laptop on battery
    avoids this.
15. **`selftest --powered` cannot be used on the bench.** It is the host's
    own version of this stage (zero target, then a deliberate heartbeat
    loss), but its bus window is fixed at 36 to 60 V
    (`controller.py`, `self_test(bus_volts=(36.0, 60.0))`). The CLI cannot
    change it, so at 24 V it fails that step and skips the powered steps.
16. **A stale line in the blocked table.** "The README its help text
    points to is not written" is out of date: `host/README.md` exists and
    has "What is not tested". What is still true: the adapter path is
    untested, and the `ip link` command was never tried.

## 5. Stage 5, corrected (for the owner to accept or not)

Before: stage 4 passed, and the board has been power-cycled since any
`load`. The stop switch is open. Probe loops are soldered on Q1 pins 1 and
3, Q2 pins 1 and 3 (and Q7, Q8 for motor 2), with the power off and the
bus measured under 1 V.

1. Steps 5.0a to 5.0f above. Supply 1: 24 V, 1250 mA. Supply 2: 5 V, 40 mA.
2. `status` on both channels reads as rows 4.7 and 4.8.
3. Close the stop switch. SYS_OK (R158 pad 1) is high and both ENABLEs
   (R6, R55) are low. If not, open the switch and stop.
4. Note supply 1's current. Optionally, lower its limit to that plus 150 mA.
5. Scope on R6 pad 1 and R7 pad 1, triggered on R6 rising. Run
   `python3 -m motorctl --interface socketcan --bus can0 --channel 1 torque 0 --seconds 30`.
   Row 5.1: ENABLE rises; INH starts 1.0 to 1.3 ms later.
6. Rows 5.2 and 5.3 with the meter at C18 and C16. Row 5.11 at R4 pad 2.
7. Rows 5.4 and 5.5 at R7 and R8 pad 1 (clip on R7 pad 2). Then phases B
   and C (R9 to R12). R55 and R56 to R61 stay at 0 V.
8. Row 5.10: the rise is about 44 mA or less. **Stop over 90 mA.**
9. Rows 5.6, 5.7 and 5.8 (the two-channel method) on Q1 and Q2, then Q3
   to Q6.
10. Row 5.9 on J1, J2 and J3: three equal 50 % waves, in step, 0 to 24 V.
    Write down the overshoot. **Stop over 40 V.**
11. When the 30 s end, the host stops the channel by itself (or press
    Ctrl-C). Run `clear`, open the stop switch, and check ENABLE is low.
12. Repeat 3 to 11 for channel 2: R55, C77, C75, R53, R56 to R61, Q7 to
    Q12, J4 to J6, `--channel 2`.
13. End: switch both supplies off. Discharge and measure the bus under
    1 V.

*Not covered by this dry run:* whether the layout's references will stay
as they are (the layout is in progress); the adapter itself (none is
chosen); the DRV8353's behaviour on nFAULT during wake-up; the charge
pump's own current draw from VM. Every figure here is from the design and
the datasheets. None is from a board.
