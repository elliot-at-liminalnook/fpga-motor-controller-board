"""The cut-down board: TWO motor channels and one socket for an FPGA module.

Decided by the owner on 2026-12-09 (../features.md, "the board is cut down"). This file is being written one
block at a time; ../channel/circuit.py stays as it was, as the full single-channel board the parts were proven on.

DRAWN SO FAR (blocks 1, 5, 6 and 7): CAN and the stop line with their isolator (block 7, at the end), and what each channel keeps unchanged from ../channel/circuit.py: the three half-bridges, the
gate driver, the current amplifiers, the filters and the two converters, and the gates that take the six switch
commands low on a trip. Every sentence of reasoning and every datasheet page for these is in ../channel/circuit.py
and ../datasheet-log.md and is not repeated here; only what DIFFERS is explained.

NOT DRAWN YET, so this is not a circuit that can work: the module's socket, the supplies, the battery entry (fuse
and switch), the position sensor port. The nets that
wait for them are listed in WAITING at the end.

Naming: a net that belongs to one channel starts with M1_ or M2_. VBUS, GND, +3V3 and EN-less rails are the board's.
Nets on the far side of the isolator (the CAN cable's side) end in _F or are the cable's own: +5V_F, GND_F, CANH, CANL.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
CHANNEL = HERE.parent / "channel"          # the symbols' pin tables, the footprints and schlib.py are shared with it
sys.path.append(str(CHANNEL))
import schlib  # noqa: E402

PHASES = "ABC"
CHANNELS = (1, 2)
DS = {
    "DRV8353RS": "https://www.ti.com/lit/ds/symlink/drv8353.pdf", "IPB027N10N5": "https://datasheet.lcsc.com/datasheet/pdf/c508b8502cc256d8f6933b47a876bc88.pdf",
    "ADS7038": "https://www.ti.com/lit/ds/symlink/ads7038.pdf", "SN74LVC1G66": "https://www.ti.com/lit/ds/symlink/sn74lvc1g66.pdf",
    "CSS2H-2512": "https://www.bourns.com/docs/product-datasheets/css2h-2512.pdf", "INA240": "https://www.ti.com/lit/ds/symlink/ina240.pdf",
    "SN74LVC2G08": "https://www.ti.com/lit/ds/symlink/sn74lvc2g08.pdf",
    "LM339LV": "https://www.ti.com/lit/ds/symlink/lm339lv.pdf", "SN74LVC1G14": "https://www.ti.com/lit/ds/symlink/sn74lvc1g14.pdf",
    "SN74LVC1G74": "https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf", "SN74LVC1G08": "https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf",
    "SN74LVC1G123": "https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf",
    # block 7 (CAN). Each was downloaded again on 2026-12-09 and read: ../datasheet-log.md, "The two-channel board: CAN".
    "ISO776x": "https://www.ti.com/lit/ds/symlink/iso7760.pdf", "TCAN1044A": "https://www.ti.com/lit/ds/symlink/tcan1044a-q1.pdf",
    "ESD2CAN24": "https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf", "JST-GH": "https://www.jst-mfg.com/product/pdf/eng/eGH.pdf",
}
FP = {
    "R": "Resistor_SMD:R_0603_1608Metric", "C": "Capacitor_SMD:C_0603_1608Metric", "C0805": "Capacitor_SMD:C_0805_2012Metric",
    "C1210": "Capacitor_SMD:C_1210_3225Metric", "bulk": "channel:Panasonic_G16_CP_Elec_10x16.5", "shunt": "channel:Shunt_Bourns_CSS2H-2512_Kelvin",
    "amp": "channel:TI_PW0008A_TSSOP-8_4.4x3mm_P0.65mm", "fet": "channel:Infineon_PG-TO263-3_D2PAK",
    "drv": "channel:QFN-48-1EP_7x7mm_P0.5mm_EP4.6x4.975mm_TI_RGZ0048L", "adc": "channel:TI_RTE0016C_WQFN-16_3x3mm_P0.5mm_EP1.68mm",
    "sw": "channel:TI_DBV0005A_SOT-23-5", "ntc": "Resistor_SMD:R_0603_1608Metric", "wire": "Connector_Wire:SolderWire-2.5sqmm_1x01_D2.4mm_OD3.6mm",
    "gate8": "channel:TI_DCT0008A_SSOP-8_3x3mm_P0.65mm", "pw14": "channel:TI_PW0014A_TSSOP-14_4.4x5mm_P0.65mm", "sot5": "channel:TI_DBV0005A_SOT-23-5",
    # block 7 (CAN): the footprints ../channel/circuit.py uses for the same parts
    "iso": "channel:TI_DW0016B_SOIC-16W_7.5x10.3mm_P1.27mm", "soic8": "channel:TI_D0008A_SOIC-8_3.9x4.9mm_P1.27mm", "dbz": "channel:TI_DBZ0003A_SOT-23-3",
    "gh5": "Connector_JST:JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.25mm_Vertical", "hdr2": "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
}
# Pin types ERC should assume where the pin table's are not enough (as ../channel/circuit.py; one difference).
SPECIAL = {
    "DRV8353RS": {"VGLS": "pwrout", "VCP": "pwrout", "DVDD": "pwrout", "VCC": "pwrout", "CPL": "passive", "CPH": "passive",
                  "BST": "passive", "SW": "passive", "RCL": "passive", "RT/SD": "passive", "FB": "passive"},
    # THE DIFFERENCE: the converter's eight channels are neutral pins here, because two of them are now used as digital
    # OUTPUTS (see "the slow settings" below). In the pin table they are inputs.
    "ADS7038": {"DECAP": "passive", "SDO": "tri", **{f"AIN{i}": "passive" for i in range(8)}},
    "Shunt_Kelvin": {}, "INA240": {}, "SN74LVC2G08": {}, "LM339LV": {f"OUT{i}": "od" for i in range(1, 5)},
    "SN74LVC1G14": {}, "SN74LVC1G74": {}, "SN74LVC1G08": {}, "SN74LVC1G123": {}, "TCAN1044AV": {}, "ESD2CAN24": {},
}
SYMBOLS = {}


def symbol(lib_id):
    """The definition for a symbol, from KiCad's library or generated from the pin tables in ../channel/pins."""
    if lib_id not in SYMBOLS:
        lib, name = lib_id.split(":")
        SYMBOLS[lib_id] = (schlib.generated_symbol(lib, name, CHANNEL / "pins" / f"{name}.csv", SPECIAL[name]) if lib == "channel"
                           else schlib.library_symbol(lib, name))
    return SYMBOLS[lib_id]


PARTS = []      # (group, ref, lib_id, value, footprint, {pin number: net}, datasheet, note)
_counter = {}


def part(group, prefix, lib_id, value, footprint, by_name=None, by_number=None, datasheet="", note=""):
    """Add a part. Nets are given by pin name (looked up in the symbol) or by pin number."""
    pins = schlib.symbol_pins(symbol(lib_id), lib_id.split(":")[1])
    nets = dict(by_number or {})
    for _, number, name, *_ in pins:
        if by_name and name in by_name:
            nets[number] = by_name[name]
    unknown = set(by_name or {}) - {name for _, _, name, *_ in pins}
    if unknown:
        raise ValueError(f"{lib_id} has no pin named {sorted(unknown)}")
    _counter[prefix] = _counter.get(prefix, 0) + 1
    r = f"{prefix}{_counter[prefix]}"
    PARTS.append((group, r, lib_id, value, footprint, nets, datasheet, note))
    return r


def R(group, value, a, b, footprint=FP["R"], note=""):
    return part(group, "R", "Device:R", value, footprint, by_number={"1": a, "2": b}, note=note)


def C(group, value, a, b, footprint=FP["C"], note=""):
    return part(group, "C", "Device:C", value, footprint, by_number={"1": a, "2": b}, note=note)


BULK_CAPS = 6       # for EACH channel, as sim/09_bus_capacitors recommends for one bridge. Not re-worked for two bridges on one bus.


def channel(n):
    """Everything one motor's channel keeps as it was. m("X") is the channel's own net M<n>_X."""
    def m(net):
        return f"M{n}_{net}"
    power, driver, sense, gates, trip = f"power{n}", f"driver{n}", f"sense{n}", f"tripgate{n}", f"trip{n}"

    # ------------------------------------------------------------ power stage (as ../channel/circuit.py)
    for p in PHASES:
        part(power, "J", "Connector_Generic:Conn_01x01", f"MOTOR {n} {p}", FP["wire"], by_number={"1": m(f"MOT_{p}")}, note=f"motor {n} wire {p}")
        fet = dict(lib_id="Transistor_FET:Q_NMOS_GDS", value="IPB027N10N5", footprint=FP["fet"], datasheet=DS["IPB027N10N5"])
        part(power, "Q", by_name={"D": "VBUS", "G": m(f"GH_{p}"), "S": m(f"PH_{p}")}, note=f"high side {p}, motor {n}", **fet)
        part(power, "Q", by_name={"D": m(f"PH_{p}"), "G": m(f"GL_{p}"), "S": "GND"}, note=f"low side {p}, motor {n}", **fet)
        part(power, "R", "channel:Shunt_Kelvin", "CSS2H-2512R-L500F 0.5m 1%", FP["shunt"], datasheet=DS["CSS2H-2512"], note=f"shunt {p}, motor {n}",
             by_name={"I+": m(f"PH_{p}"), "I-": m(f"MOT_{p}"), "S+": m(f"SNS_P_{p}"), "S-": m(f"SNS_N_{p}")})
        for _ in range(2):
            C(power, "2.2u 100V X7R", "VBUS", "GND", FP["C1210"], note=f"close to half-bridge {p}, motor {n}")
    for i in range(BULK_CAPS):
        part(power, "C", "Device:C_Polarized", "100u 80V EEHZS1K101UP", FP["bulk"], by_number={"1": "VBUS", "2": "GND"}, note=f"bulk capacitor {i + 1}, motor {n}")

    # ------------------------------------------------------------ gate driver (as ../channel/circuit.py)
    # Six switch commands, the owner's decision of 2026-12-09 ("Keep six"): ../features.md.
    # ITS ENABLE is the channel's own net, M<n>_EN, with its own pull-down. What drives it (the board's one enable, this
    # channel's trip, the watchdog) is the enable chain's block, not drawn yet.
    drv = {
        "GND": "GND", "AGND": "GND", "DGND": "GND", "PAD": "GND", "VM": "VBUS", "VDRAIN": "VBUS", "VIN": "VBUS",
        "VGLS": m("VGLS"), "CPL": m("CPL"), "CPH": m("CPH"), "VCP": m("VCP"), "DVDD": m("DVDD"), "VREF": "+3V3",
        "nFAULT": m("nFAULT"), "SDO": m("MISO"), "SDI": m("MOSI"), "SCLK": m("SCLK"), "nSCS": m("CS_DRV"), "ENABLE": m("EN"),
        "SW": None, "VCC": m("BUCK_VCC"), "BST": None, "RCL": "GND", "RT/SD": "GND", "FB": "GND",
    }
    for p in PHASES:
        drv.update({f"GH{p}": m(f"GH_{p}"), f"SH{p}": m(f"PH_{p}"), f"GL{p}": m(f"GL_{p}"), f"SP{p}": "GND", f"SN{p}": "GND",
                    f"SO{p}": None, f"INH{p}": m(f"DRV_INH_{p}"), f"INL{p}": m(f"DRV_INL_{p}")})
    part(driver, "U", "channel:DRV8353RS", "DRV8353RS", FP["drv"], by_name=drv, datasheet=DS["DRV8353RS"], note=f"gate driver, motor {n}")
    C(driver, "100n 100V", "VBUS", "GND", FP["C0805"], note="CVM1")
    C(driver, "10u 100V", "VBUS", "GND", FP["C1210"], note="CVM2")
    C(driver, "1u 16V", m("VCP"), "VBUS", note="CVCP")
    C(driver, "1u 16V", m("VGLS"), "GND", note="CVGLS")
    C(driver, "47n 100V", m("CPH"), m("CPL"), FP["C0805"], note="CSW, charge pump")
    C(driver, "1u 6.3V", m("DVDD"), "GND", note="CDVDD")
    C(driver, "100n", "+3V3", "GND", note="CVREF")
    R(driver, "10k", "+3V3", m("nFAULT"), note="pull-up, open-drain output")
    R(driver, "4.7k", "+3V3", m("MISO"), note="pull-up, the driver's data output is open-drain")
    R(driver, "10k", m("EN"), "GND", note="pull-down: off unless told otherwise")
    C(driver, "2.2u 100V X7R", "VBUS", "GND", FP["C1210"], note="CIN")
    C(driver, "470n 16V", m("BUCK_VCC"), "GND", note="CVCC")
    # WHILE THE MODULE IS LOADING, BLANK OR UNPLUGGED: the commands low, the chip selects high (not selected).
    # NOT VERIFIED for this module: the values are the ones worked out against the ECP5's own pull-downs (150 uA at most).
    # What the GW5A's pins do while it loads has not been read; ../channel/failsafe.py's sums do not cover it.
    for p in PHASES:
        for line in ("INH", "INL"):
            R(driver, "4.7k", m(f"{line}_{p}"), "GND", note=f"pull-down: {line}_{p} off while the module is not driving")
    for net in ("CS_ADC", "CS_DRV"):
        R(driver, "2.2k", "+3V3", m(net), note=f"pull-up: {net} not selected while the module is not driving")

    # ------------------------------------------------------------ sensing (as ../channel/circuit.py, with two changes)
    switch = dict(lib_id="74xGxx:74LVC1G66", value="SN74LVC1G66", footprint=FP["sw"], datasheet=DS["SN74LVC1G66"])
    for p in PHASES:
        part(sense, "U", "channel:INA240", "INA240A1", FP["amp"], datasheet=DS["INA240"], note=f"current amplifier {p}, motor {n}",
             by_name={"IN+": m(f"SNS_P_{p}"), "IN-": m(f"SNS_N_{p}"), "GND": "GND", "VS": "+3V3", "REF1": "GND", "REF2": "+3V3", "OUT": m(f"SO_{p}"), "NC": None})
        C(sense, "100n", "+3V3", "GND", note=f"amplifier decoupling {p}")
        R(sense, "1k", m(f"SO_{p}"), m(f"CURR_{p}"), note="current filter")
        C(sense, "1n", m(f"CURR_{p}"), "GND", note="always in: fast setting")
        part(sense, "U", by_number={"1": m(f"CURR_{p}"), "2": m(f"CF_{p}"), "4": m("CURR_FILTER"), "5": "+3V3", "3": "GND"}, note=f"current filter switch {p}", **switch)
        C(sense, "15n", m(f"CF_{p}"), "GND", note="switched in: slow setting")
        # KEPT CHARGED. Without this resistor the 15 nF sits at 0 V while the switch is open, and closing the switch
        # shares the 1 nF's charge with it: the filtered signal drops from 1.65 V to about 0.1 V for some tens of
        # microseconds, which is below the overcurrent trip's lower threshold, so CHANGING THE FILTER TRIPPED THE
        # BRIDGE. Found in the closed-loop simulation (sim/14_closed_loop), 2026-12-09. 100 kohm across the switch keeps
        # the capacitor at the signal's average; against the filter's 1 kohm it changes the fast setting by 1 %.
        R(sense, "100k", m(f"CURR_{p}"), m(f"CF_{p}"), note="keeps the switched capacitor charged")
        C(sense, "100n", "+3V3", "GND", note="decoupling")
        R(sense, "41.2k", m(f"MOT_{p}"), m(f"SENS_MID_{p}"), note="phase voltage divider, upper 1")
        R(sense, "41.2k", m(f"SENS_MID_{p}"), m(f"SENS_{p}"), note="phase voltage divider, upper 2")
        R(sense, "3.3k", m(f"SENS_{p}"), "GND", note="phase voltage divider, lower")
        C(sense, "100n", m(f"SENS_{p}"), m(f"PF_{p}"), note="phase filter capacitor, switched")
        part(sense, "U", by_number={"1": m(f"PF_{p}"), "2": "GND", "4": m("PHASE_FILTER"), "5": "+3V3", "3": "GND"}, note=f"phase filter switch {p}", **switch)
        R(sense, "100k", m(f"PF_{p}"), "GND", note="keeps the switched capacitor charged")      # as the current filter's, above
        C(sense, "100n", "+3V3", "GND", note="decoupling")
    # The bus voltage is read by EACH channel, though there is one bus: each channel's converters then still sample the
    # bus at the same instant as its own phase C current, and neither channel's readings wait on the other's bus.
    R(sense, "41.2k", "VBUS", m("VBUS_SENSE_MID"), note="bus voltage divider, upper 1")
    R(sense, "41.2k", m("VBUS_SENSE_MID"), m("VBUS_SENSE"), note="bus voltage divider, upper 2")
    R(sense, "3.3k", m("VBUS_SENSE"), "GND", note="bus voltage divider, lower")
    C(sense, "100n", m("VBUS_SENSE"), "GND", note="bus voltage filter")
    R(sense, "10k", "+3V3", m("TEMP_FET"), note="with the thermistor: board temperature")
    part(sense, "TH", "Device:Thermistor_NTC", "10k NTC", FP["ntc"], by_number={"1": m("TEMP_FET"), "2": "GND"}, note=f"beside motor {n}'s MOSFETs")
    R(sense, "10k", "+3V3", m("TEMP_MOTOR_IN"), note="with the motor's own thermistor")       # its connector: the sensor port, not drawn yet
    R(sense, "1k", m("TEMP_MOTOR_IN"), m("TEMP_MOTOR"), note="input protection, motor temperature")
    C(sense, "100n", m("TEMP_MOTOR"), "GND", note="filter")
    # CHANGE 1, THE CUTS: no battery current reading (IMON: the electronic power switch is gone) and no force input.
    # CHANGE 2, THE SLOW SETTINGS (the owner, 2026-12-09: ../features.md, "Fewer wires"). The two filter settings no longer
    # take a module pin each. Converter 1's channels 5 and 6 are set up as digital OUTPUTS and drive them: any channel
    # "can be independently configured as either analog inputs, digital inputs, or digital outputs" (SBAS979C p1; the pin
    # table p3; registers PIN_CFG, GPIO_CFG, GPO_VALUE, p30).
    #   LEVELS: as a push-pull output a channel gives 0.8 x AVDD or more at 2 mA (SBAS979C p6). The switch's control input
    #   wants 0.7 x VCC or more (SN74LVC1G66, SCES323R p6). AVDD is the 3.3 V rail less 2.4 mV, VCC is the rail: 2.64 V
    #   against 2.31 V. Three control inputs hang on each line and draw microamps (SCES323R p7), far under 2 mA.
    #   AT POWER-UP every channel is an analog input (SBAS979C p3) and drives nothing, so each line has a 10 kohm pull-down:
    #   switch open, which is the FAST setting, until the FPGA has set the converter up. Value: design decision.
    #   WHAT IT COSTS: a setting is written with a 24-bit frame on the bus the readings come over (p23), so changing one
    #   takes the place of one reading on this channel.
    # CONVERTER 2'S CHANNELS 5 AND 6 ARE LEFT OPEN, not grounded as its other spares are. The two converters share one
    # data-in wire and one chip select (that is what makes them sample together), so converter 2 receives every
    # setting written to converter 1 and its channels 5 and 6 become outputs too. Grounded, they would short an output
    # that is driven high. Found on 2026-12-09 while writing the FPGA's side; ../decisions.md, 36.
    adc = {"AVDD": m("+3V3_ADC"), "DVDD": "+3V3", "GND": "GND", "PAD": "GND", "SCLK": m("SCLK"), "SDI": m("MOSI"), "CS": m("CS_ADC")}
    part(sense, "U", "channel:ADS7038", "ADS7038", FP["adc"], datasheet=DS["ADS7038"], note=f"converter 1, motor {n}: currents, voltages, filter settings",
         by_name={**adc, "DECAP": m("ADC1_DECAP"), "SDO": m("MISO"), "AIN0": m("CURR_A"), "AIN1": m("CURR_C"), "AIN2": m("SENS_A"), "AIN3": m("SENS_C"),
                  "AIN4": m("TEMP_FET"), "AIN5": m("CURR_FILTER"), "AIN6": m("PHASE_FILTER"), "AIN7": "GND"})
    part(sense, "U", "channel:ADS7038", "ADS7038", FP["adc"], datasheet=DS["ADS7038"], note=f"converter 2, motor {n}: current B, bus voltage, motor temperature",
         by_name={**adc, "DECAP": m("ADC2_DECAP"), "SDO": m("MISO2"), "AIN0": m("CURR_B"), "AIN1": m("VBUS_SENSE"), "AIN2": m("SENS_B"), "AIN3": m("TEMP_MOTOR"),
                  "AIN4": "GND", "AIN5": None, "AIN6": None, "AIN7": "GND"})
    for net in ("CURR_FILTER", "PHASE_FILTER"):
        R(sense, "10k", m(net), "GND", note=f"pull-down: {net} at the fast setting until the converter is set up")
    for i in (1, 2):
        C(sense, "1u", m(f"ADC{i}_DECAP"), "GND", note=f"DECAP capacitor, converter {i}")
        C(sense, "1u", m("+3V3_ADC"), "GND", note=f"AVDD capacitor, converter {i}")
        C(sense, "1u", "+3V3", "GND", note=f"DVDD capacitor, converter {i}")
    R(sense, "2.2", "+3V3", m("+3V3_ADC"), note="converter reference filter")

    # ------------------------------------------------------------ the trip gates (as ../channel/circuit.py, audit fix 1.5)
    # Kept by the owner on 2026-12-09 ("Keep separate trip"). M<n>_TRIP_OK comes from this channel's trip block, below.
    for p in PHASES:
        part(gates, "U", "channel:SN74LVC2G08", "SN74LVC2G08DCTR", FP["gate8"], datasheet=DS["SN74LVC2G08"], note=f"trip gates {p}, motor {n}",
             by_name={"1A": m(f"INH_{p}"), "1B": m("TRIP_OK"), "1Y": m(f"DRV_INH_{p}"), "2A": m(f"INL_{p}"), "2B": m("TRIP_OK"), "2Y": m(f"DRV_INL_{p}"),
                      "VCC": "+3V3", "GND": "GND"})
        C(gates, "100n", "+3V3", "GND", note=f"trip gates {p} decoupling")

    # ------------------------------------------------------------ the hardware trip (as ../channel/circuit.py, two changes)
    # Six comparators on the three filtered current readings: above 2.447 V or below 0.853 V, which is +-80 A. Any one
    # pulls OC_N low; two Schmitt inverters clean the edge; that presets a flip-flop: TRIP high (to the FPGA) and TRIP_OK
    # low (the trip gates take the six commands low, and the enable gate below takes ENABLE low). It stays tripped until
    # the FPGA clocks the flip-flop (TRIP_RESET rising). The reasoning and the pages are in ../channel/circuit.py.
    # CHANGE 1, OVER-VOLTAGE: the old board's comparator watched a divider that belonged to the brake resistor's circuit,
    # which is cut. This one watches the channel's own bus reading, VBUS_SENSE (VBUS x 3.3 / 85.7), against 3.3 V x 23.7 /
    # (10 + 23.7) = 2.321 V: 60.3 V on the bus, the old level. Values: design decision (../decisions.md, 36).
    # CHANGE 2: the eighth comparator has no job. Its inputs are held (+ on the high level, - on ground) so that its
    # output, which shares the overcurrent line, never pulls.
    R(trip, "10k", "+3V3", m("OC_HI_REF"), note="trip thresholds, top")
    R(trip, "18.7k", m("OC_HI_REF"), m("OC_LO_REF"), note="trip thresholds, middle")
    R(trip, "10k", m("OC_LO_REF"), "GND", note="trip thresholds, bottom")
    C(trip, "100n", m("OC_HI_REF"), "GND", note="trip threshold filter, high")
    C(trip, "100n", m("OC_LO_REF"), "GND", note="trip threshold filter, low")
    R(trip, "10k", "+3V3", m("OV_TRIP_REF"), note="over-voltage trip level, upper")
    R(trip, "23.7k", m("OV_TRIP_REF"), "GND", note="over-voltage trip level, lower")
    C(trip, "100n", m("OV_TRIP_REF"), "GND", note="over-voltage trip level filter")
    hi, lo, oc = m("OC_HI_REF"), m("OC_LO_REF"), m("OC_N")
    cmp = {"V+": "+3V3", "GND": "GND", "OUT1": oc, "OUT2": oc, "OUT3": oc, "OUT4": oc}
    part(trip, "U", "channel:LM339LV", "LM339LVPWR", FP["pw14"], datasheet=DS["LM339LV"], note=f"trip comparators 1, motor {n}",
         by_name={**cmp, "IN1+": hi, "IN1-": m("CURR_A"), "IN2+": m("CURR_A"), "IN2-": lo, "IN3+": hi, "IN3-": m("CURR_B"), "IN4+": m("CURR_B"), "IN4-": lo})
    C(trip, "100n", "+3V3", "GND", note="trip comparators 1 decoupling")
    part(trip, "U", "channel:LM339LV", "LM339LVPWR", FP["pw14"], datasheet=DS["LM339LV"], note=f"trip comparators 2 and over-voltage, motor {n}",
         by_name={**cmp, "IN1+": hi, "IN1-": m("CURR_C"), "IN2+": m("CURR_C"), "IN2-": lo, "IN3+": m("OV_TRIP_REF"), "IN3-": m("VBUS_SENSE"), "IN4+": hi, "IN4-": "GND"})
    C(trip, "100n", "+3V3", "GND", note="trip comparators 2 decoupling")
    R(trip, "3.3k", "+3V3", oc, note="pull-up: trip line")
    for i, (a, y) in enumerate(((oc, m("OC")), (m("OC"), m("OC_N_CLEAN"))), 1):
        part(trip, "U", "channel:SN74LVC1G14", "SN74LVC1G14DBVR", FP["sot5"], datasheet=DS["SN74LVC1G14"], note=f"trip, Schmitt inverter {i}",
             by_name={"A": a, "Y": y, "VCC": "+3V3", "GND": "GND", "N.C.": None})
        C(trip, "100n", "+3V3", "GND", note=f"trip inverter {i} decoupling")
    part(trip, "U", "channel:SN74LVC1G74", "SN74LVC1G74DCTR", FP["gate8"], datasheet=DS["SN74LVC1G74"], note=f"trip latch, motor {n}",
         by_name={"CLK": m("TRIP_RESET"), "D": "GND", "PRE_N": m("OC_N_CLEAN"), "CLR_N": "+3V3", "Q": m("TRIP"), "Q_N": m("TRIP_OK"), "VCC": "+3V3", "GND": "GND"})
    C(trip, "100n", "+3V3", "GND", note="trip latch decoupling")
    R(trip, "10k", m("TRIP_RESET"), "GND", note="pull-down: trip reset")
    # THE CHANNEL'S ENABLE: M<n>_EN is high only while the FPGA asks for THIS channel (M<n>_FPGA_EN), this channel has not
    # tripped, and the board as a whole may run (SYS_OK, below). Each channel has its own request so that a fault on one
    # motor does not stop the other: design decision (../decisions.md, 36).
    part(trip, "U", "channel:SN74LVC2G08", "SN74LVC2G08DCTR", FP["gate8"], datasheet=DS["SN74LVC2G08"], note=f"enable gates, motor {n}",
         by_name={"1A": m("FPGA_EN"), "1B": m("TRIP_OK"), "1Y": m("EN_REQ"), "2A": m("EN_REQ"), "2B": "SYS_OK", "2Y": m("EN"), "VCC": "+3V3", "GND": "GND"})
    C(trip, "100n", "+3V3", "GND", note="enable gates decoupling")
    R(trip, "4.7k", m("FPGA_EN"), "GND", note="pull-down: no request while the module is not driving")


for _n in CHANNELS:
    channel(_n)

# ---------------------------------------------------------------- the board's own: watchdog and "may run"
# ONE WATCHDOG for the board (as ../channel/circuit.py: SN74LVC1G123, 10 kohm and 100 nF, 1.0 to 1.1 ms). The FPGA
# changes WDT_KICK when a current-loop sum of channel 1 has finished and again when one of channel 2 has, in turn
# (fpga/dual/rtl/dual_top.v), so the kicks stop if either loop stops.
# SYS_OK = the watchdog is fed AND the stop line says run. RUN comes across the isolator (the CAN block, below).
# CUT against the old board: the "logic side lost for 15 ms" timer. The FPGA's own time-out on the command link (10 ms
# without a heartbeat: fpga/trial/rtl/safety.v) and the stop line cover it. Design decision (../decisions.md, 36).
part("system", "U", "channel:SN74LVC1G123", "SN74LVC1G123DCTR", FP["gate8"], datasheet=DS["SN74LVC1G123"], note="watchdog",
     by_name={"A": "GND", "B": "WDT_KICK", "CLR": "+3V3", "Q": "WDT_OK", "Cext": "WDT_C", "Rext/Cext": "WDT_RC", "VCC": "+3V3", "GND": "GND"})
R("system", "10k", "+3V3", "WDT_RC", note="watchdog time, resistor")
C("system", "100n", "WDT_C", "WDT_RC", note="watchdog time, capacitor")
C("system", "100n", "+3V3", "GND", note="watchdog decoupling")
R("system", "10k", "WDT_KICK", "GND", note="pull-down: no kick while the module is not driving")
part("system", "U", "channel:SN74LVC1G08", "SN74LVC1G08DBVR", FP["sot5"], datasheet=DS["SN74LVC1G08"], note="may-run gate",
     by_name={"A": "WDT_OK", "B": "RUN", "Y": "SYS_OK", "VCC": "+3V3", "GND": "GND"})
C("system", "100n", "+3V3", "GND", note="may-run gate decoupling")

# ---------------------------------------------------------------- block 7: CAN and the stop line, across the isolator
# A COPY of ../channel/circuit.py's "isolation, and the logic side", with the same parts and values. Kept isolated by
# Claude's choice, to be confirmed by the owner (../decisions.md, 36 h). Every IC pin below was read again from the
# maker's PDF on 2026-12-09: ../datasheet-log.md, "The two-channel board: CAN (block 7)". Pages are of these documents:
#   ISO = TI ISO776x, SLLSER1H     CAN = TI TCAN1044A-Q1, SLLSFJ3D     CANESD = TI ESD2CAN24-Q1, SLVSFW5D     GH = JST eGH.pdf
# "The far side" is the CAN cable's side of the isolator: its own 5 V and ground (+5V_F, GND_F) come in on the cable.
#
# THE ISOLATOR: TI ISO7763DW, three channels each way (ISO p5, figure 4-4 and table 4-1). Side 1 (pins 1 to 8) is the
# far side at the cable's 5 V, side 2 the battery side at 3.3 V: each side may be at 2.25 to 5.5 V (ISO p7). It is the
# version WITHOUT an F: an output goes HIGH when its input is open or its input side has no power (ISO p29, table 7-2).
# Every signal is arranged so that HIGH is the harmless level:
#   CAN_TX   high is "recessive" (the bus left alone). So a module that is loading, blank or unplugged, whose pin is
#            open, leaves the bus alone without a pull resistor of ours.
#   CAN_RX   high is recessive: with the far side dead the FPGA sees a quiet bus.
#   RUN      high is "run". It goes straight to the may-run gate above, not through the FPGA.
# WHAT THAT MEANS FOR THE STOP LINE, and it is the old board's behaviour too: a cable that is unplugged takes the far
# side's 5 V away with it, and the isolator's output then goes HIGH, which reads as "run". The stop line stops the
# bridge only while the far side has power. The old board had a second isolator channel and a 15 ms timer to catch
# "far side lost" in hardware; that is cut here (../decisions.md, 36 b), and what is left is the FPGA's own time-out on
# the command link (10 ms without a heartbeat), which is not hardware. NOT CHECKED by anything in this folder.
# THREE DIFFERENCES from the old board, all because of that cut and of what the FPGA design has pins for:
#   - channel C carried "far side lost". Its input is now tied to the far side's ground like the other unused inputs
#     and its output is left open. No reference, design decision.
#   - RUN is not also taken to the FPGA (fpga/dual/rtl/dual_top.v has no pin for it), so its 1 kohm is gone.
#   - CAN_RX keeps its 1 kohm into the module (CAN_RX_R is the socket's net). On the old board it limited the current
#     into an FPGA pin whose supply came up later than the isolator's. NOT VERIFIED for this module: whether its pins
#     need it has not been read. Value: no reference, design decision.
# 100 nF on each supply pin (ISO p31, p34).
part("can", "U", "Isolator:ISO7763DW", "ISO7763DW", FP["iso"], datasheet=DS["ISO776x"], note="the isolator",
     by_name={"Vcc1": "+5V_F", "GND1": "GND_F", "INA": "CAN_RX_F", "INB": "RUN_F", "INC": "GND_F", "OUTD": "CAN_TX_F", "OUTE": None, "OUTF": None,
              "Vcc2": "+3V3", "GND2": "GND", "OUTA": "CAN_RX", "OUTB": "RUN", "OUTC": None, "IND": "CAN_TX", "INE": "GND", "INF": "GND"})
C("can", "100n", "+5V_F", "GND_F", note="isolator decoupling, far side")
C("can", "100n", "+3V3", "GND", note="isolator decoupling, battery side")
R("can", "1k", "CAN_RX", "CAN_RX_R", note="into the module: CAN_RX")
# THE CAN DRIVER CHIP: TI TCAN1044AV (CAN p3, table 5-1): CAN FD to 5 Mbit/s (p1). VCC 4.5 to 5.5 V; VIO, which sets
# its logic levels, is tied to the same 5 V (1.7 to 5.5 V allowed: p4). STB to ground for normal mode: it has a pull-up
# inside, so left open the chip would sleep (p3, p16). If TXD is held low for 1.2 to 4.0 ms the chip lets go of the bus
# by itself (p8, p17). 100 nF at VCC and at VIO (p24). 4.7 uF for the far side as a whole: no reference, design decision.
part("can", "U", "channel:TCAN1044AV", "TCAN1044AVDRQ1", FP["soic8"], datasheet=DS["TCAN1044A"], note="CAN driver",
     by_name={"TXD": "CAN_TX_F", "RXD": "CAN_RX_F", "VCC": "+5V_F", "VIO": "+5V_F", "GND": "GND_F", "STB": "GND_F", "CANH": "CANH", "CANL": "CANL"})
C("can", "100n", "+5V_F", "GND_F", note="CAN driver decoupling, VCC")
C("can", "100n", "+5V_F", "GND_F", note="CAN driver decoupling, VIO")
C("can", "4.7u 10V", "+5V_F", "GND_F", FP["C0805"], note="far side bulk capacitor")
# TWO IDENTICAL CONNECTORS, wired pin to pin, so the cable can go on to the next board: JST GH 5-pin, which lock and go
# in one way only (GH p1: 1 A, 50 V). Each carries the far side's 5 V and ground, the two bus wires and the stop line.
# The pin order is the old board's: no reference, design decision. ONE CONNECTOR PAIR FOR BOTH MOTORS: the two channels
# are two CAN identifiers on one bus (../decisions.md, 36 j).
# The stop line is high to run. 10 kohm pulls it low at the connector, so a cable that is plugged in with its stop
# wire broken stops the bridge. 4.7 kohm then leads to the isolator.
# The 120 ohm end-of-bus resistor is fitted with a jumper, only on the last board of a cable.
# Protection diodes for the two bus wires at the connectors: TI ESD2CAN24 (CANESD p3: pins 1 and 2 the wires, 3 ground;
# 24 V working, p1).
for _i in (1, 2):
    part("can", "J", "Connector_Generic_MountingPin:Conn_01x05_MountingPin", f"CAN {_i}", FP["gh5"], datasheet=DS["JST-GH"], note=f"CAN connector {_i}",
         by_number={"1": "+5V_F", "2": "GND_F", "3": "CANH", "4": "CANL", "5": "RUN_F_IN", "MP": "GND_F"})
R("can", "10k", "RUN_F_IN", "GND_F", note="pull-down: stop if the stop wire is open")
R("can", "4.7k", "RUN_F_IN", "RUN_F", note="stop line series resistor")
R("can", "120", "CANH", "CAN_TERM", note="end-of-bus resistor")
part("can", "J", "Connector_Generic:Conn_01x02", "CAN END", FP["hdr2"], by_number={"1": "CAN_TERM", "2": "CANL"}, note="jumper: fit on the last board only")
part("can", "D", "channel:ESD2CAN24", "ESD2CAN24DBZRQ1", FP["dbz"], datasheet=DS["ESD2CAN24"], note="CAN protection diodes",
     by_number={"1": "CANH", "2": "CANL", "3": "GND_F"})
# NOT DRAWN, AND THE BOARD IS LESS PROTECTED WITHOUT THEM: the old board's two diodes against a wrong plug (its audit fix
# 1.7): a 5.1 V Zener (Nexperia BZX84-C5V1) from the stop line to the far side's ground after the 4.7 kohm, and a surge
# diode (Littelfuse SMBJ5.0A) across the far side's 5 V. Both makers' sites refused the download on 2026-12-09, so
# neither datasheet could be read again, and a part is not drawn here unread. Until they are drawn: more than 5.5 V on
# the stop wire puts the isolator's input above its limit of its supply + 0.5 V (ISO p6), held back only by the
# 4.7 kohm; and nothing takes a surge on the 5 V. The resistor is already where the Zener needs it.

# Nets ERC cannot see a driver for. VBUS, GND and +3V3 will come from the entry and supply blocks. The far side's 5 V and
# ground come in on the CAN cable.
POWER_FLAGS = ["VBUS", "GND", "+3V3", "+5V_F", "GND_F"] + [f"M{n}_+3V3_ADC" for n in CHANNELS]

# THE NETS THAT WAIT FOR A BLOCK NOT DRAWN YET, for each channel. Until they are joined, ERC reports each input among them
# as not driven: schematic.py counts exactly these and fails on any other.
WAITING = {
    "the module's socket": [f"INH_{p}" for p in PHASES] + [f"INL_{p}" for p in PHASES] + ["SCLK", "MOSI", "MISO", "MISO2", "CS_DRV", "CS_ADC", "nFAULT",
                                                                                         "TRIP", "TRIP_RESET", "FPGA_EN"],
    "the sensor port": ["TEMP_MOTOR_IN"],
}
# The board's own nets, not a channel's. RUN no longer waits: the isolator drives it. CAN_TX and CAN_RX_R are the CAN
# block's two wires to the module.
WAITING_BOARD = {"the module's socket": ["WDT_KICK", "CAN_TX", "CAN_RX_R"]}
