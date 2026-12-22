/* SimpleFOC (Arduino-FOC 2.4.0, unmodified library sources) torque loop for N motors. SPDX-License-Identifier: MIT
 * Sensor, driver and current readings are memory reads: no bus or converter waiting is included. */
#include "BLDCMotor.h"
#include "common/base_classes/CurrentSense.h"
static uint32_t us; unsigned long micros() { return us; } void delay(unsigned long) {} void delayMicroseconds(unsigned int) {} Print Serial;
struct Sens : Sensor { uint16_t raw = 0; float getSensorAngle() override { return raw * (6.2831853f / 65536.f); } };
struct Drv : BLDCDriver { volatile uint32_t c[3]; int init() override { initialized = true; return 1; } void enable() override {} void disable() override {}
  void setPwm(float a, float b, float v) override { float k = 4250.f / voltage_power_supply; c[0] = uint32_t(a * k); c[1] = uint32_t(b * k); c[2] = uint32_t(v * k); }
  void setPhaseState(PhaseState, PhaseState, PhaseState) override {} };
struct Cur : CurrentSense { volatile uint16_t adc[3] = {2100, 2010, 2034}; int init() override { initialized = true; return 1; }
  PhaseCurrent_s getPhaseCurrents() override { PhaseCurrent_s p; p.a = (int(adc[0]) - 2048) * .0024f; p.b = (int(adc[1]) - 2048) * .0024f; p.c = (int(adc[2]) - 2048) * .0024f; return p; } };
constexpr int M = 8; static Sens sens[M]; static Drv drv[M]; static Cur cur[M]; alignas(8) static char mem[M][sizeof(BLDCMotor)]; static BLDCMotor* mot[M];
void sfoc_init() { for (int k = 0; k < M; ++k) { drv[k].voltage_power_supply = 12; drv[k].voltage_limit = 12; drv[k].init(); cur[k].init();
  mot[k] = new (mem[k]) BLDCMotor(7, .5f, 400.f, 1e-4f, 1e-4f); auto& m = *mot[k]; m.linkSensor(&sens[k]); m.linkDriver(&drv[k]); m.linkCurrentSense(&cur[k]);
  m.foc_modulation = FOCModulationType::SpaceVectorPWM; m.torque_controller = TorqueControlType::foc_current; m.controller = MotionControlType::torque;
  m.voltage_limit = 6; m.current_limit = 2; m.enabled = 1; m.motor_status = FOCMotorStatus::motor_ready; m.zero_electric_angle = .3f; m.sensor_direction = Direction::CW; } }
void sfoc_run(int n) { us += 50; for (int k = 0; k < n; ++k) { sens[k].raw += 40; mot[k]->loopFOC(); mot[k]->move(.5f); } }
