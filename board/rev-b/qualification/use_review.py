"""Engineering interpretations for installed devices. See source register for limits.

The same ordering code can have different duties. Bind the summary to each
actual reference, net set, placement and available numerical evidence.
"""
from part_evidence import sets,number,rows,PARTIAL,DESIGN,grouped


# Group, design comparison, credible stress and required next test. Supply
# voltages, printed geometry and individual pulse values are attached below.
TI={
'ads7038':(
 'Auxiliary data converter','Monitor sensor and health voltages. A 590 kΩ series path limits the effect of an input accidentally driven high.',
 'The tested high output changes the hot temperature signal by about 4 mV. High source impedance also slows acquisition.',
 'Check settling and channel memory after a full-scale step. Verify every configuration bit and power state.'),
'am26lv31e':(
 'Encoder clock output','TI pp4–5 allows ±30 mA in use. It specifies output levels at ±20 mA and at least 2 V differential across 100 Ω. External termination and cable are assumptions.',
 'A short, two loads or opposing drivers can overload the output.',
 'Specify the harness and receiver. Check clock skew, contention and temperature at maximum cable load.'),
'am26lv32e':(
 'Encoder receiver','Differential input operating range ±7 V on p4. Compare with external encoder levels and the installed 120 Ω terminations.',
 'The fitted termination leaves a disconnected line without a guaranteed state. A stationary V5 fixture accepts eight false counts with a 4096-count encoder and seven pole pairs. An offset or powered sensor can also corrupt position.',
 'Verify ground offset and direction. Require independent movement and link checks. The FPGA receives one bit per pair without analog validity.'),
'amc1306m05':(
 'Isolated phase current converter','TI p4 gives ±50 mV linear range and ±64 mV clipping. At 30 and 60 A the nominal 0.5 mΩ drop is 15 and 30 mV.',
 'A missing analog rail gives the p26 zero stream. Excess voltage can invalidate that guarantee. Analog supply range 3–5.5 V, absolute 6.5 V.',
 'Protect the sensor rail. Check both signs, clock continuity, common-mode slew and filter latency.'),
'amc23c12':(
 'Independent phase overcurrent comparator','High side 3–27 V, 30 V absolute on pp4–5. Compare the 300 Ω reference to the 0.5 mΩ sensor. Target near 68 A.',
 'The separate low-supply response on pp24–26 has a delay. A shared sensor return failure can also change the apparent current.',
 'Test return opens and rail faults. Bound the full delay to gate shutdown and resulting fault energy.'),
'dp83825i':(
 'Ethernet physical interface','25 MHz external reference. The Ethernet pairs target 100 Ω differential. Mapped 50 MHz clock targets 50 Ω.',
 'At a recessed lead corner a small diagonal shift can lose copper contact. Startup straps and launch impedance remain open.',
 'Qualify the four corner joints and verify reset, strap capture, clock timing and link margin.'),
'esd2can24-q1':(
 'CAN line protection','TI p6 gives ±24 V stand-off. The external CAN harness sets common-mode voltage.',
 'At 10 mA breakdown magnitude can reach 35.5 V. The discharge rating cannot cover a sustained wiring fault.',
 'Compare residual voltage and pulse current with the transceiver and return. Test external ground faults.'),
'ina240':(
 'Battery branch current monitor','TI pp4–6 gives −4 to 80 V common mode. 20 V/V gain on 0.5 mΩ gives a 0.60 V change at 60 A. Link study reaches 60.3 V.',
 'A broken output at the trip monitor can escape detection with enough leakage. Negative common-mode spikes remain open.',
 'Check offset, both references, broken leads and dynamic range during recovery and startup.'),
'iso1042':(
 'CAN transceiver','External side requires 4.5–5.5 V and has a 6 V absolute limit on p5. The trunk must supply its own power and return.',
 'Cable-powered unbalanced startup, a missing ground or an overvoltage can bypass assumptions about the link.',
 'Specify trunk power, external isolation and total daisy-chain load. Verify both terminations and bus-off recovery.'),
'lm2901b':(
 'Wired stop comparator','Compare sensed voltages to independent reference dividers. Open collector outputs require working pull-ups.',
 'Loss of the 12 V supply, a shared reference or an open collector can leave a high input. Static thresholds alone cannot prove shutdown.',
 'Check every input common-mode range, input bias, saturation and recovery with real wired loads.'),
'lm2903b':(
 'Automatic brake comparator','The two rising threshold bands overlap. The order can change with temperature or tolerance.',
 'Assumed 1 µs delay and 44 Ω low output are model values. A missing load can leave the bus rising.',
 'Verify delay versus overdrive, pull-up current, saturation and gate response in both orders.'),
'lm4050-n':(
 'Shunt reference','A 15 kΩ feed from 12.09 V supplies about 0.639 mA at 2.5 V before external loads. Compare with 65 µA minimum operating current on p7.',
 'Absolute reverse current 20 mA on p4. Loss of bias or a shorted feed invalidates threshold calculations.',
 'Bound minimum reference current through startup, leakage and resistor tolerance. Verify open and short responses.'),
'lm5013':(
 '15 V converter','Supplies the gate bias units and downstream logic converter. Compare 24–50.4 V study input and feedback ripple with the duty limits.',
 'Loss of regulation can expose multiple drivers. The 100 V ceiling leaves no allowance for unmodeled input inductance at that voltage.',
 'Verify on-time, switching-node ringing, inductor current, thermal loss and downstream overvoltage response.'),
'lm5164':(
 '12 V supervisor supply','Feeds brake drivers and hardware monitoring. Compare light-load ripple with the supervision windows.',
 'A supply transient can suppress both brakes or activate them during startup.',
 'Verify the first switching cycles, low-voltage lockout and autonomous operation while the other rails change.'),
'ref34':(
 'Precision reference','2.5 V reference for the analog path. External load and capacitance affect startup and accuracy.',
 'A shorted or overloaded reference can change multiple readings together.',
 'Check load regulation, capacitive stability, full-scale error and powered-off sensor injection.'),
'sn74hcs08':(
 'Hardware permission gate','AND logic masks a command when any required high input is absent.',
 'A stuck output or open mask trace can defeat inhibition. Source-side pull-downs alone cannot bias an isolated receiver.',
 'Check logic margins, source current and receiver-side default for every enable state.'),
'sn74hcs11':(
 'Startup sequence logic','Three-input conditions gate the startup test.',
 'Asynchronous start inputs may overlap or release in different orders during a brownout.',
 'Verify input ramps, transient pulses, fanout and ordering before accepting a restart.'),
'sn74hcs14':(
 'Schmitt-trigger conditioning','Threshold crossings translate analog edges into logic. Actual RC values and both threshold extremes matter.',
 'A broken contact, leakage or a slow supply can create an unintended transition.',
 'Verify both edge times, hysteresis margin and minimum output pulse at each load.'),
'sn74hcs165':(
 'Status shift register','The parallel inputs capture diagnostic states. The serial chain requires the documented bit order.',
 'A clock transient, wrong load edge or missing stage can misreport the fault source.',
 'Test asynchronous capture, setup, hold, minimum pulse and bit order for the complete chain.'),
'sn74hcs21':(
 'Permit interlock','Four high inputs are required for each used AND function.',
 'A stuck-high status can obscure one missing permission. Wiring opens and supply failures have different effects.',
 'Exercise each input separately and verify pulse rejection, timing skew and output current.'),
'sn74hcs27':(
 'Inverted logic combination','NOR outputs depend on every connected input including unused gates.',
 'A floating input or brief glitch can change permission timing.',
 'Check each default state, fanout and asynchronous ordering through supply ramps.'),
'sn74hcs32':(
 'Command or interlock combination','An OR gate passes any asserted input. Check both signal paths independently.',
 'An input stuck active can mask a request on another path.',
 'Check single-input faults and transitions while shared permission is absent.'),
'sn74hcs74':(
 'Startup and run latch','Clock, data and asynchronous reset determine whether the stage remembers a valid request.',
 'Simultaneous asynchronous inputs and release near a clock edge can create unknown state.',
 'Verify reset precedence, setup, hold and recovery/removal across part and temperature variation.'),
'sn74lvc1g123':(
 'Watchdog one-shot','External resistor and capacitor set the timeout for each axis.',
 'Leakage or a stuck retrigger can extend permission through link loss.',
 'Check component tolerance, unpowered inputs, reset edge and the maximum expired-command latency.'),
'sn74lvc244a':(
 'Clock or interface buffer','Drive the routed loads including series termination. A 3.6 V supply is the upper recommended case.',
 'Reflection, edge current and output contention can violate input limits even when the supply passes.',
 'Verify loaded edges against the intended receivers and check tri-state control during configuration.'),
'tps628302':(
 '3.3 V logic converter','The fitted TPS628303K uses the 0.47 µH coil, delayed start and a 3.2549 V nominal divider.',
 'A shorted pass switch can overdrive the FPGA bank beyond 3.75 V in microseconds. A hardware stop cannot disconnect the regulator.',
 'Provide independent rail fault protection. Verify peak current, sequencing, output capacitance and feedback response.'),
'tlv760':(
 'Floating 5 V sensor regulator','TI pp4–5 gives 30 V recommended input maximum, 100 mA load and 125 °C operating junction ceiling. At least 0.1 µF bypass is specified.',
 'Input absolute limit 35 V and junction 150 °C. An internal short can feed the charged input capacitor into both sensors.',
 'Bound fault transfer, local heating, startup sequencing and the independent comparator response.'),
'tlv9064':(
 'Analog signal buffer','Rail-to-rail amplifier use still requires common-mode and output load checks on each channel.',
 'Sensor disconnection, saturation and kickback from the converter can disturb subsequent samples.',
 'Verify recovery, drive current, input clamps and acquisition time after a full-scale change.'),
'tpd2e007':(
 'Encoder line protection','Bidirectional input operating range ±13 V on p4. Normal differential signaling requires less voltage.',
 'The receiver can exceed its recommended range before this device conducts appreciably.',
 'Verify surge return and residual voltage against receiver limits, including cable ground offset.'),
'tpd4e05u06':(
 'Ethernet line protection','TI pp6–7 gives 0–5.5 V input and 5.5 V stand-off. The unused internal pins have external through routing.',
 'Junction capacitance and lead inductance affect both link quality and protection. TI lists distinct exposed-pad constructions.',
 'Confirm DQA0010A versus DQA0010B and recheck ground paste, clamp return, pair common mode and residual voltage.'),
'tpd4e1u06':(
 'Auxiliary line protection','TI p5 gives 5.5 V stand-off and 6.5–8.5 V breakdown at 1 mA.',
 'Steady external overvoltage and a powered cable on an unpowered board are outside a discharge pulse test.',
 'Check all external pull-ups, service wiring and each clamped receiver including backfeed.'),
'tps2553':(
 'Current-limited sensor supply','Each sensor branch uses 47.5 kΩ at the current-limit input. TI p5 gives a 15–232 kΩ programming range.',
 'A short can heat the switch or disturb other loads on 5 V. A cable can return current into the output.',
 'Verify real sensor startup capacitance, maximum current, reverse supply behavior and overtemperature cycling.'),
'tps3700':(
 'Independent supply window','Compares two scaled voltages. The supply window checks cover slow rail changes.',
 'Its outputs do not isolate U902. A rapid switch short can cross the bank rating before a useful shutdown.',
 'Check both threshold corners, propagation, pull-up behavior and independent rail disconnection.'),
'tps3808':(
 'Reset supervisor','Check the assigned supply, sense input and delay capacitor as separate connections.',
 'Reset timing can overlap rail charging. A shorted timing capacitor can change or remove the intended delay.',
 'Verify reset hold time, recovery, open-drain levels and restart inhibition on repeated ramps.'),
'tps62933':(
 '5 V step-down converter','The delayed 3.3 V start reduces simultaneous charging. Compare the resulting load with the 3 A design point.',
 'A failed switch can expose 5 V loads to the gate supply. The protection window cannot interrupt this path.',
 'Check load steps, current limit, feedback stability, transient energy and independent isolation.'),
'ucc14141-q1':(
 'Floating gate converter','TI Fig. 9-2 permits the open current-limit pin for a single output. Both feedback pins share the 51.1 kΩ and 10 kΩ divider.',
 'The 15 V lower setting has little tolerance margin. The 2.5 W absolute limit at 25 °C does not specify continuous capacity.',
 'Resolve the temperature-dependent power curve, effective local capacitance, startup and power-good timing.'),
'ucc21750':(
 'Isolated transistor driver','Output supply 13–33 V, absolute 36 V. The fault sensing pin must remain between −0.3 V and its local positive supply plus 0.3 V.',
 'An open turn-off path or lost gate capacitor can cause overlap or excessive switch voltage. Backdrive with bias absent remains open.',
 'Bound both driver pins, fault energy, drain sensing delay and shutoff including loss of local power.')}

# The connector family shares contact limits. Distinguish the connected harness.
JST={
 'CAN':('Network bus','Cable power shares CAN ground. External power and the optional termination change the connector load.',
        'A missing return can divert cable current into the signal protection.'),
 'JTAG':('Programming header','JTAG_REF sets interface voltage. It must not power the external adapter.',
        'An externally powered cable may drive logic while the board is off.'),
 'PERMIT':('External stop and support contacts','The four loops carry logic sensing current. Check the external contacts at the actual wetting current.',
         'A bridge can bypass a switch. A broken return must remove permission.'),
 'HOLD':('Independent support interface','Grant, feedback and release pins carry logic. No coil current budget applies here.',
         'A broken return, stuck grant or externally powered interlock can cause a false release indication.'),
 'ROTOR':('Motor position connector','The high supply study allocates 0.2 A to the sensor feed. Check plug current on both supply and return.',
          'Missing encoder, temperature or reference return can corrupt motion feedback.'),
 'OUTPUT':('Joint position connector','The high supply study allocates 0.2 A to the sensor feed. Include the return load and differential clock.',
           'A cable short or ground offset can corrupt load and position readings.')}
JST_KEYS={'BM04B-GHS-TBT(LF)(SN)','BM06B-GHS-TBT(LF)(SN)','BM08B-GHS-TBT(LF)(SN)','BM12B-GHS-TBT(LF)(SN)'}
# Upper room-temperature DC resistance, rated heating current, saturation marker
# and definition from the four Bourns sheets in the device register.
L={
 'SRP1265A-330M':('DRV15',.058,8.,11.,20),
 'SRR1208-680YL':('SAFE12',.135,1.8,2.6,10),
 'SRP7028A-6R8M':('5V',.060,4.5,8.,20),
 'SRP4020TA-R47M':('3V3',.014,8.,12.,20)}
DEV={
'7499010121A':(
 'Network transformer jack','DC continuity and nominal turns ratio support the connection. The cable pair needs a controlled impedance and a defined shield return.',
 'The isolation test voltage cannot establish repeated surge capability. The shield capacitor may pass a surge into board ground.',
 'Verify the shield, cable clearance, chassis contact, magnetics and link with the chosen network interface.'),
'BZX84C12LT1G':(
 'Detector upper clamp','The 12 V nominal clamp protects the fault input. Use 11.2–12.7 V only at the stated test current.',
 'Repeated charge pulses and uncertain breakdown behavior can let the detector exceed its supply or delay a fault.',
 'Bound the voltage with a measured clamp curve, charge, pulse heating and short-circuit delay on both sides of every leg.'),
'ERJ-P08F1211V':(
 'Link discharge chain','Four 1.21 kΩ resistors in series. Each sees 12.6 V and 0.131 W at 50.4 V or 15.08 V and 0.188 W at 60.3 V. Compare 0.427 W at 100 °C ambient with linear derating.',
 'An open interrupts discharge. One short raises each remaining resistor to 0.334 W at 60.3 V. The 1.6 mF bank alone takes about 18 s from 50.4 to 5 V with an intact isolated chain.',
 'Check tolerances, actual capacitance, heat, leakage and stored voltage with other connected supplies. Define the discharge requirement.'),
'ERJ-P08F39R0V':(
 'Brake gate current limiter','A 12 V step across 39 Ω starts at 0.308 A and 3.69 W. Treat this as a pulse. Compare average event heating below.',
 'A driver stuck on against a shorted gate would dissipate about 3.69 W continuously. An open prevents commanded braking.',
 'Check the manufacturer pulse curve, the independent brake channel and protection against a persistent gate short.'),
'ERJ-P08J2R0V':(
 'Switch transient damping','Compare repeated event losses with 0.427 W at 100 °C ambient. The 40 kHz stress study crosses this comparison.',
 'A short across the series capacitor can leave 2 Ω across a switch. Loss of damping increases ringing.',
 'Check hot resistance, the pulse train, pad temperature and interruption of a shorted branch.'),
'D1WEL1206MR330F-T5':(
 'Link resonance damping','At 100 °C ambient linear derating gives 0.647 W. The short event estimate excludes other legs operating together.',
 'A series capacitor short gives a very low impedance path across the link. The pulse rating requires separate evidence.',
 'Check full-cycle losses, fault energy and nearby switch heating.'),
'B40910A0107M100':(
 'Polarized link energy storage','Sixteen 100 µF positions form a nominal 1.6 mF bank. 50.4 V and the 60.3 V event are below 80 V DC. Compare individual ripple with the specified frequency and temperature.',
 'Losing one capacitor changes the load on the others. Reversed installation or a short places the bank and source across a fault.',
 'Check current sharing, lifetime, vent space and fuse behavior. Obtain ripple corrections for the actual spectrum.'),
'B57330V2103F260':(
 'Temperature shutdown sensor','With a 10 kΩ feed at 3.255 V the maximum divider heating is 0.265 mW. A 3 mW/K mounting example implies 0.09 °C self-heating.',
 'A broken trace can resemble a cold reading. The measured board spot can lag hot silicon by seconds.',
 'Check open and short indications, bias from attached pins and the temperature gradient during pulses.'),
'V10P10-M3/86A':(
 'Gate supply freewheel diode','The 60.3 V input event leaves 39.7 V to the 100 V reverse rating before ringing. At 48 V the high load of 2.14 A at 15.39 V gives about 1.45 A diode average for ideal continuous switching.',
 'A failed high switch, abnormal duty or board inductance can increase current or reverse voltage. The 10 A figure depends on mounting.',
 'Check startup current, reverse overshoot, hot leakage and local dissipation with the return copper.'),
'BAV21WS-E3-08':(
 'Drain voltage detector diode','The detector studies include changing drain voltage and diode capacitance. Check the 200 V continuous and 250 V repetitive reverse definitions separately.',
 'High displacement current can pull the input negative. A short connects the detector to the switching node.',
 'Bound junction capacitance, reverse recovery, diode current, hot trip delay and both polarities on each phase.'),
'BAT54H,115':(
 'Detector negative clamp','The Schottky diode limits negative excursions. Check the detector pulse against 300 mA repetitive under the stated conditions.',
 'An open removes a negative clamp. A short can hide a fault. Diode current alone cannot establish safe pin voltage.',
 'Verify biased capacitance, repetitive current, hot leakage and input voltage during dead time.'),
'BLM21PG221SN1D':(
 'Network supply filter','At the high 90 mA allocation, 45 mΩ gives 4.05 mV drop and 0.365 mW loss. At 90 mΩ these double.',
 'An output short may heat the bead. The bypass capacitors can resonate with the bead before the regulator responds.',
 'Check biased impedance, inrush, rail noise and the network chip startup limit.'),
'SIT1602BI-22-33E-25.000000D':(
 'Network reference oscillator','25 MHz at ±25 parts per million gives a ±625 Hz interval under maker conditions. Include supply error, jitter, load and aging.',
 'A failed enable, absent clock or driven pin at power loss may leave communications unavailable.',
 'Check enable timing, receiving threshold, load, startup, jitter and clock failure response.'),
'25LC256-I/SN':(
 'Calibration memory','Use at most 5 MHz at the 3.3 V supply condition with the specified select times. The serial clock also reaches monitoring devices.',
 'Loss of power during a write can invalidate calibration. A busy shared bus or selected neighbor can corrupt a transfer.',
 'Verify bus timing at the package, power sequencing, endurance and rejection of incomplete or corrupt records.'),
'2EDN8534FXTMA1':(
 'Brake driver','A 12 V nominal rail exceeds the 8.6 V maximum power-up threshold. Compare actual delayed brake command with the settled reference.',
 'One missing supply or logic request may remove braking. A stuck driver may overheat a resistor.',
 'Check command levels, power ramp, reference startup, parallel path response and thermal cutout with an actual load.')}

# Circuit-specific differences within repeated packages. Pin tables provide
# the complete per-use signal list, including pins unused in this instance.
VARIANTS={
 'DC.SEQ':'Sense DC_ARM5 on the 5 V ramp. C911 sets the delay before the logic converter starts.',
 'PROOF.RST':'Supervise 3V3. POR_OK must stay low before logic and the independent start checks are ready.',
 'LIMIT.DC':'Check the 15 V and 5 V windows together. REG_OK is shared.',
 'LIMIT.LINK':'Check both the high-voltage link and local logic windows. A healthy link does not establish logic health.',
 'LIMIT.AMPS':'Compare the bidirectional branch current and the brake supply independently.',
 'T.PAIR':'Combine two hot and cold window tests. A short to a plausible sensor voltage can mask overheating.',
 'IO.BUF':'A failed module output can assert a release or request. Verify buffer behavior as either supply disappears.',
 'CLK.CLK':'All six current converters depend on the common sample clock. Check skew and a stopped clock.',
 'HOLD.RUN':'Both local permissions gate the shared release path. A cut after the shared grant can evade the upstream check.',
 'HOLD.ES':'External grant and release signals can remain driven after logic power disappears.',
 'PROOF.PRE':'Check the quiet commands, brake presence and support feedback before starting.',
 'PROOF.WAKE':'Reject premature wake or release when only one proof token has arrived.'}
PERMIT={
 'ES1':'Stop and external return lines cross the connector boundary.',
 'ES2':'Support status and key returns can report an unsafe combination when shorted.',
 'MON1':'Combines reset and rail windows for the local permission.',
 'MON2':'Combines isolated bias, temperature and current permissions for both axes.',
 'MON3':'Combines driver readiness and load checks. A single missing indication must remove permission.',
 'MON4':'The two watchdogs and module readiness affect continued operation.',
 'MON5':'Check the quiet command, both open indications, support and stopped states before proving readiness.',
 'CHECK':'The proof and token registers must not retain stale authorization through a brownout.',
 'RUN':'The run latch must clear on any loss of authorization. Check release timing before a new request.',
 'OUT':'A false high can pass a command when an output should stay disabled.',
 'PEER':'Verify both watchdogs and support paths before accepting the peer.',
 'TEST':'Check proof sequencing with delayed external feedback.'}


def device(e,ref,budget):
    part=e.parts[ref]
    key,code=part['function'],part['mpn']
    section,end=key.split('.',1)
    if code in e.sources.ti:
        sheet=e.sources.ti[code]['sheet']
        title,normal,fault,action=TI[sheet]
        extra=VARIANTS.get('T.PAIR' if key.startswith('T.PAIR') else key,'')
        if section.startswith('PERMIT'):
            extra=PERMIT.get(end,'')
        if end in ('DRVH','DRVL'):
            extra=('The floating high side follows the moving phase voltage.' if end=='DRVH' else
                   'The low side references the board return. Negative ground bounce shifts the apparent gate voltage.')
        return title,(normal+' '+extra).strip(),fault,action
    if code in DEV:
        return DEV[code]
    if code in JST_KEYS:
        title,normal,fault=JST[end if end in JST else 'PERMIT' if section.startswith('PERMIT') else section]
        return title,normal,fault,'Verify mating contact, wire gauge, pin sequence, insertion clearance, short current and strain relief.'
    if code in L:
        rail,dcr,heat,sat,loss=L[code]
        a=[float(budget[k,rail]['Output_A']) for k in ('study','high')]
        return ('Inductor on '+rail,
                f'At 48 V input, the two average loads are {a[0]:.3g} and {a[1]:.3g} A. The upper case gives '
                f'{a[1]**2*dcr*1000:.3g} mW copper loss at maximum room-temperature resistance before ripple. '
                f'Compare {heat:g} A heating current and {sat:g} A at {loss}% inductance loss.',
                'A shorted high switch can saturate the core and increase the downstream voltage before shutdown.',
                'Check peak current, switching ripple, core loss, hot resistance and short-circuit response.')
    if code=='CSS2H-2512R-L500F':
        branch=key=='IN.SH'
        a,b=(60,80) if branch else (30,60)
        return ('Branch current measurement' if branch else 'Phase current measurement',
                f'Use {a} A as a steady comparison and {b} A for a stress comparison. At 0.5 mΩ, these give '
                f'{a/2:g} and {b/2:g} mV with {a*a*.0005:.3g} and {b*b*.0005:.3g} W. At a 125 °C terminal compare 2.7 W.',
                'A broken sense line or bridged resistor can hide a real overload. The three pulse curves on Bourns p4 '
                'cover 0.3, 1 and 2 mΩ. They omit this 0.5 mΩ value.',
                'Check terminal temperature, four-wire pickup and gain. Obtain the 0.5 mΩ pulse limits for the actual waveform.')
    if code=='DF40C-60DS-0.4V(51)':
        s=e.sockets[ref]
        def worst(key):
            v=s[key]
            return f"{v['current']:.3f} A at {v['pin']} ({v['net']}, {v['event']})"
        return ('FPGA module socket',
                ('Five 5 V contacts at 0.2 A each in the high allocation. The 3.3 V module output must stay separate. '
                  if end=='J2' else 'Four external bank contacts receive 3.3 V. ')+
                'Budget 0.03 A per bank contact. Compare each path with 0.30 A. The modeled peak with equal '
                'contacts at 5–90 mΩ is '+worst('equal')+'. Below that range, ground current can circulate '
                'through the module. A single low resistance gives up to '+worst('low')+'.',
                'One open path gives up to '+worst('open')+' on the others. Contact and module resistances are scenarios. '
                'A lifted contact can cause heating, power loss or an unintended logic state.',
                'Verify ground sharing, coplanarity, paste transfer and the actual powered module load and pin timing.')
    if code=='ERJ-P08F1200V':
        return ('Optional network termination' if part['dnp'] else 'Encoder pair termination',
                ('Unpopulated. If fitted, ' if part['dnp'] else 'For a 120 Ω pair, ')+
                'a 2 V differential example dissipates 0.033 W. At 5 V it reaches 0.208 W. Compare 0.427 W at 100 °C ambient.',
                'Missing or extra termination changes the received edge. A supply short can exceed the continuous rating.',
                'Specify cable ends, differential levels, surge limits, population and worst duty.')
    if code=='IPT067N20NM6ATMA1':
        if end=='CLAMP':
            return ('Brake recirculation path',
                    'Gate and source share the switching node. The body diode carries the returning current. The on-resistance is not the diode loss.',
                    'An open forces the inductive current into another path. A short can bypass the external resistor.',
                    'Check forward drop, current decay, reverse recovery, peak voltage and junction temperature with the cable inductance.')
        brake=end=='Q'
        return ('Brake power switch' if brake else 'Motor power switch',
                ('A 52 V link with 0.90 Ω outside gives about 57 A while commanded on. ' if brake else
                 'At 30 A, 6.2 mΩ at 25 °C would give 5.58 W while on. ')+
                'Use 160 V as a design screen and 200 V as the absolute drain limit. A single pulse cannot establish average heat.',
                ('An unavailable brake can raise the shared rail. A stuck switch can overheat the external resistor.' if brake else
                 'A lost gate capacitor can increase peak voltage or turn both switches on together. The A-U stress exceeds 200 V in one open case.'),
                'Check terminal and junction temperature, gate transients, switching loss, fault interruption and device variation.')
    raise ValueError('Missing device stress review '+ref+' '+code)


def chip(row,bias):
    steady,event=row['trial_V'],row['event_V']
    limit=row['DC_class_V']
    duty=row['model']+'. '
    if not steady:
        return row['role'],'No chassis stress specified.','A surge or ground fault can drive the shield above the board return.',row['next']
    duty+=f'Operating comparison {number(steady)} V.'
    fault=f'Event comparison {number(event)} V.'
    if row['limit70_W']:
        rating=float(row['limit70_W'])
        duty+=f" Allow {rating*1000:.4g} mW at 70 °C and {float(row['limit100_W'])*1000:.4g} mW at 100 °C ambient."
        if row['trial_bound_W']:
            duty+=f" Screened heating {float(row['trial_bound_W'])*1000:.4g} mW."
            if row['event_bound_W']:
                fault+=f" Screened heating {float(row['event_bound_W'])*1000:.4g} mW."
        else:
            duty+=' Repetition and duration determine heat.'
        v=(rating*float(row['expected_SI']))**.5
        if limit:
            v=min(v,float(limit))
        duty+=f' At nominal resistance compare {v:.4g} V continuous at 70 °C.'
    else:
        duty+=f' Compare {number(limit)} V DC.'
    if bias:
        duty+=f" The bias plot gives {number(bias['model_uF'])} µF at {number(bias['reference_V'])} V."
        fault+=f" At {number(bias['trial_V'])} V the plot gives {number(bias['trial_uF'])} µF before aging and temperature variation."
    if row['flags']:
        fault+=' Review '+row['flags']+'.'
    return row['role'],duty,fault,row['next']


def attach_rails(items):
    statements=[]
    for k,group in grouped(items,'rail').items():
        lo=min(float(r['normal_min_V']) for r in group)
        hi=max(float(r['normal_max_V']) for r in group)
        margin=min(float(r['normal_margin_mV']) for r in group)
        over=max(float(r['upper_alarm_or_event_V']) for r in group)
        under=min((float(r['lower_alarm_V']) for r in group if r['lower_alarm_V']),default=None)
        interval=(f'{under:.5g} to ' if under is not None else 'upper only ')+f'{over:.5g}'
        alerts=sorted(set(r['fault_review'] for r in group if r['fault_review']))
        statements.append(f'{k} across {len(group)} supply pairs. Operating estimate {lo:.5g} to {hi:.5g} V. '
                          f'Smallest screened margin {margin:.4g} mV. Alarm or event {interval} V. '
                          +' / '.join(alerts))
    return ' '.join(statements)


def attach_edges(item):
    if not item:
        return ''
    message=[]
    for pre in ['reference','all']:
        if not int(item[pre+'_count']):
            continue
        q={k[len(pre)+1:]:v for k,v in item.items() if k.startswith(pre+'_')}
        msg=('Reference' if pre=='reference' else 'Wider cases')+' with '+q['count']+' samples.'
        for k,title in [('peak_V','V peak'),('peak_A','A peak'),('rms_A','A effective'),('repeat_W','W at assumed repetition')]:
            if q.get(k):
                msg+=f' {number(q[k])} {title} ({q[k+"_case"]}).'
        if q['flags']:
            msg+=' Review '+q['flags']+'.'
        message.append(msg)
    return ' '.join(message)


def reviews(e):
    sets((v['sheet'] for v in e.sources.ti.values()),TI,'TI engineering text')
    sets(e.sources.other['devices'],set(DEV)|set(L)|JST_KEYS|{
         'CSS2H-2512R-L500F','DF40C-60DS-0.4V(51)','ERJ-P08F1200V','IPT067N20NM6ATMA1'},'Device text')
    budget={(v['Load'],v['Rail']):v for v in rows(DESIGN/'out/fields/rail-budget.csv')}
    result={}
    for ref,p in e.parts.items():
        typ,normal,fault,action=(chip(e.passive[ref],e.bias.get(ref)) if ref in e.passive else device(e,ref,budget))
        rails=e.rails.get(ref,[])
        event=e.sw.get(ref)
        if event and event['next'] not in action:
            action+=' '+event['next']
        connections=' '.join(r['pin']+'='+r['actual_net'] for r in e.pins[ref])
        result[ref]=dict(ref=ref,mpn=p['mpn'],role=p['function'],connections=connections,duty=typ,
             operating=normal,stress=fault,supplies=attach_rails(rails),switching=attach_edges(event),
             status=e.passive[ref]['stress'] if ref in e.passive else PARTIAL,next=action)
    return result
