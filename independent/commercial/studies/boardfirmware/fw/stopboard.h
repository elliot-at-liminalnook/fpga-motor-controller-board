/* The watching stop board's program: everything it decides. SPDX-License-Identifier: MIT
 * One step every 0.5 ms. No heap, no interrupts, no recursion, no loop without a fixed bound. It gets RAW readings: timer captures, converter counts, bus frames.
 * The same file is compiled for the virtual joint (gcc), for the board's processor (arm-none-eabi-gcc) and for the searches (search.c, prove.py). OUR DESIGN, never run on hardware. */
#ifndef STOPBOARD_H
#define STOPBOARD_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
#define SB_JOINTS 4
#define SB_FRAMES 12                         /* most frames one step looks at. More than that in 0.5 ms: the rest is counted as lost */
#define SB_RING 16
#define SB_ADC 4095u
/* What a joint is allowed to do. Any two codes differ in at least 12 bits, so no flipped bit turns one into another. A stop only ever moves DOWN this list. */
#define S_OFF     0x3c5a96f0u                /* after power-up. Brake closed, drive held in reset */
#define S_READY   0x5a3cf096u                /* drive may run, brake closed */
#define S_OPENING 0x96f03c5au                /* brake ordered open, health pulses not trusted yet */
#define S_RUN     0xf0965a3cu
#define S_BRAKED  0xa5c30f69u                /* brake ordered closed, drive still holds the load */
#define S_LIMP    0xc3a5690fu                /* stop wire open: drive lets go, keeps its turn count */
#define S_RESET   0x0f69a5c3u                /* drive held in reset */
#define B_OFF     0x695ac30fu                /* the supply branch */
#define B_CHARGE  0xb42d871eu                /* through the resistor */
#define B_ON      0x2db41e87u
#define B_CUT     0x871eb42du
#define B_DROP    0x1e872db4u                /* main contactor told to open. Only a power cycle ends it */
enum { W_OK, W_TRACK, W_FAST, W_OVER, W_CROSS, W_SILENT, W_DRIVE, W_VOLTS, W_AMPS, W_SENSOR, W_LIMIT, W_HOST,          /* the motion watcher's reasons, numbered as in studies/watcher/watcher.h */
       W_HEALTH, W_NEVER, W_GONE, W_ANGLE, W_LEAD, W_LOGIC, W_SHORT, W_HOT, W_NOCOIL, W_RAIL, W_LOST, W_MUTE, W_CLAMP, W_IGNORES, W_DRIFT, W_ASKED, W_LATCH, W_CUT, W_MEMORY, W_BLIND, W_TIME, W_NWHY };
enum { K_NONE, K_HOLD, K_GRIP, K_NOW };
enum { SAYS_NOTHING, SAYS_RUNNING, SAYS_STOPPED, SAYS_FAULT };
enum { COIL_OK, COIL_NONE, COIL_HOT, COIL_SHORT };
enum { PIN_RUN = 1, PIN_D1 = 2, PIN_D2 = 4, PIN_LOOP = 8, PIN_CLAMP = 16, PIN_NO = 32, PIN_NC = 64 };            /* readback pins, active high after the pin layer: run latch, both delays, stop button loop closed, clamp gate, and the two contacts of the start button: NO is high while it is pressed, NC while it is not */

typedef struct {                             /* in flash, checked all the time. Times in steps of 0.5 ms unless the name says otherwise */
  float track, fast, over, cross, volts, amps, ratio[SB_JOINTS], r_ohm[SB_JOINTS];                                      /* rad, rad/s, V, A; gear ratio; winding and lead */
  float clamp_on_v, clamp_extra_a, ratio_low, ratio_high, hot_a, short_a;
  uint32_t lapse_us, bus_us;                 /* health pulses missing this long; a frame's time on the wire */
  uint16_t joints, own_id, drive_id[SB_JOINTS], charge, settle, full;                                                   /* bus number of the board and of each drive; precharge; steps until the coil current is judged; steps of full coil voltage */
} sb_cfg;

typedef struct { uint32_t id, us; uint8_t len, d[64]; } sb_frame;                    /* us: the 1 MHz counter when it arrived */
typedef struct { uint32_t edge_us; uint16_t edge_new, ang_new, ang_period, ang_high, brake, reset, logic; } sb_raw_joint;       /* edge: last change on the health wire. ang: one pulse of the angle chip, timer counts */
typedef struct {
  uint32_t now_us; uint16_t branch, amps, v24, v12; uint8_t pins, n, lost, spare;    /* n: frames */
  sb_raw_joint j[SB_JOINTS]; sb_frame f[SB_FRAMES];
} sb_raw;
typedef struct {
  uint8_t brake_hi[SB_JOINTS], brake_lo[SB_JOINTS], reset[SB_JOINTS], permit[SB_JOINTS], stop_ok[SB_JOINTS];           /* brake_hi: 0 off, 1 one third of the time, 2 all the time */
  uint8_t alive, start, precharge, branch, drop, answer; uint32_t say[2];              /* alive: level of the pin that feeds the alive timer. answer: send say[] */
} sb_out;

/* What the readings mean, one step's worth. The two decide functions see nothing else, so that every combination can be tried. */
typedef struct { uint8_t pulses, pulse_now, angle, turning, says, reset_high, reset_odd, logic_odd, coil, watch, why, pull, drift, open_ask, warm; } sb_fact;
typedef struct { uint8_t run, d1, loop, live, flow, on, go, cutting, clamp, rail, start_ask, stop_ask, sound, full, no, nc; } sb_bfact;                  /* live: branch has voltage; flow: it still gets current from the battery. sound: limits undamaged */
typedef struct { uint32_t stage, guard; uint16_t n_health, n_silent, n_closed, n_reset, n_good, n_open; uint8_t ran, kind, why, cut; } sb_dj;
typedef struct { uint32_t stage, guard; uint16_t n_press, n_ack, n_step; uint8_t ack, keep, go, cutting; } sb_db;

typedef struct {                             /* the motion watcher: studies/watcher/watcher.c for one joint, with whole-number ages and no unbounded loop */
  float ang, raw, ref, ref_v, vel, tau, rep_pos, cmd_pos, cmd_vel, rest, ring[SB_RING], power; uint32_t rep_us, steps, t_vel[6]; float a_vel[6];
  uint16_t ref_age, stop_age, reset_age, warm, ask_age, rep_age, ang_age, poll_age; uint8_t have, ref_ok, bad, n_track, n_fast, n_over, n_cross, n_volts, n_amps, miss, kind, why, armed, cmd_new, rep_new, zero_ok, n_ang, rep_mode, rep_fault, drifting, rested, pulled, counted; int32_t turns;
} sb_watch;
typedef struct {
  const sb_cfg *c; sb_dj d[SB_JOINTS]; sb_db g; sb_watch w[SB_JOINTS]; uint8_t old_edge[SB_JOINTS], open_ask[SB_JOINTS], half, start_ask, stop_ask, sound, alive, poll, other_new; uint16_t n_extra, n_short, crc_at, bad_frames; uint32_t crc, crc_run, crc_last, nonce; float volts, amps, other_a; uint16_t other_age, spare;
} sb;

void sb_init(sb *s, const sb_cfg *c);
void sb_step(sb *s, const sb_raw *in, sb_out *out);
uint32_t sb_crc(uint32_t c, const uint8_t *p, uint32_t n);
void sb_joint(sb_dj *d, const sb_fact *f, const sb_bfact *b);
void sb_branch(sb_db *g, const sb_bfact *b, uint8_t idle, uint8_t cut);
void sb_wires(const sb_dj *d, sb_out *o, uint32_t i, uint16_t full);
extern const sb_cfg sb_default;
/* orders to the board itself: 8 bytes, the first four and the last four must be each other's inverse */
#define SB_START 0x5354a11fu
#define SB_OPEN  0x4f50e200u                 /* + one bit a joint, bits 0 to 3 */
#define SB_STOP  0x504c3300u
#define SB_ASK   0x51000000u                 /* + a 24 bit number. The answer is that number times 0x9e3779b1, xor the checksum of the limits, then the stages */
#ifdef __cplusplus
}
#endif
#endif
