"""What each robot uses. One string per cell: value | label | source id | short snippet that must be in the stored copy.

Labels: vendor = documented by the robot's or drive's maker, measured = published measurement, seen = published but
with no
instrument or method described. A missing cell is unknown: we did not find it in the pages we stored.
Class of drive: bought = finished drive or motor-with-drive; module = bought bare power stage or evaluation board with the
team's own control code; custom = the team's own board; maker = built into a robot sold whole or made by its maker; unknown.
"""
COLS = ("drive", "rates", "bus", "sensing", "cutoff", "measured")
LABEL = {"vendor": "documented by vendor", "measured": "published measurement", "seen": "published, no instrument or method described"}
ROWS = []
def R(name, kind, cls, **c): ROWS.append({"name": name, "kind": kind, "class": cls, "cells": c})

# ---- hands and grippers
R("FORTE gripper", "hand", "bought", drive="Dynamixel XM430 servos, current-based position mode | vendor | forte-v1 | employs Dynamixel XM-430 servos",
  rates="force estimate 100 Hz, slip detector 500 Hz | vendor | forte | slip detection algorithm runs at 500 Hz",
  sensing="air-pressure channels in soft fingers | vendor | forte | grippers with internal air channels",
  measured="force sensing off by 0.2 N RMS over 0-8 N; 91.9% of 310 grasps succeed; slip noticed within 100 ms | measured | forte | 91.9% success rate across 310 trials")
R("MAGPIE gripper", "hand", "bought", drive="Dynamixel AX-12 servos | vendor | deligrasp | Dynamixel AX-12 motors",
  measured="commanded steps of 0.08 N, from a line fitted to force gauge readings; not an accuracy | measured | magpie | controllable in steps of 0.08N")
R("LEAP Hand", "hand", "bought", drive="Dynamixel servos with U2D2 adapter | vendor | leap | motors [67], U2D2 controller",
  rates="policy 20 Hz | vendor | leap | target joint angles (16) at 20 Hz",
  measured="finger holds 19.5 N before slipping or bending | measured | leap | LEAP Hand 19.5 1.045")
R("RUKA hand", "hand", "bought", drive="Dynamixel servos and tendons | vendor | ruka | The Dynamixel motors [40] allow",
  rates="up to 40 Hz | vendor | ruka | system supports control at 40Hz")
R("ORCA hand", "hand", "bought", drive="Dynamixel or Feetech servos, named in its software | vendor | orca-core | motor_type: dynamixel", sensing="fingertip pressure resistors | vendor | orca | the FSR sensors, each sensor forms",
  measured="over 10,000 cycles, about 20 h | measured | orca | 10,000 continuous operation cycles")
R("MIDAS Hand", "hand", "bought", drive="Dynamixel XM335 servos | vendor | midas | Dynamixel XM335-T323-T servomotors",
  measured="motor settles at 49 C under load | measured | midas | the system reached thermal equilibrium")
R("EyeSight Hand", "hand", "bought", drive="moteus-n1 for main joints; TI DRV8876 chips on small brushed motors | vendor | eyesight | MJBOTS Moteus N1 Brushless Controller",
  rates="1 kHz | vendor | eyesight | 5MBPS CAN-FD at 1kHz", bus="CAN FD 5 Mbps | vendor | eyesight | 5MBPS CAN-FD")
R("Berkeley QUAD Hand", "hand", "unknown", drive="SteadyWin and CubeMars geared motor units (drive electronics not stated in what we read) | vendor | qdduahand | GIM3505-08 [8], [9] GL40 [6] AKE60-8")
R("ROBEL D'Claw and D'Kitty", "hand", "bought", drive="Dynamixel servos | vendor | robel | Dynamixel smart actuator")
R("Allegro Hand", "hand", "unknown", measured="finger holds 8.5 N (tested by the LEAP team) | measured | leap | Allegro Hand [20] 8.5 0.35")
R("MIT reflex gripper", "hand", "custom", drive="Mini Cheetah style arm; bought Dynamixel XM430 fingers | vendor | reflex | XM430 actuators",
  rates="fingers 500 Hz, reflexes above 300 Hz | vendor | reflex | controllers for the Dynamixels run at 500 Hz",
  bus="own interface board | vendor | reflex | PCB for the gripper to receive commands", sensing="fingertip contact force | vendor | reflex | the contact shear forces")
R("Chalmers slip-aware gripper", "hand", "module", drive="DRV8302 board, ESP32 | vendor | motorsub | driven by a DRV8302 motor driver",
  rates="force loop 500 Hz, slip controller about 120 Hz | vendor | motorsub | the inner loop controller operates at 500 Hz", sensing="fingertip force/torque and sliding speed | vendor | motorsub | equipped with F/T and velocity sensors",
  measured="force rise 8.6-34.5 ms (10-90% of a 5 to 25 N step), settled in 69-100 ms, 1.4-1.9 N overshoot | measured | motorsub | Wood (0.0086, 0.0010)")
R("Best and Fakhari two-finger hand", "hand", "module", drive="DRV8302 boards | vendor | qddhand | connected to a DRV8302", sensing="motor current only | vendor | qddhand | (FOC) with current sensing")
R("Tactile slip-reflex hand", "hand", "unknown", sensing="piezoelectric and pressure skin | vendor | slipmf-v1 | piezoelectric (PzE) sensing for fast slip cues",
  measured="closed loop: slips stopped after about 3, 19 and 20 mm | measured | slipmf-v1 | stops slip after a 19 mm travel")
R("DDHand", "hand", "module", drive="TI LaunchPad and DRV8301 booster boards | vendor | ddhand | four BOOST-XL DRV8301 booster packs",
  rates="1 kHz | vendor | ddhand | (CAN) bus at 1kHz", bus="CAN | vendor | ddhand | Controller Area Networking (CAN) bus")
R("TriFinger", "hand", "unknown", drive="electronics based on Solo's; which board version is not stated | vendor | trifinger | favorable properties of the design from Grimminger",
  rates="1 kHz | vendor | trifinger | controlled at high frequency (1 kHz)", bus="CAN | vendor | trifinger | motors through CAN at 1 kHz")
R("Weiss WSG-50 with gel tactile finger", "hand", "bought", drive="complete bought gripper | vendor | incipient | WSG-50 parallel gripper",
  rates="tactile reading 24 Hz | vendor | incipient | of the object at 24 Hz", sensing="camera behind a gel pad | vendor | incipient | GelSlim",
  measured="slip detected correctly 86.25% of 240 tests | measured | incipient | achieve 86.25% detection accuracy")
R("York per-finger slip hand", "hand", "unknown", sensing="three-axis fingertip force | vendor | yorkhand | tri-axial tactile sensors",
  measured="motor responds 0.02-0.30 s after a slip; slide distance not given | measured | yorkhand | Response time for motor once slip occur")
# ---- arms and wrists
R("ALOHA", "arm", "bought", drive="ViperX arms with Dynamixel servos | vendor | aloha | controller inside Dynamixel motors",
  rates="50 Hz | vendor | aloha | data recording happen at 50Hz", measured="maker's accuracy 5-8 mm, payload 750 g | vendor | aloha | Accuracy 5-8mm")
R("OpenArm 2.0", "arm", "bought", drive="Damiao motors with built-in drives | vendor | openarm2 | DM-J8009P-2EC",
  rates="1 kHz | vendor | openarm2 | control loop 1 kHz", bus="CAN FD, 1 and 5 Mbps | vendor | openarm2 | nominal 1 Mbps, data 5 Mbps", cutoff="emergency stop is an add-on to the work cell | vendor | openarm2 | Cell add-on: light curtains")
R("DexWrist", "arm", "bought", drive="moteus-n1 | vendor | wrist | n1 controller, mounted in the actuator",
  rates="1 kHz | vendor | wrist | 1 kHz torque/current loop", bus="CAN | vendor | wrist | CAN at 16 V",
  measured="torque bandwidth 10.15 Hz, worked out from rise time at the full 3.75 N m; 0.33 N m to backdrive | measured | wrist | 10.15 ± 1.34 Hz torque")
R("ARX arm, Minimalist Compliance Control", "arm", "bought", drive="bought arm with roughly 10:1 motors | vendor | minicomp | QDD motor (gear ratio",
  sensing="none; force estimated from motor current | vendor | minicomp | No Force Sensor", measured="force estimate off by 1.05 +/- 1.60 N against an ATI Mini45, slow contact | measured | minicomp | 1.05 ± 1.60 N for ARX")
R("TinyARM-X", "arm", "bought", drive="Dynamixel XL330 | vendor | xl330arm | current-controlled servos (ROBOTIS")
R("FACTR leader arm", "arm", "bought", drive="Dynamixel XM430 and XC330 | vendor | factr | Dynamixel XM430-W210-T")
R("Blue", "arm", "custom", drive="own board per servo | vendor | blue | Custom motor drivers were developed for Blue",
  sensing="12-bit motor current | vendor | blue | 12-bit current sensing for closed-loop", measured="position bandwidth 7.5 Hz, repeats within 4 mm | measured | blue | bandwidth of 7.5Hz and repeatability within 4mm")
R("Reachy 2", "arm", "custom", drive="own Poulpe boards; early version used bought TMC4671 boards | vendor | poulpe | TMC4671+TMC6100 BOB",
  bus="EtherCAT | vendor | reachy2-act | Ethercat protocol", cutoff="quick stop done in software | vendor | poulpe | a software emergency stop")
R("AR4", "arm", "unknown", drive="Teensy and Arduino Nano controllers; power stage not found | vendor | ar4-docs | Firmware for the Teensy and Arduino Nano",
  cutoff="stop button; what it cuts is not stated | vendor | ar4-docs | pressing the E-Stop button on the robot")
# ---- wheeled balancers
R("Upkie", "balancer", "bought", drive="moteus | vendor | upkie | https://github.com/mjbots/moteus", cutoff="gamepad button in software | vendor | upkie | emergency stop")
R("Ascento", "balancer", "bought", drive="maxon EPOS4 wheels, ANYdrive hips | vendor | ascento | Maxon EPOS4 Compact",
  bus="USB to CAN | vendor | ascento | Wheel Motor USB-to-CAN", measured="recovers in about 1 s after a swinging 2 kg weight hits it (newer controller) | seen | ascento-wbc | T90 time of ca. 1 s")
R("WPI wheeled biped", "balancer", "bought", drive="VESC-based controller, special firmware build | vendor | wpi-vesc | custom release of the VESC firmware",
  measured="3.5 degrees listed as the largest recovered angle, no method given; one fall per 14 min | seen | wpi-vesc | Maximum Recoverable Angular Displacement: 3.5 degrees")
R("DIABLO", "balancer", "maker", drive="M1502D direct-drive motor, from the company that makes the robot | vendor | diablo | joints of the DIABLO robot are powered by our advanced", cutoff="software watchdog | vendor | diablo | a Watchdog system is implemented")
R("Six-joint wheeled biped (2511.06397)", "balancer", "unknown", measured="pushed 0.41 m, pitched 7.34 degrees, recovered | measured | wbr6 | pushed back 0.41 m")
# ---- legged
R("Stanford Doggo", "leg", "bought", drive="ODrive | vendor | doggo | a motor controller (ODrive)", rates="position 100 Hz, motor loop 10 kHz | vendor | doggo | motor commutation at 10kHz",
  cutoff="button and relay remove motor power | vendor | doggo | serve as an emergency stop to disconnect power", measured="torque bandwidth 150 Hz (4-12 N m sine, load cell); leg force error 2.8% and 5.3%; jumps 1.14 m | measured | doggo | control bandwidth was estimated to be 150Hz")
R("Stanford Pupper", "leg", "bought", drive="DJI C610 with M2006 motor | vendor | pupper | the C610 motor controller", rates="1 kHz | vendor | pupper | motor at 1kHz over a CAN connection",
  bus="CAN | vendor | pupper | over a CAN connection", measured="torque bandwidth 17 Hz; torque off by up to 28% at standstill | measured | pupper | up to 28% torque error")
R("TROT", "leg", "bought", drive="moteus r4.5/r4.8 | vendor | trot | (Moteus r4.5/r4.8", rates="motor loop 40 kHz | vendor | trot | current control at 40 kHz",
  measured="vertical foot force error 5.49-11.15 N RMS against a force plate | measured | trot | Front Right 1.83 2.83 11.15")
R("Tello leg", "leg", "bought", drive="Advanced Motion Controls FM060-CM-25, analog command | vendor | tello | FM060-CM-25) via analog", rates="1 kHz | vendor | tello | control loop runs at 1kHz",
  bus="analog | vendor | tello | via analog", measured="hopped 171 mm (275 ms in the air) and landed on a force plate, which also told the controller when it touched down | measured | tello | successfully jumped 171 mm vertically")
R("Barkour", "leg", "bought", drive="Elmo G-SOLTWIR drives | vendor | barkour | Elmo G-SOLTWIR50/100SE2S motor drivers", rates="policy 50 Hz, joint loop 1 kHz | vendor | barkour | position commands at 50 Hz")
R("MEVIUS", "leg", "bought", drive="T-Motor AK70-10 | vendor | mevius | 12 servo motors AK70-10", rates="150 Hz, policy 50 Hz | vendor | mevius | overall control cycle is 150Hz",
  bus="CAN | vendor | mevius | ESD CAN-USB/2", cutoff="wireless stop and power relay | vendor | mevius | Power Relay OMRON G9EN-1-UVD-DC24")
R("MEVITA", "leg", "bought", drive="T-Motor AK10-9 and AK70-10 | vendor | mevita | use T-MOTOR AK10-9 actuators", bus="CAN | vendor | mevita | CAN-USB Interface", cutoff="wireless stop and power relay | vendor | mevita | wireless emergency stop, power relay")
R("HASTA hopper", "leg", "bought", drive="moteus | vendor | hopper | Moteus brushless motor controller")
R("ToddlerBot", "leg", "bought", drive="Dynamixel servos | vendor | toddler | motors (Robotis Dynamixel)", rates="50 Hz | vendor | toddler | all 30 motors at 50 Hz",
  cutoff="stop switch cuts motor power | vendor | toddler | An E-stop terminal block controls motor power", measured="arm force estimate off by 0.69 +/- 0.73 N against an ATI Mini45, slow contact | measured | minicomp | 0.69 ± 0.73 N for ToddlerBot")
R("Berkeley Humanoid Lite", "leg", "module", drive="ST B-G431B-ESC1 boards, $19 | vendor | bhl | B-G431B-ESC1 Motor Driver $19",
  measured="torque within 0.5 N m of a load cell | measured | bhl | torque error remains within ±0.5 N m")
R("Berkeley Humanoid", "leg", "custom", drive="own boards | vendor | bh | custom EtherCAT clients for both custom motor drivers", rates="bus 1-4 kHz | vendor | bh | ranging from 1 kHz to 4 kHz", bus="EtherCAT | vendor | bh | high-bandwidth EtherCAT protocol")
R("Duke Humanoid", "leg", "unknown", drive="Motorevo geared motors (drive electronics not stated) | vendor | duke | planetary gearbox from Motorevo", rates="2 kHz | vendor | duke | at 2000 Hz to minimize latency", bus="EtherCAT | vendor | duke | EtherCAT communication", sensing="load cells in the feet | vendor | duke | Two load cells are included at the toes")
R("MIT Humanoid", "leg", "custom", drive="stronger version of the Mini Cheetah board | vendor | mithuman | a new version of the Mini-Cheetah motor drivers", sensing="no joint torque sensors | vendor | mithuman | there are no torque or force sensors")
R("Solo", "leg", "module", drive="TI evaluation boards with booster cards in the paper's tests; the team later shrank them | vendor | solo | off-the-shelf TI micro-controller evaluation boards",
  rates="motor loop 10 kHz, robot loop 1 kHz | vendor | solo | motors are controlled at 10 kHz", bus="CAN | vendor | solo | A CAN bus connects the PC", sensing="foot contact switch | vendor | solo | triggers reliably at 3 N within 3 ms",
  measured="ten 0.24 m drops onto a force sensor; leg jumps 0.65 m; touch seen in 3 ms by switch, 31 ms by motor current | measured | solo | delays of ∼ 31 ms")
R("Mini Cheetah", "leg", "custom", drive="own boards | vendor | katz-3ph | HKC_MiniCheetah",
  measured="ran 3.7 m/s on a treadmill, speed from its own sensors | seen | minicheetah-wbic | 3.7 m/s running speed")
R("AGILOped", "leg", "bought", drive="MyActuator RMD X6-40 with built-in drive | vendor | agiloped | actuator has an integrated motor", rates="up to 800 Hz per motor | vendor | agiloped | rate of 800 Hz per motor",
  bus="CAN 1 Mbps | vendor | agiloped | Communication CAN (1Mbit)", measured="14.5 kg robot jumps about 10 cm and lands; contact force worked out from joint torque | seen | agiloped | of only about 10 cm")
R("Symmetric jumping leg", "leg", "unknown", drive="custom motor and 17.4:1 gear; drive maker not stated | vendor | symleg | custom motor and two-stage planetary gear",
  measured="1.8 m jump on a rail; landing peak about 3000 N | measured | symleg | maximum impact force was approximately 3000 N")
R("mjbots quad A0", "leg", "custom", drive="moteus, designed for this robot | vendor | had-moteus | the custom motor driver designed just for this project")
R("Raibo", "leg", "unknown", drive="robot built in-house; drive not stated | vendor | raibo-gh | our in-house dynamic quadrupedal robot")
R("Unitree Go1", "leg", "maker", drive="maker's own motor unit | vendor | go1-motor | built-in FOC control algorithm", bus="RS-485, 4 Mbps | vendor | go1-motor | Communication Baud Rate 4Mbps",
  measured="outside force estimate off by 3.1 N at 49 N and 5.1 N at 45 N | measured | go1force | gravitational reference by 3.1 N (6.3%)")
R("Unitree A1 landing study", "leg", "maker", measured="0.8 m jumps onto uneven ground | seen | landing-rl | which were deployed to A1 robot without any")
R("HECTOR", "leg", "unknown", rates="1 kHz | vendor | hector | Low-level Control Motor States 1 kHz")

# Best evidence per job on bought drives or bought bare boards. status says what kind of evidence it is, not a pass.
JOBS = [
 {"job": "Weak-object grip", "status": "grasps shown; force control not measured", "robots": ["FORTE gripper"], "need": "0.01-0.02 N", "best": "91.9% of 310 grasps; force sensing off by 0.187 N RMS", "meets_reve": "not shown"},
 {"job": "Slip catch", "status": "partly", "robots": ["FORTE gripper", "Chalmers slip-aware gripper"], "need": "2 mm slide in 20-30 ms", "best": "slip noticed within 100 ms; separately, force rise 8.6-34.5 ms", "meets_reve": "not shown"},
 {"job": "Arm contact", "status": "slow contact sensed; regulated force not measured", "robots": ["ToddlerBot", "ARX arm, Minimalist Compliance Control"], "need": "5 N rise in 1.7 ms at a stiff wall", "best": "force estimate off by 0.69 +/- 0.73 N and 1.05 +/- 1.60 N", "meets_reve": "not tested"},
 {"job": "Balance", "status": "demonstrated, no method described", "robots": ["WPI wheeled biped", "Ascento"], "need": "3 degree start", "best": "3.5 degrees listed; separately, about 1 s to recover from a push", "meets_reve": "not shown"},
 {"job": "Leg landing", "status": "small leg measured", "robots": ["Solo", "Tello leg"], "need": "34.56 N m bursts", "best": "ten 0.24 m drops (Solo); one hop at 1.35-1.83 m/s (Tello)", "meets_reve": "not tested"},
]
# Why teams built their own. source, snippet as above.
REASONS = [
 ("Blue", "Less wiring, fewer connector failures, lower cost", "blue", "minimize wiring complexity, connector failure points"),
 ("Berkeley Humanoid", "Everything in a small space; low delay", "bh", "enable accurate communication with minimum latency"),
 ("Solo", "Smaller and lighter", "solo", "reducing the mass by a factor of six"),
 ("mjbots quad A0", "ODrive did not suit the robot (a reporter's account)", "had-moteus", "off-the-shelf components like an ODrive"),
 ("Chalmers slip-aware gripper", "Bought grippers lack fast force control", "motorsub", "grippers often lack accessible, fast low-level force control"),
 ("Berkeley Humanoid Lite", "Cost, openness and parts anyone can buy", "bhl", "high-cost, closed-source, and non-transparent"),
 ("ODRI newer boards", "Closed drives block custom low-level control; cheap open ones limit performance. Its own page says bought is often easier and cheaper", "odri-md", "Often off-shelf solutions offer easier and lower cost solution"),
]
