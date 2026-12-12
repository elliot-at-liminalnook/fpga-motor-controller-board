"""Production top, unmodified limits. Exercise both signs on one DC link."""
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"14_closed_loop"))
import rig


def run(report):
    torque = {}
    for case in ("speed", "blocked", "sink"):
        torque[case] = exercise(case, lambda passed, text: report(passed, f"{case} | {text}"))
    for case in ("speed", "blocked"):
        report(np.all(torque[case] > torque["sink"]),
               f"{case} | zero return setting attenuates braking on both axes")


def exercise(case, report):
    # One profile is set deliberately below base speed. The other
    # requests an excessive mechanical ceiling to exercise the independent
    # voltage-based cutoff on a nominal 50.4 V calibration.
    flux = 8.27 / 270 / (1.5*7)
    kff = round(flux * (2 * math.pi / 65536 / rig.T_PWM) / (50.4 / math.sqrt(3)) * 32768 * 256)
    s = rig.Scenario(.32)
    for ch in (1,2):
        s.motor(ch,R=.039,L=16e-6,flux=flux,pairs=7,J=1e-4,B=1e-4)
        for addr, val in ((3,2335),(4,2277),(29,kff),(38,1200 if ch==1 else 2599),(6,26<<8),(5,0)):
            s.write(.001,ch,addr,val)
    for ch in (1,2):
        s.write(.005,ch,0,2)
        s.write(.007,ch,0,1)
    if case == "blocked":
        s.rig(block_return=1,with_dump=1)
    if case == "sink":
        for ch in (1,2):
            s.write(.009,ch,31,rig.amps(10))
    for ch in (1,2):
        s.write(.012,ch,1,rig.amps(30 if ch==1 else -30))
    for ch in (1,2):
        s.write(.280,ch,1,rig.amps(-8 if ch==1 else 8))
    s.heartbeats(.32)
    data, summary, events = s.run(f"production_{case}")
    window = data["t"]>.29
    reverse = summary["peak_back"]
    energy = summary["back_j"]
    vmax = summary["vbus_max"]
    dump = summary["dump_j"]
    signed = data["ibatt"][window].mean()
    reading = (f"source mean {signed:.2f} A over last 30 ms, peak reverse {reverse:.3f} A, "
               f"{energy:.3f} J returned, bus peak {vmax:.2f} V, dump {dump:.3f} J")
    if case == "blocked":
        report(reverse<1e-4 and energy<1e-4 and vmax<60.3 and dump>0
               and summary["dump_bursts"]>0 and summary["diode_stuck"]==0,
               "zero permission with ideal blocker and two brakes | "+reading)
    elif case == "speed":
        # Deliberately omit the blocker to expose the software-only residual.
        print("  HOLD  zero permission, bare source | "+reading)
    else:
        report(energy>0 and signed<0, "receptive bench source, 10 A per axis allowed | "+reading)
    report(summary["acks"]==summary["frames"] and not summary["shoot_through_clocks"],
           "both directions, all frames acknowledged and no simultaneous gate commands")
    torque = []
    for ch,sign,bit in ((1,1,0x2000),(2,-1,0x4000)):
        speed = sign * data[f"omega{ch}"] * 30/math.pi
        peak = speed.max()
        emf = peak * math.pi/30 * 7 * flux * math.sqrt(3)
        flags = [int(v) for t,k,v in events if k==f"M{ch}_SPEED_GUARD" and .012<t<.280]
        nominal = 1200*60000/8192 if ch==1 else 54*30/(math.pi*math.sqrt(3)*7*flux)
        report(any((v & (bit|0x8000))==(bit|0x8000) for v in flags)
               and nominal-500<peak<nominal+500 and emf<58,
               f"channel {ch} peak {sign*peak:.0f} rpm vs {sign*nominal:.0f} ±500, line peak {emf:.2f} V")
        iq = sign * data[f"iq_true{ch}"][window].mean()
        torque.append(iq)
        report(np.all(data[f"en{ch}"][data["t"]>.012]) and iq < (-5 if case=="sink" else -1) and speed[-1] < peak-300,
               f"channel {ch} remains enabled and permits opposing torque, mean {iq:.2f} A, final {speed[-1]:.0f} rpm")
    return np.array(torque)


if __name__=="__main__":
    failures=[]
    def report(result,text):
        print("PASS" if result else "FAIL",text)
        if not result:
            failures.append(text)
    rig.build()
    run(report)
    sys.exit(int(bool(failures)))
