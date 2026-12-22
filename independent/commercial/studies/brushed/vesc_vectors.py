# SPDX-License-Identifier: GPL-3.0-or-later
"""Runs VESC's own encoders to record byte vectors. Function bodies are taken at run time from the pinned
vendor/bldc source and compiled with its buffer.c and crc.c, so the built program is GPL-3.0-or-later.
Stand-ins: comm_can_transmit_eid_replace prints the frame, app_get_configuration gives id 200, and the
mc_interface getters return the constants below. Writes vectors_vesc.json."""
import json, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent; V = HERE.parents[1] / "vendor/bldc"
WANT = "send_buffer set_current set_rpm set_pos conf_current_limits send_status1".split()
MAIN = r"""
#include <stdio.h>
#include <string.h>
#include <stdbool.h>
#include "buffer.h"
#include "crc.h"
enum { CAN_PACKET_SET_CURRENT=1, CAN_PACKET_SET_RPM=3, CAN_PACKET_SET_POS=4, CAN_PACKET_FILL_RX_BUFFER=5, CAN_PACKET_FILL_RX_BUFFER_LONG=6,
 CAN_PACKET_PROCESS_RX_BUFFER=7, CAN_PACKET_PROCESS_SHORT_BUFFER=8, CAN_PACKET_STATUS=9, CAN_PACKET_CONF_CURRENT_LIMITS=21, CAN_PACKET_CONF_STORE_CURRENT_LIMITS=22 };
static struct { uint8_t controller_id; } app = {200};
#define app_get_configuration() (&app)
static float mc_interface_get_rpm(void){return -1234.f;} static float mc_interface_get_tot_current_filtered(void){return 0.38f;}
static float mc_interface_get_duty_cycle_now(void){return -0.125f;}
static void comm_can_transmit_eid_replace(uint32_t id, const uint8_t *d, uint8_t n, bool r, int i){ (void)r;(void)i; printf(" %x:", id); for(int k=0;k<n;k++) printf("%02x", d[k]); }
"""
CALLS = [("current_51A_id23", "comm_can_set_current(23, 51.0f);"), ("current_-0.0123A_id5", "comm_can_set_current(5, -0.0123f);"),
         ("rpm_-1500_id5", "comm_can_set_rpm(5, -1500.f);"), ("pos_90.5deg_id5", "comm_can_set_pos(5, 90.5f);"),
         ("limits_-12.5_12.5_id5", "comm_can_conf_current_limits(5, false, -12.5f, 12.5f);"), ("status1_id5", "comm_can_send_status1(5, true);"),
         ("short_id5", "uint8_t d[5]={50,0,0,128,0}; comm_can_send_buffer(5, d, 5, 0);"),
         ("reply_to_200_from_200", "uint8_t d[64]; int32_t i=0; d[i++]=50; buffer_append_uint32(d,0x181e5,&i); buffer_append_float16(d,31.5f,1e1,&i);"
          "buffer_append_float32(d,2.0f,1e2,&i); buffer_append_float32(d,-1.25f,1e2,&i); buffer_append_float16(d,-0.1f,1e3,&i); buffer_append_float32(d,-2100.f,1e0,&i);"
          "buffer_append_float16(d,24.1f,1e1,&i); d[i++]=5; buffer_append_float32(d,90.5f,1e6,&i); comm_can_send_buffer(200, d, i, 1);")]


def body(src, name):
    m = re.search(rf"^void comm_can_{name}\(.*?^}}", src, re.S | re.M); return m.group(0)


def run():
    src = (V / "comm/comm_can.c").read_text()
    code = MAIN + "\n".join(body(src, n) for n in WANT) + "\nint main(void){" + "".join(f'printf("{n}"); {{ {c} }} puts("");' for n, c in CALLS) + "return 0;}"
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "m.c").write_text(code)
        subprocess.run(["gcc", "-w", "-DNO_STM32", f"-I{V}/util", f"{d}/m.c", str(V / "util/buffer.c"), str(V / "util/crc.c"), "-lm", "-o", f"{d}/m"], check=True)
        out = subprocess.run([f"{d}/m"], capture_output=True, text=True, check=True).stdout
    return {l.split()[0]: [[int(a.split(":")[0], 16), a.split(":")[1]] for a in l.split()[1:]] for l in out.splitlines()}


if __name__ == "__main__":
    r = {"label": "vendor code executed", "commit": "87253a999e5a1b48315ca1260bdeacd83d8dc847", "vectors": run()}
    (HERE / "vectors_vesc.json").write_text(json.dumps(r, indent=1) + "\n"); print(json.dumps(r["vectors"], indent=1))
