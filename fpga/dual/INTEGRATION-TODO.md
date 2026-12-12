# Rev A control integration and outstanding tests

**Release hold.** Use the [review status](../../board/STATUS.md#checks-2026-12-12),
the [host protocol](../../host/README.md) and logs for the exact board
revision. An FPGA build checks neither the installed module nor the
mechanical system.

## Implemented in the two-channel design

- [Stop guard and trip proof](rtl/dual_top.v) require the combined
  SYS_OK high, low, high sequence and separate clear requests in OFF.
  [Pin constraints](make_cst.py) specify pull-down on SYS_OK. Exercise
  the real stop circuit because the FPGA cannot identify the source of
  a low level. Verify startup, short interruptions and restart under load.
- [Driver programming](DRV8353.md) shares serial pins with the ADC.
  Test first configuration, aborted writes, independent trip, physical
  enable and output shutdown even with no FPGA clock. A parameter
  outside the 8-bit interlock range now fails elaboration.
- Register 32 requests up to 60 A through the host. The [thermal cap](../../board/dual/COOLING.md)
  is normally 30 A with a provisional 0.24 s boost and 58 s recovery.
  Monitor both thermistors and read register 37 for the applied limit.
  The [shared pack limits](../../board/dual/BATTERY.md) can further
  restrict torque. Zero charge allowance cannot prevent rectification.
- [Speed guard](rtl/channel_core.v) inhibits accelerating demand using
  encoder speed and electrical angle and feed-forward limits. Commission
  the speed ceiling in register 38. Verify register 39, signs, calibration,
  missed counts and overspeed in both directions. Independently bound
  back-driven speed and open-circuit voltage.
- [Link policy](../../host/README.md#when-the-host-stops-sending-heartbeats)
  is per axis. Test brake and hold through watchdog and power faults.
  A plausible frozen encoder reading can defeat position supervision.
  Provide independent support for gravity loads.

## Still open

1. Characterize short gate commands and switching delay across temperature,
   supply and device lots. Repeat [braking tests](../../sim/21_faults/README.md)
   after any PWM change. Keep stop and fault inhibition immediate.
2. The sampling delay is 126 clocks for either current filter. Validate
   the [slow filter](../../sim/03_switchable_filter/DUAL.md) and alternate
   delay across speed, channel skew and the real switching edges before
   using it for control. The lag register currently holds only 8 bits.
3. Validate the current-sum threshold, ADC offset and calibration, gain
   error, thermistor conversion, current ripple and inductance identification
   on [tolerance cases](../../sim/22_tolerances/run.py) and hardware.
   A 60 A command does not guarantee trip margin on a low-inductance motor.
4. Repeat the [fault suite](../../sim/21_faults/run.py), including restart
   while moving and a lead opening during braking. Measure actual speed,
   stopping distance and driver and switch stress. Follow the
   [bench holds](../../board/dual/BRINGUP.md).
