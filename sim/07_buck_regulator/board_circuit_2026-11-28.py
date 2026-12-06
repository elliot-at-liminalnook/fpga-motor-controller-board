"""The prototype channel, as a list of parts and the net on every pin.

One "channel" is everything one motor needs: three half-bridges, a gate
driver, current and voltage sensing, an FPGA that runs them, and an
isolated CAN bus connection.

This file is the single description of the circuit. schematic.py draws it
as a KiCad schematic, and checks that the netlist KiCad exports from that
schematic says the same thing as this file.

Naming: nets on the logic side of the isolation barrier (the CAN bus and
its 5 V) end in _F, a name kept from when the FPGA was on that side.
Everything else, the FPGA included, is on the battery side, whose ground
is GND.

Where each value comes from is in ../datasheet-log.md. Why each part was
chosen, and what else was considered, is in ../decisions.md.
"""
import pathlib

import schlib

HERE = pathlib.Path(__file__).parent
PHASES = "ABC"
DS = {  # datasheets, cited by page in ../datasheet-log.md
    "DRV8353RS": "https://www.ti.com/lit/ds/symlink/drv8353.pdf",
    "CSD19532Q5B": "https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf",
    "CSD19536KTT": "https://www.ti.com/lit/ds/symlink/csd19536ktt.pdf",
    "ADS7038": "https://www.ti.com/lit/ds/symlink/ads7038.pdf",
    "ISO776x": "https://www.ti.com/lit/ds/symlink/iso7760.pdf",
    "SN74LVC1G66": "https://www.ti.com/lit/ds/symlink/sn74lvc1g66.pdf",
    "CSS2H-2512": "https://www.bourns.com/docs/product-datasheets/css2h-2512.pdf",
    "INA240": "https://www.ti.com/lit/ds/symlink/ina240.pdf",
    # added with the FPGA block, 2026-11-28 (../datasheet-log.md, "The FPGA block")
    "ICE40UP5K": "https://www.latticesemi.com/view_document?document_id=51968",
    "SN74LVC1G123": "https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf",
    "SN74LVC2G08": "https://www.ti.com/lit/ds/symlink/sn74lvc2g08.pdf",
    "SN74LVC1G14": "https://www.ti.com/lit/ds/symlink/sn74lvc1g14.pdf",
    "TLV733P": "https://www.ti.com/lit/ds/symlink/tlv733p.pdf",
    "TPS22918": "https://www.ti.com/lit/ds/symlink/tps22918.pdf",
    "TCAN1044A": "https://www.ti.com/lit/ds/symlink/tcan1044a-q1.pdf",
    "W25Q32JV": "https://www.winbond.com/resource-files/W25Q32JV%20RevI%2005042021%20Plus.pdf",
    "ECS-2520MV": "https://ecsxtal.com/store/pdf/ECS-2520MV.pdf",
    # added with the USB block, 2026-11-28 (../datasheet-log.md, "The USB block")
    "FT232H": "https://ftdichip.com/wp-content/uploads/2020/07/DS_FT232H.pdf",   # read from a distributor's copy: FTDI's site refuses scripts
    "TPS2116": "https://www.ti.com/lit/ds/symlink/tps2116.pdf",
    "TPD4E1U06": "https://www.ti.com/lit/ds/symlink/tpd4e1u06.pdf",
    "USB4105": "https://gct.co/files/drawings/usb4105.pdf",
}
FP = {
    "R": "Resistor_SMD:R_0603_1608Metric", "C": "Capacitor_SMD:C_0603_1608Metric", "C0805": "Capacitor_SMD:C_0805_2012Metric",
    "C1210": "Capacitor_SMD:C_1210_3225Metric", "bulk": "channel:Panasonic_G16_CP_Elec_10x16.5", "shunt": "channel:Shunt_Bourns_CSS2H-2512_Kelvin",
    # These two are the project's own, in channel.pretty/, written by footprints.py from TI's land patterns. KiCad's nearest
    # (TDSON-8-1 and QFN-48-1EP_7x7mm_P0.5mm_EP5.15x5.15mm_ThermalVias) were drawn for other makers' packages and did not fit.
    "amp": "channel:TI_PW0008A_TSSOP-8_4.4x3mm_P0.65mm",
    "fet": "channel:TI_KTT0002A_TO-263-2_D2PAK", "drv": "channel:QFN-48-1EP_7x7mm_P0.5mm_EP4.6x4.975mm_TI_RGZ0048L",
    # These three too, since 2026-11-27: KiCad's pads were up to 0.28 mm off TI's drawings (footprints.py says where).
    "adc": "channel:TI_RTE0016C_WQFN-16_3x3mm_P0.5mm_EP1.68mm", "iso": "channel:TI_DW0016B_SOIC-16W_7.5x10.3mm_P1.27mm",
    "sw": "channel:TI_DBV0005A_SOT-23-5", "L": "Inductor_SMD:L_Bourns_SRN8040TA", "D": "channel:onsemi_403D_SMA",
    "ntc": "Resistor_SMD:R_0603_1608Metric", "wire": "Connector_Wire:SolderWire-2.5sqmm_1x01_D2.4mm_OD3.6mm",
    "hdr20": "Connector_PinHeader_2.54mm:PinHeader_2x10_P2.54mm_Vertical", "hdr2": "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    "hdr3": "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
    # The FPGA block (2026-11-28). All the project's own, from the makers' drawings (footprints.py says which page of
    # which document). Two rest on less than a maker's land pattern: Winbond gives only the flash's outline, and Lattice a
    # land pattern for 48-pin QFNs in general. The status lights and headers are generic parts on KiCad's footprints.
    "fpga": "channel:QFN-48-1EP_7x7mm_P0.5mm_EP5.35x5.35mm_Lattice_SG48", "gate8": "channel:TI_DCT0008A_SSOP-8_3x3mm_P0.65mm",
    "sot5": "channel:TI_DBV0005A_SOT-23-5", "sot6": "channel:TI_DBV0006A_SOT-23-6", "soic8": "channel:TI_D0008A_SOIC-8_3.9x4.9mm_P1.27mm",
    "soic8w": "channel:Winbond_SOIC-8_208mil_5.28x5.28mm_P1.27mm", "osc": "channel:ECS_2520MV_2.5x2.0mm",
    "led": "LED_SMD:LED_0603_1608Metric", "hdr8": "Connector_PinHeader_2.54mm:PinHeader_2x04_P2.54mm_Vertical",
    "hdr12": "Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical", "hdr5": "Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical",
    # The USB block (2026-11-28). The bridge chip's and the supply switch-over's are the project's own (footprints.py). The
    # socket's is KiCad's, which check.py compares with GCT's drawing. The ferrite beads are generic 0603 parts.
    "ft": "channel:QFN-48-1EP_8x8mm_P0.5mm_EP6.2x6.2mm_FTDI_FT232HQ", "mux": "channel:TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm",
    "usbc": "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal", "bead": "Inductor_SMD:L_0603_1608Metric",
}

SYMBOLS = {}


def symbol(lib_id):
    """The definition for a symbol, from KiCad's library or generated from our pin table."""
    if lib_id not in SYMBOLS:
        lib, name = lib_id.split(":")
        if lib == "channel":
            # Pin types ERC should assume, where the plain "pwr / in / out" of the pin table is not enough.
            special = {
                "DRV8353RS": {"VGLS": "pwrout", "VCP": "pwrout", "DVDD": "pwrout", "VCC": "pwrout", "CPL": "passive", "CPH": "passive",
                              "BST": "passive", "SW": "passive", "RCL": "passive", "RT/SD": "passive", "FB": "passive"},
                "ADS7038": {"DECAP": "passive", "SDO": "tri"},   # its data output lets go of the line when not selected
                "Shunt_Kelvin": {},
                "INA240": {},
                # the FPGA block. "pwrout": a pin that feeds a supply net, so ERC sees the net as driven.
                "ICE40UP5K-SG48": {"CDONE": "od"}, "SN74LVC1G123": {}, "SN74LVC2G08": {}, "SN74LVC1G14": {},
                "TLV73312P": {"OUT": "pwrout"}, "TPS22918": {"VOUT": "pwrout"}, "TCAN1044AV": {}, "W25Q32JV": {"DO": "tri"},
                "ECS-2520MV": {},
                # the USB block. "passive": a supply pin that is fed through a ferrite bead, or only has a capacitor on it.
                "FT232HQ": {"VCCD": "pwrout", "VCCA": "passive", "VCORE": "passive", "VPHY": "passive", "VPLL": "passive", "REF": "passive"},
                "TPS2116": {"VOUT": "passive", "ST": "od"}, "TPD4E1U06": {}, "TLV73333P": {"OUT": "pwrout"},
            }[name]
            SYMBOLS[lib_id] = schlib.generated_symbol(lib, name, HERE / "pins" / f"{name}.csv", special)
        else:
            SYMBOLS[lib_id] = schlib.library_symbol(lib, name)
    return SYMBOLS[lib_id]


PARTS = []      # (group, ref, lib_id, value, footprint, {pin number: net}, datasheet, note)
_counter = {}


def ref(prefix):
    _counter[prefix] = _counter.get(prefix, 0) + 1
    return f"{prefix}{_counter[prefix]}"


def part(group, prefix, lib_id, value, footprint, by_name=None, by_number=None, datasheet="", note=""):
    """Add a part. Nets are given by pin name (looked up in the symbol) or by pin number."""
    pins = schlib.symbol_pins(symbol(lib_id), lib_id.split(":")[1])
    nets = dict(by_number or {})
    for _, number, name, *_ in pins:
        if by_name and name in by_name:
            nets[number] = by_name[name]
    unknown = set(by_name or {}) - {name for _, _, name, *_ in pins}
    if unknown:
        raise ValueError(f"{lib_id} has no pin named {sorted(unknown)}; it has {sorted({n for _, _, n, *_ in pins})}")
    r = ref(prefix)
    PARTS.append((group, r, lib_id, value, footprint, nets, datasheet, note))
    return r


def R(group, value, a, b, footprint=FP["R"], note=""):
    return part(group, "R", "Device:R", value, footprint, by_number={"1": a, "2": b}, note=note)


def C(group, value, a, b, footprint=FP["C"], note=""):
    return part(group, "C", "Device:C", value, footprint, by_number={"1": a, "2": b}, note=note)


# ---------------------------------------------------------------- power stage
# Three half-bridges. In each, the high-side MOSFET joins the supply to the
# phase node, the low-side MOSFET joins the phase node to ground, and a shunt (a
# very small resistor whose voltage tells us the current) joins the phase node
# to the motor wire. The current is measured IN THE MOTOR WIRE ("in-line"), so it
# can be read whichever MOSFET is on: ../decisions.md, 25, and sim/11.
# Wires are soldered straight to large pads: one pad per wire, so each can sit where its copper is.
for name, net in (("BUS +", "VBUS"), ("BUS -", "GND"), ("MOTOR A", "MOT_A"), ("MOTOR B", "MOT_B"), ("MOTOR C", "MOT_C")):
    part("power", "J", "Connector_Generic:Conn_01x01", name, FP["wire"], by_number={"1": net}, note=name)
for p in PHASES:
    # TI CSD19536KTT in a D2PAK (TO-263), chosen 2026-11-27 so that 60 A can last (../decisions.md, 29): 2.4 mohm
    # at most and 0.4 C/W junction to case (SLPS540C p1, p3), against 4.9 and 0.8 for the CSD19532Q5B it replaces.
    # KiCad has no symbol of its own for it; its generic one numbers the pins G 1, D 2, S 3, as TI's pin-out (p1).
    fet = dict(lib_id="Transistor_FET:Q_NMOS_GDS", value="CSD19536KTT", footprint=FP["fet"], datasheet=DS["CSD19536KTT"])
    part("power", "Q", by_name={"D": "VBUS", "G": f"GH_{p}", "S": f"PH_{p}"}, note=f"high side {p}", **fet)
    part("power", "Q", by_name={"D": f"PH_{p}", "G": f"GL_{p}", "S": "GND"}, note=f"low side {p}", **fet)
    # The shunt: Bourns CSS2H-2512R-L500F, 0.5 milliohm, 1 %, 6 W (proposed in ../bom.md section 1). I+ is the
    # phase node's side, so current flowing out to the motor reads positive.
    # Its symbol has four pins although the part has two terminals. I+ and I- carry the motor current. S+ and S-
    # are two copper fingers in the footprint that start at the inner edges of the solder pads; they have nets
    # of their own (SNS_P_, SNS_N_) that go only to the amplifier's two inputs. That way the amplifier measures
    # the shunt alone and not the power copper beside it ("Kelvin sensing": explained in footprints_shunt.py).
    part("power", "R", "channel:Shunt_Kelvin", "CSS2H-2512R-L500F 0.5m 1%", FP["shunt"], datasheet=DS["CSS2H-2512"],
         by_name={"I+": f"PH_{p}", "I-": f"MOT_{p}", "S+": f"SNS_P_{p}", "S-": f"SNS_N_{p}"}, note=f"shunt {p}")
    C("power", "2.2u 100V X7R", "VBUS", "GND", FP["C1210"], note=f"close to half-bridge {p}")
    C("power", "2.2u 100V X7R", "VBUS", "GND", FP["C1210"], note=f"close to half-bridge {p}")
# Bulk capacitors: large cans across the battery supply that carry the ripple current (the pulsing part of what the
# bridge draws, 20,000 times a second). sim/09_bus_capacitors found two ordinary electrolytics far too few and
# recommends six Panasonic EEHZS1K101 (100 uF, 80 V, a "hybrid" electrolytic with a conducting plastic inside).
# SIX are drawn, as the lesson recommends: the owner's decision of 2026-11-28, with the 80 V rating against the 75 V
# braking ceiling accepted (../decisions.md, entry 23). Five until then.
# The UP (standard) version, with the project's own footprint from Panasonic's land drawing (footprints.py). Until
# 2026-11-27 this was the UV ("vibration-proof", made on request) on KiCad's generic 10 mm footprint.
BULK_CAPS = 6
def bulk(note):
    part("power", "C", "Device:C_Polarized", "100u 80V EEHZS1K101UP", FP["bulk"], by_number={"1": "VBUS", "2": "GND"}, note=note)
for _ in range(2):
    bulk("bulk capacitor")
# The other three are added at the end of this file, so that every part drawn before them keeps its name (C9, C10, ...).

# ---------------------------------------------------------------- gate driver
drv = {
    "GND": "GND", "AGND": "GND", "DGND": "GND", "PAD": "GND", "VM": "VBUS", "VDRAIN": "VBUS", "VIN": "VBUS",
    "VGLS": "VGLS", "CPL": "CPL", "CPH": "CPH", "VCP": "VCP", "DVDD": "DVDD", "VREF": "+3V3",
    "nFAULT": "nFAULT", "SDO": "MISO", "SDI": "MOSI", "SCLK": "SCLK", "nSCS": "CS_DRV", "ENABLE": "EN",
    "SW": "BUCK_SW", "VCC": "BUCK_VCC", "BST": "BUCK_BST", "RCL": "BUCK_RCL", "RT/SD": "BUCK_RT", "FB": "BUCK_FB",
}
for p in PHASES:
    # The driver's own current amplifiers are not used (the INA240s above replace them). Its datasheet says what to
    # do then: "If the current shunt amplifier is unused, tie the SP pins to the common ground point of the external
    # half-bridges" (SLVSDY6A, section 8.3.1.4.4, page 38). SPx is also where the low-side gate's current returns
    # and the low-side VDS monitor's reference (same section), so ground is where the low-side sources are anyway.
    # SNx to ground too: no reference, design decision (the datasheet says nothing about SNx when unused; grounded,
    # the unused amplifier sees zero across its inputs). SOx is left open.
    drv.update({f"GH{p}": f"GH_{p}", f"SH{p}": f"PH_{p}", f"GL{p}": f"GL_{p}", f"SP{p}": "GND", f"SN{p}": "GND",
                f"SO{p}": None, f"INH{p}": f"INH_{p}", f"INL{p}": f"INL_{p}"})
part("driver", "U", "channel:DRV8353RS", "DRV8353RS", FP["drv"], by_name=drv, datasheet=DS["DRV8353RS"], note="gate driver, current amplifiers, regulator")   # note kept: layout.py finds the part by it
C("driver", "100n 100V", "VBUS", "GND", FP["C0805"], note="CVM1")
C("driver", "10u 100V", "VBUS", "GND", FP["C1210"], note="CVM2")
C("driver", "1u 16V", "VCP", "VBUS", note="CVCP")
C("driver", "1u 16V", "VGLS", "GND", note="CVGLS")
C("driver", "47n 100V", "CPH", "CPL", FP["C0805"], note="CSW, charge pump")
C("driver", "1u 6.3V", "DVDD", "GND", note="CDVDD")
C("driver", "100n", "+3V3", "GND", note="CVREF")
R("driver", "10k", "+3V3", "nFAULT", note="pull-up, open-drain output")
R("driver", "4.7k", "+3V3", "MISO", note="pull-up, the driver's data output is open-drain")
R("driver", "10k", "EN", "GND", note="pull-down: off unless told otherwise")   # EN now comes from the enable gates (FPGA block)
# the regulator inside the gate driver: battery voltage down to 3.3 V
C("driver", "2.2u 100V X7R", "VBUS", "GND", FP["C1210"], note="CIN")
C("driver", "10n 16V", "BUCK_BST", "BUCK_SW", note="CBST")
C("driver", "470n 16V", "BUCK_VCC", "GND", note="CVCC")
# About 100 kHz only at heavy load. At this board's 15 mA the regulator runs at about 37 kHz (sim/07_buck_regulator).
R("driver", "237k", "BUCK_RT", "VBUS", note="sets on-time, about 100 kHz")
# 1.1 MOhm (the standard value above the 1.02 MOhm worked out), not the 100 kOhm first fitted. After a current limit the regulator must stay off for longer than its
# longest normal off-time (LM5008A, SNVS583H, page 15, "RCL"; off-time formula DRV8353, SLVSDY6A, page 49,
# equation 9). 100 kOhm gave 2.4 us against the 9.3 us needed: sim/07_buck_regulator works it through.
R("driver", "1.1M", "BUCK_RCL", "GND", note="current-limit off-time")
part("driver", "D", "Device:D_Schottky", "MBRA1H100T3G 100V 1A", FP["D"], by_number={"1": "BUCK_SW", "2": "GND"}, note="DSW")
part("driver", "L", "Device:L", "SRN8040TA-331M 330u 0.75A", FP["L"], by_number={"1": "BUCK_SW", "2": "BUCK_L"}, note="LSW")
R("driver", "3.24k", "BUCK_L", "BUCK_FB", note="feedback, upper")
R("driver", "10k", "BUCK_FB", "GND", note="feedback, lower")
# Since 2026-11-28 the regulator's output is +3V3_BUCK, one of the two inputs of the supply switch-over (the USB block, at
# the end of this file). The 3.3 V rail itself, +3V3, is that switch-over's output.
R("driver", "1", "BUCK_L", "+3V3_BUCK", note="ripple resistor: the regulator needs ripple to work, the 3.3 V rail does not want it")
C("driver", "22u 6.3V", "+3V3_BUCK", "GND", FP["C1210"], note="COUT")

# ---------------------------------------------------------------- sensing
# Each amplifier output and each phase voltage passes through a filter with a
# switchable extra capacitor, then into the converter (ADC).
# Pin numbers from TI's datasheet SCES323R, page 3: 1 = A, 2 = B, 3 = GND, 4 = C (control, high = closed), 5 = VCC.
SWITCH = dict(lib_id="74xGxx:74LVC1G66", value="SN74LVC1G66", footprint=FP["sw"], datasheet=DS["SN74LVC1G66"])
for p in PHASES:
    R("sense", "1k", f"SO_{p}", f"CURR_{p}", note="current filter")
    C("sense", "1n", f"CURR_{p}", "GND", note="always in: fast setting")
    part("sense", "U", by_number={"1": f"CURR_{p}", "2": f"CF_{p}", "4": "CURR_FILTER", "5": "+3V3", "3": "GND"}, note=f"current filter switch {p}", **SWITCH)
    C("sense", "15n", f"CF_{p}", "GND", note="switched in: slow setting")
    C("sense", "100n", "+3V3", "GND", note="decoupling")
    # The motor wire's voltage, taken on the motor's side of the shunt. It differs from the phase node's by the
    # shunt's drop, at most 30 mV at 60 A: 1.7 mV after the divider, about two converter steps. No reference,
    # design decision (decisions.md, 25): the motor side is where the board has room for the track.
    R("sense", "56k", f"MOT_{p}", f"SENS_{p}", note="phase voltage divider, upper")
    R("sense", "3.3k", f"SENS_{p}", "GND", note="phase voltage divider, lower")
    C("sense", "100n", f"SENS_{p}", f"PF_{p}", note="phase filter capacitor, switched")
    part("sense", "U", by_number={"1": f"PF_{p}", "2": "GND", "4": "PHASE_FILTER", "5": "+3V3", "3": "GND"}, note=f"phase filter switch {p}", **SWITCH)
    C("sense", "100n", "+3V3", "GND", note="decoupling")
R("sense", "56k", "VBUS", "VBUS_SENSE", note="bus voltage divider, upper")
R("sense", "3.3k", "VBUS_SENSE", "GND", note="bus voltage divider, lower")
C("sense", "100n", "VBUS_SENSE", "GND", note="bus voltage filter")
R("sense", "10k", "+3V3", "TEMP_FET", note="with the thermistor: board temperature")
part("sense", "TH", "Device:Thermistor_NTC", "10k NTC", FP["ntc"], by_number={"1": "TEMP_FET", "2": "GND"}, note="beside the MOSFETs")
# The two inputs that come from a connector each reach the converter through 1 kOhm. The converter's inputs
# must stay within 0.3 V of its supply and under 10 mA (ADS7038, SBAS979C, section 6.1, page 4). A wire off
# the board can be plugged into the wrong thing: with 1 kOhm, a 12 V mistake pushes about 8 mA into the pin's
# protection, under the limit. The value is a design decision, not from a datasheet. The pull-up is on the
# connector side, so no steady current flows in the 1 kOhm and the reading is not shifted.
R("sense", "10k", "+3V3", "TEMP_MOTOR_IN", note="with the motor's own thermistor")
R("sense", "1k", "TEMP_MOTOR_IN", "TEMP_MOTOR", note="input protection, motor temperature")
C("sense", "100n", "TEMP_MOTOR", "GND", note="filter")
part("sense", "J", "Connector_Generic:Conn_01x02", "MOTOR TEMP", FP["hdr2"], by_number={"1": "TEMP_MOTOR_IN", "2": "GND"})
part("sense", "J", "Connector_Generic:Conn_01x03", "FORCE", FP["hdr3"], by_number={"1": "+3V3", "2": "FORCE_IN", "3": "GND"}, note="a 0 to 3.3 V signal")
R("sense", "1k", "FORCE_IN", "FORCE", note="input protection, force sensor")
C("sense", "100n", "FORCE", "GND", note="filter")
# The two converters sample TOGETHER (the owner, 2026-11-28; ../decisions.md, 4). A converter takes its sample when its
# chip select rises (SBAS979C pages 3 and 25), so the two share one chip-select wire, CS_ADC, and each has its own
# data-out wire. Each input number then holds a pair that is sampled at the same instant: phase A and phase B currents
# on input 0, phase C's current (the cross-check) with the bus voltage on input 1, and so on. They also share the
# clock and the data-in wire, so both always get the same command.
adc = {"AVDD": "+3V3", "DVDD": "+3V3", "GND": "GND", "PAD": "GND", "SCLK": "SCLK", "SDI": "MOSI", "CS": "CS_ADC"}
part("sense", "U", "channel:ADS7038", "ADS7038", FP["adc"], datasheet=DS["ADS7038"], note="converter 1: currents and voltages",
     by_name={**adc, "DECAP": "ADC1_DECAP", "SDO": "MISO", "AIN0": "CURR_A", "AIN1": "CURR_C", "AIN2": "SENS_A", "AIN3": "SENS_C",
              "AIN4": "TEMP_FET", "AIN5": "GND", "AIN6": "GND", "AIN7": "GND"})
part("sense", "U", "channel:ADS7038", "ADS7038", FP["adc"], datasheet=DS["ADS7038"], note="converter 2: motor temperature, force, spares",
     by_name={**adc, "DECAP": "ADC2_DECAP", "SDO": "MISO2", "AIN0": "CURR_B", "AIN1": "VBUS_SENSE", "AIN2": "SENS_B", "AIN3": "TEMP_MOTOR",
              "AIN4": "FORCE", "AIN5": "GND", "AIN6": "GND", "AIN7": "GND"})
# The datasheet asks for 1 uF on each of AVDD, DVDD and DECAP (page 3).
for i in (1, 2):
    C("sense", "1u", f"ADC{i}_DECAP", "GND", note=f"DECAP capacitor, converter {i}")
    C("sense", "1u", "+3V3", "GND", note=f"AVDD capacitor, converter {i}")
    C("sense", "1u", "+3V3", "GND", note=f"DVDD capacitor, converter {i}")

# ---------------------------------------------------------------- the FPGA, on the battery side
# Until 2026-11-28 this board had no logic of its own: twenty wires and three isolators led to an FPGA elsewhere.
# The owner then chose to put an FPGA on each channel, on the battery side (../decisions.md, 30; fpga-plan.md). It
# makes the switch timing, reads the converters, runs the current loop and the protection, and speaks CAN FD. Only
# the CAN bus and the stop line cross the isolation barrier now.
# Short names for the documents cited below (PDF pages; all listed in ../datasheet-log.md, "The FPGA block"):
#   UP = Lattice FPGA-DS-02008 v2.4 (data sheet)      PIN = Lattice "iCE40UP5K Pinout" spreadsheet, rev. 1.1
#   CHK = Lattice FPGA-TN-02006 v2.4 (hardware checklist)   PROG = Lattice FPGA-TN-02001 v3.5 (configuration)
#
# SUPPLIES. The FPGA's core needs 1.2 V; its pins use 3.3 V. Lattice asks for an order: the core (VCC, VCCPLL) first,
# and it must have reached 0.5 V before the 3.3 V pins (SPI_VCCIO1, then VPP_2V5) are given power; all of those 3.3 V
# pins may share one rail (UP page 30, section 4.5 and figure 4.2). On this board 3.3 V is there first, since 1.2 V is
# made from it. So the FPGA's 3.3 V pins hang off a switch (+3V3_FPGA) that the 1.2 V rail itself turns on.
#   TLV73312P: 1.2 V, 300 mA, within 1.4 % (SBVS235C). Enable tied to its input, as the datasheet asks when unused.
#   TPS22918: its ON pin reads HIGH from 1.0 V and LOW up to 0.5 V whatever its supply (SLVSD76C page 4), so the
#     1.14 to 1.26 V rail is a sure HIGH. 470 pF on CT slows the 3.3 V rise to about 3 V/ms (page 14: typical, no limits
#     given); Lattice allows 0.6 to 10 V/ms (UP page 30). QOD joined to VOUT empties the rail when the switch opens.
# NOT VERIFIED: how fast the 1.2 V regulator's output rises into these capacitors. Its datasheet gives 250 us typical
# for the 1.0 V part with no load and no limits; Lattice's window is 0.12 to 2 ms for 1.2 V. A SPICE run would settle it.
part("fpga", "U", "channel:TLV73312P", "TLV73312PDBVR", FP["sot5"], datasheet=DS["TLV733P"], note="1.2 V regulator for the FPGA core",
     by_name={"IN": "+3V3", "EN": "+3V3", "GND": "GND", "OUT": "+1V2", "NC": None})
C("fpga", "1u", "+3V3", "GND", note="1.2 V regulator, input capacitor")
C("fpga", "1u", "+1V2", "GND", note="1.2 V regulator, output capacitor")
part("fpga", "U", "channel:TPS22918", "TPS22918DBVR", FP["sot6"], datasheet=DS["TPS22918"], note="switch: 3.3 V to the FPGA once 1.2 V is up",
     by_name={"VIN": "+3V3", "ON": "+1V2", "GND": "GND", "CT": "FPGA_SW_CT", "QOD": "+3V3_FPGA", "VOUT": "+3V3_FPGA"})
C("fpga", "1u", "+3V3", "GND", note="switch, input capacitor")
C("fpga", "470p", "FPGA_SW_CT", "GND", note="switch, sets how fast +3V3_FPGA rises")

# THE FPGA: Lattice iCE40UP5K-SG48I, 48-pin QFN. Pin numbers and names from PIN. The pad underneath is its only
# ground (UP page 42, note 1). Which signal is on which pin is our choice, made for short tracks: the gate driver is to
# the left, the converters and the flash below, the isolator to the right. Three sets are fixed by the chip:
#   pins 14 to 17: the configuration flash (UP pages 40 and 41). SPI_SO is the FPGA's OUTPUT, to the flash's data-in;
#     SPI_SI its INPUT, from the flash's data-out (CHK page 12, figure 3.1).
#   pin 35 (IOT_46b_G0): the clock in. It is the pin Lattice's PLL guide names for the PLL's reference (FPGA-TN-02052
#     page 31). The PLL multiplies 12 MHz up to the logic's clock: 36 MHz today (IceStorm's icepll: DIVR 0, DIVF 47,
#     DIVQ 4, VCO 576 MHz, inside the limits on UP page 37).
#   pins 39 to 41 (RGB0 to 2): outputs that can only pull low (UP page 42), which is what a status light needs.
# Two pins are left unused on purpose: 2 and 23. Each is next to a supply pin at the end of a row (1 and 24) whose
# 100 nF capacitor stands right outside it, and the capacitor's pad leaves no room for a track straight out of the
# neighbouring pin (layout.py, plan_around).
FPGA_IO = {
    # left side (pins 1 to 12), towards the gate driver: the six switch commands and the enable request
    "IOB_6a": None, "IOB_9b": "INH_A", "IOB_8a": "INL_A", "IOB_13b": "INH_B", "IOB_16a": "INL_B", "IOB_18a": "INH_C", "IOB_20a": "INL_C",
    "IOB_22a": "FPGA_EN",
    # bottom (13 to 24), towards the converters and the flash
    "IOB_24a": "CS_ADC", "IOB_32a_SPI_SO": "FLASH_DI", "IOB_34a_SPI_SCK": "FLASH_SCK", "IOB_35b_SPI_SS": "FLASH_CS", "IOB_33b_SPI_SI": "FLASH_DO",
    "IOB_31b": "SCLK", "IOB_29b": "MOSI", "IOB_25b_G3": "MISO", "IOB_23b": "MISO2", "IOT_37a": None,
    # right side (25 to 36). The four signals of the isolator, which is below and to the right, are on the four lowest
    # pins (25 to 28); four spare pins for the expansion header, which is above, are on four of the upper ones. The
    # other way round until 2026-11-28: the two groups then passed each other along the whole right side of the chip,
    # and once the USB block's tracks were on the board the router could no longer always find room for both.
    "IOT_36b": "CAN_RX_R", "IOT_39a": "RUN_R", "IOT_38b": "LOGIC_LOST_R", "IOT_41a": "CAN_TX", "IOT_42b": "X7", "IOT_43a": "X6",
    "IOT_44b": "X5", "IOT_46b_G0": "CLK12", "IOT_48b": "X4",
    # top (37 to 48): the slower signals, the status lights, and four more spare pins
    "IOT_45a_G1": "WDT_KICK", "IOT_50b": "nFAULT", "RGB0": "LED_RUN", "RGB1": "LED_FAULT", "RGB2": "LED_LINK",
    "IOT_51a": "CS_DRV", "IOT_49a": "CURR_FILTER", "IOB_3b_G6": "PHASE_FILTER", "IOB_5b": "X3", "IOB_0a": "X2", "IOB_2a": "X1", "IOB_4a": "X0",
}
part("fpga", "U", "channel:ICE40UP5K-SG48", "ICE40UP5K-SG48I", FP["fpga"], datasheet=DS["ICE40UP5K"], note="the FPGA",
     by_name={"VCC": "+1V2", "VCCPLL": "VCCPLL", "VCCIO_0": "+3V3_FPGA", "VCCIO_2": "+3V3_FPGA", "SPI_VCCIO1": "+3V3_FPGA",
              "VPP_2V5": "+3V3_FPGA", "GND": "GND", "CDONE": "CDONE", "CRESET_B": "CRESET_B", **FPGA_IO})
# Capacitors: 4.7 uF and 100 nF at every supply pin (CHK pages 8 and 9). The PLL's supply comes from 1.2 V through
# 100 ohm, with the same two capacitors at the pin; Lattice asks for this filter even if the PLL is not used (CHK
# pages 8, 9 and 18).
for pin, net, what in (("5", "+1V2", "core"), ("30", "+1V2", "core"), ("33", "+3V3_FPGA", "pins, bank 0"), ("1", "+3V3_FPGA", "pins, bank 2"),
                       ("22", "+3V3_FPGA", "pins, bank 1"), ("24", "+3V3_FPGA", "VPP_2V5"), ("29", "VCCPLL", "PLL")):
    C("fpga", "100n", net, "GND", note=f"FPGA pin {pin} ({what}), 100n")
    C("fpga", "4.7u 10V", net, "GND", FP["C0805"], note=f"FPGA pin {pin} ({what}), 4.7u")
R("fpga", "100", "+1V2", "VCCPLL", note="PLL supply filter")

# CLOCK: ECS-2520MV-120-BN, 12 MHz, within 50 parts per million, 1.6 to 3.6 V (its datasheet, page 1). Pad 1 high or
# open lets the output run; it is tied high. It is fed from the FPGA's switched rail so that it never drives a pin
# of an FPGA whose pins have no supply yet (UP page 34: a pin may go 0.2 V above its bank's supply, no more).
# NOT VERIFIED: the helper that read the datasheet took the pad drawing to be a view from below. Check pad 1 against
# the footprint before a board is ordered.
part("fpga", "Y", "channel:ECS-2520MV", "ECS-2520MV-120-BN 12MHz", FP["osc"], datasheet=DS["ECS-2520MV"], note="12 MHz oscillator",
     by_name={"Vdd": "+3V3_FPGA", "Tri-state": "+3V3_FPGA", "Gnd": "GND", "Output": "CLK12"})
C("fpga", "100n", "+3V3_FPGA", "GND", note="oscillator decoupling")

# CONFIGURATION FLASH: Winbond W25Q32JVSSIQ, 32 Mbit. The FPGA reads its design (104,161 bytes, PROG page 21) from it
# at power-up, so the channel can start with no logic side: the owner's choice (fpga-plan.md, 5a row 2). Lattice
# needs fast read 0x0B with a 24-bit address and a flash that is ready 10 us after power-up (PROG page 20); Winbond
# gives 133 MHz fast read and 20 us from supply to chip select (W25Q32JV rev. I). 20 us against 10 us: the 10 kohm on
# CRESET_B below and its 100 nF hold the FPGA in reset for about 1 ms after its rail rises (no reference, design
# decision; 10 kohm x 100 nF). On this "Q" part pins 3 and 7 are data pins IO2 and IO3, unused in plain SPI; they are
# pulled high (no reference, design decision: the datasheet says nothing about tying them).
# Pull-ups of 10 kohm on CRESET_B, CDONE, the flash's clock and its chip select are Lattice's (CHK pages 11 and 12).
# CRESET_B and CDONE belong to bank 1 (UP page 40), so they pull up to that bank's rail.
part("fpga", "U", "channel:W25Q32JV", "W25Q32JVSSIQ", FP["soic8w"], datasheet=DS["W25Q32JV"], note="configuration flash",
     by_name={"CS": "FLASH_CS", "DO": "FLASH_DO", "DI": "FLASH_DI", "CLK": "FLASH_SCK", "WP": "FLASH_IO2", "HOLD": "FLASH_IO3",
              "VCC": "+3V3_FPGA", "GND": "GND"})
C("fpga", "100n", "+3V3_FPGA", "GND", note="flash decoupling")
for net, why in (("FLASH_CS", "flash chip select"), ("FLASH_SCK", "flash clock"), ("CRESET_B", "FPGA reset"), ("CDONE", "FPGA loaded"),
                 ("FLASH_IO2", "flash pin 3"), ("FLASH_IO3", "flash pin 7")):
    R("fpga", "10k", "+3V3_FPGA", net, note=f"pull-up: {why}")
C("fpga", "100n", "CRESET_B", "GND", note="holds the FPGA in reset about 1 ms after its supply rises")
# THE USB-C SOCKET the flash is written through (the owner, 2026-11-28: a USB-C socket instead of the eight-pin header that
# stood here). It takes the header's place in this file so that every other connector keeps its name. The rest of the
# USB block is at the end of the file, where its parts take new names.
# GCT USB4105-GF-A: a 16-contact socket for USB 2.0 (GCT drawing USB4105, revision B). A USB-C plug fits either way
# up, so the socket has each data contact twice (A6 and B6 are D+, A7 and B7 are D-) and the board joins each pair.
# CC1 and CC2 are the two "configuration" contacts: a 5.1 kohm resistor from each to ground tells the computer that a
# device is plugged in and wants 5 V (the value is the USB Type-C standard's "Rd"; read here from TI's TUSB320 datasheet,
# SLLSEN9F, page 10, not from the standard itself). SBU1 and SBU2 are not used by USB 2.0 and are left open.
# IT IS ON THE BATTERY SIDE. Its ground is the battery's negative. See "USB and the battery" below.
part("usb", "J", "Connector:USB_C_Receptacle_USB2.0_16P", "USB4105-GF-A", FP["usbc"], datasheet=DS["USB4105"], note="USB-C socket",
     by_name={"VBUS": "USB_VBUS", "GND": "GND", "SHIELD": "GND", "CC1": "USB_CC1", "CC2": "USB_CC2", "D+": "USB_DP", "D-": "USB_DM",
              "SBU1": None, "SBU2": None})

# WHILE THE FPGA IS LOADING, OR IS BLANK, its pins are pulled high inside the chip by up to 128 uA (UP page 32). The
# gate driver reads a pin as low only below 0.8 V (DRV page 12). 4.7 kohm holds a pin at 128 uA x 4.7 kohm = 0.60 V,
# where the 10 kohm used until now would let it reach 1.28 V. failsafe.py checks this sum.
for net in ("INH_A", "INL_A", "INH_B", "INL_B", "INH_C", "INL_C", "FPGA_EN"):
    R("fpga", "4.7k", net, "GND", note=f"pull-down: {net} off while the FPGA is not driving")
# The two chip selects rest HIGH (not selected) by 10 kohm as well as by the FPGA's own pull-up.
for net in ("CS_ADC", "CS_DRV"):
    R("fpga", "10k", "+3V3", net, note=f"pull-up: {net} not selected while the FPGA is not driving")

# THE WATCHDOG (the owner's choice, fpga-plan.md 5a row 4): TI SN74LVC1G123, a "retriggerable one-shot". Every rising
# edge on B (with A low and CLR high: SCES586E pages 3 and 13) starts its output Q high for a time set by a resistor
# and a capacitor, and an edge that comes before the time is up starts the time again. 10 kohm and 100 nF give 1.0 to
# 1.1 ms at 3.3 V (page 7). The FPGA changes WDT_KICK once per finished current-loop sum, so B rises every 100 us
# while all is well, and Q stays high. If the FPGA's clock, PWM, converter link or sum stops, Q falls within 1.1 ms.
# CLR is tied high and never used: letting go of CLR with B high would start a pulse by itself (page 3).
# NOT VERIFIED: Q's level at power-up, before any edge. The datasheet says only "glitch-free power-up reset".
part("fpga", "U", "channel:SN74LVC1G123", "SN74LVC1G123DCTR", FP["gate8"], datasheet=DS["SN74LVC1G123"], note="watchdog",
     by_name={"A": "GND", "B": "WDT_KICK", "CLR": "+3V3", "Q": "WDT_OK", "Cext": "WDT_C", "Rext/Cext": "WDT_RC", "VCC": "+3V3", "GND": "GND"})
R("fpga", "10k", "+3V3", "WDT_RC", note="watchdog time, resistor")
C("fpga", "100n", "WDT_C", "WDT_RC", note="watchdog time, capacitor")
C("fpga", "100n", "+3V3", "GND", note="watchdog decoupling")

# THE ENABLE CHAIN. The gate driver's ENABLE pin is high, and the bridge can run, only while ALL of these hold (four
# here, and a fifth, "no USB cable is plugged in", added with the USB block at the end of this file):
#   FPGA_EN       the FPGA asks for it
#   WDT_OK        the watchdog is being fed
#   RUN           the stop line says run (it comes across the isolator; the FPGA is not in its path: features row T)
#   LOGIC_OK_D    the logic side is there, or has been gone for less than about 15 ms
# The last is the "delayed hardware stop" of fpga-plan.md section 3: when the logic side is lost the FPGA ramps the
# current down by itself; if it has not turned the driver off within the delay, this does. LOGIC_LOST goes high when
# the logic side loses power (see the isolator below). It charges 2.2 uF through 10 kohm; a Schmitt inverter (TI
# SN74LVC1G14, a gate that tolerates a slowly changing input: SCES218AA page 10) turns that into a clean edge. Its
# rising threshold is 1.5 to 1.87 V at a 3 V supply (page 7), so the delay is 22 ms x ln(3.3 / (3.3 - 1.5)) = 13 ms
# to 22 ms x ln(3.3 / (3.3 - 1.87)) = 18 ms, before the capacitor's own tolerance. No reference for the 15 ms itself:
# design decision, a placeholder until the ramp time is chosen. The AND gates must not be fed a slow edge
# (SN74LVC2G08, SCES198N page 5: faster than 10 ns/V), which is why the inverter is there.
R("fpga", "10k", "LOGIC_LOST", "LL_RC", note="logic-lost delay, resistor")
C("fpga", "2.2u", "LL_RC", "GND", note="logic-lost delay, capacitor")
part("fpga", "U", "channel:SN74LVC1G14", "SN74LVC1G14DBVR", FP["sot5"], datasheet=DS["SN74LVC1G14"], note="logic-lost delay, Schmitt inverter",
     by_name={"A": "LL_RC", "Y": "LOGIC_OK_D", "VCC": "+3V3", "GND": "GND", "N.C.": None})
C("fpga", "100n", "+3V3", "GND", note="Schmitt inverter decoupling")
part("fpga", "U", "channel:SN74LVC2G08", "SN74LVC2G08DCTR", FP["gate8"], datasheet=DS["SN74LVC2G08"], note="enable gates 1",
     by_name={"1A": "RUN", "1B": "LOGIC_OK_D", "1Y": "RUN_OK", "2A": "FPGA_EN", "2B": "WDT_OK", "2Y": "FW_OK", "VCC": "+3V3", "GND": "GND"})
C("fpga", "100n", "+3V3", "GND", note="enable gates 1 decoupling")
# Since 2026-11-28 its second gate is used: it adds a FIFTH condition, USB_ABSENT (the USB block, at the end of this file).
part("fpga", "U", "channel:SN74LVC2G08", "SN74LVC2G08DCTR", FP["gate8"], datasheet=DS["SN74LVC2G08"], note="enable gates 2",
     by_name={"1A": "RUN_OK", "1B": "FW_OK", "1Y": "EN_ALLOWED", "2A": "EN_ALLOWED", "2B": "USB_ABSENT", "2Y": "EN", "VCC": "+3V3", "GND": "GND"})
C("fpga", "100n", "+3V3", "GND", note="enable gates 2 decoupling")

# STATUS LIGHTS: three, on the FPGA's pull-low-only pins. No reference, design decision: 1 kohm for a milliamp or so.
# (Row MkVI 13 of ../features.md was undecided; they cost three pins that can do little else.)
for name in ("RUN", "FAULT", "LINK"):
    R("fpga", "1k", "+3V3_FPGA", f"LED_{name}_A", note=f"status light {name}, resistor")
    part("fpga", "D", "Device:LED", f"LED {name}", FP["led"], by_name={"A": f"LED_{name}_A", "K": f"LED_{name}"}, note=f"status light {name}")

# EXPANSION HEADER: the eight FPGA pins not used above, with 3.3 V and ground. For the two encoders, the limit switch
# and the holding brake, none of which has its circuit yet (../decisions.md, 11; questions.md small item 24).
# IT IS ON THE BATTERY SIDE AND UNPROTECTED: whatever plugs in sits at the battery's ground and drives FPGA pins directly.
part("fpga", "J", "Connector_Generic:Conn_02x06_Odd_Even", "EXPANSION", FP["hdr12"], note="expansion header",
     by_number={"1": "+3V3", "2": "GND", **{str(i + 3): f"X{i}" for i in range(8)}, "11": "GND", "12": "GND"})

# ---------------------------------------------------------------- isolation, and the logic side
# One isolator where there were three: TI ISO7763, three channels each way (SLLSER1H, pin table on page 5).
# It is the version WITHOUT an F: an output goes HIGH when its input side has no power or its input is open (table
# 7-2 on page 29). Every signal is arranged so that HIGH is the harmless level:
#   CAN_TX   high is "recessive": a channel whose battery side is dead leaves the CAN bus alone
#   CAN_RX   high is recessive: with the logic side dead the FPGA sees a quiet bus
#   RUN      high is "run": losing the logic side must NOT stop the bridge at once (the FPGA ramps down first)
#   LOGIC_LOST   its input is tied to the logic side's ground, so it is LOW while the logic side has power and goes
#            HIGH when it has none. This is how the battery side knows.
# Side 1 (pins 1 to 8) is the logic side, at the cable's 5 V; side 2 the battery side, at 3.3 V. The two sides may
# run at different voltages, each from 2.25 to 5.5 V (pages 1 and 7). The two unused inputs are tied to ground.
# The isolator's side 2 is on the always-on 3.3 V, not the FPGA's switched rail, because RUN and LOGIC_LOST feed the
# enable chain and must not depend on the FPGA's supply. So for a millisecond at power-up its outputs can be high
# before the FPGA's pins have their supply: 1 kohm in each of the three lines into the FPGA limits that current to
# about 3 mA (no reference, design decision).
part("isolation", "U", "Isolator:ISO7763DW", "ISO7763DW", FP["iso"], datasheet=DS["ISO776x"], note="the isolator",
     by_name={"Vcc1": "+5V_F", "GND1": "GND_F", "INA": "CAN_RX_F", "INB": "RUN_F", "INC": "GND_F", "OUTD": "CAN_TX_F", "OUTE": None, "OUTF": None,
              "Vcc2": "+3V3", "GND2": "GND", "OUTA": "CAN_RX", "OUTB": "RUN", "OUTC": "LOGIC_LOST", "IND": "CAN_TX", "INE": "GND", "INF": "GND"})
C("isolation", "100n", "+5V_F", "GND_F", note="decoupling, logic side")
C("isolation", "100n", "+3V3", "GND", note="decoupling, power side")
for net in ("CAN_RX", "RUN", "LOGIC_LOST"):
    R("isolation", "1k", net, f"{net}_R", note=f"into the FPGA: {net}")

# THE LOGIC SIDE: the CAN bus, in and out, and nothing else (the owner, 2026-11-28: CAN only).
# Two identical connectors, wired pin to pin, so the cable can go on to the next channel. Each carries 5 V and
# ground for this side's two chips, the two bus wires, and the stop line. Decided here, to be confirmed by the owner
# (questions.md, 5): the logic side is powered by 5 V from the cable.
# The stop line RUN_F is high to run. 10 kohm pulls it low, so a broken or unplugged cable stops the bridge.
# CAN driver chip: TI TCAN1044AV (SLLSFJ3D): CAN FD to 5 Mbit/s; STB low for normal mode (it has a pull-up inside, so
# left open it would sleep); VIO sets its logic levels and is tied to 5 V; 100 nF on each supply pin. If its TXD is
# held low for 1.2 to 4.0 ms it lets go of the bus by itself.
# The 120 ohm end-of-bus resistor is fitted with a jumper, only on the last channel of a cable.
for i in (1, 2):
    part("logic", "J", "Connector_Generic:Conn_01x05", f"CAN {i}", FP["hdr5"], note=f"CAN connector {i}",
         by_number={"1": "+5V_F", "2": "GND_F", "3": "CANH", "4": "CANL", "5": "RUN_F"})
part("logic", "U", "channel:TCAN1044AV", "TCAN1044AVDRQ1", FP["soic8"], datasheet=DS["TCAN1044A"], note="CAN driver",
     by_name={"TXD": "CAN_TX_F", "RXD": "CAN_RX_F", "VCC": "+5V_F", "VIO": "+5V_F", "GND": "GND_F", "STB": "GND_F", "CANH": "CANH", "CANL": "CANL"})
C("logic", "100n", "+5V_F", "GND_F", note="CAN driver decoupling, VCC")
C("logic", "100n", "+5V_F", "GND_F", note="CAN driver decoupling, VIO")
C("logic", "4.7u 10V", "+5V_F", "GND_F", FP["C0805"], note="logic side bulk capacitor")
R("logic", "10k", "RUN_F", "GND_F", note="pull-down: stop if the cable is missing")
R("logic", "120", "CANH", "CAN_TERM", note="end-of-bus resistor")
part("logic", "J", "Connector_Generic:Conn_01x02", "CAN END", FP["hdr2"], by_number={"1": "CAN_TERM", "2": "CANL"}, note="jumper: fit on the last channel only")

# The bulk capacitors added after lesson 09 (see the power group above). Last, so that no other part is renamed.
for i in range(2, BULK_CAPS):
    bulk(f"bulk capacitor {i + 1}, added after lesson 09")

# Nets ERC cannot see a driver for: they come in through a connector, or out of a pin whose type we left neutral.
# VCCPLL and +3V3_BUCK: fed through a resistor, which ERC does not count. USB_VBUS comes in through the socket.
# +5V_USB is fed through a ferrite bead. +3V3 comes out of the supply switch-over's two output pins, which are drawn
# as plain ("passive") pins because ERC objects to two output pins on one net.
POWER_FLAGS = ["VBUS", "GND", "+3V3", "+3V3_BUCK", "+5V_F", "GND_F", "VCCPLL", "USB_VBUS", "+5V_USB"]

# ---------------------------------------------------------------- current amplifiers
# Added last (like the last three bulk capacitors) so that every part drawn before them keeps its name.
for p in PHASES:
    # The amplifier: TI INA240A1, gain 20 (SBOS662C, page 1 and table 5-1 on page 3). Its inputs may sit anywhere
    # from -4 V to 80 V whatever its own supply (page 4, "Recommended Operating Conditions"), which is what lets it
    # sit on the phase node as it swings between ground and the battery. IN+ goes to the phase node's side
    # (table 6-1, page 3: "supply side of shunt"). REF1 to ground and REF2 to its supply put the output at half the
    # supply for no current (section 8.4.3.2 and figure 8-6, page 14), so current either way can be read.
    # NC is left open (table 6-1: "connect to ground or leave floating"). 100 nF beside VS (section 10.1, page 23).
    part("sense", "U", "channel:INA240", "INA240A1", FP["amp"], datasheet=DS["INA240"], note=f"current amplifier {p}",
         by_name={"IN+": f"SNS_P_{p}", "IN-": f"SNS_N_{p}", "GND": "GND", "VS": "+3V3", "REF1": "GND", "REF2": "+3V3", "OUT": f"SO_{p}", "NC": None})
    C("sense", "100n", "+3V3", "GND", note=f"amplifier decoupling {p}")

# ---------------------------------------------------------------- the USB block (2026-11-28)
# Added last, so that every part drawn before it keeps its name. The socket itself is in the FPGA block above.
# WHAT IT IS FOR (the owner, 2026-11-28): one USB-C cable, with no battery connected, powers the FPGA and its flash
# and writes the FPGA's design into the flash. Short names for the documents cited (all in ../datasheet-log.md,
# "The USB block"; page numbers are PDF pages):
#   FT = FTDI DS_FT232H version 1.9      MUX = TI TPS2116, SLVSFG1A      LDO = TI TLV733P, SBVS235C
#   ESD = TI TPD4E1U06, SLVSBQ9E         ICEPROG = the source of IceStorm's iceprog, as packaged by Ubuntu
#
# USB AND THE BATTERY. The socket is on the battery side, so with a cable in, the battery's negative is joined to the
# computer's ground. Two things follow. (1) THE LOCK-OUT below holds the gate driver off whenever the cable brings
# 5 V, in hardware, whatever the FPGA does. (2) Even so, connect the cable only with the battery unplugged if you can:
# a fault in the battery's wiring could otherwise send current through the cable. Print that beside the socket.
#
# PROTECTION at the socket: TI TPD4E1U06, four diodes to ground that clamp a static discharge (ESD page 3). Two guard
# D+ and D-, two guard CC1 and CC2. 0.8 pF each (page 1), which USB 2.0 tolerates (page 11). The four diodes are alike;
# which guards which is chosen so that no track on the board has to cross the two data tracks (layout.py, usb_pair).
part("usb", "U", "channel:TPD4E1U06", "TPD4E1U06DBVR", FP["sot6"], datasheet=DS["TPD4E1U06"], note="USB protection diodes",
     by_name={"D1+": "USB_DP", "D1-": "USB_DM", "D2+": "USB_CC2", "D2-": "USB_CC1", "GND": "GND", "NC": None})
R("usb", "5.1k", "USB_CC1", "GND", note="CC1 pull-down: asks the computer for 5 V")
R("usb", "5.1k", "USB_CC2", "GND", note="CC2 pull-down: asks the computer for 5 V")
# The cable's 5 V, as FTDI draws it (FT page 43, figure 6.1): 10 nF at the socket, then a ferrite bead (a part that
# passes steady current and blocks radio-frequency noise; "600R/0.5A" in the figure) to the net the chips use.
C("usb", "10n", "USB_VBUS", "GND", note="at the socket, as FTDI's figure")
part("usb", "FB", "Device:FerriteBead", "600R 0.5A", FP["bead"], by_number={"1": "USB_VBUS", "2": "+5V_USB"}, note="ferrite bead, USB 5 V")

# THE BRIDGE: FTDI FT232HQ, a chip that turns USB into the four-wire link (SPI) the flash speaks. The open-source tool
# iceprog drives it. It is powered FROM THE CABLE ALONE ("bus powered", FT page 43, figure 6.1): 5 V on VREGIN, and the
# chip's own regulator then makes 3.3 V on VCCD (here +3V3_FT) for its VCCIO, VPHY and VPLL pins, and 1.8 V on VCORE
# and VCCA, which only want a capacitor (FT page 10). So with no cable the chip has no power at all and draws nothing
# from the battery. Capacitor and bead values are figure 6.1's; its optional 4.7 uF on VPHY and VPLL ("N.F.") are left out.
#   No memory chip (EEPROM) is fitted. Without one the chip starts as a serial port and iceprog switches it to the
# SPI mode ("MPSSE") by a command (FT pages 39 and 47). EEDATA gets a pull-up so that it reads as an empty memory
# (no reference, design decision). REF: 12 kohm, 1 %, to ground (page 10). TEST to ground (page 10). RESET# pulled up
# (figure 6.1). The centre pad is grounded (page 49, note 4). The pins left open rest as inputs with a pull-up inside
# the chip (page 9, notes * and **; ACBUS7 with a pull-down, note ***).
#   WHICH PIN DOES WHAT is fixed by iceprog (ICEPROG, iceprog.c lines 96 to 118) and by the chip's SPI mode (FT page 9,
# column "MPSSE"): ADBUS0 clock out, ADBUS1 data out, ADBUS2 data in, ADBUS4 the flash's chip select, ADBUS6 reads
# CDONE, ADBUS7 holds the FPGA in reset. iceprog only ever pulls ADBUS4 and ADBUS7 LOW or lets go of them.
ft = {"VREGIN": "+5V_USB", "VCCD": "+3V3_FT", "VCCIO": "+3V3_FT", "VPHY": "FT_VPHY", "VPLL": "FT_VPLL", "VCORE": "FT_VCORE", "VCCA": "FT_VCCA",
      "GND": "GND", "AGND": "GND", "TEST": "GND", "REF": "FT_REF", "RESET#": "FT_RESET", "DP": "USB_DP", "DM": "USB_DM",
      "OSCI": "CLK12_USB", "OSCO": None, "EEDATA": "FT_EEDATA", "EECLK": None, "EECS": None,
      "ADBUS0": "FT_SCK", "ADBUS1": "FT_MOSI", "ADBUS2": "FT_MISO", "ADBUS3": None, "ADBUS4": "FT_CS", "ADBUS5": None,
      "ADBUS6": "FT_CDONE", "ADBUS7": "FT_CRESET", **{f"ACBUS{i}": None for i in range(10)}}
part("usb", "U", "channel:FT232HQ", "FT232HQ", FP["ft"], by_name=ft, datasheet=DS["FT232H"], note="USB bridge")
C("usb", "4.7u 10V", "+5V_USB", "GND", FP["C0805"], note="bridge VREGIN, 4.7u")
C("usb", "100n", "+5V_USB", "GND", note="bridge VREGIN, 100n")
C("usb", "4.7u 10V", "+3V3_FT", "GND", FP["C0805"], note="bridge VCCD, 4.7u")
C("usb", "100n", "+3V3_FT", "GND", note="bridge VCCD, 100n")
for pin in (12, 24, 46):
    C("usb", "100n", "+3V3_FT", "GND", note=f"bridge pin {pin} (VCCIO), 100n")
part("usb", "FB", "Device:FerriteBead", "600R 0.5A", FP["bead"], by_number={"1": "+3V3_FT", "2": "FT_VPHY"}, note="ferrite bead, bridge VPHY")
C("usb", "100n", "FT_VPHY", "GND", note="bridge VPHY, 100n")
part("usb", "FB", "Device:FerriteBead", "600R 0.5A", FP["bead"], by_number={"1": "+3V3_FT", "2": "FT_VPLL"}, note="ferrite bead, bridge VPLL")
C("usb", "100n", "FT_VPLL", "GND", note="bridge VPLL, 100n")
C("usb", "100n", "FT_VCORE", "GND", note="bridge VCORE, 100n")
C("usb", "100n", "FT_VCCA", "GND", note="bridge VCCA, 100n")
R("usb", "12k 1%", "FT_REF", "GND", note="bridge current reference")
R("usb", "10k", "+3V3_FT", "FT_RESET", note="pull-up: bridge reset")
R("usb", "10k", "+3V3_FT", "FT_EEDATA", note="pull-up: bridge reads an empty memory")
# The bridge's clock: 12 MHz within 30 parts per million, from a crystal or from an oscillator on OSCI with OSCO left
# open (FT page 46). The FPGA's oscillator is a 50 ppm part on another rail, so the bridge has its own: the same ECS
# part in its 20 ppm grade ("D" in the part number, datasheet page 1), on the USB regulator's 3.3 V.
part("usb", "Y", "channel:ECS-2520MV", "ECS-2520MV-120-DN 12MHz", FP["osc"], datasheet=DS["ECS-2520MV"], note="12 MHz oscillator, bridge",
     by_name={"Vdd": "+3V3_USB", "Tri-state": "+3V3_USB", "Gnd": "GND", "Output": "CLK12_USB"})
C("usb", "100n", "+3V3_USB", "GND", note="bridge oscillator decoupling")

# BETWEEN THE BRIDGE AND THE FLASH: a resistor in each of the six lines. Three reasons.
#   1. On battery power the bridge has no supply, while the FPGA drives the flash's lines at every start. FTDI says its
#      pins tolerate 5 V (FT pages 40 and 41) but not what they do with no supply: NOT VERIFIED. The resistor limits
#      whatever flows to 3.3 mA.
#   2. Before iceprog has taken hold of it, the bridge is a serial port and DRIVES ADBUS0, 2 and 4 (FT page 11). If the
#      FPGA loads from the flash meanwhile, the FPGA (or the flash, on the data-in line) must win: it does, against 1 or
#      2.2 kohm.
#   3. The other way round, when iceprog pulls the chip select low through 1 kohm against the 10 kohm pull-up, the
#      flash sees 3.3 V x 1 / 11 = 0.30 V, plus up to 128 uA x 0.91 kohm = 0.12 V from the FPGA pin's own pull-up:
#      0.42 V, under the 0.99 V the flash reads as low (W25Q32JV rev. I page 61: 0.3 x VCC). usbpower.py checks this sum.
# The values are a design decision. 1 kohm with about 20 pF of pins and track is 20 ns, against iceprog's 167 ns clock.
for ft_net, net, value, why in (("FT_SCK", "FLASH_SCK", "1k", "clock"), ("FT_MOSI", "FLASH_DI", "1k", "data to the flash"),
                                ("FT_MISO", "FLASH_DO", "2.2k", "data from the flash"), ("FT_CS", "FLASH_CS", "1k", "flash chip select"),
                                ("FT_CDONE", "CDONE", "1k", "FPGA loaded"), ("FT_CRESET", "CRESET_B", "1k", "FPGA reset")):
    R("usb", value, ft_net, net, note=f"bridge to flash: {why}")

# POWER FROM THE CABLE. A second TLV733P, the 3.3 V one, makes +3V3_USB from the cable's 5 V (LDO page 1: 300 mA,
# input to 5.5 V). TI's TPS2116 then chooses which supply feeds the board's 3.3 V rail: the cable's (VIN1) when it is
# there, else the gate driver's regulator (VIN2). It is wired in the datasheet's "priority" way (MUX pages 10 and 12):
# MODE joined to VIN1, and PR1 fed from VIN1 through a divider. PR1 above 1 V (0.92 to 1.08 V, page 6) selects VIN1.
# With 18 kohm over 10 kohm that is +3V3_USB above 2.8 V (2.58 to 3.02 V). With no cable MODE and PR1 are both low and
# the chip passes on the higher input (page 12), which is the regulator's.
#   Whichever input is not in use is cut off from the rail: the chip blocks current flowing back (page 11). That is
# what stops the cable's 3.3 V from reaching the dead regulator, and the battery's from reaching the cable.
#   ST (an open-drain "which input" output) is left open: no reference, design decision. 1 uF at the input, 4.7 uF at the
# output (page 16 asks for 1 uF at an input; the output value is ours).
part("usb", "U", "channel:TLV73333P", "TLV73333PDBVR", FP["sot5"], datasheet=DS["TLV733P"], note="3.3 V regulator, from USB",
     by_name={"IN": "+5V_USB", "EN": "+5V_USB", "GND": "GND", "OUT": "+3V3_USB", "NC": None})
C("usb", "1u", "+5V_USB", "GND", note="USB regulator, input capacitor")
C("usb", "1u", "+3V3_USB", "GND", note="USB regulator, output capacitor")
part("usb", "U", "channel:TPS2116", "TPS2116DRLR", FP["mux"], datasheet=DS["TPS2116"], note="supply switch-over",
     by_name={"VIN1": "+3V3_USB", "MODE": "+3V3_USB", "PR1": "MUX_PR1", "VIN2": "+3V3_BUCK", "VOUT": "+3V3", "GND": "GND", "ST": None})
R("usb", "18k", "+3V3_USB", "MUX_PR1", note="switch-over threshold, upper")
R("usb", "10k", "MUX_PR1", "GND", note="switch-over threshold, lower")
C("usb", "1u", "+3V3_USB", "GND", note="switch-over, input capacitor")
C("usb", "4.7u 10V", "+3V3", "GND", FP["C0805"], note="switch-over, output capacitor")

# THE LOCK-OUT: no motor while a cable is plugged in. The cable's 5 V, through 10 kohm and with 47 kohm to ground, is
# USB_SENSE: 4.1 V with a cable (3.6 V if the cable only brings 4.4 V), 0 V without. A second SN74LVC1G14 inverter turns
# that into USB_ABSENT, which the last enable gate needs HIGH (the FPGA block above). The inverter's input may be at up
# to 5.5 V whatever its own supply (SCES218AA pages 1 and 6), and it reads HIGH above 1.87 V at a 3 V supply and above
# 3.33 V at 5.5 V (page 7; about 2.1 V at ours, by a straight line between the two). 100 nF keeps a bouncing plug
# from chattering (8.2 kohm x 100 nF = 0.8 ms). The values are a design decision. failsafe.py checks the levels.
R("usb", "10k", "+5V_USB", "USB_SENSE", note="USB present, upper")
R("usb", "47k", "USB_SENSE", "GND", note="USB present, lower")
C("usb", "100n", "USB_SENSE", "GND", note="USB present, filter")
part("usb", "U", "channel:SN74LVC1G14", "SN74LVC1G14DBVR", FP["sot5"], datasheet=DS["SN74LVC1G14"], note="USB lock-out, Schmitt inverter",
     by_name={"A": "USB_SENSE", "Y": "USB_ABSENT", "VCC": "+3V3", "GND": "GND", "N.C.": None})
C("usb", "100n", "+3V3", "GND", note="USB lock-out inverter decoupling")
