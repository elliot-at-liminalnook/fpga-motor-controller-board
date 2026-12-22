/* SPDX-License-Identifier: GPL-3.0-or-later
 * Functions the compiled vendor files call that live in modules we do NOT compile.
 * Every one is listed in README.md. None touches motor control. */
#include "ch.h"
#include "hal.h"
#include "stm32f4xx_conf.h"
#include "hw.h"
#include "conf_general.h"
#include "app.h"
#include "bms.h"
#include "commands.h"
#include "comm_can.h"
#include "ledpwm.h"
#include "main.h"
#include "terminal.h"
#include "servo_dec.h"
#include "pwm_servo.h"
#include "eeprom.h"
#include "mcpwm.h"
#include "confgenerator.h"
#include "utils_math.h"
#include "stubs.h"
#include <stdarg.h>
#include <stdio.h>
#include <string.h>

int stub_verbose;
CrashInfo crash_info;
mc_fault_code stub_last_fault; int stub_fault_count; double stub_fault_value;

/* comm/commands.c: text output only when asked for */
int commands_printf(const char *f, ...) {
  if (!stub_verbose) return 0;
  va_list a; va_start(a, f); int n = vprintf(f, a); va_end(a); puts(""); fflush(stdout); return n;
}
void commands_init_plot(const char *x, const char *y) { (void)x; (void)y; }
void commands_plot_add_graph(const char *n) { (void)n; }
void commands_plot_set_graph(int g) { (void)g; }
void commands_send_plot_points(float x, float y) { (void)x; (void)y; }
void commands_send_appconf(COMM_PACKET_ID p, app_configuration *a, void (*r)(unsigned char *, unsigned int)) { (void)p; (void)a; (void)r; }
void commands_send_mcconf(COMM_PACKET_ID p, mc_configuration *m, void (*r)(unsigned char *, unsigned int)) { (void)p; (void)m; (void)r; }

/* applications/app.c: default application config, no input application running */
static app_configuration appconf;
void stub_app_defaults(void) { confgenerator_set_defaults_appconf(&appconf); }
const app_configuration *app_get_configuration(void) { return &appconf; }
void app_set_configuration(app_configuration *c) { if (c != &appconf) appconf = *c; }
unsigned short app_calc_crc(app_configuration *c) { (void)c; return 0; }

/* bms.c: no battery management system on the bus */
void bms_init(bms_config *c) { (void)c; }
void bms_update_limits(float *a, float *b, float c, float d, bms_config *e) { (void)a; (void)b; (void)c; (void)d; (void)e; }

/* comm/comm_can.c: this controller is alone on the bus */
void comm_can_conf_current_limits_in(uint8_t id, bool s, float a, float b) { (void)id; (void)s; (void)a; (void)b; }
void comm_can_conf_foc_erpms(uint8_t id, bool s, float a, float b) { (void)id; (void)s; (void)a; (void)b; }
int comm_can_detect_all_foc_res(unsigned int i) { (void)i; return 0; }
void comm_can_detect_all_foc_res_clear(void) {}
int comm_can_detect_all_foc_res_size(void) { return 0; }
void comm_can_detect_apply_all_foc(uint8_t id, bool s, float p) { (void)id; (void)s; (void)p; }
can_status_msg *comm_can_get_status_msg_index(int i) { static can_status_msg m; (void)i; m.id = -1; return &m; }
can_status_msg_2 *comm_can_get_status_msg_2_index(int i) { static can_status_msg_2 m; (void)i; m.id = -1; return &m; }
can_status_msg_3 *comm_can_get_status_msg_3_index(int i) { static can_status_msg_3 m; (void)i; m.id = -1; return &m; }
can_status_msg_4 *comm_can_get_status_msg_4_index(int i) { static can_status_msg_4 m; (void)i; m.id = -1; return &m; }
bool comm_can_ping(uint8_t id, HW_TYPE *t) { (void)id; (void)t; return false; }

void ledpwm_update_pwm(void) {}                     /* driver/ledpwm.c */
void servodec_stop(void) {}                         /* driver/servo_dec.c */
void pwm_servo_stop(void) {}                        /* driver/pwm_servo.c */
void terminal_add_fault_data(fault_data *d) {       /* terminal.c: fault log */
  if (d->fault == FAULT_CODE_FLASH_CORRUPTION_MC_CFG) return;  /* empty EEPROM at first boot */
  stub_last_fault = d->fault; stub_fault_count++;
}
void terminal_register_command_callback(const char *c, const char *h, const char *n, void (*f)(int, const char **)) { (void)c; (void)h; (void)n; (void)f; }

/* driver/eeprom.c: emulated EEPROM in RAM, empty at start */
static uint16_t ee_v[65536]; static uint8_t ee_ok[65536];
uint16_t EE_Init(void) { return FLASH_COMPLETE; }
uint16_t EE_ReadVariable(uint16_t a, uint16_t *d) { if (!ee_ok[a]) return 1; *d = ee_v[a]; return 0; }
uint16_t EE_WriteVariable(uint16_t a, uint16_t d) { ee_v[a] = d; ee_ok[a] = 1; return FLASH_COMPLETE; }

/* The HW limit clamp VESC applies to every received configuration, extracted
 * verbatim from comm/commands.c by build.sh. */
#include "hw_limits_extract.inc"

/* defined next to the terminal/LispBM code we leave out */
foc_profile g_foc_profile;
/* irq_handlers.c only wires interrupt lines (encoder pins, supply dip detector);
 * port/adapter call the two motor interrupts directly. */
void irq_handlers_init(void) {}
