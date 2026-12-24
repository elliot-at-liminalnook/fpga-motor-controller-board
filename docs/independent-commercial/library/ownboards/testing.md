# Testing our own drive boards

> **Corrected later.** Where this page differs from [REPORT](REPORT.md) and [SECOND](SECOND.md), those two are right.

*2026-12-23. Reading only. Nothing here was built, powered or measured. Project numbers are simulation or estimates.*

## Answer

**We found no production test for an open motor drive that includes the fixture files, the script and the pass limits.** The moteus maker describes three fixtures, but we found no drawings, script or pass limits. ODrive publishes a good test program, but it checks firmware, not each new board. Analog Devices publishes the fullest written procedure, without number limits that we could see.

**For 24 boards, write the test and skip the elaborate fixture.** A cradle, clip leads, one known motor and a script are enough. By our guess a fixture pays only above roughly 100 boards.

**The maker's normal calibration is not a sufficient test.** By our arithmetic, one phase's current sensor can read 10% wrong and change the measured winding resistance by only 1.7%. Three short extra readings would show it.

**A pass does not prove a board will last.** Cracked capacitors can pass electrical tests and fail later. That has to be prevented in layout and board separation.

**This supports buying the drives.** The maker's first production batch lost about 20% of 40 boards at test. Our stop boards still need every step below, because nobody else will test them.

Terms:

- **Fixture or jig:** a holder that connects a board for testing.
- **Pogo pin:** a spring-loaded contact pressed onto a test pad.
- **End-of-line test:** the last test before a board ships.
- **Yield:** the share of boards that pass.
- **OTP:** chip memory that can be written once and never erased.
- **Golden motor:** one motor, already measured, used to test every board.

## What it would change in our design

These are proposals, not decisions.

**On any board we draw (stop boards first):**

1. Put a test pad on every supply rail, every output and the reset line. Put them all on one side. Keep at least 1.5 mm between pads (finding 2).
2. Keep ceramic capacitors away from board edges, and use soft-termination parts across the supply. Ask for routed board separation, not snapping (findings 3 and 5).
3. Leave a blank area for a label that can be read with the board mounted.

**If we ever copy a moteus,** add two programming steps that the maker's flash script does not do: the boot option and the identity (findings 8 and 9).

**For bought drives,** do a short incoming check: identity, calibration on the golden motor, three-angle current check, and reset lead. Keep the report file.

### Proposed test, in order

**This list is a proposal, not an approved procedure** ([status](../procedures/README.md)). Stop at the first failure. Steps 4 to 9 apply power, so they need the owner's go-ahead, a current-limited supply, a guarded motor and nobody near it.

| # | Step | Catches | Misses |
|---|---|---|---|
| 1 | Look with magnification: chip direction, bridges, capacitors near edges | Wrong or turned parts | Joints under chips, most cracks |
| 2 | Unpowered meter: supply to ground, each phase to both rails, debug pin 2 | Shorts, shorted transistor, wrong reset pin | Opens in signal wires |
| 3 | Write a serial number on the board and open its record | Mixed-up results | – |
| 4 | 12 V with a low current limit. Read every rail and the idle current | Bad regulator, turned part | Faults that need higher voltage |
| 5 | Program, read back, set boot option and identity, power-cycle | Bad processor joints, wrong file | Boot option, if you skip the power cycle |
| 6 | Raise to 24 V, then to a level above our highest expected voltage | Weak or cracked supply capacitors, some of them | Cracks that still insulate |
| 7 | Golden motor: calibrate, then read current at three angles | Open phase, bad driver, angle sensor, unequal current sensors | An error shared by all three phases |
| 8 | Known load or outside ammeter, and an outside voltmeter | Shared current error, voltage error | Behaviour at full current and heat |
| 9 | Stop functions: reset, stop wire, each brake switch alone | A stop that does not work | Behaviour under a real load |
| 10 | Print the label only after every step passes | Untested boards that look tested | – |

- **Step 6 level:** our simulated branch peak is 42.3 V ([STOPBOARD](../../topics/STOPBOARD.md), "All limits and times"). The maker lists 54 V as the x1's absolute maximum. About 45 V sits between them. This is our proposal, and the capacitors' own rating must be checked first.
- **Step 9 for the stop boards:** reuse the list in STOPBOARD, "Test at every start". Use dummy loads in place of drives and brakes.

### Time and whether a fixture pays

- Our cost page allows 20 minutes a board. 26 starts × 20 min = 520 min, or **8.7 h**.
- 26 comes from 24 ÷ 0.93 = 25.8, using that page's 93% yield.
- A one-minute fixture would need 26 min, so it saves about 8.2 h at most.
- A five-sided fixture took its maker custom boards, printed cams and repeated reprints. If ours took 40 h (our guess), it would pay after 40 h ÷ 19 min = about 126 boards. *Estimate, low confidence.*

### Programming and labelling 24 boards

1. **Connect one board at a time.** Every moteus starts as CAN number 1.
2. **First load needs the debug plug.** The maker's script writes three pieces: start table, bootloader and main program. Later updates can go over CAN.
3. **Use one saved program file for all 24.** Record its version and file hash.
4. **Record the chip's own 96-bit serial number.** The maker's tool prints it, and names each calibration report with it.
5. **Keep board and joint separate.** Print a permanent board number on the label. Put the joint name and CAN number on a second label, because boards get swapped.
6. **Suggested label:** board type and revision, board number, test date, program version, and a code holding the chip serial number.
7. **Change the CAN number last,** save it, power-cycle, and check that the board answers on the new number only.
8. **Save the settings file with the record.** The tool can dump and restore it.

## Findings

Code lines are from the pinned copies: moteus `dfd74db`, and ODrive as stored in `independent/commercial/vendor/`. "Page" means we read the web page through a summarising reader, not word for word.

### What the makers do

**1. The moteus maker has a real end-of-line test, but we found only its description.**

- *Value:* 2020: Raspberry Pi, programmer, CAN adapter, label printer, and pogo pins on the phase outputs. It checks the power stage and angle sensor. 2023 (n1): adds a 24 V supply, an mj5208 motor, every connector's power and ground pins, and extra signal pins.
- *Source:* maker's blog, [2020-05-04](https://blog-575.pages.dev/2020/05/04/programming-and-testing-moteus-controllers) and [2023-07-15](https://blog-575.pages.dev/2023/07/15/5-side-pcb-test-fixture), "Tests" and components. The [repository list](https://github.com/orgs/mjbots/repositories) shows 29 projects, none described as a fixture. A file-name search of the pinned moteus copy also found none.
- *Type:* maker's description. *Confidence:* high that it exists, medium that no files are public.
- *Affects:* [BUILDOPEN](../../topics/BUILDOPEN.md), [FORK](../../topics/FORK.md).

**2. Speed came from the fixture, and the first one wore out.**

- *Value:* about 60 s a test in 2022. 30 to 40 boards an hour with that fixture, more than 70 with the 2023 one. The 2020 pins were fixed to a circuit board, wore out quickly, and could not be replaced. Printed holders worked down to 1.5 mm pad spacing, near their limit.
- *Source:* [2022-07-25](https://blog-575.pages.dev/2022/07/25/updated-moteus-test-fixture); [2023-07-15](https://blog-575.pages.dev/2023/07/15/5-side-pcb-test-fixture).
- *Type:* maker's report. *Confidence:* high.
- *Affects:* pad layout of the stop boards, [STOPBOARD](../../topics/STOPBOARD.md).

**3. The first production batch lost about one board in five, at power-up.**

- *Value:* about 20% of 40 boards, so roughly 8. Sparks and smoke near a supply capacitor. Some failed at 24 V and a few more only at 38 V. About 100 earlier boards had not shown it.
- *Cause given:* ceramic capacitors cracked when the boards were separated from their panel. The maker replaced every capacitor near the edge with a soft-termination type, then tested at and slightly above maximum voltage.
- *Source:* [2020-05-15](https://blog-575.pages.dev/2020/05/15/more-mlcc-learning).
- *Type:* maker's report. *Confidence:* high on the event, medium on the exact share.
- *Affects:* BUILDOPEN yield. **A test at 24 V only would have passed some of these boards.**

**4. About 2% of later boards failed for noisy current readings.**

- *Value:* "2% or so". Swapping parts rarely fixed them.
- *Source:* [2023-07-24](https://blog-575.pages.dev/2023/07/24/stm32g4-adc-performance-part-2/).
- *Type:* maker's report, no data. *Confidence:* medium.
- *Affects:* step 7 needs a noise limit. The maker's limit is not published.

**5. Electrical tests do not reliably find cracked capacitors.**

- *Value:* most deliberately cracked parts would pass the usual over-voltage test. Their breakdown voltage stayed above twice the rating. A separate industry paper says no screening method exists once parts are on a board.
- *Conditions:* loose capacitors rated 6.3 to 100 V, not parts on a drive.
- *Source:* [NASA paper, 2013](https://nepp.nasa.gov/files/24723/2013_n241_Teverovsky_IMAPS_Paper.pdf), abstract and section IV; [Vishay-hosted paper, 2007](https://www.vishay.com/docs/49088/49088_technicalpaper.pdf), p. 1. Page 2 of that paper gives 5 mm from the board edge as a usual spacing.
- *Type:* measured (NASA); authors' statement (Vishay). *Confidence:* high.
- *Affects:* any claim that a passed board is sound.

**6. Analog Devices publishes the fullest procedure we found.**

- *Value:* about 14 minutes: 8 to set up the bench and 6 of software. Three tests: one-time setup of the motor chip, program load, and a system test that moves a motor. It needs a Raspberry Pi, a programmer, a CAN adapter and a motor. We saw no numeric limits.
- *Source:* [ADRD3161-01Z Production Testing](https://analogdevicesinc.github.io/system-level/solutions/reference-designs/adrd3161-01z/production-testing/).
- *Type:* maker's procedure. *Confidence:* high on steps, medium on missing limits, because results are shown as pictures.
- *Affects:* our 20-minute allowance looks reasonable.
- *Lesson:* its one-time step cannot be repeated. A second failure may mean only that the board was already set up.

**7. ODrive publishes test code, but for developing firmware.**

- *Value:* it checks calibration, CAN, sensors and closed-loop control on a rig. Accepted error is 20% on resistance and 50% on inductance. It also checks that calibration **fails** with no motor connected, which is worth copying.
- *Source:* `ODrive/docs/testing.rst`; `ODrive/tools/odrive/tests/calibration_test.py`, `TestMotorCalibration` and `TestDisconnectedMotorCalibration`.
- *Type:* code reading. *Confidence:* high.
- *Also:* for the newer Micro, search extracts of a [2025 update](https://www.crowdsupply.com/odrive-robotics/odrive-micro/updates/production-progress-testing-and-new-shipping-estimate) describe a pogo-pin jig at the factory and a results database. The page refused us. *Vendor claim, low confidence.*
- *Affects:* our script can borrow the structure. The limits are too wide for us.

### Programming traps in a copied moteus

**8. The maker's flash script does not set the boot option.**

- *Value:* a separate script clears one option bit, `nSWBOOT0`. Its comment says this makes the chip run our program whatever the level on pin PB8. If a fresh chip obeys that pin and it is high at reset, the factory loader starts instead.
- *On the x1:* the firmware uses PB8 to switch a pull-up. The drawing takes that net to two diodes and 2 kΩ resistors on the AUX1 connector. We saw no resistor to ground on that sheet, so the pin may float at reset.
- *Source:* `moteus/fw/program_option_bytes.sh`; `fw/flash.py`; `fw/moteus_controller.cc:403`; `hw/x1/aux1.kicad_sch`, D9, D10, R37, R38; [copy of ST's RM0440, flash chapter](https://docs.dirba.io/rm0440-stm32g4/03-embedded-flash-memory-flash-for-category-3-devices/), bit 26.
- *Type:* code and drawing reading. *Confidence:* high that the step is separate, low on the effect. **Unverified:** the level on PB8 at reset, and the state of a new chip. ST forum answers disagree about the option bit.
- *Affects:* BUILDOPEN and FORK. Neither lists this step.

**9. A home-made copy starts with no identity.**

- *Value:* the firmware reads a 128-bit identity from OTP at `0x1fff7000`. If that is blank, it uses a stored setting, which starts as all zeros. The maker prints this identity on its packaging.
- *Effect:* two fresh copies on one bus share CAN number 1 and the same zero identity. The tool cannot separate them, and stops with "not addressable".
- *Source:* `fw/uuid.cc`; `fw/uuid.h`; `mjlib/mjlib/multiplex/micro_server.h:83`; `lib/python/moteus/transport.py:779-828`; `moteus_tool.py`, `find_targets`; `docs/protocol/registers.md`, 0x150.
- *Type:* code reading, not run. *Confidence:* high for the zeros, medium for the tool's exact message.
- *Affects:* programming one at a time is required, not just tidy.
- *Choice:* store the identity as an ordinary setting first. OTP cannot be corrected.

**10. Practise one-time writes in ordinary memory first.**

- *Value:* ODrive's firmware keeps a false OTP block in RAM so the manufacturing script can be tried safely. Its comment says this avoids ruining chips in bulk.
- *Source:* `ODrive/Firmware/Board/v3/board.cpp:26-30` and `check_board_version`. ST's rule: once any bit in an 8-byte block is 0, that block cannot be written again (RM0440 copy, above).
- *Type:* code reading. *Confidence:* high.
- *Affects:* any use of OTP by us.

**11. The maker's tool already gives us most of a test record.**

- *Value:* each calibration saves a file named with the chip serial number and time. It holds resistance, inductance, motor constant, firmware version and identity. Updates over CAN are read back and compared.
- *Source:* `moteus_tool.py:1684-1722` and `write_flash`.
- *Type:* code reading. *Confidence:* high.
- *Affects:* no database is needed for 24 boards. One folder and one table will do.

### What calibration misses

**12. The firmware's own current-sensor check is loose.**

- *Value:* it averages 256 readings with the power stage off. It faults only if the zero is more than 200 counts from the middle.
- *By hand:* amps per count = 3.3 V ÷ (4096 × shunt × gain), with the default gain of 20.
  - x1, 0.5 mΩ: 3.3 ÷ (4096 × 0.0005 × 20) = 0.0806 A. Times 200 = **16.1 A**.
  - c1, 2 mΩ: 3.3 ÷ (4096 × 0.002 × 20) = 0.0201 A. Times 200 = **4.0 A**.
- *Meaning:* a zero that far off is subtracted and accepted. It costs measuring range, and may point to a bad joint.
- *Source:* `fw/bldc_servo.cc:57`, `:326`, `:1087-1114`; `fw/bldc_servo_structs.h:513`; `fw/drv8323.h:328`.
- *Type:* code reading and estimate. *Confidence:* high.
- *Affects:* our test should record the three zeros and flag outliers among the 24 boards.

**13. Calibration can hide one bad current sensor.**

- *Setup:* the tool measures resistance with the field at angle zero only. Phase A then carries I, and phases B and C each carry −I/2.
- *By hand:* let one sensor read high by a fraction e. The firmware combines them as x = (2a − b − c) ÷ 3.
  - Error on A: x = I(1 + 2e/3). For e = 10%, the reading is 6.7% high.
  - Error on B: x = I(1 + e/6). For e = 10%, the reading is **1.7% high**.
- *Fix:* read the current at 0, 1/3 and 2/3 of an electrical turn. One bad phase then makes two readings differ by e/2, or **5%** here. The console command `d pwm <angle> <volts>` already takes an angle.
- *Still hidden:* an error common to all three phases. If current reads 10% low, resistance looks 11% high, and real current is 11% above the order. A golden motor of known resistance can show it, but only if the voltage reading is right too.
- *Source:* `moteus_tool.py:2054-2160`; `fw/foc.h:104-111`; `fw/board_debug.cc:471-496`.
- *Type:* code reading and hand estimate, first order in e. *Confidence:* medium, nobody has run it.
- *Affects:* the torque estimate in every joint.

### How much 24 boards can tell us

**14. Twenty-four good boards do not prove a low failure rate.**

- *By hand:* if 24 of 24 pass, the 95% upper limit on the failure rate is 1 − 0.05^(1/24) = **11.7%**.
- *By hand:* with a true 2% fault, the chance of seeing it at all in 24 boards is 1 − 0.98^24 = **38%**.
- *Type:* arithmetic. *Confidence:* high, if faults are independent. A bad batch is not independent.
- *Affects:* any yield we quote from our own run.

**15. Very bad batches happen, and factory inspection does not always stop them.**

- *Value:* 6 of 100 boards fully worked in one FPGA motor-board order. The FPGA was misplaced on the other 94. The designer later found that his own solder-mask setting made good soldering nearly impossible.
- *Source:* [builder's log](https://hackaday.io/project/167173-custom-bldc-motor-board-using-fpga/log/174196-the-bad-batch).
- *Type:* user report. *Confidence:* medium.
- *Affects:* order and test a few boards before all 24.

**16. Skipping the jig has also worked.**

- *Value:* ODrive's founder built a pogo-pin rig in 2016, then did not use it on 30 v3.1 boards. He judged the assembly good and planned to replace dead ones. The design still had one serious fault, fixed by changing four capacitors.
- *Source:* [box of boards](https://hackaday.io/project/11583/log/52175); [progress update](https://hackaday.io/project/11583-odrive-high-performance-motor-control/log/54680-progress-update).
- *Type:* maker's report. *Confidence:* medium.
- *Affects:* evidence against spending on a fixture. It does not support skipping tests on a joint that can fall.
- *Useful idea:* his [test plan](https://hackaday.io/project/11583/log/44133) used a high-resistance motor, so a fault heats it slowly.

**17. Three habits from other makers are worth copying.**

- Give a serial number only after a pass, and design the tester so that nobody has to interpret a light ([Exclave](https://www.bunniestudios.com/blog/2018/exclave-hardware-testing-in-mass-production-made-easier/)). We open the record earlier, but print the label last.
- Put a test wherever the factory did work, above all at solder joints ([Bitcraze](https://www.bitcraze.io/?p=8378)).
- Write a named result after each step. TinyG takes 1 to 2 minutes a board this way, with four motors and limits of 500 to 800 mA ([TinyG](https://github.com/synthetos/TinyG/wiki/TinyGv8-Production-Test-Instructions-for-Revision-2-Tester)).
- *Type:* makers' advice. *Confidence:* medium.
- *Affects:* the test script and record.

## Contradictions with our pages

| Page and line | It says | The source says | Suggested change |
|---|---|---|---|
| `topics/BUILDOPEN.md:23` | 93% of boards work, "all to plan" | The maker's own first production batch: about 80% (finding 3) | Keep the range, which reaches 74%. Add that 93% is not a first-batch figure |
| `topics/BUILDOPEN.md:135` | mjbots runs every board on a fixture with a motor | A motor is confirmed for the n1 fixture. The 2020 page names the power stage and angle sensor. We found no x1 or c1 fixture page | Say "describes a fixture with a motor for the n1" |
| `topics/BUILDOPEN.md:135` | You need a programmer, supply, motor and written test | Also a boot-option step and an identity (findings 8, 9) | Add both |
| `EVIDENCE-DRIVES.md:35` | About 2% failed "before that firmware" | The post does not say the new firmware lowered the 2% | Say the effect on yield is not reported |
| `topics/FORK.md:212` | The fixture and procedure are missing from the maker's files | Agrees with our search | None |

## What remains unknown

- The maker's pass limits, above all for current noise.
- Whether bought x1 and c1 boards get the same coverage as the n1.
- Whether the 2% fell after 2023.
- Yield of any home-ordered moteus copy. We found no published count.
- The level on PB8 at reset on each board.
- Voltage rating of the supply capacitors, needed before choosing the step 6 voltage.
- Test limits for our stop boards, which do not exist yet.
- How we searched: web searches for moteus, ODrive, VESC, SimpleFOC, Tinymovr, Cheap FOCer and ODRI with production test, jig, fixture and yield. The maker's fixture tag page and repository list. File names in the pinned copies.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**Card 1: three-angle current check**

| | |
|---|---|
| Question | Does reading current at three angles expose one bad current sensor? |
| Why | Calibration can hide a 10% error (finding 13) |
| Method | In the existing emulator or simulator, scale one phase reading by 1.10. Run the resistance step at 0, 1/3 and 2/3 of an electrical turn |
| Expected by hand | Phase B wrong: 1.7% high at angle zero, 6.7% high at one other angle. Largest difference 5% |
| Would change our minds | A difference under 2%, or normal spread between angles above 3% |
| Load, priority | Light, high |

**Card 2: two blank copies on one bus**

| | |
|---|---|
| Question | What does the tool do with two boards that share number 1 and a zero identity? |
| Why | Decides whether 24 boards can ever be programmed together |
| Method | Feed the tool's discovery code two identical replies in a unit test |
| Expected by hand | At least one gets no address, and the tool stops |
| Would change our minds | Both boards get separate addresses |
| Load, priority | Light, medium |

**Card 3: PB8 at reset**

| | |
|---|---|
| Question | Is PB8 high at reset on the x1 and c1? |
| Why | A fresh copy might never start our program (finding 8) |
| Method | Finish tracing PB8 across all sheets of both drawings, then read the boot table in ST's own RM0440 |
| Expected | x1: probably floating, from one sheet. c1: no prediction |
| Would change our minds | PB8 firmly low: the option step becomes a precaution |
| Load, priority | Light, low unless we copy |

**Card 4: incoming check of bought drives**

| | |
|---|---|
| Question | How much do new, bought drives differ on one golden motor? |
| Why | Gives real limits for our test, and finds a bad board before it is in a joint |
| Method | Same motor, supply and temperature. Record three zeros, noise, resistance at three angles, motor constant, idle current and reset lead. Repeat one board five times |
| Expected by hand | Good boards within 3% of each other in resistance (our guess). Copper adds about 0.4% per °C (textbook value), so 5 °C adds 2% |
| Would change our minds | Spread above 5% on the maker's tested boards: calibrate each board against an outside meter |
| Load, priority | Hardware, high once drives are bought. Needs the owner's go-ahead |

## Sources opened

**Read directly**

- moteus at `dfd74db`: `fw/flash.py`, `fw/program_option_bytes.sh`, `fw/uuid.*`, parts of `fw/moteus_hw.cc`, `fw/moteus_controller.cc`, `fw/bldc_servo.cc`, `fw/drv8323.*`, `fw/foc.h`, `fw/board_debug.cc`, `moteus_tool.py`, `transport.py`, `device_info.py`, `utils/firmware_validate.py`, `RELEASING.md`, `docs/reference/firmware.md`, `docs/reference/hardware.md`, `docs/protocol/registers.md`.
- mjlib: `micro_server.h`. ODrive: `testing.rst`, `calibration_test.py`, `board.cpp`, one test-rig file.
- NASA paper: abstract, screening section, conclusion. Vishay-hosted paper: pages 1 to 3.
- Project pages: BUILDOPEN, the drive verdict, parts of FORK, OPEN-HARDWARE, STOPBOARD and EVIDENCE-DRIVES.

**Read through a summarising reader**

- Maker's blog (`blog-575.pages.dev`, the address our search returned): posts of 2020-03-03, 2020-05-04, 2020-05-15, 2021-01-14, 2022-07-25, 2023-01-30, 2023-07-14, 2023-07-15, 2023-07-24, 2025-06-03 and 2026-06-18, plus tag pages. The 2025 post says the torque rig validates new firmware and products, not each board. A tag page extract of the 2021-05-26 label post says fixtures send label pictures to a small print server.
- Analog Devices production test. TinyG test. Bitcraze, 2014 and later post. Exclave. Three ODrive project logs. The FPGA motor-board log.
- [MP2 ESC assembly test](https://github.com/badgineer/MP2-ESC/blob/main/docs/PCB_ASSEMBLY_TESTING.md): continuity, resistance and power-up order. Its values are in pictures we could not read.
- [Upkie electronics test](https://upkie.github.io/upkie/electronics-testing.html): a robot builder's check of bought moteus drives. It sets CAN numbers one drive at a time, then tests each by console.
- General jig projects: [Hubble](https://github.com/wntrblm/Hubble), a reusable open controller, and [UMMTJ](https://github.com/vamatis/UMMTJ/wiki), which calls itself very early. Neither is needed for 24 boards.
- An unofficial copy of ST's RM0440, flash chapter. Check ST's own file before writing OTP.

**Could not open**

- Both ODrive Micro factory updates: refused (403). Only search extracts were seen.
- SparkFun's quality-control tutorial: refused (403).
- An Analog Devices production guide copy: not found (404).
- The maker's fixture videos and photos were not viewed.
