"""The runs of lesson 21: what is done to the rig in each, and when. run.py runs them and checks the results.

Every run uses lesson 14's simulation (../14_closed_loop): the FPGA's own Verilog, the two-channel board as drawn,
two motors (ODrive D5065 figures, as lesson 15) and a battery (50.4 V, 0.05 ohm with its lead).

TO GET TO TOP SPEED QUICKLY the rotor is given a tenth of its inertia until T_J, then its own back. With its own
inertia the same speed takes a quarter of a second (lesson 15), which is three minutes of computing for every run.
The speed and currents it has settled at by T_F, when the fault is made, do not depend on how it got there.
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "14_closed_loop"))
import rig  # noqa: E402
from rig import CLK, T_PWM, amps  # noqa: E402

# the motor (as lesson 15)
R_MOTOR, L_MOTOR, PAIRS, KT, J, B = 0.039, 16e-6, 7, 8.27 / 270, 1e-4, 1e-4
FLUX = KT / (1.5 * PAIRS)               # V s per electrical rad/s
KP, KI = 2335, 2277
KFF = round(FLUX * (2 * math.pi / 65536 / T_PWM) / (50.4 / math.sqrt(3)) * 32768 * 256)
BATTERY, SUPPLY_R = 50.4, 0.05
OPEN = 1e6                              # ohm: the battery lead open (a blown fuse, a pulled plug, a battery that has cut itself off)
# clamped where one winding (A) carries the whole current (lesson 15, part 2)
OFFSET = 8192 - 293
THETA = 293 * 2 * math.pi / 8192

T_GO, T_J, T_F = 20e-3, 50e-3, 60e-3    # s: current asked for; the rotor's own inertia back; the fault
FW = 30                                 # A: the most field weakening may spend (register 6, bits 15:8), as lesson 15
T_C = 35e-3                             # s: the fault, in the runs with the rotors clamped
I_LOW = 20.0                            # A: a current at which a blind winding cannot reach the board's trip
FW_DEEP = 60                            # A: field weakening as lesson 15's part 6 ran it on channel 1
# The bus surge diode as the EARLIEST one its datasheet row allows (Vishay SMBJ58A, doc. 88392 p2): it starts at 64.4 V,
# and the line is drawn to the same clamping point, 93.6 V at 6.4 A. (The rig's own is the latest: 71.2 V. netlist.py.)
TVS_EARLY = (64.4, (93.6 - 64.4) / 6.4)
C_PROPOSED = 10e-9                      # ADC-only sensitivity. The separate trip filter stays at 1 nF.
T_SAG, SAG_FOR, SAG_R = 35e-3, 30e-3, 0.8


def start(s, chans=(1, 2), theta=0.0, offset=0):
    for ch in (1, 2):
        s.motor(ch, R=R_MOTOR, L=L_MOTOR, flux=FLUX, pairs=PAIRS, J=J, B=B, theta=theta)
    for ch in chans:
        s.write(1e-3, ch, 38, 1900); s.write(1e-3, ch, 19, offset)
        s.write(1e-3, ch, 3, KP); s.write(1e-3, ch, 4, KI); s.write(1e-3, ch, 29, KFF)
        s.write(1e-3, ch, 1, 0); s.write(1e-3, ch, 5, 0)
    for ch in chans:
        s.write(15e-3, ch, 0, 2)
    for ch in chans:
        s.write(16e-3, ch, 0, 1)


def spin(s, chans=(1,), fw=FW, iq=30.0):
    """These channels to their top speed with field weakening, settled by T_F."""
    start(s, chans)
    for ch in chans:
        s.event(0, f"J{ch}", J / 10)
        s.write(17e-3, ch, 6, fw << 8)
    for ch in chans:
        s.write(T_GO, ch, 1, amps(iq))
        s.event(T_J, f"J{ch}", J)


def beats(s, spans, every=2e-3):
    """Heartbeats to each channel over its own spans of time: {channel: [(from, to), ...]}. (rig.Scenario.heartbeats
    sends to both channels for the whole run; here one channel's must be able to stop.)"""
    taken = sorted(f[0] for f in s.frames)
    for ch, parts in spans.items():
        for t0, t1 in parts:
            t = max(t0, 2e-4)
            while t < t1:
                at = int(t * CLK) + (ch - 1) * s.FRAME
                while any(abs(at - x) < s.FRAME for x in taken):
                    at += s.FRAME
                bits, _, _ = rig.canfd_ref.frame_bits(0x100 + 16 * (ch - 1), 3, [0x85, 0, 0], brs=0, ack=1)
                s.frames.append((at, (len(bits) - 9) * 36 + 20, "".join(map(str, rig.canfd_ref.samples(bits)))))
                taken.append(at)
                t += every


def mark(s, t):
    """From here the rig keeps the largest phase currents and the highest and lowest bus voltage afresh (sim.cpp, "mark")."""
    s.marks = getattr(s, "marks", []) + [t]
    s.event(t, "mark", 0)


def finish(s, name, end, spans=None):
    # Control for a failed speed limiter, isolated from production guard tests.
    if name in ("trip_batt","trip_open","trip_open_deep"):
        s.setup.extend(["PRECOOLED","ENVELOPE_FIXTURE"])
    elif name.startswith(("conv_","brake_open")) or name=="brownout":
        s.setup.append("PRECOOLED")
    beats(s, spans or {1: [(0, end)], 2: [(0, end)]})
    return s.run("faults_" + name), s


# ---------------------------------------------------------------------------------------------- 1. the trip at top speed
def trip_batt():
    """The board's trip latch is set at top speed. Battery connected. Later: clear faults, run."""
    end = T_F + 45e-3
    s = rig.Scenario(end)
    spin(s)
    mark(s, T_F - 1e-4); s.event(T_F, "trip1", 1); mark(s, T_F + 0.3e-3); mark(s, T_F + 14e-3)
    s.times = {"clear": s.write(T_F + 15e-3, 1, 0, 2), "run": s.write(T_F + 16e-3, 1, 0, 1)}
    return finish(s, "trip_batt", end)


def trip_open(name="trip_open", fw=FW, **figures):
    """The same, and the battery's lead opens at the same instant."""
    end = T_F + 30e-3
    s = rig.Scenario(end)
    if figures:
        s.rig(**figures)
    spin(s, fw=fw)
    mark(s, T_F - 1e-4); s.event(T_F, "trip1", 1); s.event(T_F, "supply_r", OPEN); mark(s, T_F + 0.3e-3)
    return finish(s, name, end)


def short_speed():
    """Two motor wires joined (10 mohm and 2 uH of cable, as lesson 14) at top speed."""
    end = T_F + 30e-3
    s = rig.Scenario(end)
    spin(s)
    mark(s, T_F - 1e-4); s.event(T_F, "short1", 1)
    return finish(s, "short_speed", end)


# ---------------------------------------------------------------------------------------------- 2. the stop line and the watchdog
def stop_line(name="stop", sleep=0.0, back=True):
    """Both channels at top speed; the stop line falls at T_F and comes back 20 ms later."""
    end = T_F + (40e-3 if back else 6e-3)
    s = rig.Scenario(end)
    s.rig(drv_sleep=sleep)
    spin(s, (1, 2))
    mark(s, T_F - 1e-4); s.event(T_F, "run", 0); mark(s, T_F + 1.3e-3)
    if back:
        mark(s, T_F + 19e-3); s.event(T_F + 20e-3, "run", 1)
    return finish(s, name, end)


def watchdog():
    """Both channels at top speed; the watchdog's line stops changing at T_F (the FPGA itself carries on) and starts again 20 ms later."""
    end = T_F + 40e-3
    s = rig.Scenario(end)
    s.rig(drv_sleep=1e-3)
    spin(s, (1, 2))
    mark(s, T_F - 1e-4); s.event(T_F, "kick_stuck", 1); mark(s, T_F + 2.5e-3); mark(s, T_F + 19e-3); s.event(T_F + 20e-3, "kick_stuck", 0)
    return finish(s, "watchdog", end)


# ---------------------------------------------------------------------------------------------- 3. the heartbeat lost
T_BEATS_BACK, T_HB_END = T_F + 190e-3, T_F + 220e-3


def heartbeat(back=T_BEATS_BACK, end=T_HB_END, name="heartbeat"):
    """Channel 1 at top speed; its heartbeats stop at T_F, come back, then: clear faults, run."""
    s = rig.Scenario(end)
    spin(s)
    mark(s, T_F - 1e-4); mark(s, T_F + 12e-3); mark(s, back)
    s.times = {"clear": s.write(back + 10e-3, 1, 0, 2), "run": s.write(back + 11e-3, 1, 0, 1)}
    return finish(s, name, end, {1: [(0, T_F), (back, end)], 2: [(0, end)]})


def heartbeat_early():
    """Original reconnect timing. Host attempts to restart while braking."""
    return heartbeat(T_F + .105, T_F + .135, "heartbeat_early")


T_OPEN_IN_BRAKE = T_F + 15e-3            # 5 ms after the link counts as lost


def heartbeat_open():
    """The same, and the battery's lead opens while the FPGA is braking."""
    end = T_F + 30e-3
    s = rig.Scenario(end)
    spin(s)
    mark(s, T_F - 1e-4); mark(s, T_OPEN_IN_BRAKE - 5e-5); s.event(T_OPEN_IN_BRAKE, "supply_r", OPEN)
    return finish(s, "heartbeat_open", end, {1: [(0, T_F)], 2: [(0, end)]})


BRAKE_I, T_BRAKE_OPEN = 60.0, T_F + 3e-3


def brake_open(name, chans, current=BRAKE_I, **figures):
    """The host brakes from top speed; 3 ms later the battery's lead opens (a battery that cuts itself off when charged too hard)."""
    end = T_F + 12e-3
    s = rig.Scenario(end)
    s.log_every = 450
    if figures:
        s.rig(**figures)
    spin(s, chans)
    for ch in chans:
        s.write(T_F-.003, ch, 31, amps(60))  # receptive source right up to disconnect
        s.write(T_F, ch, 1, amps(-current))
    mark(s, T_F - 1e-4); mark(s, T_BRAKE_OPEN - 5e-5); s.event(T_BRAKE_OPEN, "supply_r", OPEN)
    return finish(s, name, end)


def staged_brake(steps=12):
    """Compare a stepped reversal with the original 60 A request. Ideal two-bank dump."""
    end=T_F+.018
    s=rig.Scenario(end)
    s.log_every=450
    s.rig(with_dump=1)
    spin(s)
    s.write(T_F-.003,1,31,amps(60))
    for k in range(steps):
        s.write(T_F+k*.0005,1,1,amps(30-90*(k+1)/steps))
    opened=T_F+(steps-1)*.0005+.003
    mark(s,T_F-.0001)
    mark(s,opened-.00005)
    s.event(opened,"supply_r",OPEN)
    return finish(s,"brake_open_steps"+str(steps),end)


# ---------------------------------------------------------------------------------------------- 4. the position sensor
def enc_top():
    """Both at top speed. Channel 1's sensor cable comes out at T_F (A and B stay as they are); on channel 2 wire A
    sticks 5 ms later. Channel 1 is then cleared and asked to run with the cable still out."""
    end = T_F + 30e-3
    s = rig.Scenario(end)
    spin(s, (1, 2))
    mark(s, T_F - 1e-4); s.event(T_F, "enc_freeze1", 1); mark(s, T_F + 4.9e-3); s.event(T_F + 5e-3, "enc_a_stuck2", 0)
    mark(s, T_F + 14e-3)
    s.times = {"clear": s.write(T_F + 15e-3, 1, 0, 2), "run": s.write(T_F + 16e-3, 1, 0, 1)}
    return finish(s, "enc_top", end)


T_LOW1, T_LOW2 = T_GO + 23e-3, T_GO + 6e-3


def enc_low():
    """Both asked for 30 A from rest, no field weakening. Channel 2's cable comes out at about 500 rpm, channel 1's at about 2000 rpm."""
    end = T_GO + 2.045  # exercise the actual 40,000-period standstill timeout
    s = rig.Scenario(end)
    start(s)
    for ch in (1, 2):
        s.write(T_GO, ch, 1, amps(30))
    mark(s, T_LOW2 - 1e-4); s.event(T_LOW2, "enc_freeze2", 1); s.event(T_LOW1, "enc_freeze1", 1)
    return finish(s, "enc_low", end)


T_SLIP_GO2 = T_F - 20e-3
BURST = (100, 400)                      # counts, channels 1 and 2: 31 and 123 electrical degrees, all within 45 us
DRIFT = (20, 400)                       # counts: channel 1's 20 at once (6 degrees); channel 2's 400 spread over DRIFT_FOR
DRIFT_FOR = 20e-3


def enc_slip(name, counts, slow2=False):
    """Counts the rotor never made (noise on the sensor's wires that looks like steps). Channel 1 is at top speed.
    Channel 2 is speeding up from rest at 30 A with no field weakening, and is at about 1700 rpm at T_F."""
    end = T_F + (45e-3 if slow2 else 15e-3)
    s = rig.Scenario(end)
    spin(s, (1,))
    s.write(T_SLIP_GO2 - 6e-3, 2, 19, 0); s.write(T_SLIP_GO2 - 6e-3, 2, 3, KP); s.write(T_SLIP_GO2 - 6e-3, 2, 4, KI); s.write(T_SLIP_GO2 - 6e-3, 2, 29, KFF)
    s.write(T_SLIP_GO2 - 6e-3, 2, 1, 0); s.write(T_SLIP_GO2 - 5e-3, 2, 0, 2); s.write(T_SLIP_GO2 - 4.5e-3, 2, 0, 1)
    s.write(T_SLIP_GO2, 2, 1, amps(30))
    if slow2:
        s.event(0, "enc_slip_every2", round(DRIFT_FOR * CLK / counts[1]))
    mark(s, T_F - 1e-4); s.event(T_F, "enc_slip1", counts[0]); s.event(T_F, "enc_slip2", counts[1])
    return finish(s, name, end)


# ---------------------------------------------------------------------------------------------- 5. the converters and an amplifier
def clamped(name, fault1, fault2, i=60.0):
    """Both rotors clamped where winding A carries the whole current, 60 A. fault1 on channel 1 at T_C, fault2 on channel 2
    5 ms later. Channel 1's fault is then taken away and both are cleared and asked to run: channel 2 with its fault still
    there. (The clears come 13 and 12 ms after the faults: the FPGA ignores one sent while it is still ramping its targets down.)"""
    end = T_C + 28e-3
    s = rig.Scenario(end)
    s.log_every = 450
    start(s, theta=THETA, offset=OFFSET)
    s.event(0, "locked1", 1); s.event(0, "locked2", 1)
    for ch in (1, 2):
        s.write(T_GO, ch, 1, amps(i))
    mark(s, T_C - 1e-4); s.event(T_C, fault1[0] + "1", fault1[1]); mark(s, T_C + 4.9e-3); s.event(T_C + 5e-3, fault2[0] + "2", fault2[1])
    s.event(T_C + 8e-3, fault1[0] + "1", fault1[2]); mark(s, T_C + 12e-3)
    s.times = {"clear1": s.write(T_C + 13e-3, 1, 0, 2), "run1": s.write(T_C + 14e-3, 1, 0, 1), "clear2": s.write(T_C + 17e-3, 2, 0, 2), "run2": s.write(T_C + 18e-3, 2, 0, 1)}
    return finish(s, name, end)


def stop_still():
    """Both rotors clamped, 30 A. The stop line falls at T_C and comes back 10 ms later."""
    end = T_C + 20e-3
    s = rig.Scenario(end)
    s.log_every = 450
    start(s, theta=THETA, offset=OFFSET)
    s.event(0, "locked1", 1); s.event(0, "locked2", 1)
    for ch in (1, 2):
        s.write(T_GO, ch, 1, amps(30))
    mark(s, T_C - 1e-4); s.event(T_C, "run", 0); mark(s, T_C + 9.9e-3); s.event(T_C + 10e-3, "run", 1)
    return finish(s, "stop_still", end)


# ---------------------------------------------------------------------------------------------- 6. the supply
T_HOLD = T_GO + 2.75e-3


def brownout():
    """Channel 1 at 60 A and about 4000 rpm, its speed then held by a very heavy rotor. The battery's resistance goes from
    0.05 to 0.8 ohm for 30 ms (SAG_R, SAG_FOR)."""
    end = T_SAG + SAG_FOR + 15e-3
    s = rig.Scenario(end)
    start(s, (1,))
    s.event(0, "J1", J / 10); s.event(T_HOLD, "J1", 1.0)
    s.write(T_GO, 1, 1, amps(60))
    mark(s, T_SAG - 1e-4); s.event(T_SAG, "supply_r", SAG_R); mark(s, T_SAG + SAG_FOR - 1e-4); s.event(T_SAG + SAG_FOR, "supply_r", SUPPLY_R)
    return finish(s, "brownout", end)


def supply_lost():
    """Channel 1 at top speed, driving. The battery's lead opens and nothing else is done."""
    end = T_F + 30e-3
    s = rig.Scenario(end)
    spin(s)
    mark(s, T_F - 1e-4); s.event(T_F, "supply_r", OPEN)
    return finish(s, "supply_lost", end)


RUNS = {
    "trip_batt": trip_batt, "trip_open": trip_open, "short_speed": short_speed,
    "trip_open_deep": lambda: trip_open("trip_open_deep", FW_DEEP, tvs_v=TVS_EARLY[0], tvs_r=TVS_EARLY[1]),
    "stop": stop_line, "stop_sleep": lambda: stop_line("stop_sleep", 1e-3, False), "stop_still": stop_still, "watchdog": watchdog,
    "heartbeat": heartbeat, "heartbeat_early": heartbeat_early, "heartbeat_open": heartbeat_open,
    "brake_open1": lambda: brake_open("brake_open1", (1,)), "brake_open2": lambda: brake_open("brake_open2", (1, 2)),
    "brake_open_steps12": staged_brake,
    "brake_open1_40": lambda: brake_open("brake_open1_40", (1,), current=40),
    "brake_open2_dump": lambda: brake_open("brake_open2_dump", (1,2), with_dump=1),
    "brake_open2_fast": lambda: brake_open("brake_open2_fast", (1, 2), vbus_sense_c=C_PROPOSED),
    "enc_top": enc_top, "enc_low": enc_low, "enc_burst": lambda: enc_slip("enc_burst", BURST), "enc_drift": lambda: enc_slip("enc_drift", DRIFT, True),
    "conv_a": lambda: clamped("conv_a", ("miso_a", 0, -1), ("miso_a", 1, -1)),
    "conv_b": lambda: clamped("conv_b", ("miso_b", 0, -1), ("miso_b", 1, -1)),
    "conv_amp": lambda: clamped("conv_amp", ("amp_stuck", 1, 0), ("amp_stuck", 2, 0)),
    "conv_amp_low": lambda: clamped("conv_amp_low", ("amp_stuck", 1, 0), ("amp_stuck", 2, 0), i=I_LOW),
    "brownout": brownout, "supply_lost": supply_lost,
}
