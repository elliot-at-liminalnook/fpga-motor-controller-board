// What the robot does to one drive from outside, for the host build. Included by the generated host.cc inside its globals. SPDX-License-Identifier: Apache-2.0
#pragma once
namespace {
struct JointDoor { bool stop_open = false, main_stuck = false, wrong = false, pins_free = true; double permit_ms = 0, share = 0; uint32_t number = 0; int reads = -1; long changes = 0; double worst_v = 0, worst_a = 0; } joint;      // worst: nearest a healthy run came to each voltage-rule limit, 1 = tripped
constexpr uint32_t kStopBit = 1u << 15, kHealthBit = 1u << 3;      // PA15 and PB3: studies/faultwire/patches/0002, Find()
void joint_pins() {
  auto &a = moteus_shim::gpio[0], &b = moteus_shim::gpio[1]; a.IDR = joint.stop_open ? a.IDR | kStopBit : a.IDR & ~kStopBit;
  const uint32_t w = b.BSRR; if (((b.MODER >> 6) & 3) == 1 && (w & (kHealthBit | kHealthBit << 16))) { b.ODR = w & kHealthBit ? b.ODR | kHealthBit : b.ODR & ~kHealthBit; ++joint.changes; } }
void joint_output(const bm_obs* o, bm_out* out);
}
