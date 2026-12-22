"""Hand-entered market table. Each cell is 'value || source || quote'.

source: an id in receipts.json / receipts-manual.json (the quote must occur in our stored copy),
        or a key in web_sources.tsv (no stored copy, so no quote can be checked),
        or "trace:BOARD", a board in ../studies/schematics/boards.json or by_eye.json (no quote; check.py compares the pin).
A column that is not listed is unknown: we looked and did not find it, or did not reach the page.
"""
C = "price1 price_volume voltage current sense rates latency encoders bus firmware hw_disable timeout logging".split()
I = []
def add(group, name, note="", cert=None, **c): I.append(dict(group=group, name=name, note=note, cert=cert, cells=c))
# cert: (certificate number, valid until, receipt of the certificate, words in it, receipt of its revision list, words in it)
D="drive with hardware torque-off"; O="drive without a documented hardware torque-off"; E_="evaluation or module"; A="actuator"; M="companion"; S="sensing"; P="power and safety"; F="fleet link"

# ---------- drives with STO
nsto="Safe Torque Off (non-isolated)"
add(D,"Novanta Everest NET (EVS-NET)", "Certified, SIL 3 / PL e, hardware version B only. The product page still says pending. CORE version (SPI only) USD 616.56. XCR version (wired connectors) USD 797.90, STO under 6.3 ms",
 cert=("01/205/5974.00/24","2029-09-26","nov-cert-evs","EVEREST S Series","nov-rev-evs","EVS-NET Everest S NET Safe Torque OFF B"),
 price1="USD 645.22 each, 1-9 || nov-price-eve || $645.22", voltage="8-80 V DC, 85 V for 100 ms || nov-evs-desc || 85 VDC (peak 100 ms)",
 current="45 A continuous at 48 V, 20 kHz, case below 60 C. 60 A for 1 s, case below 35 C. Crest values, so 31.8 and 42.4 A rms || nov-evs-desc || In order to get 60 A, case temperature should be kept below 35 ºC.",
 sense="3 phase shunts, 16-bit, +/-2 % of full scale. 0.570 mA per count on the lowest range. Noise unknown || nov-evs-desc || 0.570 mA/count",
 rates="Current loop to 50 kHz, servo loops 25 kHz, PWM 10-100 kHz || nov-evs-desc || Up to 50 kHz current loop, 25 kHz servo loops",
 latency="STO reaction under 4.8 ms. Current-loop bandwidth unknown || nov-evs-sto || t < 4.8 ms",
 encoders="Two absolute and two incremental. 2x +/-3.3 V 16-bit inputs for load cells or torque sensors, torque loop closed by the master || nov-evs-desc || Can be read by the Master to close a torque loop",
 bus="EtherCAT or CANopen || nov-price-eve || EtherCAT / CANopen",
 hw_disable="Yes. Pins 33 (STO1) and 34 (STO2). Either low removes the power stage || nov-evs-pin || Safe Torque Off input 1 (non-isolated)")
add(D,"Novanta Capitan NET","Certified, SIL 3 / PL e, according to its manual. We have not opened the certificate. CORE version (SPI only) USD 427.53",
 price1="USD 577.10 each, 1-9 || nov-price-cap || $577.10", voltage="5-60 V DC || nov-cap-desc || 60 VDC (continuous)",
 current="10 A continuous at 48 V, 50 kHz, case below 85 C. 20 A for 1 s, case below 60 C. Crest, so 7.1 and 14.1 A rms || nov-cap-desc || In order to get 20 A, case temperature should be kept below 60 ºC.",
 sense="3 phase shunts, 16-bit, +/-2 % of full scale, 1.007 mA per count || nov-cap-desc || 1.007 mA/count",
 rates="Current loop to 50 kHz, servo loops 25 kHz, PWM 20-200 kHz || nov-cap-desc || 20 kHz ~ 200 kHz PWM frequency",
 latency="STO reaction under 5.1 ms || nov-cap-sto || t < 5.1 ms", bus="EtherCAT or CANopen || nov-cap-desc || EtherCAT",
 hw_disable="Yes. Pins 33 (STO1) and 34 (STO2) || nov-cap-pin || Safe Torque Off input 1 (non-isolated)")
add(D,"Novanta Denali NET","Certified, SIL 3 / PL e, hardware version E only. The safety page still says pending",
 cert=("01/205/5976.00/24","2029-09-26","nov-cert-den","Denali Series","nov-rev-den","DEN-NET-XX Denali NET Safe Torque OFF E"),
 price1="USD 479.33 each, 1-9 || nov-price-den || $479.33", voltage="5-60 V DC || nov-den-desc || 60 VDC",
 current="5 A continuous at 48 V. 10 A for 1 s. Crest || nov-den-desc || 10 A @ 1 sec",
 sense="3 phase shunts, 16-bit, +/-2 % of full scale, 0.505 mA per count || nov-den-desc || 0.505 mA/counts",
 rates="Current loop to 50 kHz, servo loops 25 kHz, PWM 20-200 kHz || nov-den-desc || Up to 50 kHz current loop, 25 kHz servo loops",
 latency="STO reaction 9.5 ms or less || nov-den-sto || tSF ≤ 9.5 ms",
 hw_disable="Yes. Inputs STOA and STOB || nov-den-pin || Safe Torque Off input A (non-isolated)")
add(D,"Synapticon SOMANET Circulo 7 / 9","Ring drive built around the joint. Price needs a quote on the live page",
 price1="About EUR 485 to 758 depending on options. Live page shows only a quote button || syncat",
 voltage="48 V class, up to 60 V || syn-circ || up to 60 V and 60 A_rms",
 current="Circulo 7: 8 A rms continuous, 24 A rms peak. Circulo 9: 20 and 60 A rms, so 84.9 A crest peak. Peak time not captured || synsafe",
 sense="Safe current measurement tolerance +/-5 % || synmot", latency="STO reaction 10 ms || synsafe",
 encoders="Up to two built-in absolute encoders, plus BiSS-C / SSI inputs || syn-circ || up to two integrated absolute en",
 bus="EtherCAT CiA 402, up to 4 kHz || syn-circ || up to 4 kHz",
 hw_disable="Yes. Safe torque-off and safe brake control inputs, SIL 3 / PL e || synsafe")
add(D,"Nanotec N6-2-2-1-S","Cheapest drive with hardware STO and a public price in this survey, and the slowest published reaction",
 price1="EUR 316.00 || nt-n6can || \"price\":\"316.00\"", voltage="12-57.6 V DC || nt-n6can || 57.6 VDC",
 current="6 A rms rated, 18 A rms peak (8.5 and 25.5 A crest). Peak time not captured || nt-n6can || 18 A",
 latency="STO takes up to 50 ms to act and 100 ms to release || nt-sto || max. 50 ms for tSTO_ON", encoders="Hall, quadrature, SSI || nt-n6can || Hall, QEI, SSI", bus="CANopen. Modbus versions sold separately || nt-n6can || CANopen",
 hw_disable="Yes. Connector X3 pins 1 (STOA_IN) and 5 (STOB_IN), 15-30 V high. SIL 3 / PL e || nt-sto || STO channel B, gate driver switch")
add(D,"maxon EPOS4 Module 60/20 STO (894249)","The plain 60/20 (833716) has no STO. maxon pages disagree about some 60/20 part numbers",
 price1="EUR 453.78 (1-4) || mx6020", price_volume="EUR 424.72 (5-19), 392.83 (20-49) || mx6020", voltage="10-60 V nominal, 9-72 V limits || mx-features || 9 VDC / 72 VDC",
 current="20 A continuous, 40 A for under 15 s. Rms or crest not stated in the chart || mx-features || 20 A / 40 A (<15 s)",
 rates="PWM 50 kHz, current loop 25 kHz, speed and position 2.5 kHz || mx-features || Sampling rate PI current controller", encoders="Two sensors, dual loop, SSI || mx-features || SSI absolute encoder (configurable)",
 hw_disable="Yes, listed as certified || mx-features || (certified)")
add(D,"maxon EPOS4 Module 50/15 (504383)","Micro 24/1.5 and 24/5 versions have no STO",
 price1="EUR 476.41 (1-4) || mx5015", price_volume="EUR 419.36 (5-19), 360.41 (20-49) || mx5015", voltage="10-50 V nominal, 8-56 V limits || mx-features || 8 VDC / 56 VDC",
 current="15 A continuous, 30 A for under 60 s. Rms or crest not stated || mx-features || 15 A / 30 A (<60 s)", rates="PWM 50 kHz, current loop 25 kHz, speed and position 2.5 kHz || mx-features || Pulse width modulation frequency",
 hw_disable="Two isolated inputs, 4.5-30 V. Marked not certified || mx-features || (not certified)")
add(D,"Technosoft iPOS4808 BX-CAT-STO","Price by quote",
 current="8 A continuous (5.67 A rms), 20 A for 2.5 s. Crest || tech-4808sto || for PMSM motors with FOC sinusoidal control (sinusoidal effective value)", sense="+/-4 % typical, +/-8 % maximum of full scale || tech-4808sto || Current measurement accuracy (FS = Full Scale)",
 rates="PWM to 100 kHz. At 48 V and 100 kHz: absolute minimum motor inductance 8 uH phase to phase, 60 uH recommended || tech-4808sto || PWM switching frequency up to 100kHz", latency="Fault reaction 30 ms || tech-4808sto || Fault reaction time",
 bus="EtherCAT || tech-4808sto || iPOS4808 BX-CAT", hw_disable="Yes. STO1+/- and STO2+/-, 18-36 V high. SIL 3 / PL e || tech-4808sto || Safe Torque OFF (STO1+; STO1-; STO2+; STO2-)", logging="Real-time data can be stored in on-board memory || tech-4808sto || to save real-time data acquisitions")
add(D,"Technosoft iPOS4850 BX-CAT-STO","Price by quote",
 current="45 A rms continuous (64 A crest) on a heatsink held below 75 C. 64 A rms (90 A crest) for up to 13 s || tech-4850 || Nominal: 45 / 35.4ARMS (64 / 50A sinusoidal amplitude)", rates="PWM to 100 kHz || tech-4850 || PWM switching frequency up to 100kHz", bus="EtherCAT || tech-4850 || iPOS4850 BX-CAT-STO",
 hw_disable="STO version sold. STO1+/- and STO2+/- || tech-4850 || Safe Torque OFF (STO1+; STO1-; STO2+; STO2-) for “–STO” executions")
add(D,"AMC FlexPro FE060-25-EM","Price not public",
 voltage="10-55 V DC || amc-fe06025 || 10 – 55", current="25 A continuous, 50 A (35.3 A rms) for 2 s || amc-fe06025 || 50 (35.3)", rates="20 kHz PWM, 50 us current loop, 100 us speed and position || amc-fe06025 || Current Loop Sample Time",
 latency="Motor inductance at least 150 uH line to line at 48 V, 75 uH at 24 V || amc-fe06025 || 150 (@ 48VDC supply)", encoders="BiSS-C or EnDat 2.2 plus a second incremental || amc-fe06025 || Auxiliary Incremental Encoder", bus="EtherCAT || amc-fe06025 || EtherCAT",
 hw_disable="Yes. Terminals T1 (STO-1), T2 (return), T3 (STO-2), 5 V. PL e / SIL 3 || amc-fe06025 || STO-1 INPUT")
add(D,"Copley Nano NES-090-70","Price not public. Rating needs soldering to a mounting board",
 voltage="9-90 V DC || cop-nes-ds || +9 to +90", current="35 A DC continuous (24.8 A rms), 70 A DC (49.5 A rms) for 1 s || cop-nes-ds || *70 (49.5)", rates="16 kHz PWM and current loop, 4 kHz speed and position || cop-nes-ds || 16 kHz (62.5 µs)", latency="Current loop bandwidth 2.5 kHz typical || cop-nes-ds || 2.5 kHz typical", bus="EtherCAT || cop-nano || EtherCAT",
 hw_disable="Yes. Connector J2. Either input at 0.8 V or less stops PWM. Cannot be overridden by firmware || cop-nes-ds || STO Active. Drive cannot be enabled to produce torque")
add(D,"Elmo Gold / Platinum Twitter","Price not public",
 current="Gold 25/100: 17.7 A rms continuous, peak twice that || elmo-gtwi || 17.7", bus="EtherCAT, CANopen || elmo-gtwi || EtherCAT", hw_disable="Yes. Platinum option with hardware-only STO, SIL 3 / PL e / Cat 3. Pin not checked || elmo-ptwi || Hardware STO only (SIL3,Ple,CAT3)")

# ---------- open / low cost drives
add(O,"mjbots moteus-r4.11","c1, n1 and x1 are in COMMERCIAL.md",
 price1="USD 94 || mjr4", price_volume="USD 86 (10-99), 78 (100+) || mjr4", voltage="10-44 V || mj-hw || 44V (<= 10S)", current="100 A peak output. 12 A continuous bare, 32 A with thermal management (index only). Peak time not stated || mj-hw || 100A",
 rates="30 kHz PWM default. 900 W to 30 V, falling to 400 W at 38 V || mj-hw || <= 30V 900W", bus="CAN FD 1/5 Mbit/s, over 1 kHz possible || mj-can || possible to operate at over 1kHz", firmware="Apache 2.0 || lic-moteus || Apache License", hw_disable="Reset line on pin 2 of the debug connector. Holding it low should turn all six transistors off in about 18 us (estimate, untested, not certified). No STO or enable pin || trace:moteus r4.11", timeout="Yes, servo.default_timeout_s || mj-conf || watchdog timeout")
add(O,"mjbots moteus-r5","New November 2026",
 price1="USD 89 || mjr5", price_volume="USD 79 (10-99), 69 (100+) || mjr5", voltage="10-34 V || mj-hw || 34V (<= 8S)", current="100 A peak output. 15 A continuous bare, 42 A with thermal management (index only) || mj-hw || 100A", rates="20 kHz PWM default. 600 W to 26 V, falling to 200 W at 32 V || mj-hw || <= 26V 600W",
 bus="CAN FD 1/5 Mbit/s || mj-can || 5Mbit data bitrate", hw_disable="Reset line on pin 2 of the debug connector. Holding it low should turn all six transistors off in about 18 us (estimate, untested, not certified). No STO or enable pin || trace:moteus r5 (repository head)", timeout="Yes, servo.default_timeout_s || mj-conf || watchdog timeout")
add(O,"Tinymovr R5 / M5","Shop mostly sold out",
 price1="R5.4 USD 101, M5.2 USD 101 || tmshop", latency="Accepted motors: R5 5 uH to 1 mH, M5 10 uH to 10 mH || tm-guide || 5e-6 to 1e-3", encoders="On-board magnetic, plus external SPI sensor. A second sensor needs a compatible geared pair || tm-sens || it is not a general substitute for a second", bus="CAN || tm-idx || CAN", timeout="Yes, watchdog.timeout || tm-ref || The watchdog timeout period")
add(O,"SOLO Pico 16A","Larger SOLO Uno EUR 209-239, Mega EUR 539",
 price1="EUR 89 || solo", voltage="8-58 V || solopico", current="11.5 A rms continuous || solopico", sense="8 mA resolution || solopico", rates="Current loop every 7 us, PWM 8-80 kHz || solopico", encoders="One incremental plus Hall || solopico", bus="CANopen, not isolated || solopico", hw_disable="None mentioned || solopico")
add(O,"VESC 6/75, VESC 75/300 (TRAMPA)","MkVI is in COMMERCIAL.md", price1="6/75 GBP 210-215, 75/300 GBP 300 before tax || v675", price_volume="75/300 GBP 275 at 10 || v300")
add(O,"Holybro Mini FOC ESC (VESC 6 based)","No CAN port in the listing", price1="USD 140.99 || holy", current="20 A continuous, 40 A burst. Convention not stated || holy")
add(O,"Makerbase VESC MINI V6.7 Pro","", price1="USD 92 || mks")
add(O,"maxon ESCON2 Micro 60/5 (809631)","", price1="EUR 234.84 (1-4) || mxesc", price_volume="EUR 206.73 (5-19), 177.68 (20-49) || mxesc", current="5 A continuous, 15 A for 4 s. Convention not stated || mxesc", rates="50 kHz PWM and current loop, 10 kHz speed and position || mxesc", encoders="SSI, BiSS-C || mxesc", bus="CANopen || mxesc", hw_disable="None mentioned || mxesc")
add(O,"ODrive S1 / Pro ENABLE pin","Correction in detail to COMMERCIAL.md, which does not discuss this pin", hw_disable="Not independent. The maker says it is not an emergency stop and cannot abort calibration || od-enable || The ENABLE input is not intended as an E-Stop", timeout="Yes, axis.config.enable_watchdog || od-can || to disable the motor when CAN communication is disrupted")

# ---------- evaluation / module
add(E_,"ST B-G431B-ESC1","", price1="EUR 16.27 || bgprice", current="40 A peak, tested in propeller airflow. No continuous rating, convention not stated || bg431 || maximum peak current tested with a propeller", bus="CAN, UART, PWM || bg431 || UART, PWM, and CAN are available on-board", encoders="Hall or encoder || bg431 || Support for motor sensors (Hall or encoder)", hw_disable="No connector pin. Reset is reachable by soldering one wire, about 60 us (estimate, untested) || trace:ST B-G431B-ESC1 (MB1419 C-01)", firmware="ST reference firmware || bg431 || ST MC Workbench")
add(E_,"ST EVSPIN32G4","Price not reached", current="20 A rms continuous, 35 A peak with heatsink || st-evg4 || Maximum output current with heatsink", hw_disable="Not found. The gate-driver wake line is tied to processor pin PE7 inside the chip || st-g4ds || PE7 WAKE Push-pull output")
add(E_,"TI DRV8353RS-EVM","Bench board, not a robot part. Needs a separate controller board",
 price1="USD 140.00 || drvprice", voltage="9-95 V || ti-8353evm || 9- to 95-V operation", current="15 A continuous, 20 A peak. Convention not stated || ti-8353evm || 15 A continuous / 20 A peak H-bridge output current", sense="3 low-side shunts || ti-8353evm || Three individual, internal low-side current shunt amplifiers",
 hw_disable="Reachable. ENABLE is on header pin 10, low puts the gate driver to sleep. Not a certified function || ti-8353ug || Logic low to enter a low-power sleep mode")
add(E_,"SimpleFOCMini v1.1 (DRV8313)","Owner-made board, about EUR 5 to produce",
 current="2.5 A per phase, 8-35 V || sf-minidoc || 2.5", hw_disable="Reachable. The ENABLE pin on the header turns off the output stages || ti-8313ds || Logic high enables the 1/2-H bridge channel", firmware="Open, MIT || sf-minidoc || MIT")
add(E_,"ADI-Trinamic TMC9660-3PH-EVKIT","Data sheet not reachable, so DRV_EN behaviour is unverified", price1="MYR 875.30 || tmcev", voltage="8-70 V || tmc9660", current="10 A rms, 20 A peak || tmcev", bus="SPI, UART || tmcev")

# ---------- actuators
add(A,"Damiao DM-J4310-2EC","", price1="USD 120 || seeed-dm4310 || USD$120.00", current="2.5 A rated, 7.5 A peak, 24 V, 3 N·m rated and 7 N·m peak. Convention not stated || seeed-dm4310 || 7.5A", encoders="Two, 14-bit, one on the output || seeed-dm4310 || Number of Encoders", bus="CAN 1 Mbit/s || seeed-dm4310 || CAN@1Mbps", timeout="Yes, leaves enable mode || seeed-dm4310 || if no CAN command is received within the set period")
add(A,"Damiao DM-J4340P","", price1="USD 175 || seeed-dm4340 || USD$175.00", current="2.5 A rated, 8 A peak, 24 V, 9 N·m rated and 27 N·m peak || seeed-dm4340 || 27NM", encoders="Two, 14-bit || seeed-dm4340 || Number of Encoders", bus="CAN 1 Mbit/s || seeed-dm4340 || CAN@1Mbps", timeout="Yes, leaves enable mode || seeed-dm4340 || if no CAN command is received within the set period")
add(A,"RobStride 01","One encoder", price1="USD 130 || seeed-rs01 || USD$130.00", encoders="One, 14-bit || seeed-rs01 || 14-bit Absolute Magnetic Encoder x 1")
add(A,"RobStride 00","Price not captured", current="4.7 A crest rated, 15.5 A crest maximum || rs00-man || 15.5Apk", timeout="CAN_TIMEOUT. 0 disables it || rs00-man || When the value of CAN_TIMEOUT is 0, this function is disabled", hw_disable="None. The manual warns that an emergency stop can cause a voltage surge || rs00-man || Risk of Voltage Surge")
add(A,"CubeMars AK series","Series page claims dual encoders, but the AK60-6 V1.1 page lists one. Check each model", price1="USD 99.9 to 989.9 across the series || cube-ak || $889.9 ~ $989.9", encoders="AK60-6 V1.1: one || cube-ak60 || Number of encoder")
add(A,"MyActuator RMD-X V4","Reseller prices. The upper price is from RobotShop, the link is OpenELab", price1="USD 512.99 to 741.84 || mypage", encoders="Two absolute || mypage", bus="CAN and EtherCAT || mypage")
add(A,"Encos EC-A4310-P2-36","Reseller price", price1="USD 699 || encos", encoders="Two || encos", bus="CAN, CAN FD || encos")
add(A,"Unitree GO-M8010-6","", price1="USD 369 || unishop", encoders="Rotor only || uniman", bus="RS-485, 4 Mbit/s || uniman", hw_disable="None mentioned || uniman")
add(A,"Dynamixel XM430-W350","Price not captured", sense="2.69 mA per unit || dxl-xm430 || about 2.69[mA]", encoders="4096 per turn || dxl-xm430 || 4096 [pulse/rev]", bus="TTL or RS-485, to 4.5 Mbit/s || dxl-xm430 || 4.5 [Mbps]", timeout="Bus Watchdog, 20 ms steps || dxl-xm430 || Unit: 20 [msec]")
add(A,"Feetech / Waveshare ST3215","", price1="USD 16.99 to 21.99 || wsprice", current="2.7 A locked rotor, 6-12.6 V || ws-st3215 || Locked-rotor Current: 2.7 A", encoders="4096 per turn || ws-st3215 || 360°/4096")

# ---------- companions
add(M,"Teensy 4.1","", price1="USD 31.50 || teensy-sf || $31.50", price_volume="USD 28.49 (25+), 26.49 (100+) || teensy-sf || $26.49", rates="600 MHz processor || pjrc-t41 || ARM Cortex-M7 at 600 MHz", bus="3 CAN, one with CAN FD. 100 Mbit Ethernet, no EtherCAT device hardware found || pjrc-t41 || 3 CAN Bus (1 with CAN FD)", sense="18 analog inputs, up to 12 bits || pjrc-t41 || 18 analog input pins")
add(M,"ST NUCLEO-G474RE / NUCLEO-H723ZG","CAN FD and ADC details not read by us", price1="USD 15.56 / USD 29.57 || g474")
add(M,"Sipeed Tang Nano 20K","Price not captured from the maker", rates="20,736 logic cells || sipeed-nano20k || 20736 LUT4 logic cells", bus="No CAN interface found on the page || sipeed-nano20k || ABSENT:\\bCAN\\b")
add(M,"Sipeed Tang Primer 25K","Price not captured from the maker", rates="23,040 logic cells || sipeed-p25k || 23040")
add(M,"ULX3S 85F (Lattice ECP5)","", price1="USD 235 || ulx3s", firmware="Open hardware || ulx3s")
add(M,"Espressif ESP32-P4 (chip)","TWAI is Espressif's CAN peripheral", rates="Two cores to 400 MHz || esp-p4 || 400 MHz", bus="TWAI, Ethernet || esp-p4 || TWAI")

# ---------- sensing
add(S,"Adafruit NAU7802 board","Data sheet not reachable", price1="USD 5.95 || ada-nau7802 || itemprop=\"price\" content=\"5.95", sense="24-bit, I2C || ada-nau7802 || 24-Bit ADC")
add(S,"Adafruit HX711 board","Out of stock on the access date", price1="USD 9.95 || ada-hx711 || itemprop=\"price\" content=\"9.95", rates="10 or 80 samples/s, too slow for local force control || ada-hx711 || Selectable 10SPS or 80SPS output data rate")
add(S,"TI ADS1220 (chip)","Shorted-input noise, 0.75 s average, single device", rates="Up to 2000 samples/s || ti-ads1220 || Programmable data rates: Up to 2kSPS", sense="0.70 uV rms at 1000 samples/s and gain 128 || ti-ads1220 || 0.70 (4.01)")
add(S,"TI ADS131M04 (EVM)","", price1="USD 328.11 for the EVM || adsprice", rates="Four channels sampled together, to 64k samples/s || ti-ads131m04 || Programmable data rate up to 64 kSPS", sense="5.35 uV rms at gain 1, 4k samples/s || ti-ads131m04 || 5.35")
add(S,"TI AMC1306 isolated modulator (EVM)","Needs a digital filter in an FPGA or processor", price1="USD 59.99 for the EVM || amcprice", sense="+/-50 mV or +/-250 mV. Offset 50 or 100 uV maximum || ti-amc1306 || Offset error: ±50µV or ±100µV (max)", rates="Clock 5-21 MHz || ti-amc1306 || 5MHz to 21MHz")
add(S,"TI INA240 in-line phase amplifier (EVM)","", price1="USD 34.38 for the EVM || inaprice", sense="Offset 25 uV and gain 0.20 % maximum || ti-ina240ds || Gain Error: 0.20% (Maximum)", rates="400 kHz bandwidth, 9.6 us settling || ti-ina240ds || All gains, –3-dB bandwidth", voltage="-4 to 80 V common mode || ti-ina240ds || –4 V to 80 V")
add(S,"Pololu current sensor carriers","Hall and TMR types. Accuracy depends on type", price1="USD 4.15 to 14.95 || po-acs || $14.95", sense="+/-20 A to over +/-65 A ranges || po-acs || ±20 A / 66 mV/A", rates="30 kHz to 10 MHz bandwidth by type || po-acs || 10 MHz")
add(S,"OMEGA TQM202 reaction torque sensor","28 N·m. TQM201, 5.6 N·m, USD 1,274.61", price1="USD 1262.77 (1-9) || tqm")
add(S,"RLS AksIM-2 ring encoder","Price needs the configurator", encoders="Off-axis absolute, up to 20 bits || rls")

# ---------- power and safety
add(P,"TI TPS48111Q1EVM (electronic high-side switch)","Cuts the supply only. Not a certified safety function", price1="USD 183.75 || ti-48111evm || data-price=\"183.75\"", voltage="3.5-80 V, 100 V absolute || ti-4811ds || 3.5V to 80V input range (100V absolute maximum)", current="Overcurrent set from 5 to 50 A || ti-48111ug || 5-A to 50-A adjustable overcurrent protection", latency="Gate turn-off starts within 1 us of INP falling, 47 nF load || ti-4811ds || INP Turn OFF propagation Delay")
add(P,"mjbots mjpower-ss","Precharge and soft switch, no monitoring. Price from the 2024 launch post", price1="USD 84 || mjpss", voltage="10-54 V || mj-powerss || 10-54V")
add(P,"Pololu 33 V 4.10 ohm 15 W shunt regulator","33 V only, so for 8 cells or fewer", price1="USD 15.98 || po-3777 || 15.98", price_volume="USD 14.70 (5+) || po-3777 || 14.70")
add(P,"maxon DSR 50/5 (309687)","Threshold 27 or 56 V", price1="EUR 145.15 (1-4) || mxdsr", price_volume="EUR 127.26 at the third tier || mxdsr", voltage="12-50 V || mxdsr")
add(P,"Altran ALEV100 contactor","Price not captured", voltage="12-900 V DC || alev || 12-900 VDC", current="100 A DC || alev || 100A", latency="Release within 10 ms || alev || 10ms, Max.")
add(P,"Pilz PNOZ s3 safety relay","PL e", latency="10 ms typical, 20 ms maximum on an emergency stop || pnoz")

# ---------- links
add(F,"mjbots pi3hat r4.5","", price1="USD 149 || mjhat", bus="5 CAN FD ports on a Raspberry Pi || mjhat")
add(F,"mjbots mjcanfd-usb-1x","Replaces the fdcanusb (USD 89, sold out)", price1="USD 39 || mjcan", bus="1 CAN FD port, USB-C || mjcan")
add(F,"PEAK PCAN-M.2 FD four channel","List valid from 2026-08-21. PCIe version EUR 397", price1="EUR 392 || peak-price || 392,00", bus="4 isolated CAN FD ports || peak-price || PCAN-M.2 Four Channel CAN FD isolated Version")
add(F,"PEAK PCAN-USB X6","", price1="EUR 849 || peak-price || 849,00", bus="6 CAN FD ports || peak-price || PCAN-USB X6")
add(F,"Waveshare 2-CH CAN FD HAT","", price1="USD 46.99 || ws-canfd || $46.99", price_volume="USD 45.29 (4+) || ws-canfd || 45.29", bus="2 isolated CAN FD ports || ws-canfd || 2-Channel Isolated CAN FD")
add(F,"EasyCAT EtherCAT shield (LAN9252)","", price1="EUR 59.50 before tax || easycat", bus="EtherCAT device, 100 Mbit/s || easycat")
add(F,"Microchip EVB-LAN9252-SPI","", price1="EUR 69.00 before tax || lan9252", bus="EtherCAT device || lan9252")
