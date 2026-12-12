"""Production top, unmodified limits. Exercise both signs on one DC link."""
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"14_closed_loop"))
import rig


def run(report):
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
    for ch in (1,2):
        s.write(.012,ch,1,rig.amps(30 if ch==1 else -30))
    for ch in (1,2):
        s.write(.280,ch,1,rig.amps(-8 if ch==1 else 8))
    s.heartbeats(.32)
    data, summary, events = s.run("production_speed")
    report(summary["acks"]==summary["frames"] and not summary["shoot_through_clocks"],
           "both directions, all frames acknowledged and no simultaneous gate commands")
    for ch,sign,bit in ((1,1,0x2000),(2,-1,0x4000)):
        speed = sign * data[f"omega{ch}"] * 30/math.pi
        peak = speed.max()
        emf = peak * math.pi/30 * 7 * flux * math.sqrt(3)
        flags = [int(v) for t,k,v in events if k==f"M{ch}_SPEED_GUARD" and .012<t<.280]
        nominal = 1200*60000/8192 if ch==1 else 54*30/(math.pi*math.sqrt(3)*7*flux)
        report(any((v & (bit|0x8000))==(bit|0x8000) for v in flags)
               and nominal-500<peak<nominal+500 and emf<58,
               f"channel {ch} peak {sign*peak:.0f} rpm vs {sign*nominal:.0f} ±500, line peak {emf:.2f} V")
        window = data["t"]>.29
        iq = sign * data[f"iq_true{ch}"][window].mean()
        report(np.all(data[f"en{ch}"][data["t"]>.012]) and iq < -5 and speed[-1] < peak-300,
               f"channel {ch} remains enabled and permits opposing torque, mean {iq:.2f} A, final {speed[-1]:.0f} rpm")


if __name__=="__main__":
    failures=[]
    def report(result,text):
        print("PASS" if result else "FAIL",text)
        if not result:
            failures.append(text)
    rig.build()
    run(report)
    sys.exit(int(bool(failures)))
