#!/bin/sh
# Build libsimplefoc.so from the pinned, unmodified library. Run through bin/light.
set -eu
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../.." && pwd); v=$root/vendor/Arduino-FOC; o=$root/build/simplefoc; mkdir -p "$o"
test "$(git -C "$v" rev-parse HEAD)" = b3d8f3931342ae68a980d0140e24b9048eba098b
s=$v/src
g++ -std=gnu++17 -O2 -g1 -fPIC -fno-lifetime-dse -ffp-contract=off -w -shared -Wl,-Bsymbolic -Wl,--no-undefined -I"$here/shim" -I"$s" -I"$root/bench" -o "$o/libsimplefoc.so" \
  "$here/adapter.cpp" "$s/BLDCMotor.cpp" "$s/common/base_classes/FOCMotor.cpp" "$s/common/base_classes/CurrentSense.cpp" "$s/common/base_classes/Sensor.cpp" \
  "$s/common/foc_utils.cpp" "$s/common/pid.cpp" "$s/common/lowpass_filter.cpp" "$s/common/time_utils.cpp" "$s/current_sense/LowsideCurrentSense.cpp" \
  "$s/drivers/BLDCDriver6PWM.cpp" "$s/sensors/MagneticSensorSPI.cpp" "$s/communication/SimpleFOCDebug.cpp"
echo "$o/libsimplefoc.so"
