# A loose encoder cable can look like a stationary shaft

**Keep position feedback on hold.** All eight receiver pairs on PCB `e6318867` have a 120 Ω resistor between the two wires. Disconnecting the far end leaves that resistor in place. The FPGA sees one bit per pair. A quiet bit pattern can mean either a healthy stationary shaft or an unplugged cable.

[TI notice 20210112002 p1](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5341/PCNPCN20210112002.pdf#page=1) removed the defined-state claim for terminated and shorted lines. [The current receiver sheet](https://www.ti.com/lit/ds/symlink/am26lv32e.pdf#page=9), SLLS849E pp2, 4–5 and 8–9, leaves the output undefined between −200 and +200 mV. It specifies a high for open inputs. The 120 Ω load makes the difference.

## Eight input paths reach the intended FPGA contacts

[The circuit check](encoder_inputs.py) compares the schematic pins and actual copper pad assignments. It also checks the module manufacturer mapping and location constraints. A and B are the two channels of a motion encoder. Z is a once-per-revolution mark. D carries a separate sensor data stream. The two motor names follow the project convention.

| Motor | Channel | Cable + / − | Termination | Protector | Receiver + / − → output | Series resistor | Module pin → FPGA |
|---|---|---|---|---|---|---|---|
| A | A | J1901 3/4 | R1907 | U1903 | U1909 2/1 → 3 | R1908 | J2501.24 → L3 |
| A | B | J1901 5/6 | R1909 | U1904 | U1909 6/7 → 5 | R1910 | J2501.26 → J1 |
| A | Z | J1901 7/8 | R1911 | U1905 | U1909 10/9 → 11 | R1912 | J2501.28 → J2 |
| A | D | J1902 5/6 | R1913 | U1906 | U1909 14/15 → 13 | R1914 | J2501.30 → G4 |
| B | A | J2001 3/4 | R2007 | U2003 | U2009 2/1 → 3 | R2008 | J2502.12 → H8 |
| B | B | J2001 5/6 | R2009 | U2004 | U2009 6/7 → 5 | R2010 | J2502.13 → F6 |
| B | Z | J2001 7/8 | R2011 | U2005 | U2009 10/9 → 11 | R2012 | J2502.14 → H7 |
| B | D | J2002 5/6 | R2013 | U2006 | U2009 14/15 → 13 | R2014 | J2502.16 → G7 |

All eight series resistors are 47 Ω. Pins 4 and 12 enable the receivers continuously. They share the same chip on each motor. The second encoder cannot cover every fault in the first receiver, their supply or the shared logic.

## The simulation once knew more than the board

**The ninth false count trips the example software comparison. The first eight pass.** The earlier [differential test](../../../revb/feedback.py) could directly compare both input voltages and flag a 0 V difference as invalid. That test still runs. The new check also drives just the three binary outputs that reach the FPGA. The separate position stream supplies time, angle and an error-detection code. A new timeout check runs even without a frame.

This experiment compares 4,096 counts per motor revolution to a 16-bit reference on the same shaft. It uses seven pole pairs, a provisional 5° electrical disagreement limit and 50 µs update intervals. The index starts from a known position. Timings below start one sample before the first fault. These cases exercise [reference software](../../../revb/feedback.py), with possible receiver outputs chosen to test detection. They do not establish how often any particular output occurs.

| Synthetic event | Response in both directions |
|---|---|
| Healthy motion or stationary hold | Reference remained valid through all 16 samples |
| Cable gone, outputs frozen at the previous stationary levels | Indistinguishable from a healthy hold for all 16 samples |
| One or eight false counts followed by rest | No fault. Eight counts represent 0.703° of shaft motion or 4.922° electrical |
| Continuing false motion, missing edges during rotation or channel A stuck low | Disagreement at 450 µs in these traces |
| A and B crossed | Disagreement at 250 µs |
| Both phase inputs change at once, false index, repeated timestamp or corrupt frame | Fault on the first 50 µs sample |
| Separate position data stops | Age exceeds 100 µs at the third poll, 150 µs after the last sample |

The 30 traces include both directions. Injected bad data produces a latched error in 20 traces. Ten remain valid, including six with a missing or misleading signal. The timestamp and error code use a synthetic frame. An actual output encoder measures the joint after gearing. Characterize gear ratio, backlash, shaft twist, drift and update delay before assigning a threshold.

## Added resistors can set idle voltage but cannot prove a cable is present

The [bias study](encoder_inputs.py) estimates the effect of pulling one wire toward 3.3 V and the other toward ground with equal resistors. It sweeps 3.2 and 3.3 V, ±1% terminations and bias resistance, and 4 and 17 kΩ equivalent receiver resistance. TI specifies input resistance with the other pin grounded. The simple equivalent across the pair is a sensitivity assumption. The common-mode response and internal bias remain unmeasured.

| Extra resistance per wire | Lowest modeled idle | Highest estimated sink for opposite 2 V | Highest total idle power, eight pairs |
|---|---:|---:|---:|
| None fitted | 0 mV | 17.34 mA | 0 mW |
| 1 kΩ | 172.9 mV | 20.01 mA | 41.6 mW |
| 820 Ω | 208.4 mV | 20.60 mA | 50.1 mW |
| 680 Ω | 248.0 mV | 21.27 mA | 59.6 mW |
| 470 Ω | 346.7 mV | 23.03 mA | 83.3 mW |

A 680 Ω pair leaves 48 mV in this model. A differential disturbance of about 0.45 mA consumes that margin. The real transmitter would have to drive against this current. A biased steady high still looks like a legal stationary signal. Leave the board unchanged. Check a sensor with periodic integrity information or a separate cable diagnostic. Require independent support if the joint carries weight during a fault.

## What still needs implementation

**The [FPGA fixture](../../../revb/rtl/pair.sv) still accepts an angle and an external feedback-valid signal.** Its location map and decoder model do not demonstrate the complete path. The [follow-on test](../../../ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) must feed the actual sampling logic, verify direction, age and independent motion checks, and time shutdown through the rest of the circuit. Include stopped, slow and reversing shafts, common-cause failures and loss of both references.

Run from `board/rev-b` after the live inventory and module audit.

```sh
python3 -B qualification/encoder_inputs.py
python3 -B qualification/tests_encoder_inputs.py -v
python3 -B ../../revb/feedback.py
```

Under `out/qualification/live`, see `input-paths.csv`, `receiver-cases.csv`, `receiver-trace.csv`, `input-bias.csv` and `receiver.json`. The last file pins board and test hashes. The regression swaps a cable pair in both schematic and board copies, removes a termination, changes an FPGA ball and challenges the reference clock and decoder with invalid data.
