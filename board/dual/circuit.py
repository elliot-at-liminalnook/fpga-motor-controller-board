"""The cut-down board: TWO motor channels and one socket for an FPGA module.

Decided by the owner on 2026-12-09 (../features.md, "the board is cut down"). This file is being written one
block at a time; ../channel/circuit.py stays as it was, as the full single-channel board the parts were proven on.

DRAWN SO FAR (blocks 1, 2, 3, 5, 6, 7 and 8): CAN and the stop line with their isolator (block 7), each channel's
encoder port (block 8), the supplies (block 3) and the module's socket (block 2), all four at the end; and what each channel keeps unchanged from ../channel/circuit.py: the three half-bridges, the
gate driver, the current amplifiers, the filters and the two converters, and the gates that take the six switch
commands low on a trip. Every sentence of reasoning and every datasheet page for these is in ../channel/circuit.py
and ../datasheet-log.md and is not repeated here; only what DIFFERS is explained.

NOT DRAWN YET, so this is not a circuit that can work: the battery entry (fuse and switch), the module's start-up
resistors, and the two CAN protection diodes. They are listed in NOT_DRAWN at the end. No net waits for a block now.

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
    # block 8 (the encoder ports): ../datasheet-log.md, "The two-channel board: the encoder ports".
    "AM26LV32E": "https://www.ti.com/lit/ds/symlink/am26lv32e.pdf", "TPS2553": "https://www.ti.com/lit/ds/symlink/tps2553.pdf",
    # block 3 (the supplies): ../datasheet-log.md, "The two-channel board: the supplies".
    "LM5164": "https://www.ti.com/lit/ds/symlink/lm5164.pdf", "TPS62933": "https://www.ti.com/lit/ds/symlink/tps62933.pdf",
    "TLV62569": "https://www.ti.com/lit/ds/symlink/tlv62569.pdf", "SRN8040TA": "https://www.bourns.com/docs/product-datasheets/srn8040ta.pdf",
    "SRP7028A": "https://www.bourns.com/docs/product-datasheets/srp7028a.pdf", "SRP4020TA": "https://www.bourns.com/docs/product-datasheets/srp4020ta.pdf",
    # block 2 (the module's socket): ../datasheet-log.md, "The two-channel board: the module's socket".
    "DF40": "https://www.hirose.com/en/product/series/DF40",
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
    # block 8 (the encoder ports): likewise
    "gh10": "Connector_JST:JST_GH_BM10B-GHS-TBT_1x10-1MP_P1.25mm_Vertical", "pw16": "channel:TI_PW0016A_TSSOP-16_4.4x5mm_P0.65mm",
    "sot6": "channel:TI_DBV0006A_SOT-23-6", "jumper": "Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm",
    # block 3 (the supplies): likewise
    "dda": "Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm", "drl": "channel:TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm", "ddc": "channel:TI_DDC0006A_SOT-23-6_Thin",
    "L": "Inductor_SMD:L_Bourns_SRN8040TA", "srp7028": "Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm", "srp4020": "channel:L_Bourns_SRP4020TA_4.45x4.06mm",
    # block 2 (the module's socket). THE SOCKET'S FOOTPRINT DOES NOT EXIST: KiCad's library has none for the 60-pin DF40 and
    # none has been drawn from Hirose's drawing. The name below is a placeholder that says so; nothing can be laid out on it.
    "df40": "dual:Hirose_DF40C-60DS-0.4V_51_NOT_DRAWN_YET", "hdr6": "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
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
    "AM26LV32E": {}, "TPS2553": {},
    "LM5164": {"SW": "passive", "BST": "passive", "RON": "passive", "PGOOD": "od"}, "TPS62933": {"SW": "passive", "BST": "passive", "SS": "passive", "RT": "passive"},
    "TLV62569": {"SW": "passive", "PG": "od"},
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
    R(sense, "10k", "+3V3", m("TEMP_MOTOR_IN"), note="with the motor's own thermistor")       # it comes in on the encoder connector, pin 9 (block 8)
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
# SYS_OK = the watchdog is fed AND the stop line says run. RUN comes across the isolator (the CAN block, below), and is
# high only while the cable's side of the isolator has power as well.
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
#   RUN_ISO  high is "run". It goes to the may-run gate above through the far-side gate (below), not through the FPGA.
# THE STOP LINE WHEN THE FAR SIDE HAS NO POWER (fixed on 2026-12-09, after a review). A cable that is unplugged, or whose
# 5 V wire is broken, leaves the far side without power, and every output of this isolator then goes HIGH (ISO p29,
# table 7-2, "Default mode: when VCCI is unpowered"). For the stop line HIGH is "run": as first drawn here, pulling
# the cable out READ AS "RUN". The fix uses the isolator's third channel towards the battery side, C:
#   - its input (INC) is tied to the far side's ground. While the far side has power the output follows it: LOW.
#     When the far side has none the output goes to its default: HIGH. So OUTC is "far side lost": FAR_LOST.
#   - a Schmitt inverter (SN74LVC1G14) makes FAR_OK from it, and an AND gate (SN74LVC1G08) makes
#     RUN = RUN_ISO AND FAR_OK, where RUN_ISO is the stop line as it leaves the isolator.
#   RUN, the net the may-run gate above reads, is now high only if the far side has power AND the stop line is high.
#   The two gates are at the end of this file ("the stop line's far-side gate") so that no other part is renamed.
# The isolator is NOT changed for its F version, whose outputs default LOW: that would also make the CAN driver's
# TXD low, which is "dominant", whenever the battery side is off, and hold the whole bus (the chip gives up only
# after 1.2 to 4.0 ms each time: CAN p8).
# WHAT THIS COSTS IN BEHAVIOUR: losing the cable now turns BOTH gate drivers off at once, through SYS_OK. The motors
# coast; there is no ramp down. The old board waited 15 ms first so that its FPGA could ramp down; that timer stays
# cut (../decisions.md, 36 b, which this fix goes against in part: for the owner to confirm).
# NOT COVERED: while the far side's supply is between 1.7 and 2.25 V the outputs are "undetermined" (ISO p29, note 1),
# so a cable's 5 V that sags to there, and no lower, may read as either. And "a strongly driven input signal can weakly
# power the floating VCC" (note 2): the stop wire held high with the 5 V wire broken feeds the input only through
# 4.7 kohm, which is not strong, but what the far side's supply then sits at has not been worked out.
# NOT CHECKED BY SIMULATION: the rig drives RUN itself. check.py, part 7, works the four cases through the parts drawn.
# TWO DIFFERENCES from the old board, because of what the FPGA design has pins for:
#   - RUN is not also taken to the FPGA (fpga/dual/rtl/dual_top.v has no pin for it), so its 1 kohm is gone.
#   - CAN_RX keeps its 1 kohm into the module (CAN_RX_R is the socket's net). On the old board it limited the current
#     into an FPGA pin whose supply came up later than the isolator's. NOT VERIFIED for this module: whether its pins
#     need it has not been read. Value: no reference, design decision.
# 100 nF on each supply pin (ISO p31, p34).
part("can", "U", "Isolator:ISO7763DW", "ISO7763DW", FP["iso"], datasheet=DS["ISO776x"], note="the isolator",
     by_name={"Vcc1": "+5V_F", "GND1": "GND_F", "INA": "CAN_RX_F", "INB": "RUN_F", "INC": "GND_F", "OUTD": "CAN_TX_F", "OUTE": None, "OUTF": None,
              "Vcc2": "+3V3", "GND2": "GND", "OUTA": "CAN_RX", "OUTB": "RUN_ISO", "OUTC": "FAR_LOST", "IND": "CAN_TX", "INE": "GND", "INF": "GND"})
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

# ---------------------------------------------------------------- block 8: one encoder port for each channel
# An encoder tells the FPGA where the rotor is: two square waves a quarter step apart (A and B) and one pulse a turn (Z).
# A COPY of one of ../channel/circuit.py's two encoder ports, with the same parts and values, for each motor. Claude's
# choices, to be confirmed by the owner (../decisions.md, 36 i): one port per channel, no Hall port, the supply fixed
# at 5 V. Every IC pin was read again from the maker's PDF on 2026-12-09: ../datasheet-log.md, "The two-channel board:
# the encoder ports (block 8)". Pages are of:   RX = TI AM26LV32E, SLLS849E     LIM = TI TPS2553, SLVS841G     GH = JST eGH.pdf
# Added after everything else, so that every part drawn before keeps its name.
#
# THE RECEIVER: TI AM26LV32EIPWR, four differential receivers on 3.3 V (RX p3, table 5-1). An input pair may sit anywhere
# from -7 to +7 V and is read as high or low once the two wires differ by 0.2 V (RX p4, p5), so a 5 V encoder is
# within its range. Enabled for good: G high, G_N low (RX p9, table 8-1). The fourth receiver is unused, its inputs
# left open, for which the output is defined (high: RX p9). 100 nF at its supply (RX p11).
# Each pair has 120 ohm across it through a solder jumper that is made at the factory (for a differential encoder),
# and a bias: + pulled up by 4.7 kohm, - held at 1.65 V by 4.7 kohm each way. Cut the jumper and a single-ended encoder
# (A, B, Z against ground; open collector, or driving up to 5 V) works on the + pins alone.
# NOT COVERED: with the jumper made and the cable unplugged, the two inputs are within 0.2 V of each other and the
# output is not defined (RX p9: "?"; the part is fail-safe for OPEN inputs only, p1 and p8). The FPGA must judge a
# missing encoder from the signals. ../channel/blocks.py's sum for the bias is of these values but reads the other board.
#
# THE ENCODER'S SUPPLY: the board's 5 V (a net that waits for the supplies, block 3) through a TI TPS2553DBVR for each
# port, so that a short on one motor's cable does not take the other's encoder, or the 5 V rail, with it. Limited to
# 499 / 551 / 610 mA (least / typical / most) by 47.5 kohm on ILIM (LIM p16 and p17, equations 1 to 3), under the
# connector's 1 A (GH p1). 100 nF at IN (LIM p4, p21); 10 uF at OUT as the old board (no reference, design decision).
# TWO DIFFERENCES from the old board, because the FPGA design has no pins for them:
#   - EN is tied to the 5 V: the port is on whenever the board is (EN is high from 1.1 V and may be at up to 6.5 V:
#     LIM p5). The old board switched it from the FPGA.
#   - FAULT is left open: nothing tells the FPGA that the supply is in its limit. It sees the encoder's signals stop.
#   Both are design decisions with no reference. The old board's choice between 5 V and 3.3 V is cut (36 i).
#
# THE CONNECTOR: JST GH 10-pin, locking and keyed (GH p1: 1 A, 50 V). 1 the 5 V, 2 ground, 3/4 A+/A-, 5/6 B+/B-,
# 7/8 Z+/Z-: the old board's first eight pins. Pins 9 and 10 carried an absolute encoder's clock there; that is cut,
# and they now carry THE MOTOR'S THERMISTOR and its ground return (to the sensing block's 10 kohm pull-up and 1 kohm).
# On the old board the thermistor came in on the Hall port, which is gone. CLAUDE'S CHOICE, not the owner's, and it
# has a cost: a motor whose thermistor and encoder are on separate cables needs them joined into one plug.
def encoder_port(n):
    def m(net):
        return f"M{n}_{net}"
    enc = f"encoder{n}"
    part(enc, "U", "channel:TPS2553", "TPS2553DBVR", FP["sot6"], datasheet=DS["TPS2553"], note=f"encoder supply switch, motor {n}",
         by_name={"IN": "+5V", "GND": "GND", "EN": "+5V", "FAULT": None, "ILIM": m("ENC_ILIM"), "OUT": m("+5V_ENC")})
    R(enc, "47.5k 1%", m("ENC_ILIM"), "GND", note="encoder supply current limit")
    C(enc, "100n", "+5V", "GND", note="encoder supply switch input")
    C(enc, "10u 10V", m("+5V_ENC"), "GND", FP["C0805"], note="encoder supply output")
    part(enc, "J", "Connector_Generic_MountingPin:Conn_01x10_MountingPin", f"MOTOR {n} ENCODER", FP["gh10"], datasheet=DS["JST-GH"], note=f"encoder connector, motor {n}",
         by_number={"1": m("+5V_ENC"), "2": "GND", "3": m("ENC_AP"), "4": m("ENC_AN"), "5": m("ENC_BP"), "6": m("ENC_BN"),
                    "7": m("ENC_ZP"), "8": m("ENC_ZN"), "9": m("TEMP_MOTOR_IN"), "10": "GND", "MP": "GND"})
    rx = {"G": "+3V3", "G_N": "GND", "VCC": "+3V3", "GND": "GND", "4A": None, "4B": None, "4Y": None}
    for ch, sig in ((1, "A"), (2, "B"), (3, "Z")):
        p_net, n_net = m(f"ENC_{sig}P"), m(f"ENC_{sig}N")
        rx.update({f"{ch}A": p_net, f"{ch}B": n_net, f"{ch}Y": m(f"ENC_{sig}")})
        part(enc, "JP", "Jumper:SolderJumper_2_Bridged", "made: cut for single-ended", FP["jumper"], by_number={"1": p_net, "2": m(f"ENC_{sig}T")},
             note=f"encoder {sig} termination jumper")
        R(enc, "120", m(f"ENC_{sig}T"), n_net, note=f"encoder {sig} termination")
        R(enc, "4.7k", "+3V3", p_net, note=f"encoder {sig} bias, +")
        R(enc, "4.7k", "+3V3", n_net, note=f"encoder {sig} bias, - upper")
        R(enc, "4.7k", n_net, "GND", note=f"encoder {sig} bias, - lower")
    part(enc, "U", "channel:AM26LV32E", "AM26LV32EIPWR", FP["pw16"], datasheet=DS["AM26LV32E"], note=f"encoder receivers, motor {n}", by_name=rx)
    C(enc, "100n", "+3V3", "GND", note="encoder receivers decoupling")


for _n in CHANNELS:
    encoder_port(_n)

# ---------------------------------------------------------------- block 3: the supplies
# From the battery's bus to the two rails the board uses, in three steps, each a "buck" regulator (a switch and a coil
# that turn a higher voltage into a lower one with little loss):   VBUS -> 12 V -> 5 V -> 3.3 V.
# A COPY of ../channel/circuit.py's "the supplies": the same three regulators, coils and values. Every IC pin was read
# again from the maker's PDF on 2026-12-09: ../datasheet-log.md, "The two-channel board: the supplies (block 3)".
#   BK12 = TI LM5164, SNVSAU4D     BK5 = TI TPS62933, SLUSEA4D     BK3 = TI TLV62569, SLVSDG1C
#   SRN, SRP70, SRP40 = Bourns SRN8040TA, SRP7028A, SRP4020TA
# CUT against the old board: the 1.1 V and 2.5 V regulators (the old FPGA's own rails: the module makes its own from
# 5 V), and the switch-over to a USB cable's 5 V (this board has no USB socket). So the 5 V regulator's coil feeds the
# 5 V rail directly, and the 3.3 V regulator's "power good" output, which used to start the other two, is left open
# (allowed: BK3 p3).
# 12 V IS ONLY A STEP ON THE WAY: nothing on this board uses it. It is there because the 5 V regulator takes 30 V at
# most (BK5 p6) and the one that takes the bus gives 1 A at most (BK12 p1), too little at 5 V for the load below.
#
# THE LOADS, BY HAND (check.py, part 5, adds the same rows up again from LOADS below and fails if a rail is over).
# Every figure is the datasheet's MOST where it gives one. "Allowance" and "ASSUMED" rows have no datasheet behind them.
#   3.3 V, for EACH channel:                                                        mA
#     3 current amplifiers, 2.6 each (INA240 p5)                                    7.8
#     2 converters, 0.60 analog + 0.56 digital each (ADS7038 p6)                    2.3
#     2 comparator packages, 4 x 0.05 each (LM339LV p12, its own table 5.11)        0.4
#     the encoder receiver (AM26LV32E p5)                                          17.0
#     13 logic packages at 0.01, and 6 filter switches whose control input is
#       not at a rail, 0.5 more each (the logic datasheets' ICC and delta-ICC)      3.1
#     pull resistors and dividers, each at its worst, by Ohm's law                  8.9
#     the gate driver's VREF pin, at most; given at 5 V, ours is 3.3 V (DRV8353 p15) 2.5
#                                                                         a channel 42.1,  two: 84.1
#   3.3 V, the board's own:
#     the isolator's battery side, inputs low (ISO p16)                             8.4
#     watchdog (SN74LVC1G123 p5: 0.28 working) and its 10 kohm, may-run gate        0.6
#     the module's I/O banks: ASSUMED, the old board's allowance for its FPGA      50.0
#                                                                3.3 V in all:    143 mA.  Regulator: 2 A (BK3 p1, p8)
#   5 V:
#     2 encoder ports, each at its switch's limit, 610 mA at most (block 8)      1220
#     the module: ASSUMED. Sipeed's specification gives no current ("depends on
#       actual operating conditions", section 1.2). The old board's figure for
#       its own FPGA's core and auxiliary rails, 0.69 W, at 85 %: 163 mA; taken as 200
#     the 3.3 V regulator: 143 mA x 3.3 V / 85 % / 5 V                            111
#                                                                  5 V in all:   1531 mA.  Regulator: 3 A (BK5 p3)
#   12 V:  the 5 V regulator: 1.531 A x 5 V / 85 % / 12 V                         751 mA.  Regulator: 1 A (BK12 p1)
#   From the bus at 50.4 V: 0.75 A x 12 V / 85 % = 10.6 W, 0.21 A. All of this is with BOTH encoder cables shorted.
#   With two encoders drawing 50 mA each (a guess: none is chosen) the 5 V rail carries 0.41 A and the 12 V rail 0.2 A.
#   85 % for each regulator is an ALLOWANCE: no efficiency curve was read at these loads.
# THE PEAKS, which are what a regulator's limit and a coil's rating are about. A buck's coil current rises and falls
# around the load current by half its "ripple" each way: ripple = Vout x (1 - Vout / Vin) / (frequency x inductance).
#   12 V: 12 x (1 - 12/75) / (300 kHz x 68 uH) = 0.49 A at 75 V in (more than this board's bus reaches: it trips at
#         60.3 V). Peak 0.75 + 0.25 = 1.00 A. The regulator's limit is 1.25 A at least (BK12 p6); the coil carries
#         1.65 A and saturates at 1.75 A (SRN p1). So 0.75 A fits, with 0.25 A to spare. THIS IS THE TIGHT RAIL: at
#         the regulator's headline 1 A the peak would touch its lowest limit, so 1 A is not to be planned on.
#         Its shortest on-time, at 75 V: 100 kohm / (75 V x 2.5) = 0.53 us (BK12 p12 eq. 11), over the 50 ns least (p4).
#   5 V:  5 x (1 - 5/12) / (500 kHz x 6.8 uH) = 0.86 A. Peak 1.53 + 0.43 = 1.96 A. Limit 4.2 A at least (BK5 p6);
#         coil 4.5 A, saturates at 8 A (SRP70 p1).
#   3.3 V: 3.3 x (1 - 3.3/5) / (1.5 MHz x 2.2 uH) = 0.34 A. Peak 0.14 + 0.17 = 0.31 A. Limit 3 A at least (BK3 p5);
#         coil 4.0 A, saturates at 6.0 A (SRP40 p1). This regulator is far larger than the
#         load: kept because it is the part already proven, not because the load needs it.
# NOT CHECKED: how hot the 12 V regulator runs at 0.75 A from 50 V; the rails' order at power-up and whether the module
# minds; the regulators' behaviour into the encoder switches' limit.
LOADS = {       # (what, how many, mA each, where the figure comes from). check.py part 5 counts the parts and adds these up.
    "+3V3": [("INA240", 6, 2.6, "INA240 p5"), ("ADS7038", 4, 1.16, "ADS7038 p6"), ("LM339LV", 4, 0.2, "LM339LV p12"), ("AM26LV32E", 2, 17.0, "AM26LV32E p5"),
             ("logic packages, a channel's", 2, 3.13, "ICC 10 uA x 13, delta-ICC 500 uA x 6"), ("pull resistors and dividers, a channel's", 2, 8.9, "by hand"),
             ("DRV8353RS", 2, 2.5, "DRV8353 p15, IVREF at most, at 5 V"), ("ISO7763DW", 1, 8.4, "ISO7763 p16"), ("watchdog and may-run gate", 1, 0.6, "SN74LVC1G123 p5, by hand"),
             ("the module's I/O banks", 1, 50.0, "ASSUMED")],
    "+5V": [("TPS2553", 2, 610.0, "TPS2553 p16 eq. 1"), ("the module", 1, 200.0, "ASSUMED")],
}
EFFICIENCY = 0.85       # allowance
RATED = {"+3V3": 2000.0, "+5V": 3000.0, "+12V": 1000.0}       # mA: BK3 p1, BK5 p3, BK12 p1
PEAK_LIMIT_12V = 1250.0       # mA, the 12 V regulator's peak limit at least (BK12 p6)

# 12 V: TI LM5164DDAR, 6 to 100 V in, 1 A (BK12 p1, p4; pins p3). The values are TI's own 12 V design (BK12 p16 figure
# 7-1, p17 table 7-1) at 300 kHz: RON 100 kohm (p12 eq. 12, p17), feedback 453 kohm over 49.9 kohm on its 1.2 V
# reference (p5: 12.09 V), ripple injection 453 kohm and 3.3 nF with 56 pF to FB (p19), 2.2 nF from BST to SW (p3).
# Coil 68 uH, TI's value, on a Bourns SRN8040TA-680M. EN/UVLO joined to VIN (allowed: p14; rated 100 V, p4): on
# whenever the bus is. PGOOD open. Input and output capacitors: the old board's values.
part("supply", "U", "channel:LM5164", "LM5164DDAR", FP["dda"], datasheet=DS["LM5164"], note="12 V regulator",
     by_name={"VIN": "VBUS", "EN/UVLO": "VBUS", "GND": "GND", "EP": "GND", "RON": "BK12_RON", "FB": "BK12_FB", "BST": "BK12_BST", "SW": "BK12_SW", "PGOOD": None})
for _i in range(2):
    C("supply", "2.2u 100V X7R", "VBUS", "GND", FP["C1210"], note=f"12 V regulator input, {_i + 1} of 2")
R("supply", "100k", "BK12_RON", "GND", note="12 V regulator on-time")
C("supply", "2.2n 50V", "BK12_BST", "BK12_SW", note="12 V regulator boot capacitor")
part("supply", "L", "Device:L", "SRN8040TA-680M 68u 1.65A", FP["L"], by_number={"1": "BK12_SW", "2": "+12V"}, datasheet=DS["SRN8040TA"], note="12 V regulator inductor")
R("supply", "453k", "+12V", "BK12_FB", note="12 V feedback, upper")
R("supply", "49.9k", "BK12_FB", "GND", note="12 V feedback, lower")
R("supply", "453k", "BK12_SW", "BK12_RA", note="12 V ripple injection, resistor")
C("supply", "3.3n", "BK12_RA", "+12V", note="12 V ripple injection, capacitor")
C("supply", "56p C0G", "BK12_RA", "BK12_FB", note="12 V ripple injection, coupling")
for _i in range(2):
    C("supply", "22u 25V X7R", "+12V", "GND", FP["C1210"], note=f"12 V output, {_i + 1} of 2")
# 5 V: TI TPS62933DRLR, 3.8 to 30 V in, 3 A (BK5 p1, p3, p6; pins p3 and p4). 500 kHz with RT open (p3); EN open: enabled
# (p3). Feedback 53.6 kohm over 10.2 kohm on its 0.8 V reference: 5.004 V (TI's own 5 V example, p28, p29). 6.8 uH (p31)
# on a Bourns SRP7028A-6R8M. 10 uF and 100 nF in (p32), 100 nF from BST to SW (p29), 33 nF soft start, about 5 ms (p29).
# 2 x 22 uF out: the old board's value.
part("supply", "U", "channel:TPS62933", "TPS62933DRLR", FP["drl"], datasheet=DS["TPS62933"], note="5 V regulator",
     by_name={"VIN": "+12V", "EN": None, "RT": None, "GND": "GND", "SW": "BK5_SW", "BST": "BK5_BST", "SS": "BK5_SS", "FB": "BK5_FB"})
C("supply", "10u 25V", "+12V", "GND", FP["C0805"], note="5 V regulator input, 10u")
C("supply", "100n 25V", "+12V", "GND", note="5 V regulator input, 100n")
C("supply", "100n", "BK5_BST", "BK5_SW", note="5 V regulator boot capacitor")
C("supply", "33n", "BK5_SS", "GND", note="5 V regulator soft start")
part("supply", "L", "Device:L", "SRP7028A-6R8M 6.8u 4.5A", FP["srp7028"], by_number={"1": "BK5_SW", "2": "+5V"}, datasheet=DS["SRP7028A"], note="5 V regulator inductor")
R("supply", "53.6k", "+5V", "BK5_FB", note="5 V feedback, upper")
R("supply", "10.2k", "BK5_FB", "GND", note="5 V feedback, lower")
for _i in range(2):
    C("supply", "22u 10V", "+5V", "GND", FP["C1210"], note=f"5 V output, {_i + 1} of 2")
# 3.3 V: TI TLV62569PDDCR, 2.5 to 5.5 V in, 2 A, 1.5 MHz (BK3 p1, p4; pins p3). Feedback 453 kohm over 100 kohm on its
# 0.6 V reference: 3.318 V (p4; p9 eq. 2), with 6.8 pF across the upper resistor (p9). 2.2 uH and 10 uF (p8; p9 table
# 4) on a Bourns SRP4020TA-2R2M; 4.7 uF in (p10).
# THE TWO CAPACITORS ARE TI'S OWN, BY KIND: 10 uF and 4.7 uF, both 10 V, X7R, 0805 (p8, the example's parts list). Until
# a review on 2026-12-09 the output one was "10u 6.3V" with no kind named, as on the old board. It matters: a ceramic
# capacitor loses capacitance with voltage across it, more so a lower-voltage or poorer kind, and table 4 already
# counts on the real figure being as little as half the printed one (p9, note 2; "X7R or X5R" is asked for, p10).
# NOT READ: any capacitor maker's own curve for the part that will be bought. EN to the 5 V rail (it may not be left open: p3; rated 6 V): the
# 3.3 V starts when the 5 V does.
part("supply", "U", "channel:TLV62569", "TLV62569PDDCR", FP["ddc"], datasheet=DS["TLV62569"], note="3.3 V regulator",
     by_name={"VIN": "+5V", "EN": "+5V", "GND": "GND", "SW": "BK33_SW", "FB": "BK33_FB", "PG": None})
C("supply", "4.7u 10V X7R", "+5V", "GND", FP["C0805"], note="3.3 V regulator input")
part("supply", "L", "Device:L", "SRP4020TA-2R2M 2.2u 4A", FP["srp4020"], by_number={"1": "BK33_SW", "2": "+3V3"}, datasheet=DS["SRP4020TA"], note="3.3 V regulator inductor")
R("supply", "453k", "+3V3", "BK33_FB", note="3.3 V feedback, upper")
R("supply", "100k", "BK33_FB", "GND", note="3.3 V feedback, lower")
C("supply", "6.8p C0G", "+3V3", "BK33_FB", note="3.3 V feedback, feed-forward")
C("supply", "10u 10V X7R", "+3V3", "GND", FP["C0805"], note="3.3 V regulator output")

# ---------------------------------------------------------------- block 2: the module's socket
# The FPGA is on a bought module, Sipeed's Tang Primer 25K, which plugs into two 60-pin board-to-board connectors on
# this board. This block is those two connectors (J1 and J2 in Sipeed's naming), the module's supplies, a header for
# programming it, and the choice of which module pin each of the board's 41 signals goes to.
#
# WHERE THE PINOUT COMES FROM, and how far it can be trusted:
#   - "Sipeed Tang Primer 25K Specification v1.0", section 3 "Description of pinout": for every pin of J1 and J2, the
#     FPGA ball, its bank, the bank's voltage and any second job. It is Sipeed's document, but THE COPY READ IS A
#     DISTRIBUTOR'S (akizukidenshi.com; ../features.md says so). Sipeed's own download site (dl.sipeed.com) serves
#     its files through a page that needs a browser, and was not scripted around. So the table below has NOT been
#     compared with a file from Sipeed's own site. MODULE_IO and MODULE_OTHER are that table, taken from the PDF's
#     text by script (120 pins, 75 of them FPGA pins, as the specification counts them).
#   - Sipeed's own page (wiki.sipeed.com, the Tang Primer 25K page), fetched 2026-12-09, agrees as far as it goes:
#     "2x60P BTB" and 75 general pins. It has no pin table.
#   - The connectors: the specification's section 1.2 names DF40C-60DP-0.4V(51) on the module and
#     DF40C-60DS-0.4V(51) on the base board. Hirose's DF40 catalogue (from hirose.com, 2026-12-09): the
#     DF40C-60DS-0.4V is a 60-position receptacle for a 1.5 mm stacking height (p8); 0.3 A a contact, 50 V (p5).
# NOT VERIFIED, AND IT MATTERS BEFORE ANY LAYOUT: WHICH PAD IS PIN 1. Hirose's catalogue says of these connectors
# "This connector has no polarity" (p8, p14, notes): the part itself does not say which end is pin 1 and will mate
# either way round. Which pad of each socket is Sipeed's pin 1, and how far apart and which way round J1 and J2 sit,
# is in Sipeed's drawings (their "PCB Lib" and "Designator drawing" folders), which were not fetched. The pin NUMBERS
# below are the specification's; where each number is on the board is not known yet.
#
# THE MODULE'S SUPPLIES, as the specification's section 1.4 asks ("Minimum System Requirements"):
#   1. the main supply: J2 pins 52 to 60 (even), "VDD_5V0 Input", 3.6 to 5.5 V: the board's +5V. Five contacts at
#      0.3 A each (Hirose p5) against the 200 mA ASSUMED for the module in the load sum above.
#   2. the three bank supplies, which set the voltage of 58 of the pins: VCCIO0/1 (J1 24, 26), VCCIO2/3 (J2 2, 4) and
#      VCCIO6/7 (J1 29, 31). All three to +3V3, so every signal on this board is at 3.3 V.
#   3. "Reasonably configure READY, DONE, and JTAG_TCK through resistors on the Mainboard": NOT DRAWN. The text gives
#      no values and no direction (up or down); they are in the schematic of Sipeed's own base board, which was not
#      fetched. READY (J1 17), DONE (J1 25), RECONFIG (J2 13) and CLKHOLD_N (J2 17) are left open and no signal of ours
#      uses them. UNTIL THIS IS DRAWN THE MODULE MAY NOT START.
#   The module's own outputs (1.8 V, 2.5 V, 3.3 V: J2 38 to 50, even) are left open: no current is stated for them, and
#   its 3.3 V must not be joined to ours (two regulators on one rail). The camera-link pins (MIPI, J2) are left open.
#   Every ground pin, 17 in all, goes to GND.
#   Capacitors at the socket: 100 nF at each bank supply's pins, 10 uF and 100 nF at the 5 V pins. No reference,
#   design decision: the specification asks for none.
#
# WHICH PIN CARRIES WHAT. The rules: no pin with a start-up or programming job; each channel on one connector and
# one group of banks, so that its tracks can leave the socket together; the board's three signals apart from both.
#   motor 1: J2, banks 2 and 3 (sixteen pins, J2 6 to 36 even) and three pins of bank 5, which is fixed at 3.3 V
#   motor 2: J1, banks 7 and 6
#   the board's own (CAN, the watchdog): J1, bank 1, on three pins with no clock job
#   the pins of banks 0 and 1 that can take a clock in (J1 4 to 13) are left free.
# NOT VERIFIED: whether any of these pins is restricted in use by its second job (clock or PLL inputs: many of bank
# 2, 3 and 7's pins have one) or by Gowin's rules for the GW5A-25; Gowin's own pin list has not been read. Whether
# the open-source tools accept these balls has not been tried: nothing has been built for this FPGA yet.
# NOT HERE: the FPGA's clock. dual_top.v takes "clk" as 36 MHz and says its generator is not written. The
# specification's table shows no clock on the connectors; what oscillator the module carries, and on which ball, has
# not been read.
#
# THE TABLE FOR THE FPGA'S CONSTRAINT FILE: dual_top.v's port, this board's net, the socket pin, the FPGA's ball.
# check.py, part 6, makes this table again from PORT_OF and the socket's nets and fails if it differs from these lines.
# (bit 0 of a two-bit port is motor 1; inh and inl hold motor 1 in bits 2:0, phase A in the lowest: fpga/dual/rtl/dual_top.v)
#   port           net             socket      ball      bank
# TABLE-BEGIN
#   inh[0]         M1_INH_A        J2 pin 6   ball L2   bank 2
#   inl[0]         M1_INL_A        J2 pin 8   ball L1   bank 2
#   inh[1]         M1_INH_B        J2 pin 10  ball K1   bank 2
#   inl[1]         M1_INL_B        J2 pin 12  ball K2   bank 2
#   inh[2]         M1_INH_C        J2 pin 14  ball J4   bank 2
#   inl[2]         M1_INL_C        J2 pin 16  ball K4   bank 2
#   fpga_en[0]     M1_FPGA_EN      J2 pin 18  ball G2   bank 2
#   trip[0]        M1_TRIP         J2 pin 20  ball G1   bank 2
#   trip_reset[0]  M1_TRIP_RESET   J2 pin 22  ball L4   bank 2
#   nfault[0]      M1_nFAULT       J2 pin 24  ball L3   bank 2
#   adc_sclk[0]    M1_SCLK         J2 pin 26  ball J1   bank 2
#   adc_mosi[0]    M1_MOSI         J2 pin 28  ball J2   bank 2
#   adc_miso_a[0]  M1_MISO         J2 pin 30  ball G4   bank 3
#   adc_miso_b[0]  M1_MISO2        J2 pin 32  ball H4   bank 3
#   adc_cs_n[0]    M1_CS_ADC       J2 pin 34  ball H1   bank 3
#   cs_drv_n[0]    M1_CS_DRV       J2 pin 36  ball H2   bank 3
#   enc_a[0]       M1_ENC_A        J2 pin 5   ball C2   bank 5
#   enc_b[0]       M1_ENC_B        J2 pin 11  ball A1   bank 5
#   enc_z[0]       M1_ENC_Z        J2 pin 3   ball B2   bank 5
#   inh[3]         M2_INH_A        J1 pin 30  ball L6   bank 7
#   inl[3]         M2_INL_A        J1 pin 32  ball K6   bank 7
#   inh[4]         M2_INH_B        J1 pin 34  ball K7   bank 7
#   inl[4]         M2_INL_B        J1 pin 36  ball J7   bank 7
#   inh[5]         M2_INH_C        J1 pin 38  ball L7   bank 7
#   inl[5]         M2_INL_C        J1 pin 40  ball L8   bank 7
#   fpga_en[1]     M2_FPGA_EN      J1 pin 42  ball L10  bank 7
#   trip[1]        M2_TRIP         J1 pin 44  ball K10  bank 7
#   trip_reset[1]  M2_TRIP_RESET   J1 pin 46  ball K11  bank 7
#   nfault[1]      M2_nFAULT       J1 pin 48  ball L11  bank 7
#   adc_sclk[1]    M2_SCLK         J1 pin 33  ball J11  bank 7
#   adc_mosi[1]    M2_MOSI         J1 pin 35  ball J10  bank 7
#   adc_miso_a[1]  M2_MISO         J1 pin 37  ball H11  bank 7
#   adc_miso_b[1]  M2_MISO2        J1 pin 39  ball H10  bank 7
#   adc_cs_n[1]    M2_CS_ADC       J1 pin 41  ball G11  bank 7
#   cs_drv_n[1]    M2_CS_DRV       J1 pin 43  ball G10  bank 7
#   enc_a[1]       M2_ENC_A        J1 pin 47  ball D11  bank 6
#   enc_b[1]       M2_ENC_B        J1 pin 49  ball D10  bank 6
#   enc_z[1]       M2_ENC_Z        J1 pin 55  ball B11  bank 6
#   can_tx         CAN_TX          J1 pin 12  ball H8   bank 1
#   can_rx         CAN_RX_R        J1 pin 14  ball H7   bank 1
#   wdt_kick       WDT_KICK        J1 pin 16  ball G7   bank 1
# TABLE-END
MODULE_IO = {       # (connector, pin): (FPGA ball, bank, second job). Specification v1.0, section 3.
    ("J1", 3): ("L9", 0, ""), ("J1", 4): ("H5", 1, "GCLKT_2/TPLL_T_IN0"), ("J1", 5): ("K9", 0, ""), ("J1", 6): ("J5", 1, "GCLKC_2"), ("J1", 7): ("J8", 0, "GCLKT_0/TPLL_T_IN1"),
    ("J1", 8): ("L5", 1, "GCLKT_3/RPLL0_T_IN0"), ("J1", 9): ("K8", 0, "GCLKC_0/TPLL_C_FB1"), ("J1", 10): ("K5", 1, "GCLKC_3"), ("J1", 11): ("F7", 0, "GCLKT_1/TPLL_T_IN2"), ("J1", 12): ("H8", 1, ""),
    ("J1", 13): ("F6", 0, "GCLKC_1/TPLL_C_FB0"), ("J1", 14): ("H7", 1, ""), ("J1", 16): ("G7", 1, ""), ("J1", 17): ("E8", 4, "READY"), ("J1", 18): ("G8", 1, ""),
    ("J1", 19): ("B3", 4, ""), ("J1", 20): ("F5", 1, ""), ("J1", 21): ("C3", 4, ""), ("J1", 22): ("G5", 1, ""), ("J1", 23): ("E3", 4, ""),
    ("J1", 25): ("D7", 4, "DONE"), ("J1", 30): ("L6", 7, ""), ("J1", 32): ("K6", 7, ""), ("J1", 33): ("J11", 7, "GCLKT_15/LPLL0_T_IN0"), ("J1", 34): ("K7", 7, ""),
    ("J1", 35): ("J10", 7, "GCLKC_15"), ("J1", 36): ("J7", 7, ""), ("J1", 37): ("H11", 7, "GCLKT_16"), ("J1", 38): ("L7", 7, ""), ("J1", 39): ("H10", 7, "GCLKC_16"),
    ("J1", 40): ("L8", 7, ""), ("J1", 41): ("G11", 7, ""), ("J1", 42): ("L10", 7, ""), ("J1", 43): ("G10", 7, ""), ("J1", 44): ("K10", 7, ""),
    ("J1", 46): ("K11", 7, ""), ("J1", 47): ("D11", 6, ""), ("J1", 48): ("L11", 7, ""), ("J1", 49): ("D10", 6, ""), ("J1", 51): ("C11", 6, "GCLKT_13/LPLL0_T_IN1"),
    ("J1", 52): ("E11", 6, "GCLKT_14A/LPLL0_T_IN2/LPLL1B_T_IN0"), ("J1", 53): ("C10", 6, "GCLKC_13/LPLL0_C_FB1"), ("J1", 54): ("E10", 6, "GCLKC_14/LPLL0_C_FB0"), ("J1", 55): ("B11", 6, ""), ("J1", 56): ("A11", 6, "LPLL1A_T_IN0"),
    ("J1", 57): ("B10", 6, ""), ("J1", 58): ("A10", 6, ""),
    ("J2", 3): ("B2", 5, "LPLL1_T_FB0"), ("J2", 5): ("C2", 5, ""), ("J2", 6): ("L2", 2, ""), ("J2", 7): ("F2", 5, "GCLKT_12"), ("J2", 8): ("L1", 2, ""),
    ("J2", 9): ("F1", 5, "GCLKC_12"), ("J2", 10): ("K1", 2, ""), ("J2", 11): ("A1", 5, ""), ("J2", 12): ("K2", 2, ""), ("J2", 13): ("D8", 5, "RECONFIG"),
    ("J2", 14): ("J4", 2, ""), ("J2", 15): ("E1", 5, "GCLKC_10B/LPLL1_C_IN1"), ("J2", 16): ("K4", 2, ""), ("J2", 17): ("D1", 5, "CLKHOLD_N"), ("J2", 18): ("G2", 2, "RPLL1B_T_IN0"),
    ("J2", 20): ("G1", 2, ""), ("J2", 21): ("C1", 10, "JTAG_TCK"), ("J2", 22): ("L4", 2, "GCLKT_4/RPLL1A_T_IN0"), ("J2", 23): ("B1", 10, "JTAG_TMS"), ("J2", 24): ("L3", 2, "GCLKC_4/RPLL1_C_FB1"),
    ("J2", 25): ("A2", 10, "JTAG_TDO"), ("J2", 26): ("J1", 2, "GCLKT_5/RPLL1_T_IN1"), ("J2", 27): ("A3", 10, "JTAG_TDI"), ("J2", 28): ("J2", 2, "GCLKC_5/RPLL1_C_FB0"), ("J2", 30): ("G4", 3, "GCLKT_7/BPLL_T_IN0"),
    ("J2", 32): ("H4", 3, "GCLKC_7"), ("J2", 34): ("H1", 3, "GCLKT_6A"), ("J2", 36): ("H2", 3, "GCLKC_6A"),
}
MODULE_OTHER = {    # (connector, what the specification calls it): pins
    ("J1", "GND"): (1, 2, 15, 27, 28, 45, 50, 59, 60),
    ("J1", "VCCIO0/1 Input"): (24, 26),
    ("J1", "VCCIO6/7 Input"): (29, 31),
    ("J2", "GND"): (1, 19, 29, 35, 41, 47, 53, 59),
    ("J2", "MIPI_CK_N"): (45,),
    ("J2", "MIPI_CK_P"): (43,),
    ("J2", "MIPI_D0_N"): (57,),
    ("J2", "MIPI_D0_P"): (55,),
    ("J2", "MIPI_D1_N"): (51,),
    ("J2", "MIPI_D1_P"): (49,),
    ("J2", "MIPI_D2_N"): (39,),
    ("J2", "MIPI_D2_P"): (37,),
    ("J2", "MIPI_D3_N"): (33,),
    ("J2", "MIPI_D3_P"): (31,),
    ("J2", "VCCIO2/3 Input"): (2, 4),
    ("J2", "VDD_1V8 Output"): (38, 40),
    ("J2", "VDD_2V5 Output"): (42, 44),
    ("J2", "VDD_3V3 Output"): (46, 48, 50),
    ("J2", "VDD_5V0 Input"): (52, 54, 56, 58, 60),
}
SECOND_JOBS_KEPT_CLEAR = ("JTAG", "READY", "DONE", "RECONFIG", "CLKHOLD")
CHANNEL_SIGNALS = ["INH_A", "INL_A", "INH_B", "INL_B", "INH_C", "INL_C", "FPGA_EN", "TRIP", "TRIP_RESET", "nFAULT", "SCLK", "MOSI", "MISO", "MISO2", "CS_ADC", "CS_DRV", "ENC_A", "ENC_B", "ENC_Z"]
CHANNEL_PINS = {1: [("J2", p) for p in range(6, 38, 2)] + [("J2", 5), ("J2", 11), ("J2", 3)],
                2: [("J1", p) for p in range(30, 50, 2)] + [("J1", p) for p in range(33, 45, 2)] + [("J1", 47), ("J1", 49), ("J1", 55)]}
BOARD_PINS = {("J1", 12): "CAN_TX", ("J1", 14): "CAN_RX_R", ("J1", 16): "WDT_KICK"}
JTAG_PINS = {("J2", 21): "JTAG_TCK", ("J2", 23): "JTAG_TMS", ("J2", 25): "JTAG_TDO", ("J2", 27): "JTAG_TDI"}
# dual_top.v's port for each signal: {n} is the channel's bit (0 or 1), {a} {b} {c} the three phases' bits in a six-bit bus.
PORT_OF = {"INH_A": "inh[{a}]", "INH_B": "inh[{b}]", "INH_C": "inh[{c}]", "INL_A": "inl[{a}]", "INL_B": "inl[{b}]", "INL_C": "inl[{c}]", "FPGA_EN": "fpga_en[{n}]",
           "TRIP": "trip[{n}]", "TRIP_RESET": "trip_reset[{n}]", "nFAULT": "nfault[{n}]", "SCLK": "adc_sclk[{n}]", "MOSI": "adc_mosi[{n}]", "MISO": "adc_miso_a[{n}]",
           "MISO2": "adc_miso_b[{n}]", "CS_ADC": "adc_cs_n[{n}]", "CS_DRV": "cs_drv_n[{n}]", "ENC_A": "enc_a[{n}]", "ENC_B": "enc_b[{n}]", "ENC_Z": "enc_z[{n}]",
           "CAN_TX": "can_tx", "CAN_RX_R": "can_rx", "WDT_KICK": "wdt_kick"}


def socket_nets():
    """(connector, pin) -> net, for all 120 pins; None is a pin left open."""
    nets = {(c, p): None for c in ("J1", "J2") for p in range(1, 61)}
    for (c, what), pins in MODULE_OTHER.items():
        net = "GND" if what == "GND" else "+5V" if what == "VDD_5V0 Input" else "+3V3" if what.startswith("VCCIO") else None
        for p in pins:
            nets[(c, p)] = net
    for n in CHANNELS:
        for at, sig in zip(CHANNEL_PINS[n], CHANNEL_SIGNALS):
            nets[at] = f"M{n}_{sig}"
    nets.update(BOARD_PINS)
    nets.update(JTAG_PINS)
    return nets


def constraint_table():
    """The lines between TABLE-BEGIN and TABLE-END above, made from the data."""
    rows = []
    for n in CHANNELS:
        for (c, pin), sig in zip(CHANNEL_PINS[n], CHANNEL_SIGNALS):
            port = PORT_OF[sig].format(n=n - 1, a=3 * (n - 1), b=3 * (n - 1) + 1, c=3 * (n - 1) + 2)
            rows.append((port, f"M{n}_{sig}", c, pin) + MODULE_IO[(c, pin)][:2])
    for (c, pin), net in BOARD_PINS.items():
        rows.append((PORT_OF[net], net, c, pin) + MODULE_IO[(c, pin)][:2])
    return [f"#   {port:<14} {net:<15} {c} pin {pin:<3} ball {ball:<4} bank {bank}" for port, net, c, pin, ball, bank in rows]


_nets = socket_nets()
for _c in ("J1", "J2"):
    part("socket", "J", "Connector_Generic:Conn_02x30_Odd_Even", f"MODULE {_c} DF40C-60DS-0.4V(51)", FP["df40"], datasheet=DS["DF40"], note=f"the module's socket, {_c}",
         by_number={str(p): _nets[(_c, p)] for p in range(1, 61)})
for _what in ("VCCIO0/1", "VCCIO2/3", "VCCIO6/7"):
    C("socket", "100n", "+3V3", "GND", note=f"module bank supply {_what}")
C("socket", "10u 10V", "+5V", "GND", FP["C0805"], note="module 5 V supply, 10u")
C("socket", "100n", "+5V", "GND", note="module 5 V supply, 100n")
# THE PROGRAMMING HEADER: the module has no USB of its own (that is on Sipeed's separate base board), so its four
# programming pins (JTAG: J2 21 to 27, odd) come out on a six-pin header with 3.3 V and ground for the programmer to
# sense. The order of the header's pins is ours: no reference, design decision. No resistor on TCK yet (see 3. above).
part("socket", "J", "Connector_Generic:Conn_01x06", "JTAG", FP["hdr6"], note="programming header",
     by_number={"1": "+3V3", "2": "GND", "3": "JTAG_TCK", "4": "JTAG_TDO", "5": "JTAG_TDI", "6": "JTAG_TMS"})

# ---------------------------------------------------------------- the stop line's far-side gate (2026-12-09; see block 7)
# RUN = RUN_ISO AND NOT FAR_LOST. Both parts are already used on this board, on the battery side's 3.3 V.
#   SN74LVC1G14DBVR (SCES218AA p3): 1 N.C., 2 A, 3 GND, 4 Y, 5 VCC. A Schmitt input: at 3 V it switches high between
#     1.5 and 1.87 V and low between 0.84 and 1.16 V (p7). The isolator's output is 3.0 V or more high and 0.3 V or less
#     low at 2 mA, on 3.3 V (ISO p15). Its own output is VCC - 0.1 V at 100 uA (p7).
#   SN74LVC1G08DBVR (SCES217AA p3): 1 A, 2 B, 3 GND, 4 Y, 5 VCC. High from 2 V, low to 0.8 V, at 3 to 3.6 V (p5).
# 100 nF at each: as every other gate here. Their supply current, 10 uA each (the load sum's logic row), is within
# the rounding of the 3.3 V sum and is not added to it.
part("can", "U", "channel:SN74LVC1G14", "SN74LVC1G14DBVR", FP["sot5"], datasheet=DS["SN74LVC1G14"], note="far side lost, inverter",
     by_name={"A": "FAR_LOST", "Y": "FAR_OK", "VCC": "+3V3", "GND": "GND", "N.C.": None})
C("can", "100n", "+3V3", "GND", note="far-side inverter decoupling")
part("can", "U", "channel:SN74LVC1G08", "SN74LVC1G08DBVR", FP["sot5"], datasheet=DS["SN74LVC1G08"], note="stop line AND far side has power",
     by_name={"A": "RUN_ISO", "B": "FAR_OK", "Y": "RUN", "VCC": "+3V3", "GND": "GND"})
C("can", "100n", "+3V3", "GND", note="far-side gate decoupling")

# Nets ERC cannot see a driver for. VBUS and GND will come from the entry block. The far side's 5 V and ground come in
# on the CAN cable. +12V, +5V and +3V3 each leave their regulator through a coil, which ERC does not see through.
POWER_FLAGS = ["VBUS", "GND", "+3V3", "+5V", "+12V", "+5V_F", "GND_F"] + [f"M{n}_+3V3_ADC" for n in CHANNELS]

# NO NET WAITS FOR A BLOCK ANY MORE (41 did, until the module's socket was drawn on 2026-12-09): schematic.py allows no
# "input not driven" error now. The two names are kept, empty, because schematic.py reads them.
WAITING = {}
WAITING_BOARD = {}
# WHAT IS STILL NOT DRAWN, so that nobody takes "no net waits" for "finished". schematic.py prints this list.
NOT_DRAWN = ["the battery entry, block 4 (VBUS and GND come from nowhere)",
             "the module's start-up resistors on READY, DONE and JTAG_TCK (values not found)",
             "the socket's footprint (the name is a placeholder), and which pad of it is pin 1",
             "CAN's two protection diodes against a wrong plug",
             "the FPGA's clock"]
