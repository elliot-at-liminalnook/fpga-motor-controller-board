"""The cut-down board: TWO motor channels and one socket for an FPGA module.

Decided by the owner on 2026-12-09 (../features.md, "the board is cut down"). This file is being written one
block at a time; ../channel/circuit.py stays as it was, as the full single-channel board the parts were proven on.

DRAWN SO FAR (blocks 1, 2, 3, 5, 6, 7 and 8): CAN and the stop line with their isolator (block 7), each channel's
encoder port (block 8), the supplies (block 3) and the module's socket (block 2), all four at the end; and what each channel keeps unchanged from ../channel/circuit.py: the three half-bridges, the
gate driver, the current amplifiers, the filters and the two converters, and the gates that take the six switch
commands low on a trip. Every sentence of reasoning and every datasheet page for these is in ../channel/circuit.py
and ../datasheet-log.md and is not repeated here; only what DIFFERS is explained.

EVERY BLOCK IS DRAWN since 2026-12-10: the battery entry (block 4), the module's start-up resistors and CAN's two
protection diodes were the last. That does not make it a finished design: OPEN at the end lists what is drawn but not
settled, and what could not be verified. Nothing here has been built, and there is no board layout.

CHANGED ON 2026-12-10 AFTER THE FOUR BLOCK SIMULATIONS (../../sim/17_supplies to 20_module_socket), each where its block
is described: the 12 V coil (block 3); the stop line's gates and the stop wire's parts (block 7); the encoder pairs' end
resistors, the encoder supply's series resistor and a protection diode pack (block 8). ../decisions.md, 40.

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
    **{k: "https://www.ti.com/lit/ds/symlink/"+k.lower()+".pdf" for k in ("LM4040","LM2903B","UCC27524")},
    "DRV8353RS": "https://www.ti.com/lit/ds/symlink/drv8353.pdf", "IPB027N10N5": "https://datasheet.lcsc.com/datasheet/pdf/c508b8502cc256d8f6933b47a876bc88.pdf",
    "ADS7038": "https://www.ti.com/lit/ds/symlink/ads7038.pdf", "SN74LVC1G66": "https://www.ti.com/lit/ds/symlink/sn74lvc1g66.pdf",
    "CSS2H-2512": "https://www.bourns.com/docs/product-datasheets/css2h-2512.pdf", "INA240": "https://www.ti.com/lit/ds/symlink/ina240.pdf",
    "TPS3700": "https://www.ti.com/lit/ds/symlink/tps3700.pdf",
    "SN74LVC1G17": "https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf",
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
    # the last five (2026-12-10): ../datasheet-log.md, "The two-channel board: the last five"
    "0ACH": "https://www.belfuse.com/media/datasheets/products/circuit-protection/ds-CP-0ACH-series.pdf", "SMBJ": "https://www.vishay.com/docs/88392/smbj.pdf",
    "BZX84C": "https://www.onsemi.com/pdf/datasheet/bzx84c2v4lt1-d.pdf",
    # the fixes after lessons 17 to 20 (2026-12-10): ../datasheet-log.md, "The two-channel board: the fixes after lessons 17 to 20"
    "SRR1208": "https://www.bourns.com/docs/product-datasheets/srr1208.pdf", "SN74LVC1G02": "https://www.ti.com/lit/ds/symlink/sn74lvc1g02.pdf",
    "BAS16L": "https://www.onsemi.com/pdf/datasheet/bas16lt1-d.pdf", "CRL": "https://www.bourns.com/docs/product-datasheets/crl.pdf",
    "TPD4E1U06": "https://www.ti.com/lit/ds/symlink/tpd4e1u06.pdf",
}
FP = {
    "R": "Resistor_SMD:R_0603_1608Metric", "C": "Capacitor_SMD:C_0603_1608Metric", "C0805": "Capacitor_SMD:C_0805_2012Metric",
    "C1210": "Capacitor_SMD:C_1210_3225Metric", "bulk": "dual:TDK_B40910_Vibration_10x12.8", "shunt": "channel:Shunt_Bourns_CSS2H-2512_Kelvin",
    "amp": "channel:TI_PW0008A_TSSOP-8_4.4x3mm_P0.65mm", "fet": "channel:Infineon_PG-TO263-3_D2PAK",
    "drv": "channel:QFN-48-1EP_7x7mm_P0.5mm_EP4.6x4.975mm_TI_RGZ0048L", "adc": "channel:TI_RTE0016C_WQFN-16_3x3mm_P0.5mm_EP1.68mm",
    "sw": "channel:TI_DBV0005A_SOT-23-5", "ntc": "Resistor_SMD:R_0603_1608Metric",
    # THE MOTOR WIRES' PADS take a 6 mm2 wire since 2026-12-10 (../decisions.md, 42 g): the 2.5 mm2 pad's wire is rated
    # 32 A (Staubli FLEXI-E 2,5, catalogue p9), under the 35 A the board may hold; 6 mm2 is rated 54 A (FLEXI-2V 6,0,
    # p11). Battery connections are separate M5 terminals.
    "wire": "Connector_Wire:SolderWire-6sqmm_1x01_D3.5mm_OD7mm",
    "gate8": "channel:TI_DCT0008A_SSOP-8_3x3mm_P0.65mm", "pw14": "channel:TI_PW0014A_TSSOP-14_4.4x5mm_P0.65mm", "sot5": "channel:TI_DBV0005A_SOT-23-5",
    # block 7 (CAN): the footprints ../channel/circuit.py uses for the same parts
    "iso": "channel:TI_DW0016B_SOIC-16W_7.5x10.3mm_P1.27mm", "soic8": "channel:TI_D0008A_SOIC-8_3.9x4.9mm_P1.27mm", "dbz": "channel:TI_DBZ0003A_SOT-23-3",
    "gh5": "Connector_JST:JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.25mm_Vertical", "hdr2": "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    # block 8 (the encoder ports): likewise
    "gh10": "Connector_JST:JST_GH_BM10B-GHS-TBT_1x10-1MP_P1.25mm_Vertical", "pw16": "channel:TI_PW0016A_TSSOP-16_4.4x5mm_P0.65mm",
    "sot6": "channel:TI_DBV0006A_SOT-23-6", "jumper": "Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm",       # open as delivered since 2026-12-10 (it was _Bridged_)
    # block 3 (the supplies): likewise
    "dda": "Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm", "drl": "channel:TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm", "ddc": "channel:TI_DDC0006A_SOT-23-6_Thin",
    "L": "Inductor_SMD:L_Bourns_SRN8040TA", "srp7028": "Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm", "srp4020": "channel:L_Bourns_SRP4020TA_4.45x4.06mm",
    # block 2 (the module's socket). The socket's footprint is this board's own, written by footprints.py from Hirose's
    # drawing (it was a placeholder name until 2026-12-10).
    "df40": "dual:Hirose_DF40C-60DS-0.4V_51", "hdr6": "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
    # block 4 (the battery entry) and CAN's two diodes
    "fuse": "dual:BelFuse_0ACH_12.3x4.5mm", "battery": "TerminalBlock_Wuerth:Wuerth_REDCUBE-THR_WP-THRBU_74650195_THR", "smb": "Diode_SMD:D_SMB",
    # the fixes after lessons 17 to 20: the 12 V coil's footprint is this board's own (footprints.py, from Bourns's drawing)
    "srr1208": "dual:L_Bourns_SRR1208_12.7x12.7mm", "R1206": "Resistor_SMD:R_1206_3216Metric",
}
# Pin types ERC should assume where the pin table's are not enough (as ../channel/circuit.py; one difference).
SPECIAL = {
    "LM2903B": {"OUT1":"od", "OUT2":"od"}, "LM4040C25Q": {}, "UCC27524": {},
    "DRV8353RS": {"VGLS": "pwrout", "VCP": "pwrout", "DVDD": "pwrout", "VCC": "pwrout", "CPL": "passive", "CPH": "passive",
                  "BST": "passive", "SW": "passive", "RCL": "passive", "RT/SD": "passive", "FB": "passive"},
    # THE DIFFERENCE: the converter's eight channels are neutral pins here, because two of them are now used as digital
    # OUTPUTS (see "the slow settings" below). In the pin table they are inputs.
    "ADS7038": {"DECAP": "passive", "SDO": "tri", **{f"AIN{i}": "passive" for i in range(8)}},
    "TPS3700": {"OUTA":"od","OUTB":"od"}, "SN74LVC1G17": {},
    "Shunt_Kelvin": {}, "INA240": {}, "SN74LVC2G08": {}, "LM339LV": {f"OUT{i}": "od" for i in range(1, 5)},
    "SN74LVC1G14": {}, "SN74LVC1G74": {}, "SN74LVC1G08": {}, "SN74LVC1G123": {}, "TCAN1044AV": {}, "ESD2CAN24": {},
    "AM26LV32E": {}, "TPS2553": {}, "BZX84": {}, "SN74LVC1G02": {}, "BAS16": {}, "TPD4E1U06": {},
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
    source = {"datasheet":"https://industrial.panasonic.com/cdbs/www-data/pdf/RDO0000/AOA0000C331.pdf"} if footprint==FP["R1206"] and value in ("120","4.7") else {}
    return part(group, "R", "Device:R", value, footprint, by_number={"1": a, "2": b}, note=note, **source)


def C(group, value, a, b, footprint=FP["C"], note=""):
    return part(group, "C", "Device:C", value, footprint, by_number={"1": a, "2": b}, note=note)


# A pull-down on a line the module drives, and what it has to beat (see "WHILE THE MODULE IS LOADING" in channel()).
PULL_DOWN = "1.5k"
MODULE_PULL_UP_UA = 400.0     # uA at most, a GW5A-25 pin's own pull-up at its strongest setting (Gowin DS1103-1.1.1E, table 3-16). While loading
#                               the 25K uses Medium, 150 uA at most (Gowin UG987-1.3.3E, 3.3.1): the sum keeps the worst case
LOGIC_LOW_AT_MOST = 0.8       # V, the LVC gates' input low level at 3 to 3.6 V (SN74LVC2G08 p5, SN74LVC1G74 p6, SN74LVC1G123 p4)
PULLED_DOWN = ["INH_A", "INL_A", "INH_B", "INL_B", "INH_C", "INL_C", "FPGA_EN", "TRIP_RESET"]     # a channel's; and WDT_KICK, the board's
BULK_CAPS = 6       # for EACH channel, as sim/09_bus_capacitors recommends for one bridge. Re-worked for two bridges by sim/09_bus_capacitors/dual.py: about 35 A held
#                     in both motors is what their ripple rating allows, NOT the 60 to 70 A the FPGA can hold (the audit's finding 14: FPGA_MUST and OPEN, at the end)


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
            C(power, "1.5u 100V X7R C1210J155K1RACAUTO", "VBUS", "GND", FP["C1210"], note=f"close to half-bridge {p}, motor {n}")
    for i in range(BULK_CAPS):
        part(power, "C", "Device:C_Polarized", "100u 80V B40910A0107M100", FP["bulk"], by_number={"1": "VBUS", "2": "GND"}, note=f"bulk capacitor {i + 1}, motor {n}")

    # ------------------------------------------------------------ gate driver (as ../channel/circuit.py)
    # Six switch commands, the owner's decision of 2026-12-09 ("Keep six"): ../features.md.
    # ITS ENABLE is the channel's own net, M<n>_EN, with its own pull-down. What drives it (the board's one enable, this
    # channel's trip, the watchdog) is the enable chain's block, not drawn yet.
    drv = {
        "GND": "GND", "AGND": "GND", "DGND": "GND", "PAD": "GND", "VM": "VBUS", "VDRAIN": "VBUS", "VIN": "+12V",
        "VGLS": m("VGLS"), "CPL": m("CPL"), "CPH": m("CPH"), "VCP": m("VCP"), "DVDD": m("DVDD"), "VREF": "+3V3",
        "nFAULT": m("nFAULT"), "SDO": m("MISO"), "SDI": m("MOSI"), "SCLK": m("SCLK"), "nSCS": m("CS_DRV"), "ENABLE": m("EN"),
        "SW": None, "VCC": m("BUCK_VCC"), "BST": None, "RCL": "GND", "RT/SD": "GND", "FB": "GND",
    }
    for p in PHASES:
        drv.update({f"GH{p}": m(f"GH_{p}"), f"SH{p}": m(f"PH_{p}"), f"GL{p}": m(f"GL_{p}"), f"SP{p}": "GND", f"SN{p}": "GND",
                    f"SO{p}": None, f"INH{p}": m(f"DRV_INH_{p}"), f"INL{p}": m(f"DRV_INL_{p}")})
    part(driver, "U", "channel:DRV8353RS", "DRV8353RSRGZR", FP["drv"], by_name=drv, datasheet=DS["DRV8353RS"], note=f"gate driver, motor {n}")
    C(driver, "100n 100V X7R C0805J104K1RACAUTO", "VBUS", "GND", FP["C0805"], note="CVM1")
    part(driver, "C", "Device:C_Polarized", "100u 80V B40910A0107M100", FP["bulk"], by_number={"1":"VBUS","2":"GND"}, note="CVM2")
    C(driver, "1u 16V X7R", m("VCP"), "VBUS", note="CVCP")       # "X5R or X7R, 1-uF, 16-V" (DRV8353 SLVSDY6A, the pin table)
    # CVGLS AND CDVDD ARE ABOVE THE PIN TABLE'S "16-V" AND "6.3-V" since 2026-12-10 (../decisions.md, 42 a): VGLS reaches
    # 16 V and DVDD 5.25 V at most (DRV8353 SLVSDY6A p12, "VGLS" 13 / 14.5 / 16 V; "DVDD" 4.75 / 5 / 5.25 V), and a
    # capacitor here is rated at MORE than 1.2 times its worst voltage (bom.py): 19.2 V and 6.3 V, so 25 V and 10 V.
    C(driver, "1u 25V X7R", m("VGLS"), "GND", note="CVGLS")
    C(driver, "47n 100V X7R", m("CPH"), m("CPL"), FP["C0805"], note="CSW, charge pump")
    C(driver, "1u 10V X7R", m("DVDD"), "GND", note="CDVDD")
    C(driver, "100n 50V X7R", "+3V3", "GND", note="CVREF")
    R(driver, "10k", "+3V3", m("nFAULT"), note="pull-up, open-drain output")
    R(driver, "4.7k", "+3V3", m("MISO"), note="pull-up, the driver's data output is open-drain")
    R(driver, "10k", m("EN"), "GND", note="pull-down: off unless told otherwise")
    # Bias the unused buck from +12V. A pin 43-44 solder bridge would
    # otherwise put battery voltage on VCC, rated to 14 V. RT/SD stays low.
    C(driver, "2.2u 100V X7R", "+12V", "GND", FP["C1210"], note="CIN")
    C(driver, "470n 16V X7R", m("BUCK_VCC"), "GND", note="CVCC")
    # WHILE THE MODULE IS LOADING, BLANK OR UNPLUGGED: the commands low, the chip selects high (not selected).
    # THE PULL-DOWNS ARE 1.5 kohm SINCE 2026-12-10 (they were 4.7 kohm, and 10 kohm on the trip reset and the watchdog's
    # kick: values worked out against the old board's FPGA). This module's FPGA PULLS ITS PINS UP while it loads:
    #   - "Before and during configuration, all GPIOs of the device have weak pull-up by default" (Gowin DS1103-1.0E,
    #     the copy on Sipeed's site, p10 of 50), and on this package the pin that could turn that off, PUDC_B, is grounded inside
    #     (Gowin UG985-1.9.5E, pin list MG121N: IOT29A/PUDC_B is "GND"; pin definitions: low means pull-ups on).
    #   - how strong: DS1103-1.1.1E table 3-16 gives the pull-up current as 400 uA at most ("strong"), 150 uA and 50 uA
    #     for the other two settings (p53 of 87). WHICH SETTING APPLIES WHILE LOADING IS STATED (corrected 2026-12-10;
    #     this comment said it was not): "The weak pull-up strength of the 25K/60K devices is Medium" (Gowin
    #     UG987-1.3.3E, section 3.3.1, the note, p15 of the PDF). Medium is 150 uA at most. THE SUM STILL TAKES 400 uA,
    #     the largest in the table: 2.7 times what the manual says applies, kept as the margin.
    # Against 400 uA a 4.7 kohm pull-down sits at 1.88 V and a 10 kohm one would be pulled to the rail: neither is a low
    # for the gates that read these lines, which need 0.8 V or less (SN74LVC2G08 p5, SN74LVC1G74 p6, SN74LVC1G123 p4;
    # 3 to 3.6 V rows). 1.5 kohm gives 0.60 V. check.py, part 10, does this sum for every pulled-down line of the module
    # and fails over 0.8 V; it also shows that the old values fail. (Against the stated 150 uA: 1.5 kohm gives 0.23 V; the old
    # 4.7 kohm would have given 0.71 V, just under 0.8 V, and the old 10 kohm 1.5 V, still not a low.)
    # WHAT IT COSTS: 2.2 mA from the module's pin for each line it holds high (it was 0.7 mA); in the load sum below.
    # NOT COVERED: the driver chip's own pull-downs on INHx/INLx and the gates' inputs help and are not counted; the
    # chip selects' 2.2 kohm pull-ups agree with the FPGA's pull-up and need nothing. The 400 uA and the 150 uA are
    # datasheet figures at one voltage, not a measurement of this module.
    for p in PHASES:
        for line in ("INH", "INL"):
            R(driver, PULL_DOWN, m(f"{line}_{p}"), "GND", note=f"pull-down: {line}_{p} off while the module is not driving")
    for net in ("CS_ADC", "CS_DRV"):
        R(driver, "2.2k", "+3V3", m(net), note=f"pull-up: {net} not selected while the module is not driving")

    # ------------------------------------------------------------ sensing (as ../channel/circuit.py, with two changes)
    switch = dict(lib_id="74xGxx:74LVC1G66", value="SN74LVC1G66DBVR", footprint=FP["sw"], datasheet=DS["SN74LVC1G66"])
    for p in PHASES:
        part(sense, "U", "channel:INA240", "INA240A1PWR", FP["amp"], datasheet=DS["INA240"], note=f"current amplifier {p}, motor {n}",
             by_name={"IN+": m(f"SNS_P_{p}"), "IN-": m(f"SNS_N_{p}"), "GND": "GND", "VS": "+3V3", "REF1": "GND", "REF2": "+3V3", "OUT": m(f"SO_{p}"), "NC": None})
        C(sense, "100n 50V X7R", "+3V3", "GND", note=f"amplifier decoupling {p}")
        R(sense, "1k", m(f"SO_{p}"), m(f"CURR_{p}"), note="current filter")
        C(sense, "1n 50V C0G", m(f"CURR_{p}"), "GND", note="always in: fast setting")
        part(sense, "U", by_number={"1": m(f"CURR_{p}"), "2": m(f"CF_{p}"), "4": m("CURR_FILTER"), "5": "+3V3", "3": "GND"}, note=f"current filter switch {p}", **switch)
        C(sense, "15n 50V X7R", m(f"CF_{p}"), "GND", note="switched in: slow setting")
        # KEPT CHARGED. Without this resistor the 15 nF sits at 0 V while the switch is open, and closing the switch
        # shares the 1 nF's charge with it: the filtered signal drops from 1.65 V to about 0.1 V for some tens of
        # microseconds, which is below the overcurrent trip's lower threshold, so CHANGING THE FILTER TRIPPED THE
        # BRIDGE. Found in the closed-loop simulation (sim/14_closed_loop), 2026-12-09. 100 kohm across the switch keeps
        # the capacitor at the signal's average; against the filter's 1 kohm it changes the fast setting by 1 %.
        R(sense, "100k", m(f"CURR_{p}"), m(f"CF_{p}"), note="keeps the switched capacitor charged")
        C(sense, "100n 50V X7R", "+3V3", "GND", note="decoupling")
        R(sense, "41.2k", m(f"MOT_{p}"), m(f"SENS_MID_{p}"), note="phase voltage divider, upper 1")
        R(sense, "41.2k", m(f"SENS_MID_{p}"), m(f"SENS_{p}"), note="phase voltage divider, upper 2")
        R(sense, "3.3k", m(f"SENS_{p}"), "GND", note="phase voltage divider, lower")
        # REWIRED AFTER THE AUDIT OF 2026-12-10 (finding 17; ../decisions.md, 41 g), the same three parts: the switch is now
        # between the signal and the capacitor, the capacitor's far end is on ground and the 100 kohm is across the
        # switch, as in the current filter above. Before, the capacitor stood between the signal and the switch, so
        # with the switch open its far end carried the signal's AC part around 0 V: down to -2.1 V at 90 % duty, under
        # the switch's -0.5 V (SN74LVC1G66, SCES323 p5), and the switch's own diode conducted each cycle and bent the
        # "fast" reading. Now every pin stays between 0 V and the signal.
        # 1 MOHM, NOT 100 KOHM, since 2026-12-10 (lesson 03 re-checked; ../decisions.md, 42 f): with the switch open the
        # keep resistor and the 100 nF sit beside the divider's 3.3 kohm for anything quicker than 1/(2 pi R C), so
        # 100 kohm took 3.1 % off the fast reading; 1 Mohm takes 0.3 % (check.py part 14). COST: the capacitor follows
        # the average 100 ms behind (10 before), and the open switch's leakage, 1 uA at most hot (SN74LVC1G66 p7),
        # can hold it up to 1 V off; switching the filter in then starts the reading that far out for about 300 us.
        C(sense, "100n 50V X7R", m(f"PF_{p}"), "GND", note="phase filter capacitor, switched")
        part(sense, "U", by_number={"1": m(f"SENS_{p}"), "2": m(f"PF_{p}"), "4": m("PHASE_FILTER"), "5": "+3V3", "3": "GND"}, note=f"phase filter switch {p}", **switch)
        R(sense, "1M", m(f"SENS_{p}"), m(f"PF_{p}"), note="keeps the switched capacitor charged")      # as the current filter's, above (but 1 Mohm: 42 f)
        C(sense, "100n 50V X7R", "+3V3", "GND", note="decoupling")
    # The bus voltage is read by EACH channel, though there is one bus: each channel's converters then still sample the
    # bus at the same instant as its own phase C current, and neither channel's readings wait on the other's bus.
    R(sense, "41.2k", "VBUS", m("VBUS_SENSE_MID"), note="bus voltage divider, upper 1")
    R(sense, "41.2k", m("VBUS_SENSE_MID"), m("VBUS_SENSE"), note="bus voltage divider, upper 2")
    R(sense, "3.3k", m("VBUS_SENSE"), "GND", note="bus voltage divider, lower")
    C(sense, "100n 50V X7R", m("VBUS_SENSE"), "GND", note="bus voltage filter")
    R(sense, "10k", "+3V3", m("TEMP_FET"), note="with the thermistor: board temperature")
    # THE THERMISTOR is TDK (EPCOS) B57330V2103F260 since 2026-12-10 (../decisions.md, 42 e): 10 kohm at 25 C, 1 %;
    # B25/50 3380 K, B25/85 3435 K, 1 %; 0603; 180 mm reel (tdk_ntc_smd_0603_standard.pdf p2, p3). The divider and
    # sim/14 assume only its 10 kohm at 25 C; the FPGA's conversion to degrees must use 3380 K (or the maker's table).
    # KiCad's R_0603 pads (0.8 x 0.95 mm, 2.45 mm over all) are inside TDK's largest (p17: A 1.0, B 1.0, C 3.0 mm).
    part(sense, "TH", "Device:Thermistor_NTC", "10k NTC B57330V2103F260", FP["ntc"], by_number={"1": m("TEMP_FET"), "2": "GND"}, note=f"beside motor {n}'s MOSFETs")
    R(sense, "10k", "+3V3", m("TEMP_MOTOR_IN"), note="with the motor's own thermistor")       # it comes in on the encoder connector, pin 10 (block 8)
    R(sense, "1k", m("TEMP_MOTOR_IN"), m("TEMP_MOTOR"), note="input protection, motor temperature")
    C(sense, "100n 50V X7R", m("TEMP_MOTOR"), "GND", note="filter")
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
    part(sense, "U", "channel:ADS7038", "ADS7038IRTER", FP["adc"], datasheet=DS["ADS7038"], note=f"converter 1, motor {n}: currents, voltages, filter settings",
         by_name={**adc, "DECAP": m("ADC1_DECAP"), "SDO": m("MISO"), "AIN0": m("CURR_A"), "AIN1": m("CURR_C"), "AIN2": m("SENS_A"), "AIN3": m("SENS_C"),
                  "AIN4": m("TEMP_FET"), "AIN5": m("CURR_FILTER"), "AIN6": m("PHASE_FILTER"), "AIN7": m("OV_TEST")})
    part(sense, "U", "channel:ADS7038", "ADS7038IRTER", FP["adc"], datasheet=DS["ADS7038"], note=f"converter 2, motor {n}: current B, bus voltage, motor temperature",
         by_name={**adc, "DECAP": m("ADC2_DECAP"), "SDO": m("MISO2"), "AIN0": m("CURR_B"), "AIN1": m("VBUS_SENSE"), "AIN2": m("SENS_B"), "AIN3": m("TEMP_MOTOR"),
                  "AIN4": m("TRIP_MON"), "AIN5": None, "AIN6": None, "AIN7": m("HI_TEST")})
    for net in ("CURR_FILTER", "PHASE_FILTER"):
        R(sense, "10k", m(net), "GND", note=f"pull-down: {net} at the fast setting until the converter is set up")
    for i in (1, 2):
        C(sense, "1u 10V X7R", m(f"ADC{i}_DECAP"), "GND", note=f"DECAP capacitor, converter {i}")     # kind and voltage: no reference, design decision
        C(sense, "1u 10V X7R", m("+3V3_ADC"), "GND", note=f"AVDD capacitor, converter {i}")
        C(sense, "1u 10V X7R", "+3V3", "GND", note=f"DVDD capacitor, converter {i}")
    R(sense, "2.2", "+3V3", m("+3V3_ADC"), note="converter reference filter")

    # ------------------------------------------------------------ the trip gates (as ../channel/circuit.py, audit fix 1.5)
    # Kept by the owner on 2026-12-09 ("Keep separate trip"). M<n>_TRIP_OK comes from this channel's trip block, below.
    for p in PHASES:
        part(gates, "U", "channel:SN74LVC2G08", "SN74LVC2G08DCTR", FP["gate8"], datasheet=DS["SN74LVC2G08"], note=f"trip gates {p}, motor {n}",
             by_name={"1A": m(f"INH_{p}"), "1B": m("PWM_OK"), "1Y": m(f"DRV_INH_{p}"), "2A": m(f"INL_{p}"), "2B": m("PWM_OK"), "2Y": m(f"DRV_INL_{p}"),
                      "VCC": "+3V3", "GND": "GND"})
        C(gates, "100n 50V X7R", "+3V3", "GND", note=f"trip gates {p} decoupling")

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
    C(trip, "100n 50V X7R", m("OC_HI_REF"), "GND", note="trip threshold filter, high")
    C(trip, "100n 50V X7R", m("OC_LO_REF"), "GND", note="trip threshold filter, low")
    # AFTER THE AUDIT OF 2026-12-10 (findings 16, 28, 31; ../decisions.md, 41; the parts are at the end of this file):
    #   - the six current comparators read M<n>_TRIP_x, a FIXED 1 kohm and 1 nF of their own from each amplifier's
    #     output, not CURR_x, whose filter the FPGA can switch to 16 nF: the trip was 11 us late on that setting.
    #     THE TRIP'S SPEED MUST NOT DEPEND ON ANY SETTING OF THE FPGA. check.py part 13 refuses a comparator input on
    #     a net that a filter switch touches.
    #   - the over-voltage comparator reads M<n>_OV_SENSE, a divider of its own with 1 nF (3.2 us), not the
    #     converter's VBUS_SENSE with its 100 nF (317 us): on a bus rising with no battery the trip came 8 to 14 V late
    #     (../../sim/13_overvoltage_ladder/DUAL.md).
    #   - the level's five resistors are 0.1 % parts. From the parts and the rail's real 3.318 V the level is 60.6 V,
    #     and 58.2 to 63.1 V over every tolerance (check.py part 13 does the sum): with 1 % parts the top was 64.5 V,
    #     over the surge diode's earliest 64.4 V. "60.3 V" in this file is the same sum at a rail of exactly 3.3 V.
    #     IT IS THE LEVEL AT WHICH THE BRIDGE IS SWITCHED OFF, AT REST. It is not the bus's highest: after a trip the
    #     windings' energy still arrives, and a motor turning fast enough charges the bus by itself (block 4).
    R(trip, "10k 0.1%", "+3V3", m("OV_TRIP_REF"), note="over-voltage trip level, upper")
    R(trip, "23.7k 0.1%", m("OV_TRIP_REF"), "GND", note="over-voltage trip level, lower")
    C(trip, "100n 50V X7R", m("OV_TRIP_REF"), "GND", note="over-voltage trip level filter")
    hi, lo, oc = m("OC_HI_REF"), m("OC_LO_REF"), m("OC_N")
    cmp = {"V+": "+3V3", "GND": "GND", "OUT1": oc, "OUT2": oc, "OUT3": oc, "OUT4": oc}
    part(trip, "U", "channel:LM339LV", "LM339LVPWR", FP["pw14"], datasheet=DS["LM339LV"], note=f"trip comparators 1, motor {n}",
         by_name={**cmp, "IN1+": hi, "IN1-": m("TRIP_A"), "IN2+": m("TRIP_A"), "IN2-": lo, "IN3+": hi, "IN3-": m("TRIP_B"), "IN4+": m("TRIP_B"), "IN4-": lo})
    C(trip, "100n 50V X7R", "+3V3", "GND", note="trip comparators 1 decoupling")
    part(trip, "U", "channel:LM339LV", "LM339LVPWR", FP["pw14"], datasheet=DS["LM339LV"], note=f"trip comparators 2 and over-voltage, motor {n}",
         by_name={**cmp, "IN1+": hi, "IN1-": m("TRIP_C"), "IN2+": m("TRIP_C"), "IN2-": lo, "IN3+": m("OV_TRIP_REF"), "IN3-": m("OV_SENSE"), "IN4+": m("OV_SENSE"), "IN4-": lo})
    C(trip, "100n 50V X7R", "+3V3", "GND", note="trip comparators 2 decoupling")
    R(trip, "3.3k", "+3V3", oc, note="pull-up: trip line")
    for i, (a, y) in enumerate(((oc, m("OC")), (m("OC"), m("OC_N_CLEAN"))), 1):
        part(trip, "U", "channel:SN74LVC1G14", "SN74LVC1G14DBVR", FP["sot5"], datasheet=DS["SN74LVC1G14"], note=f"trip, Schmitt inverter {i}",
             by_name={"A": a, "Y": y, "VCC": "+3V3", "GND": "GND", "N.C.": None})
        C(trip, "100n 50V X7R", "+3V3", "GND", note=f"trip inverter {i} decoupling")
    part(trip, "U", "channel:SN74LVC1G74", "SN74LVC1G74DCTR", FP["gate8"], datasheet=DS["SN74LVC1G74"], note=f"trip latch, motor {n}",
         by_name={"CLK": m("TRIP_RESET"), "D": "GND", "PRE_N": m("OC_N_CLEAN"), "CLR_N": "+3V3", "Q": m("TRIP"), "Q_N": m("TRIP_OK"), "VCC": "+3V3", "GND": "GND"})
    C(trip, "100n 50V X7R", "+3V3", "GND", note="trip latch decoupling")
    R(trip, PULL_DOWN, m("TRIP_RESET"), "GND", note="pull-down: trip reset")
    # THE CHANNEL'S ENABLE: M<n>_EN is high only while the FPGA asks for THIS channel (M<n>_FPGA_EN), this channel has not
    # tripped, and the board as a whole may run (SYS_OK, below). Each channel has its own request so that a fault on one
    # motor does not stop the other: design decision (../decisions.md, 36).
    part(trip, "U", "channel:SN74LVC2G08", "SN74LVC2G08DCTR", FP["gate8"], datasheet=DS["SN74LVC2G08"], note=f"enable gates, motor {n}",
         by_name={"1A": m("FPGA_EN"), "1B": m("TRIP_OK_G"), "1Y": m("EN_REQ"), "2A": m("EN_REQ"), "2B": "SYS_OK", "2Y": m("EN"), "VCC": "+3V3", "GND": "GND"})
    C(trip, "100n 50V X7R", "+3V3", "GND", note="enable gates decoupling")
    R(trip, PULL_DOWN, m("FPGA_EN"), "GND", note="pull-down: no request while the module is not driving")


for _n in CHANNELS:
    channel(_n)

# ---------------------------------------------------------------- the board's own: watchdog and "may run"
# ONE WATCHDOG for the board (as ../channel/circuit.py: SN74LVC1G123, 10 kohm and 100 nF, 1.0 to 1.1 ms). The FPGA
# changes WDT_KICK when a current-loop sum of channel 1 has finished and again when one of channel 2 has, in turn
# (fpga/dual/rtl/dual_top.v), so the kicks stop if either loop stops.
# SYS_OK = the watchdog is fed AND the stop line says run. RUN comes across the isolator (the CAN block, below), and is
# high only while the cable's side of the isolator has power as well. RUN HIGH MEANS "RUN", as it always has; how it is
# made changed on 2026-12-10 (block 7, "THE STOP LINE").
# CUT against the old board: the "logic side lost for 15 ms" timer. The FPGA's own time-out on the command link (10 ms
# without a heartbeat: fpga/trial/rtl/safety.v) and the stop line cover it. Design decision (../decisions.md, 36).
part("system", "U", "channel:SN74LVC1G123", "SN74LVC1G123DCTR", FP["gate8"], datasheet=DS["SN74LVC1G123"], note="watchdog",
     by_name={"A": "GND", "B": "WDT_KICK", "CLR": "+3V3", "Q": "WDT_OK", "Cext": "WDT_C", "Rext/Cext": "WDT_RC", "VCC": "+3V3", "GND": "GND"})
R("system", "10k", "+3V3", "WDT_RC", note="watchdog time, resistor")
C("system", "100n 50V X7R", "WDT_C", "WDT_RC", note="watchdog time, capacitor")
C("system", "100n 50V X7R", "+3V3", "GND", note="watchdog decoupling")
R("system", PULL_DOWN, "WDT_KICK", "GND", note="pull-down: no kick while the module is not driving")
part("system", "U", "channel:SN74LVC1G08", "SN74LVC1G08DBVR", FP["sot5"], datasheet=DS["SN74LVC1G08"], note="may-run gate",
     by_name={"A": "WDT_OK", "B": "RUN", "Y": "STOP_OK", "VCC": "+3V3", "GND": "GND"})
C("system", "100n 50V X7R", "+3V3", "GND", note="may-run gate decoupling")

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
# Every signal is arranged so that HIGH, the level the isolator falls back to, is the harmless one:
#   CAN_TX    high is "recessive" (the bus left alone). So a module that is loading, blank or unplugged, whose pin is
#             open, leaves the bus alone without a pull resistor of ours.
#   CAN_RX    high is recessive: with the far side dead the FPGA sees a quiet bus.
#   STOP_ISO  high is "STOP". The stop line crosses the isolator UPSIDE DOWN since 2026-12-10 (below).
#   FAR_LOST  high is "the far side has no power", which also stops.
# The isolator is NOT changed for its F version, whose outputs default LOW: that would also make the CAN driver's
# TXD low, which is "dominant", whenever the battery side is off, and hold the whole bus (the chip gives up only
# after 1.2 to 4.0 ms each time: CAN p8).
#
# THE STOP LINE (the cable's wire is high to run). Three versions, each fixing a fault of the one before:
#   first:      the wire went straight across, high = run. With the cable out the far side has no power, every
#               output of the isolator goes HIGH, and the board read "run". Found in a review, 2026-12-09.
#   2026-12-09: the third channel, C, has its input tied to the far side's ground, so its output is low with power
#               and high without: FAR_LOST. RUN = RUN_ISO AND NOT FAR_LOST (an inverter and an AND gate).
#               FAULT, found by simulation (../../sim/18_can, 2026-12-10): between 1.7 and 2.25 V of far-side supply the
#               outputs are "undetermined" (ISO p29, note 1). A chip whose channel B has already gone to its default
#               (HIGH, "run") while channel C still follows its input (LOW, "power is there") reads "run": for 0.8 ms
#               after the cable is pulled, and for 2.2 ms while a cable's 5 V rises with the stop wire LOW.
#   2026-12-10: (this one) "run" is now the level the isolator can only give when it WORKS:
#       - on the far side a Schmitt inverter (SN74LVC1G14, on the cable's 5 V) sits between the stop wire and the
#         isolator's input: STOP_F = NOT RUN_F. It works from 1.65 V (G14 p6), below the isolator's 1.7 V.
#       - on the battery side RUN = NOR(STOP_ISO, FAR_LOST): one SN74LVC1G02 in place of the inverter and the AND gate.
#       RUN is high only if BOTH outputs are LOW. An output of this isolator is low only when its input side has
#       power AND its input is low; its fall-back level, HIGH, now means "stop" on both. The cases, each worked
#       through the parts by check.py part 7 and simulated in ../../sim/18_can:
#         far side powered, wire high   STOP_F low,  STOP_ISO low,  FAR_LOST low    RUN high: run
#         far side powered, wire low    STOP_F high, STOP_ISO high, FAR_LOST low    RUN low
#         far side powered, wire open   as wire low: 10 kohm pulls it down at the connector
#         far side unpowered            STOP_ISO high and FAR_LOST high (default)   RUN low, whatever the wire
#         far side at 1.7 to 2.25 V     each output is either following its input or at its default (the reading
#                                       taken of "undetermined": see NOT COVERED). Wire low: STOP_F is high (the
#                                       inverter works at this voltage), so STOP_ISO is high either way: RUN low.
#                                       Wire high: RUN may be high or low. It was asked to run.
#         battery side unpowered        the NOR gate and the may-run gate have no supply: nothing runs.
#         battery side at 1.7 to 2.25 V  (added after the audit of 2026-12-10, finding 18) the isolator's outputs are
#                                       "undetermined" for THIS supply too (ISO p29, note 1) and the gates work from
#                                       1.65 V. The 3.3 V regulator's power-good output holds RUN low: at the end of
#                                       this file, "THE 3.3 V RAIL MUST BE GOOD". check.py part 13.
#         STOP_ISO or FAR_LOST broken open at the NOR gate: NOT COVERED, an open CMOS input is not defined.
#   WHAT THE FPGA SIDE SEES: RUN has the same name and the same sense (high = run) and goes to the same may-run gate.
#   Since the audit of 2026-12-10 the gate's output, SYS_OK, is also an input of the FPGA (sys_ok: "TWO DIFFERENCES"). sim/14_closed_loop leaves this whole block out and drives RUN.
#   WHAT IT COSTS: no part more (one gate fewer on the battery side, one more on the far side, each with its 100 nF);
#   one new kind of part, the NOR gate; the inverter's 10 uA is drawn from the cable's 5 V; about 4.4 ns more delay
#   on the far side (G14 p8, at 5 V), nothing against the 0.2 us the wire itself takes (below).
#   Losing the cable still turns BOTH gate drivers off at once, through SYS_OK. The motors coast; there is no ramp
#   down (../decisions.md, 36 b: for the owner to confirm, as before).
#   NOT COVERED: (a) "undetermined" is read as "each channel is either following its input or at its default". If
#   an output could be LOW with its input high in that band, no arrangement of gates on the battery side would be
#   safe; the datasheet does not say which. Two channels would both have to be wrong at once. (b) timing shorter
#   than the simulation's models; (c) the isolator's table is typed into check.py, not measured.
#
# THE STOP WIRE'S OWN PARTS (2026-12-10; they replace the 5.1 V Zener, see "AGAINST A WRONG PLUG" below):
#   connector pin 1 -- 10 kohm to GND_F (stop if the wire is open) -- 10 kohm in series -- RUN_F -- the inverter's input,
#   with a diode from RUN_F up to +5V_F (onsemi BAS16L) and 2.7 kohm from +5V_F to GND_F (a "bleed" resistor).
#   The inverter's input needs no clamp to its own supply: it "accepts voltages to 5.5 V" whatever VCC is, and its
#   limit is 6.5 V (G14 p5, p6). So the diode has only to keep RUN_F under 6.5 V in a wrong plug.
#   THE SUMS (G14 = TI SCES218AA; BAS = onsemi BAS16LT1/D rev. 16; RES = Vishay D/CRCW e3, doc. 20035):
#   - reads HIGH: the input switches high at 3.33 V at most on 5.5 V, 2.74 V on 4.5 V (G14 p7). Its 5 uA (p7)
#     The local 24k to ground makes a divider. Require the cable to deliver at least 98 % of the
#     local cable-side supply on pin 1. Check at each end of the chain with all devices attached.
#   - reads LOW with the wire OPEN: 1.41 V at least (G14 p7, at 4.5 V). With either 10k open,
#     (5 + 30) uA times 24.24k gives 0.849 V maximum using BAS p2 at 25 V, 150 C. With the 24k
#     open use both 10k resistors. Limit resistor errors to 1 % including temperature.
#     The wrong-plug calculations below neglect current diverted by 24k for an upper bound.
#   - 24 V ON THE STOP WIRE BY MISTAKE, the cable's 5 V present (5.5 V at most): the diode feeds (24 - 5.5) / 9.9 kohm
#     = 1.9 mA into the far side's 5 V. The bleed resistor alone takes 5.5 / 2.73 kohm = 2.0 mA, so the rail does
#     not rise even if its source cannot take current back and the chips drew nothing. RUN_F sits one diode drop
#     above the rail: 5.5 + 0.855 V (BAS p2, at 10 mA) = 6.36 V, under the input's 6.5 V limit (G14 p5).
#   - 24 V on the stop wire, the cable's 5 V ABSENT: the two resistors divide it: 24 x 2.73 / (9.9 + 2.73) = 5.2 V on
#     the far side's rail at most (resistors 1 % the wrong way, the diode's drop and the chips' current left out),
#     under the 6 V limit of the isolator and the CAN chip (ISO p6, CAN p4). RUN_F 6.05 V. The far side is then
#     POWERED FROM THE STOP WIRE and reads it as "run": a wrong plug of this kind is survived, not detected.
#   - -24 V on the stop wire: the inverter's own input clamp carries 24 / 10 kohm = 2.4 mA of its 50 mA (G14 p5).
#   - the resistors: 24 V across the 10 kohm pull-down is 58 mW; across the series resistor 35 mW; a 0603 chip
#     resistor of the standard kind is rated 0.10 W (RES p1). Whose resistors are bought is not decided.
#   - THE 5 V WIRE BROKEN, THE STOP WIRE HIGH (this was "not worked out" until now): the stop wire feeds the far
#     side through the diode, and the bleed resistor holds the rail to 5.5 V x 2.73 / (9.9 + 2.73) = 1.19 V at most,
#     under the 1.7 V below which the isolator's outputs are at their default. STOP.
#   WHAT THE BLEED RESISTOR COSTS: 1.9 mA from the cable's 5 V (2.0 mA at 5.5 V), 11 mW, one 0603 part.
#   NOT COVERED: more than 24 V on the stop wire (the battery's 50 V would put 11 V on the far side); a stop wire
#   above 5.5 V in normal use; the diode's capacitance and the tracks' are 2 pF and a guess.
# NOT CHECKED BY sim/14_closed_loop: its rig drives RUN itself. ../../sim/18_can simulates this block.
# TWO DIFFERENCES from the old board, because of what the FPGA design has pins for:
#   - RUN was not taken to the FPGA. CHANGED 2026-12-10 (the audit's findings 0 and 7): SYS_OK, which is RUN and the
#     watchdog together, now goes to the FPGA through 1 kohm as the port sys_ok (J1 18). Without it the FPGA kept
#     driving a bridge the stop line had cut, its sums ran to full voltage, and the motor was hit with that when the
#     stop was released. The hardware path is unchanged: SYS_OK still gates each driver's ENABLE directly.
#   - CAN_RX keeps its 1 kohm into the module (CAN_RX_R is the socket's net). On the old board it limited the current
#     into an FPGA pin whose supply came up later than the isolator's. NOT VERIFIED for this module: whether its pins
#     need it has not been read. Value: no reference, design decision.
# 100 nF on each supply pin (ISO p31, p34).
part("can", "U", "Isolator:ISO7763DW", "ISO7763DWR", FP["iso"], datasheet=DS["ISO776x"], note="the isolator",
     by_name={"Vcc1": "+5V_F", "GND1": "GND_F", "INA": "CAN_RX_F", "INB": "STOP_F", "INC": "GND_F", "OUTD": "CAN_TX_F", "OUTE": None, "OUTF": None,
              "Vcc2": "+3V3", "GND2": "GND", "OUTA": "CAN_RX", "OUTB": "STOP_ISO", "OUTC": "FAR_LOST", "IND": "CAN_TX", "INE": "GND", "INF": "GND"})
C("can", "100n 50V X7R", "+5V_F", "GND_F", note="isolator decoupling, far side")
C("can", "100n 50V X7R", "+3V3", "GND", note="isolator decoupling, battery side")
R("can", "1k", "CAN_RX", "CAN_RX_R", note="into the module: CAN_RX")
# THE CAN DRIVER CHIP: TI TCAN1044AV (CAN p3, table 5-1): CAN FD to 5 Mbit/s (p1). VCC 4.5 to 5.5 V; VIO, which sets
# its logic levels, is tied to the same 5 V (1.7 to 5.5 V allowed: p4). STB to ground for normal mode: it has a pull-up
# inside, so left open the chip would sleep (p3, p16). If TXD is held low for 1.2 to 4.0 ms the chip lets go of the bus
# by itself (p8, p17). 100 nF at VCC and at VIO (p24). 4.7 uF for the far side as a whole: no reference, design decision.
part("can", "U", "channel:TCAN1044AV", "TCAN1044AVDRQ1", FP["soic8"], datasheet=DS["TCAN1044A"], note="CAN driver",
     by_name={"TXD": "CAN_TX_F", "RXD": "CAN_RX_F", "VCC": "+5V_F", "VIO": "+5V_F", "GND": "GND_F", "STB": "GND_F", "CANH": "CANH", "CANL": "CANL"})
C("can", "100n 50V X7R", "+5V_F", "GND_F", note="CAN driver decoupling, VCC")
C("can", "100n 50V X7R", "+5V_F", "GND_F", note="CAN driver decoupling, VIO")
C("can", "4.7u 10V X7R", "+5V_F", "GND_F", FP["C0805"], note="far side bulk capacitor")
# TWO IDENTICAL CONNECTORS, wired pin to pin, so the cable can go on to the next board: JST GH 5-pin, which lock and go
# in one way only (GH p1: 1 A, 50 V). Each carries the far side's 5 V and ground, the two bus wires and the stop line.
# The pin order is the old board's: no reference, design decision. ONE CONNECTOR PAIR FOR BOTH MOTORS: the two channels
# are two CAN identifiers on one bus (../decisions.md, 36 j).
# The stop line is high to run. 10 kohm pulls it low at the connector, so a cable that is plugged in with its stop
# wire broken stops the bridge. 10 kohm then leads to the far-side inverter (it was 4.7 kohm into the isolator until
# 2026-12-10: "THE STOP WIRE'S OWN PARTS", above).
# The 120 ohm end-of-bus resistor is fitted with a jumper, only on the last board of a cable.
# Protection diodes for the two bus wires at the connectors: TI ESD2CAN24 (CANESD p3: pins 1 and 2 the wires, 3 ground;
# 24 V working, p1).
for _i in (1, 2):
    part("can", "J", "Connector_Generic_MountingPin:Conn_01x05_MountingPin", f"CAN {_i}", FP["gh5"], datasheet=DS["JST-GH"], note=f"CAN connector {_i}",
         by_number={"1": "RUN_F_IN", "2": "GND_F", "3": "CANH", "4": "CANL", "5": "+5V_F", "MP": "GND_F"})
R("can", "10k", "RUN_F_IN", "GND_F", note="pull-down: stop if the stop wire is open")
R("can", "10k", "RUN_F_IN", "RUN_F", note="stop line series resistor")
# In a 1206 case since 2026-12-10 (../decisions.md, 42 b): 3 V across it (TCAN1044A p6, the driven bus at most) is
# 75 mW, 62.5 mW averaged, 62 % of an 0603's 100 mW, over bom.py's half. Use the same 0.66 W Panasonic part as the encoder terminations.
R("can", "120", "CANH", "CAN_TERM", FP["R1206"], note="end-of-bus resistor")
part("can", "J", "Connector_Generic:Conn_01x02", "CAN END", FP["hdr2"], by_number={"1": "CAN_TERM", "2": "CANL"}, note="jumper: fit on the last board only")
part("can", "D", "channel:ESD2CAN24", "ESD2CAN24DBZRQ1", FP["dbz"], datasheet=DS["ESD2CAN24"], note="CAN protection diodes",
     by_number={"1": "CANH", "2": "CANL", "3": "GND_F"})
# AGAINST A WRONG PLUG (drawn on 2026-12-10; the old board's audit fix 1.7, with parts from makers whose datasheets
# could be downloaded and read: ../datasheet-log.md, "the last five" and "the fixes after lessons 17 to 20"). The
# parts are at the end of this file, so that no part drawn before them is renamed.
#   BAS = onsemi BAS16LT1/D rev. 16 (BAS16L)      TVS = Vishay SMBJ5.0A thru SMBJ188A, doc. 88392, 09-Jan-2024
# 1. A DIODE FROM THE STOP LINE UP TO THE FAR SIDE'S 5 V, after the 10 kohm: onsemi BAS16LT1G, SOT-23, pin 1 anode
#    (RUN_F), pin 3 cathode (+5V_F), pin 2 not connected (BAS p1, and the case drawing, style 8). 100 V; 0.715 V at
#    most at 1 mA and 0.855 V at 10 mA; it leaks 30 uA at most at 25 V and 150 C; 2 pF (BAS p2).
#    With it, 2.7 kohm from +5V_F to GND_F. The sums are in "THE STOP WIRE'S OWN PARTS", above.
#    IT REPLACES A 5.1 V ZENER to the far side's ground (onsemi BZX84C5V1LT1G, the same footprint and the same
#    reference). The Zener's fault, found by ../../sim/18_can: it may conduct from 4.2 V at 1 mA and the datasheet
#    gives nothing below 1 mA, while the 4.7 kohm then drawn could give it only 0.28 mA: a low part could hold a
#    5 V stop wire under the level that reads high. A board that would not run.
# 2. A SURGE DIODE across the far side's 5 V: Vishay SMBJ5.0A, one-directional, the band marks the cathode (TVS p1).
#    It stands off 5.0 V, breaks down between 6.40 and 7.07 V at 10 mA, and holds 9.2 V at 65.2 A for a 1 ms surge
#    (TVS p2, the row SMBJ5.0A; 600 W peak, p1). It leaks up to 0.8 mA at 5 V (same row): a load on the cable's 5 V.
#    NOT COVERED: it does not keep the 5 V under the chips' own limit. The isolator's supply may not exceed 6 V (ISO
#    p6) and the diode starts above that. It takes a short surge; it does not make a steady 12 V or 24 V on the 5 V
#    pin survivable. CABLE 5 V AND GROUND SWAPPED (corrected 2026-12-10, pin review P5; ../decisions.md, 42 p): the
#    far side's rail sits one forward drop below its ground. Vishay gives no forward drop under 50 A (TVS p2 note 6),
#    so nothing keeps it above the isolator's -0.5 V (ISO p6) or the CAN chip's -0.3 V (CAN p4). NOT SURVIVED BY
#    DESIGN; the diode itself is rated 100 A for 8.3 ms only (TVS p1). The connector is keyed: a cable made wrong.
#    Its footprint is KiCad's Diode_SMD:D_SMB: pads 2.5 long by 2.3 mm wide, 1.8 mm between them. Vishay asks for pads
#    at least 1.52 long by 2.18 mm wide and at most 2.159 mm between them (TVS p5, "Mounting Pad Layout"): it fits.
#    Pad 1 is the cathode: KiCad's convention for its diode footprints, not read from a document.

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
# Differential build, RLS RM36IC 13B reference (RM36D01_05 p4). Drive both legs.
# Each pair terminates in 120 ohms plus 10 nF in series. A capacitor blocks the
# steady 120 ohm path which would collapse the idle bias. Missing connectors
# read high on A, B and Z. This alone cannot prove the encoder is attached.
# Fit all six resistors. Single-ended and open-collector inputs are unsupported.
# 2.2k to +3V3 on the positive input, 4.7k each way on the negative input.
# H33: ground pin 9 separates the thermistor (10) and Z- (8). Monitor index
# validity separately. H31/32: segregate all sensor wiring from motor power.
# A phase-to-sensor short is destructive. See HARNESS.md.
#
# THE ENCODER'S SUPPLY: the board's 5 V through a TI TPS2553DBVR for each port, so that a short on one motor's cable
# does not take the other's encoder, or the 5 V rail, with it. Limited to
# 499 / 551 / 610 mA (least / typical / most) by 47.5 kohm on ILIM (LIM p16 and p17, equations 1 to 3), under the
# connector's 1 A (GH p1). 100 nF at IN (LIM p4, p21); 10 uF at OUT as the old board (no reference, design decision).
# 0.27 ohm BETWEEN THE SWITCH AND THE CONNECTOR SINCE 2026-12-10 (Bourns CRL1206-FW-R270ELF, 1206, 1 %, 0.50 W:
# CRL = Bourns "CRL Series", rev. 03/05/25, p1; parts at the end of this file). The fault, found by
# ../../sim/19_encoder_ports: the switch answers a short in 2 us, typical (LIM p7), and until then only its 85 milliohm
# (p6) stood between the 5 V rail's 59 uF and a dead short at the connector: the rail fell to 3.5 V, under the
# 3.6 V the module wants. With 0.27 ohm more the current in those 2 us is 5 / 0.355 = 14 A at most and the rail
# loses 5 V x (1 - exp(-2 us / (0.355 ohm x 59 uF))) = 0.46 V. The switch's output and its 10 uF are now the net
# M<n>_ENC_SW; M<n>_+5V_ENC is still the connector's pin.
#   WHAT IT COSTS: one 1206 resistor a port, and voltage at the encoder: with the switch's own 95 milliohm at most
#   (LIM p6), 18 mV at 50 mA, 73 mV at 200 mA, 182 mV at the least limit (499 mA) and 223 mV at the most (610 mA).
#   So an encoder that needs 4.75 V has it at any current the limit allows if the rail is an exact 5 V; the 5 V
#   regulator's own tolerance has not been added, and no encoder is chosen.
#   In the limit the resistor carries 0.61 A: 0.61^2 x 0.27 = 100 mW of its 0.50 W.
#   NOT VERIFIED: the 2 us pulse. 14 A is 53 W in the resistor for 2 us (0.1 mJ). The datasheet gives a 5 s overload
#   (2.5 times the rated voltage, CRL p1) and no pulse curve. And the 2 us itself is typical, not a limit, and the
#   datasheet gives no current for it: with 5 us the rail would lose 1.06 V and still hold 3.9 V.
# STATIC DISCHARGE AT THE CONNECTOR (2026-12-10; ../../sim/19_encoder_ports listed it as not covered):
#   - the six encoder wires get NO diode of ours. The receiver's own inputs are rated for it: +-8 kV contact and
#     +-15 kV through air by IEC 61000-4-2 (RX p4, "ESD Ratings"), the same figures a diode array offers. The one
#     array read that leaves the inputs their -7 to +7 V range, TI TPD2E007 (SLVS796I: +-13 V working, 15 pF), does
#     not conduct below 14 V (p5), and 14 V is already the receiver's own limit (RX p4): it could not be shown to
#     keep a pin inside its rating. It would cost three parts and 15 pF a wire for each port. An array that clamps
#     near 6 V (below) would take away the range below ground. FOR THE OWNER TO CONFIRM: ../decisions.md, 40.
#   - the THERMISTOR wire (pin 10) and the 5 V pin (pin 1) had nothing: the thermistor wire reaches a converter's
#     input through 1 kohm. They get one TI TPD4E1U06DBVR a port, the old board's part (ESD = SLVSBQ9E): four diodes
#     to ground, pins 1 D1+, 6 D1-, 3 D2+, 4 D2-, 2 GND, 5 not connected (ESD p3). +-15 kV contact and air (p4); stands
#     off 5.5 V, breaks down between 6.5 and 8.5 V at 1 mA, leaks 10 nA at most at 2.5 V, 1 pF at most (p5). D1+ on
#     the 5 V pin, D1- on the thermistor wire; D2+ and D2- have no job and are tied to ground with the GND pin (the
#     four diodes are alike; which guards which is ours). 10 nA into the thermistor's 10 kohm is 0.1 mV.
#     NOT COVERED: it is for static only. It does not make a wrong voltage on either pin survivable.
# TWO DIFFERENCES from the old board, because the FPGA design has no pins for them:
#   - EN is tied to the 5 V: the port is on whenever the board is (EN is high from 1.1 V and may be at up to 6.5 V:
#     LIM p5). The old board switched it from the FPGA.
#   - FAULT is left open: nothing tells the FPGA that the supply is in its limit. It sees the encoder's signals stop.
#   Both are design decisions with no reference. The old board's choice between 5 V and 3.3 V is cut (36 i).
#
# THE CONNECTOR: JST GH 10-pin, locking and keyed (GH p1: 1 A, 50 V). 1 the 5 V, 2 ground, 3/4 A+/A-, 5/6 B+/B-,
# 7/8 Z+/Z-: the old board's first eight pins. Pins 9 and 10 carried an absolute encoder's clock there; that is cut,
# and they now carry GROUND (9) and THE MOTOR'S THERMISTOR (10) (to the sensing block's 10 kohm pull-up and 1 kohm).
# On the old board the thermistor came in on the Hall port, which is gone. CLAUDE'S CHOICE, not the owner's, and it
# has a cost: a motor whose thermistor and encoder are on separate cables needs them joined into one plug.
def encoder_port(n):
    def m(net):
        return f"M{n}_{net}"
    enc = f"encoder{n}"
    part(enc, "U", "channel:TPS2553", "TPS2553DBVR", FP["sot6"], datasheet=DS["TPS2553"], note=f"encoder supply switch, motor {n}",
         by_name={"IN": "+5V", "GND": "GND", "EN": "+5V", "FAULT": None, "ILIM": m("ENC_ILIM"), "OUT": m("ENC_SW")})
    R(enc, "47.5k 1%", m("ENC_ILIM"), "GND", note="encoder supply current limit")
    C(enc, "100n 50V X7R", "+5V", "GND", note="encoder supply switch input")
    C(enc, "10u 10V X7R", m("ENC_SW"), "GND", FP["C0805"], note="encoder supply output")
    part(enc, "J", "Connector_Generic_MountingPin:Conn_01x10_MountingPin", f"MOTOR {n} ENCODER", FP["gh10"], datasheet=DS["JST-GH"], note=f"encoder connector, motor {n}",
         by_number={"1": m("+5V_ENC"), "2": "GND", "3": m("ENC_AP"), "4": m("ENC_AN"), "5": m("ENC_BP"), "6": m("ENC_BN"),
                    "7": m("ENC_ZP"), "8": m("ENC_ZN"), "9": "GND", "10": m("TEMP_MOTOR_IN"), "MP": "GND"})
    rx = {"G": "+3V3", "G_N": "GND", "VCC": "+3V3", "GND": "GND", "4A": None, "4B": None, "4Y": None}
    for ch, sig in ((1, "A"), (2, "B"), (3, "Z")):
        p_net, n_net = m(f"ENC_{sig}P"), m(f"ENC_{sig}N")
        rx.update({f"{ch}A": p_net, f"{ch}B": n_net, f"{ch}Y": m(f"ENC_{sig}")})
        R(enc, "120", p_net, m(f"ENC_{sig}C"), FP["R1206"], note=f"encoder {sig} termination")
        # 2.2 KOHM since 2026-12-10 (lesson 19 re-checked; ../decisions.md, 42 q): with 4.7 kohm the idle pair read only
        # +68 mV with the receiver's inputs unequal (4k and 17k, RX p5: no maximum, no matching), UNDEFINED under its
        # 200 mV. With 2.2 kohm: +479 mV (sim/19_encoder_ports). COST: 1.5 mA into each + wire an encoder pulls low.
        R(enc, "2.2k", "+3V3", p_net, note=f"encoder {sig} bias, +")
        R(enc, "4.7k", "+3V3", n_net, note=f"encoder {sig} bias, - upper")
        R(enc, "4.7k", n_net, "GND", note=f"encoder {sig} bias, - lower")
    part(enc, "U", "channel:AM26LV32E", "AM26LV32EIPWR", FP["pw16"], datasheet=DS["AM26LV32E"], note=f"encoder receivers, motor {n}", by_name=rx)
    C(enc, "100n 50V X7R", "+3V3", "GND", note="encoder receivers decoupling")


for _n in CHANNELS:
    encoder_port(_n)

# ---------------------------------------------------------------- block 3: the supplies
# From the battery's bus to the two rails the board uses, in three steps, each a "buck" regulator (a switch and a coil
# that turn a higher voltage into a lower one with little loss):   VBUS -> 12 V -> 5 V -> 3.3 V.
# A COPY of ../channel/circuit.py's "the supplies": the same three regulators, coils and values. Every IC pin was read
# again from the maker's PDF on 2026-12-09: ../datasheet-log.md, "The two-channel board: the supplies (block 3)".
#   BK12 = TI LM5164, SNVSAU4D     BK5 = TI TPS62933, SLUSEA4D     BK3 = TI TLV62569, SLVSDG1C
#   SRR, SRP70, SRP40 = Bourns SRR1208 (rev. 01/17), SRP7028A, SRP4020TA.   SRN = Bourns SRN8040TA, the 12 V coil until 2026-12-10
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
#     watchdog (SN74LVC1G123 p5: 0.28 working) and its timing resistor, may-run gate 0.6
#     the 17 pull-downs the module drives, if it held every one high at once:
#       17 x 3.3 V / 1.5 kohm (by Ohm's law; through the module's bank pins)        37.4
#     the module's I/O banks besides: ALLOWANCE (see "THE MODULE'S CURRENT")        50.0
#                                                                3.3 V in all:    180 mA.  Regulator: 2 A (BK3 p1, p8)
#   5 V:
#     2 encoder ports, each at its switch's limit, 610 mA at most (block 8)      1220
#     the module: ALLOWANCE (see "THE MODULE'S CURRENT")                          200
#     the 3.3 V regulator: 180 mA x 3.3 V / 85 % / 5 V                            140
#                                                                  5 V in all:   1560 mA.  Regulator: 3 A (BK5 p3)
#   12 V:  the 5 V regulator: 1.560 A x 5 V / 85 % / 12 V                         765 mA.  Regulator: 1 A (BK12 p1)
#   From the bus at 50.4 V: 0.765 A x 12 V / 85 % = 10.8 W, 0.21 A. All of this is with BOTH encoder cables shorted.
#   With two encoders drawing 50 mA each (a guess: none is chosen) the 5 V rail carries 0.44 A and the 12 V rail 0.22 A.
#   85 % for each regulator is an ALLOWANCE: no efficiency curve was read at these loads.
# THE MODULE'S CURRENT IS STILL NOT A SOURCED WORST CASE, and cannot be made one from what the makers publish:
#   - Sipeed: "Working Current: Depends on actual operating conditions" (specification v1.0, section 1.2). Its module
#     schematic (p4) shows what the 5 V feeds: a three-output regulator (TMI7003C: 1.8, 3.3 and 2.5 V) and two
#     SY8089AAC (1.2 V and 0.9 V). Those regulators' datasheets were NOT read, so their limits are not known here.
#   - Gowin gives only the FPGA's STANDING current, typical, at 25 C (DS1103-1.1.1E table 3-19, p55 of 87; GW5A-25):
#     core 30 mA at 0.9 V, auxiliary 2 mA, 1 mA for each bank at 2.5 V, 4 mA for the regulator inside. That is about
#     45 mW, 11 mA from 5 V at 85 %. The RUNNING current depends on the design loaded; Gowin's manual sends the reader
#     to its own power tool for it (UG987, 2.3), which is not open source and was not used.
#   So 200 mA at 5 V (1 W) and 50 mA for the banks stay ALLOWANCES: about 18 times the standing figure, and no more
#   than that can be said. What CAN be checked is the room behind them (check.py, part 5): with both encoder cables
#   shorted, the module could take about 680 mA at 5 V, 3.4 times its allowance, before the 12 V regulator reaches its
#   1 A rating. With no cable shorted there is far more. The five 5 V contacts carry 0.3 A each (Hirose p5): 1.5 A.
#   A bank's pins together may not carry more than 8 mA times the number of pins (DS1103-1.1.1E, the notes under the pin tables, p59 to p63): the pull-downs
#   are 2.2 mA a pin.
#   TO BE MEASURED on the first module, with the real design loaded. Until then this is the weakest figure in the sum.
# THE PEAKS, which are what a regulator's limit and a coil's rating are about. A buck's coil current rises and falls
# around the load current by half its "ripple" each way: ripple = Vout x (1 - Vout / Vin) / (frequency x inductance).
#   12 V: 12 x (1 - 12/75) / (300 kHz x 68 uH) = 0.49 A at 75 V in (more than this board's bus reaches: it trips at
#         60.3 V). Peak 0.765 + 0.25 = 1.01 A. The regulator's limit is 1.25 A at least and 1.75 A at most (BK12
#         p6); the coil carries 1.80 A and saturates at 2.60 A (SRR p1; see the coil, below). So 0.765 A fits, with
#         0.24 A to spare under the chip's lowest limit. THIS IS THE TIGHT RAIL: at
#         the regulator's headline 1 A the peak would touch its lowest limit, so 1 A is not to be planned on.
#         Its shortest on-time, at 75 V: 100 kohm / (75 V x 2.5) = 0.53 us (BK12 p12 eq. 11), over the 50 ns least (p4).
#   5 V:  5 x (1 - 5/12) / (500 kHz x 6.8 uH) = 0.86 A. Peak 1.56 + 0.43 = 1.99 A. Limit 4.2 A at least (BK5 p6);
#         coil 4.5 A, saturates at 8 A (SRP70 p1).
#   3.3 V: 3.3 x (1 - 3.3/5) / (1.5 MHz x 2.2 uH) = 0.34 A. Peak 0.18 + 0.17 = 0.35 A. Limit 3 A at least (BK3 p5);
#         coil 4.0 A, saturates at 6.0 A (SRP40 p1). This regulator is far larger than the
#         load: kept because it is the part already proven, not because the load needs it.
# NOT CHECKED: how hot the 12 V regulator runs at 0.77 A from 50 V; the regulators' behaviour into the encoder
# switches' limit. THE RAILS' ORDER AT POWER-UP: Gowin asks for none between the FPGA's core and its pin supplies
# (UG304-1.3.8E, 3.3) and recommends only that the auxiliary supply comes before the core (UG987-1.3.3E, 2.3), which
# is inside the module. Our +3V3, which feeds the three bank supplies, starts when the 5 V does, as the module's own
# regulators do; which is first has not been worked out and nothing read says it matters.
LOADS = {       # (what, how many, mA each, where the figure comes from). check.py part 5 counts the parts and adds these up.
    "+3V3": [("rail and stop interlocks", 1, 5.5, "RAILS.md, bias, logic and divider allowance"), ("INA240", 6, 2.6, "INA240 p5"), ("ADS7038", 4, 1.16, "ADS7038 p6"), ("LM339LV", 4, 0.2, "LM339LV p12"), ("AM26LV32E", 2, 17.0, "AM26LV32E p5"),
             ("logic packages, a channel's", 2, 3.14, "ICC 10 uA x 14, delta-ICC 500 uA x 6"), ("pull resistors and dividers, a channel's", 2, 8.9, "by hand"),
             ("DRV8353RS", 2, 2.5, "DRV8353 p15, IVREF at most, at 5 V"), ("ISO7763DW", 1, 8.4, "ISO7763 p16"), ("watchdog and may-run gate", 1, 0.6, "SN74LVC1G123 p5, by hand"),
             ("pull-downs held high by the FPGA's pins", 17, round(3.3 / float(PULL_DOWN.rstrip("k")), 2), f"Ohm's law, 3.3 V / {PULL_DOWN}ohm"), ("the module's I/O banks besides", 1, 50.0, "ALLOWANCE")],
    # 4 mA for the driver and 0.8 mA comparator. 2 x 12.6/4.65k = 5.42 mA, bias plus enable <2 mA,
    # both gates' 10k pull-downs <2.6 mA. Two gates at 200 nC each, 25 kHz = 10 mA. Round up to 26.
    "+12V": [("12 V divider",1,.1,"RAILS.md"), ("disabled buck, VIN", 2, .25, "DRV p17 176 uA at 48 V, 250 uA allowance at 12 V"), ("brake control and gate charge", 1, 26., "BRAKING.md, including 25 kHz allowance")],
    "+5V": [("rail sensing and 5 V divider", 1, .1, "RAILS.md"), ("TPS3700", 3, .013, "SBVS187G p6"), ("TPS2553", 2, 610.0, "TPS2553 p16 eq. 1"), ("the module", 1, 200.0, "ALLOWANCE")],
}
BY_HAND = {"+3V3": 186, "+5V": 1565, "+12V": 794}       # mA, the sums in the comment above; check.py part 5 adds LOADS up again
EFFICIENCY = 0.85       # allowance
RATED = {"+3V3": 2000.0, "+5V": 3000.0, "+12V": 1000.0}       # mA: BK3 p1, BK5 p3, BK12 p1
PEAK_LIMIT_12V = 1250.0       # mA, the 12 V regulator's peak limit at least (BK12 p6)
PEAK_LIMIT_12V_MOST = 1750.0  # mA, the same limit at most (BK12 p6): the coil must saturate "well above" it (p18)
COIL_12V_SATURATES = 2600.0   # mA, typical, inductance down 10 % (SRR p1, the row SRR1208-680YL)

# 12 V: TI LM5164DDAR, 6 to 100 V in, 1 A (BK12 p1, p4; pins p3). The values are TI's own 12 V design (BK12 p16 figure
# 7-1, p17 table 7-1) at 300 kHz: RON 100 kohm (p12 eq. 12, p17), feedback 453 kohm over 49.9 kohm on its 1.2 V
# reference (p5: 12.09 V), ripple injection 453 kohm and 3.3 nF with 56 pF to FB (p19), 2.2 nF from BST to SW (p3).
# Coil 68 uH, TI's value. EN/UVLO joined to VIN (allowed: p14; rated 100 V, p4): on
# whenever the bus is. PGOOD open. Input and output capacitors: the old board's values.
# THE COIL IS A BOURNS SRR1208-680YL SINCE 2026-12-10 (it was an SRN8040TA-680M). The fault, found by
# ../../sim/17_supplies: TI asks that "the saturation current of the inductor is well above the current limit setting"
# (BK12 p18), the limit may be as high as 1.75 A (p6), and the old coil lost 30 % of its inductance AT 1.75 A (SRN p1).
# In an overload a chip with a high limit would have run it at its saturation current.
#   The new one (SRR p1, the row SRR1208-680YL): 68 uH +-15 %, shielded, 0.135 ohm at most, 1.80 A for a 40 C rise,
#   and 2.60 A of saturation current, where it has lost 10 % (typical): 1.49 times the chip's highest limit.
#   WHAT IT COSTS: 12.7 x 12.7 mm and 8.5 mm tall at most, against 8 x 8 x 4 mm: 97 mm2 more board. The twelve bulk
#   capacitors are taller (16.5 mm). Its resistance is lower (0.135 ohm at most; the old one's was 0.205), so it runs
#   cooler. Footprint: this board's own, dual:L_Bourns_SRR1208_12.7x12.7mm, written by footprints.py from the
#   "Recommended Layout" on SRR p1 (two pads 4.0 x 7.0 mm, 6.0 mm between them); check.py part 8 reads it back.
#   NOT COVERED: 2.60 A is a TYPICAL figure and the datasheet gives no least; how the inductance falls between 1.75
#   and 2.6 A is not drawn in it. Others looked at: SRR1260-680M saturates at 2.10 A (25 % down), too close.
part("supply", "U", "channel:LM5164", "LM5164DDAR", FP["dda"], datasheet=DS["LM5164"], note="12 V regulator",
     by_name={"VIN": "VBUS", "EN/UVLO": "VBUS", "GND": "GND", "EP": "GND", "RON": "BK12_RON", "FB": "BK12_FB", "BST": "BK12_BST", "SW": "BK12_SW", "PGOOD": None})
for _i in range(2):
    C("supply", "1.5u 100V X7R C1210J155K1RACAUTO", "VBUS", "GND", FP["C1210"], note=f"12 V regulator input, {_i + 1} of 4")
R("supply", "100k", "BK12_RON", "GND", note="12 V regulator on-time")
C("supply", "2.2n 50V X7R", "BK12_BST", "BK12_SW", note="12 V regulator boot capacitor")
part("supply", "L", "Device:L", "SRR1208-680YL 68u 1.8A", FP["srr1208"], by_number={"1": "BK12_SW", "2": "+12V"}, datasheet=DS["SRR1208"], note="12 V regulator inductor")
R("supply", "453k", "+12V", "BK12_FB", note="12 V feedback, upper")
R("supply", "49.9k", "BK12_FB", "GND", note="12 V feedback, lower")
R("supply", "453k", "BK12_SW", "BK12_RA", note="12 V ripple injection, resistor")
C("supply", "3.3n 50V X7R", "BK12_RA", "+12V", note="12 V ripple injection, capacitor")
C("supply", "56p 50V C0G", "BK12_RA", "BK12_FB", note="12 V ripple injection, coupling")
for _i in range(2):
    C("supply", "22u 25V X7R", "+12V", "GND", FP["C1210"], note=f"12 V output, {_i + 1} of 2")
# 5 V: TI TPS62933DRLR, 3.8 to 30 V in, 3 A (BK5 p1, p3, p6; pins p3 and p4). 500 kHz with RT open (p3); EN open: enabled
# (p3). Feedback 53.6 kohm over 10.2 kohm on its 0.8 V reference: 5.004 V (TI's own 5 V example, p28, p29). 6.8 uH (p31)
# on a Bourns SRP7028A-6R8M. 10 uF and 100 nF in (p32), 100 nF from BST to SW (p29), 33 nF soft start, about 5 ms (p29).
# 2 x 22 uF out: the old board's value.
part("supply", "U", "channel:TPS62933", "TPS62933DRLR", FP["drl"], datasheet=DS["TPS62933"], note="5 V regulator",
     by_name={"VIN": "+12V", "EN": None, "RT": None, "GND": "GND", "SW": "BK5_SW", "BST": "BK5_BST", "SS": "BK5_SS", "FB": "BK5_FB"})
# THE KINDS AND VOLTAGES ARE NAMED SINCE THE AUDIT OF 2026-12-10 (finding 19; ../decisions.md, 41 i), as the 3.3 V
# regulator's were: the boot capacitor "X5R or better ... a 16-V or higher voltage rating" (BK5 p29); the output
# 2 x 22 uF now 25 V X7R, the 12 V rail's own part, because TI's figures are EFFECTIVE ones, 10 uF at least and 20 uF
# typical at 5 V and 500 kHz (BK5 p32, table 10-2), and a 10 V part at 5 V keeps less of its value.
# OPEN, NOT FIXED: with HALF the printed value left (an allowance) a dead short at an encoder plug takes the rail to
# 4.1 V if the switch answers in its typical 2 us, and to 3.1 V, under the module's 3.6 V, if it takes 5 us (check.py
# part 13 prints it). Two more 22 uF at the module were tried on 2026-12-10 and TAKEN OUT AGAIN: lesson 17's load step
# then no longer agreed with its hand figure (54 mV against 35), and TI's largest allowed capacitance is not read.
# NOT VERIFIED: no capacitor maker's own curve could be downloaded (TDK, Wurth, Murata, KEMET, Panasonic: refused or
# not found, 2026-12-10); TI's LARGEST allowed output capacitance (BK5 p32 points to another report) was not read.
C("supply", "10u 25V X7R", "+12V", "GND", FP["C0805"], note="5 V regulator input, 10u")
C("supply", "100n 25V X7R", "+12V", "GND", note="5 V regulator input, 100n")
C("supply", "100n 16V X7R", "BK5_BST", "BK5_SW", note="5 V regulator boot capacitor")
C("supply", "33n 50V X7R", "BK5_SS", "GND", note="5 V regulator soft start")
part("supply", "L", "Device:L", "SRP7028A-6R8M 6.8u 4.5A", FP["srp7028"], by_number={"1": "BK5_SW", "2": "+5V"}, datasheet=DS["SRP7028A"], note="5 V regulator inductor")
R("supply", "53.6k 0.1%", "+5V", "BK5_FB", note="5 V feedback, upper")
R("supply", "10.2k 0.1%", "BK5_FB", "GND", note="5 V feedback, lower")
for _i in range(2):
    C("supply", "22u 25V X7R", "+5V", "GND", FP["C1210"], note=f"5 V output, {_i + 1} of 2")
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
     by_name={"VIN": "+5V", "EN": "+5V", "GND": "GND", "SW": "BK33_SW", "FB": "BK33_FB", "PG": "PG33"})
C("supply", "4.7u 10V X7R", "+5V", "GND", FP["C0805"], note="3.3 V regulator input")
part("supply", "L", "Device:L", "SRP4020TA-2R2M 2.2u 4A", FP["srp4020"], by_number={"1": "BK33_SW", "2": "+3V3"}, datasheet=DS["SRP4020TA"], note="3.3 V regulator inductor")
R("supply", "453k 0.1%", "+3V3", "BK33_FB", note="3.3 V feedback, upper")       # the tolerance is stated since 2026-12-10: the over-voltage level follows this rail
R("supply", "100k 0.1%", "BK33_FB", "GND", note="3.3 V feedback, lower")
C("supply", "6.8p 50V C0G", "+3V3", "BK33_FB", note="3.3 V feedback, feed-forward")
C("supply", "10u 10V X7R", "+3V3", "GND", FP["C0805"], note="3.3 V regulator output")

# ---------------------------------------------------------------- block 2: the module's socket
# The FPGA is on a bought module, Sipeed's Tang Primer 25K, which plugs into two 60-pin board-to-board connectors on
# this board. This block is those two connectors (J1 and J2 in Sipeed's naming), the module's supplies, a header for
# programming it, and the choice of which module pin each of the board's 41 signals goes to.
#
# WHERE THE PINOUT COMES FROM. Since 2026-12-10 from SIPEED'S OWN FILES, fetched from dl.sipeed.com (folder
# TANG/Primer_25K) and kept in docs/datasheets/sipeed_tang_primer_25k/ (../datasheet-log.md, "the last five"):
#   SOM  = Tang_Primer_25K_52300_Schematic.pdf, the module's own schematic (5 pages; p3 the FPGA, p5 the connectors)
#   DOCK = Tang_Primer_25K_Dock_60033_Schematic.pdf, Sipeed's own base board
#   SIPFP = Tang_Primer_25K_Footprint.kicad_pcb, Sipeed's KiCad footprint of the two sockets for a base board
#   DIM  = Tang_Primer_25K_52300_Dimension.pdf and .dxf, the module's outline drawing
#   and Gowin's documents for the FPGA: DS1103 (datasheet), UG985 (pin list), UG987 (schematic manual), UG304.
#   MODULE_IO and MODULE_OTHER below were first taken from a distributor's copy of "Sipeed Tang Primer 25K
#   Specification v1.0", section 3. ALL 120 PINS WERE COMPARED WITH SOM ON 2026-12-10 (the 75 FPGA pins by script: net
#   name at each connector pin on p5 against the ball of that net on p3; the 45 supply, ground and camera pins by
#   eye from p5): NO DIFFERENCE. The specification itself is still the distributor's copy: Sipeed's site would not
#   give that one file to a plain request (see the log).
#   The module's plugs have four more contacts each, S1 to S4, shield tabs joined to its ground (SOM p5). The
#   socket of this board, the DF40C without retention tabs, has none.
#   - The connectors: DF40C-60DP-0.4V(51) on the module (SOM p5), DF40C-60DS-0.4V(51) on the base board. Hirose's
#     DF40 catalogue: a 60-position receptacle for a 1.5 mm stacking height (p8); 0.3 A a contact, 50 V (p5).
#
# WHICH PAD IS PIN 1, AND WHERE THE TWO SOCKETS GO (the constraint for the layout; check.py part 8 checks the
# footprint, NOT the placement: there is no board yet).
#   Hirose: "This connector has no polarity" (p8, note 4): the part does not say. Sipeed's own footprint file does
#   (SIPFP, read with KiCad's Python module). Looking at the TOP of the base board:
#     - the two sockets are parallel, the same way round, one straight above the other: their centres have the same
#       x and are 13.97 mm apart (SIPFP: J2 at y 89.8906, J1 at y 103.8606; DIM prints "14.0"). J2 IS THE UPPER ONE.
#     - in each socket, pin 1 is the LEFT end of the UPPER row; odd numbers run to the right along the upper row,
#       even numbers along the lower row, pin 2 under pin 1.
#     - this board's footprint (dual:Hirose_DF40C-60DS-0.4V_51) is drawn the same way at 0 degrees, so BOTH SOCKETS
#       ARE PLACED AT THE SAME ANGLE, J2's centre 13.97 mm from J1's, on the side of J1's ODD row.
#     - the module covers 22.86 x 17.78 mm (DIM: "22.9", "17.8"; the DXF gives 22.86 and 17.78), centred between the
#       two sockets. It has four 1.7 mm holes at the corners of a 19.05 x 13.97 mm rectangle: each socket's centre is
#       midway between two of them, so the holes are 9.525 mm either side of each socket's centre along its length.
#       On the module the holes' pads are ground (SOM p5, M1 to M4).
#     - the module's board stands 1.5 mm above this one (Hirose p8) and HAS PARTS ON ITS UNDERSIDE (DIM: 3.1 mm thick
#       in all with a 1.1 mm board). Their heights are not dimensioned. KEEP THE AREA UNDER THE MODULE FREE OF PARTS.
#   NOT COVERED: (a) the plug has no key and the hole pattern is symmetric, so THE MODULE CAN BE PLUGGED IN TURNED
#   HALF A TURN, which puts 5 V on other pins. The board needs a printed outline with one marked corner; nothing
#   electrical stops it. (b) Hirose: "avoid supporting the PCB only with the connectors" (p21): the four holes are for
#   spacers, 1.5 mm tall. (c) Sipeed's pads are 0.20 x 0.70 mm at 0.3988 mm, rounded to thousandths of an inch;
#   ours are Hirose's millimetre figures. (d) the distances above are Sipeed's files', not measured on a module.
#
# THE MODULE'S SUPPLIES:
#   1. the main supply: J2 pins 52 to 60 (even), VCC_5V on SOM p5: the board's +5V. It feeds the module's five
#      regulators (SOM p4). "3.6 to 5.5 V" is the specification's figure (the distributor's copy). Five contacts at
#      0.3 A each (Hirose p5) against the 200 mA allowance in the load sum above.
#   2. the three bank supplies, which set the voltage of 58 of the pins: VCCIO0/1 (J1 24, 26), VCCIO2/3 (J2 2, 4) and
#      VCCIO6/7 (J1 29, 31). All three to +3V3, so every signal on this board is at 3.3 V. Sipeed's own base board
#      feeds them from the MODULE's 3.3 V through a ferrite bead each (DOCK p1); ours come from the board's +3V3,
#      because the module's 3.3 V has no stated current. Banks 4, 5 and 10 (READY, DONE, the programming pins and the
#      three bank-5 pins used below) are fed inside the module from its own 3.3 V (SOM p3).
#   3. THE START-UP RESISTORS (drawn on 2026-12-10). The module carries none on these pins (SOM: its only pull-ups
#      are on the flash memory). Each goes to MOD_3V3, the module's own 3.3 V output (J2 46, 48, 50), because that is
#      the supply of the pins they pull:
#        READY (J1 17) and DONE (J1 25): 4.7 kohm up, each. Both are open-drain: "READY/DONE is open-drain output,
#          external pull-up resistance is required" (Gowin UG987, figure 3-1 and its notes, which show 1 kohm to
#          3.3 V). Sipeed's base board uses 49.9 kohm, with a light on each (DOCK p1). 4.7 kohm is between the two:
#          no reference, design decision. A READY held low keeps the FPGA from loading at all.
#        JTAG_TCK (J2 21): 4.7 kohm DOWN, Gowin's value (UG987 figure 4-1). Sipeed's base board: 5.1 kohm down.
#        JTAG_TMS (J2 23): 4.7 kohm up. The pin has a weak pull-up inside (UG987 figure 4-1). The resistor is there for
#          the ball's other job: after loading, a GW5A turns to its "SSPI" programming mode, and "if SSPI mode is not
#          used, make sure that SSPI_HOLDN has a pull-down resistor or SSPI_CSN has a pull-up" (UG987 4.1.1).
#          SSPI_CSN is this same ball, B1 (UG985 MG121N list). Sipeed's base board has no resistor here.
#        RECONFIG_N (J2 13): left OPEN. It is an input with a weak pull-up inside and must stay high while the
#          supply comes up (UG987 figure 3-1 note); Sipeed's base board leaves it open too. A push button to ground
#          would make the FPGA load again: not drawn, nobody asked for one.
#        MODE pins: tied inside the package for loading from the module's own flash (UG985 MG121N list: MODE1
#          to ground, MODE0 to the bank supply). Nothing to draw.
#      The programming header's reference pin is MOD_3V3 too (it was +3V3), since that is the programming pins' supply.
#      MOD_3V3 carries 2 mA at most here. NOTHING ELSE MAY BE HUNG ON IT, and it is never joined to +3V3.
#   The module's 1.8 V and 2.5 V outputs (J2 38 to 44, even) and the camera-link pins (MIPI, J2) are left open.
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
# SECOND JOBS, READ FROM GOWIN'S OWN PIN LIST on 2026-12-10 (UG985-1.9.5E, "Pin List MG121N"), for every ball used:
#   - TWO SIGNALS WERE MOVED. J2 3 (ball B2) and J2 5 (ball C2) are also D08 and D09, data pins of the parallel
#     loading modes; the specification's table does not say so. This module loads from its own flash, where they are
#     not used, but the rule above is "no pin with a loading job". M1_ENC_Z went from J2 3 to J2 9 (ball F1) and
#     M1_ENC_A from J2 5 to J2 7 (ball F2). F1 and F2 can take a clock in, which an encoder input does not mind.
#     J2 3 and J2 5 are now free. THE CONSTRAINT TABLE BELOW CHANGED IN THOSE TWO ROWS.
#   - J2 15 (E1) is also RDWR_B and J2 17 (D1) CLKHOLD_N / SSI3: both stay unused.
#   - the four programming balls are also the SSPI pins (B1 chip select, C1 clock, A3 and A2 data): used for nothing else.
#   - every other ball used has only clock-input, PLL-input or memory-strobe (DQ) roles, which restrict nothing when
#     the pin is used as a plain input or output. The job names in MODULE_IO are the specification's; UG985-1.9.5E
#     numbers some clock inputs differently (F2 is GCLKT_9B there, GCLKT_12 in the specification). Not followed up.
#   NOT VERIFIED: whether the open-source tools accept these balls: nothing has been built for this FPGA yet.
# THE FPGA'S CLOCK IS ON THE MODULE, NOT ON THIS BOARD: a 50 MHz oscillator, Y1100, whose output goes through 10 nF
# (C1101) to the net CLK on ball E2 (SOM p3; E2 is IOB12A, a clock input of bank 5: UG985). It does not come to the
# connectors and needs nothing here. fpga/dual/rtl/dual_top.v takes "clk" as 36 MHz: THE DESIGN NEEDS A PLL (the
# FPGA's own clock multiplier) from 50 MHz, or a change of its numbers. That is the FPGA side's work, not done here.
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
#   enc_a[0]       M1_ENC_A        J2 pin 7   ball F2   bank 5
#   enc_b[0]       M1_ENC_B        J2 pin 11  ball A1   bank 5
#   enc_z[0]       M1_ENC_Z        J2 pin 9   ball F1   bank 5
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
#   sys_ok         SYS_OK_R        J1 pin 18  ball G8   bank 1
# TABLE-END
MODULE_IO = {       # (connector, pin): (FPGA ball, bank, second job). Specification v1.0, section 3; ball and bank agree with Sipeed's
    # schematic. Five second jobs the specification leaves out were added from Gowin UG985-1.9.5E on 2026-12-10: D08, D09, RDWR_B, SSI3
    # and the SSPI names on the four programming pins.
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
    ("J2", 3): ("B2", 5, "D08/LPLL1_T_FB0"), ("J2", 5): ("C2", 5, "D09/LPLL1_C_FB0"), ("J2", 6): ("L2", 2, ""), ("J2", 7): ("F2", 5, "GCLKT_12"), ("J2", 8): ("L1", 2, ""),
    ("J2", 9): ("F1", 5, "GCLKC_12"), ("J2", 10): ("K1", 2, ""), ("J2", 11): ("A1", 5, ""), ("J2", 12): ("K2", 2, ""), ("J2", 13): ("D8", 5, "RECONFIG"),
    ("J2", 14): ("J4", 2, ""), ("J2", 15): ("E1", 5, "GCLKC_10B/RDWR_B/LPLL1_C_IN1"), ("J2", 16): ("K4", 2, ""), ("J2", 17): ("D1", 5, "CLKHOLD_N/SSI3"), ("J2", 18): ("G2", 2, "RPLL1B_T_IN0"),
    ("J2", 20): ("G1", 2, ""), ("J2", 21): ("C1", 10, "JTAG_TCK/SSPI_CLK"), ("J2", 22): ("L4", 2, "GCLKT_4/RPLL1A_T_IN0"), ("J2", 23): ("B1", 10, "JTAG_TMS/SSPI_CS_N"), ("J2", 24): ("L3", 2, "GCLKC_4/RPLL1_C_FB1"),
    ("J2", 25): ("A2", 10, "JTAG_TDO/D05/SO/SSI1"), ("J2", 26): ("J1", 2, "GCLKT_5/RPLL1_T_IN1"), ("J2", 27): ("A3", 10, "JTAG_TDI/D04/SI/SSI0"), ("J2", 28): ("J2", 2, "GCLKC_5/RPLL1_C_FB0"), ("J2", 30): ("G4", 3, "GCLKT_7/BPLL_T_IN0"),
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
SECOND_JOBS_KEPT_CLEAR = ("JTAG", "READY", "DONE", "RECONFIG", "CLKHOLD", "D08", "D09", "RDWR", "SSPI", "SSI")
CHANNEL_SIGNALS = ["INH_A", "INL_A", "INH_B", "INL_B", "INH_C", "INL_C", "FPGA_EN", "TRIP", "TRIP_RESET", "nFAULT", "SCLK", "MOSI", "MISO", "MISO2", "CS_ADC", "CS_DRV", "ENC_A", "ENC_B", "ENC_Z"]
CHANNEL_PINS = {1: [("J2", p) for p in range(6, 38, 2)] + [("J2", 7), ("J2", 11), ("J2", 9)],
                2: [("J1", p) for p in range(30, 50, 2)] + [("J1", p) for p in range(33, 45, 2)] + [("J1", 47), ("J1", 49), ("J1", 55)]}
# SYS_OK_R (2026-12-10, the audit's findings 0 and 7): the FPGA's INPUT sys_ok, HIGH = "the board lets the bridges run"
# (the watchdog is fed AND the stop line says run AND the 3.3 V rail is good). It is SYS_OK through 1 kohm. J1 18 is
# ball G8, IOT68B, bank 1: its only other role is DQ0, a memory-strobe group (Gowin UG985-1.9.5E, "Pin List MG121N").
BOARD_PINS = {("J1", 12): "CAN_TX", ("J1", 14): "CAN_RX_R", ("J1", 16): "WDT_KICK", ("J1", 18): "SYS_OK_R"}
JTAG_PINS = {("J2", 21): "JTAG_TCK", ("J2", 23): "JTAG_TMS", ("J2", 25): "JTAG_TDO", ("J2", 27): "JTAG_TDI"}
STARTUP_PINS = {("J1", 17): "MOD_READY", ("J1", 25): "MOD_DONE"}      # each with a pull-up to MOD_3V3, the module's own 3.3 V
# dual_top.v's port for each signal: {n} is the channel's bit (0 or 1), {a} {b} {c} the three phases' bits in a six-bit bus.
PORT_OF = {"INH_A": "inh[{a}]", "INH_B": "inh[{b}]", "INH_C": "inh[{c}]", "INL_A": "inl[{a}]", "INL_B": "inl[{b}]", "INL_C": "inl[{c}]", "FPGA_EN": "fpga_en[{n}]",
           "TRIP": "trip[{n}]", "TRIP_RESET": "trip_reset[{n}]", "nFAULT": "nfault[{n}]", "SCLK": "adc_sclk[{n}]", "MOSI": "adc_mosi[{n}]", "MISO": "adc_miso_a[{n}]",
           "MISO2": "adc_miso_b[{n}]", "CS_ADC": "adc_cs_n[{n}]", "CS_DRV": "cs_drv_n[{n}]", "ENC_A": "enc_a[{n}]", "ENC_B": "enc_b[{n}]", "ENC_Z": "enc_z[{n}]",
           "CAN_TX": "can_tx", "CAN_RX_R": "can_rx", "WDT_KICK": "wdt_kick", "SYS_OK_R": "sys_ok"}


def socket_nets():
    """(connector, pin) -> net, for all 120 pins; None is a pin left open."""
    nets = {(c, p): None for c in ("J1", "J2") for p in range(1, 61)}
    for (c, what), pins in MODULE_OTHER.items():
        net = "GND" if what == "GND" else "+5V" if what == "VDD_5V0 Input" else "+3V3" if what.startswith("VCCIO") else "MOD_3V3" if what == "VDD_3V3 Output" else None
        for p in pins:
            nets[(c, p)] = net
    for n in CHANNELS:
        for at, sig in zip(CHANNEL_PINS[n], CHANNEL_SIGNALS):
            nets[at] = f"M{n}_{sig}"
    nets.update(BOARD_PINS)
    nets.update(JTAG_PINS)
    nets.update(STARTUP_PINS)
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
    C("socket", "100n 50V X7R", "+3V3", "GND", note=f"module bank supply {_what}")
C("socket", "10u 10V X7R", "+5V", "GND", FP["C0805"], note="module 5 V supply, 10u")
C("socket", "100n 50V X7R", "+5V", "GND", note="module 5 V supply, 100n")
# THE PROGRAMMING HEADER: the module has no USB of its own (that is on Sipeed's separate base board), so its four
# programming pins (JTAG: J2 21 to 27, odd) come out on a six-pin header with the module's 3.3 V and ground for the
# programmer to sense. The order of the header's pins is ours: no reference, design decision.
# ITS GROUND IS GND, THE BATTERY'S NEGATIVE (the footprint review of 2026-12-10; ../decisions.md, 42 j): the module is
# on the battery side and only CAN is isolated. A programmer on a computer's USB joins the computer's ground to the
# battery's. OPEN for the owner (OPEN, below): no change drawn.
part("socket", "J", "Connector_Generic:Conn_01x06", "JTAG", FP["hdr6"], note="programming header",
     by_number={"1": "MOD_3V3", "2": "GND", "3": "JTAG_TCK", "4": "JTAG_TDO", "5": "JTAG_TDI", "6": "JTAG_TMS"})
# The start-up resistors ("THE MODULE'S SUPPLIES", 3, above).
R("socket", "4.7k", "MOD_3V3", "MOD_READY", note="pull-up: READY, open-drain (Gowin UG987 fig. 3-1)")
R("socket", "4.7k", "MOD_3V3", "MOD_DONE", note="pull-up: DONE, open-drain (Gowin UG987 fig. 3-1)")
R("socket", "4.7k", "JTAG_TCK", "GND", note="pull-down: TCK (Gowin UG987 fig. 4-1)")
R("socket", "4.7k", "MOD_3V3", "JTAG_TMS", note="pull-up: TMS, which is SSPI_CSN after loading (Gowin UG987 4.1.1)")

# ---------------------------------------------------------------- the stop line's two gates (2026-12-09, changed 2026-12-10; see block 7)
# RUN = NOR(STOP_ISO, FAR_LOST), and on the far side STOP_F = NOT RUN_F. The two parts keep the references of the two
# they replace (the battery-side inverter and the AND gate of 2026-12-09), and so do their capacitors.
#   SN74LVC1G14DBVR (G14 = SCES218AA p4): 1 N.C., 2 A, 3 GND, 4 Y, 5 VCC. NOW ON THE FAR SIDE, on the cable's 5 V:
#     supply 1.65 to 5.5 V (p6). A Schmitt input: it switches high between 2.16 and 2.74 V on 4.5 V and between 2.61
#     and 3.33 V on 5.5 V, low between 1.41 and 1.79 V on 4.5 V and between 1.87 and 2.29 V on 5.5 V; the input
#     draws 5 uA at most (p7); it may be at up to 5.5 V in use and 6.5 V at the very most, whatever the supply (p5,
#     p6). Its output is VCC - 0.1 V at 100 uA (p7); the isolator's input reads high from 0.7 x its supply and draws
#     10 uA (ISO p13). 4.4 ns at most at 5 V (p8).
#   SN74LVC1G02DBVR (NOR = TI SCES213Y p3): 1 A, 2 B, 3 GND, 4 Y, 5 VCC. Y is high only when A and B are both low
#     (p1). High from 2 V, low to 0.8 V, at 3 to 3.6 V (p4); the isolator's outputs are 3.0 V or more high and 0.3 V
#     or less low at 2 mA, on 3.3 V (ISO p15). 3.6 ns at most at 3.3 V (p6). 10 uA of supply current at most (p1).
# 100 nF at each: as every other gate here. The NOR gate's 10 uA is within the rounding of the 3.3 V sum and is not
# added to it, as the two gates before it were not; the inverter's is the cable's.
part("can", "U", "channel:SN74LVC1G14", "SN74LVC1G14DBVR", FP["sot5"], datasheet=DS["SN74LVC1G14"], note="stop line, far-side Schmitt inverter",
     by_name={"A": "RUN_F", "Y": "STOP_F", "VCC": "+5V_F", "GND": "GND_F", "N.C.": None})
C("can", "100n 50V X7R", "+5V_F", "GND_F", note="far-side inverter decoupling")
part("can", "U", "channel:SN74LVC1G02", "SN74LVC1G02DBVR", FP["sot5"], datasheet=DS["SN74LVC1G02"], note="run only if the stop line and the far side both say so (NOR)",
     by_name={"A": "STOP_ISO", "B": "FAR_LOST", "Y": "RUN_NOR", "VCC": "+3V3", "GND": "GND"})        # RUN_NOR -- 100 ohm -- RUN. Independent rail supervision follows.
C("can", "100n 50V X7R", "+3V3", "GND", note="stop line NOR gate decoupling")

# ---------------------------------------------------------------- CAN's two diodes against a wrong plug (2026-12-10; see block 7)
# The first was a 5.1 V Zener from RUN_F to GND_F until the fix after ../../sim/18_can; the diode has its reference.
part("can", "D", "channel:BAS16", "BAS16LT1G", FP["dbz"], datasheet=DS["BAS16L"], note="stop line clamp to the far side's 5 V",
     by_name={"A": "RUN_F", "K": "+5V_F", "NC": None})
# ONE-DIRECTIONAL SYMBOL since 2026-12-10 (../decisions.md, 42 i): SMBJ5.0A and SMBJ58A are one-directional (Vishay
# 88392 p1: "For bidirectional devices use CA suffix"). Device:D_Zener has pins K (1) and A (2), so the drawing shows
# which end is the cathode; KiCad has no one-directional TVS symbol with K and A. Pad 1 of D_SMB is the cathode (its
# F.Fab diode points to pad 1); the nets are unchanged.
part("can", "D", "Device:D_Zener", "SMBJ5.0A", FP["smb"], by_number={"1": "+5V_F", "2": "GND_F"}, datasheet=DS["SMBJ"], note="far side 5 V surge diode")

# ---------------------------------------------------------------- block 4: the battery entry
# Rev A, 2026-12-11. System BOM and evidence in BATTERY.md, sim/24_battery_path
# and ../datasheet-log.md. External pack fuse comes first, then monitored
# precharge/main disconnect, then these terminals. No parallel unfused path.
# Remove the old 0ACH. It could not interrupt even a 50.4 V / 0.05 ohm
# short, and the first board had only 24% of the copper the maker required.
# A series fuse alone would not establish safe coordination. The board
# MUST NEVER be connected without the external system.
# 1. External direct-mount Mersen 10NH1GBAT80B (DS-NHGBATF-15-1026_EN pp1-2).
#    Cold and hot clearing at our actual voltage are open. Referenced integrals
#    are screening inputs only, measured total at 1000 V and L/R = 2 ms.
# 2. Two M5 REDCUBE 74650195 (Würth p1). Current and duration require tests.
#    Shared 40 A sustained and 70 A transient input budgets are design targets.
#    The original 95 A corner is a stress case outside this envelope.
# TVS = Vishay SMBJ5.0A thru SMBJ188A, doc. 88392.
#   3. A SURGE DIODE across the bus after the fuse: Vishay SMBJ58A, as the old board's. It stands off 58 V, breaks
#      down between 64.4 and 71.2 V at 1 mA and holds 93.6 V at 6.4 A for a 1 ms surge (TVS p2, the row SMBJ58A).
#      NOT COVERED: 93.6 V is over the bulk capacitors' 80 V; against the 1.2 mF beside it, it can only take the
#      sharp edge off a spike. It is no over-voltage protection.
#   NOTHING ON THIS BOARD LIMITS THE BUS ONCE THE BRIDGE IS OFF (corrected after the audit of 2026-12-10, findings 12
#   and 20; this said "that is the trip at 60.3 V and the braking limits", and both only work into a battery that
#   takes the current). The trip switches the bridge off; it does not hold the bus. With the battery's path open (its
#   own protection, this fuse, the plug) and the bridge off, the MOSFETs' diodes charge the bus to the motor's own
#   voltage: sqrt(3) x flux x electrical speed, line to line, at the peak. Lesson 15's motor gives 58 V at 15,660 rpm,
#   64.4 V (the diode may conduct steadily: it is NOT a 5 W part on this board, as this said until 2026-12-10: Vishay gives 5 W only on an infinite heatsink (TVS p1) and 100 C/W from junction to air on the smallest pads (p3); 600 W for 1 ms only, p1) at 17,390 rpm and the
#   80 V of the capacitors and gate drivers at 21,600 rpm. Decision 43 adds two brake branches.
#   Loss of the 12 V supply or both resistors still exposes this case. See BRAKING.md.
# NOT ON THE BOARD, and the owner should know each:
#   - THE SWITCH. No switch that can be soldered to a board breaks 100 A at 50 V DC. "On the battery lead" is taken
#     as: a battery isolator on the lead, off the board, the builder's part. None is chosen or checked here.
#   - THE PLUG, on the lead, as the everyday disconnect: of the XT90 kind or larger, chosen for the current. Amass
#     forbids pulling or pushing theirs with current flowing, and the charging spark above wears any plug: an
#     "anti-spark" plug (one with a resistor contact that touches first) or a pre-charge resistor answers that. Not
#     chosen: an owner's decision.
#   - A BATTERY THE WRONG WAY ROUND DESTROYS THE BOARD. Nothing here stops it (36 g said so; still true). The current
#     runs backwards through the twelve MOSFETs' own diodes and the surge diode until the fuse opens, and the bulk
#     capacitors see reverse voltage meanwhile. A keyed plug on the lead is the only protection.
#   - the board cannot switch itself off, and draws its supplies' current whenever the battery is joined.
for polarity, net in (("+", "VBUS"), ("-", "GND")):
    part("supply", "J", "Connector_Generic:Conn_01x01", f"BATTERY {polarity}", FP["battery"],
         by_number={"1": net}, datasheet="https://www.we-online.com/components/products/datasheet/74650195.pdf",
         note=f"battery lead, {polarity}")
part("supply", "D", "Device:D_Zener", "SMBJ58A", FP["smb"], by_number={"1": "VBUS", "2": "GND"}, datasheet=DS["SMBJ"], note="bus surge diode")
ENTRY = {       # the figures check.py, part 9, works with; each is in the comment above with its page
    "fuse_part": "10NH1GBAT80B", "fuse_A": 80.0, "fuse_V": 1000.0, "fuse_breaks_A": 100000.0,
    "fuse_melt_A2s": 2600.0, "fuse_clear_ref_A2s": 9500.0, "fuse_model_ohm": 15/80**2,
    "terminal_20C_A": 85.0, "lead_mm2": 16.0, "lead_A": 100.0,
    "battery_min_ohm": .005, "battery_min_V": 36.0, "precharge_ohm": 4.7,
    "bus_peak_A": 70.0, "bus_cont_A": 40.0,
    "bus_trip_V": None, "battery_V": 50.4,      # the trip level is worked out from the parts at the end of this file (trip_level), no longer typed
    "battery_ohm": 0.05, "bus_F": 14 * 100e-6,                                # 12 in rows plus two local bulk capacitors of 100 uF
    "corner_both_A": 95.0, "corner_30_60_A": 61.7, "corner_one_A": 47.0,                                             # LIM
    "tvs_standoff_V": 58.0, "tvs_breakdown_V": 64.4,                                                                 # TVS p2
}

# ---------------------------------------------------------------- the fixes after lessons 17 to 20 (2026-12-10): parts added
# Added after everything else, so that every part drawn before keeps its reference. What each is for, the sums and
# the pages are in the block it belongs to: block 8 for the encoder ports' parts, block 7 for the bleed resistor.
def encoder_port_fixes(n):
    def m(net):
        return f"M{n}_{net}"
    enc = f"encoder{n}"
    for sig in "ABZ":
        C(enc, "10n 50V X7R", m(f"ENC_{sig}C"), m(f"ENC_{sig}N"), note=f"encoder {sig} termination capacitor")
    R(enc, "0.27 1% CRL1206-FW-R270ELF", m("ENC_SW"), m("+5V_ENC"), FP["R1206"], note="encoder supply series resistor")
    part(enc, "U", "channel:TPD4E1U06", "TPD4E1U06DBVR", FP["sot6"], datasheet=DS["TPD4E1U06"], note=f"encoder connector protection diodes, motor {n}",
         by_name={"D1+": m("+5V_ENC"), "D1-": m("TEMP_MOTOR_IN"), "D2+": "GND", "D2-": "GND", "GND": "GND", "NC": None})


for _n in CHANNELS:
    encoder_port_fixes(_n)
R("can", "2.7k", "+5V_F", "GND_F", note="far side bleed resistor")

# ---------------------------------------------------------------- the fixes after the audit of 2026-12-10: parts added
# ../reviews/audit-2026-12-10.md; ../decisions.md, 41. Added after everything else, so every part before keeps its reference.
def audit_fixes(n):
    def m(net):
        return f"M{n}_{net}"
    trip = f"trip{n}"
    # [16] the current comparators' own fixed filter, from each amplifier's output: 1 kohm and 1 nF, the fast setting's values.
    for p in PHASES:
        R(trip, "1k", m(f"SO_{p}"), m(f"TRIP_{p}"), note=f"trip filter {p}, fixed")
        C(trip, "1n 50V C0G", m(f"TRIP_{p}"), "GND", note=f"trip filter {p}, fixed")
    # [31], [28] the over-voltage comparator's own divider: the converter's ratio (41.2k + 41.2k over 3.3k), 0.1 %, with
    # 1 nF: (82.4k and 3.3k in parallel) x 1 nF = 3.2 us. H15 uses three upper and four lower parts. It draws
    # 0.7 mA from the bus. The comparator's input range reaches both rails (LM339LV SNOSDA4D p8).
    R(trip, "24.3k 0.1%", "VBUS", m("OV_SENSE_MID"), note="over-voltage divider, upper 1")
    R(trip, "28.7k 0.1%", m("OV_SENSE_MID"), m("OV_SENSE_TAP"), note="over-voltage divider, upper 2")
    R(trip, "11k 0.1%", m("OV_SENSE"), "GND", note="over-voltage divider, lower 1")
    C(trip, "1n 50V C0G", m("OV_SENSE"), "GND", note="over-voltage divider filter")


for _n in CHANNELS:
    audit_fixes(_n)
# [0], [7] SYS_OK to the FPGA (BOARD_PINS, above). 1 kohm: no reference, design decision, as CAN_RX's.
R("system", "1k", "SYS_OK", "SYS_OK_R", note="into the module: SYS_OK")
# RUN and supply supervision are independent inputs. A solder bridge
# from PG to +5V no longer drives RUN high. The 100 ohm resistor damps
# the edge at the NOR. Its maximum acceptable loading is in RAILS.md.
R("can", "100", "RUN_NOR", "RUN", note="NOR gate to RUN: damping")


# Shared DC-link protection, independent of FPGA and motor drivers. See BRAKING.md.
# Two separate switched resistors. The reference, comparator package, driver package
# and supply are common dependencies. Failure of either rail or reference is hazardous.
BRAKE = dict(external_ohm=.9, tolerance=.05, lead_H=1.e-6, delay_s=3.e-6)
part("brake","U","channel:LM4040C25Q","LM4040C25QDBZR",FP["dbz"],datasheet=DS["LM4040"],
     by_name={"CATHODE":"DUMP_REF","ANODE":"GND","STAR":"GND"}, note="brake 2.5 V reference")
R("brake","12k","+12V","DUMP_REF",note="brake reference bias")
part("brake","U","channel:LM2903B","LM2903BIDR",FP["soic8"],datasheet=DS["LM2903B"],
     by_name={"VCC":"+12V","GND":"GND","IN1+":"DUMP_IN_A","IN2+":"DUMP_IN_B","IN1-":"DUMP_REF",
              "IN2-":"DUMP_REF","OUT1":"DUMP_A","OUT2":"DUMP_B"},note="brake comparators")
C("brake","100n 25V X7R","+12V","GND",note="brake comparator bypass")
part("brake","U","channel:UCC27524","UCC27524DR",FP["soic8"],datasheet=DS["UCC27524"],
     by_name={"VDD":"+12V","GND":"GND","INA":"DUMP_A","INB":"DUMP_B","ENA":"DUMP_EN","ENB":"DUMP_EN",
              "OUTA":"DUMP_DRV_A","OUTB":"DUMP_DRV_B"},note="brake gate driver")
C("brake","100n 25V X7R","+12V","GND",note="brake gate driver bypass")
C("brake","1u 25V X7R","+12V","GND",FP["C0805"],note="brake driver reservoir")
R("brake","10k","+12V","DUMP_EN",note="brake enable upper")
R("brake","3.3k","DUMP_EN","GND",note="brake enable lower")
for _b in "AB":
    _sw, _gate, _out, _sense, _mid, _drv = ["DUMP_"+s+_b for s in ("SW_","G_","","IN_","MID_","DRV_")]
    for _p, _net in [("+","VBUS"),("-",_sw)]:
        part("brake","J","Connector_Generic:Conn_01x01",f"BRAKE {_b} {_p}",FP["battery"],by_number={"1":_net},
             datasheet="https://www.we-online.com/components/products/datasheet/74650195.pdf",note=f"brake resistor {_b} {_p}")
    for _d,_g,_s,_name in [(_sw,_gate,"GND","switch"),("VBUS",_sw,_sw,"recirculation diode")]:
        part("brake","Q","Transistor_FET:Q_NMOS_GDS","IPB027N10N5",FP["fet"],datasheet=DS["IPB027N10N5"],
             by_name={"D":_d,"G":_g,"S":_s},note=f"brake {_b} {_name}")
    C("brake","1.5u 100V X7R C1210J155K1RACAUTO","VBUS","GND",FP["C1210"],note=f"brake {_b} local bypass")
    R("brake","105k 0.1%","VBUS",_mid,note=f"brake {_b} divider 1")
    R("brake","105k 0.1%",_mid,_sense,note=f"brake {_b} divider 2")
    R("brake","10k 0.1%",_sense,"GND",note=f"brake {_b} divider 3")
    C("brake","100p 50V C0G",_sense,"GND",note=f"brake {_b} filter")
    R("brake","1.21M",_out,_sense,note=f"brake {_b} hysteresis")
    R("brake","4.7k","+12V",_out,note=f"brake {_b} pull up")
    R("brake","4.7",_drv,_gate,FP["R1206"],note=f"brake {_b} gate series")
    R("brake","10k",_gate,"GND",note=f"brake {_b} gate pull down")

# H2. A broken trace to the driver must still leave each gate with
# a discharge path on the switch side. Keep the original reference numbers.
for _n in CHANNELS:
    for _phase in PHASES:
        for _kind,_wire,_return in (("high","GH",f"M{_n}_PH_{_phase}"), ("low","GL","GND")):
            R(f"power{_n}","100k",f"M{_n}_{_wire}_{_phase}",_return,
              note=f"gate discharge {_kind} {_phase}, motor {_n}")


# H16-H19, H22. Three independent dividers, common shutdown.
# See RAILS.md. Keep U1.. and the earlier resistors stable for routing.
WINDOWS = {
    "33": ("+3V3", "19.1k", "19.6k", "1.54k"),
    "5":  ("+5V", "30.1k", "30.9k", "1.5k"),
    "12": ("+12V", "80.6k", "80.6k", "2.10k"),
}
for _id, (_rail, _upper1, _upper2, _midval) in WINDOWS.items():
    _node, _uv, _ov = (f"MON{_id}_{s}" for s in ("MID","UV","OV"))
    part("monitor","U","channel:TPS3700","TPS3700DDCR",FP["ddc"],datasheet=DS["TPS3700"],
         by_name={"VDD":"+5V","GND":"GND","INA+":_uv,"INB-":_ov,"OUTA":"RAIL_RAW","OUTB":"RAIL_RAW"},
         note=f"supervisor {_id}")
    C("monitor","100n 50V X7R","+5V","GND",note=f"supervisor {_id} bypass")
    # Pair top in series and both lower sections in parallel to avoid full input
    # voltage on either sense input after one open or short at the ends.
    for _i,(_a,_b,_v) in enumerate([(_rail,_node,_upper1),(_node,_uv,_upper2),
                                   (_uv,_ov,_midval),(_uv,_ov,_midval),(_ov,"GND","10k"),(_ov,"GND","10k")]):
        R("monitor",_v+" 0.1%",_a,_b,note=f"supervisor {_id} divider {_i+1}")
R("monitor","2.2k","PG33","RAIL_RAW",note="PG isolation")
R("monitor","33k","+3V3","RAIL_RAW",note="rail good pull-up")
part("monitor","U","channel:SN74LVC1G17","SN74LVC1G17DBVR",FP["sot5"],datasheet=DS["SN74LVC1G17"],
     by_name={"A":"RAIL_RAW","Y":"RAIL_OK","VCC":"+3V3","GND":"GND","N.C.":None},
     note="rail Schmitt buffer")
C("monitor","100n 50V X7R","+3V3","GND",note="rail Schmitt bypass")
part("monitor","U","channel:SN74LVC1G08","SN74LVC1G08DBVR",FP["sot5"],datasheet=DS["SN74LVC1G08"],
     by_name={"A":"STOP_OK","B":"RAIL_OK","Y":"SYS_OK","VCC":"+3V3","GND":"GND"},
     note="independent rail gate")
C("monitor","100n 50V X7R","+3V3","GND",note="rail gate bypass")
for _net in ("RUN","WDT_OK","STOP_OK","RAIL_OK","SYS_OK"):
    R("monitor", "1.5k" if _net=="SYS_OK" else "10k", _net,"GND",note="open wire hold-off "+_net)
for _net in ("STOP_ISO","FAR_LOST"):
    R("monitor","47k",_net,"+3V3",note="open isolator hold-off "+_net)
for _n in CHANNELS:
    part(f"trip{_n}","U","channel:SN74LVC1G08","SN74LVC1G08DBVR",FP["sot5"],datasheet=DS["SN74LVC1G08"],
         by_name={"A":f"M{_n}_TRIP_OK","B":"SYS_OK","Y":f"M{_n}_PWM_OK","VCC":"+3V3","GND":"GND"},
         note=f"PWM permission, motor {_n}")
    C(f"trip{_n}","100n 50V X7R","+3V3","GND",note=f"PWM permission bypass {_n}")
    R(f"trip{_n}","10k",f"M{_n}_PWM_OK","GND",note=f"PWM mask pull-down {_n}")


# H20/27. Return at the inverter pad even with the series resistor missing.
R("can","24k","RUN_F","GND_F",note="stop inverter local bias")


# H9, H10, H12, H13 and H14. Appended to preserve assembly references.
# Only sink the paired test pins during a disarmed self-test. Both are
# analog inputs at reset and throughout operation. See TRIP.md.
for _n in CHANNELS:
    _g, _m = f"trip{_n}", f"M{_n}_"
    R(_g, "2.2k", _m+"HI_TEST", _m+"OC_HI_REF", note="current reference test")
    R(_g, "2.2k", _m+"OV_TEST", _m+"OV_TRIP_REF", note="voltage reference test")
    R(_g, "47k", _m+"OC", "+3V3", note="bias first inverter output")
    R(_g, "47k", _m+"OC_N_CLEAN", "GND", note="bias latch preset")
    R(_g, "680", _m+"TRIP_OK", _m+"TRIP_OK_G", note="isolate enable input")
    R(_g, "22k", _m+"TRIP_OK_G", "GND", note="default enable veto")
    R(_g, "10k", _m+"TRIP_OK_G", _m+"TRIP_MON", note="enable readback")
    C(_g, "10n 50V X7R", _m+"TRIP_MON", "GND", note="enable readback reservoir")


    # H15. Same 82.4k over 3.3k transfer, including filter pole.
    R(_g, "29.4k 0.1%", _m+"OV_SENSE_TAP", _m+"OV_SENSE", note="over-voltage divider, upper 3")
    for _j,_v in enumerate(("11k", "16.5k", "16.5k"), 2):
        R(_g, _v+" 0.1%", _m+"OV_SENSE", "GND", note=f"over-voltage divider, lower {_j}")


# Flexible open-mode bypasses. Extra parts appended to preserve references.
for _n in CHANNELS:
    for _p in PHASES:
        C(f"power{_n}", "1.5u 100V X7R C1210J155K1RACAUTO", "VBUS", "GND", FP["C1210"], note=f"close to half-bridge {_p}, motor {_n}")
for _i in (3,4):
    C("supply", "1.5u 100V X7R C1210J155K1RACAUTO", "VBUS", "GND", FP["C1210"], note=f"12 V regulator input, {_i} of 4")


# With the bridge disabled a connected, stationary winding carries
# this small bias to B and C. Test all three readings before enabling.
for _n in CHANNELS:
    _g,_m=f"power{_n}", f"M{_n}_"
    R(_g,"47k","VBUS",_m+"BIAS_MID",note="rest bias, upper")
    R(_g,"47k",_m+"BIAS_MID",_m+"PH_A",note="rest bias, lower")


# Low-voltage fixture contacts on the non-isolated side. No paste.
PROBES = {
    "supply": ["GND","+12V","+5V","+3V3","RAIL_OK","RUN","WDT_OK","SYS_OK"],
    "sense": ["GND","CURR_A","CURR_B","CURR_C","VBUS_SENSE","TEMP_FET","TEMP_MOTOR"],
    "trip": ["GND","OV_TEST","HI_TEST","TRIP_MON","TRIP","nFAULT","EN","PWM_OK"],
}
for _row,_nets in PROBES.items():
    for _n in ([0] if _row=="supply" else CHANNELS):
        for _net in _nets:
            _full=_net if not _n or _net=="GND" else f"M{_n}_{_net}"
            part(f"test{_n}","TP","Connector:TestPoint","Probe","TestPoint:TestPoint_Pad_D1.0mm",
                 by_number={"1":_full},note=f"probe {_row}{_n} {_net}")


def ov_arms(net, rows=None):
    """Reduce actual resistor edges to first upper, remaining upper and parallel lower.
    Only valid with a common tolerance (monotonic corners) and unloaded taps.
    Rows are (value string, pair of nets). Check the independent solver in bringup_check.
    """
    if rows is None:
        rows = [(v,set(pins.values())) for _,_,lib,v,_,pins,_,_ in PARTS if lib=="Device:R"]
    taps = ["VBUS", net+"_MID", net+"_TAP", net]
    edges = [set(pair) for pair in zip(taps,taps[1:])] + [{net,"GND"}]
    groups = [[v for v,pair in rows if pair==edge] for edge in edges]
    assert list(map(len,groups))==[1,1,1,4], (net, groups)
    assert all(v.endswith("k 0.1%") for group in groups for v in group), groups
    assert sum(bool(set(pair)&set(taps[1:])) for _,pair in rows)==7, net
    a,b,c,d = [[float(v.split("k")[0])*1000 for v in group] for group in groups]
    return a[0], b[0]+c[0], 1/sum(1/x for x in d)


def trip_level(channel_=1, rail=3.3):
    """The bus voltage at which channel_'s over-voltage comparator switches, from the resistors drawn, at a given rail."""
    def ohms(a, b):
        return next(float(v.split()[0].rstrip("k")) * 1e3 for _, _, lib, v, _, nets, _, _ in PARTS if lib == "Device:R" and set(nets.values()) == {a, b})
    m = f"M{channel_}_"
    first, rest, lower = ov_arms(m+"OV_SENSE")
    upper = first + rest
    ref_up, ref_low = ohms("+3V3", m + "OV_TRIP_REF"), ohms(m + "OV_TRIP_REF", "GND")
    return rail * ref_low / (ref_up + ref_low) * (upper + lower) / lower


ENTRY["bus_trip_V"] = round(trip_level(), 1)       # 60.3 V: at rest, at a rail of exactly 3.3 V. The corners are check.py's, part 13

# WHAT THE BUILDER MUST ADD OFF THE BOARD, and WHAT THE FPGA MUST KEEP, because no part on the board does.
# {key: (figure, sentence)}. check.py part 13 fails if one is missing and prints each as OPEN: none is checked by anything.
REQUIRED_OFF_BOARD = {
    "CAN harness": (.98, "Rev A pin 1 stop, pin 5 isolated 5 V. Current limit each cable branch and check end-to-end before power. Drive pin 1 to 98% of local cable supply or higher for run. See HARNESS.md."),
    "battery fuse": (10080.0, "fuse at the battery, Mersen 10NH1GBAT80B. Require a qualified harness and BMS. Verify measured prospective fault current, time constant and clearing."),
    "pre-charge": (4.7*.95, "monitored pre-charge through 4.7 ohm ±5% before main closure. Require a measured difference of at most 0.5 V and a 100 ms independent timeout."),
}
FPGA_MUST = {
    "back_emf_line_peak_V": (58.0, "keep each motor's back-EMF under 58 V line to line at the peak (sqrt(3) x flux x electrical speed; 15,660 rpm for lesson 15's motor), whatever "
                                   "the bus reads and however much field weakening is asked: above it a bridge cut with the battery's path open charges the bus past the surge diode"),
    "held_current_bulk_caps_A": (30.0, "fold the current held in both motors back to 30 A (or limit how long more may last): the bulk capacitors' ripple rating allows no more "
                                       "(sim/09_bus_capacitors/DUAL.md); or the owner fits more capacitors or shifts one channel's PWM by a quarter period"),
    "sys_ok": (None, "treat sys_ok low (J1 18) as a stop, and ask for a new run command after it returns"),
    "temperature": (None, "read and act on the thermistors: converter 2 channel 3 is the motor's (full scale = cable out), converter 1 channel 4 the MOSFETs'. Nothing does yet"),
}
# PARTS BOUGHT BUT NOT DRAWN (since 2026-12-10, ../decisions.md, 42 h): bom.py adds a line for each. "fits" is the note
# of the drawn part it goes on.
LOOSE_PARTS = [
    dict(fits="jumper: fit on the last board only", part="SPC02SYAN", maker="Sullins", what="shorting link for 2.54 mm pins, 1 position, closed top",
         source="Sullins 2019 catalogue (sullins_2019_catalog.pdf), printed p129 (PDF p131), '.100\" [2.54 mm] Contact Centers, Jumpers': "
                "SPC02SYAN drawn as the closed-top single circuit; its code read with the page's key: S PBT/phosphor bronze, P gold flash, C 2.54 mm, "
                "02 positions, S 1 circuit, YA profile, N no mounting", n=1),
]
KIND_NOT_SETTLED = {}

# Nets ERC cannot see a driver for. VBUS comes from the externally fused lead and GND from a terminal, neither of which ERC takes
# for a source. The far side's 5 V and ground come in
# on the CAN cable. +12V, +5V and +3V3 each leave their regulator through a coil, which ERC does not see through.
POWER_FLAGS = ["VBUS", "GND", "+3V3", "+5V", "+12V", "+5V_F", "GND_F"] + [f"M{n}_+3V3_ADC" for n in CHANNELS]

# NO NET WAITS FOR A BLOCK ANY MORE (41 did, until the module's socket was drawn on 2026-12-09): schematic.py allows no
# "input not driven" error now. The two names are kept, empty, because schematic.py reads them.
WAITING = {}
WAITING_BOARD = {}
# NOTHING IS LEFT UNDRAWN (2026-12-10). The name is kept, empty, because schematic.py reads it.
NOT_DRAWN = []
# DRAWN IS NOT FINISHED. What is open, for the owner or for a measurement. schematic.py prints this list.
OPEN = ["the module's current is an allowance, not a sourced worst case: to be measured",
        "the shunts at 76 A held: 2.888 W; the rating falls from 6 W at a 70 C terminal to 0 at 170 C (CSS2H p3), so the half rule holds only up to a 73.7 C terminal and the "
        "rating itself up to 121.9 C. The terminal's temperature is not worked out: assumed 82 C (50 C frame + 32 C of phase B's copper, LAYOUT.md), the drain tab's heat not counted. "
        "At 70 A (the FPGA's limit after reset) the half rule holds to 88.3 C. Options: widen phase B's copper at the shunt; the 10 W CSS4J-4026R-L500F (its own derating to be read); "
        "a lower held current (the wire, 54 A, and the bulk capacitors, provisional 30 A, already limit it)",
        "the converters' inputs while the 3.3 V starts: the bus (and a turning motor's phases) is up first, so each divider holds its converter input one diode above an AVDD near 0 V "
        "for a few ms: about 0.54 mA a pin (2.32 V behind 3.17 kohm, a 0.6 V diode assumed), inside the 10 mA of ADS7038 p4, but OVER its AVDD + 0.3 V rating. Accepted, not "
        "survived by design; a low-leakage Schottky to +3V3_ADC (under 0.3 V at 0.6 mA, from its datasheet) would meet it",
        "the CAN cable's 5 V and ground swapped (a cable made wrong): the far side's rail sits one surge-diode drop below its ground; nothing keeps it above the isolator's "
        "-0.5 V (ISO7763 p6) or the CAN chip's -0.3 V (TCAN1044A p4). Not survived by design; reverse blocking on +5V_F (a series Schottky or a P-MOSFET) would answer it",
        "qualify supply supervision thresholds, stopping times and protection against a short through a regulator. See RAILS.md",
        "the encoder's 5 V at the switch's 610 mA limit is 4.748 V from an exact 5 V over -40 to 125 C (0.27 ohm at its most, the switch's 0.135 ohm hot), against the 4.75 V "
        "asked (an allowance); with the 5 V regulator's own tolerance no series resistor reaches 4.75 V. For the owner: 0.22 ohm and 4.75 V as typical only, a higher 5 V set "
        "point, or a lower encoder current limit",
        "the programming header's ground is GND, the battery's negative: a programmer plugged into a computer joins the computer's ground to the battery's. If the board's "
        "ground is not the computer's (a charger on the pack, the motor's frame earthed elsewhere, a scope), current flows in the USB cable's ground and can damage the "
        "computer, the programmer or the module. Options for the owner: a USB isolator between computer and programmer (off the board, nothing to draw); or Sipeed's own "
        "base board's USB-JTAG, which shares the same ground and so does NOT answer this; or programme only with the battery's charger unplugged and nothing else earthed",
        "the external harness must be qualified with its 80 A pack fuse and battery current limits before a battery test",
        "keep back-EMF under 58 V line to line even with the brake resistors. Validate both branches, the 12 V supply, resistor energy and speed limit before an open-battery test",
        "the bulk capacitors are screened at 30 A held in both motors, not the 60 to 70 A the FPGA can hold",
        "plugging the battery in with no pre-charge can pass the gate drivers' 2 V/us on VDRAIN and ring the bus past 80 V: pre-charge is REQUIRED, off the board, and not chosen",
        "nothing in the FPGA reads the motor's thermistor or the MOSFETs' yet, and a dead encoder is not detected",
        "differential-only encoder. Qualify RM36IC 13B shaft fit and cable, voltage, thermal and phase isolation before loading",
        "no capacitor maker's voltage curve was read; with half its printed capacitance the 5 V rail falls to 3.1 V in an encoder short if the switch takes 5 us, not its typical 2 us (the module wants 3.6 V)",
        "the battery switch and plug are on the lead, off the board, and not chosen; nothing protects against a reversed battery",
        "the module can be plugged in half a turn round: the layout needs a marked outline",
        "the isolator's outputs between 1.7 and 2.25 V of far-side supply are read as 'following or default'; the datasheet says only 'undetermined' (the battery side's own band is covered by the 3.3 V regulator's power-good)",
        "the six encoder wires have no protection diode of ours: the receiver's own rating is relied on (decisions.md, 40 f)",
        "verify PLL lock and timing on the module after programming",
        "check socket fit, assembly and terminal temperatures on hardware"]
