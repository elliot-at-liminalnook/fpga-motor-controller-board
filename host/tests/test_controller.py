#!/usr/bin/env python3
"""The library's sequences, on the loop-back transport and the board simulated in Python (motorctl/simboard.py).

What this can show: that the library sends the right things in the right order, waits for the right answers, and
refuses what it should. What it cannot: that the real board behaves as simboard.py's SimChannel does. That
stand-in is crude and is NOT checked against the Verilog (only its register layer is, in test_verilog.py).

Time. Sections 2 to 7 run on a clock moved by hand, so they give the same answer on a busy machine: a "sleep" of
the library moves the clock a millisecond at a time and sends the heartbeat the thread would have sent.
Section 1 runs the real heartbeat thread in real time, against a simulated board whose heartbeat timeout is set
to 250 ms instead of the board's 10 ms, so that a busy test machine does not fail it. How often a heartbeat is
more than 10 ms late on THIS machine is printed, as information: it is not a check, and it says nothing about
a real CAN adapter.

usage: test_controller.py
"""
import io
import json
import os
import tempfile
import time

from common import Report
from motorctl import registers as R
from motorctl.cli import main
from motorctl.controller import Channel, MotorParameters, NoReply, IdentifyNotOff
from motorctl.identify import IdentifyError
from motorctl.protocol import Frame
from motorctl.simboard import SimBoard, PretendMotor
from motorctl.transport import LoopbackTransport, TransportError

report = Report("motorctl: the library's sequences against the simulated board")


class Hand:
    """A clock moved by hand. sleep() moves it 1 ms at a time and, if the channel's heartbeat is running, sends
    one heartbeat each millisecond (what the thread would do, made exact)."""

    def __init__(self):
        self.t, self.ch, self.beat = 0.0, None, True

    def now(self):
        return self.t

    def sleep(self, seconds):
        end = self.t + seconds
        while self.t < end - 1e-12:
            self.t = min(end, self.t + 0.001)
            if self.beat and self.ch is not None and self.ch._beat is not None:
                self.ch.heartbeat()


def rig(channel=1, **settings):
    hand = Hand()
    board = SimBoard(clock=hand.now, **settings)
    t = LoopbackTransport(board)
    real_recv = t.recv

    def recv(timeout=0.0):                                   # waiting for an answer that does not come moves the clock
        frame = real_recv(0)
        if frame is None and timeout:
            hand.t += timeout
        return frame

    t.recv = recv
    ch = Channel(t, channel, sleep=hand.sleep, clock=hand.now)
    hand.ch = ch
    return hand, board, t, ch, board.channels[channel]


# ---------------------------------------------------------------------------------------------------------------
print("1. The heartbeat thread, in real time (simulated board's timeout 250 ms: see the text above)")
board = SimBoard(heartbeat_timeout=0.25)
t = LoopbackTransport(board)
ch, sim = Channel(t, 1), board.channels[1]
report.raises(ValueError, lambda: ch.start_heartbeat(0.010), "a heartbeat every 10 ms is refused: that is the board's own limit")
stamps = []
real_send = t.send
t.send = lambda f: (stamps.append(time.monotonic()) if f.data[0] == 0x85 else None, real_send(f))[1]
ch.start_heartbeat()
ch.start_heartbeat()                                        # a second start must not start a second thread
s = ch.enable()
report(s.state_name == "RUN" and s.awake, f"heartbeat started, enable(): {s.state_name}, gate driver awake")
time.sleep(0.5)
n = len(stamps)
gaps = [b - a for a, b in zip(stamps, stamps[1:])]
report(100 <= n <= 300 and ch.status().state == 1, f"half a second later: still RUN; {n} heartbeats sent (250 at one every 2 ms; 100 to 300 accepted: one thread, not two, and not stalled)")
print(f"        information, not a check: the longest gap between two heartbeats on this machine was {max(gaps) * 1e3:.1f} ms; "
      f"{sum(g > 0.010 for g in gaps)} of {len(gaps)} were over the board's 10 ms")
ch.set_torque(10)
report(abs(ch.measurements()["iq_a"] - 10) < 0.01, f"set_torque(10): the simulated board reads {ch.measurements()['iq_a']:.2f} A back")
ch.stop_heartbeat(stop_motor=False)
time.sleep(0.4)
s = ch.status()
report(s.state == 0 and s.fault_link and s.faults == ["fault_link"], f"heartbeat thread stopped WITHOUT a stop command: 0.4 s later the board is {s.state_name} with {s.faults}")
report.raises(TransportError, ch.enable, "enable() with the link-lost fault standing")
ch.start_heartbeat()
s = ch.clear_faults()
report(not s.faults, "clear_faults(): the fault has gone")
with ch.heartbeat_running():
    ch.enable()
    ch.set_torque(5)
s = ch.status()
report(s.state == 0 and not s.faults and sim.regs.run_req == 0 and ch._beat is None,
       f"leaving 'with heartbeat_running()': the run request was written away first, so the board is {s.state_name} with no fault, and no request is left behind")
ch.start_heartbeat()
t.close()
time.sleep(0.05)
report(isinstance(ch.heartbeat_error, TransportError), f"the adapter going away under the thread is kept: {ch.heartbeat_error}")
report.raises(TransportError, ch.enable, "and the next enable() says so")
ch.stop_heartbeat(stop_motor=False)

# ---------------------------------------------------------------------------------------------------------------
print("2. Enable, stop, clear faults (clock moved by hand from here on)")
hand, board, t, ch, sim = rig()


def enable_without_heartbeat():
    ch.heartbeat_sent_before = ch.heartbeats_sent
    real = ch.heartbeat
    ch.heartbeat = lambda: None                              # the host "forgets" the heartbeat altogether
    try:
        ch.enable()
    finally:
        ch.heartbeat = real


report.raises(TransportError, enable_without_heartbeat, "enable() with no heartbeat ever sent: the board does not start")
report(sim.regs.run_req == 0, "and the run request is taken away again (left behind, it would start the bridge at the first heartbeat)")
ch.start_heartbeat()
for raw,why in ((0,"no test"),(0x3C00,"trip did not set"),(0x0B01,"waiting for manual clear"),
                (0x0A03,"no fresh stationary check"),(0x0B0B,"latch set")):
    sim.regs.inputs[33]=raw
    report.raises(TransportError,ch.enable,f"refuse {why}")
    report(sim.regs.run_req==0,f"no run request after {why}")
sim.regs.inputs[33]=0x0B03
began = hand.t
s = ch.enable()
report(s.state == 1 and s.awake and 1.2e-3 <= hand.t - began <= 3e-3, f"enable(): RUN and awake after {(hand.t - began) * 1e3:.0f} ms of the board's time (the gate driver's wake-up is 1.2 ms)")
ch.stop()
report(ch.wait_off().state == 0, "stop(), wait_off(): OFF")
for name, text in (("fault_over", "over-current"), ("fault_sense", "sensor-sum"), ("tripped", "hardware trip")):
    ch.enable()
    setattr(sim, name, True)                                 # the fault happens
    s = ch.status()
    good = s.state == 0 and name in s.faults
    try:
        ch.enable()
        good = False
    except TransportError:
        pass
    s = ch.clear_faults()
    report(good and not s.faults, f"{text} fault while running: OFF, enable() refused, clear_faults() clears it")
sim.driver_ok = False
report.raises(TransportError, ch.clear_faults, "the gate driver's fault line low: clear_faults() says the fault is still there")
sim.driver_ok = True
sim.multiplier_bad = True
report.raises(TransportError, ch.enable, "a multiplier block failed its self-check: enable() refused")
sim.multiplier_bad = False
sim.adc_ready = False
report.raises(TransportError, ch.enable, "current converters not ready: enable() refused")
sim.adc_ready = True
ch.stop_heartbeat()

# ---------------------------------------------------------------------------------------------------------------
print("3. Reading: lost frames, stale frames, the other channel")
hand, board, t, ch, sim = rig()
t.drop_next(1)
report.raises(NoReply, lambda: ch.read(8), "the question is lost on the way: NoReply after the timeout")
report(abs(hand.t - 0.05) < 1e-9, f"after {hand.t * 1e3:.0f} ms (the library's default wait for an answer)")
t._queue.append(Frame(0x101, bytes([9, 0x12, 0x34])))        # an answer to an earlier question, never collected
t._queue.append(Frame(0x7FF, bytes(8)))                      # someone else's frame
sim.regs.inputs[9] = 0
report(ch.read(10) == 0 and ch.read(9) == 0, "a stale answer and a stranger's frame waiting in the adapter are not taken for the answer")
ch2 = Channel(t, 2)
ch.write(7, 1111); ch2.write(7, 2222)
report((ch.read(7), ch2.read(7)) == (1111, 2222) and board.channels[2].regs.reg[7] == 2222, "channels 1 and 2 keep their own registers")
report.raises(TransportError, lambda: ch.write_checked(18, 100) or ch.write_checked(0, 1), "write_checked() notices a register that does not read back what was written (register 0 reads as 0)")
report.raises(ValueError, lambda: Channel(t, 3), "channel 3 refused")

# ---------------------------------------------------------------------------------------------------------------
print("4. Limits")
hand, board, t, ch, sim = rig()
reg = sim.regs.reg
sim.regs.inputs.update({40:0xb001,41:5957,42:0xf83e,43:0})
pack=ch.pack_budget()
report(pack["mode"]=="boost" and pack["active"]==3 and pack["remaining_s"]==.0256 and
       29.99<pack["draw_a"]<30.01 and -10.01<pack["estimated_a"]<-9.99 and not pack["charge_a"],
       "shared battery budget, negative estimate, blocked charging and lower bound on remaining time")
rpm = ch.set_speed_ceiling(19040, 7, .0031, 500)
report(14225 < rpm < 14240 and reg[38] == 1943, f"58 V against 3.1 mWb and 7 pairs, 500 rpm reserve: {rpm:.1f}")
report(ch.speed_guard()["uncalibrated"] and ch.speed_guard()["ceiling_rpm"] < 3000, "effective commissioning speed while uncalibrated")
for values in [(200,7,.003,500),(19040,6,.003,100),(19040,7,0,200),(19040,7,.003,0)]:
    report.raises(ValueError, lambda: ch.set_speed_ceiling(*values), f"refused unsafe ceiling inputs {values}")
for action, code in [("hold", 32), ("brake", 16), ("ramp", 0)]:
    ch.set_link_action(action)
    ch.set_filters(current_filter_slow=True)
    report(reg[6] == code+1 and ch.settings()["link_action"] == action, f"preserved {action} while changing filter")
    ch.set_filters(current_filter_slow=False)
report.raises(ValueError, lambda: ch.set_link_action("restart"), "unknown link action refused")
ch.set_battery_limits(draw_amps=30, charge_amps=10)
ch.set_winding_limit(60)
ch.set_field_weakening(20)
report((reg[30], reg[31], reg[32], reg[6] >> 8) == (5958, 1986, 11916, 20), f"30 A draw, 10 A charge, 60 A winding, 20 A field weakening: registers {reg[30]}, {reg[31]}, {reg[32]}, high byte of 6 = {reg[6] >> 8} (60 / 165 x 32768 = 11915.6)")
report.raises(ValueError, lambda: ch.set_winding_limit(76), "a winding limit of 76 A is refused (above the board's own 60 A)")
report.raises(ValueError, lambda: ch.set_winding_limit(76, above_advised=True), "the old override cannot exceed the hardware ceiling")
report(reg[32] == 11916 and abs(ch.thermal()["applied_a"] - 30) < .01, "60 A requested, cooling cap 30 A")
sim.regs.inputs[36] = 0x1813
report(ch.thermal()["boost"] and ch.thermal()["mode"] == "spending" and abs(ch.thermal()["remaining_s"]-1.9456)<1e-5, "active burst with 19 remaining bins")
report.raises(ValueError, lambda: ch.set_winding_limit(0), "a winding limit of 0 is refused")
report.raises(ValueError, lambda: ch.set_battery_limits(draw_amps=0.002), "a battery limit of 2 mA is refused: it would round to 0, which selects the board allowance")
report.raises(ValueError, lambda: ch.set_battery_limits(charge_amps=-10), "a negative battery limit is refused")
report.raises(ValueError, lambda: ch.set_speed(1000, -5), "a negative current limit for speed mode is refused")
report(reg[30] == 5958 and reg[31] == 1986, "none of the refusals changed a register")
ch.set_speed(3000, 20)
ch.set_field_weakening(0)
report(reg[6] == 0x0004, "field weakening off again keeps the mode (speed): register 6 = 0x0004")

# ---------------------------------------------------------------------------------------------------------------
print("5. Identification: the simulated board 'measures' a pretend motor; the library turns the raw figures back")
# By hand, for the first motor (lesson 16's first: 39 mohm, 16 uH, 7 pole pairs, 270 rpm/V):
#   resistance seen = 39 + 3.2 (board) = 42.2 mohm;  flux = 8.27 / 270 / (1.5 x 7) = 2.9171 mV s
# The raw figures are whole numbers, so what comes back is not exact: the worst is L / R in sixteenths of a PWM
# period, 16e-6 / 0.0422 / 50e-6 x 16 = 121.3 -> 121, 0.3 % low. Tolerances: 1 % on R and flux, 2 % on L.
for label, motor, i_test in (("5065 outrunner", PretendMotor(), 10.0),
                             ("42-pole joint motor, sensor backwards", PretendMotor(resistance_ohm=0.10, inductance_h=60e-6, pole_pairs=21, flux_vs=8.27 / 100 / (1.5 * 21), sensor_offset=123, sensor_reversed=True), 8.0)):
    hand, board, t, ch, sim = rig(motor=motor)
    ch.start_heartbeat()
    res = ch.identify(i_test)
    r_hand, l_hand, f_hand = motor.resistance_ohm + 0.0032, motor.inductance_h, motor.flux_vs
    report(res.ok and abs(res.resistance_ohm / r_hand - 1) < 0.01 and abs(res.inductance_h / l_hand - 1) < 0.02 and abs(res.flux_vs / f_hand - 1) < 0.01,
           f"{label}: {res.resistance_ohm * 1e3:.2f} mohm ({r_hand * 1e3:.1f} by hand), {res.inductance_h * 1e6:.2f} uH ({l_hand * 1e6:.0f}), {res.flux_vs * 1e3:.4f} mV s ({f_hand * 1e3:.4f})")
    report((res.pole_pairs, res.sensor_offset, res.sensor_reversed) == (motor.pole_pairs, motor.sensor_offset, motor.sensor_reversed) and (res.ds < 0) == motor.sensor_reversed,
           f"    {res.pole_pairs} pole pairs, offset {res.sensor_offset}, sensor {'backwards' if res.sensor_reversed else 'forwards'}")
    s = ch.status()
    report(s.state == 0 and sim.regs.run_req == 0 and sim.regs.reg[17] == R.amps_to_q15(i_test) and 1.0 < hand.t < 1.3,
           f"    afterwards the channel is OFF, no run request left; test current register {sim.regs.reg[17]}; it took {hand.t:.2f} s of the board's time")
    ch.stop_heartbeat()
hand, board, t, ch, sim = rig()
ch.start_heartbeat()
report.raises(ValueError, lambda: ch.identify(0), "a test current of 0 is refused")
ch.enable()
report.raises(IdentifyNotOff, lambda: ch.identify(10), "identification from RUN is refused (it starts from OFF, with zero targets)")
ch.stop()
sim._finish_identify = lambda: sim.regs.inputs.__setitem__(27, 0b00101)          # the board says: done, did not turn
try:
    ch.identify(10)
    report(False, "the board reports 'did not turn': NOT raised")
except IdentifyError as e:
    report("did not turn" in str(e) and ch.status().state == 0 and sim.regs.run_req == 0, f"the board reports 'did not turn': raised ({e}), and the channel is stopped")
sim.identify_seconds = 100.0
try:
    ch.identify(10, timeout=2.0)
    report(False, "a board that never finishes: NOT raised")
except IdentifyError as e:
    report("did not finish" in str(e) and sim.regs.run_req == 0, f"a board that never finishes: given up after the timeout, channel stopped ({e})")
ch.stop_heartbeat()
hand, board, t, ch, sim = rig()
ch.start_heartbeat()
hand.beat = False                                            # the heartbeat stops arriving once the run has begun
try:
    ch.identify(10)
    report(False, "the link lost during the run: NOT raised")
except (IdentifyError, TransportError) as e:
    report(sim.regs.run_req == 0, f"the link lost during the run: raised ({str(e)[:60]}), no run request left")
hand.beat = True
ch.stop_heartbeat()

# ---------------------------------------------------------------------------------------------------------------
print("6. A motor's figures as JSON")
hand, board, t, ch, sim = rig(motor=PretendMotor(pole_pairs=21, sensor_offset=4321, sensor_reversed=True))
ch.start_heartbeat()
res = ch.identify(8)
ch.stop_heartbeat()
folder = tempfile.mkdtemp(prefix="motorctl-test-")
path = os.path.join(folder, "motor.json")
p = ch.motor_parameters(name="joint motor", measured=res.as_dict(), test_current_a=8)
p.save(path)
d = json.load(open(path))
report(d["format"] == "motorctl-motor-1" and (d["pole_pairs"], d["sensor_offset"], d["sensor_reversed"]) == (21, 4321, True)
       and d["kp"] == sim.regs.reg[3] and d["ki"] == sim.regs.reg[4] and d["kff"] == sim.regs.reg[29] and abs(d["measured"]["resistance_ohm"] - res.resistance_ohm) < 1e-15,
       f"saved: pole pairs {d['pole_pairs']}, offset {d['sensor_offset']}, backwards, kp {d['kp']}, ki {d['ki']}, feed-forward {d['kff']}, and what was measured")
q = MotorParameters.load(path)
report(q == p, "loaded again: the same figures")
ch2, sim2 = Channel(t, 2, sleep=hand.sleep, clock=hand.now), board.channels[2]
ch2.apply_motor_parameters(q)
report([sim2.regs.reg[a] for a in (18, 19, 20, 3, 4, 29)] == [sim.regs.reg[a] for a in (18, 19, 20, 3, 4, 29)], "written to channel 2: its six registers now equal channel 1's")
neg = MotorParameters(pole_pairs=4, sensor_offset=0, sensor_reversed=False, kp=-5, ki=7, kff=-9)
ch2.apply_motor_parameters(MotorParameters.from_json(neg.to_json()))
report(ch2.motor_parameters() == neg, "negative gains survive the round trip through JSON and the registers")
hand.ch = ch2
ch2.start_heartbeat(); ch2.enable()
report.raises(TransportError, lambda: ch2.apply_motor_parameters(q), "loading a motor's figures while the channel runs is refused")
ch2.stop_heartbeat()
report.raises(ValueError, lambda: MotorParameters.from_json('{"pole_pairs": 7}'), "a file without this program's format mark is refused")
report.raises(ValueError, lambda: MotorParameters.from_json(p.to_json().replace('"name"', '"nmae"')), "a file with an unknown entry is refused")
report.raises(ValueError, lambda: MotorParameters.from_json(p.to_json().replace('"pole_pairs": 21', '"pole_pairs": 64')), "64 pole pairs is refused (the register holds 6 bits)")
report.raises(ValueError, lambda: MotorParameters.from_json(p.to_json().replace('"sensor_offset": 4321', '"sensor_offset": 8192')), "a sensor offset of 8192 is refused (13 bits)")

# ---------------------------------------------------------------------------------------------------------------
print("7. The bring-up self-test")
hand, board, t, ch, sim = rig()
steps = ch.self_test()
report(len(steps) == 11 and all(ok for _, ok, _ in steps) and not any(f.data[0] in (0x80, 0x85) for f in t.sent),
       f"a good board, not powered: {len(steps)} steps pass, and neither the control register nor the heartbeat was written (the bridge cannot have run)")
report(sim.regs.reg[7] == 0 and sim.regs.reg[12] == 0 and sim.regs.reg[13] == 0, "registers 7, 12 and 13 are as they were")
steps = ch.self_test(powered=True)
names = [n for n, _, _ in steps]
report(len(steps) == 16 and all(ok for _, ok, _ in steps), f"a good board, powered: {len(steps)} steps pass, the last five being: " + "; ".join(n.split(":")[0][:38] for n in names[11:]))
s = ch.status()
report(s.state == 0 and not s.faults and sim.regs.run_req == 0 and ch._beat is None, "afterwards: OFF, no fault, no run request, heartbeat thread stopped")


def failing(change, powered=False):
    hand, board, t, ch, sim = rig()
    change(sim, t)
    steps = ch.self_test(powered=powered)
    return [n for n, ok, _ in steps if not ok], steps, sim, t


bad, steps, sim, t = failing(lambda sim, t: setattr(sim, "bus_volts", 20.0), powered=True)
report(len(bad) == 2 and "bus voltage" in bad[0] and "powered steps" in bad[1] and not any(f.data[0] == 0x80 and f.data[2] & 1 for f in t.sent),
       "a 20 V bus: that step fails, and the powered steps are not tried (no run request was ever sent)")
bad, *_ = failing(lambda sim, t: setattr(sim, "multiplier_bad", True))
report(len(bad) == 2 and "multiplier" in bad[0] and "no fault is standing" in bad[1], "a failed multiplier block: reported, and counted as a standing fault")
bad, *_ = failing(lambda sim, t: setattr(sim, "driver_ok", False))
report(any("gate driver" in b for b in bad), "the gate driver's fault line low: reported")
bad, *_ = failing(lambda sim, t: setattr(sim, "adc_ready", False))
report(any("converters" in b for b in bad), "converters not ready: reported")
bad, steps, *_ = failing(lambda sim, t: t.drop_next(1000))
report(len(steps) == 1 and bad == ["the board answers on CAN"], "no answer at all: one failed step, and it stops there")
bad, *_ = failing(lambda sim, t: sim.regs.reg.__setitem__(32, 16000))
report(any("winding current limit" in b for b in bad), "a winding limit left at 80.6 A: reported")


class Deaf(SimBoard):
    """A board whose heartbeat register does nothing: the bridge must not come up, and the test must say so."""
    def frame(self, frame):
        return [] if frame.data[:1] == b"\x85" else super().frame(frame)


hand, board, t, ch, sim = rig()
t.board = Deaf(clock=hand.now)
steps = ch.self_test(powered=True)
report([n for n, ok, _ in steps if not ok] == ["the bridge enables with a zero current target"] and ch._beat is None and t.board.channels[1].regs.run_req == 0,
       "a board that never sees the heartbeat: 'the bridge enables' fails, and the run request is taken away")

# ---------------------------------------------------------------------------------------------------------------
print("8. The command line (python3 -m motorctl ...), on a simulated board (real time; heartbeat timeout 250 ms, identification 50 ms)")
board = SimBoard(heartbeat_timeout=0.25, identify_seconds=0.05)


def cli(*words):
    out = io.StringIO()
    code = main(list(words), out=out, transport=LoopbackTransport(board))
    return code, out.getvalue()


code, text = cli("status")
report(code == 0 and "status 0x0120" in text and "state              OFF" in text and "bus 50.4 V" in text, "status: exit 0, the word, the state, the bus voltage")
inputs = board.channels[1].regs.inputs
for board_code, motor_code, board_label, motor_label in (
        (0, 4050, "shutdown range or shorted input", "invalid or open input"),
        (575, 576, "shutdown range or shorted input", "near shutdown"),
        (661, 662, "near shutdown", "warm"),
        (1279, 1280, "warm", "below warm threshold"),
        (4049, 65535, "below warm threshold", "invalid or open input")):
    inputs.update({34: board_code, 35: motor_code})
    code, text = cli("status")
    report(code == 0 and f"board thermistor  {board_code}  {board_label}" in text
           and f"motor thermistor  {motor_code}  {motor_label}" in text,
           f"distinct board and motor thermal bands at codes {board_code}, {motor_code}")
inputs.update({34: 2048, 35: 2048})
code, text = cli("registers")
report(code == 0 and len(text.splitlines()) == 44, "registers: 44 lines")
code, text = cli("selftest")
report(code == 0 and "11 of 11 steps passed" in text, "selftest: exit 0, 11 of 11 (the powered steps are section 7's: they need the board's true 10 ms timeout, which real time on a busy machine cannot promise)")
board.channels[1].bus_volts = 20.0
code, text = cli("selftest")
report(code == 1 and "FAIL  the bus voltage" in text and "10 of 11 steps passed" in text, "selftest with a 20 V bus: exit 1, the failing step named")
board.channels[1].bus_volts = 50.4
motor_file = os.path.join(folder, "cli.json")
for args in (("torque","1","--seconds","0.01"),("identify","--current","1")):
    model=board.channels[1]
    model.fault_link=True
    code,text=cli(*args)
    report(code==1 and model.fault_link and not model.regs.run_req,
           f"{args[0]} preserves a latched fault until a separate clear")
    code,text=cli("clear")
    report(code==0 and not model.fault_link and not model.regs.run_req, "explicit clear leaves the motor off")
code, text = cli("identify", "--current", "10", "--save", motor_file, "--name", "bench")
report(code == 0 and "42.3 mohm" in text and "pole pairs         7" in text and os.path.exists(motor_file), "identify --current 10 --save: exit 0, 42.3 mohm, 7 pole pairs, file written")
code, text = cli("--channel", "2", "load", motor_file)
report(code == 0 and board.channels[2].regs.reg[19] == 6583 and board.channels[2].regs.reg[3] == board.channels[1].regs.reg[3], "--channel 2 load: channel 2 now holds the offset and gains")
code, text = cli("limits", "--draw", "30", "--charge", "10", "--winding", "60", "--field-weakening", "20")
report(code == 0 and "drawing 30.0 A, charging 10.00 A, windings 60.0 A; field weakening 20.0 A" in text, "limits: set and read back")
code, text = cli("limits", "--winding", "80")
report(code == 1 and board.channels[1].regs.reg[32] == 11916, "limits --winding 80: exit 1, the register unchanged")
code, text = cli("write", "g1", "0x1234")
code2, text2 = cli("read", "12")
report(code == 0 and code2 == 0 and "0x1234" in text2, "write g1 0x1234 (by name), read 12 (by number): 0x1234")
code, text = cli("torque", "5", "--seconds", "0.3")
report(code == 0 and "iq   +5.00 A" in text and board.channels[1].state == 0 and board.channels[1].regs.run_req == 0, "torque 5 --seconds 0.3: exit 0, 5 A read back while running, OFF afterwards")
code, text = cli("speed", "3000", "--limit", "20", "--seconds", "0.3")
report(code == 0 and "+3003 rpm" in text and board.channels[1].state == 0, "speed 3000 --limit 20: the simulated board reports 3003 rpm (410 counts per ms), OFF afterwards")
board.channels[1].driver_ok = False
code, text = cli("torque", "5", "--seconds", "0.3")
report(code == 1 and board.channels[1].regs.run_req == 0, "torque with the gate driver's fault line low: exit 1, nothing left running")
board.channels[1].driver_ok = True
# ---------------------------------------------------------------------------------------------------------------
print("9. PythonCanTransport against a STAND-IN for python-can (written from memory of its interface: this shows the class runs, not that it fits the real package)")
import sys            # noqa: E402
import types          # noqa: E402
from motorctl.transport import PythonCanTransport          # noqa: E402

fake = types.ModuleType("can")


class _CanError(Exception):
    pass


class _Message:
    def __init__(self, arbitration_id=0, is_extended_id=True, is_fd=False, bitrate_switch=False, data=b"", is_error_frame=False, is_remote_frame=False):
        self.arbitration_id, self.is_extended_id, self.is_fd, self.bitrate_switch = arbitration_id, is_extended_id, is_fd, bitrate_switch
        self.data, self.is_error_frame, self.is_remote_frame = bytearray(data), is_error_frame, is_remote_frame


class _Bus:
    made = []

    def __init__(self, **settings):
        self.settings, self.board, self.queue, self.down, self.fail = settings, SimBoard(), [], False, False
        _Bus.made.append(self)

    def send(self, message, timeout=None):
        if self.fail:
            raise _CanError("transmit buffer full")
        for answer in self.board.frame(Frame(message.arbitration_id, bytes(message.data), fd=message.is_fd, brs=message.bitrate_switch)):
            self.queue.append(_Message(answer.can_id, False, True, False, answer.data))

    def recv(self, timeout=None):
        return self.queue.pop(0) if self.queue else None

    def shutdown(self):
        self.down = True


fake.Bus, fake.Message, fake.CanError = _Bus, _Message, _CanError
had = sys.modules.get("can")
sys.modules["can"] = fake
try:
    pt = PythonCanTransport(interface="socketcan", channel="can0")
    made = _Bus.made[-1]
    report(made.settings == dict(interface="socketcan", channel="can0", fd=True, bitrate=1_000_000, data_bitrate=2_000_000),
           f"the bus is opened as CAN FD at 1 Mbit/s (2 Mbit/s for a switched frame's data): {made.settings}")
    pc = Channel(pt, 1)
    pc.write(7, 0x1234)
    made.queue.insert(0, _Message(0x101, False, True, False, b"", is_error_frame=True))
    made.queue.insert(0, _Message(0x101, True, True, False, bytes([7, 9, 9])))        # a 29-bit identifier that happens to end the same
    report(pc.read(7) == 0x1234 and pc.status().raw == 0x0120, "a write and two reads go through; an error frame and a 29-bit frame waiting in the adapter are passed over")
    made.fail = True
    report.raises(TransportError, lambda: pc.write(7, 1), "the adapter refusing to send becomes a TransportError")
    pt.close()
    report(made.down, "close() shuts the bus down")
finally:
    if had is None:
        del sys.modules["can"]
    else:
        sys.modules["can"] = had

print("10. The command line: wrong usage, and no adapter")
code, text = cli("frobnicate")
report(code == 2, "an unknown command: exit 2")
code = main(["--interface", "socketcan", "status"], out=io.StringIO())
try:
    import can                                               # noqa: F401
    print("        python-can IS installed here: the 'not installed' message is not checked")
except ImportError:
    report(code == 1, "with no --sim and python-can not installed: exit 1 and a message, not a traceback")

report.finish("the real board's behaviour behind the registers (SimChannel is a stand-in: it has no RAMP state, no motor, and reaches a "
              "speed or position at once); the heartbeat's timing through a real adapter and operating system; PythonCanTransport "
              "against the real python-can package (not installed; section 9's stand-in was written from memory of its interface).")
