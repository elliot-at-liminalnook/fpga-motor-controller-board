#!/usr/bin/env python3
"""Every register's frames, against frames worked out by hand.

The "hand" side is the table below: bytes written out as hexadecimal text, each from a sum shown beside it.
The library must produce exactly those bytes, and must read the hand-written replies back as the stated figures.

The sums (can_regs2.v's header; sim/14_closed_loop/rig.py for the units):
  a frame's three bytes      address (+ 0x80 for a write), value high byte, value low byte
  current                    raw = amperes / 165 x 32768, rounded      10 A -> 1985.94 -> 1986 = 0x07C2
                                                                       -5 A -> -992.97 -> -993 = 0xFC1F (two's complement)
                                                                       60 A -> 11915.64 -> 11916 = 0x2E8C (the reset value
                                                                       can_regs2.v itself gives register 32: "16'sd11916")
                                                                       30 A -> 5957.82 -> 5958 = 0x1746
  speed                      counts per ms = rpm / 60 x 8192 x 0.001   3000 rpm -> 409.6 -> 410 = 0x019A
  position                   counts = turns x 8192                     -1.5 turns -> -12288 = 0xD000
  bus voltage                volts = code x 85.7 / 4096                code 2409 = 0x0969 -> 50.40 V
  angle                      degrees = raw x 360 / 65536               0x4000 -> 90

Also checked: that the register list and the status bits here still match the Verilog's text (so a change there
that this library has not followed fails here), and the status word bit by bit.

usage: test_registers.py
"""
import re

from common import ROOT, Report
from motorctl import registers as R
from motorctl import protocol as P
from motorctl.controller import Channel
from motorctl.simboard import SimBoard
from motorctl.transport import LoopbackTransport

report = Report("motorctl: every register against hand-worked frames")
H = bytes.fromhex

# ---------------------------------------------------------------------------------------------------------------
print("1. Writes: the raw value, the hand-worked bytes")
# address, raw value written, the three bytes by hand, what it is
WRITES = [
    (0, 1, "80 00 01", "control: run"),
    (0, 2, "80 00 02", "control: clear faults"),
    (0, 0, "80 00 00", "control: stop"),
    (1, R.amps_to_q15(10), "81 07 C2", "iq target 10 A"),
    (1, R.amps_to_q15(-5), "81 FC 1F", "iq target -5 A"),
    (2, R.amps_to_q15(-5), "82 FC 1F", "id target -5 A"),
    (3, 2334, "83 09 1E", "kp 2334 = 0x091E"),
    (4, 2463, "84 09 9F", "ki 2463 = 0x099F"),
    (5, 0, "85 00 00", "heartbeat"),
    (6, R.settings_word(phase_filter_in=True, mode=R.MODE_SPEED, field_weakening_amps=20), "86 14 06",
     "settings: 20 A of field weakening (0x14 in the high byte), speed mode (1 in bits 3:2 = 4), phase filter in (2)"),
    (7, R.rpm_to_counts_per_ms(3000), "87 01 9A", "target 3000 rpm = 410 counts/ms"),
    (7, R.turns_to_counts(-1.5), "87 D0 00", "target -1.5 turns = -12288 counts"),
    (12, 300, "8C 01 2C", "gain 1 = 300"),
    (13, -2, "8D FF FE", "gain 2 = -2"),
    (16, 1, "90 00 01", "find out the motor"),
    (17, R.amps_to_q15(10), "91 07 C2", "test current 10 A"),
    (18, 21, "92 00 15", "21 pole pairs"),
    (19, 6583, "93 19 B7", "sensor offset 6583 = 0x19B7"),
    (20, 1, "94 00 01", "sensor counts backwards"),
    (29, 1612, "9D 06 4C", "feed-forward 1612 = 0x064C"),
    (30, R.amps_to_q15(30), "9E 17 46", "battery draw limit 30 A"),
    (31, R.amps_to_q15(10), "9F 07 C2", "battery charge limit 10 A"),
    (38, 1920, "A6 07 80", "speed ceiling 1920 counts/ms"),
    (32, R.amps_to_q15(60), "A0 2E 8C", "winding limit 60 A (address 32 = 0x20, + 0x80)"),
]
bad = []
for address, raw, by_hand, what in WRITES:
    for channel, ident in ((1, 0x100), (2, 0x110)):
        f = P.write_frame(channel, address, raw)
        if f.can_id != ident or f.data != H(by_hand) or not f.fd or f.brs:
            bad.append(f"{what}: {f} on channel {channel}, by hand {ident:03X} {by_hand}")
report(not bad, f"{len(WRITES)} writes, on both channels (identifiers 0x100 and 0x110), give the hand-worked bytes" + "".join("\n        " + b for b in bad))
written = {a for a, *_ in WRITES}
want = {a for a, r in R.REGISTERS.items() if "w" in r.access}
report(written == want, f"the table writes every writable register ({len(want)} of them)" + ("" if written == want else f": missing {sorted(want - written)}, extra {sorted(written - want)}"))

# ---------------------------------------------------------------------------------------------------------------
print("2. Reads: the question's bytes, a hand-written reply, and what the library makes of it")
near = lambda got, want_, tol: abs(got - want_) <= tol                                       # noqa: E731
# address, reply bytes by hand, how to convert, the figure by hand, tolerance, what
READS = [
    (0, "00 00 00", int, 0, 0, "control reads as 0"),
    (1, "01 07 C2", R.q15_to_amps, 10.0, 0.003, "iq target: 1986 x 165 / 32768 = 10.0003 A"),
    (2, "02 FC 1F", R.q15_to_amps, -5.0, 0.003, "id target: -993 -> -5.0002 A"),
    (3, "03 09 1E", P.signed16, 2334, 0, "kp"),
    (4, "04 09 9F", P.signed16, 2463, 0, "ki"),
    (5, "05 00 00", int, 0, 0, "heartbeat reads as 0"),
    (6, "06 14 06", lambda v: tuple(R.split_settings(v).values()), (False, True, 1, 20, "ramp"), None, "settings: filter fast, phase filter in, mode 1, 20 A"),
    (7, "07 01 9A", R.counts_per_ms_to_rpm, 3002.93, 0.01, "target: 410 counts/ms x 7.32421875 = 3002.93 rpm"),
    (8, "08 03 25", lambda v: R.decode_status(v).state_name, "RUN", None, "status 0x0325"),
    (9, "09 FC 1F", R.q15_to_amps, -5.0, 0.003, "id measured"),
    (10, "0A 07 C2", R.q15_to_amps, 10.0, 0.003, "iq measured"),
    (11, "0B 40 00", R.angle_to_degrees, 90.0, 1e-9, "angle 0x4000 = a quarter turn"),
    (12, "0C 01 2C", P.signed16, 300, 0, "gain 1"),
    (13, "0D FF FE", P.signed16, -2, 0, "gain 2 (negative)"),
    (14, "0E FE 66", R.counts_per_ms_to_rpm, -3002.93, 0.01, "speed: 0xFE66 = -410 counts/ms"),
    (15, "0F 30 00", R.counts_to_turns, 1.5, 1e-9, "position 0x3000 = 12288 counts"),
    (16, "10 00 00", int, 0, 0, "identify reads as 0"),
    (17, "11 07 C2", R.q15_to_amps, 10.0, 0.003, "test current"),
    (18, "12 00 15", int, 21, 0, "pole pairs"),
    (19, "13 19 B7", int, 6583, 0, "sensor offset"),
    (20, "14 00 01", int, 1, 0, "sensor direction"),
    (21, "15 01 68", P.signed16, 360, 0, "identification: voltage difference"),
    (22, "16 01 F0", P.signed16, 496, 0, "identification: current difference"),
    (23, "17 00 79", int, 121, 0, "identification: L / R"),
    (24, "18 E4 93", P.signed16, -7021, 0, "identification: counts moved (negative: sensor backwards)"),
    (25, "19 19 9A", P.signed16, 6554, 0, "identification: voltage difference between two speeds"),
    (26, "1A FF 30", P.signed16, -208, 0, "identification: speed difference (negative)"),
    (27, "1B 00 41", int, 0x41, 0, "identification flags: done, made slower twice"),
    (28, "1C 09 69", R.vbus_code_to_volts, 50.40, 0.005, "bus voltage: 2409 x 85.7 / 4096 = 50.403 V"),
    (29, "1D 06 4C", P.signed16, 1612, 0, "feed-forward"),
    (30, "1E 17 46", R.q15_to_amps, 30.0, 0.003, "battery draw limit: 5958 -> 30.0009 A"),
    (31, "1F 07 C2", R.q15_to_amps, 10.0, 0.003, "battery charge limit"),
    (33, "21 0B 03", int, 0x0B03, 0, "startup passed and stationary"),
    (34, "22 08 00", int, 2048, 0, "board thermistor code"),
    (36, "24 18 13", int, 0x1813, 0, "thermal burst"),
    (38, "26 07 80", int, 1920, 0, "speed ceiling"),
    (39, "27 11 99", int, 4505, 0, "speed guard on commissioning ceiling"),
    (37, "25 17 46", int, 5958, 0, "effective winding limit"),
    (40, "28 B0 01", int, 45057, 0, "pack boost, both active, one time bin"),
    (41, "29 17 45", int, 5957, 0, "channel draw allocation"),
    (42, "2A F8 3E", R.q15_to_amps, -10., .003, "negative bridge current estimate"),
    (43, "2B 00 00", int, 0, 0, "no return requested"),
    (35, "23 07 D0", int, 2000, 0, "motor thermistor code"),
    (32, "20 2E 8C", R.q15_to_amps, 60.0, 0.003, "winding limit: 11916 -> 60.002 A"),
]
bad = []
for address, reply, convert, figure, tol, what in READS:
    for channel, ident in ((1, 0x100), (2, 0x110)):
        q = P.read_frame(channel, address)
        if q.can_id != ident or q.data != bytes([address, 0, 0]):
            bad.append(f"{what}: the question is {q}")
        got = P.parse_reply(P.Frame(ident + 1, H(reply)))
        if got is None or got[:2] != (channel, address):
            bad.append(f"{what}: reply {reply} parsed as {got}")
            continue
        value = convert(got[2])
        if (value != figure) if tol is None else not near(value, figure, tol):
            bad.append(f"{what}: {value!r}, by hand {figure!r}")
report(not bad, f"{len(READS)} reads on both channels: question bytes 'address 00 00', replies (0x101, 0x111) decoded to the hand-worked figures" + "".join("\n        " + b for b in bad))
report({a for a, *_ in READS} == set(range(44)) == set(R.REGISTERS), "the table reads every register, 0 to 43")
report(P.parse_reply(P.Frame(0x100, H("08 03 25"))) is None and P.parse_reply(P.Frame(0x101, H("08 03"))) is None
       and P.parse_reply(P.Frame(0x101, H("88 03 25"))) is None and P.parse_reply(P.Frame(0x121, H("08 03 25"))) is None,
       "not taken for a reply: a command's identifier, two bytes, the write bit set, another node's identifier")

# ---------------------------------------------------------------------------------------------------------------
print("3. Units: the edges")
report(R.amps_to_q15(60) == R.I_MAX_RESET_RAW == 11916, "60 A is 11916, the figure can_regs2.v resets register 32 to")
report(R.amps_to_q15(0.005) == 1 and R.amps_to_q15(-164.99) == -32766, "one step is 5 mA; -164.99 A is -32766")
report.raises(ValueError, lambda: R.amps_to_q15(165.0), "165 A does not fit (32768)")
report.raises(ValueError, lambda: R.turns_to_counts(4.0), "4 turns does not fit the position target (32768 counts)")
report(R.turns_to_counts(-4.0) == -32768, "-4 turns does (-32768)")
report.raises(ValueError, lambda: R.rpm_to_counts_per_ms(250000), "250 000 rpm does not fit the speed target")
report(R.rpm_to_counts_per_ms(7.32421875) == 1 and R.rpm_to_counts_per_ms(-3000) == -410, "7.32 rpm is one count per millisecond; -3000 rpm is -410")
report.raises(ValueError, lambda: R.settings_word(field_weakening_amps=256), "256 A of field weakening does not fit its 8 bits")
report.raises(ValueError, lambda: R.settings_word(mode=3), "mode 3 does not exist")
report.raises(ValueError, lambda: P.write_frame(1, 64, 0), "register 64 does not exist (six address bits)")
report.raises(ValueError, lambda: P.write_frame(3, 1, 0), "channel 3 does not exist")
report.raises(ValueError, lambda: P.write_frame(1, 1, 65536), "65536 does not fit 16 bits")
report(P.raw16(-1) == 0xFFFF and P.signed16(0x8000) == -32768 and P.signed16(0x7FFF) == 32767, "two's complement at the ends")

# ---------------------------------------------------------------------------------------------------------------
print("4. The status word, bit by bit (channel_core.v)")
BITS = [(2, "run"), (3, "fault_over"), (4, "fault_link"), (5, "driver_ok"), (6, "fault_sense"), (7, "tripped"), (8, "adc_ready"),
        (9, "awake"), (10, "multiplier_bad"), (11, "fault_drv"), (12, "fault_brake"), (13, "fault_still"),
        (14, "z_seen"), (15, "stop_fault")]
bad = []
for bit, name in BITS:
    s = R.decode_status(1 << bit)
    for other_bit, other in BITS:
        if getattr(s, other) != (other == name):
            bad.append(f"bit {bit} alone: {other} reads {getattr(s, other)}")
    if s.state != 0:
        bad.append(f"bit {bit} alone: state {s.state}")
report(not bad, "each of bits 2 to 15 alone sets its own field and no other" + "".join("\n        " + b for b in bad))
report([R.decode_status(v).state_name for v in (0, 1, 2)] == ["OFF", "RUN", "RAMP"], "bits 1:0: 0 OFF, 1 RUN, 2 RAMP (safety.v)")
report(R.decode_status(0x4120).can_run and not R.decode_status(0x8120).can_run,
       "index seen is informational, stop latched blocks run")
report(R.encode_status(fault_drv=True, fault_brake=True, fault_still=True, z_seen=True, stop_fault=True) == 0xF920,
       "status bits 11 to 15 encode above ready and driver OK")
# three whole words by hand
s = R.decode_status(0x0120)       # 0x100 converters ready + 0x20 driver's fault line high
report(s.state_name == "OFF" and not s.run and s.adc_ready and s.driver_ok and not s.awake and s.faults == [] and s.can_run,
       "0x0120 = ready and idle: OFF, converters ready, gate driver reports no fault, nothing standing")
s = R.decode_status(0x0325)       # 0x200 awake + 0x100 + 0x20 + 0x04 run + 0x01 RUN
report(s.state_name == "RUN" and s.run and s.awake and s.adc_ready and s.driver_ok and s.faults == [], "0x0325 = running: RUN, bridge enabled, driver awake")
s = R.decode_status(0x05D8)       # 0x400 multiplier + 0x100 + 0x80 trip + 0x40 sense + 0x10 link + 0x08 over; bit 5 clear
report(s.faults == ["fault_over", "fault_link", "fault_sense", "tripped", "multiplier_bad", "driver_fault"] and not s.can_run and s.state == 0,
       "0x05D8 = every fault at once, the driver's line low: all six named")
report(all(R.decode_status(R.encode_status(state=st, fault_over=a, fault_link=b, driver_ok=c, fault_sense=d, tripped=e, adc_ready=f, awake=g, multiplier_bad=h)).raw
           == R.encode_status(state=st, fault_over=a, fault_link=b, driver_ok=c, fault_sense=d, tripped=e, adc_ready=f, awake=g, multiplier_bad=h)
           for st in (0, 1, 2) for a in (0, 1) for b in (0, 1) for c in (0, 1) for d in (0, 1) for e in (0, 1) for f in (0, 1) for g in (0, 1) for h in (0, 1))
       and R.encode_status(state=1, awake=True) == 0x0325 and R.encode_status() == 0x0120,
       "the simulated board's status word (encode_status) gives 0x0120 and 0x0325 for those two, and decodes back for all 768 combinations")
report(len(R.decode_status(0x0325).lines()) == 16, "the printed form has a line for the word, the state and each of the fourteen bits")

# ---------------------------------------------------------------------------------------------------------------
print("5. The library's commands put the hand-worked frames on the bus (simulated board; every frame sent is recorded)")
t = LoopbackTransport(SimBoard())
ch = Channel(t, 1)


def writes_since(mark):
    return [f.data.hex(" ").upper() for f in t.sent[mark:] if f.data[0] & 0x80]


def sent_by(call):
    mark = len(t.sent)
    call()
    return writes_since(mark)


report(sent_by(ch.heartbeat) == ["85 00 00"], "heartbeat(): 85 00 00")
report(sent_by(ch.stop) == ["80 00 00"], "stop(): 80 00 00")
got = sent_by(ch.clear_faults)
report(got == ["80 00 00", "80 00 02"], f"clear_faults(): stop, then (once OFF is read back) 80 00 02: {got}")
got = sent_by(lambda: ch.set_torque(10))
report(got == ["81 07 C2"], f"set_torque(10) in torque mode: 81 07 C2 alone: {got}")
got = sent_by(lambda: ch.set_speed(3000, 30, g1=300, g2=-2))
report(got == ["81 00 00", "8C 01 2C", "8D FF FE", "87 01 9A", "86 00 04", "81 17 46"],
       f"set_speed(3000 rpm, limit 30 A, gains 300 and -2): current 0, gains, target, mode, and the limit LAST: {got}")
got = sent_by(lambda: ch.set_speed(-3000, 30))
report(got == ["87 FE 66", "86 00 04", "81 17 46"], f"set_speed(-3000) when already in speed mode: target FE 66, mode, limit: {got}")
got = sent_by(lambda: ch.set_position(-1.5, 10))
report(got == ["81 00 00", "87 D0 00", "86 00 08", "81 07 C2"], f"set_position(-1.5 turns, 10 A): limit 0 first, target D0 00, mode 2 (86 00 08), limit: {got}")
got = sent_by(lambda: ch.set_torque(-5))
report(got == ["81 00 00", "86 00 00", "81 FC 1F"], f"set_torque(-5) from position mode: limit 0 first, mode 0, then the target: {got}")
got = sent_by(lambda: ch.set_field_current(-5))
report(got == ["82 FC 1F"], f"set_field_current(-5): 82 FC 1F: {got}")
got = sent_by(lambda: ch.set_battery_limits(30, 10))
report(got == ["9E 17 46", "9F 07 C2"], f"set_battery_limits(30, 10): {got}")
got = sent_by(lambda: ch.set_battery_limits(charge_amps=0))
report(got == ["9F 00 00"], f"set_battery_limits(charge 0 = none) leaves the draw limit alone: {got}")
got = sent_by(lambda: ch.set_winding_limit(60))
report(got == ["A0 2E 8C"], f"set_winding_limit(60): A0 2E 8C: {got}")
got = sent_by(lambda: ch.set_field_weakening(20))
report(got == ["86 14 00"], f"set_field_weakening(20) keeps the mode and filter bits (all 0 here): 86 14 00: {got}")
got = sent_by(lambda: ch.set_filters(phase_filter_in=True))
report(got == ["86 14 02"], f"set_filters(phase filter in) keeps the 20 A: 86 14 02: {got}")
report(ch.limits() == {"battery_draw_a": R.q15_to_amps(5958), "battery_charge_a": 0.0, "winding_a": R.q15_to_amps(11916), "field_weakening_a": 20},
       f"limits() reads them back: {ch.limits()}")

# ---------------------------------------------------------------------------------------------------------------
print("6. The library's register list against the Verilog's own text (fails if the Verilog moves on without it)")
text = (ROOT / "fpga/dual/rtl/can_regs2.v").read_text()
read_case = text[text.index("always @* case (addr[5:0])"):text.index("default: rd = 16'd0;")]
write_start = text.index("case (addr[5:0])", text.index("4'd6: if (addr[7]) begin"))
write_case = text[write_start:text.index("endcase", write_start)]
readable = {int(n) for n in re.findall(r"\d'd(\d+): rd =", read_case)}
writable = {int(n) for n in re.findall(r"\d'd(\d+): (?:begin )?(?:if \([^)]+\) )?\w+ <=", write_case)}
mine_r = {a for a, r in R.REGISTERS.items() if "r" in r.access}
mine_w = {a for a, r in R.REGISTERS.items() if "w" in r.access}
report(readable == mine_r, f"readable registers: the Verilog's read case has {len(readable)}, the library {len(mine_r)}" + ("" if readable == mine_r else f"; differ in {sorted(readable ^ mine_r)}"))
report(writable == mine_w, f"writable registers: the Verilog's write case has {len(writable)}, the library {len(mine_w)}" + ("" if writable == mine_w else f"; differ in {sorted(writable ^ mine_w)}"))
report("i_max <= 16'sd11916" in text and "pairs <= 6'd7" in text, "reset values: i_max 11916 and pairs 7, as the library's RESET table")
report("pairs <= value[5:0]" in text and "offset <= value[12:0]" in text and "dir <= value[0]" in text
       and (R.REGISTERS[18].mask, R.REGISTERS[19].mask, R.REGISTERS[20].mask) == (0x3F, 0x1FFF, 1), "the bits a write keeps: 6 of pole pairs, 13 of the offset, 1 of the direction")
core = (ROOT / "fpga/dual/rtl/channel_core.v").read_text()
report("assign status = {stop_fault, z_seen, fault_still || encoder_bad, fault_brake, fault_drv, !mul_ok, awake, adc_ready, tripped, fault_sense, nf2, fault_link, fault_over, run, state};" in core,
       "channel_core.v's status line is still the one the library decodes")
report("parameter TIMEOUT = 200" in core and "parameter WAKE = 24" in core and R.HEARTBEAT_PERIODS == 200, "heartbeat timeout 200 PWM periods (10 ms), gate driver wake 24 (1.2 ms)")
top = (ROOT / "fpga/dual/rtl/dual_top.v").read_text()
report("parameter [10:0] CAN_ID = 11'h100" in top and ".ID(CAN_ID + 16 * n)" in top and (P.command_id(1), P.command_id(2), P.reply_id(2)) == (0x100, 0x110, 0x111),
       "dual_top.v: identifiers 0x100 and 0x100 + 16; replies one above")

report.finish("anything on a wire (test_frames.py, test_verilog.py); whether the board ACTS on a register as its unit says "
              "(that is the lessons' subject: sim/14_closed_loop, 15_limits, 16_identify); a real board.")
