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
    "IPB027N10N5": "https://datasheet.lcsc.com/datasheet/pdf/c508b8502cc256d8f6933b47a876bc88.pdf",   # LCSC's copy of Infineon Rev. 2.4
    "IPB020N10N5LF": "https://datasheet.lcsc.com/datasheet/pdf/0e25fb57e01d9b7a489dd0d81670d406.pdf",  # LCSC's copy of Infineon Rev. 2.1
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
    # added with the full-feature blocks, 2026-11-29 (../datasheet-log.md, "The full-feature blocks")
    "ECP5": "https://www.latticesemi.com/view_document?document_id=50461",
    "TPS4811": "https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf", "LM5164": "https://www.ti.com/lit/ds/symlink/lm5164.pdf",
    "TPS62933": "https://www.ti.com/lit/ds/symlink/tps62933.pdf", "TLV62569": "https://www.ti.com/lit/ds/symlink/tlv62569.pdf",
    "TPS2553": "https://www.ti.com/lit/ds/symlink/tps2553.pdf", "AM26LV32E": "https://www.ti.com/lit/ds/symlink/am26lv32e.pdf",
    "AM26LV31E": "https://www.ti.com/lit/ds/symlink/am26lv31e.pdf", "ADS1220": "https://www.ti.com/lit/ds/symlink/ads1220.pdf",
    "ESD2CAN24": "https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf", "LM339LV": "https://www.ti.com/lit/ds/symlink/lm339lv.pdf",
    "SN74LVC1G74": "https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf", "SN74LVC1G08": "https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf",
    "SN74LVC1G32": "https://www.ti.com/lit/ds/symlink/sn74lvc1g32.pdf", "UCC27524": "https://www.ti.com/lit/ds/symlink/ucc27524.pdf",
    "CSD19538Q3A": "https://www.ti.com/lit/ds/symlink/csd19538q3a.pdf",
    "24AA025E48": "https://ww1.microchip.com/downloads/aemDocuments/documents/MPD/ProductDocuments/DataSheets/2-Kbit-I2C-Serial-EEPROMs-+EUI-48-or-EUI-64-Node-20002124.pdf",
    "ICM-42688-P": "https://invensense.tdk.com/products/motion-tracking/6-axis/icm-42688-p/",
    "456SDE": "https://www.littelfuse.com/assetdocs/littelfuse-nano2-fuse-456sde-series-datasheet?assetguid=a4746110-f339-4e5a-85ce-ce23fbd88349",
    "SMBJ": "https://www.littelfuse.com/assetdocs/tvs-diodes-smbj-series-datasheet?assetguid=ba555e99-a12d-4f72-a0b6-86b06c67171e",
    "SRN8040TA": "https://www.bourns.com/docs/product-datasheets/srn8040ta.pdf", "SRP7028A": "https://www.bourns.com/docs/product-datasheets/srp7028a.pdf",
    "SRP4020TA": "https://www.bourns.com/docs/product-datasheets/srp4020ta.pdf",
    # added with the audit fixes, 2026-12-06 (../datasheet-log.md, "The audit fixes"). Nexperia's site refuses plain downloads:
    # both were fetched through headless Firefox (the owner's go-ahead of 2026-11-29).
    "BAS16": "https://assets.nexperia.com/documents/data-sheet/BAS16_SER.pdf",
    "BZX84": "https://assets.nexperia.com/documents/data-sheet/BZX84_SER.pdf",
}
FP = {
    "R": "Resistor_SMD:R_0603_1608Metric", "C": "Capacitor_SMD:C_0603_1608Metric", "C0805": "Capacitor_SMD:C_0805_2012Metric",
    "C1210": "Capacitor_SMD:C_1210_3225Metric", "bulk": "channel:Panasonic_G16_CP_Elec_10x16.5", "shunt": "channel:Shunt_Bourns_CSS2H-2512_Kelvin",
    # These two are the project's own, in channel.pretty/, written by footprints.py from TI's land patterns. KiCad's nearest
    # (TDSON-8-1 and QFN-48-1EP_7x7mm_P0.5mm_EP5.15x5.15mm_ThermalVias) were drawn for other makers' packages and did not fit.
    "amp": "channel:TI_PW0008A_TSSOP-8_4.4x3mm_P0.65mm",
    "fet": "channel:Infineon_PG-TO263-3_D2PAK", "drv": "channel:QFN-48-1EP_7x7mm_P0.5mm_EP4.6x4.975mm_TI_RGZ0048L",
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
    # The full-feature blocks (2026-11-29). The project's own (footprints.py) where KiCad's differed from the maker's land
    # pattern; KiCad's where it matched or nearly so (the difference is in landpatterns.md, section 11).
    "bga": "channel:Lattice_caBGA-256_14x14mm_P0.8mm_Pad0.36mm_NSMD", "c0402": "Capacitor_SMD:C_0402_1005Metric", "C0603": "Capacitor_SMD:C_0603_1608Metric",
    "dgx": "channel:TI_DGX0019A_VSSOP-19_3x5.1mm_P0.5mm", "dda": "Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm",
    "ddc": "channel:TI_DDC0006A_SOT-23-6_Thin", "pw16": "channel:TI_PW0016A_TSSOP-16_4.4x5mm_P0.65mm", "pw14": "channel:TI_PW0014A_TSSOP-14_4.4x5mm_P0.65mm",
    "dbz": "channel:TI_DBZ0003A_SOT-23-3", "ot6": "channel:Microchip_OT_SOT-23-6", "dnh": "channel:TI_DNH0008A_SON-8_3.3x3.3mm_P0.65mm",
    "lga14": "channel:TDK_LGA-14_3x2.5mm_P0.5mm", "fuse": "channel:Littelfuse_456SDE_NANO2", "smb": "Diode_SMD:D_SMB",
    "srp7028": "Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm", "srp4020": "channel:L_Bourns_SRP4020TA_4.45x4.06mm",
    "jumper": "Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm", "xh3": "Connector_JST:JST_XH_S3B-XH-SM4-TB_1x03-1MP_P2.50mm_Horizontal",
    "gh4": "Connector_JST:JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical", "gh6": "Connector_JST:JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical",
    "gh10": "Connector_JST:JST_GH_BM10B-GHS-TBT_1x10-1MP_P1.25mm_Vertical",
    # The audit fixes (2026-12-06). The two small diodes are in SOT-23 (Nexperia's SOT23, JEDEC TO-236AB): the same outline
    # as TI's DBZ, so they stand on the footprint drawn for the CAN protection part. NOT COMPARED with Nexperia's own land
    # drawing (landpatterns.md, 12). The mounting holes, alignment marks and test points are KiCad's.
    "sot23": "channel:TI_DBZ0003A_SOT-23-3", "gh5": "Connector_JST:JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.25mm_Vertical",
    "hole": "MountingHole:MountingHole_3.2mm_M3", "fiducial": "Fiducial:Fiducial_1mm_Mask2mm", "tp": "TestPoint:TestPoint_Pad_D1.0mm",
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
                # the full-feature blocks. Regulators' switch pins are passive: their output nets get a power flag instead.
                "LFE5U-25F-BG256": {"INITN": "od", "DONE": "od"}, "TPS48111": {"SRC": "passive", "BST": "passive", "PU": "passive", "PD": "passive", "G": "passive",
                                                         "FLT_I": "od", "FLT_T": "od", "IMON": "passive", "IWRN": "passive", "TMR": "passive", "ISCP": "passive", "DIODE": "passive"},
                "LM5164": {"SW": "passive", "BST": "passive", "RON": "passive", "PGOOD": "od"}, "TPS62933": {"SW": "passive", "BST": "passive", "SS": "passive", "RT": "passive"},
                "TLV62569": {"SW": "passive", "PG": "od"}, "TPS2553": {"OUT": "pwrout", "FAULT": "od", "ILIM": "passive"},
                "AM26LV32E": {}, "AM26LV31E": {}, "ADS1220": {"DOUT/DRDY_N": "tri"}, "ESD2CAN24": {}, "LM339LV": {f"OUT{i}": "od" for i in range(1, 5)},
                "SN74LVC1G74": {}, "SN74LVC1G08": {}, "SN74LVC1G32": {}, "UCC27524": {}, "CSD19538Q3A": {}, "24AA025E48": {"SDA": "od"},
                "ICM-42688-P": {"INT1_INT": "od", "INT2_FSYNC_CLKIN": "od"},
                "BAS16": {}, "BZX84": {},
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
for name, net in (("BUS +", "BATT_P"), ("BUS -", "BATT_N"), ("MOTOR A", "MOT_A"), ("MOTOR B", "MOT_B"), ("MOTOR C", "MOT_C")):
    part("power", "J", "Connector_Generic:Conn_01x01", name, FP["wire"], by_number={"1": net}, note=name)
for p in PHASES:
    # Infineon IPB027N10N5 in a D2PAK (PG-TO263-3), the owner's choice of 2026-11-30 (../decisions.md, 34), for price
    # and stock: 2.7 mohm at most and 0.6 C/W junction to case (IFX p4, p3). From 2026-11-27 to 11-30 it was TI's
    # CSD19536KTT (decisions.md, 29). KiCad's generic symbol numbers the pins G 1, D 2, S 3, as Infineon's pin-out (IFX p1).
    fet = dict(lib_id="Transistor_FET:Q_NMOS_GDS", value="IPB027N10N5", footprint=FP["fet"], datasheet=DS["IPB027N10N5"])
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
    "SW": None, "VCC": "BUCK_VCC", "BST": None, "RCL": "GND", "RT/SD": "GND", "FB": "GND",
}
for p in PHASES:
    # The driver's own current amplifiers are not used (the INA240s above replace them). Its datasheet says what to
    # do then: "If the current shunt amplifier is unused, tie the SP pins to the common ground point of the external
    # half-bridges" (SLVSDY6A, section 8.3.1.4.4, page 38). SPx is also where the low-side gate's current returns
    # and the low-side VDS monitor's reference (same section), so ground is where the low-side sources are anyway.
    # SNx to ground too: no reference, design decision (the datasheet says nothing about SNx when unused; grounded,
    # the unused amplifier sees zero across its inputs). SOx is left open.
    drv.update({f"GH{p}": f"GH_{p}", f"SH{p}": f"PH_{p}", f"GL{p}": f"GL_{p}", f"SP{p}": "GND", f"SN{p}": "GND",
                f"SO{p}": None, f"INH{p}": f"DRV_INH_{p}", f"INL{p}": f"DRV_INL_{p}"})   # DRV_INx: the FPGA's INx after the trip gates (end of this file)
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
# THE REGULATOR INSIDE THE GATE DRIVER IS NOT USED since 2026-11-29: the supplies block (end of this file) makes 3.3 V for
# the whole board. Taking RT/SD to ground shuts it down (SLVSDY6A page 49, section 8.3.5.2.5 and figure 53); it then still
# draws 110 uA typical, 176 uA at most, from VIN (page 17). The datasheet says nothing about the other pins of an unused
# regulator: FB and RCL go to ground (both rated 0 to 7 V, page 10), VIN keeps its capacitor, and VCC keeps the 0.47 uF
# that protects it when VIN steps (page 48). SW and BST are left open: NOT VERIFIED, no reference.
# Until then its 3.3 V output had been studied in sim/07_buck_regulator, which now checks a frozen copy of that circuit.
C("driver", "2.2u 100V X7R", "VBUS", "GND", FP["C1210"], note="CIN")
C("driver", "470n 16V", "BUCK_VCC", "GND", note="CVCC")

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
    # 82.4 kohm over 3.3 kohm since 2026-12-06 (56 kohm until then, as the VESC): the converter's 3.3 V is then 85.7 V on the
    # wire, above the 80 V the bus parts are rated for; with 56 kohm it was 59.3 V and anything above read as full scale
    # (audit 1.6). The upper resistor is two 41.2 kohm in series (the second is added at the end of this file, to keep
    # every part's name): a 0603 resistor may have 75 V across it (Vishay doc 20035 p2; ../bom.md, problem 5), and each
    # now sees 38.5 V at 80 V.
    R("sense", "41.2k", f"MOT_{p}", f"SENS_MID_{p}", note="phase voltage divider, upper")
    R("sense", "3.3k", f"SENS_{p}", "GND", note="phase voltage divider, lower")
    C("sense", "100n", f"SENS_{p}", f"PF_{p}", note="phase filter capacitor, switched")
    part("sense", "U", by_number={"1": f"PF_{p}", "2": "GND", "4": "PHASE_FILTER", "5": "+3V3", "3": "GND"}, note=f"phase filter switch {p}", **SWITCH)
    C("sense", "100n", "+3V3", "GND", note="decoupling")
R("sense", "41.2k", "VBUS", "VBUS_SENSE_MID", note="bus voltage divider, upper")       # two 41.2 kohm in series, as the phases'; the second is at the end of this file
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
# (Their connectors were two pin headers until 2026-11-29. The motor's thermistor now comes in on the Hall sensor
# connector, and the 0 to 3.3 V input on the force sensor connector: both in the sensors block at the end of this file.)
R("sense", "1k", "FORCE_IN", "FORCE", note="input protection, force sensor")
C("sense", "100n", "FORCE", "GND", note="filter")
# The two converters sample TOGETHER (the owner, 2026-11-28; ../decisions.md, 4). A converter takes its sample when its
# chip select rises (SBAS979C pages 3 and 25), so the two share one chip-select wire, CS_ADC, and each has its own
# data-out wire. Each input number then holds a pair that is sampled at the same instant: phase A and phase B currents
# on input 0, phase C's current (the cross-check) with the bus voltage on input 1, and so on. They also share the
# clock and the data-in wire, so both always get the same command.
# AVDD is also the converter's reference (SBAS979C p3). Since 2026-12-06 it is +3V3_ADC: the 3.3 V rail through 2.2 ohm,
# with the two 1 uF AVDD capacitors behind it (the resistor is at the end of this file; audit 1.7). DVDD stays on +3V3:
# it sets the levels of the lines to the FPGA.
adc = {"AVDD": "+3V3_ADC", "DVDD": "+3V3", "GND": "GND", "PAD": "GND", "SCLK": "SCLK", "SDI": "MOSI", "CS": "CS_ADC"}
part("sense", "U", "channel:ADS7038", "ADS7038", FP["adc"], datasheet=DS["ADS7038"], note="converter 1: currents and voltages",
     by_name={**adc, "DECAP": "ADC1_DECAP", "SDO": "MISO", "AIN0": "CURR_A", "AIN1": "CURR_C", "AIN2": "SENS_A", "AIN3": "SENS_C",
              "AIN4": "TEMP_FET", "AIN5": "IMON", "AIN6": "GND", "AIN7": "GND"})   # AIN5: the battery current, since 2026-11-29
part("sense", "U", "channel:ADS7038", "ADS7038", FP["adc"], datasheet=DS["ADS7038"], note="converter 2: motor temperature, force, spares",
     by_name={**adc, "DECAP": "ADC2_DECAP", "SDO": "MISO2", "AIN0": "CURR_B", "AIN1": "VBUS_SENSE", "AIN2": "SENS_B", "AIN3": "TEMP_MOTOR",
              "AIN4": "FORCE", "AIN5": "GND", "AIN6": "GND", "AIN7": "GND"})
# The datasheet asks for 1 uF on each of AVDD, DVDD and DECAP (page 3).
for i in (1, 2):
    C("sense", "1u", f"ADC{i}_DECAP", "GND", note=f"DECAP capacitor, converter {i}")
    C("sense", "1u", "+3V3_ADC", "GND", note=f"AVDD capacitor, converter {i}")
    C("sense", "1u", "+3V3", "GND", note=f"DVDD capacitor, converter {i}")

# ---------------------------------------------------------------- the FPGA, on the battery side
# Until 2026-11-28 this board had no logic of its own: twenty wires and three isolators led to an FPGA elsewhere.
# The owner then chose to put an FPGA on each channel, on the battery side (../decisions.md, 30; fpga-plan.md). It
# makes the switch timing, reads the converters, runs the current loop and the protection, and speaks CAN FD. Only
# the CAN bus and the stop line cross the isolation barrier now.
# On 2026-11-29 the owner asked for more logic ("we need more luts"): the iCE40UP5K (5,280 LUTs) gave way to a Lattice
# ECP5, which the open tools in Ubuntu's archive (yosys, nextpnr-ecp5, prjtrellis) build for (../decisions.md, 33).
# Short names for the documents cited below (PDF pages; all listed in ../datasheet-log.md, "The full-feature blocks"):
#   DS = Lattice FPGA-DS-02012 v3.4 (data sheet)        HC = FPGA-TN-02038 v2.1 (hardware checklist)
#   CFG = FPGA-TN-02039 v2.6 (sysCONFIG)                 PIN = "ECP5U-25 Pinout" FPGA-SC-02033 rev 2.0 (pins/LFE5U-25F-BG256*.csv)
#   MIG = "ECP5U caBGA 256 Migration" rev 2.0           CLK = FPGA-TN-02200 v1.4 (sysCLOCK)
#
# WHICH PART. LFE5U-45F-6BG256C: 44k LUTs, 72 multipliers, 108 RAM blocks, 4 PLLs (DS p12). The -25F (24k LUTs, 28
# multipliers) sits on the same 256-ball footprint with the same power, configuration and JTAG balls (MIG, compared
# ball by ball): it is the cheaper choice if the design stays small. The -85F is not made in this package (DS p12, p100).
# The symbol is drawn from the -25F's pin table; the -45F differs only in its pads' internal names and in eight balls
# that gain a PLL input (A2, B1, B2, B3, B14, B15, A15, B16), which change nothing on this board.
#
# SUPPLIES (DS p51 table 3.2): VCC, the core, 1.045 to 1.155 V; VCCAUX 2.375 to 2.625 V; every VCCIO bank here at 3.3 V,
# on the board's +3V3. They come up IN THIS ORDER: 3.3 V first, then 1.1 V and 2.5 V, which are switched on by the
# 3.3 V regulator's "power good" (the supplies block below). The reason: in master SPI mode VCCIO8 must be above the
# flash's input-high level before VCC or VCCAUX reaches its power-on-reset level (DS p52, section 3.5), and the I/O
# supplies should come up before or with the core (HC p13). The iCE40 wanted the opposite order.
#
# HOT SOCKETING (DS p52 section 3.6, p53 table 3.5): while VCC is below its reset level and VCCIO is up, the left and
# right banks (2, 3, 6, 7) offer a low-impedance path between the two pins of a pair, up to 33 mA. The top and bottom
# banks (0, 1, 8) are rated for it. So EVERY FPGA INPUT THAT ANOTHER CHIP DRIVES IS IN BANK 0, 1 OR 8; the left and
# right banks carry only the FPGA's own outputs, whose other ends are resistors or chip inputs. check.py tests this rule.
FPGA_BALLS = {
    # The package sits on the board TURNED HALF WAY ROUND (layout.py): row A is at the bottom, facing the connectors, and
    # column 1 at the right. Only the outer three rings of balls carry signals, so that every one can leave the package
    # (layout.py, bga_fan_out): the outer two on the front between the balls, the third through a via.
    # BANKS 0 AND 1 (rows A, B and C, at the bottom): every input another chip drives, and the clock.
    "A15": "nFAULT", "A14": "MISO", "A13": "MISO2", "A12": "TRIP", "A11": "OV_HW", "A10": "PWR_FLT_I", "A9": "PWR_FLT_T", "A8": "BTN_N",
    "A7": "CLK12", "A6": "S_MISO", "A5": "LOAD_DRDY", "A4": "IMU_INT1", "A3": "IMU_INT2", "A2": "ID_SDA",
    "B14": "SENS_FAULT_N", "B13": "USB_ABSENT", "B12": "HALL_A_N", "B11": "HALL_B_N", "B10": "HALL_C_N", "B9": "LIM1", "B8": "LIM2",
    "B7": "ENC1_A", "B6": "ENC1_B", "B5": "ENC1_Z", "B4": "ENC2_A", "B3": "ENC2_B",
    "C7": "ENC2_Z", "C6": "CAN_RX_R", "C5": "RUN_R", "C4": "LOGIC_LOST_R",
    # S_MOSI is an output, but the motion sensor's pin on it may drive in its 3-wire or I2C modes (ICM-42688-P p20): so bank 1 too
    "C8": "S_MOSI",
    # COLUMN 16 (banks 2 and 3, on the left as placed), outputs only: towards the gate driver and the converters
    "R16": "INH_A", "P16": "INL_A", "N16": "INH_B", "M16": "INL_B", "L16": "INH_C", "K16": "INL_C", "J16": "FPGA_EN", "G16": "CS_DRV",
    "F16": "SCLK", "E16": "MOSI", "D16": "CS_ADC", "C16": "CURR_FILTER", "B16": "PHASE_FILTER",
    # column 15, outputs only: the watchdog, and the brakes' and the trip's controls, which lie below and to the left
    "C15": "WDT_KICK", "E15": "CHOP_FPGA", "F15": "BRAKE_PWM", "G15": "TRIP_RESET",
    # COLUMNS 1 AND 2 (banks 7 and 6, on the right as placed), outputs only: CAN, the lights, power and supply control, the
    # encoders' clocks, the sensors' bus; and nine of the sixteen expansion pins (each through 1 kohm: see the header)
    "R1": "CAN_TX", "P1": "LED_RUN", "N1": "LED_FAULT", "M1": "LED_LINK", "L1": "POWER_HOLD", "K1": "SENS_5V_SEL", "J1": "SENS_ON",
    "G1": "ENC1_CLK", "F1": "ENC2_CLK", "E1": "S_SCLK", "C1": "CS_LOAD", "B1": "CS_IMU", "C2": "ID_SCL",
    **{b: f"X{i}" for i, b in enumerate(("E2", "F2", "G2", "H2", "J2", "K2", "L2", "M2", "P2", "T2", "T3", "T4", "T13", "T14", "T15", "R2"))},
    # BANK 8 (rows T to M, at the top as placed): configuration from the flash, master SPI (CFG p14 to p19; HC p15 to p18).
    # The flash's IO2 and IO3 are not taken to the FPGA (plain one-line reads; CFG p29).
    "N9": "FPGA_MCLK", "N8": "FLASH_CS", "T8": "FLASH_DI", "T7": "FLASH_DO",
    "R9": "PROGRAMN", "T9": "INITN", "P9": "DONE", "R10": "GND", "P10": "CFG1", "N10": "GND",
    # JTAG, on VCCIO8 (DS p48): the USB bridge writes the flash through it
    "T10": "JTAG_TCK", "T11": "JTAG_TMS", "R11": "JTAG_TDI", "M10": "JTAG_TDO",
}


def _ecp5_nets():
    nets = {}
    for _, number, name, *rest in schlib.symbol_pins(symbol("channel:LFE5U-25F-BG256"), "LFE5U-25F-BG256"):
        if name == "GND":
            nets[number] = "GND"
        elif name == "VCC":
            nets[number] = "+1V1"
        elif name == "VCCAUX":
            nets[number] = "+2V5_AUX"
        elif name.startswith("VCCIO"):
            nets[number] = "+3V3"
        else:
            nets[number] = FPGA_BALLS.get(number)      # an unused I/O ball is left open: tri-stated with a pull-down (DS p93)
    unknown = set(FPGA_BALLS) - set(nets)
    if unknown:
        raise ValueError(f"FPGA_BALLS names balls the part does not have: {sorted(unknown)}")
    return nets


part("fpga", "U", "channel:LFE5U-25F-BG256", "LFE5U-45F-6BG256C", FP["bga"], by_number=_ecp5_nets(), datasheet=DS["ECP5"], note="the FPGA")
# DECOUPLING, as HC p10 table 3.1 and p11 figure 3.1 ask: 100 nF at every supply ball, and per rail 3 x 10 uF (core),
# a 120 ohm ferrite bead with 10 uF (VCCAUX), 10 uF per I/O bank. The balls, from PIN's caBGA256 column: VCC G6 G7 G9 L8 L9
# L10; VCCAUX G11 L7; VCCIO0 F6 F7; VCCIO1 F10 F11; VCCIO2 H11 J11; VCCIO3 K11 L11; VCCIO6 J6 J7; VCCIO7 H6 H7; VCCIO8 L6.
# 0402 parts (HC p12 table 3.2: 100 nF in 0201 or 0402; 10 uF in 0603). One-sided assembly keeps them all on top, round
# the package rather than under it: further from their balls than Lattice draws them. Recorded, not fixed.
for ball in ("G6", "G7", "G9", "L8", "L9", "L10"):
    C("fpga", "100n", "+1V1", "GND", FP["c0402"], note=f"FPGA ball {ball} (VCC), 100n")
for i in range(3):
    C("fpga", "10u 6.3V", "+1V1", "GND", FP["C0603"], note=f"FPGA core, 10u ({i + 1} of 3)")
part("fpga", "FB", "Device:FerriteBead", "120R@100MHz", FP["bead"], by_number={"1": "+2V5", "2": "+2V5_AUX"}, note="ferrite bead, FPGA VCCAUX")
C("fpga", "10u 6.3V", "+2V5_AUX", "GND", FP["C0603"], note="FPGA VCCAUX, 10u")
for ball in ("G11", "L7"):
    C("fpga", "100n", "+2V5_AUX", "GND", FP["c0402"], note=f"FPGA ball {ball} (VCCAUX), 100n")
for bank, balls in (("0", ("F6", "F7")), ("1", ("F10", "F11")), ("2", ("H11", "J11")), ("3", ("K11", "L11")), ("6", ("J6", "J7")), ("7", ("H6", "H7")), ("8", ("L6",))):
    for ball in balls:
        C("fpga", "100n", "+3V3", "GND", FP["c0402"], note=f"FPGA ball {ball} (VCCIO{bank}), 100n")
    C("fpga", "10u 6.3V", "+3V3", "GND", FP["C0603"], note=f"FPGA bank {bank}, 10u")

# CONFIGURATION. CFG[2:0] = 0, 1, 0 selects master SPI (CFG p15 table 4.6): CFG_2 and CFG_0 straight to ground (CFG asks
# for under 500 ohm), CFG_1 up by 4.7 kohm. PROGRAMN, INITN and DONE each pulled up by 4.7 kohm (HC p15 table 6.2 and
# p16 to p18). The flash's clock leaves the FPGA through 22 ohm and has 1 kohm up at the flash (HC p18 figure 6.3); its
# chip select 4.7 kohm up near the flash; its two data lines 10 kohm up (CFG p14, notes 2 and 4). IO2 and IO3 (the
# flash's WP and HOLD) are pulled up, so plain one-line SPI works; they do not reach the FPGA.
# WRITEN (M9) is left to its internal pull-up: no reset sequence before the first read (CFG p19). Design file size: up to
# 9.74 Mbit for the -45F (CFG p11 table 4.1); the 32 Mbit flash holds three.
for net, value, why in (("CFG1", "4.7k", "configuration mode bit 1"), ("PROGRAMN", "4.7k", "FPGA program"), ("INITN", "4.7k", "FPGA init"),
                        ("DONE", "4.7k", "FPGA loaded"), ("FLASH_SCK", "1k", "flash clock"), ("FLASH_CS", "4.7k", "flash chip select"),
                        ("FLASH_DI", "10k", "flash data in"), ("FLASH_DO", "10k", "flash data out"), ("FLASH_IO2", "10k", "flash pin 3"),
                        ("FLASH_IO3", "10k", "flash pin 7")):
    R("fpga", value, "+3V3", net, note=f"pull-up: {why}")
R("fpga", "22", "FPGA_MCLK", "FLASH_SCK", note="series resistor, flash clock")
# JTAG (DS p48; HC p15 table 6.1): TCK pulled down, the other three up. HC asks for 4.7 kohm; 10 kohm here, so that the
# USB bridge, which drives these lines through 470 ohm, still pulls a line to 0.15 V (3.3 V x 0.47 / 10.47): with 4.7 kohm
# it would be 0.30 V, and a bridge with no supply would draw more through them. Design decision; usbpower.py checks the sums.
R("fpga", "10k", "JTAG_TCK", "GND", note="pull-down: JTAG clock")
for net, why in (("JTAG_TMS", "JTAG mode"), ("JTAG_TDI", "JTAG data in"), ("JTAG_TDO", "JTAG data out")):
    R("fpga", "10k", "+3V3", net, note=f"pull-up: {why}")

# CLOCK: into A7, a "PCLKT" ball (the true side of a primary clock input, PIN: PCLKT0_0), as Lattice asks for a
# single-ended clock (DS p93; HC p23). From there it can reach the PLLs through the primary clock network (CLK p16); the
# PLLs' own input balls are deep inside the package. 12 MHz is inside the PLL's 8 MHz input and 10 MHz phase-detector
# minimums with its input divider at 1 (DS p72 table 3.23).
# ECS-2520MV-120-BN, 12 MHz, within 50 parts per million, 1.6 to 3.6 V (its datasheet, page 1). Pad 1 high or
# open lets the output run; it is tied high. Its supply through a ferrite bead with 1 uF and 100 nF (HC p23 figure 10.1).
# NOT VERIFIED: the helper that read the datasheet took the pad drawing to be a view from below. Check pad 1 against
# the footprint before a board is ordered.
part("fpga", "FB", "Device:FerriteBead", "600R 0.5A", FP["bead"], by_number={"1": "+3V3", "2": "+3V3_OSC"}, note="ferrite bead, FPGA oscillator")
part("fpga", "Y", "channel:ECS-2520MV", "ECS-2520MV-120-BN 12MHz", FP["osc"], datasheet=DS["ECS-2520MV"], note="12 MHz oscillator",
     by_name={"Vdd": "+3V3_OSC", "Tri-state": "+3V3_OSC", "Gnd": "GND", "Output": "CLK12"})
C("fpga", "100n", "+3V3_OSC", "GND", note="oscillator decoupling")
C("fpga", "1u", "+3V3_OSC", "GND", note="oscillator decoupling, 1u")

# CONFIGURATION FLASH: Winbond W25Q32JVSSIQ, 32 Mbit, on the same 3.3 V as VCCIO8, as HC p19 asks. Its pins 3 and 7 are
# IO2 and IO3 (WP and HOLD); with their pull-ups they rest high, as plain SPI needs.
part("fpga", "U", "channel:W25Q32JV", "W25Q32JVSSIQ", FP["soic8w"], datasheet=DS["W25Q32JV"], note="configuration flash",
     by_name={"CS": "FLASH_CS", "DO": "FLASH_DO", "DI": "FLASH_DI", "CLK": "FLASH_SCK", "WP": "FLASH_IO2", "HOLD": "FLASH_IO3",
              "VCC": "+3V3", "GND": "GND"})
C("fpga", "100n", "+3V3", "GND", note="flash decoupling")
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

# WHILE THE FPGA IS LOADING, OR IS BLANK: the iCE40 pulled its pins HIGH, so these pull-downs had to win against it.
# The ECP5 (since 2026-11-29) pulls them DOWN, by 30 uA at least and 150 uA at most (DS p53, p54 table 3.7; p93), so
# they are low twice over. The 4.7 kohm are kept: they also hold the lines low while the FPGA has no supply at all.
for net in ("INH_A", "INL_A", "INH_B", "INL_B", "INH_C", "INL_C", "FPGA_EN"):
    R("fpga", "4.7k", net, "GND", note=f"pull-down: {net} off while the FPGA is not driving")
# The chip selects rest HIGH (not selected) by their pull-ups. Since 2026-11-29 those fight the ECP5's own pull-down (150 uA
# at most, DS p54) while it loads, so they are 2.2 kohm, not 10: the line then sits at 3.22 V - 150 uA x 2.2 kohm = 2.89 V
# or more, above the 0.7 x 3.39 V = 2.37 V the converters ask for (ADS7038 SBAS979C p5; ADS1220 p8; ICM-42688-P p14).
# With 10 kohm it would be 1.72 V: "selected". failsafe.py checks the sums for every chip select.
for net in ("CS_ADC", "CS_DRV"):
    R("fpga", "2.2k", "+3V3", net, note=f"pull-up: {net} not selected while the FPGA is not driving")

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
# here; a fifth, "no USB cable is plugged in", added with the USB block, and a sixth, "no overcurrent trip", added with
# the hardware trip; both at the end of this file):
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
# Since 2026-11-29 its output is EN_NO_USB, and a sixth gate adds TRIP_OK (the hardware overcurrent trip) to make EN.
part("fpga", "U", "channel:SN74LVC2G08", "SN74LVC2G08DCTR", FP["gate8"], datasheet=DS["SN74LVC2G08"], note="enable gates 2",
     by_name={"1A": "RUN_OK", "1B": "FW_OK", "1Y": "EN_ALLOWED", "2A": "EN_ALLOWED", "2B": "USB_ABSENT", "2Y": "EN_NO_USB", "VCC": "+3V3", "GND": "GND"})
C("fpga", "100n", "+3V3", "GND", note="enable gates 2 decoupling")

# STATUS LIGHTS: three, each lit while its FPGA pin is low. No reference, design decision: 1 kohm for a milliamp or so.
for name in ("RUN", "FAULT", "LINK"):
    R("fpga", "1k", "+3V3", f"LED_{name}_A", note=f"status light {name}, resistor")
    part("fpga", "D", "Device:LED", f"LED {name}", FP["led"], by_name={"A": f"LED_{name}_A", "K": f"LED_{name}"}, note=f"status light {name}")

# EXPANSION HEADER: sixteen FPGA pins, with 3.3 V and ground, for whatever comes next. Since 2026-11-29 the encoders,
# limit switches and brakes have circuits of their own, so this is spare.
# IT IS ON THE BATTERY SIDE AND UNPROTECTED: whatever plugs in sits at the battery's ground and drives FPGA pins directly.
# Each line has 1 kohm in series: the expansion pins are on the side banks, and whatever drives them while the FPGA's core
# is still coming up is then held to 3.3 mA (DS p52 section 3.6 allows up to 33 mA between the two pins of a pair).
part("fpga", "J", "Connector_Generic:Conn_02x10_Odd_Even", "EXPANSION", FP["hdr20"], note="expansion header",
     by_number={"1": "+3V3", "2": "GND", **{str(i + 3): f"XP{i}" for i in range(16)}, "19": "GND", "20": "GND"})
for i in range(16):
    R("fpga", "1k", f"XP{i}", f"X{i}", note=f"expansion pin {i}, series")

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
# The stop line is high to run. 10 kohm pulls it low at the connector (RUN_F_IN), so a broken or unplugged cable stops
# the bridge.
# AGAINST A WRONG PLUG (2026-12-06; audit 1.7). Until then the two connectors were plain pin headers, which go in either
# way round: turned, the cable's 5 V landed on the stop line and read as "run". Three changes:
#   - the connectors are JST GH, 5-pin, which lock and go in one way only (GH p1), as the tip connector beside them;
#   - the stop line reaches the isolator through 4.7 kohm, with a 5.1 V Zener diode (BZX84-C5V1, 4.8 to 5.4 V: BZX84 p5)
#     to the logic side's ground after it. The isolator's input may not go more than 0.5 V above its supply (SLLSER1H
#     p6). With 24 V on the pin by mistake, 4.1 mA flows (78 mW in the resistor) and the Zener holds the input near 5 V; with the battery's 50 V,
#     9.7 mA and 0.44 W in the resistor, four times its rating, so that is survived only briefly;
#   - an SMBJ5.0A across the logic side's 5 V takes a short surge (a long cable plugged in live rings): it conducts from
#     6.4 to 7.0 V (TVS p3). IT DOES NOT MAKE A STEADY WRONG VOLTAGE SAFE: the isolator's limit is 6 V (SLLSER1H p6), below
#     where the diode starts, and a steady 12 V would burn the diode and then the chips. Not covered; an open question
#     for the owner (questions.md).
# CAN driver chip: TI TCAN1044AV (SLLSFJ3D): CAN FD to 5 Mbit/s; STB low for normal mode (it has a pull-up inside, so
# left open it would sleep); VIO sets its logic levels and is tied to 5 V; 100 nF on each supply pin. If its TXD is
# held low for 1.2 to 4.0 ms it lets go of the bus by itself.
# The 120 ohm end-of-bus resistor is fitted with a jumper, only on the last channel of a cable.
for i in (1, 2):
    part("logic", "J", "Connector_Generic_MountingPin:Conn_01x05_MountingPin", f"CAN {i}", FP["gh5"], note=f"CAN connector {i}",
         by_number={"1": "+5V_F", "2": "GND_F", "3": "CANH", "4": "CANL", "5": "RUN_F_IN", "MP": "GND_F"})
part("logic", "U", "channel:TCAN1044AV", "TCAN1044AVDRQ1", FP["soic8"], datasheet=DS["TCAN1044A"], note="CAN driver",
     by_name={"TXD": "CAN_TX_F", "RXD": "CAN_RX_F", "VCC": "+5V_F", "VIO": "+5V_F", "GND": "GND_F", "STB": "GND_F", "CANH": "CANH", "CANL": "CANL"})
C("logic", "100n", "+5V_F", "GND_F", note="CAN driver decoupling, VCC")
C("logic", "100n", "+5V_F", "GND_F", note="CAN driver decoupling, VIO")
C("logic", "4.7u 10V", "+5V_F", "GND_F", FP["C0805"], note="logic side bulk capacitor")
R("logic", "10k", "RUN_F_IN", "GND_F", note="pull-down: stop if the cable is missing")
R("logic", "120", "CANH", "CAN_TERM", note="end-of-bus resistor")
part("logic", "J", "Connector_Generic:Conn_01x02", "CAN END", FP["hdr2"], by_number={"1": "CAN_TERM", "2": "CANL"}, note="jumper: fit on the last channel only")

# The bulk capacitors added after lesson 09 (see the power group above). Last, so that no other part is renamed.
for i in range(2, BULK_CAPS):
    bulk(f"bulk capacitor {i + 1}, added after lesson 09")

# Nets ERC cannot see a driver for: they come in through a connector, or out of a pin whose type we left neutral.
# (VCCPLL and +3V3_BUCK, flagged until 2026-11-29, are gone with the iCE40 and the gate driver's regulator.) USB_VBUS comes in through the socket.
# +5V_USB is fed through a ferrite bead. +3V3 comes out of the supply switch-over's two output pins, which are drawn
# as plain ("passive") pins because ERC objects to two output pins on one net.
POWER_FLAGS = ["VBUS", "GND", "+3V3", "+5V_F", "GND_F", "USB_VBUS", "+5V_USB", "+3V3_ADC",   # +3V3_ADC: through a resistor, since 2026-12-06
               # since 2026-11-29: the battery's wires, and every rail that leaves a regulator through an inductor, a ferrite
               # bead or a switch-over's passive output pin
               "BATT_P", "BATT_F", "SW_VS", "+12V", "+5V_BUCK", "+5V", "+1V1", "+2V5_AUX", "+3V3_OSC", "SENS_RAW", "BRIDGE_EXC"]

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

# THE BRIDGE: FTDI FT232HQ, a chip that turns USB into a four-wire link. Since 2026-11-29 that link is the ECP5's JTAG
# port, and the open-source tool openFPGALoader (in Ubuntu's archive) drives it: "openFPGALoader -c ft232 -f design.bit"
# writes the flash through the FPGA (its doc/vendors/lattice.rst, tag v0.13.1, lines 76 to 96). It is powered FROM THE
# CABLE ALONE ("bus powered", FT page 43, figure 6.1): 5 V on VREGIN, and the chip's own regulator then makes 3.3 V on
# VCCD (here +3V3_FT) for its VCCIO, VPHY and VPLL pins, and 1.8 V on VCORE and VCCA, which only want a capacitor (FT
# page 10). So with no cable the chip has no power at all and draws nothing from the battery. Capacitor and bead values
# are figure 6.1's; its optional 4.7 uF on VPHY and VPLL ("N.F.") are left out.
#   No memory chip (EEPROM) is fitted. Without one the chip starts as a serial port and openFPGALoader switches it to
# its JTAG mode ("MPSSE") by a command (FT pages 39 and 47). EEDATA gets a pull-up so that it reads as an empty memory
# (no reference, design decision). REF: 12 kohm, 1 %, to ground (page 10). TEST to ground (page 10). RESET# pulled up
# (figure 6.1). The centre pad is grounded (page 49, note 4). The pins left open rest as inputs with a pull-up inside
# the chip (page 9, notes * and **; ACBUS7 with a pull-down, note ***).
#   WHICH PIN DOES WHAT is fixed by openFPGALoader's cable "ft232" (its src/cable.hpp line 111 and ftdiJtagMPSSE.cpp lines
# 92 and 93, tag v0.13.1) and by the chip's MPSSE column (FT page 9): ADBUS0 TCK, ADBUS1 TDI, ADBUS2 TDO (in), ADBUS3 TMS.
# The same cable setting drives ACBUS0, ACBUS1 and ACBUS3 as outputs: they are left unconnected.
ft = {"VREGIN": "+5V_USB", "VCCD": "+3V3_FT", "VCCIO": "+3V3_FT", "VPHY": "FT_VPHY", "VPLL": "FT_VPLL", "VCORE": "FT_VCORE", "VCCA": "FT_VCCA",
      "GND": "GND", "AGND": "GND", "TEST": "GND", "REF": "FT_REF", "RESET#": "FT_RESET", "DP": "USB_DP", "DM": "USB_DM",
      "OSCI": "CLK12_USB", "OSCO": None, "EEDATA": "FT_EEDATA", "EECLK": None, "EECS": None,
      "ADBUS0": "FT_TCK", "ADBUS1": "FT_TDI", "ADBUS2": "FT_TDO", "ADBUS3": "FT_TMS", "ADBUS4": None, "ADBUS5": None,
      "ADBUS6": None, "ADBUS7": None, **{f"ACBUS{i}": None for i in range(10)}}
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
# open (FT page 46). The FPGA's oscillator is a 50 ppm part, so the bridge has its own: the same ECS part in its 20 ppm
# grade ("D" in the part number, datasheet page 1). On the board's 3.3 V, which the cable feeds when there is no battery.
# ITS OUTPUT IS SWITCHED OFF ON BATTERY POWER (2026-12-06; audit 1.4). On battery the bridge has no supply, and until
# then this oscillator drove 12 MHz straight into the dead chip's OSCI pin. Pad 1 ("tri-state") at 0.3 x Vdd or less
# makes the output high impedance; at 0.7 x Vdd or more, or open, it runs (ECS-2520MV p1). Pad 1 is now USB_POWERED: the
# 5 V switch-over's status pin ST, which is open drain, pulled LOW whenever the cable's 5 V is not the input in use and
# let go when it is (TPS2116 p3, p11; 0.1 V at 1 mA, p6), with 10 kohm up to 3.3 V (in the supplies block). So the
# oscillator runs only while the cable powers the board, which is exactly when the bridge has its supply.
# NOT VERIFIED: what FTDI's OSCI pin tolerates. FTDI's datasheet could not be fetched on 2026-12-06 (its site shows a
# robot check, which is not bypassed). This arrangement was chosen because it does not depend on that answer.
part("usb", "Y", "channel:ECS-2520MV", "ECS-2520MV-120-DN 12MHz", FP["osc"], datasheet=DS["ECS-2520MV"], note="12 MHz oscillator, bridge",
     by_name={"Vdd": "+3V3", "Tri-state": "USB_POWERED", "Gnd": "GND", "Output": "CLK12_USB"})
C("usb", "100n", "+3V3", "GND", note="bridge oscillator decoupling")

# BETWEEN THE BRIDGE AND THE FPGA'S JTAG PINS: 470 ohm in each of the four lines. Two reasons.
#   1. On battery power the bridge has no supply. FTDI says its pins tolerate 5 V (FT pages 40 and 41) but not what they
#      do with no supply: NOT VERIFIED. If they clamp to its dead rail, the 10 kohm pull-ups and 470 ohm limit what flows
#      to 0.3 mA a line, and TMS and TCK are both held low, so the FPGA's JTAG port sits still.
#   2. Before openFPGALoader takes hold of it, the bridge is a serial port and drives ADBUS0 (TCK) high (FT page 11). TMS
#      is then an input on the bridge and stays high by its pull-up, which keeps the JTAG port in its reset state
#      whatever TCK does (IEEE 1149.1 behaviour, as Lattice's DS p48 describes the port; not re-derived here).
# With 10 kohm pull-ups (fpga block) a bridge pulling low through 470 ohm gives 3.3 V x 0.47 / 10.47 = 0.15 V, under the
# FPGA's 0.8 V low level (DS p57, LVCMOS33). usbpower.py checks these sums. Values: design decision.
for ft_net, net, why in (("FT_TCK", "JTAG_TCK", "JTAG clock"), ("FT_TDI", "JTAG_TDI", "JTAG data to the FPGA"),
                         ("FT_TDO", "JTAG_TDO", "JTAG data from the FPGA"), ("FT_TMS", "JTAG_TMS", "JTAG mode")):
    R("usb", "470", ft_net, net, note=f"bridge to FPGA: {why}")

# POWER FROM THE CABLE. Since 2026-11-29 the cable feeds the board's 5 V rail, not its 3.3 V: the TPS2116 in the supplies
# block (end of this file) picks +5V_USB when it is there, and every logic rail is made from 5 V. Until then a TLV73333P
# made 3.3 V from the cable here and a TPS2116 chose between it and the gate driver's regulator.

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

# ================================================================ THE FULL-FEATURE BLOCKS (2026-11-29)
# The owner, 2026-11-29: "please add all remaining features. It's okay if the board expands". Everything below was
# added that day, after every part above, so that those keep their names. The choices are Claude's and are listed for
# the owner in ../decisions.md, 33. Short names for the documents (PDF pages; all in ../datasheet-log.md, "The
# full-feature blocks"):
#   SW = TI TPS4811-Q1, SLUSEE5E        BK12 = TI LM5164, its datasheet      BK5 = TI TPS62933       BK3 = TI TLV62569, SLVSDG1C
#   LDO = TI TLV733P, SBVS235C          MUX = TI TPS2116, SLVSFG1A           LIM = TI TPS2553        RX = TI AM26LV32E, SLLS849E
#   TX = TI AM26LV31E                   ADC24 = TI ADS1220                   CANESD = TI ESD2CAN24-Q1  CMP = TI LM339LV
#   FF = TI SN74LVC1G74                 AND = TI SN74LVC1G08                 OR = TI SN74LVC1G32     GD = TI UCC27524
#   QB = TI CSD19538Q3A                 Q = TI CSD19536KTT, SLPS540C         ID = Microchip 24AA025E48, DS20002124K
#   IFX = Infineon IPB027N10N5, Final Data Sheet Rev. 2.4 (2017-07-11)     IFXLF = Infineon IPB020N10N5LF, Rev. 2.1 (2017-02-16)
#   IMU = TDK ICM-42688-P, DS-000347 v1.9   FUSE = Littelfuse 456SDE          TVS = Littelfuse SMBJ series
#   GH, XH = JST's GH and XH connector datasheets         SRN, SRP70, SRP40 = Bourns SRN8040TA, SRP7028A, SRP4020TA

# ---------------------------------------------------------------- the battery entry
# From the battery's two wires to VBUS, in order: the fuse, a surge diode, the current-sense resistor, the switch MOSFET
# (high side), and, in the negative wire, a second MOSFET that blocks a battery connected backwards.
#
# THE FUSE: Littelfuse 0456050.DRSDE, 50 A, 80 V DC, breaks 600 A at 80 V (FUSE p1). 40 A is too small: run at 30 A all
# day it must be derated to 75 % and a little more for heat (FUSE p3: about 28.6 A allowed at 60 C), and 30 A is more.
# At 60 A the 50 A part is at 120 % of its rating, below where its opening curve starts: a few seconds at 60 A do not
# open it. NOT VERIFIED: what a short across a real battery delivers (it may be more than 600 A); and Littelfuse asks
# for 25 mm wide tracks of 6 oz copper at 50 A, or proof that the fuse body stays under 90 C (FUSE p3).
part("entry", "F", "Device:Fuse", "0456050.DRSDE 50A 80VDC", FP["fuse"], by_number={"1": "BATT_P", "2": "BATT_F"}, datasheet=DS["456SDE"], note="battery fuse")
# THE SURGE DIODE: SMBJ58A, unidirectional, cathode to the battery's + side: off up to 58 V, conducting from 64.4 to
# 71.2 V, holding a 6.5 A surge to 93.6 V (TVS p3). The battery's lead has inductance; plugging the battery into a board
# whose switch is off rings the input up to about twice the battery's voltage, past the 100 V the switch MOSFET and its
# controller are rated for (SW p7; TI asks for a TVS at the input, SW p38).
# WHAT IT DOES NOT DO (audit 1.2, 2026-12-06): protect the parts rated 80 V, which are behind the switch on VBUS (the gate
# driver's VM pin, SLVSDY6A p10, and the bulk capacitors). No diode of this family can: one that clamps under 80 V (the
# SMBJ48A, 77.4 V) starts to conduct at 53.3 V, below the level the brake resistor switches on at, and would burn in
# ordinary braking (TVS p3). What keeps VBUS under 80 V is a ladder of three: the brake resistor from about 57 V, the
# HARDWARE OVER-VOLTAGE TRIP at about 60 V (the trip block below, new on 2026-12-06), and this diode, which starts
# between 64.4 and 71.2 V and takes what is left. blocks.py works out how much energy that ladder can take.
part("entry", "D", "Device:D_TVS", "SMBJ58A", FP["smb"], by_number={"1": "BATT_F", "2": "GND"}, datasheet=DS["SMBJ"], note="input surge diode")
# THE SENSE RESISTOR: the same Bourns 0.5 milliohm shunt as the phases, four-terminal (footprints_shunt.py). 30 mV at
# 60 A; 0.45 W at 30 A.
part("entry", "R", "channel:Shunt_Kelvin", "CSS2H-2512R-L500F 0.5m 1%", FP["shunt"], datasheet=DS["CSS2H-2512"],
     by_name={"I+": "BATT_F", "I-": "BATT_S", "S+": "ISNS_P", "S-": "ISNS_N"}, note="battery current shunt")
# THE SWITCH: one Infineon IPB020N10N5LF, an "OptiMOS 5 Linear FET" made to be held half on (the owner's choice,
# 2026-11-30: decisions.md, 34), drain to the battery side, source to VBUS. When off, its body diode points from VBUS to
# the battery, so the bus is dead; when on, it conducts both ways and braking current can return to the battery.
# It is held half on while the bus capacitors charge (about 1 A at up to 50 V for about 30 ms). Its safe area at 50 V
# is about 5.1 A held, 13 A for 10 ms (IFXLF p6 diagram 3, read off the page); the IPB027N10N5 of the bridge manages
# about 0.3 A held (IFX p6), the CSD19536KTT that was here until 2026-11-30 about 2.6 A (Q p6). 2.0 mohm at most with
# 10 V on the gate (IFXLF p4); +-20 V on the gate (IFXLF p3); pins G 1, D 2 and tab, S 3 as the IPB027N10N5 (IFXLF p1),
# and the same package drawing, Z8B00003324 (IFXLF p10), so the same footprint.
fet_sw = dict(lib_id="Transistor_FET:Q_NMOS_GDS", value="IPB020N10N5LF", footprint=FP["fet"], datasheet=DS["IPB020N10N5LF"])
part("entry", "Q", by_name={"D": "BATT_S", "G": "SW_GATE", "S": "VBUS"}, note="battery switch", **fet_sw)
fet = dict(lib_id="Transistor_FET:Q_NMOS_GDS", value="IPB027N10N5", footprint=FP["fet"], datasheet=DS["IPB027N10N5"])
# THE REVERSE-BATTERY MOSFET: in the negative wire, drain to the battery's - terminal, source to the board's ground. With
# the battery the right way round, its body diode conducts first and the gate, fed from the battery through 1 Mohm over
# 330 kohm, turns it fully on: 36 V x 0.248 = 8.9 V, 50.4 V gives 12.5 V, a 75 V spike 18.6 V, under the +-20 V the
# gate may take (IFX p3). Backwards, the body diode blocks and the gate sits below its source: nothing flows. Its divider
# draws 38 uA from the battery all the time, even with the board "off". The TPS4811 cannot do this job itself: its VS
# and CS pins may go only 1 V below its ground (SW p7). Values: design decision; blocks.py checks the sums.
# A 15 V ZENER DIODE from gate to source (a BZX84-C15, added 2026-12-06 at the end of this file; audit 1.2) holds the
# gate under its 20 V limit whatever the battery wire does: without it the divider gave 20 V at 80.6 V and 23.2 V at the
# 93.6 V the surge diode clamps at. The Zener starts at 13.8 to 15.6 V (BZX84 p6), so above about 56 V on the wire the
# gate stays near 15 V and the 1 Mohm carries the difference (79 uA at 93.6 V).
part("entry", "Q", by_name={"D": "BATT_N", "G": "REV_GATE", "S": "GND"}, note="reverse-battery MOSFET", **fet)
R("entry", "1M", "BATT_F", "REV_GATE", note="reverse MOSFET gate, upper")
R("entry", "330k", "REV_GATE", "GND", note="reverse MOSFET gate, lower")
# THE CONTROLLER: TI TPS48111LQDGXRQ1, a "smart high-side driver" (SW). It works from 3.5 to 80 V (SW p8); a 12 V charge
# pump between BST and SRC drives the gate (SW p8). The values follow SW's design procedure (pages 30 and 31):
#   VS: 100 ohm and 1 uF (SW p39 table 9-3). RSET and RISCP from the battery side of the shunt (its Kelvin wire ISNS_P),
#     CS- from its other side, as TI's figure 9-1 (SW p29) draws them.            BST to SRC: 1 uF 25 V (SW p31 eq. 20: at least Qg / 1 V; Qg 195 nC typical, IFXLF p4).
#   GENTLE START (inrush): 100 kohm from PU to the gate, and 47 nF with 10 ohm from the gate to ground (SW p20 figure 8-6):
#     eq. 3 gives 0.63 x 12 V x 630 uF / (100 kohm x 47 nF) = 1.01 A into the bus capacitors, about 31 ms to 50 V.
#     The switch's safe area at 50 V is about 5.1 A held (IFXLF p6 diagram 3, read off the page): 1 A is inside. (Until
#     2026-12-06 this line still gave the CSD19536KTT's 2.6 A, the part that was here until 2026-11-30.)
#   OVERCURRENT (shunt 0.5 milliohm, RSET 100 ohm from VS to CS+): warning and timed trip at 75 A (eq. 16: RIWRN =
#     11.9 x 100 / (0.5 milliohm x 75 A) = 31.7 kohm, 31.6k fitted), after 1 ms (eq. 7: CTMR = 82 uA x 1 ms / 1.2 V = 68 nF);
#     instant trip at 120 A (eq. 17: RISCP = 120 x 0.5 milliohm / 15.6 uA - 464 = 3.38 kohm, 3.4k fitted), with 1 nF
#     from ISCP to CS- (SW p31). After a timed trip it tries again after 22.7e6 x 68 nF = 1.5 s (eq. 9).
#   CURRENT MONITOR: IMON = 0.9 x VSNS x RIMON / RSET (eq. 12): 8.87 kohm gives 2.4 V at 60 A, read by converter 1.
#   FAULTS: FLT_I and FLT_T are open drain (SW p9): 10 kohm up to 3.3 V, to the FPGA.
#   DIODE (temperature sensing) not used: to ground (SW p6). INP_G (the pre-charge driver) not used: to ground; G open.
# BRAKING CURRENT flows the other way through the shunt, so CS+ is then BELOW CS-: by 30 mV at 60 A. What SW says: the
# pair may differ by +-0.3 V without damage (p7, absolute maximum), so 60 A either way is ten times inside it. What SW does
# NOT say: what IMON reads then, or that neither trip can act. Every figure it gives for the amplifier and the two
# comparators is for CS+ above CS- (p9, p10), which is the direction that would trip, so a reversed 30 mV is below both
# thresholds. STILL NOT VERIFIED: the monitor's output with the current reversed (the FPGA must not trust IMON while
# braking: firmware-notes.md), and the timed trip's behaviour if its amplifier's offset drifts. Settled as far as the
# datasheet goes on 2026-12-06 (audit 1.7); the rest needs TI's answer or a bench.
part("entry", "U", "channel:TPS48111", "TPS48111LQDGXRQ1", FP["dgx"], datasheet=DS["TPS4811"], note="battery switch controller",
     by_name={"VS": "SW_VS", "CS+": "SW_CSP", "CS-": "ISNS_N", "ISCP": "SW_ISCP", "GND": "GND", "SRC": "VBUS", "PU": "SW_PU", "PD": "SW_GATE",
              "BST": "SW_BST", "G": None, "INP": "SW_INP", "INP_G": "GND", "EN/UVLO": "SW_EN", "FLT_I": "PWR_FLT_I", "FLT_T": "PWR_FLT_T",
              "IMON": "IMON", "IWRN": "SW_IWRN", "TMR": "SW_TMR", "DIODE": "GND"})
R("entry", "100", "BATT_F", "SW_VS", note="switch controller VS filter")
C("entry", "1u 100V", "SW_VS", "GND", FP["C1210"], note="switch controller VS capacitor")
R("entry", "100", "ISNS_P", "SW_CSP", note="RSET, shunt to CS+")
R("entry", "3.4k", "ISNS_P", "SW_ISCP", note="RISCP: instant trip at 120 A")
C("entry", "1n", "SW_ISCP", "ISNS_N", note="ISCP filter")
R("entry", "31.6k", "SW_IWRN", "GND", note="RIWRN: timed trip at 75 A")
C("entry", "68n", "SW_TMR", "GND", note="CTMR: 1 ms before a timed trip")
R("entry", "8.87k", "IMON", "GND", note="RIMON: 2.4 V at 60 A")
# IMON goes to converter 1's spare input AIN5 (the sensing block above). 1 nF at the converter's pin holds the charge its
# sampling capacitor takes, which the monitor's 8.87 kohm could not give fast enough (no reference, design decision).
C("entry", "1n", "IMON", "GND", note="current monitor, at the converter")
C("entry", "1u 25V", "SW_BST", "VBUS", FP["C0805"], note="CBST, gate drive")
R("entry", "100k", "SW_PU", "SW_GATE", note="gentle start, gate resistor")
R("entry", "10", "SW_GATE", "SW_SLEW", note="gentle start, damping resistor")
C("entry", "47n 100V", "SW_SLEW", "GND", FP["C0805"], note="gentle start, gate capacitor")
for net in ("PWR_FLT_I", "PWR_FLT_T"):
    R("entry", "10k", "+3V3", net, note=f"pull-up: {net}")
# ON AND OFF. The robot turns itself on with a push button and off by itself (features.md, MkVI 5, decided 2026-11-25).
# EN/UVLO and INP are both fed from ON_REQ through 1 kohm each (SW p39 asks for 1 to 10 kohm on INP). ON_REQ is high
# when the button is pressed OR the FPGA holds POWER_HOLD high:
#   - the button joins BTN_HI to BTN_LO. BATT_F reaches ON_REQ through 47 kohm, the button and 300 kohm, with 47 kohm to
#     ground. BTN_LO also feeds the button's second divider (below), so the two load each other: worked out together,
#     ON_REQ is 0.1117 of the battery. 36 V gives 4.0 V and 75 V 8.4 V: twice INP's 2.0 V high level (SW p9) at the lowest
#     battery, and under the 15 V EN/UVLO is meant for (SW p7; 20 V is its limit).
#     (Until 2026-12-06 the upper resistor was 620 kohm, and the sum in blocks.py left the second divider out: it gave
#     2.37 V at 36 V where the circuit gave 2.22 V. INP also has a pull-down inside whose strength TI does not give (SW
#     p5): NOT VERIFIED. At 2.22 V, a pull-down under about 0.4 Mohm would have kept the board from switching on; at
#     4.0 V it would have to be under about 45 kohm. The 5.5 V ceiling went with the diode below: the gate's output no
#     longer sees ON_REQ.)
#   - the FPGA's POWER_HOLD through an SN74LVC1G08 (B tied high) AND A DIODE (a BAS16, added 2026-12-06 at the end of
#     this file; audit 1.1). The gate's output drives low as firmly as high (AND p10, section 7.3.1), and until
#     2026-12-06 it was joined straight to ON_REQ: as soon as 3.3 V came up, with POWER_HOLD still low, it pulled ON_REQ
#     to ground against the button's 667 kohm (as it then was) and the board switched itself off again. The diode lets the gate only RAISE
#     ON_REQ: gate high gives 3.3 V less the diode's 0.72 V at most (BAS16 p6, at 1 mA) = 2.5 V or more, above INP's
#     2.0 V; gate low, the diode is off and the button decides. The gate's output still lets go when its own supply is
#     off ("Ioff", AND p1). 100 kohm holds POWER_HOLD low until the FPGA drives it: HOLD THE BUTTON UNTIL THE FPGA IS
#     LOADED (sim/12_power_on works the times out).
#   - released and not held, 47 kohm takes ON_REQ to 0 V, under EN's 0.3 V shutdown level (SW p8): 1.6 uA typical.
# A Schmitt inverter reads the button for the FPGA (BTN_N, low while pressed), from its own divider: 47 kohm, the
# button, 560 kohm and 47 kohm, 0.0638 of the battery with the first divider's load counted: 2.30 V at 36 V, above the
# 2.14 V the inverter needs, and 4.79 V at 75 V, into an SN74LVC1G14 that takes up to 5.5 V on its input (SCES218AA
# p6; 6.5 V is its limit, p5, reached only at 101 V). (620 kohm until 2026-12-06.)
# The button's two wires carry battery voltage through 47 kohm: a JST XH connector (250 V, XH p1), not GH (50 V).
R("entry", "47k", "BATT_F", "BTN_HI", note="button supply, current limit")
part("entry", "J", "Connector_Generic:Conn_01x03", "POWER BUTTON", FP["xh3"], by_number={"1": "BTN_HI", "2": None, "3": "BTN_LO"}, note="power button connector")
R("entry", "300k", "BTN_LO", "ON_REQ", note="button divider, upper")
R("entry", "47k", "ON_REQ", "GND", note="button divider, lower")
R("entry", "1k", "ON_REQ", "SW_EN", note="into EN/UVLO")
R("entry", "1k", "ON_REQ", "SW_INP", note="into INP")
part("entry", "U", "channel:SN74LVC1G08", "SN74LVC1G08DBVR", FP["sot5"], datasheet=DS["SN74LVC1G08"], note="power hold gate",
     by_name={"A": "POWER_HOLD", "B": "+3V3", "Y": "HOLD_OUT", "VCC": "+3V3", "GND": "GND"})
C("entry", "100n", "+3V3", "GND", note="power hold gate decoupling")
R("entry", "100k", "POWER_HOLD", "GND", note="pull-down: power hold")
R("entry", "560k", "BTN_LO", "BTN_DIV", note="button sense divider, upper")
R("entry", "47k", "BTN_DIV", "GND", note="button sense divider, lower")
part("entry", "U", "channel:SN74LVC1G14", "SN74LVC1G14DBVR", FP["sot5"], datasheet=DS["SN74LVC1G14"], note="button sense, Schmitt inverter",
     by_name={"A": "BTN_DIV", "Y": "BTN_N", "VCC": "+3V3", "GND": "GND", "N.C.": None})
C("entry", "100n", "+3V3", "GND", note="button sense decoupling")

# ---------------------------------------------------------------- the supplies
# VBUS -> 12 V (LM5164) -> 5 V (TPS62933) -> the 5 V rail, chosen against the USB cable's 5 V (TPS2116) -> 3.3 V and 1.1 V
# (two TLV62569) and 2.5 V (TLV73325P). The order the FPGA needs (3.3 V first) comes from the 3.3 V regulator's
# "power good" output, which switches on the 1.1 V and 2.5 V regulators (fpga block above). supplies.py checks the
# values and the loads.
# 12 V: TI LM5164, 6 to 100 V in, 1 A (BK12 p1, p4). The values are TI's own 12 V design (BK12 p16 figure 7-1, p17
# table 7-1) at 300 kHz: RON 100 kohm (eq. 12: 12 x 2500 / 300), feedback 453 kohm over 49.9 kohm (1.2 V reference,
# p5: 12.09 V), ripple injection 453 kohm and 3.3 nF with 56 pF to FB (pages 11 and 19), 2.2 nF from BST to SW (p12).
# The inductor is 68 uH, TI's value, on a Bourns SRN8040TA-680M (68 uH, 1.65 A rms, 1.75 A saturation: SRN p1). At 75 V
# the ripple is 0.49 A, so 1 A of load would touch the regulator's 1.25 A lowest peak limit (p6): the load is kept under
# 0.9 A (supplies.py). EN tied to VIN (allowed: p14, rated 100 V p4): on whenever the bus is.
part("supply", "U", "channel:LM5164", "LM5164DDAR", FP["dda"], datasheet=DS["LM5164"], note="12 V regulator",
     by_name={"VIN": "VBUS", "EN/UVLO": "VBUS", "GND": "GND", "EP": "GND", "RON": "BK12_RON", "FB": "BK12_FB", "BST": "BK12_BST", "SW": "BK12_SW", "PGOOD": None})
for i in range(2):
    C("supply", "2.2u 100V X7R", "VBUS", "GND", FP["C1210"], note=f"12 V regulator input, {i + 1} of 2")
R("supply", "100k", "BK12_RON", "GND", note="12 V regulator on-time")
C("supply", "2.2n 50V", "BK12_BST", "BK12_SW", note="12 V regulator boot capacitor")
part("supply", "L", "Device:L", "SRN8040TA-680M 68u 1.65A", FP["L"], by_number={"1": "BK12_SW", "2": "+12V"}, datasheet=DS["SRN8040TA"], note="12 V regulator inductor")
R("supply", "453k", "+12V", "BK12_FB", note="12 V feedback, upper")
R("supply", "49.9k", "BK12_FB", "GND", note="12 V feedback, lower")
R("supply", "453k", "BK12_SW", "BK12_RA", note="12 V ripple injection, resistor")
C("supply", "3.3n", "BK12_RA", "+12V", note="12 V ripple injection, capacitor")
C("supply", "56p C0G", "BK12_RA", "BK12_FB", note="12 V ripple injection, coupling")
for i in range(2):
    C("supply", "22u 25V X7R", "+12V", "GND", FP["C1210"], note=f"12 V output, {i + 1} of 2")
# 5 V: TI TPS62933, 3.8 to 30 V in, 3 A (BK5 p1, p5). 500 kHz with RT open (p20); feedback 53.6 kohm over 10.2 kohm on
# its 0.8 V reference (5.004 V; TI's example p29); 6.8 uH on a Bourns SRP7028A-6R8M (8 A saturation, 4.5 A rms: SRP70 p1);
# 2 x 22 uF out, 10 uF and 100 nF in, 100 nF boot, 33 nF soft start (4.8 ms, eq. 6). EN left open: enabled (p20).
part("supply", "U", "channel:TPS62933", "TPS62933DRLR", FP["mux"], datasheet=DS["TPS62933"], note="5 V regulator",
     by_name={"VIN": "+12V", "EN": None, "RT": None, "GND": "GND", "SW": "BK5_SW", "BST": "BK5_BST", "SS": "BK5_SS", "FB": "BK5_FB"})
C("supply", "10u 25V", "+12V", "GND", FP["C0805"], note="5 V regulator input, 10u")
C("supply", "100n 25V", "+12V", "GND", note="5 V regulator input, 100n")
C("supply", "100n", "BK5_BST", "BK5_SW", note="5 V regulator boot capacitor")
C("supply", "33n", "BK5_SS", "GND", note="5 V regulator soft start")
part("supply", "L", "Device:L", "SRP7028A-6R8M 6.8u 4.5A", FP["srp7028"], by_number={"1": "BK5_SW", "2": "+5V_BUCK"}, datasheet=DS["SRP7028A"], note="5 V regulator inductor")
R("supply", "53.6k", "+5V_BUCK", "BK5_FB", note="5 V feedback, upper")
R("supply", "10.2k", "BK5_FB", "GND", note="5 V feedback, lower")
for i in range(2):
    C("supply", "22u 10V", "+5V_BUCK", "GND", FP["C1210"], note=f"5 V output, {i + 1} of 2")
# THE 5 V CHOICE: TPS2116 in its priority mode, as the USB block used it for 3.3 V until 2026-11-29 (MUX pages 10 and 12):
# VIN1 = the cable's 5 V, MODE joined to it, PR1 from it through 300 kohm over 100 kohm: the cable is chosen above
# 4 x (0.92 to 1.08 V) = 3.68 to 4.32 V (p6). Without the cable it passes VIN2, the 5 V regulator. 2.5 A at most, no
# current limit of its own (p4). 1 uF at each input, 10 uF at the output.
part("supply", "U", "channel:TPS2116", "TPS2116DRLR", FP["mux"], datasheet=DS["TPS2116"], note="5 V switch-over",
     by_name={"VIN1": "+5V_USB", "MODE": "+5V_USB", "PR1": "MUX5_PR1", "VIN2": "+5V_BUCK", "VOUT": "+5V", "GND": "GND", "ST": "USB_POWERED"})   # ST: see the bridge's oscillator
R("supply", "300k", "+5V_USB", "MUX5_PR1", note="5 V switch-over threshold, upper")
R("supply", "100k", "MUX5_PR1", "GND", note="5 V switch-over threshold, lower")
C("supply", "1u", "+5V_USB", "GND", note="5 V switch-over, input 1 capacitor")
C("supply", "1u", "+5V_BUCK", "GND", note="5 V switch-over, input 2 capacitor")
C("supply", "10u 10V", "+5V", "GND", FP["C0805"], note="5 V rail capacitor")
# 3.3 V AND 1.1 V: two TI TLV62569PDDC, 2.5 to 5.5 V in, 2 A, 0.6 V reference, with a "power good" output (BK3 p1, p4).
# 3.3 V: 453 kohm over 100 kohm (3.318 V; eq. 2 p9) with 6.8 pF across the upper (p9); 2.2 uH, 10 uF (table 4, p9).
# 1.1 V: 100 kohm over 120 kohm (1.100 V); 2.2 uH, 2 x 22 uF (table 4). Inductors: Bourns SRP4020TA-2R2M (6.0 A
# saturation, 4.0 A rms: SRP40 p1). 4.7 uF at each input (p10).
# ORDER: the 3.3 V regulator starts when the 5 V rail does (EN to +5V, rated 6 V p3). Its PG output (open drain) is pulled
# up to the 3.3 V it makes, so PG_3V3 rises only once 3.3 V is above 95 % (p4); PG_3V3 switches on the 1.1 V regulator
# and the 2.5 V one. NOT VERIFIED: the 1.1 V regulator's minimum on-time (not given, BK3 p5) at 22 % duty and 1.5 MHz.
part("supply", "U", "channel:TLV62569", "TLV62569PDDCR", FP["ddc"], datasheet=DS["TLV62569"], note="3.3 V regulator",
     by_name={"VIN": "+5V", "EN": "+5V", "GND": "GND", "SW": "BK33_SW", "FB": "BK33_FB", "PG": "PG_3V3"})
C("supply", "4.7u 10V", "+5V", "GND", FP["C0805"], note="3.3 V regulator input")
part("supply", "L", "Device:L", "SRP4020TA-2R2M 2.2u 4A", FP["srp4020"], by_number={"1": "BK33_SW", "2": "+3V3"}, datasheet=DS["SRP4020TA"], note="3.3 V regulator inductor")
R("supply", "453k", "+3V3", "BK33_FB", note="3.3 V feedback, upper")
R("supply", "100k", "BK33_FB", "GND", note="3.3 V feedback, lower")
C("supply", "6.8p C0G", "+3V3", "BK33_FB", note="3.3 V feedback, feed-forward")
C("supply", "10u 6.3V", "+3V3", "GND", FP["C0805"], note="3.3 V regulator output")
R("supply", "100k", "+3V3", "PG_3V3", note="pull-up: 3.3 V power good")
part("supply", "U", "channel:TLV62569", "TLV62569PDDCR", FP["ddc"], datasheet=DS["TLV62569"], note="1.1 V regulator",
     by_name={"VIN": "+5V", "EN": "PG_3V3", "GND": "GND", "SW": "BK11_SW", "FB": "BK11_FB", "PG": None})
C("supply", "4.7u 10V", "+5V", "GND", FP["C0805"], note="1.1 V regulator input")
part("supply", "L", "Device:L", "SRP4020TA-2R2M 2.2u 4A", FP["srp4020"], by_number={"1": "BK11_SW", "2": "+1V1"}, datasheet=DS["SRP4020TA"], note="1.1 V regulator inductor")
R("supply", "100k", "+1V1", "BK11_FB", note="1.1 V feedback, upper")
R("supply", "120k", "BK11_FB", "GND", note="1.1 V feedback, lower")
for i in range(2):
    C("supply", "22u 6.3V", "+1V1", "GND", FP["C0805"], note=f"1.1 V regulator output, {i + 1} of 2")
# 2.5 V: TI TLV73325PDBVR, 2.5 V fixed, 300 mA, within 1.4 % (LDO p6, p27), from 3.3 V: dropout 290 mV at most at
# 300 mA (p6) against 0.8 V of room. EN from PG_3V3 (high above 0.9 V, p6). 1 uF in and out (p4).
part("supply", "U", "channel:TLV73312P", "TLV73325PDBVR", FP["sot5"], datasheet=DS["TLV733P"], note="2.5 V regulator",
     by_name={"IN": "+3V3", "EN": "PG_3V3", "GND": "GND", "OUT": "+2V5", "NC": None})
C("supply", "1u", "+3V3", "GND", note="2.5 V regulator, input capacitor")
C("supply", "1u", "+2V5", "GND", note="2.5 V regulator, output capacitor")
# THE SENSOR SUPPLY: 5 V or 3.3 V for the encoders and Hall sensors, chosen by the FPGA (features.md, MkVI 4), and
# switched on and off with a current limit. A second TPS2116 in its manual mode (MUX p12 and p13): MODE held high by
# 100 kohm to 3.3 V, PR1 from the FPGA (SENS_5V_SEL): high takes VIN1 (5 V), low VIN2 (3.3 V). 100 kohm pulls SENS_5V_SEL
# low, so an FPGA that is not driving gets 3.3 V. (MODE must not come from the FPGA: MODE low with PR1 low passes the
# HIGHER input, MUX p10.) Then a TI TPS2553DBVR: on while EN is high (SENS_ON, pulled low by 100 kohm), current
# limited to 499 / 551 / 610 mA (least / typical / most) with 47.5 kohm on ILIM (LIM p16 eq. 1 to 3), retrying by
# itself after a short (LIM p15). Its FAULT output is open drain: 10 kohm to 3.3 V, to the FPGA.
part("supply", "U", "channel:TPS2116", "TPS2116DRLR", FP["mux"], datasheet=DS["TPS2116"], note="sensor supply selector",
     by_name={"VIN1": "+5V", "MODE": "MUXS_MODE", "PR1": "SENS_5V_SEL", "VIN2": "+3V3", "VOUT": "SENS_RAW", "GND": "GND", "ST": None})
R("supply", "100k", "+3V3", "MUXS_MODE", note="pull-up: sensor selector MODE")
R("supply", "100k", "SENS_5V_SEL", "GND", note="pull-down: sensor supply at 3.3 V by default")
C("supply", "1u", "SENS_RAW", "GND", note="sensor selector output")
part("supply", "U", "channel:TPS2553", "TPS2553DBVR", FP["sot6"], datasheet=DS["TPS2553"], note="sensor supply switch",
     by_name={"IN": "SENS_RAW", "GND": "GND", "EN": "SENS_ON", "FAULT": "SENS_FAULT_N", "ILIM": "SENS_ILIM", "OUT": "+V_SENS"})
R("supply", "47.5k 1%", "SENS_ILIM", "GND", note="sensor supply current limit")
R("supply", "100k", "SENS_ON", "GND", note="pull-down: sensor supply off by default")
R("supply", "10k", "+3V3", "SENS_FAULT_N", note="pull-up: sensor supply fault")
C("supply", "100n", "SENS_RAW", "GND", note="sensor supply switch input")
C("supply", "10u 10V", "+V_SENS", "GND", FP["C0805"], note="sensor supply output")

# ---------------------------------------------------------------- the brake resistor (chopper) and the holding brake
# THE CHOPPER: when braking pushes the bus up, a MOSFET joins an external resistor across it and burns the energy
# (lesson 04). The resistor is off the board, on two wire pads, bolted where its heat can go. The MOSFET is an
# IPB027N10N5. A second, with its gate tied to its source, is only a diode (its body diode, IFX p5) that carries the
# resistor's own inductance's current when the switch opens, so that the drain does not fly up.
# IT RUNS WITHOUT THE FPGA: an LM339LV comparator (the spare of the trip comparators below) watches VBUS through 2 x 162
# kohm over 10 kohm and switches the resistor on above about 57.4 V and off below about 55.5 V, with feedback giving the
# gap (blocks.py works the levels out from these values). Two resistors in series on top: at 75 V a single 0603 would
# have 73 V across it, at the edge of its 75 V rating (bom.md, problem 5). The FPGA can also switch it (CHOP_FPGA, pulled low); an
# SN74LVC1G32 joins the two. Both below the surge diode's 64.4 V and the gate driver's 75 V (SLVSDY6A p11), above a
# full battery's 50.4 V.
part("chopper", "J", "Connector_Generic:Conn_01x01", "BRAKE R +", FP["wire"], by_number={"1": "VBUS"}, note="brake resistor +")
part("chopper", "J", "Connector_Generic:Conn_01x01", "BRAKE R -", FP["wire"], by_number={"1": "CHOP_D"}, note="brake resistor -")
part("chopper", "Q", by_name={"D": "CHOP_D", "G": "CHOP_G", "S": "GND"}, note="chopper MOSFET", **fet)
part("chopper", "Q", by_name={"D": "VBUS", "G": "CHOP_D", "S": "CHOP_D"}, note="chopper freewheel (body diode)", **fet)
# The gate driver: TI UCC27524DR, two channels, 4.5 to 18 V, from the 12 V rail (GD p1). Inputs read 3.3 V logic (high
# above 2.3 V at most, GD p6) and have 120 kohm pull-downs (p7), so a floating input keeps its output low. EN pins have
# 200 kohm pull-ups (p7): tied to 3.3 V here so that a broken track cannot matter. Channel A drives the chopper through
# 4.7 ohm (no reference, design decision); channel B the holding brake. 1 uF and 100 nF at VDD (GD p16).
part("chopper", "U", "channel:UCC27524", "UCC27524DR", FP["soic8"], datasheet=DS["UCC27524"], note="chopper and brake gate driver",
     by_name={"VDD": "+12V", "GND": "GND", "INA": "CHOP_IN", "INB": "BRAKE_PWM", "ENA": "+3V3", "ENB": "+3V3", "OUTA": "CHOP_OUT", "OUTB": "BRAKE_G"})
R("chopper", "4.7", "CHOP_OUT", "CHOP_G", note="chopper gate resistor")
R("chopper", "10k", "CHOP_G", "GND", note="pull-down: chopper gate")
C("chopper", "1u 25V", "+12V", "GND", FP["C0805"], note="gate driver VDD, 1u")
C("chopper", "100n 25V", "+12V", "GND", note="gate driver VDD, 100n")
part("chopper", "U", "channel:SN74LVC1G32", "SN74LVC1G32DBVR", FP["sot5"], datasheet=DS["SN74LVC1G32"], note="chopper OR gate",
     by_name={"A": "OV_HW", "B": "CHOP_FPGA", "Y": "CHOP_IN", "VCC": "+3V3", "GND": "GND"})
C("chopper", "100n", "+3V3", "GND", note="chopper OR gate decoupling")
R("chopper", "100k", "CHOP_FPGA", "GND", note="pull-down: chopper off unless the FPGA asks")
# The over-voltage comparator's inputs: VBUS x 10 / 334 on IN-, and on IN+ a reference from 3.3 V through 10 kohm over
# 10.5 kohm, with 280 kohm of feedback from the output. Output low (pulled down) while VBUS is high. Both inputs stay
# between ground and the supply, the comparator's range (CMP p12, p20). A Schmitt inverter turns the
# slow rising edge of the open-drain output into a clean OV_HW, high while the chopper should run (the OR gate wants
# edges faster than 10 ns/V: OR p5).
R("chopper", "162k", "VBUS", "OV_MID", note="bus over-voltage divider, upper 1")
R("chopper", "162k", "OV_MID", "OV_SENSE", note="bus over-voltage divider, upper 2")
R("chopper", "10k", "OV_SENSE", "GND", note="bus over-voltage divider, lower")
C("chopper", "1n", "OV_SENSE", "GND", note="bus over-voltage filter")
R("chopper", "10k", "+3V3", "OV_REF", note="over-voltage reference, upper")
R("chopper", "10.5k", "OV_REF", "GND", note="over-voltage reference, lower")
R("chopper", "280k", "OV_N", "OV_REF", note="over-voltage hysteresis")
R("chopper", "10k", "+3V3", "OV_N", note="pull-up: over-voltage comparator")
part("chopper", "U", "channel:SN74LVC1G14", "SN74LVC1G14DBVR", FP["sot5"], datasheet=DS["SN74LVC1G14"], note="over-voltage, Schmitt inverter",
     by_name={"A": "OV_N", "Y": "OV_HW", "VCC": "+3V3", "GND": "GND", "N.C.": None})
C("chopper", "100n", "+3V3", "GND", note="over-voltage inverter decoupling")
# THE HOLDING BRAKE: a spring brake on a joint, released while its coil has current (features.md row Y). The coil hangs
# between VBUS and a TI CSD19538Q3A (100 V, 59 milliohm at 10 V, QB p1, p3) switched by the FPGA's BRAKE_PWM through the
# driver's channel B. Its voltage is set by the duty: a 24 V coil on a 48 V battery wants about half. A 100 V 1 A
# Schottky across the coil carries its current when the switch opens. With the FPGA not driving, the coil is off and
# the brake holds. Connector: JST XH, 250 V and 3 A (XH p1). NOT VERIFIED: no fuse in the coil's path; a short in the
# brake's wires would take the MOSFET with it (the battery switch trips only at 75 A).
part("chopper", "J", "Connector_Generic:Conn_01x03", "HOLDING BRAKE", FP["xh3"], by_number={"1": "VBUS", "2": None, "3": "BRAKE_LO"}, note="holding brake connector")
part("chopper", "Q", "channel:CSD19538Q3A", "CSD19538Q3A", FP["dnh"], datasheet=DS["CSD19538Q3A"], note="holding brake MOSFET",
     by_name={"S": "GND", "G": "BRAKE_G", "D": "BRAKE_LO"})
part("chopper", "D", "Device:D_Schottky", "MBRA1H100T3G 100V 1A", FP["D"], by_number={"1": "VBUS", "2": "BRAKE_LO"}, note="holding brake flyback diode")

# ---------------------------------------------------------------- the hardware overcurrent trip
# Feature 7 of features.md: an overcurrent trip that works without the FPGA. The gate driver's own trip cannot see 60 A
# on these shunts (lesson 08). So six comparators watch the three filtered current readings (CURR_A, B, C, after 1 kohm
# and 1 nF), two per phase: above 2.447 V or below 0.853 V, which is +-80 A (INA240 gain 20 x 0.5 milliohm = 10 mV/A
# about half the 3.3 V supply, SBOS662C p3 and p14). The thresholds come from the same 3.3 V through 10 kohm, 18.7 kohm
# and 10 kohm, so they move with it as the amplifiers' middle does. Two LM339LV (CMP), open-drain outputs joined: any
# one pulls OC_N low. Two Schmitt inverters clean the edge. Low OC_N_CLEAN presets an SN74LVC1G74 flip-flop (FF p10):
# Q high = TRIP (to the FPGA), Q_N low = TRIP_OK low, which takes the gate driver's ENABLE low through the sixth AND
# gate. It stays tripped until the FPGA clocks the flip-flop (TRIP_RESET rising, D tied low) with the current back in
# range. NOT VERIFIED: the flip-flop's state at power-up (FF says nothing); either way the FPGA must clock it before it
# can run the motor, and until then the driver may stay off.
R("trip", "10k", "+3V3", "OC_HI_REF", note="trip thresholds, top")
R("trip", "18.7k", "OC_HI_REF", "OC_LO_REF", note="trip thresholds, middle")
R("trip", "10k", "OC_LO_REF", "GND", note="trip thresholds, bottom")
C("trip", "100n", "OC_HI_REF", "GND", note="trip threshold filter, high")
C("trip", "100n", "OC_LO_REF", "GND", note="trip threshold filter, low")
# Comparator k: its output is low when IN+ < IN-. Over-current upward: the reading on IN-, the high threshold on IN+.
# Downward: the reading on IN+, the low threshold on IN-.
cmp1 = {"V+": "+3V3", "GND": "GND", "OUT1": "OC_N", "OUT2": "OC_N", "OUT3": "OC_N", "OUT4": "OC_N",
        "IN1+": "OC_HI_REF", "IN1-": "CURR_A", "IN2+": "CURR_A", "IN2-": "OC_LO_REF", "IN3+": "OC_HI_REF", "IN3-": "CURR_B", "IN4+": "CURR_B", "IN4-": "OC_LO_REF"}
part("trip", "U", "channel:LM339LV", "LM339LVPWR", FP["pw14"], datasheet=DS["LM339LV"], note="trip comparators 1", by_name=cmp1)
C("trip", "100n", "+3V3", "GND", note="trip comparators 1 decoupling")
# THE HARDWARE OVER-VOLTAGE TRIP (2026-12-06; audit 1.6 and 1.2). The fourth comparator of the second chip was spare. It
# now watches the same divided bus voltage as the brake resistor's comparator (OV_SENSE, VBUS x 10 / 334) against a level
# of its own: 3.3 V through 10 kohm over 12.1 kohm, 1.807 V, which is 60.3 V on the bus. Its output joins the overcurrent
# line OC_N, so over-voltage trips the same latch: the six switch commands go low, ENABLE goes low, and it stays so until
# the FPGA clocks the latch. The brake resistor's level (57.4 V) and this one are both fractions of the same 3.3 V, so
# they keep their order whatever the rail does; the trip is 58.9 to 62.0 V over the rail's range, under the 64.4 V at
# which the surge diode may start (blocks.py checks all three, with the resistors' tolerance). With no brake resistor
# fitted, this is what stops the bridge pumping the bus up. It does not discharge the bus: nothing but the surge diode does.
cmp2 = {"V+": "+3V3", "GND": "GND", "OUT1": "OC_N", "OUT2": "OC_N", "OUT3": "OV_N", "OUT4": "OC_N",
        "IN1+": "OC_HI_REF", "IN1-": "CURR_C", "IN2+": "CURR_C", "IN2-": "OC_LO_REF", "IN3+": "OV_REF", "IN3-": "OV_SENSE", "IN4+": "OV_TRIP_REF", "IN4-": "OV_SENSE"}
part("trip", "U", "channel:LM339LV", "LM339LVPWR", FP["pw14"], datasheet=DS["LM339LV"], note="trip comparators 2 and over-voltage", by_name=cmp2)
C("trip", "100n", "+3V3", "GND", note="trip comparators 2 decoupling")
R("trip", "3.3k", "+3V3", "OC_N", note="pull-up: overcurrent line")   # 1 mA, the most TI recommends for a pull-up (CMP p19)
R("trip", "10k", "+3V3", "OV_TRIP_REF", note="over-voltage trip level, upper")    # until 2026-12-06 the spare comparator's pull-up: the same part, a new job
part("trip", "U", "channel:SN74LVC1G14", "SN74LVC1G14DBVR", FP["sot5"], datasheet=DS["SN74LVC1G14"], note="trip, Schmitt inverter 1",
     by_name={"A": "OC_N", "Y": "OC", "VCC": "+3V3", "GND": "GND", "N.C.": None})
C("trip", "100n", "+3V3", "GND", note="trip inverter 1 decoupling")
part("trip", "U", "channel:SN74LVC1G14", "SN74LVC1G14DBVR", FP["sot5"], datasheet=DS["SN74LVC1G14"], note="trip, Schmitt inverter 2",
     by_name={"A": "OC", "Y": "OC_N_CLEAN", "VCC": "+3V3", "GND": "GND", "N.C.": None})
C("trip", "100n", "+3V3", "GND", note="trip inverter 2 decoupling")
part("trip", "U", "channel:SN74LVC1G74", "SN74LVC1G74DCTR", FP["gate8"], datasheet=DS["SN74LVC1G74"], note="trip latch",
     by_name={"CLK": "TRIP_RESET", "D": "GND", "PRE_N": "OC_N_CLEAN", "CLR_N": "+3V3", "Q": "TRIP", "Q_N": "TRIP_OK", "VCC": "+3V3", "GND": "GND"})
C("trip", "100n", "+3V3", "GND", note="trip latch decoupling")
R("trip", "10k", "TRIP_RESET", "GND", note="pull-down: trip reset")
part("trip", "U", "channel:SN74LVC1G08", "SN74LVC1G08DBVR", FP["sot5"], datasheet=DS["SN74LVC1G08"], note="enable gate 6: no trip",
     by_name={"A": "EN_NO_USB", "B": "TRIP_OK", "Y": "EN", "VCC": "+3V3", "GND": "GND"})
C("trip", "100n", "+3V3", "GND", note="enable gate 6 decoupling")

# ---------------------------------------------------------------- the position sensors
# TWO ENCODER PORTS (features.md row P: one on the motor, one on the joint). Each JST GH 10-pin (5 V class, 1 A: GH p1):
# 1 sensor supply, 2 ground, 3/4 A+/A-, 5/6 B+/B-, 7/8 Z+/Z- (also the data line of an SSI or BiSS absolute encoder), 9/10
# CLK+/CLK- (the clock such an encoder needs). Receivers: TI AM26LV32EIPWR, four per chip, 3.3 V, inputs to +-7 V common
# mode with 200 mV thresholds (RX p1, p5); enabled for good (G high, G_N low). Port 1 on the first receiver, port 2 on
# the second; each chip's fourth receiver is unused, its inputs left open. Clock drivers: TI AM26LV31EIPWR,
# one for both ports (channels 1 and 2; 3 and 4 unused, inputs to ground).
# Each received pair has 120 ohm across it through a solder jumper that is made at the factory (for differential
# encoders), and a bias: + up by 4.7 kohm, - held at 1.65 V by 4.7 kohm each way. Cut the jumper and a single-ended
# encoder (A, B, Z against ground, open collector or 3.3 V push-pull) works on the + pins alone. NOT COVERED: with the
# jumper made and the cable unplugged the receiver's output is undefined (RX p2, p9: fail-safe only for OPEN inputs);
# the FPGA must judge a missing encoder from the signals. sensors.py checks the bias levels.
part("encoder", "U", "channel:AM26LV31E", "AM26LV31EIPWR", FP["pw16"], datasheet=DS["AM26LV31E"], note="encoder clock drivers",
     by_name={"1A": "ENC1_CLK", "1Y": "ENC1_CLK_P", "1Z": "ENC1_CLK_N", "2A": "ENC2_CLK", "2Y": "ENC2_CLK_P", "2Z": "ENC2_CLK_N",
              "3A": "GND", "3Y": None, "3Z": None, "4A": "GND", "4Y": None, "4Z": None, "G": "+3V3", "G_N": "GND", "VCC": "+3V3", "GND": "GND"})
C("encoder", "100n", "+3V3", "GND", note="clock drivers decoupling")
for port in (1, 2):
    pins = {"1": "+V_SENS", "2": "GND", "3": f"ENC{port}_AP", "4": f"ENC{port}_AN", "5": f"ENC{port}_BP", "6": f"ENC{port}_BN",
            "7": f"ENC{port}_ZP", "8": f"ENC{port}_ZN", "9": f"ENC{port}_CLK_P", "10": f"ENC{port}_CLK_N", "MP": "GND"}
    part("encoder", "J", "Connector_Generic_MountingPin:Conn_01x10_MountingPin", f"ENCODER {port}", FP["gh10"], by_number=pins, note=f"encoder {port} connector")
    rx = {"G": "+3V3", "G_N": "GND", "VCC": "+3V3", "GND": "GND"}
    for ch, sig in ((1, "A"), (2, "B"), (3, "Z"), (4, "SPARE")):
        p_net, n_net = (f"ENC{port}_{sig}P", f"ENC{port}_{sig}N") if sig != "SPARE" else (f"ENC{port}_SPP", f"ENC{port}_SPN")
        rx.update({f"{ch}A": p_net, f"{ch}B": n_net, f"{ch}Y": f"ENC{port}_{sig}" if sig != "SPARE" else None})
        if sig != "SPARE":
            part("encoder", "JP", "Jumper:SolderJumper_2_Bridged", "made: cut for single-ended", FP["jumper"], by_number={"1": p_net, "2": f"ENC{port}_{sig}T"},
                 note=f"encoder {port} {sig} termination jumper")
            R("encoder", "120", f"ENC{port}_{sig}T", n_net, note=f"encoder {port} {sig} termination")
        if sig == "SPARE":
            rx.update({f"{ch}A": None, f"{ch}B": None})    # unused: left open, which the receiver is fail-safe for (RX p2, p9)
            continue
        R("encoder", "4.7k", "+3V3", p_net, note=f"encoder {port} {sig} bias, +")
        R("encoder", "4.7k", "+3V3", n_net, note=f"encoder {port} {sig} bias, - upper")
        R("encoder", "4.7k", n_net, "GND", note=f"encoder {port} {sig} bias, - lower")
    part("encoder", "U", "channel:AM26LV32E", "AM26LV32EIPWR", FP["pw16"], datasheet=DS["AM26LV32E"], note=f"encoder {port} receivers", by_name=rx)
    C("encoder", "100n", "+3V3", "GND", note=f"encoder {port} receivers decoupling")
# THE HALL SENSORS AND THE MOTOR'S THERMISTOR: one JST GH 6-pin, as the VESC's sensor port carries them (row 9 of
# features.md): 1 sensor supply, 2 ground, 3/4/5 Hall A/B/C, 6 the thermistor (TEMP_MOTOR_IN, the sensing block's
# 10 kohm pull-up and 1 kohm). Hall outputs are usually open collector: 4.7 kohm up to 3.3 V, then 1 kohm and 1 nF.
# A SENSOR ON THE 5 V SUPPLY MAY DRIVE ITS LINE TO 5 V (2026-12-06; audit 1.3). The board offers the sensors 5 V, and a
# sensor that drives its output, or has its own pull-up, then puts 5 V on the line. The FPGA's pins may not go above
# 3.63 V (DS p51 table 3.1). Until 2026-12-06 the filtered line went straight to the FPGA, and this note said the
# TPD4E1U06 "would clamp" it. It does not: it stands off 5.5 V and breaks down at 6.5 V or more (ESD p1, p5); it is there
# for static only. So each line now passes through an SN74LVC1G14 Schmitt inverter (three, added at the end of this
# file), whose input may be at 5.5 V whatever its supply (SCES218AA p6) and which is content with the filter's slow
# edge (p10). The FPGA's nets are therefore HALL_x_N: LOW while the sensor's line is high. A 5 V sensor also pushes
# (5 - 3.3) / 4.7 kohm = 0.36 mA per line back into the 3.3 V rail through the pull-up, which the rail's own load takes.
# NOT VERIFIED against a real sensor.
part("encoder", "J", "Connector_Generic_MountingPin:Conn_01x06_MountingPin", "HALL", FP["gh6"], note="Hall sensor connector",
     by_number={"1": "+V_SENS", "2": "GND", "3": "HALL_A_IN", "4": "HALL_B_IN", "5": "HALL_C_IN", "6": "TEMP_MOTOR_IN", "MP": "GND"})
part("encoder", "U", "channel:TPD4E1U06", "TPD4E1U06DBVR", FP["sot6"], datasheet=DS["TPD4E1U06"], note="Hall and thermistor protection diodes",
     by_name={"D1+": "HALL_A_IN", "D1-": "HALL_B_IN", "D2+": "HALL_C_IN", "D2-": "TEMP_MOTOR_IN", "GND": "GND", "NC": None})
for h in "ABC":
    R("encoder", "4.7k", "+3V3", f"HALL_{h}_IN", note=f"Hall {h} pull-up")
    R("encoder", "1k", f"HALL_{h}_IN", f"HALL_{h}_F", note=f"Hall {h} series")
    C("encoder", "1n", f"HALL_{h}_F", "GND", note=f"Hall {h} filter")
# TWO LIMIT SWITCHES (features.md row V): JST GH 4-pin, 1 LIM1, 2 ground, 3 LIM2, 4 ground. 4.7 kohm up, 1 kohm and
# 10 nF into the FPGA, and a TPD4E1U06 (two of its four diodes used). Wire them NORMALLY CLOSED: closed reads low, and an
# open switch or a broken wire reads high, which the FPGA must take as "at the limit". Design decision.
part("encoder", "J", "Connector_Generic_MountingPin:Conn_01x04_MountingPin", "LIMITS", FP["gh4"], note="limit switch connector",
     by_number={"1": "LIM1_IN", "2": "GND", "3": "LIM2_IN", "4": "GND", "MP": "GND"})
part("encoder", "U", "channel:TPD4E1U06", "TPD4E1U06DBVR", FP["sot6"], datasheet=DS["TPD4E1U06"], note="limit switch protection diodes",
     by_name={"D1+": "LIM1_IN", "D1-": "LIM2_IN", "D2+": "GND", "D2-": "GND", "GND": "GND", "NC": None})
for n in (1, 2):
    R("encoder", "4.7k", "+3V3", f"LIM{n}_IN", note=f"limit {n} pull-up")
    R("encoder", "1k", f"LIM{n}_IN", f"LIM{n}", note=f"limit {n} series")
    C("encoder", "10n", f"LIM{n}", "GND", note=f"limit {n} filter")

# ---------------------------------------------------------------- force, motion, identity
# FORCE (features.md row W: "an amplifier and a converter per channel"): a strain-gauge bridge (a load cell) read by a
# TI ADS1220, 24 bits (ADC24 p1). The bridge is fed from 3.3 V (pin 1 of its connector, BRIDGE_EXC, through a ferrite
# bead from the board's 3.3 V) and the converter's reference is taken from the same two wires (REFP0 to BRIDGE_EXC,
# REFN0 to ground), so the reading is a ratio and the supply's drift cancels (ADC24 p62, the bridge example). The
# signal pair comes in on AIN1 and AIN2 through 1 kohm each, with 10 nF across and 1 nF to ground on each (no
# reference: design decision, about 8 kHz differential). Its own SPI bus with the motion sensor (S_SCLK, S_MOSI, S_MISO),
# chip select CS_LOAD, DRDY_N to the FPGA. AVDD and DVDD 3.3 V, 100 nF and 1 uF each.
# The 0 to 3.3 V input that was on its own header comes in on pin 5 of the same connector (FORCE_IN, to converter 2).
# JST GH 6-pin: 1 BRIDGE_EXC, 2 SIG+, 3 SIG-, 4 ground, 5 FORCE_IN (0 to 3.3 V), 6 ground.
part("sensors", "J", "Connector_Generic_MountingPin:Conn_01x06_MountingPin", "FORCE", FP["gh6"], note="force sensor connector",
     by_number={"1": "BRIDGE_EXC", "2": "BRIDGE_P_IN", "3": "BRIDGE_N_IN", "4": "GND", "5": "FORCE_IN", "6": "GND", "MP": "GND"})
part("sensors", "FB", "Device:FerriteBead", "600R 0.5A", FP["bead"], by_number={"1": "+3V3", "2": "BRIDGE_EXC"}, note="ferrite bead, bridge supply")
C("sensors", "1u", "BRIDGE_EXC", "GND", note="bridge supply capacitor")
R("sensors", "1k", "BRIDGE_P_IN", "BRIDGE_P", note="bridge signal +, series")
R("sensors", "1k", "BRIDGE_N_IN", "BRIDGE_N", note="bridge signal -, series")
C("sensors", "10n C0G", "BRIDGE_P", "BRIDGE_N", note="bridge signal filter, across")
C("sensors", "1n C0G", "BRIDGE_P", "GND", note="bridge signal filter, +")
C("sensors", "1n C0G", "BRIDGE_N", "GND", note="bridge signal filter, -")
part("sensors", "U", "channel:ADS1220", "ADS1220IPWR", FP["pw16"], datasheet=DS["ADS1220"], note="force converter",
     by_name={"SCLK": "S_SCLK", "CS_N": "CS_LOAD", "CLK": "GND", "DGND": "GND", "AVSS": "GND", "AIN3/REFN1": "GND", "AIN2": "BRIDGE_N",
              "REFN0": "GND", "REFP0": "BRIDGE_EXC", "AIN1": "BRIDGE_P", "AIN0/REFP1": "GND", "AVDD": "+3V3", "DVDD": "+3V3",
              "DRDY_N": "LOAD_DRDY", "DOUT/DRDY_N": "S_MISO", "DIN": "S_MOSI"})
for what in ("AVDD", "DVDD"):
    C("sensors", "100n", "+3V3", "GND", note=f"force converter {what}, 100n")
    C("sensors", "1u", "+3V3", "GND", note=f"force converter {what}, 1u")
R("sensors", "2.2k", "+3V3", "CS_LOAD", note="pull-up: CS_LOAD not selected while the FPGA is not driving")
# MOTION (features.md MkVI 9): TDK ICM-42688-P, gyroscope and accelerometer, 4-wire SPI (IMU p20): VDD and VDDIO 3.3 V,
# 100 nF and 2.2 uF on VDD, 10 nF on VDDIO (IMU p22). Pin 7 (RESV) to ground (p20); pin 11 to ground as in the typical
# circuit (p21). INT1 and INT2 (pin 9, also the optional clock input) to the FPGA, with 10 kohm pull-ups: after reset they
# are open drain (IMU p65). On every channel board; the robot needs one, fitted where the board is rigid on the body.
# NOT VERIFIED: TDK gives no land pattern (KiCad's LGA-14 is used: its pad centres match IMU p54), and nothing on keeping
# it away from heat and stress, which matter to a balancing robot.
part("sensors", "U", "channel:ICM-42688-P", "ICM-42688-P", FP["lga14"], datasheet=DS["ICM-42688-P"], note="motion sensor",
     by_number={"1": "S_MISO", "2": None, "3": None, "4": "IMU_INT1", "5": "+3V3", "6": "GND", "7": "GND", "8": "+3V3", "9": "IMU_INT2",
                "10": None, "11": "GND", "12": "CS_IMU", "13": "S_SCLK", "14": "S_MOSI"})
C("sensors", "100n", "+3V3", "GND", note="motion sensor VDD, 100n")
C("sensors", "2.2u", "+3V3", "GND", note="motion sensor VDD, 2.2u")
C("sensors", "10n", "+3V3", "GND", note="motion sensor VDDIO, 10n")
R("sensors", "2.2k", "+3V3", "CS_IMU", note="pull-up: CS_IMU not selected while the FPGA is not driving")
R("sensors", "10k", "+3V3", "IMU_INT1", note="pull-up: motion sensor interrupt 1")
R("sensors", "10k", "+3V3", "IMU_INT2", note="pull-up: motion sensor interrupt 2")
# IDENTITY (features.md row Z): Microchip 24AA025E48T-E/OT, 2 kbit with a factory-written, unique 48-bit number at 0xFA to
# 0xFF in a part of the memory that cannot be written (ID p9, p14). I2C at address 0x50 with A0 and A1 low (p6). 4.7 kohm
# pull-ups (ID p6 gives 2 kohm for 400 kHz; 100 kHz is enough here: design decision). 100 nF.
part("sensors", "U", "channel:24AA025E48", "24AA025E48T-E/OT", FP["ot6"], datasheet=DS["24AA025E48"], note="identity memory",
     by_name={"SCL": "ID_SCL", "SDA": "ID_SDA", "A0": "GND", "A1": "GND", "VSS": "GND", "VCC": "+3V3"})
C("sensors", "100n", "+3V3", "GND", note="identity memory decoupling")
R("sensors", "4.7k", "+3V3", "ID_SCL", note="pull-up: identity clock")
R("sensors", "4.7k", "+3V3", "ID_SDA", note="pull-up: identity data")

# ---------------------------------------------------------------- the logic side: CAN protection and the tip connector
# CAN PROTECTION: TI ESD2CAN24DBZRQ1, two clamping diodes for CAN high and low, 24 V working (CANESD p1), at the
# connectors. THE TIP CONNECTOR (features.md row Q, "swappable tips"): Claude's reading, for the owner to confirm (decisions
# 33): a tip is one more node on the CAN bus, so the connector carries the logic side's 5 V, its ground and the two bus
# wires. JST GH 4-pin (5 V class).
part("logic", "D", "channel:ESD2CAN24", "ESD2CAN24DBZRQ1", FP["dbz"], datasheet=DS["ESD2CAN24"], note="CAN protection diodes",
     by_number={"1": "CANH", "2": "CANL", "3": "GND_F"})
part("logic", "J", "Connector_Generic_MountingPin:Conn_01x04_MountingPin", "TIP", FP["gh4"], note="tip connector",
     by_number={"1": "+5V_F", "2": "GND_F", "3": "CANH", "4": "CANL", "MP": "GND_F"})

# ================================================================ THE AUDIT FIXES (2026-12-06)
# The audit of 2026-12-06 (../reviews/full-audit-2026-12-06.md) found faults in the circuit. The owner: "fix every
# single one". The parts those fixes add are here, after every other part, so that those keep their names; what each
# is for is told where its circuit is described above. Short names for the documents (PDF pages; all in
# ../datasheet-log.md, "The audit fixes"):
#   SW1 = Nexperia BAS16 series, product data sheet         ZD = Nexperia BZX84 series, product data sheet
#   AND2 = TI SN74LVC2G08, SCES198       INV = TI SN74LVC1G14, SCES218       DRV = TI DRV8353, SLVSDY6A

# ---- 1.1 the power button: the hold gate reaches ON_REQ through a diode (see "ON AND OFF" in the battery entry)
# BAS16 in SOT-23: pin 1 anode, pin 3 cathode, pin 2 not connected (SW1 p2). 100 V; 30 nA of leakage at 25 V and 25 C,
# 30 uA at 150 C (p6): with the gate low and the button pressed it has at most 4.9 V across it, and even 30 uA is a
# sixth of the 190 uA the button's dividers carry.
part("entry", "D", "channel:BAS16", "BAS16", FP["sot23"], datasheet=DS["BAS16"], note="power hold diode",
     by_name={"A": "HOLD_OUT", "K": "ON_REQ", "NC": None})
# ---- 1.2 the reverse-battery MOSFET's gate clamp (see "THE REVERSE-BATTERY MOSFET")
# BZX84-C15 in SOT-23: pin 1 anode, pin 3 cathode (ZD p2). 13.8 to 15.6 V at 5 mA; 0.05 uA of leakage at 10.5 V (p6);
# 250 mW (p4). At the 12.5 V a full battery puts on the gate it is below its knee: NOT VERIFIED how much it draws there
# (the datasheet gives leakage at 10.5 V only); every microamp lowers the gate by 0.25 V, and the MOSFET is fully on
# from 6 V (IFX p4).
part("entry", "D", "channel:BZX84", "BZX84-C15", FP["sot23"], datasheet=DS["BZX84"], note="reverse MOSFET gate clamp",
     by_name={"A": "GND", "K": "REV_GATE", "NC": None})

# ---- 1.6 the second half of each voltage divider's upper resistor (see the sensing block)
for p in PHASES:
    R("sense2", "41.2k", f"SENS_MID_{p}", f"SENS_{p}", note=f"phase voltage divider {p}, upper 2")
R("sense2", "41.2k", "VBUS_SENSE_MID", "VBUS_SENSE", note="bus voltage divider, upper 2")
# ---- 1.7 the converters' reference filter (see the two converters in the sensing block)
# 2.2 ohm from the 3.3 V rail, with the two 1 uF AVDD capacitors: 1 / (2 pi x 2.2 ohm x 2 uF) = 36 kHz, so the 3.3 V
# regulator's 1.5 MHz ripple (TLV62569 p4) arrives about 40 times smaller. Each converter draws 0.55 mA at most (SBAS979C
# p6): 2.4 mV across the resistor, which the firmware's zero-current reading takes out (firmware-notes.md). A resistor,
# not a ferrite bead: a bead and 2 uF ring. Value: design decision.
R("sense2", "2.2", "+3V3", "+3V3_ADC", note="converter reference filter")
# ---- 1.6 the over-voltage trip's level (see "THE HARDWARE OVER-VOLTAGE TRIP" in the trip block)
R("trip", "12.1k", "OV_TRIP_REF", "GND", note="over-voltage trip level, lower")
C("trip", "100n", "OV_TRIP_REF", "GND", note="over-voltage trip level filter")
# ---- 1.4 the pull-up on the 5 V switch-over's status pin (see the bridge's oscillator in the USB block)
R("supply", "10k", "+3V3", "USB_POWERED", note="pull-up: cable is powering the board")

# ---- 1.5 THE TRIP GATES: a trip takes the six switch commands low by itself
# Until 2026-12-06 every hardware stop acted only on the gate driver's ENABLE pin. TI gives one time for that pin: up to
# 1 ms to reach sleep (DRV p12, tSLEEP), with the gates then held by a resistor, and it says nothing of how soon the
# MOSFETs are off. ENABLE low also resets every register (DRV p53). So the overcurrent and over-voltage trip now ALSO
# takes the six commands low, each through an AND gate with TRIP_OK: three SN74LVC2G08 (AND2), between the FPGA's INH_x
# and INL_x and the driver's pins (DRV_INH_x, DRV_INL_x). With both commands of a phase low the driver turns both MOSFETs
# off through its ordinary gate drive, 200 ns after the command (DRV p12, tPD, typical), without going to sleep and
# without losing its registers. The gate adds 4.7 ns at most (AND2 p1). ENABLE still falls too, as the slower second
# line. The watchdog, the stop line and the USB lock-out still act on ENABLE alone: none of them is racing a fault current.
# With no 3.3 V the gates' outputs let go (Ioff, AND2 p1) and the driver's own 100 kohm pull-downs hold its inputs low
# (DRV p12). The pull-downs on INH_x and INL_x (FPGA block) now hold the GATES' inputs low while the FPGA is not driving.
# NOT VERIFIED: that the driver is in its six-input mode after a reset (the registers' defaults were not re-read here;
# firmware-notes.md sets the mode), in which two low inputs mean "both off".
for p in PHASES:
    part("tripgate", "U", "channel:SN74LVC2G08", "SN74LVC2G08DCTR", FP["gate8"], datasheet=DS["SN74LVC2G08"], note=f"trip gates {p}",
         by_name={"1A": f"INH_{p}", "1B": "TRIP_OK", "1Y": f"DRV_INH_{p}", "2A": f"INL_{p}", "2B": "TRIP_OK", "2Y": f"DRV_INL_{p}", "VCC": "+3V3", "GND": "GND"})
    C("tripgate", "100n", "+3V3", "GND", note=f"trip gates {p} decoupling")

# ---- 1.3 the Hall lines' Schmitt inverters (see "THE HALL SENSORS" in the position sensors block)
for h in "ABC":
    part("hall", "U", "channel:SN74LVC1G14", "SN74LVC1G14DBVR", FP["sot5"], datasheet=DS["SN74LVC1G14"], note=f"Hall {h} Schmitt inverter",
         by_name={"A": f"HALL_{h}_F", "Y": f"HALL_{h}_N", "VCC": "+3V3", "GND": "GND", "N.C.": None})
    C("hall", "100n", "+3V3", "GND", note=f"Hall {h} inverter decoupling")

# ---- 1.7 the logic side: the stop line's resistor and clamp, and the 5 V surge diode (see "AGAINST A WRONG PLUG")
R("logic", "4.7k", "RUN_F_IN", "RUN_F", note="stop line series resistor")
part("logic", "D", "channel:BZX84", "BZX84-C5V1", FP["sot23"], datasheet=DS["BZX84"], note="stop line clamp",
     by_name={"A": "GND_F", "K": "RUN_F", "NC": None})
part("logic", "D", "Device:D_TVS", "SMBJ5.0A", FP["smb"], by_number={"1": "+5V_F", "2": "GND_F"}, datasheet=DS["SMBJ"], note="logic supply surge diode")

# ---- 2.1 MOUNTING HOLES, ALIGNMENT MARKS AND TEST POINTS (audit 2.1). The board had none of the three.
# SIX HOLES for M3 screws, 3.2 mm, not plated and joined to nothing: the back of the board is pressed on the robot's
# frame through an insulating pad, and a plated hole would join the frame to the battery's negative through the screw.
# Four near the corners and two beside the power stage, where the heat is. layout.py keeps copper on every layer 3.6 mm
# from each hole's centre, for the screw's head. No reference for the hole size or the count: design decision.
for i in range(6):
    part("mech", "H", "Mechanical:MountingHole", "M3", FP["hole"], note=f"mounting hole {i + 1}")
# THREE ALIGNMENT MARKS ("fiducials"): bare copper dots the assembly machine finds with its camera to learn where the
# board is. Three, not in a line, on the side that carries the parts. 1 mm dot in a 2 mm opening: KiCad's footprint.
for i in range(3):
    part("mech", "FID", "Mechanical:Fiducial", "Fiducial", FP["fiducial"], note=f"alignment mark {i + 1}")
# TEST POINTS: a 1 mm bare pad on each net a probe is most often wanted on: the rails, the enable chain, the trip, the
# power-on line, the clocks, the current readings. None at battery voltage: a probe slips. Which nets: design decision.
TEST_POINTS = ["GND", "+3V3", "+1V1", "+2V5", "+5V", "+12V", "EN", "TRIP", "TRIP_OK", "WDT_OK", "nFAULT", "ON_REQ", "POWER_HOLD",
               "CLK12", "DONE", "CURR_A", "CURR_B", "CURR_C", "VBUS_SENSE", "IMON", "OV_SENSE", "CAN_TX", "CAN_RX"]
for net in TEST_POINTS:
    part("test", "TP", "Connector:TestPoint", net, FP["tp"], by_number={"1": net}, note=f"test point {net}")
