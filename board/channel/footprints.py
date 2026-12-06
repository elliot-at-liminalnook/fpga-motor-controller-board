#!/usr/bin/env python3
"""Writes the project's own footprints into channel.pretty/. Run it again after changing a number here.

A footprint is the copper pattern a part is soldered to. KiCad's library has thousands, but two of
ours did not match the maker's drawing, and a third (the current amplifier's) was close but not TI's (../reviews/footprint-and-pin-review.md, findings 2 and 4):
the MOSFET's was drawn for Infineon's package and the gate driver's for an Analog Devices one.
These two follow TI's own "land pattern" (the maker's suggested footprint) instead.

Every dimension below is in mm and carries the datasheet page it was read from (PDF page numbers).
check.py section 6 holds the same numbers typed a second time and compares them with the board.

Words: a "pad" or "land" is one piece of copper. "Paste" is the solder paste printed through a steel
stencil before the parts are placed; the stencil's openings are often smaller than the pads.
"Courtyard" is the area no other part may enter. "Pitch" is the distance from one pin to the next.

Not covered: the solder mask opening is KiCad's default round each pad, not taken from the drawings,
and nothing here has been soldered. Both footprints need the owner's eye before any order.
"""
import pathlib

LIBRARY = pathlib.Path(__file__).parent / "channel.pretty"
FET_NAME = "TI_Q5B_SON-8_5x6mm_P1.27mm"                       # for the CSD19532Q5B (kept, no longer on the board)
D2PAK_NAME = "TI_KTT0002A_TO-263-2_D2PAK"                       # for the CSD19536KTT: the bridge MOSFET 2026-11-27 to 11-30 (decisions.md, 29), now the battery switch only (34)
DRV_NAME = "QFN-48-1EP_7x7mm_P0.5mm_EP4.6x4.975mm_TI_RGZ0048L"  # for the DRV8353RS; layout.py looks for names starting "QFN-48"
AMP_NAME = "TI_PW0008A_TSSOP-8_4.4x3mm_P0.65mm"               # for the INA240A1 current amplifiers
ADC_NAME = "TI_RTE0016C_WQFN-16_3x3mm_P0.5mm_EP1.68mm"        # for the ADS7038 converters
SW_NAME = "TI_DBV0005A_SOT-23-5"                               # for the SN74LVC1G66 switches
ISO_NAME = "TI_DW0016B_SOIC-16W_7.5x10.3mm_P1.27mm"            # for the ISO7760 / ISO7761 isolators
CAN_NAME = "Panasonic_G16_CP_Elec_10x16.5"                       # for the EEHZS1K101UP bulk capacitors
GATE_NAME = "TI_DCT0008A_SSOP-8_3x3mm_P0.65mm"                    # for the SN74LVC1G123 watchdog and the SN74LVC2G08 gates
SOT6_NAME = "TI_DBV0006A_SOT-23-6"                                # for the TPS22918 supply switch
SOIC8_NAME = "TI_D0008A_SOIC-8_3.9x4.9mm_P1.27mm"                 # for the TCAN1044AV CAN driver
FPGA_NAME = "QFN-48-1EP_7x7mm_P0.5mm_EP5.35x5.35mm_Lattice_SG48"  # for the iCE40UP5K; layout.py looks for names starting "QFN-48"
FLASH_NAME = "Winbond_SOIC-8_208mil_5.28x5.28mm_P1.27mm"          # for the W25Q32JVSSIQ
OSC_NAME = "ECS_2520MV_2.5x2.0mm"                                 # for the ECS-2520MV oscillator
FT_NAME = "QFN-48-1EP_8x8mm_P0.5mm_EP6.2x6.2mm_FTDI_FT232HQ"      # for the FT232HQ USB bridge; layout.py looks for names starting "QFN-48"
MUX_NAME = "TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm"               # for the TPS2116 supply switch-over
DIODE_NAME = "onsemi_403D_SMA"                                   # for the MBRA1H100T3G regulator diode

# ---- CSD19532Q5B: TI SLPS414B page 9, section 7.2 "Recommended PCB Pattern"
# The drawing shows the big drain pad on the left and pins 4..1 on the right. Here it is turned half
# a turn, so pins 1 to 4 run down the left with pin 1 at the top, as on page 1's "Top View" and as in
# KiCad's symbol. Pads 1 to 3 are the source, 4 the gate, 5 the drain (pins 5 to 8 and the metal underneath).
FET_PITCH = 1.270          # p9: "1.270 (0.050)" between small pads
FET_SMALL_LONG = 1.372     # p9: "(0.054) 1.372", a source or gate pad along the lead
FET_SMALL_WIDE = 0.710     # p9: "0.710 (0.028)", a source or gate pad across the lead
FET_GAP = 1.100            # p9: "(0.043) 1.100", clear space between the small pads and the drain pad
FET_DRAIN_LONG = 4.440     # p9: "(0.175) 4.440", the drain pad from its inner edge to the tips of its four fingers
FET_DRAIN_WIDE = 4.520     # p9: "(0.178) 4.520", the drain pad across
FET_CENTRE_TO_TIPS = 3.456  # p9: "(0.136) 3.456", centre line to the finger tips
FET_CENTRE_TO_INNER = 0.984  # p9: "(0.039) 0.984", centre line to the drain pad's inner edge
FET_FINGER_LONG = 0.590    # p9: "(0.023) 0.590", how far each of the four drain fingers sticks out
FET_FINGER_WIDE = 0.710    # p9: "(0.028) 0.710", a finger across
FET_NOTCH = 0.560          # p9: "0.560 (0.022)", the bare gap between two fingers (0.710 + 0.560 = the 1.270 pitch)
# TI SLPS414B page 9, section 7.3 "Recommended Stencil Pattern" (paste openings), left to right on the drawing:
FET_PASTE_FINGER = (0.766, 0.508)   # p9: "0.766" by "0.508 x4", one opening on each drain finger
FET_PASTE_GAP_1 = 0.286             # p9: "(0.011) 0.286", from those to the first column of large openings
FET_PASTE_LARGE = (1.294, 0.746)    # p9: "1.294 x8" by "0.746 x 8", two columns of four on the drain pad
FET_PASTE_GAP_2 = 0.350             # p9: "(0.014) 0.350", between the two columns
FET_PASTE_ROW_GAP = 0.300           # p9: "0.300 (0.012)", between two rows
FET_PASTE_GAP_3 = 1.525             # p9: "(0.060) 1.525", from the second column to the small pads' openings
FET_PASTE_SMALL = (1.072, 0.562)    # p9: "1.072" by "0.562 x 4", one opening on each source or gate pad
FET_PASTE_OVERALL = 6.586           # p9: "(0.259) 6.586", first opening's edge to last opening's edge
# TI SLPS414B page 8, section 7.1 "Q5B Package Dimensions" (the part itself, for the outline only)
FET_BODY_E1 = 6.00         # p8: E1 nominal, lead tip to lead tip
FET_BODY_D1 = 5.00         # p8: D1 nominal, across

# ---- CSD19536KTT: TI SLPS540C, package KTT0002A (drawing 4222117/D 08/2025), PDF pages 13 to 15
# Coordinates as on page 14's "Land pattern example": the two leads on the left, the tab on the right, x measured
# from the package centre line "PKG" and y from the symmetry line. Pin 1 (gate) at the top, pin 3 (source) below.
# The drawing numbers the tab "4". Page 1's pin-out calls the drain "Pin 2" and page 13, note 3 says "Pin 2 and Pin 4
# connected": pin 2 is the stub of the middle lead, cut short and with no land. The tab is numbered "2" here, so that
# KiCad's symbol (G 1, D 2, S 3) joins it to the drain.
D2PAK_LEAD = (3.82, 1.05)      # p14: "2X (3.82)" along the lead, "2X (1.05)" across
D2PAK_LEAD_X = -6.9            # p14: "(6.9)" from the leads' centre to PKG
D2PAK_LEAD_PITCH = 5.08        # p14: "(5.08)" between the two leads
D2PAK_TAB = (7.48, 8.55)       # p14: "(7.48)" by "(8.55)"
D2PAK_TAB_X = 3.4              # p14: "(3.4)" from PKG to the tab's centre
D2PAK_RADIUS = 0.05            # p14: "(R0.05) TYP", every land's corners
D2PAK_PASTE = (0.97, 0.95)     # p15: "42X (0.97)" by "42X (0.95)", the tab's paste openings
D2PAK_PASTE_PITCH = (1.17, 1.15)  # p15: "(1.17) TYP" across, "(1.15) TYP" down: 6 columns by 7 rows, 60.5 % coverage
D2PAK_PASTE_FIRST_X = 0.48     # p15: "(0.48) TYP", PKG to the first column's centre (3.4 - 2.5 x 1.17 = 0.475)
D2PAK_BODY = (9.15, 10.16)     # p13: 9.05 to 9.25 along the leads, 10.06 to 10.26 across; nominal taken
D2PAK_SPAN = 15.1              # p13: 14.7 to 15.5, lead tip to the body's far end; nominal taken
# Where the body sits on the land: no reference, design decision. The body's far end is put at the tab land's far end
# (the exposed pad, p13 "7.48 / 7.08", reaches the body's end). Cross-check: the lead tips then fall 15.1 mm back,
# at x = -7.96, inside the lead lands (which end at -8.81), leaving 0.85 mm of land for the solder's toe.

# ---- IPB027N10N5: Infineon "OptiMOS 5 Power-Transistor, 100 V", Final Data Sheet Rev. 2.4, 2017-07-11, PDF page 10,
# figure 1 "Outline PG-TO 263-3" (document Z8B00003324, revision 01), its "FOOTPRINT" drawing. The drawing gives each
# size as a min and a max; the middle is taken. The drawing has no datum along the leads, so this footprint uses TI's
# frame above (leads to the left, pin 1 at the top), with the tab's far edge where TI's is (x = 3.4 + 7.48 / 2 = 7.14):
# no reference, design decision, so that the parts below the high-side tab stay where they were. Pins as page 1:
# gate 1, drain 2 and the tab, source 3; pin 2 is a cut-short centre lead with no land (N = 2 leads, page 10).
IFX_D2PAK_SPAN = (16.05 + 16.25) / 2     # p10 F1: tab land's far edge to the lead lands' far ends
IFX_D2PAK_TAB = ((9.30 + 9.50) / 2, (10.70 + 10.90) / 2)   # p10 F2 (along the leads) by F4 (across)
IFX_D2PAK_LEAD = ((4.50 + 4.70) / 2, (1.25 + 1.45) / 2)    # p10 F3 (along) by F6 (across)
IFX_D2PAK_LEAD_GAP = (3.65 + 3.85) / 2   # p10 F5: between the two lead lands; F5 + F6 = 5.10, against e1 = 5.08 for the leads
IFX_D2PAK_FAR = 7.14                     # the tab land's far edge (see above)
IFX_D2PAK_BODY = ((8.51 + 9.45) / 2, (9.80 + 10.31) / 2)  # p10 D (along) by E (across)
IFX_D2PAK_H = (14.61 + 15.88) / 2        # p10 H: lead tip to the body's far end
# Paste on the tab: Infineon gives no stencil. No reference, design decision: a grid of 7 by 8 square openings of
# 1.05 mm, centred on the tab, about 61 % of its area, near TI's 60.5 % for its own D2PAK (SLPS540C page 15).
IFX_D2PAK_PASTE = 1.05
IFX_D2PAK_PASTE_GRID = (7, 8)
IFX_D2PAK_RADIUS = 0.05                  # no reference, design decision: TI's corner radius, as for the KTT0002A
IFX_D2PAK_NAME = "Infineon_PG-TO263-3_D2PAK"

# ---- DRV8353RS: TI SLVSDY6A page 95, "Example board layout", package RGZ0048L (drawing 4223465/B)
DRV_PITCH = 0.5            # p95: "44X (0.5)"
DRV_PIN_LONG = 0.6         # p95: "48X (0.6)"
DRV_PIN_WIDE = 0.24        # p95: "48X (0.24)"
DRV_PIN_RADIUS = 0.05      # p95: "(R0.05) TYP", the pin lands' rounded corners
DRV_ROW_TO_ROW = 6.8       # p95: "(6.8)", centre of one row of lands to the centre of the opposite row
DRV_EP_X = 4.6             # p95: "(4.6)"; p94 gives the part's own metal as 4.6 +/- 0.1
DRV_EP_Y = 4.975           # p95: "(4.975)"; p94: 4.975 +/- 0.1
DRV_EP_OFFSET = 0.188      # p94 and p95: "(0.188)", the centre pad sits this far off the package centre, towards pins 13 to 24
DRV_VIA_HOLE = 0.2         # p95: "(dia 0.2) TYP VIA". Note 5 on p95: vias are optional; if used, at the places shown
DRV_VIA_PAD = 0.5          # no reference, design decision: the copper ring KiCad's footprint used round the same 0.2 mm hole
DRV_VIA_X = (0.74, 0.74 + 1.31)     # p95: "(0.74)" from the centre line, then "(1.31) TYP" further out
DRV_VIA_Y = (0.786, 0.786 + 1.45)   # p95: "(0.786) TYP" from the PAD centre line, then "(1.45) TYP" further out
# TI SLVSDY6A page 96, "Example stencil design": nine openings on the centre pad, 69 % of its area
DRV_PASTE = (1.28, 1.37)   # p96: "9X (1.28)" by "9X (1.37)"
DRV_PASTE_PITCH = (1.48, 1.57)      # p96: "(1.48) TYP" and "(1.57) TYP", centred on the pad's own centre line
DRV_BODY = 7.0             # p94: 6.9 to 7.1 both ways


# ---- The FPGA block's packages (2026-11-28). Each drawing was rendered from the maker's PDF at 250 dpi and read by
# eye by a helper, every figure cross-checked against the PDF's text; the crops are kept with the helper's notes
# (not in the project). On every TI drawing here the row spacing is between the centre lines of the two pad columns.
#
# SN74LVC1G123DCT and SN74LVC2G08DCT: package DCT0008A, drawing 4220784/D 10/2025. TI SCES586E: outline page 23, land
# pattern page 24, stencil page 25 (the same drawing is in SCES198N). The DCU package of the same parts (0.5 mm pitch)
# was tried first: TI's own land pattern for it leaves exactly 0.2 mm between pads, the board's smallest allowed gap.
GATE_PITCH = 0.65          # p24
GATE_PAD_LONG = 1.1        # p24: 8X (1.1)
GATE_PAD_WIDE = 0.4        # p24: 8X (0.4)
GATE_ROW_TO_ROW = 3.8      # p24: (3.8), centre line to centre line. The lead tips (p23) are 3.95 to 4.25 apart
GATE_BODY = (3.0, 3.0)     # p23: 2.9 to 3.1 both ways; nominal taken
TI_PAD_RADIUS = 0.05       # "(R0.05) TYP" on each of these TI land patterns
# TPS22918DBV: package DBV0006A, drawing 4214840/G 08/2024. TI SLVSD76C: outline page 27, land page 28, stencil page 29.
SOT6_PAD = (1.1, 0.6)      # p28: 6X (1.1) by 6X (0.6)
SOT6_PITCH = 0.95          # p28
SOT6_ROW_TO_ROW = 2.6      # p28: (2.6)
SOT6_BODY = (1.6, 2.9)     # p27: 1.45 to 1.75 across the leads, 2.75 to 3.05 along them; nominal taken
# TCAN1044AVD: package D0008A, drawing 4214825/C 02/2019. TI SLLSFJ3D: outline page 35, land page 36, stencil page 37.
SOIC8_PAD = (1.55, 0.6)    # p36: 8X (1.55) by 8X (0.6)
SOIC8_PITCH = 1.27         # p36
SOIC8_ROW_TO_ROW = 5.4     # p36: (5.4)
SOIC8_BODY = (3.9, 4.9)    # p35: 3.81 to 3.98 across the leads, 4.81 to 5.00 along them
# iCE40UP5K-SG48: Lattice FPGA-DS-02053 v8.8 page 36 (the package), and FPGA-TN-02160 v1.5 (PCB layout): its figure 9.1
# on PDF page 15 is a land pattern for "48 QFN" in general, and figure 11.1 on page 17 the detail of one land. Lattice
# publishes no land pattern for the SG48 by name.
FPGA_PITCH = 0.5           # DS-02053 p36: e = 0.50 BSC; TN-02160 fig 9.1
FPGA_LAND = (0.40, 0.24)   # TN-02160 fig 11.1: 0.24 x 0.40 (fig 9.1 draws 0.25; the package's own terminal is 0.225 x 0.40)
FPGA_LAND_AT = 3.30        # TN-02160 fig 9.1: lands end flush with the 7.00 mm package edge, inner tips 6.20 apart
FPGA_EP = 5.35             # DS-02053 p36: exposed pad 5.20 / 5.35 / 5.50. NOT fig 9.1's 4.2, which is for another package:
#                            no reference for the land's size, design decision ("match the package": hardware checklist p8)
FPGA_PASTE_SHARE = 0.75    # TN-02160 fig 10.1: paste on 75 % of the thermal pad. No window sizes given: nine squares here
FPGA_BODY = 7.0            # DS-02053 p36: D = E = 7.0 BSC
# W25Q32JVSSIQ, SOIC-8 208-mil: Winbond W25Q32JV rev. I, PDF page 67. WINBOND GIVES NO LAND PATTERN, only the part's
# outline. The lands here are worked out from it: no reference, design decision.
FLASH_PITCH = 1.27         # p67: e = 1.27 BSC
FLASH_SPAN = (7.70, 8.10)  # p67: H, lead tip to lead tip
FLASH_FOOT = (0.50, 0.80)  # p67: L, the flat of the foot
FLASH_LEAD_WIDE = 0.48     # p67: b, at most
FLASH_BODY = (5.28, 5.28)  # p67: E and D, nominal
FLASH_BEYOND = 0.35        # design decision: land this far past the foot at toe and heel
# so: toe at 8.10 / 2 = 4.05 at most, heel at 7.70 / 2 - 0.80 = 3.05 at least; land from 2.70 to 4.40
FLASH_PAD = (4.05 + FLASH_BEYOND - (3.05 - FLASH_BEYOND), 0.6)     # 1.70 long; 0.6 wide for a 0.48 lead (design decision)
FLASH_PAD_AT = (4.05 + FLASH_BEYOND + 3.05 - FLASH_BEYOND) / 2     # 3.55 from the centre line
# ECS-2520MV: its datasheet (footer "Rev. 2026"), page 1, figure 2 "suggested land pattern", and page 2 "Part Orientation".
OSC_PAD = (0.9, 0.8)       # p1 fig 2: 0.9 along the 2.5 mm side, 0.8 along the 2.0 mm side
OSC_GAP = (0.95, 0.65)     # p1 fig 2: between facing pad edges, along the 2.5 mm side and along the 2.0 mm side
OSC_BODY = (2.5, 2.0)      # p1 fig 1
# Pad numbers, seen from above with the long side lying: 1 bottom left, 2 bottom right, 3 top right, 4 top left
# (p1 fig 1, the view with hatched terminals, and the p2 inset with the dot: read with some difficulty, and
# KiCad's own footprint for this part, which is the same pattern a quarter turn round, agrees).

# ---- The USB block's two new packages (2026-11-28). Read from the makers' PDFs rendered as pictures; the drawings
# are quoted in landpatterns.md.
# FT232HQ: FTDI DS_FT232H version 1.9, page 49, figure 8.1 (outline only: FTDI GIVES NO LAND PATTERN).
FT_PITCH = 0.5             # p49: e = 0.50 BSC
FT_BODY = 8.0              # p49: D = E = 8.00 BSC
FT_TERMINAL = (0.60, 0.25)  # p49: L 0.50 / 0.55 / 0.60 long (the longest taken), b 0.20 / 0.25 / 0.30 wide (the middle taken)
FT_EP = 6.2                # p49: D2 = E2 = 6.15 / 6.20 / 6.25; note 4: "The central soldering pad is floating. Connect it to GND"
FT_TOE = 0.2               # design decision: each land runs this far past the package edge, so the joint can be seen
# 0.80 x 0.25. As long as the longest terminal plus the toe. Only as wide as a middling terminal (0.25, where the widest is
# 0.30), as for the FPGA: at 0.5 mm pitch that leaves 0.25 mm between lands (design decision).
FT_LAND = (FT_TERMINAL[0] + FT_TOE, FT_TERMINAL[1])
FT_LAND_AT = (FT_BODY / 2 + FT_TOE + FT_BODY / 2 - FT_TERMINAL[0]) / 2  # 3.8: half way from the terminal's inner end to the toe
FT_PASTE_SHARE = 0.75      # design decision, the share Lattice gives for the FPGA's pad (FTDI gives none): nine squares
# TPS2116DRL: TI SLVSFG1A, package DRL0008A (drawing 4224486/G): outline page 22, land pattern page 23.
MUX_PAD = (0.67, 0.3)      # p23: 8X (0.67) by 8X (0.3)
MUX_PITCH = 0.5            # p23: 6X (0.5)
MUX_ROW_TO_ROW = 1.48      # p23: (1.48), centre line to centre line
MUX_BODY = (1.2, 2.1)      # p22: 1.1 to 1.3 across the leads, 2.0 to 2.2 along them; nominal taken

# ---- INA240A1PW: TI SBOS662C, package PW0008A. Land pattern page 37, stencil page 38, outline page 36.
# KiCad's own TSSOP-8 (Package_SO) puts the rows 5.725 mm apart with 1.475 x 0.4 pads; TI's drawing says 5.8 and 1.5 x 0.45.
AMP_PITCH = 0.65           # p37: "6X (0.65)"
AMP_PAD_LONG = 1.5         # p37: "8X (1.5)"
AMP_PAD_WIDE = 0.45        # p37: "8X (0.45)"
AMP_PAD_RADIUS = 0.05      # p37: "(R0.05) TYP"
AMP_ROW_TO_ROW = 5.8       # p37: "(5.8)", centre of one row of pads to the centre of the other (read on the drawing, by eye)
AMP_BODY = (4.4, 3.0)      # p36: body 4.3 to 4.5 across the leads, 2.9 to 3.1 along them; nominal taken
AMP_SPAN = 6.4             # p36: 6.2 to 6.6, lead tip to lead tip; nominal taken
# p38: the stencil openings are the same 1.5 x 0.45 as the pads, so paste is printed on the whole pad.

# ---- ADS7038, package RTE0016C: TI SBAS979C (rev. C), outline page 83, land pattern page 84, stencil page 85
# (drawing 4219117/B). Every land-pattern figure is in parentheses: TI calls them "for reference only". Read from the
# drawings rendered at 250 dpi and checked against the text (tools: pdftoppm, pdftotext), 2026-11-27.
ADC_PITCH = 0.5            # p84: "12X (0.5)"
ADC_PAD_LONG = 0.6         # p84: "16X (0.6)"
ADC_PAD_WIDE = 0.24        # p84: "16X (0.24)"
ADC_ROW_TO_ROW = 2.8       # p84: "(2.8)", centre line of one row of pads to the opposite row, both ways
ADC_EP = 1.68              # p84: exposed pad "(1.68)" square, centred; p83 gives the part's own as 1.68 +/- 0.07
ADC_RADIUS = 0.05          # p84: "(R0.05)", all pad corners, the exposed pad's included
ADC_EP_PASTE = 1.55        # p85: one square opening "(1.55)" on the exposed pad, 85 % of its area
ADC_BODY = 3.0             # p83: 2.9 to 3.1 both ways
# Not drawn here: the five optional 0.2 mm vias of p84, note 5. A hole in a pad lets solder run away from the joint;
# the exposed pad reaches ground through layout.py's own via beside it instead.

# ---- SN74LVC1G66, package DBV0005A: TI SCES323R (rev. R), outline page 34, land pattern page 35, stencil page 36
# (drawing 4214839/K). Same reading as above.
SW_PITCH = 0.95            # p35: "2X (0.95)"
SW_PAD_LONG = 1.1          # p35: "5X (1.1)"
SW_PAD_WIDE = 0.6          # p35: "5X (0.6)"
SW_COLUMNS = 2.6           # p35: "(2.6)", centre line of the left pads to centre line of the right ones
SW_RADIUS = 0.05           # p35: "(R0.05) TYP"
SW_BODY = (1.6, 2.9)       # p34: body 1.45 to 1.75 wide, 2.75 to 3.05 long; nominal taken
# p36: stencil openings the same as the pads. Pins 1, 2, 3 down the left, 4 bottom right, 5 top right (p34, p35).

# ---- ISO7760 / ISO7761, package DW0016B: TI SLLSER1H (rev. H), outline page 46, land pattern page 47, stencil page 48.
# Page 47 draws two patterns. This is the "IPC-7351 NOMINAL" one: 7.3 mm between the pad rows. The "HV / ISOLATION
# OPTION" (8.1 mm) gains nothing here, because the board's own copper gap is 3 mm (layout.py, BARRIER_X), and its
# shorter pads may not cover the lead's heel (page 46: foot up to 1.27 mm; worked out, not stated by TI).
ISO_PITCH = 1.27           # p47: "14X (1.27)"
ISO_PAD_LONG = 2.0         # p47: "16X (2)"
ISO_PAD_WIDE = 0.6         # p47: "16X (0.6)"
ISO_ROWS = 9.3             # p47: "(9.3)", pad centre to pad centre across the rows (measured on the drawing: centre to centre)
ISO_RADIUS = 0.05          # p47: "(R0.05) TYP"
ISO_BODY = (7.5, 10.3)     # p46: 7.4 to 7.6 across, 10.1 to 10.5 long; nominal taken
# p48: stencil openings the same as the pads. Pins 1 to 8 down the left, 9 to 16 up the right (p47).

# ---- Panasonic EEHZS1K101UP (ZSU series, 100 uF 80 V, case code G16). Dimensions: ZSU data sheet (ast-ind-156941,
# 11 May 2026) page 1, G16 row. Land: Panasonic hybrid capacitor catalog (edition 2026.5), printed page 17
# "Mounting specification - Land / Pad pattern", standard (not vibration-proof) G16. Read 2026-11-27.
# The UP is the standard part; the UV ("vibration-proof", "available upon request") needs four extra support pads.
CAN_GAP = 4.6              # p17: "a" 4.6, bare board between the two pads
CAN_PAD_LONG = 4.1         # p17: "b" 4.1, along the capacitor's axis
CAN_PAD_WIDE = 2.0         # p17: "c" 2.0
CAN_PLATE = 10.3           # p1: "A, B" 10.3 +/- 0.2, the square plastic base plate
CAN_HEIGHT = 16.5          # p1: "L" 16.5 +/- 0.3 for the UP (16.8 for the UV)

# ---- onsemi MBRA1H100T3G, SMA (CASE 403D, issue J): datasheet MBRA1H100/D rev. 4, page 5, "RECOMMENDED MOUNTING FOOTPRINT".
# Vishay's SS1H10 (doc 88747) asks for a gap of at most 1.88 mm, where onsemi's pads leave 2.00: the two makers'
# drawings do not agree; this follows onsemi's, the part on the parts list.
DIODE_PAD = 2.0            # p5: "2.000" by "2.000"
DIODE_PITCH = 4.0          # p5: "4.000", pad centre to pad centre
DIODE_BODY = (4.32, 2.6)   # p5: E and D, nominal. Pin 1 is the cathode (style 1).


def f(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


def pad(number, kind, shape, x, y, w, h, layers, extra=""):
    layer_text = " ".join(f'"{name}"' for name in layers)
    return f'\t(pad "{number}" {kind} {shape}\n\t\t(at {f(x)} {f(y)})\n\t\t(size {f(w)} {f(h)})\n{extra}\t\t(layers {layer_text})\n\t)\n'


def line(x0, y0, x1, y1, layer, width):
    return (f'\t(fp_line\n\t\t(start {f(x0)} {f(y0)})\n\t\t(end {f(x1)} {f(y1)})\n\t\t(stroke\n\t\t\t(width {width})\n\t\t\t(type solid)\n\t\t)\n'
            f'\t\t(layer "{layer}")\n\t)\n')


def box(x0, y0, x1, y1, layer, width):
    return line(x0, y0, x1, y0, layer, width) + line(x1, y0, x1, y1, layer, width) + line(x1, y1, x0, y1, layer, width) + line(x0, y1, x0, y0, layer, width)


def text(kind, value, y, layer):
    return (f'\t(property "{kind}" "{value}"\n\t\t(at 0 {f(y)} 0)\n\t\t(layer "{layer}")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1 1)\n'
            f'\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)\n')


def footprint(name, description, half_x, half_y, body_x, body_y, pads, shapes=None):
    """The wrapper every footprint needs: names, the part's outline, the courtyard, a pin 1 mark.
    A part that is not symmetric about its origin passes its own `shapes` (outline, courtyard, mark) instead."""
    out = f'(footprint "{name}"\n\t(version 20241229)\n\t(generator "board/channel/footprints.py")\n\t(layer "F.Cu")\n\t(descr "{description}")\n'
    out += text("Reference", "REF**", -half_y - 1.0, "F.SilkS") + text("Value", name, half_y + 1.0, "F.Fab")
    out += "\t(attr smd)\n"
    if shapes is not None:
        return out + shapes + pads + ")\n"
    out += box(-body_x / 2, -body_y / 2, body_x / 2, body_y / 2, "F.Fab", 0.1)             # the part itself
    out += box(-half_x, -half_y, half_x, half_y, "F.CrtYd", 0.05)                          # 0.25 mm outside copper and body
    out += line(-half_x, -half_y - 0.15, -half_x + 1.0, -half_y - 0.15, "F.SilkS", 0.12)   # a printed dash at the pin 1 corner
    return out + pads + ")\n"


def mosfet():
    cu, paste = ("F.Cu", "F.Mask"), ("F.Paste",)
    rows = [(i - 1.5) * FET_PITCH for i in range(4)]            # pin 1 at the top
    small_x = -(FET_CENTRE_TO_TIPS - FET_SMALL_LONG / 2)        # the pattern is the same width each side of the centre line
    assert abs(FET_CENTRE_TO_INNER + FET_GAP + FET_SMALL_LONG - FET_CENTRE_TO_TIPS) < 1e-6, "p9's figures should add up across"
    assert abs(FET_CENTRE_TO_TIPS + FET_CENTRE_TO_INNER - FET_DRAIN_LONG) < 1e-6
    assert abs(3 * FET_PITCH + FET_FINGER_WIDE - FET_DRAIN_WIDE) < 1e-6 and abs(FET_FINGER_WIDE + FET_NOTCH - FET_PITCH) < 1e-6
    pads = "".join(pad(i + 1, "smd", "rect", small_x, y, FET_SMALL_LONG, FET_SMALL_WIDE, cu) for i, y in enumerate(rows))
    # The drain: one solid rectangle, then four fingers. Each finger pad reaches 0.2 mm back into the
    # rectangle so KiCad sees them as one piece of copper; the outline of the whole is TI's.
    solid = FET_DRAIN_LONG - FET_FINGER_LONG
    pads += pad(5, "smd", "rect", -FET_CENTRE_TO_INNER + solid / 2, 0, solid, FET_DRAIN_WIDE, cu)
    lap = 0.2
    for y in rows:
        pads += pad(5, "smd", "rect", FET_CENTRE_TO_TIPS - (FET_FINGER_LONG + lap) / 2, y, FET_FINGER_LONG + lap, FET_FINGER_WIDE, cu)
    # paste openings, placed from the finger tips inward exactly as p9 section 7.3 dimensions them
    widths = (FET_PASTE_FINGER[0], FET_PASTE_GAP_1, FET_PASTE_LARGE[0], FET_PASTE_GAP_2, FET_PASTE_LARGE[0], FET_PASTE_GAP_3, FET_PASTE_SMALL[0])
    assert abs(sum(widths) - FET_PASTE_OVERALL) < 0.002, "p9's stencil figures should add up to the overall 6.586"
    x = FET_PASTE_OVERALL / 2
    large_rows = [(i - 1.5) * (FET_PASTE_LARGE[1] + FET_PASTE_ROW_GAP) for i in range(4)]
    for i, w in enumerate(widths):
        centre = x - w / 2
        if i == 0:
            pads += "".join(pad("", "smd", "rect", centre, y, w, FET_PASTE_FINGER[1], paste) for y in rows)
        elif i in (2, 4):
            pads += "".join(pad("", "smd", "rect", centre, y, w, FET_PASTE_LARGE[1], paste) for y in large_rows)
        elif i == 6:
            pads += "".join(pad("", "smd", "rect", centre, y, w, FET_PASTE_SMALL[1], paste) for y in rows)
        x -= w
    return footprint(FET_NAME, "TI Q5B, SON 5 x 6 mm, for the CSD19532Q5B. Land and stencil pattern: TI SLPS414B page 9. Written by board/channel/footprints.py",
                     FET_CENTRE_TO_TIPS + 0.25, FET_BODY_D1 / 2 + 0.25, FET_BODY_E1, FET_BODY_D1, pads)


def driver():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    row, first = DRV_ROW_TO_ROW / 2, -5.5 * DRV_PITCH
    round_corners = f"\t\t(roundrect_rratio {f(DRV_PIN_RADIUS / DRV_PIN_WIDE)})\n"
    pads = ""
    for i in range(12):         # pin 1 at the top left, counting anticlockwise seen from above (p95: 1, 12, 13, 24, 25, 36, 37, 48 are marked)
        along = first + i * DRV_PITCH
        pads += pad(1 + i, "smd", "roundrect", -row, along, DRV_PIN_LONG, DRV_PIN_WIDE, cu, round_corners)      # 1..12 down the left
        pads += pad(13 + i, "smd", "roundrect", along, row, DRV_PIN_WIDE, DRV_PIN_LONG, cu, round_corners)      # 13..24 along the bottom
        pads += pad(25 + i, "smd", "roundrect", row, -along, DRV_PIN_LONG, DRV_PIN_WIDE, cu, round_corners)     # 25..36 up the right
        pads += pad(37 + i, "smd", "roundrect", -along, -row, DRV_PIN_WIDE, DRV_PIN_LONG, cu, round_corners)    # 37..48 back along the top
    # the centre pad: below the package centre by 0.188 (y grows downward, and pins 13 to 24 are the bottom row)
    pads += pad(49, "smd", "rect", 0, DRV_EP_OFFSET, DRV_EP_X, DRV_EP_Y, ("F.Cu", "F.Mask"))
    # twelve vias in it, where p95 draws them: two, four, four, two
    hole = f"\t\t(drill {f(DRV_VIA_HOLE)})\n\t\t(property pad_prop_heatsink)\n"
    for sy in (-1, 1):
        for sx in (-1, 1):
            for vx, vy in ((DRV_VIA_X[0], DRV_VIA_Y[1]), (DRV_VIA_X[0], DRV_VIA_Y[0]), (DRV_VIA_X[1], DRV_VIA_Y[0])):
                pads += pad(49, "thru_hole", "circle", sx * vx, DRV_EP_OFFSET + sy * vy, DRV_VIA_PAD, DRV_VIA_PAD, ("*.Cu",), hole).replace(
                    '\t\t(layers "*.Cu")\n', '\t\t(layers "*.Cu")\n\t\t(remove_unused_layers no)\n')
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            pads += pad("", "smd", "rect", i * DRV_PASTE_PITCH[0], DRV_EP_OFFSET + j * DRV_PASTE_PITCH[1], DRV_PASTE[0], DRV_PASTE[1], ("F.Paste",))
    reach = row + DRV_PIN_LONG / 2 + 0.25
    return footprint(DRV_NAME, "TI RGZ0048L, 48-pin VQFN 7 x 7 mm, for the DRV8353RS. Land pattern: TI SLVSDY6A page 95, stencil page 96. Written by board/channel/footprints.py",
                     reach, reach, DRV_BODY, DRV_BODY, pads)


def amplifier():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    round_corners = f"\t\t(roundrect_rratio {f(AMP_PAD_RADIUS / AMP_PAD_WIDE)})\n"
    pads = ""
    for i in range(4):          # pin 1 at the top left, 1 to 4 down the left, 5 to 8 up the right (p37)
        along = (i - 1.5) * AMP_PITCH
        pads += pad(1 + i, "smd", "roundrect", -AMP_ROW_TO_ROW / 2, along, AMP_PAD_LONG, AMP_PAD_WIDE, cu, round_corners)
        pads += pad(8 - i, "smd", "roundrect", AMP_ROW_TO_ROW / 2, along, AMP_PAD_LONG, AMP_PAD_WIDE, cu, round_corners)
    return footprint(AMP_NAME, "TI PW0008A, TSSOP-8, for the INA240A1. Land pattern: TI SBOS662C page 37, stencil page 38. Written by board/channel/footprints.py",
                     AMP_ROW_TO_ROW / 2 + AMP_PAD_LONG / 2 + 0.25, AMP_BODY[1] / 2 + 0.25, AMP_BODY[0], AMP_BODY[1], pads)


def two_rows(name, description, count, pad_long, pad_wide, row_to_row, pitch, body, radius=None):
    """Two columns of pads, pin 1 at the top left, numbered down the left and back up the right."""
    cu = ("F.Cu", "F.Mask", "F.Paste")
    shape, extra = ("roundrect", f"\t\t(roundrect_rratio {f(radius / pad_wide)})\n") if radius else ("rect", "")
    half, pads = count // 2, ""
    for i in range(half):
        along = (i - (half - 1) / 2) * pitch
        pads += pad(1 + i, "smd", shape, -row_to_row / 2, along, pad_long, pad_wide, cu, extra)
        pads += pad(count - i, "smd", shape, row_to_row / 2, along, pad_long, pad_wide, cu, extra)
    return footprint(name, description + " Written by board/channel/footprints.py", row_to_row / 2 + pad_long / 2 + 0.25,
                     max(body[1] / 2, (half - 1) / 2 * pitch + pad_wide / 2) + 0.25, body[0], body[1], pads)


def gate():
    return two_rows(GATE_NAME, "TI DCT0008A, SSOP-8 (SM8), for the SN74LVC1G123 and SN74LVC2G08. Land pattern: TI SCES586E page 24.",
                    8, GATE_PAD_LONG, GATE_PAD_WIDE, GATE_ROW_TO_ROW, GATE_PITCH, GATE_BODY, TI_PAD_RADIUS)


def sot6():
    return two_rows(SOT6_NAME, "TI DBV0006A, SOT-23-6, for the TPS22918. Land pattern: TI SLVSD76C page 28.",
                    6, SOT6_PAD[0], SOT6_PAD[1], SOT6_ROW_TO_ROW, SOT6_PITCH, SOT6_BODY, TI_PAD_RADIUS)


def soic8():
    return two_rows(SOIC8_NAME, "TI D0008A, SOIC-8, for the TCAN1044AV. Land pattern: TI SLLSFJ3D page 36.",
                    8, SOIC8_PAD[0], SOIC8_PAD[1], SOIC8_ROW_TO_ROW, SOIC8_PITCH, SOIC8_BODY, TI_PAD_RADIUS)


def flash():
    return two_rows(FLASH_NAME, "Winbond SOIC-8 208-mil, for the W25Q32JVSSIQ. Winbond gives no land pattern: lands worked out from the outline on page 67 of its datasheet.",
                    8, FLASH_PAD[0], FLASH_PAD[1], 2 * FLASH_PAD_AT, FLASH_PITCH, FLASH_BODY)


def qfn48(name, description, land, land_at, ep, body, paste_share):
    """A 48-pin QFN with a pad underneath: pin 1 at the top left, counting anticlockwise seen from above."""
    cu = ("F.Cu", "F.Mask", "F.Paste")
    row, first = land_at, -5.5 * 0.5
    long, wide = land
    pads = ""
    for i in range(12):
        along = first + i * 0.5
        pads += pad(1 + i, "smd", "rect", -row, along, long, wide, cu)       # 1..12 down the left
        pads += pad(13 + i, "smd", "rect", along, row, wide, long, cu)       # 13..24 along the bottom
        pads += pad(25 + i, "smd", "rect", row, -along, long, wide, cu)      # 25..36 up the right
        pads += pad(37 + i, "smd", "rect", -along, -row, wide, long, cu)     # 37..48 back along the top
    pads += pad(49, "smd", "rect", 0, 0, ep, ep, ("F.Cu", "F.Mask"))
    window = (paste_share * ep ** 2 / 9) ** 0.5                              # nine equal squares making up that share of the pad
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            pads += pad("", "smd", "rect", i * ep / 3, j * ep / 3, window, window, ("F.Paste",))
    reach = row + long / 2 + 0.25
    return footprint(name, description + " Written by board/channel/footprints.py", reach, reach, body, body, pads)


def fpga():         # pin order: DS-02053 p36
    return qfn48(FPGA_NAME, "Lattice SG48, 48-pin QFN 7 x 7 mm, for the iCE40UP5K. Package: FPGA-DS-02053 page 36. Lands: FPGA-TN-02160 figures 9.1 and 11.1.",
                 FPGA_LAND, FPGA_LAND_AT, FPGA_EP, FPGA_BODY, FPGA_PASTE_SHARE)


def bridge():       # pin order: DS_FT232H p49 (a view from below: 1 to 12, 13 to 24, 25 to 36, 37 to 48 along the four sides)
    return qfn48(FT_NAME, "FTDI FT232HQ, 48-pin QFN 8 x 8 mm. Package: DS_FT232H version 1.9 page 49. FTDI gives no land pattern: lands are the terminal plus a 0.2 mm toe.",
                 FT_LAND, FT_LAND_AT, FT_EP, FT_BODY, FT_PASTE_SHARE)


def mux():
    return two_rows(MUX_NAME, "TI DRL0008A, SOT-5X3 8 pins, for the TPS2116. Land pattern: TI SLVSFG1A page 23.",
                    8, MUX_PAD[0], MUX_PAD[1], MUX_ROW_TO_ROW, MUX_PITCH, MUX_BODY, TI_PAD_RADIUS)


def oscillator():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    x, y = (OSC_GAP[0] + OSC_PAD[0]) / 2, (OSC_GAP[1] + OSC_PAD[1]) / 2
    pads = ""
    for number, px, py in ((1, -x, y), (2, x, y), (3, x, -y), (4, -x, -y)):     # y grows downward: pad 1 is bottom left
        pads += pad(number, "smd", "rect", px, py, OSC_PAD[0], OSC_PAD[1], cu)
    hx, hy = x + OSC_PAD[0] / 2 + 0.25, y + OSC_PAD[1] / 2 + 0.25
    shapes = box(-OSC_BODY[0] / 2, -OSC_BODY[1] / 2, OSC_BODY[0] / 2, OSC_BODY[1] / 2, "F.Fab", 0.1) + box(-hx, -hy, hx, hy, "F.CrtYd", 0.05) \
        + line(-hx, hy + 0.15, -hx + 1.0, hy + 0.15, "F.SilkS", 0.12)            # the printed dash is at pad 1: bottom left
    return footprint(OSC_NAME, "ECS-2520MV oscillator, 2.5 x 2.0 mm. Land pattern: its datasheet, page 1, figure 2. Written by board/channel/footprints.py",
                     hx, hy, OSC_BODY[0], OSC_BODY[1], pads, shapes=shapes)


def converter():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    corners = lambda wide: f"\t\t(roundrect_rratio {f(ADC_RADIUS / wide)})\n"
    row, pads = ADC_ROW_TO_ROW / 2, ""
    for i in range(4):          # pin 1 top left, counter-clockwise seen from the top (p84)
        along = (i - 1.5) * ADC_PITCH
        pads += pad(1 + i, "smd", "roundrect", -row, along, ADC_PAD_LONG, ADC_PAD_WIDE, cu, corners(ADC_PAD_WIDE))      # 1..4 down the left
        pads += pad(5 + i, "smd", "roundrect", along, row, ADC_PAD_WIDE, ADC_PAD_LONG, cu, corners(ADC_PAD_WIDE))       # 5..8 along the bottom
        pads += pad(9 + i, "smd", "roundrect", row, -along, ADC_PAD_LONG, ADC_PAD_WIDE, cu, corners(ADC_PAD_WIDE))      # 9..12 up the right
        pads += pad(13 + i, "smd", "roundrect", -along, -row, ADC_PAD_WIDE, ADC_PAD_LONG, cu, corners(ADC_PAD_WIDE))    # 13..16 back along the top
    pads += pad(17, "smd", "roundrect", 0, 0, ADC_EP, ADC_EP, ("F.Cu", "F.Mask"), corners(ADC_EP))
    pads += pad("", "smd", "roundrect", 0, 0, ADC_EP_PASTE, ADC_EP_PASTE, ("F.Paste",), corners(ADC_EP_PASTE))
    reach = row + ADC_PAD_LONG / 2 + 0.25
    return footprint(ADC_NAME, "TI RTE0016C, 16-pin WQFN 3 x 3 mm, for the ADS7038. Land pattern: TI SBAS979C page 84, stencil page 85. Written by board/channel/footprints.py",
                     reach, reach, ADC_BODY, ADC_BODY, pads)


def switch():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    corners = f"\t\t(roundrect_rratio {f(SW_RADIUS / SW_PAD_WIDE)})\n"
    x, pads = SW_COLUMNS / 2, ""
    for number, px, py in ((1, -x, -SW_PITCH), (2, -x, 0.0), (3, -x, SW_PITCH), (4, x, SW_PITCH), (5, x, -SW_PITCH)):
        pads += pad(number, "smd", "roundrect", px, py, SW_PAD_LONG, SW_PAD_WIDE, cu, corners)
    return footprint(SW_NAME, "TI DBV0005A, SOT-23-5, for the SN74LVC1G66. Land pattern: TI SCES323R page 35, stencil page 36. Written by board/channel/footprints.py",
                     x + SW_PAD_LONG / 2 + 0.25, max(SW_PITCH + SW_PAD_WIDE / 2, SW_BODY[1] / 2) + 0.25, SW_BODY[0], SW_BODY[1], pads)


def isolator():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    corners = f"\t\t(roundrect_rratio {f(ISO_RADIUS / ISO_PAD_WIDE)})\n"
    x, pads = ISO_ROWS / 2, ""
    for i in range(8):
        y = (i - 3.5) * ISO_PITCH
        pads += pad(1 + i, "smd", "roundrect", -x, y, ISO_PAD_LONG, ISO_PAD_WIDE, cu, corners)      # 1..8 down the left
        pads += pad(16 - i, "smd", "roundrect", x, y, ISO_PAD_LONG, ISO_PAD_WIDE, cu, corners)      # 9..16 up the right
    return footprint(ISO_NAME, "TI DW0016B, 16-pin wide SOIC, for the ISO776x. Land pattern (IPC-7351 nominal): TI SLLSER1H page 47, stencil page 48. Written by board/channel/footprints.py",
                     x + ISO_PAD_LONG / 2 + 0.25, ISO_BODY[1] / 2 + 0.25, ISO_BODY[0], ISO_BODY[1], pads)


def can():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    x = CAN_GAP / 2 + CAN_PAD_LONG / 2
    pads = pad(1, "smd", "rect", -x, 0, CAN_PAD_LONG, CAN_PAD_WIDE, cu) + pad(2, "smd", "rect", x, 0, CAN_PAD_LONG, CAN_PAD_WIDE, cu)   # 1 is +
    half = CAN_GAP / 2 + CAN_PAD_LONG + 0.25
    return footprint(CAN_NAME, "Panasonic hybrid capacitor, case G16 (10 x 16.5 mm), for the EEHZS1K101UP. Land: Panasonic catalog 2026.5 page 17. Written by board/channel/footprints.py",
                     half, CAN_PLATE / 2 + 0.25, CAN_PLATE, CAN_PLATE, pads)


def diode():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    pads = pad(1, "smd", "rect", -DIODE_PITCH / 2, 0, DIODE_PAD, DIODE_PAD, cu) + pad(2, "smd", "rect", DIODE_PITCH / 2, 0, DIODE_PAD, DIODE_PAD, cu)   # 1 is the cathode
    return footprint(DIODE_NAME, "onsemi SMA (403D), for the MBRA1H100T3G. Land: onsemi MBRA1H100/D page 5. Written by board/channel/footprints.py",
                     DIODE_PITCH / 2 + DIODE_PAD / 2 + 0.25, max(DIODE_PAD, DIODE_BODY[1]) / 2 + 0.25, DIODE_BODY[0], DIODE_BODY[1], pads)


def d2pak():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    corners = f"\t\t(roundrect_rratio {f(D2PAK_RADIUS / D2PAK_LEAD[1])})\n"
    pads = pad(1, "smd", "roundrect", D2PAK_LEAD_X, -D2PAK_LEAD_PITCH / 2, *D2PAK_LEAD, cu, corners)    # gate
    pads += pad(3, "smd", "roundrect", D2PAK_LEAD_X, D2PAK_LEAD_PITCH / 2, *D2PAK_LEAD, cu, corners)    # source
    tab_corners = f"\t\t(roundrect_rratio {f(D2PAK_RADIUS / min(D2PAK_TAB))})\n"
    pads += pad(2, "smd", "roundrect", D2PAK_TAB_X, 0, *D2PAK_TAB, ("F.Cu", "F.Mask"), tab_corners)       # drain (the tab)
    assert abs(D2PAK_TAB_X - 2.5 * D2PAK_PASTE_PITCH[0] - D2PAK_PASTE_FIRST_X) < 0.01, "p15's paste grid should be centred on the tab"
    paste_corners = f"\t\t(roundrect_rratio {f(D2PAK_RADIUS / min(D2PAK_PASTE))})\n"
    for i in range(6):
        for j in range(7):
            pads += pad("", "smd", "roundrect", D2PAK_TAB_X + (i - 2.5) * D2PAK_PASTE_PITCH[0], (j - 3) * D2PAK_PASTE_PITCH[1],
                        *D2PAK_PASTE, ("F.Paste",), paste_corners)
    far = D2PAK_TAB_X + D2PAK_TAB[0] / 2
    near = D2PAK_LEAD_X - D2PAK_LEAD[0] / 2
    assert near < far - D2PAK_SPAN < near + D2PAK_LEAD[0], "the lead tips should land on the lead lands"
    # This part is not symmetric about its origin, so its outline and courtyard are drawn here.
    body = (far - D2PAK_BODY[0], -D2PAK_BODY[1] / 2, far, D2PAK_BODY[1] / 2)
    yard = (near - 0.25, -max(D2PAK_BODY[1], D2PAK_TAB[1]) / 2 - 0.25, far + 0.25, max(D2PAK_BODY[1], D2PAK_TAB[1]) / 2 + 0.25)
    shapes = box(*body, "F.Fab", 0.1) + box(*yard, "F.CrtYd", 0.05)
    shapes += line(near, -D2PAK_LEAD_PITCH / 2 - D2PAK_LEAD[1] / 2 - 0.3, near + 1.5, -D2PAK_LEAD_PITCH / 2 - D2PAK_LEAD[1] / 2 - 0.3, "F.SilkS", 0.12)  # pin 1 mark
    return footprint(D2PAK_NAME, "TI KTT0002A, TO-263 (D2PAK), for the CSD19536KTT. Land pattern: TI SLPS540C page 14, stencil page 15. Written by board/channel/footprints.py",
                     0, yard[3], 0, 0, pads, shapes)


def ifx_d2pak():
    """Infineon PG-TO263-3 (D2PAK), for the IPB027N10N5 (decisions.md, 34). Same frame and pad numbers as d2pak()."""
    cu = ("F.Cu", "F.Mask", "F.Paste")
    tab_x = IFX_D2PAK_FAR - IFX_D2PAK_TAB[0] / 2
    lead_x = IFX_D2PAK_FAR - IFX_D2PAK_SPAN + IFX_D2PAK_LEAD[0] / 2
    lead_y = (IFX_D2PAK_LEAD_GAP + IFX_D2PAK_LEAD[1]) / 2
    corners = f"\t\t(roundrect_rratio {f(IFX_D2PAK_RADIUS / IFX_D2PAK_LEAD[1])})\n"
    pads = pad(1, "smd", "roundrect", lead_x, -lead_y, *IFX_D2PAK_LEAD, cu, corners)      # gate
    pads += pad(3, "smd", "roundrect", lead_x, lead_y, *IFX_D2PAK_LEAD, cu, corners)      # source
    tab_corners = f"\t\t(roundrect_rratio {f(IFX_D2PAK_RADIUS / min(IFX_D2PAK_TAB))})\n"
    pads += pad(2, "smd", "roundrect", tab_x, 0, *IFX_D2PAK_TAB, ("F.Cu", "F.Mask"), tab_corners)    # drain (the tab)
    cols, rows = IFX_D2PAK_PASTE_GRID
    px, py = IFX_D2PAK_TAB[0] / cols, IFX_D2PAK_TAB[1] / rows
    paste_corners = f"\t\t(roundrect_rratio {f(IFX_D2PAK_RADIUS / IFX_D2PAK_PASTE)})\n"
    for i in range(cols):
        for j in range(rows):
            pads += pad("", "smd", "roundrect", tab_x + (i - (cols - 1) / 2) * px, (j - (rows - 1) / 2) * py,
                        IFX_D2PAK_PASTE, IFX_D2PAK_PASTE, ("F.Paste",), paste_corners)
    assert 0.55 < cols * rows * IFX_D2PAK_PASTE ** 2 / (IFX_D2PAK_TAB[0] * IFX_D2PAK_TAB[1]) < 0.65, "paste should cover about 60 % of the tab"
    far, near = IFX_D2PAK_FAR, IFX_D2PAK_FAR - IFX_D2PAK_SPAN
    assert near < far - IFX_D2PAK_H < near + IFX_D2PAK_LEAD[0], "the lead tips should land on the lead lands"
    body = (far - IFX_D2PAK_BODY[0], -IFX_D2PAK_BODY[1] / 2, far, IFX_D2PAK_BODY[1] / 2)
    half = max(IFX_D2PAK_BODY[1], IFX_D2PAK_TAB[1]) / 2 + 0.25
    yard = (near - 0.25, -half, far + 0.25, half)
    shapes = box(*body, "F.Fab", 0.1) + box(*yard, "F.CrtYd", 0.05)
    top = -lead_y - IFX_D2PAK_LEAD[1] / 2 - 0.3
    shapes += line(near, top, near + 1.5, top, "F.SilkS", 0.12)  # pin 1 mark
    return footprint(IFX_D2PAK_NAME, "Infineon PG-TO263-3 (D2PAK), for the IPB027N10N5. Land pattern: Infineon IPB027N10N5 data sheet Rev. 2.4 page 10 "
                     "(drawing Z8B00003324); paste: design decision. Written by board/channel/footprints.py", 0, yard[3], 0, 0, pads, shapes)


# ---------------------------------------------------------------- the full-feature blocks (2026-11-29)
# Each from its maker's land drawing; the document, revision and PDF page are in each description and in
# ../datasheet-log.md, "The full-feature blocks". Where KiCad's own footprint matched closely it is used instead and the
# difference is recorded in landpatterns.md.
BGA_NAME = "Lattice_caBGA-256_14x14mm_P0.8mm_Pad0.36mm_NSMD"     # LFE5U-25F / -45F
BGA_ROWS = "ABCDEFGHJKLMNPRT"   # FPGA-DS-02053 v8.8 p99 and the pinout file: I, O, Q and S are skipped
BGA_PITCH = 0.8                 # FPGA-DS-02053 p99: e 0.80 BSC
BGA_LAND = 0.36                 # FPGA-TN-02024 v5.7 p13 table 3.2: optimum NSMD land at 0.80 mm pitch
BGA_MASK = 0.05                 # no reference, design decision: the mask opening 0.05 mm larger all round (NSMD)
BGA_BODY = 14.0                 # p99: D/E 14.0 BSC
DGX_NAME = "TI_DGX0019A_VSSOP-19_3x5.1mm_P0.5mm"                  # TPS48111 battery switch controller
DGX_PAD = (1.45, 0.3)           # SLUSEE5E p48: 20 positions, 1.45 x 0.3, position 16 empty
DGX_ROW_TO_ROW, DGX_PITCH, DGX_BODY = 4.4, 0.5, (3.0, 5.1)       # p48 (4.4); p47 body 2.9-3.1 x 5.0-5.2
DNH_NAME = "TI_DNH0008A_SON-8_3.3x3.3mm_P0.65mm"                  # CSD19538Q3A holding-brake MOSFET
DDC_NAME = "TI_DDC0006A_SOT-23-6_Thin"                            # TLV62569PDDC regulators
PW16_NAME = "TI_PW0016A_TSSOP-16_4.4x5mm_P0.65mm"                 # AM26LV32E, AM26LV31E, ADS1220
PW14_NAME = "TI_PW0014A_TSSOP-14_4.4x5mm_P0.65mm"                 # LM339LV
DBZ_NAME = "TI_DBZ0003A_SOT-23-3"                                  # ESD2CAN24
OT6_NAME = "Microchip_OT_SOT-23-6"                                 # 24AA025E48
FUSE_NAME = "Littelfuse_456SDE_NANO2"                              # 0456050.DRSDE battery fuse
SRP4020_NAME = "L_Bourns_SRP4020TA_4.45x4.06mm"                    # 2.2 uH, TLV62569 regulators


def bga():
    """256 round lands; ball A1 at the top left, numbers along x, letters down y, as KiCad's own BGA-256 and Lattice's
    drawing (A1 corner index at the top left seen from above)."""
    pads = ""
    extra = f"\t\t(solder_mask_margin {f(BGA_MASK)})\n"
    for r, row in enumerate(BGA_ROWS):
        for c in range(16):
            pads += pad(f"{row}{c + 1}", "smd", "circle", (c - 7.5) * BGA_PITCH, (r - 7.5) * BGA_PITCH, BGA_LAND, BGA_LAND, ("F.Cu", "F.Mask", "F.Paste"), extra)
    half = BGA_BODY / 2 + 1.0
    return footprint(BGA_NAME, "Lattice caBGA-256, 14 x 14 mm, 0.8 mm pitch, for the LFE5U-25F/-45F (BG256). Package: FPGA-DS-02053 v8.8 page 99. "
                     "Lands: FPGA-TN-02024 v5.7 page 13, 0.36 mm NSMD. Written by board/channel/footprints.py", half, half, BGA_BODY, BGA_BODY, pads)


def dgx():
    """Two rows of ten positions, pin 1 at the top left; TI leaves position 16 empty for 0.8 mm between its high- and
    low-voltage pins (SLUSEE5E p1), so no pad is drawn there."""
    cu = ("F.Cu", "F.Mask", "F.Paste")
    corners = f"\t\t(roundrect_rratio {f(TI_PAD_RADIUS / DGX_PAD[1])})\n"
    pads = ""
    for i in range(10):
        y = (i - 4.5) * DGX_PITCH
        pads += pad(1 + i, "smd", "roundrect", -DGX_ROW_TO_ROW / 2, y, *DGX_PAD, cu, corners)
        if 20 - i != 16:
            pads += pad(20 - i, "smd", "roundrect", DGX_ROW_TO_ROW / 2, y, *DGX_PAD, cu, corners)
    return footprint(DGX_NAME, "TI DGX0019A, 19-pin VSSOP, for the TPS48111-Q1. Land pattern: TI SLUSEE5E page 48. Written by board/channel/footprints.py",
                     DGX_ROW_TO_ROW / 2 + DGX_PAD[0] / 2 + 0.25, DGX_BODY[1] / 2 + 0.25, DGX_BODY[0], DGX_BODY[1], pads)


def dnh():
    """TI DNH0008A: source pins 1 to 3 and gate 4 down the left; the drain pad (9) with four fingers (5 to 8, bottom
    to top) on the right. Lands are TI's solder-mask openings (SLPS494 p11, rendered): 0.6 x 0.3 at x = -1.55; the drain
    pad 2.45 tall from x = -0.56 to 1.215, fingers 0.3 tall on to x = 1.85."""
    cu = ("F.Cu", "F.Mask", "F.Paste")
    pads = ""
    for i in range(4):
        y = (i - 1.5) * 0.65
        pads += pad(1 + i, "smd", "rect", -1.55, y, 0.6, 0.3, cu)
        pads += pad(8 - i, "smd", "rect", (1.215 + 1.85) / 2, y, 1.85 - 1.215, 0.3, cu)
    pads += pad(9, "smd", "rect", (-0.56 + 1.215) / 2, 0, 1.215 + 0.56, 2.45, cu)
    return footprint(DNH_NAME, "TI DNH0008A, 8-pin SON 3.3 x 3.3 mm, for the CSD19538Q3A. Land pattern: TI SLPS494 page 11. Written by board/channel/footprints.py",
                     1.85 + 0.25, 1.65 + 0.25, 3.3, 3.3, pads)


def ddc():
    return two_rows(DDC_NAME, "TI DDC0006A, SOT-23-6 thin, for the TLV62569PDDC. Land pattern: TI SLVSDG1C page 25.", 6, 1.1, 0.6, 2.7, 0.95, (1.6, 2.9), TI_PAD_RADIUS)


def pw16():
    return two_rows(PW16_NAME, "TI PW0016A, TSSOP-16, for the AM26LV32E, AM26LV31E and ADS1220. Land pattern: TI SLLS849E page 26.", 16, 1.5, 0.45, 5.8, 0.65, (4.4, 5.0), TI_PAD_RADIUS)


def pw14():
    return two_rows(PW14_NAME, "TI PW0014A, TSSOP-14, for the LM339LV. Land pattern: TI LM339LV datasheet page 66.", 14, 1.5, 0.45, 5.8, 0.65, (4.4, 5.0), TI_PAD_RADIUS)


def ot6():
    return two_rows(OT6_NAME, "Microchip OT, SOT-23-6, for the 24AA025E48. Land pattern: Microchip DS20002124K page 26 (drawing C04-2028-OT).", 6, 1.1, 0.6, 2.8, 0.95, (1.6, 2.9))


def dbz():
    """Pins 1 and 2 on the left, 1.9 mm apart; pin 3 alone on the right (ESD2CAN24 datasheet page 24)."""
    cu = ("F.Cu", "F.Mask", "F.Paste")
    corners = f"\t\t(roundrect_rratio {f(TI_PAD_RADIUS / 0.6)})\n"
    pads = pad(1, "smd", "roundrect", -1.05, -0.95, 1.3, 0.6, cu, corners) + pad(2, "smd", "roundrect", -1.05, 0.95, 1.3, 0.6, cu, corners)
    pads += pad(3, "smd", "roundrect", 1.05, 0, 1.3, 0.6, cu, corners)
    return footprint(DBZ_NAME, "TI DBZ0003A, SOT-23-3, for the ESD2CAN24. Land pattern: TI ESD2CAN24-Q1 datasheet page 24. Written by board/channel/footprints.py",
                     1.05 + 0.65 + 0.25, 1.45 + 0.25, 1.3, 2.9, pads)


def fuse():
    """Two square lands 5.175 mm, 5.886 mm apart; solder paste 3.70 x 5.175 on each (Littelfuse 456SDE datasheet p3)."""
    x = (5.886 + 5.175) / 2
    pads = ""
    for n, sign in ((1, -1), (2, 1)):
        pads += pad(n, "smd", "rect", sign * x, 0, 5.175, 5.175, ("F.Cu", "F.Mask"))
        pads += pad("", "smd", "rect", sign * x, 0, 3.70, 5.175, ("F.Paste",))
    return footprint(FUSE_NAME, "Littelfuse 456SDE NANO2 fuse, 12.2 x 4.5 mm. Land: Littelfuse 456SDE datasheet page 3. Written by board/channel/footprints.py",
                     x + 5.175 / 2 + 0.25, 5.175 / 2 + 0.25, 12.2, 4.5, pads)


def srp4020():
    """Two lands 1.5 x 2.4 mm, 5.2 mm overall and 2.2 mm between them (Bourns SRP4020TA datasheet, "Recommended Layout")."""
    cu = ("F.Cu", "F.Mask", "F.Paste")
    pads = pad(1, "smd", "rect", -1.85, 0, 1.5, 2.4, cu) + pad(2, "smd", "rect", 1.85, 0, 1.5, 2.4, cu)
    return footprint(SRP4020_NAME, "Bourns SRP4020TA power inductor, 4.45 x 4.06 mm. Land: Bourns SRP4020TA datasheet page 1. Written by board/channel/footprints.py",
                     2.6 + 0.25, 2.03 + 0.25, 4.45, 4.06, pads)


LGA14_NAME = "TDK_LGA-14_3x2.5mm_P0.5mm"                           # ICM-42688-P motion sensor


def lga14():
    """TDK gives no land pattern for the ICM-42688-P (DS-000347 v1.9). The land centres are KiCad's own LGA-14 3 x 2.5 mm,
    which match TDK's package drawing (p54: leads on 0.5 mm pitch, pin 1 at the top left); the lands are made the leads'
    nominal width, 0.25 mm (p54), not KiCad's 0.35, so that 0.2 mm stays between them as the board's rule asks
    (KiCad's left 0.15 mm, and 0.175 at the corners). Their length stays KiCad's 0.625 mm. No reference, design decision."""
    cu = ("F.Cu", "F.Mask", "F.Paste")
    pads = ""
    side = [(-1.1625, -0.75), (-1.1625, -0.25), (-1.1625, 0.25), (-1.1625, 0.75)]
    for i, (x, y) in enumerate(side):
        pads += pad(1 + i, "smd", "rect", x, y, 0.625, 0.25, cu)              # 1 to 4 down the left
        pads += pad(11 - i, "smd", "rect", -x, y, 0.625, 0.25, cu)            # 8 to 11 up the right
    for i, x in enumerate((-0.5, 0.0, 0.5)):
        pads += pad(5 + i, "smd", "rect", x, 0.9125, 0.25, 0.625, cu)        # 5 to 7 along the bottom
        pads += pad(14 - i, "smd", "rect", x, -0.9125, 0.25, 0.625, cu)      # 12 to 14 along the top, 14 at the left
    return footprint(LGA14_NAME, "TDK LGA-14, 3 x 2.5 mm, for the ICM-42688-P. TDK gives no land pattern: centres as KiCad's LGA-14, lands the leads' "
                     "0.25 mm width (DS-000347 v1.9 p54). Written by board/channel/footprints.py", 1.5 + 0.25, 1.25 + 0.25, 3.0, 2.5, pads)


if __name__ == "__main__":
    LIBRARY.mkdir(exist_ok=True)
    for name, body in ((LGA14_NAME, lga14()), (BGA_NAME, bga()), (DGX_NAME, dgx()), (DNH_NAME, dnh()), (DDC_NAME, ddc()), (PW16_NAME, pw16()), (PW14_NAME, pw14()),
                       (OT6_NAME, ot6()), (DBZ_NAME, dbz()), (FUSE_NAME, fuse()), (SRP4020_NAME, srp4020())):
        (LIBRARY / f"{name}.kicad_mod").write_text(body)
        print(f"wrote {LIBRARY.name}/{name}.kicad_mod")
    for name, body in ((FET_NAME, mosfet()), (D2PAK_NAME, d2pak()), (IFX_D2PAK_NAME, ifx_d2pak()), (DRV_NAME, driver()), (AMP_NAME, amplifier()), (GATE_NAME, gate()), (SOT6_NAME, sot6()), (SOIC8_NAME, soic8()), (FPGA_NAME, fpga()),
                       (FLASH_NAME, flash()), (OSC_NAME, oscillator()), (FT_NAME, bridge()), (MUX_NAME, mux()), (ADC_NAME, converter()), (SW_NAME, switch()),
                       (ISO_NAME, isolator()), (CAN_NAME, can()), (DIODE_NAME, diode())):
        (LIBRARY / f"{name}.kicad_mod").write_text(body)
        print(f"wrote {LIBRARY.name}/{name}.kicad_mod")
