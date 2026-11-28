"""The prototype channel, as a list of parts and the net on every pin.

One "channel" is everything one motor needs: three half-bridges, a gate
driver, current and voltage sensing, and the isolated link to the FPGA.

This file is the single description of the circuit. schematic.py draws it
as a KiCad schematic, and checks that the netlist KiCad exports from that
schematic says the same thing as this file.

Naming: nets on the FPGA's side of the isolation barrier end in _F.
Everything else is on the power side, whose ground is GND.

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
# FIVE are drawn: that is how many fit on the 154 x 50 mm board (layout.py, BULK_SPOTS; check.py records the shortfall).
# 80 V against the 75 V braking ceiling is the owner's open decision: ../decisions.md, entry 23.
# The UP (standard) version, with the project's own footprint from Panasonic's land drawing (footprints.py). Until
# 2026-11-27 this was the UV ("vibration-proof", made on request) on KiCad's generic 10 mm footprint.
BULK_CAPS = 5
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
R("driver", "10k", "EN", "GND", note="pull-down: off unless told otherwise")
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
R("driver", "1", "BUCK_L", "+3V3", note="ripple resistor: the regulator needs ripple to work, the 3.3 V rail does not want it")
C("driver", "22u 6.3V", "+3V3", "GND", FP["C1210"], note="COUT")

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
adc = {"AVDD": "+3V3", "DVDD": "+3V3", "GND": "GND", "PAD": "GND", "SCLK": "SCLK", "SDI": "MOSI", "SDO": "MISO"}
part("sense", "U", "channel:ADS7038", "ADS7038", FP["adc"], datasheet=DS["ADS7038"], note="converter 1: currents and voltages",
     by_name={**adc, "DECAP": "ADC1_DECAP", "CS": "CS_ADC", "AIN0": "CURR_A", "AIN1": "CURR_B", "AIN2": "CURR_C",
              "AIN3": "SENS_A", "AIN4": "SENS_B", "AIN5": "SENS_C", "AIN6": "VBUS_SENSE", "AIN7": "TEMP_FET"})
part("sense", "U", "channel:ADS7038", "ADS7038", FP["adc"], datasheet=DS["ADS7038"], note="converter 2: motor temperature, force, spares",
     by_name={**adc, "DECAP": "ADC2_DECAP", "CS": "CS_ADC2", "AIN0": "TEMP_MOTOR", "AIN1": "FORCE", "AIN2": "GND", "AIN3": "GND",
              "AIN4": "GND", "AIN5": "GND", "AIN6": "GND", "AIN7": "GND"})
# The datasheet asks for 1 uF on each of AVDD, DVDD and DECAP (page 3).
for i in (1, 2):
    C("sense", "1u", f"ADC{i}_DECAP", "GND", note=f"DECAP capacitor, converter {i}")
    C("sense", "1u", "+3V3", "GND", note=f"AVDD capacitor, converter {i}")
    C("sense", "1u", "+3V3", "GND", note=f"DVDD capacitor, converter {i}")

# ---------------------------------------------------------------- isolation
# Three isolator chips carry every signal between the FPGA and the power side.
# What each output does when the FPGA is unpowered or unplugged is chosen by the part's suffix
# (TI SLLSER1H, table 7-1 on page 28 and table 7-2 on page 29):
#   with an F (ISO7760F, ISO7761F)  the output goes LOW.  Right for the six switch commands and for enable,
#                                    where low means "off": a missing FPGA means every MOSFET off.
#   without an F (ISO7761)          the output goes HIGH. Right for the three chip selects. A chip select tells
#                                    one chip on the shared data wires "it is your turn", and it is active LOW:
#                                    low means selected. Held low together, both converters would drive the one
#                                    MISO wire at once. Held high, every chip lets go of it.
# So the three chip selects share the one isolator without the F. It has the same pins and the same package as
# the F version (the same figure 4-2 on page 4 covers both), so nothing else changes. See ../decisions.md, 19.
# check.py (through failsafe.py) derives each of these idle states from this file and fails if one is wrong.
TO_POWER = [("INH_A", "PWM_AH_F"), ("INL_A", "PWM_AL_F"), ("INH_B", "PWM_BH_F"), ("INL_B", "PWM_BL_F"), ("INH_C", "PWM_CH_F"), ("INL_C", "PWM_CL_F"),
            ("EN", "EN_F"), ("CURR_FILTER", "CURR_FILTER_F"), ("PHASE_FILTER", "PHASE_FILTER_F"), ("MOSI", "MOSI_F"), ("SCLK", "SCLK_F"),
            ("CS_DRV", "CS_DRV_F"), ("CS_ADC", "CS_ADC_F"), ("CS_ADC2", "CS_ADC2_F"), (None, "GND_F"), (None, "GND_F")]
# The one channel each ISO7761 carries the other way. The fault line goes through an F part: with the power
# side dead the FPGA reads it LOW, which means "fault". The data line goes through the part without the F:
# with the power side dead the FPGA reads HIGH, the same as the line's resting level.
TO_FPGA = [("MISO", "MISO_F"), ("nFAULT", "nFAULT_F")]


def isolator(name, forward, backward, note):
    letters = "ABCDEF"
    nets = {"Vcc1": "+3V3_F", "GND1": "GND_F", "Vcc2": "+3V3", "GND2": "GND"}
    for i, (power_side, fpga_side) in enumerate(forward):
        nets[f"IN{letters[i]}"], nets[f"OUT{letters[i]}"] = fpga_side, power_side
    for j, (power_side, fpga_side) in enumerate(backward):
        k = len(forward) + j
        nets[f"IN{letters[k]}"], nets[f"OUT{letters[k]}"] = power_side, fpga_side
    part("isolation", "U", f"Isolator:{name}", name, FP["iso"], by_name=nets, datasheet=DS["ISO776x"], note=note)
    C("isolation", "100n", "+3V3_F", "GND_F", note="decoupling, FPGA side")
    C("isolation", "100n", "+3V3", "GND", note="decoupling, power side")


isolator("ISO7760FDW", TO_POWER[0:6], [], "the six switch commands")
isolator("ISO7761FDW", TO_POWER[6:11], TO_FPGA[1:2], "enable, clock, data in, filter controls, fault")
isolator("ISO7761DW", TO_POWER[11:16], TO_FPGA[0:1], "the three chip selects (rest HIGH: no F), data out")
for _, fpga_side in TO_POWER[0:7]:
    R("isolation", "10k", fpga_side, "GND_F", note="pull-down: off while the FPGA is not driving")
HEADER = ["+3V3_F", "GND_F", "PWM_AH_F", "PWM_AL_F", "PWM_BH_F", "PWM_BL_F", "PWM_CH_F", "PWM_CL_F", "EN_F", "nFAULT_F",
          "SCLK_F", "MOSI_F", "MISO_F", "CS_DRV_F", "CS_ADC_F", "CS_ADC2_F", "PHASE_FILTER_F", "CURR_FILTER_F", "GND_F", "GND_F"]
part("isolation", "J", "Connector_Generic:Conn_02x10_Odd_Even", "TO FPGA", FP["hdr20"], by_number={str(i + 1): n for i, n in enumerate(HEADER)})

# The bulk capacitors added after lesson 09 (see the power group above). Last, so that no other part is renamed.
for i in range(2, BULK_CAPS):
    bulk(f"bulk capacitor {i + 1}, added after lesson 09")

# Nets ERC cannot see a driver for: they come in through a connector, or out of a pin whose type we left neutral.
POWER_FLAGS = ["VBUS", "GND", "+3V3", "+3V3_F", "GND_F"]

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
