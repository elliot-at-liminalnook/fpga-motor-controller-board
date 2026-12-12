"""Drive the complete dual_top and motor rig through motorctl's actual CAN FD frames.

No hardware connection. The Python controller sees only CAN and the simulation
clock. The plant file is inspected for independent verification after shutdown.
"""
import collections
import math
import subprocess
import sys

import numpy as np

import rig

sys.path.insert(0,str(rig.ROOT/"host/tests"))
from verilog_bus import VerilogBus
from motorctl import Channel, MotorParameters, TransportError


class PlantBus(VerilogBus):
    def __init__(self, scenario):
        scenario.setup.append("HOST")
        path=scenario.scenario_file("live")
        self.p=subprocess.Popen([str(rig.BUILD/"sim"),str(path),str(rig.BUILD/"live")],
                                stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,
                                bufsize=1,cwd=rig.BUILD)
        self.clocks=self.replies=self.acked=0
        self._queue=collections.deque()
        self.reply_bits=[]

    def sleep(self,seconds):
        left=round(seconds*rig.CLK)
        if left<0: raise ValueError("negative simulation delay")
        while left:
            n=min(left,36000)
            if "0" in self.play("1"*n):
                raise TransportError("unexpected module transmission on quiet bus")
            left-=n

    def now(self):
        return self.clocks/rig.CLK


def demo():
    s=rig.Scenario(.25)
    s.rig(block_return=1,with_dump=1)
    for ch in (1,2):
        s.event(0,f"J{ch}",1e-4)
        s.event(0,f"B{ch}",1e-4)
    s.event(.075,"load1",.15)
    s.event(.150,"load1",0)
    bus=PlantBus(s)
    joint,wheel=axes=[Channel(bus,ch,sleep=bus.sleep,clock=bus.now,timeout=.003) for ch in (1,2)]
    def maintain(until):
        while bus.now()<until:
            for axis in axes:
                axis.heartbeat()
            bus.sleep(min(.0018,max(0,until-bus.now())))
    try:
        bus.sleep(.003)
        for axis in axes:
            axis.apply_motor_parameters(MotorParameters(7,0,False,2335,2277,0))
            axis.set_battery_limits(15,0)
            axis.set_winding_limit(60)
            axis.set_link_action("hold" if axis is joint else "brake")
            initial=axis.thermal()
            assert initial["shutdown"] and initial["applied_a"]==0,initial
            axis.clear_faults()
            cap=axis.thermal()
            assert abs(cap["applied_a"]-30)<.1 and not cap["boost"],cap
            print(f"M{axis.channel} proof {axis.startup().raw:04x}, startup cap {cap['applied_a']:.2f} A")
        for axis in axes:
            for a in axes:
                a.heartbeat()
            axis.enable()
        wn=2*math.pi*40
        scale=1e-4/.031*(2*math.pi/8192)/165*32768*16
        joint.set_position(0,15,round(scale*wn**2),round(scale*2.2*wn/.001))
        wheel.set_torque(10)
        maintain(.055)
        # Average over switching ripple while staying inside the link watchdog.
        samples=[wheel.measurements() for _ in range(4)]
        sample=samples[-1]
        mean_iq=np.mean([m["iq_a"] for m in samples])
        print("Mean measured iq over 4 CAN reads",mean_iq)
        print("Driving M2",sample)
        assert sample["speed_rpm"]>250 and abs(mean_iq-10)<2
        assert bus.now()<.060, "telemetry exceeded the scheduled heartbeat window"
        maintain(.060)
        silent=bus.now()
        bus.sleep(.138-silent)
        held=joint.measurements()
        print("After CAN silence M1",held)
        for axis in axes:
            status=axis.status()
            print(f"M{axis.channel} after silence {status.raw:04x}")
            assert status.fault_link
        assert 15<abs(held["position_turns_mod_8"]*8192)<55
        assert wheel.status().state==0
        try:
            wheel.enable(wait=.002)
        except TransportError as error:
            print("Restart refused",error)
        else:
            raise AssertionError("unacknowledged restart after stale link")
        bus.sleep(.152-bus.now())
        for axis in axes:
            axis.stop()
        bus.sleep(.018)
    finally:
        bus.close()
    assert bus.p.returncode==0
    data,summary,_=rig.load("live")
    assert bus.clocks==summary["clocks"] and bus.replies>=20
    assert not summary["shoot_through_clocks"] and not summary["diode_stuck"]
    assert summary["peak_back"]<1e-4 and summary["vbus_max"]<60.3
    during=(data["t"]>.117)&(data["t"]<.138)
    counts=abs(np.mean(data["theta1"][during])*8192/(2*math.pi))
    speed=np.max(data["omega2"])
    end=abs(data["omega2"][during][-1])
    assert abs(counts-abs(held["position_turns_mod_8"]*8192))<5
    assert np.all(data["en1"][during]) and speed>60 and end<.2*speed
    assert not data["en1"][-1] and not data["en2"][-1]
    print(f"PASS motorctl CAN {bus.acked} commands, {bus.replies} parsed replies, "
          f"load displacement {counts:.2f} counts, M2 {speed:.1f} to {end:.1f} rad/s, both off")


if __name__=="__main__":
    rig.build()
    demo()
