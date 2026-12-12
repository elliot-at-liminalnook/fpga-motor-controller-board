#!/usr/bin/env python3
"""End to end against the REAL Verilog: fpga/dual/rtl/can_regs2.v with fpga/can/can_fd.v inside it.

Verilator turns the two files into a program (in a temporary folder, or the folder named by the environment
variable MOTORCTL_BUILD). The library's frames go in as levels on the module's can_rx pin, one clock at a time,
36 clocks to a bit; the module's can_tx pin is watched at every clock; its answers are read bit by bit and handed
back to the library (verilog_bus.py). Nothing of the library is bypassed: the same Channel object that would talk
to a CAN adapter talks to the Verilog here.

What is compared with what:
  * registers the module holds     its output pins (iq_cmd, kp, aux, ...) against hand-worked numbers, and against
                                   the library's own model of the registers (simboard.RegisterModel) for every
                                   address 0 to 63 and three bit patterns
  * values it reports              its input pins set to hand-worked numbers, read through the library's
                                   status(), measurements(), read_identify_result(): the physical figures by hand
  * the frames it sends            decoded by the library; and bit for bit against fpga/can/canfd_ref.py
  * that the comparison CAN fail   three copies of can_regs2.v with a fault planted in each (one of them the
                                   fault can_regs2.v's own header records: a five-bit address, so that register
                                   32 lands on register 0) must each be caught

usage: test_verilog.py          (about a minute: five Verilator builds)
"""
import os
import pathlib
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

from common import ROOT, Report
import verilog_bus as vb
sys.path.insert(0, str(ROOT / "fpga" / "can"))
import canfd_ref                                         # noqa: E402
from motorctl import canfd_bits as B                     # noqa: E402
from motorctl import protocol as P                       # noqa: E402
from motorctl import registers as R                      # noqa: E402
from motorctl.controller import Channel, MotorParameters, NoReply   # noqa: E402
from motorctl.simboard import RegisterModel              # noqa: E402
from motorctl.transport import TransportError            # noqa: E402

report = Report("motorctl: end to end against the real Verilog (can_regs2.v + can_fd.v, by Verilator)")
OUTPUT_OF = {"iq_cmd": 1, "id_cmd": 2, "kp": 3, "ki": 4, "aux": 6, "target": 7, "g1": 12, "g2": 13, "i_test": 17, "pairs": 18,
             "offset": 19, "dir": 20, "kff": 29, "batt_max": 30, "regen_max": 31, "i_max": 32, "speed_max": 38}      # output pin -> register
INPUT_OF = {"status": 8, "id": 9, "iq": 10, "angle": 11, "speed": 14, "position": 15, "ident_dv": 21, "ident_di": 22, "ident_tau": 23,
            "ident_moved": 24, "ident_dvq": 25, "ident_ds": 26, "ident_flags": 27, "vbus": 28, "proof_word": 33, "temp_board": 34, "temp_motor": 35, "budget": 36, "effective_limit": 37, "speed_guard_word": 39, "pack_word":40, "draw_limit":41, "measured_bus":42, "return_limit":43}        # input pin -> register
PATTERNS = (0x5AA5, 0xA55A, 0xFFFF)


def outputs(bus):
    """The module's output pins, 16-bit ones as unsigned."""
    return {k: v & 0xFFFF for k, v in bus.outputs().items()}


def compare(bus, channel, inputs=()):
    """Every address 0 to 63, three patterns: write, read back, through the Verilog and through the library's
    model of it. Returns the list of differences (empty = they agree)."""
    model, diffs = RegisterModel(), []
    bus.reset()
    for name, value in inputs:
        bus.set(name, value)
        model.inputs[INPUT_OF[name]] = value & 0xFFFF
    for address in range(64):
        for pattern in PATTERNS:
            write, ask = P.write_frame(channel, address, pattern), P.read_frame(channel, address)
            try:
                bus.send(write)
                bus.send(ask)
            except TransportError as e:
                diffs.append(f"register {address}: {e}")
                return diffs
            got = bus.recv(0)
            model.frame(channel, write)
            want = model.frame(channel, ask)[0]
            if got != want:
                diffs.append(f"register {address}, wrote {pattern:#06x}: the Verilog answers {got}, the model {want}")
            if bus.recv(0) is not None:
                diffs.append(f"register {address}: a second answer")
        pins = outputs(bus)
        for name, reg in OUTPUT_OF.items():
            if pins[name] != model.reg[reg]:
                diffs.append(f"after the writes to {address}: pin {name} is {pins[name]:#06x}, the model's register {reg} {model.reg[reg]:#06x}")
        if pins["run_req"] != model.run_req:
            diffs.append(f"after the writes to {address}: run_req {pins['run_req']}, the model {model.run_req}")
        for pulse in ("clear_fault", "heartbeat", "ident_start"):
            if pins[pulse] != model.pulses.count(pulse):
                diffs.append(f"after the writes to {address}: {pulse} was high for {pins[pulse]} clocks, the model expects {model.pulses.count(pulse)}")
        model.pulses.clear()
    return diffs


# ---------------------------------------------------------------------------------------------------------------
print("1. Build: the Verilog as it is (for channel 1 and for channel 2), and three copies with a fault planted")
if vb.verilator() is None:
    report(False, "Verilator is not installed: this test cannot run (sudo pacman -S verilator)")
    report.finish()
where = pathlib.Path(os.environ.get("MOTORCTL_BUILD") or tempfile.mkdtemp(prefix="motorctl-verilog-"))
where.mkdir(parents=True, exist_ok=True)
source = vb.RTL[0].read_text()
PLANTS = [
    ("five address bits, as before 2026-12-10 (register 32 lands on register 0)", "addr[5:0]", "addr[4:0]", 3),
    ("the reply's two value bytes the wrong way round", "tx_wdata <= held[15:8]; step <= 4'd8; end\n            4'd8: begin tx_we <= 1'b1; tx_waddr <= 6'd2; tx_wdata <= held[7:0];",
     "tx_wdata <= held[7:0]; step <= 4'd8; end\n            4'd8: begin tx_we <= 1'b1; tx_waddr <= 6'd2; tx_wdata <= held[15:8];", 1),
    ("the sensor offset keeps 12 bits, not 13", "offset <= value[12:0];", "offset <= {1'b0, value[11:0]};", 1),
]
jobs = [("regs", vb.RTL, None), ("regs_110", vb.RTL, 0x110)]
planted_ok = True
for k, (what, old, new, times) in enumerate(PLANTS):
    planted_ok &= source.count(old) == times
    copy = where / f"src_plant{k}" / "can_regs2.v"
    copy.parent.mkdir(exist_ok=True)
    copy.write_text(source.replace(old, new))
    jobs.append((f"plant{k}", [copy, vb.RTL[1]], None))
report(planted_ok, "the three lines to be spoiled are found in can_regs2.v")
with ThreadPoolExecutor(3) as pool:
    exes = list(pool.map(lambda j: vb.build(where, rtl=j[1], can_id=j[2], name=j[0]), jobs))
report(all(e.exists() for e in exes), f"five programs built in {where}")
bus = vb.VerilogBus(exes[0])
ch = Channel(bus, 1)

# ---------------------------------------------------------------------------------------------------------------
print("2. After reset")
pins = outputs(bus)
report(all(pins[name] == R.RESET[reg] for name, reg in OUTPUT_OF.items()) and pins["run_req"] == 0,
       f"the output pins: everything 0 except pole pairs {pins['pairs']} and the winding limit {pins['i_max']} (60 A)")
got = {a: ch.read(a) for a in range(44)}
report(all(got[a] == R.RESET.get(a, 0) for a in range(44)), f"read through the library, registers 0 to 43: the same ({bus.replies} answers decoded, {bus.acked} frames acknowledged by the module)")
report(abs(R.q15_to_amps(got[32]) - 60.0) < 0.003, f"register 32 as amperes: {R.q15_to_amps(got[32]):.3f} A")

# ---------------------------------------------------------------------------------------------------------------
print("3. Every address, written and read back: the Verilog against the library's model of it")
# inputs set to something other than 0, so that a read-only register that is NOT overwritten is told from one that reads 0
SEEN = [("status", 0x0325), ("id", -993), ("iq", 1986), ("angle", 0x4000), ("speed", -410), ("position", 0x3000), ("ident_dv", 119), ("ident_di", 496),
        ("ident_tau", 121), ("ident_moved", -7021), ("ident_dvq", 6554), ("ident_ds", -2378), ("ident_flags", 0x41), ("vbus", 2409), ("proof_word", 0x0B03), ("temp_board", 2019), ("temp_motor", 1842), ("budget", 0x1813), ("effective_limit", 11916), ("speed_guard_word", 0x1199), ("pack_word",0xb001), ("draw_limit",5957), ("measured_bus",-1986), ("return_limit",1000)]
before = bus.acked, bus.replies
diffs = compare(bus, 1, SEEN)
report(not diffs, f"64 addresses x 3 patterns: {bus.acked - before[0]} frames acknowledged, {bus.replies - before[1]} answers, every answer and every output pin as the model says"
       + "".join("\n        " + d for d in diffs[:6]))
print("   (what that showed, in words: 19 registers keep what is written, 3 of them only 6, 13 and 1 bits; the 17 read-only ones are not\n"
      "    changed by a write; 0, 5, 16 and 40 to 63 read as 0; a write to 0 with bit 1, to 5, and to 16 with bit 0 each give ONE one-clock pulse)")

# ---------------------------------------------------------------------------------------------------------------
print("4. What the board reports, in physical units, through the library (input pins set to the hand-worked numbers of test_registers.py)")
bus.reset()
for name, value in SEEN:
    bus.set(name, value)
s = ch.status()
report(s.raw == 0x0325 and s.state_name == "RUN" and s.awake and s.adc_ready and s.driver_ok and not s.faults, "status pins 0x0325: RUN, awake, converters ready, no fault")
m = ch.measurements()
report(abs(m["id_a"] + 5.0) < 0.003 and abs(m["iq_a"] - 10.0) < 0.003 and abs(m["speed_rpm"] + 3002.93) < 0.01 and m["position_turns_mod_8"] == 1.5
       and m["electrical_angle_deg"] == 90.0 and abs(m["bus_volts"] - 50.403) < 0.001,
       f"id {m['id_a']:.3f} A (-5), iq {m['iq_a']:.3f} A (10), speed {m['speed_rpm']:.2f} rpm (-3002.93), position {m['position_turns_mod_8']} turns (1.5), "
       f"angle {m['electrical_angle_deg']} deg (90), bus {m['bus_volts']:.3f} V (50.403)")
res = ch.read_identify_result()
report(res.ok and res.loop_slower == 2 and res.moved_low16 == -7021 and abs(res.resistance_ohm / 0.0423134 - 1) < 1e-3 and abs(res.inductance_h / 15.9998e-6 - 1) < 1e-3
       and abs(res.flux_vs / 0.00291765 - 1) < 1e-3 and res.pole_pairs == 7,
       f"the identification registers: {res.resistance_ohm * 1e3:.4f} mohm, {res.inductance_h * 1e6:.4f} uH, {res.flux_vs * 1e3:.5f} mV s, {res.pole_pairs} pole pairs "
       f"(test_identify.py's hand calculation: 42.3134, 15.9998, 2.91765; within 0.1 %)")
bus.set("ident_moved", 0x12348000)
report(ch.read(24) == 0x8000, "register 24 is the LOW 16 bits of the 32-bit count: 0x12348000 reads 0x8000")
bus.set("vbus", 0xFFF); bus.set("ident_flags", 0x1FF)
report(ch.read(28) == 0x0FFF and ch.read(27) == 0x01FF, "the 12-bit bus voltage and the 9-bit flags fill the low bits only")

# ---------------------------------------------------------------------------------------------------------------
print("5. The library's commands, seen on the module's output pins")
bus.reset()
bus.set("status", 0x0120)                                   # OFF, ready
ch.set_speed_ceiling(19040,7,.0031,500)
report(ch.read(38)==1943, "ceiling stored in OFF")
bus.set("status", 0x0325)
ch.write(38, 2300)
report(ch.read(38)==1943, "write ignored while running")
ch.write(0,1)
bus.set("status", 0x0336)
ch.write(7, 9000)
ch.write(1, 800)
ch.write(6, 16)
report(ch.read(7)==ch.read(1)==ch.read(6)==0, "autonomous control rejects stale target, torque and settings")
ch.stop()
report(outputs(bus)["run_req"]==0, "STOP remains effective")
bus.set("status", 0x0120)
ch.set_battery_limits(draw_amps=30, charge_amps=10)
ch.set_winding_limit(60)
ch.set_field_weakening(20)
ch.set_speed(3000, 20, g1=300, g2=-2)
pins = outputs(bus)
want = dict(batt_max=5958, regen_max=1986, i_max=11916, aux=0x1404, target=410, iq_cmd=3972, g1=300, g2=0xFFFE)
report(all(pins[k] == v for k, v in want.items()), "30 A draw, 10 A charge, 60 A winding, 20 A field weakening, 3000 rpm at no more than 20 A, gains 300 and -2: "
       + ", ".join(f"{k} {pins[k]}" for k in want) + " (by hand: 5958, 1986, 11916, 0x1404 = 5124, 410, 3972, 300, 65534)")
ch.set_position(-1.5, 10)
pins = outputs(bus)
report((pins["target"], pins["aux"], pins["iq_cmd"]) == (0xD000, 0x1408, 1986), f"-1.5 turns at no more than 10 A: target {pins['target']:#06x}, settings {pins['aux']:#06x}, limit {pins['iq_cmd']}")
ch.set_torque(-5)
ch.set_field_current(-5)
pins = outputs(bus)
report((pins["aux"], pins["iq_cmd"], pins["id_cmd"]) == (0x1400, 0xFC1F, 0xFC1F), f"-5 A of torque, -5 A along the magnets: settings {pins['aux']:#06x}, iq {pins['iq_cmd']:#06x}, id {pins['id_cmd']:#06x}")
p = MotorParameters(pole_pairs=21, sensor_offset=4321, sensor_reversed=True, kp=2334, ki=-2463, kff=1612)
ch.apply_motor_parameters(p)
pins = outputs(bus)
report((pins["pairs"], pins["offset"], pins["dir"], pins["kp"], pins["ki"], pins["kff"]) == (21, 4321, 1, 2334, (-2463) & 0xFFFF, 1612) and ch.motor_parameters() == p,
       "a motor's figures written (21 pole pairs, offset 4321, backwards, gains 2334, -2463, 1612): on the pins, and read back equal")
ch.heartbeat(); ch.heartbeat(); ch.heartbeat()
pins = outputs(bus)
report(pins["heartbeat"] == 3 and pins["clear_fault"] == 0 and pins["run_req"] == 0, "three heartbeats: the heartbeat pin was high for three clocks in all, nothing else moved")
bus.set("proof_word", 0x0B03)
s = ch.clear_faults()
pins = outputs(bus)
report(pins["clear_fault"] == 1 and pins["run_req"] == 0, "clear_faults() (status pins say OFF): one clear pulse, run request 0")
bus.set("status", 0x0325)                                   # as if the channel came up
ch.heartbeats_sent = 0
got = ch.enable()
pins = outputs(bus)
report(pins["run_req"] == 1 and pins["heartbeat"] == 1 and got.state == 1, "enable(): one heartbeat first, then the run request is 1")
ch.stop()
report(outputs(bus)["run_req"] == 0, "stop(): the run request is 0")
bus.set("status", 0x0120)
try:
    ch.enable(wait=0.02)
    report(False, "a board that stays OFF: enable() did NOT raise")
except TransportError:
    report(outputs(bus)["run_req"] == 0, "a board that stays OFF: enable() gives up and takes the run request away")
ch.write(17, R.amps_to_q15(10)); ch.write(16, 1)
pins = outputs(bus)
report(pins["i_test"] == 1986 and pins["ident_start"] == 1, "test current 10 A, then 'find out the motor': i_test 1986, one start pulse")
for name, value in (("ident_kp", 111), ("ident_ki", -222), ("ident_kff", 333), ("ident_pairs", 15), ("ident_offset", 8191), ("ident_dir", 0)):
    bus.set(name, value)
bus.pulse("ident_load"); bus.pulse("ident_load_m"); bus.pulse("ident_load_f")
q = ch.motor_parameters()
report((q.kp, q.ki, q.kff, q.pole_pairs, q.sensor_offset, q.sensor_reversed) == (111, -222, 333, 15, 8191, False),
       f"what identification loads into the registers (the three load pulses) is read back by the library: kp {q.kp}, ki {q.ki}, feed-forward {q.kff}, {q.pole_pairs} pairs, offset {q.sensor_offset}")

# ---------------------------------------------------------------------------------------------------------------
print("6. The frames the module sends, bit for bit against the reference encoder")
bus.reset()
bad = n = 0
for name, value in SEEN:
    bus.set(name, value)
    address = INPUT_OF[name]
    v = ch.read(address)
    ref, count, crc = canfd_ref.frame_bits(0x101, 3, [address, v >> 8, v & 0xFF], brs=0, esi=0, ack=0)
    n += 1
    bad += bus.reply_bits != [b for b, speed in ref] or v != value & 0xFFFF
report(bad == 0, f"{n} answers (one for each read-only register): identifier 0x101, three bytes, no rate switch, and every bit as fpga/can/canfd_ref.py makes it "
       f"(the last was {len(bus.reply_bits)} bits)")

# ---------------------------------------------------------------------------------------------------------------
print("7. Frames the registers must ignore, and a damaged frame")
bus.reset()
ch.write(7, 0x1234)
before = bus.replies, bus.acked
ignored = [P.Frame(0x110, bytes([0x87, 0x55, 0x55])), P.Frame(0x101, bytes([0x87, 0x55, 0x55])), P.Frame(0x0FF, bytes([0x87, 0x55, 0x55])),
           P.Frame(0x100, bytes([0x87, 0x55])), P.Frame(0x100, bytes([0x87, 0x55, 0x55, 0x55])), P.Frame(0x100, b""), P.Frame(0x100, bytes([0x87] + [0x55] * 7)),
           P.Frame(0x110, bytes([7, 0, 0])), P.Frame(0x100, bytes([7, 0])), P.Frame(0x100, bytes(12))]
for f in ignored:
    bus.send(f)
report(bus.acked - before[1] == len(ignored) and bus.replies == before[0] and outputs(bus)["target"] == 0x1234,
       f"{len(ignored)} frames with another identifier (0x110, 0x101, 0x0FF) or another length (0, 2, 4, 8, 12 bytes): each acknowledged by the CAN controller, "
       "none changed a register, none was answered")
bus.send(P.Frame(0x100, bytes([0x07, 0xAB, 0xCD])))
got = bus.recv(0)
report(got == P.Frame(0x101, bytes([0x07, 0x12, 0x34])), f"a read whose value bytes are not 0 is still a read: {got}")
bus.send(P.Frame(0x100, bytes([0x47, 0, 0])))
got = bus.recv(0)
report(got == P.Frame(0x101, bytes([0x47, 0x12, 0x34])) and P.parse_reply(got) == (1, 7, 0x1234),
       f"a first byte with bit 6 set (the library never sends one): answered with the byte as sent, {got}; the library reads it as register 7")
good, ack_at = B.encode(P.write_frame(1, 7, 0x7777))
# Every bit of a write in turn, from the first identifier bit to the last checksum bit, turned over. A CAN node that
# finds a frame wrong does not acknowledge it and sends an "error flag" (six dominant bits) so the sender knows.
# The module is reset before each one, so that its error counter starts from zero every time.
# Three outcomes are accepted, and counted:
#   flag     six bit times of dominant, beginning after the damaged bit
#   silence  only for a damaged bit in the first 18 (identifier and format bits): the damage can make the frame look
#            like a kind can_fd.v says it does not read (classic CAN, 29-bit identifier), and it then waits for a
#            quiet bus without a flag ("LEFT OUT" in its header). The sender sees no acknowledgement and repeats.
#   bit 18   the rate-switch bit, turned to 1: the module reads the rest at the fast rate and finds an error there.
#            A flag must follow. Its LENGTH is not judged here: see case_can_fd_error_flag.py, which is about that.
BRS_AT = 18
wrong, flags, silent, brs_flag = [], 0, [], None
for k in range(1, ack_at - 1):
    bus.reset()
    spoiled = list(good)
    spoiled[k] ^= 1
    tx = bus.play(B.levels(spoiled)) + bus.play("1" * (30 * B.NBT))
    first, total, target = tx.find("0") / B.NBT, tx.count("0") / B.NBT, outputs(bus)["target"]
    if target != 0:
        wrong.append(f"bit {k}: ACTED ON, target {target:#06x}")
    elif total == 0 and k < BRS_AT:
        silent.append(k)
    elif k == BRS_AT and total > 0 and first > k:
        brs_flag = total
    elif total == 6 and first > k:
        flags += 1
    else:
        wrong.append(f"bit {k}: bus driven from bit {first:.2f} for {total:.2f} bit times")
report(not wrong and brs_flag is not None, f"a write of 0x7777 with each of its {ack_at - 2} bits turned over in turn: never acted on (the register stays 0) and never acknowledged; "
       f"{flags} times an error flag of six bits after the damaged bit, {len(silent)} times silence (bits {silent}: all in the identifier and format bits)"
       + "".join("\n        " + w for w in wrong[:5]))
print(f"        information: with the rate-switch bit turned to 1 the error flag lasted {brs_flag} bit times" + ("" if brs_flag == 6 else " (not 6: see case_can_fd_error_flag.py)"))
bus.reset()
spoiled = list(good)
spoiled[silent[0] if silent else 4] ^= 1
bus.play(B.levels(spoiled)); bus.play("1" * (12 * B.NBT))    # a frame it stays silent on, then 12 quiet bit times, NO reset
try:
    bus.send(P.write_frame(1, 7, 0x4444))
    report(outputs(bus)["target"] == 0x4444, "after a frame it stayed silent on and 12 quiet bit times, the next good frame is acknowledged and acted on")
except TransportError as e:
    report(False, f"after a frame it stayed silent on: {e}")
bus.reset()
ch.write(7, 0x1234)
spoiled = list(good)
spoiled[ack_at - 5] ^= 1                                     # one bit of the checksum itself
tx = bus.play(B.levels(spoiled)) + bus.play("1" * (30 * B.NBT))
report(tx.find("0") == (ack_at + 2) * B.NBT and outputs(bus)["target"] == 0x1234,
       "a wrong checksum bit: no acknowledgement, the error flag starts after the ACK delimiter, the register keeps 0x1234")
try:
    bus.send(P.Frame(0x100, bytes([0x87, 0x22, 0x22])))
    report(outputs(bus)["target"] == 0x2222, "and the next good frame is acknowledged and acted on")
except TransportError as e:
    report(False, f"the next good frame after the damaged one: {e}")


class Unheard(vb.VerilogBus):
    """The same bus with the module's reset held: it cannot acknowledge. The bus class must notice."""
    def reset(self):
        self._cmd("s 1 8")
        self._queue.clear()


deaf = Unheard(exes[0])
report.raises(TransportError, lambda: deaf.send(P.write_frame(1, 7, 1)), "the test's own bus notices a module that does not acknowledge (held in reset)")
deaf.close()

# ---------------------------------------------------------------------------------------------------------------
print("8. Channel 2: the same Verilog built with identifier 0x110, as dual_top.v builds it")
bus2 = vb.VerilogBus(exes[1])
ch2 = Channel(bus2, 2)
diffs = compare(bus2, 2, SEEN)
report(not diffs, "64 addresses x 3 patterns through Channel 2's frames (0x110, answers 0x111): as the model" + "".join("\n        " + d for d in diffs[:6]))
bus2.reset()
ch2.set_winding_limit(60)
before = bus2.replies
bus2.send(P.write_frame(1, 32, 0x1111)); bus2.send(P.read_frame(1, 32))
report(bus2.replies == before and ch2.read(32) == 11916, "it ignores channel 1's frames (0x100): its winding limit stays 11916 and it does not answer them")
report.raises(NoReply, lambda: Channel(bus2, 1, timeout=0.001).read(8), "the library, asking channel 1 on a bus with only channel 2, reports no answer")
bus2.close()

# ---------------------------------------------------------------------------------------------------------------
print("9. Can the comparison of section 3 fail? Three planted faults")
for (what, old, new, times), exe in zip(PLANTS, exes[2:]):
    planted = vb.VerilogBus(exe)
    diffs = compare(planted, 1, SEEN)
    planted.close()
    report(bool(diffs), f"planted: {what}: {'caught, ' + str(len(diffs)) + ' differences; the first: ' + diffs[0][:150] if diffs else 'NOT CAUGHT'}")
bus.close()

report.finish("everything that needs a second clock or a real wire: a host adapter whose clock is a little fast or slow, edges that are not square, "
              "cable delay, noise, two nodes starting at once (fpga/can/check.py and fpga/dual/tests/test_can_fd.py look at some of those for can_fd.v; "
              "nothing looks at a real adapter). Both channels on ONE bus at the same time (dual_top.v joins their two can_tx; here each is alone). "
              "What channel_core.v DOES with a register: that is lessons 14 to 16. And a real board.")
