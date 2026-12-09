#!/usr/bin/env python3
"""What kind of net each net of the channel board is, for the router (2026-12-09).

A PROPOSAL FOR THE OWNER TO CORRECT. Every line here was sorted by the net's NAME alone, by Claude. No datasheet was
read for it and no simulation run: "no reference, design decision" throughout. A net in the wrong list is routed
with the wrong priorities, never unsafely: clearances, the 0.6 mm rule round battery voltage and which nets are
protected are decided elsewhere (layout.py: HV_NETS, SAFETY_NETS) and are not changed by this file.

What a kind does (tools/router/negotiate.py; the weights are listed in tools/router/README.md):
  noisy   voltage or current that changes fast and hard: switching nodes, gates, clocks, PWM. Quiet nets pay to
          run within 1 mm of its copper.
  quiet   a small signal a noisy neighbour would disturb: current sense, ADC inputs, references, feedback pins.
          Pays to run within 1 mm of noisy copper or over an inductor; few vias.
  slow    lamps, buttons, identification, spare pins: gives way to everything else, and may use more vias.
  pairs   two nets that carry one signal between them: routed side by side.
Any other net is plain logic.

The rules of thumb behind the lists, and where they come from:
  - Keep sense lines as a pair, away from the switching node (TI, "Best Practices for Board Layout of Motor
    Drivers", SLVA959; TI Precision Labs, "Current sense amplifiers: shunt resistor layout").
  - Keep clocks and other fast edges short, with few layer changes, away from analogue inputs (general practice;
    a layer change moves the return current to another plane).
  - Run differential pairs together (USB 2.0, RS-422 encoder lines, CAN).
These documents were found by a web search on 2026-12-09 and their titles read; their text was NOT read through.
They are named so the owner can check, not as proof.

Run it to see the table:  python3 netkinds.py [board.kicad_pcb]
"""
import fnmatch

NOISY = ["PH_?", "MOT_?", "GH_?", "GL_?", "BK*_SW", "BK*_BST", "SW_GATE", "SW_BST", "CHOP_D", "CHOP_G", "BRAKE_G", "CPH", "CPL", "VCP",
         "CLK12", "CLK12_USB", "FPGA_MCLK", "SCLK", "S_SCLK", "FLASH_SCK", "JTAG_TCK", "FT_TCK", "ENC?_CLK", "ENC?_CLK_?",
         "INH_?", "INL_?", "DRV_INH_?", "DRV_INL_?", "BRAKE_PWM", "CHOP_FPGA", "CHOP_IN", "CHOP_OUT"]
QUIET = ["SNS_?_?", "ISNS_?", "SO_?", "CURR_?", "SENS_?", "SENS_RAW", "SENS_MID_?", "VBUS_SENSE", "VBUS_SENSE_MID", "TEMP_*", "BRIDGE_*",
         "+V_SENS", "+3V3_ADC", "ADC?_DECAP", "IMON", "OC_??_REF", "OV_REF", "OV_SENSE", "OV_MID", "OV_TRIP_REF", "FT_REF", "BK*_FB",
         "CF_?", "PF_?", "SENS_ILIM", "CURR_FILTER", "PHASE_FILTER"]
SLOW = ["LED_*", "BTN_*", "CFG1", "ID_SCL", "ID_SDA", "X?", "X1?", "XP?", "XP1?", "LIM?", "LIM?_IN", "DONE", "INITN", "PROGRAMN",
        "MUXS_MODE", "MUX5_PR1", "SENS_5V_SEL", "SENS_ON", "USB_CC?", "FORCE", "FORCE_IN", "CAN_TERM"]
PAIRS = [("USB_DP", "USB_DM"), ("CANH", "CANL"), ("ISNS_P", "ISNS_N"), ("BRIDGE_P", "BRIDGE_N"), ("BRIDGE_P_IN", "BRIDGE_N_IN")] \
    + [(f"SNS_P_{p}", f"SNS_N_{p}") for p in "ABC"] \
    + [(f"ENC{n}_{s}P", f"ENC{n}_{s}N") for n in "12" for s in "ABZ"] + [(f"ENC{n}_CLK_P", f"ENC{n}_CLK_N") for n in "12"]
# Parts whose body is a source of magnetic field at the switching frequency: quiet nets pay to pass under or beside.
NOISY_PARTS = ["L?", "L??"]            # the regulators' inductors (not the ferrite beads, FB?)

# What each kind is given. yield: the share of the price of shared and fought-over space the net pays (less than 1:
# it holds its ground and others move). via: its own price of a via, in mm of track. cap: the most vias, after which
# its via price rises. None: the router's ordinary value.
SETTINGS = {
    "noisy": {"yield": 0.7, "via": 4.0, "cap": 2},
    "quiet": {"yield": 0.7, "via": 4.0, "cap": 2},
    "pair": {"yield": 0.7, "via": 4.0, "cap": 2},
    "slow": {"yield": 2.0, "via": 1.0, "cap": None},
    "safety": {"yield": 0.5, "via": None, "cap": None},      # given by layout.py to its protected nets, on top of a kind
}


def kind(net):
    """'noisy', 'quiet', 'slow' or '' (plain logic). The first list that names the net wins, in that order."""
    for name, patterns in (("noisy", NOISY), ("quiet", QUIET), ("slow", SLOW)):
        if any(fnmatch.fnmatchcase(net, p) for p in patterns):
            return name
    return ""


def apply(neg, nets, protected=(), log=print):
    """Set a router up from the lists: nets = the names it is to route. Returns a line that says what was set."""
    kinds = {n: kind(n) for n in nets}
    paired = [(a, b) for a, b in PAIRS if a in nets and b in nets]
    in_pair = {n for pair in paired for n in pair}
    for n, k in kinds.items():
        if k in ("noisy", "quiet"):
            neg.net_kind[n] = k
        chosen = [SETTINGS[k]] if k else []
        if n in in_pair:
            chosen.append(SETTINGS["pair"])
        if n in protected:
            chosen.append(SETTINGS["safety"])
        if chosen:
            neg.net_yield[n] = min(s["yield"] for s in chosen)
            vias = [s["via"] for s in chosen if s["via"] is not None]
            if vias:
                neg.net_via_cost[n] = max(vias) / neg.pitch          # mm of track, as grid steps
            caps = [s["cap"] for s in chosen if s["cap"] is not None]
            if caps:
                neg.net_via_cap[n] = min(caps)
    neg.set_pairs(paired)
    count = {k: sum(v == k for v in kinds.values()) for k in ("noisy", "quiet", "slow", "")}
    return (f"net kinds (a proposal, board/channel/netkinds.py): {count['noisy']} noisy, {count['quiet']} quiet, {count['slow']} slow, "
            f"{count['']} plain; {len(paired)} pairs")


if __name__ == "__main__":
    import sys
    import pcbnew
    board = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else "kicad/channel.kicad_pcb")
    names = sorted({p.GetNetname() for fp in board.GetFootprints() for p in fp.Pads() if p.GetNetname() and not p.GetNetname().startswith("unconnected")})
    in_pair = {n: m for a, b in PAIRS for n, m in ((a, b), (b, a))}
    for k in ("noisy", "quiet", "slow", ""):
        mine = [n + (f" (pair with {in_pair[n]})" if n in in_pair and in_pair[n] in names else "") for n in names if kind(n) == k]
        print(f"{k or 'plain logic'} ({len(mine)}): " + ", ".join(mine) + "\n")
    missing = [n for pair in PAIRS for n in pair if n not in names]
    print("named in PAIRS but not on the board: " + (", ".join(missing) or "none"))
