# Suggested edits: board/GUIDE.md, section 11 "The host side"

Read as an owner new to power electronics. Line numbers are those of board/GUIDE.md on 2026-12-10.

## 1. "turns" used for two things (line 1398, unclear)
Original: "turns amperes, rpm and turns into those numbers"
Suggested: "turns amperes, rpm (revolutions per minute) and rotor revolutions into those numbers"

## 2. "loops" and "gains" not explained where first used here (line 1398, unexplained term)
Original: "The speed and position loops still have no method for choosing their gains."
Suggested: "The speed and position loops (the FPGA logic that steers the current so the motor reaches a set speed or angle) still have no method for choosing their gains (the numbers that set how hard each loop corrects an error). See \"Tuning\" below."

## 3. Sentence too long, and "static protection" unexplained (line 1402)
Original: "**CAN** is the two-wire bus (CANH and CANL) explained in [8. ...], which also describes the parts in its path: the transceiver U46, the isolator U45, the static protection D1, and the end-of-bus resistor R104 (120 Ω, 1206 size) with its jumper J9 \"CAN END\" (fit the jumper only on the last board of a cable)."
Suggested: "**CAN** is the two-wire bus (CANH and CANL) explained in [8. ...]. Section 8 also describes the parts in its path: the transceiver U46, the isolator U45, and D1, which protects the wires against static discharge. At the end of the bus sits R104, a 120 Ω resistor (1206 size). Its jumper J9 \"CAN END\" connects it; fit the jumper only on the last board of a cable."

## 4. +5V_F and GND_F unexplained in this section (line 1406, unexplained term)
Original: "Pins: 1 +5V_F, 2 GND_F, 3 CANH, 4 CANL, 5 the stop wire"
Suggested: "Pins: 1 +5V_F and 2 GND_F (the 5 V and ground carried by the cable, which power only the cable side of the isolator; see section 8), 3 CANH, 4 CANL, 5 the stop wire"

## 5. The 5 Mbit/s figure invites a wrong reading (line 1407, contradiction in effect with line 1414)
Original: "Its datasheet gives CAN FD up to 5 Mbit/s (`circuit.py` comment citing TCAN1044A-Q1 p1)."
Suggested: "Its datasheet gives CAN FD up to 5 Mbit/s (`circuit.py` comment citing TCAN1044A-Q1 p1). The board's protocol does not use that speed: every frame runs at 1 Mbit/s throughout (see the next part)."

## 6. "sampling point" idea given without a term or reason (line 1414, unclear)
Original: "one bit lasts 36 clocks of the FPGA's 36 MHz clock, and the bit is read 29 clocks in, at 81 % of the bit (`fpga/can/can_fd.v`, line 30)."
Suggested: "one bit lasts 36 clocks of the FPGA's 36 MHz clock (1 µs). The FPGA reads each bit 29 clocks in, at 81 % of the bit; this is called the **sample point**, and it is set late so the wire has settled after each change (`fpga/can/can_fd.v`, line 30)."

## 7. "torque current" and the 165 A full scale unexplained; 165 A seems to contradict section 4 (line 1420)
Original: "Example: \"5 A of torque current on channel 1\" ... The sum is 5 / 165 × 32768 = 993 (`host/motorctl/registers.py`); one step is about 5 mA."
Suggested: "Example: \"5 A of torque current (the part of the winding current that makes torque; see section 10) on channel 1\" ... The sum is 5 / 165 × 32768 = 993, because the register value 32768 stands for 165 A (`host/motorctl/registers.py`; `channel_core.v`, \"Q15 of 165 A\"). One step is 165 / 32768 A, about 5.04 mA. The 165 A is only the number scale: the sensing chain itself reads −160 to +145 A (section 4)."

## 8. Register 7 position range: signed value not said (line 1432, number without condition)
Original: "Position: counts, 8192 a turn, so -4 to +4 turns"
Suggested: "Position: counts, 8192 a turn. The value is signed 16-bit (−32768 to +32767), so −4 to just under +4 turns"

## 9. "bridge" and "gate driver awake" not explained here (line 1443, unexplained term)
Original: "starts the bridge when the next heartbeat arrives. So `enable()` sends a heartbeat first, then waits until the status says RUN and \"gate driver awake\"."
Suggested: "starts the bridge (the six MOSFETs that switch the motor wires; section 2) when the next heartbeat arrives. So `enable()` sends a heartbeat first, then waits until the status says RUN and the gate driver reports itself awake (status bit 5, `driver_ok`, is 1)."

## 10. Ramp-down time has no source (line 1442, number without source)
Original: "the board ramps the current down (up to about 100 ms), switches off and sets `fault_link`."
Suggested: "the board ramps the current down (at most 2000 PWM periods, 100 ms: `RAMP_MAX = 2000` in `fpga/dual/rtl/channel_core.v`), switches off and sets `fault_link` (the status bit for a lost link)."

## 11. "at 76 A" is ambiguous and differs from section 2's figures (line 1446, contradiction)
Original: "because at 76 A the current's ripple reached the board's 80 A hardware trip (`registers.py`, citing `can_regs2.v` and lesson 15)."
Suggested: "because the current's ripple adds to the limit: at 70 A the peak already reaches 76.6 to 77.9 A (section 2), and a limit of 76 A put the peak on the board's hardware trip at 79.7 A (`registers.py`, citing `can_regs2.v` and lesson 15). With real part tolerances the trip may sit as low as 74.4 A (section 5)." Also name the option: "refused unless `above_advised=True` is passed" instead of "unless insisted on".

## 12. "aimed at a 1 kHz loop" unexplained; 1.1 s has no condition (line 1454)
Original: "From these it sets the current loop's gains, aimed at a 1 kHz loop, and the back-EMF figure the loop uses. It takes about 1.1 s, and **the motor turns**"
Suggested: "From these it sets the current loop's gains so that the loop follows changes in its target up to about 1 kHz (its **bandwidth**), and the back-EMF figure the loop uses. On lesson 16's simulated motors it takes about 1.1 s, and **the motor turns**"

## 13. Board resistance given without its condition (line 1461, number without condition)
Original: "The measured resistance includes the board's own 3.2 mΩ (one MOSFET, 2.7 mΩ, and the 0.5 mΩ shunt)"
Suggested: "The measured resistance includes the board's own 3.2 mΩ (one MOSFET, 2.7 mΩ at most at 25 °C and more when hot, per section 2, and the 0.5 mΩ shunt). The winding figure the library prints is therefore only as good as that 3.2 mΩ."

## 14. "save/load" seems to cover a motor fully, but speed gains are not saved (lines 1463 and 1468-1469, contradiction)
Original: "`identify --save motor.json` stores the six registers a motor needs"
Suggested: "`identify --save motor.json` stores the six registers that identification measures (...). It does not store the speed and position gains g1 and g2 (registers 12 and 13), so after `load` they are still 0 (see \"Tuning\")."

## 15. Lesson 14's gains given without units or the assumed inertia (line 1468, number without condition)
Original: "Lesson 14 used about 2470 and 1976 for an assumed rotor inertia (how hard the rotor is to speed up), and inertia is not measured"
Suggested: "Lesson 14 used g1 about 2470 and g2 about 1976 (raw register values) for its own assumed rotor inertia (how hard the rotor is to speed up; the value is in `sim/14_closed_loop/README.md`). They suit only that inertia, and this board never measures inertia"
Also for line 1474: after "They are **not part of `make check`**." add "Run them with `python3 host/tests/run_all.py` (about a minute and a half; `host/README.md`, \"The tests\")."
