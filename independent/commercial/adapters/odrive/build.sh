#!/bin/sh
# Build libodrive.so from the pinned, unmodified vendor tree. Run through bin/light.
# usage: build.sh [voltage 56|24]
set -eu
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../.." && pwd); fw=$root/vendor/ODrive/Firmware; v=${1:-56}
b=$root/build/odrive; o=$b/obj$v; mkdir -p "$o" "$b/gen/autogen"
test "$(git -C "$root/vendor/ODrive" rev-parse HEAD)" = 3a2e4dd1bfbda9e4c534d5c7d8428a99c361e783
if [ ! -s "$b/gen/autogen/interfaces.hpp" ]; then "$here/generate.sh"; fi
hal=$fw/ThirdParty/STM32F4xx_HAL_Driver
inc="-I$here/shim -I$b/gen -I$fw -I$fw/MotorControl -I$fw/Board/v3 -I$fw/Board/v3/Inc -I$fw/fibre-cpp/include -I$hal/Inc \
 -I$fw/ThirdParty/CMSIS/Include -I$fw/ThirdParty/CMSIS/Device/ST/STM32F4xx/Include -I$fw/ThirdParty/STM32_USB_Device_Library/Core/Inc -I$fw/ThirdParty/STM32_USB_Device_Library/Class/CDC/Inc"
def="-DSTM32F405xx -DHW_VERSION_MAJOR=3 -DHW_VERSION_MINOR=6 -DHW_VERSION_VOLTAGE=$v -DUSE_HAL_DRIVER -DARM_MATH_CM4 -D__FPU_PRESENT=1 -DFIBRE_ENABLE_SERVER -D__weak=__attribute__((weak)) -D__packed=__attribute__((__packed__))"
# vendor uses -O2 (Tupfile.lua:397); no fast-math; contraction off so results do not depend on the PC's FMA
f="-O2 -g1 -fPIC -ffp-contract=off -fno-strict-aliasing -w -include $here/shim/prelude.h"
cxx() { src=$1; shift; g++ -std=gnu++17 -fpermissive $f $def $inc "$@" -c "$src" -o "$o/$(basename "$src").o"; }
cc() { src=$1; shift; gcc -std=gnu99 $f $def $inc "$@" -c "$src" -o "$o/$(basename "$src").o"; }
for s in acim_estimator axis controller encoder endstop foc low_level mechanical_brake motor open_loop_controller oscilloscope pwm_input sensorless_estimator thermistor trapTraj; do cxx "$fw/MotorControl/$s.cpp"; done
cxx "$fw/MotorControl/utils.cpp" -Dmicros=vendor_micros -Ddelay_us=vendor_delay_us
cxx "$fw/MotorControl/main.cpp" -Dmain=odrive_main -include "$here/shim/cpsid.h"
cxx "$fw/communication/can/can_simple.cpp"; cxx "$fw/communication/can/odrive_can.cpp"
cxx "$fw/Drivers/DRV8301/drv8301.cpp"; cxx "$fw/Drivers/STM32/stm32_gpio.cpp"; cxx "$fw/Drivers/STM32/stm32_spi_arbiter.cpp"; cxx "$fw/Board/v3/board.cpp"
cc "$fw/MotorControl/arm_cos_f32.c"; cc "$fw/MotorControl/arm_sin_f32.c"
cc "$fw/Board/v3/Src/tim.c"; cc "$fw/Board/v3/Src/adc.c"; cc "$hal/Src/stm32f4xx_hal_tim.c"; cc "$hal/Src/stm32f4xx_hal_tim_ex.c"
for s in shim/shim_rtos shim/shim_hal adapter; do cxx "$here/$s.cpp" -I"$root/bench"; done
cc "$b/gen/sintable.c"
g++ -shared -Wl,-Bsymbolic -Wl,--no-undefined -o "$b/libodrive$v.so" "$o"/*.o -lm
echo "$b/libodrive$v.so"
