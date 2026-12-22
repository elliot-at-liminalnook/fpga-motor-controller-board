// SPDX-License-Identifier: MIT. OUR SIMULATION; level "switch" executes the maker's control source.
// The moteus on the interface in fast.h. The drive model itself is openstack/twin, included and not copied.
// Message layout as interface/regs.py, which was compared byte for byte with the maker's firmware.
#include "../twin/twin.cpp"
#include "fast.h"
namespace {
constexpr double TURN = 2 * M_PI;
int size_of(int k) { return k == 0 ? 1 : k == 4 ? 2 : 4; }
int padded(int n) { for (int x : {0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64}) if (x >= n) return x; return -1; }
float f32(const uint8_t *p) { float f; std::memcpy(&f, p, 4); return f; }
void f32(uint8_t *p, double v) { const float f = (float)v; std::memcpy(p, &f, 4); }

struct Ask { double t; int host, n; struct { int kind, first, count; bool lng; } s[8]; };
struct Node { void *h; int id; double sign, reply_s, act_s, timeout_s; Quick *quick; std::deque<Ask> due; };

int node_advance(void *p, double te, double q, double qd, double *tau) { auto &n = *(Node *)p; double a = n.sign * q, b = n.sign * qd, t; const int bad = tw_advance(&n.h, 1, te, &a, &b, &t); *tau = n.sign * t; return bad; }
// Only what our own host sends is understood. Anything else is refused, as in regs.py.
int node_push(void *p, const fast_frame *f) {
  auto &n = *(Node *)p; if ((int)(f->id & 0x7f) != n.id) return 0; Ask ask{f->t + n.reply_s, (int)(f->id >> 8 & 0x7f), 0, {}}; double w[0x2c]; bool have[0x2c] = {}, any = false; const uint8_t *d = f->data; const int len = f->len; int i = 0;
  auto bad = [](const char *s) { why = s; return -1; };
  while (i < len) { const int k = d[i++]; if (k == 0x50) continue; if ((k & 0xf0) != 0 && (k & 0xf0) != 0x10) return bad("a subframe our host does not send"); int c = k & 3; const bool lng = !c; if (lng) { if (i >= len) return bad("frame ends early"); c = d[i++]; } if (i >= len) return bad("frame ends early");
    const int r = d[i++], z = k & 0xc; if (k & 0x10) { if (z != (r == 1 || r == 0xd ? 12 : 0) || ask.n == 8) return bad("only float32 values and int8 states are answered"); ask.s[ask.n++] = {z, r, c, lng}; continue; }
    for (int x = r; x < r + c; ++x) { if (x >= 0x2c || i + size_of(z) > len || z != (x ? 12 : 0)) return bad("commands must be float32 and complete"); w[x] = z ? f32(d + i) : (int8_t)d[i]; i += size_of(z); have[x] = any = true; } }
  auto get = [&](int r, double v) { return have[r] ? w[r] : v; };
  if (any) { const int m = have[0] ? (int)w[0] : -1; double c[9] = {f->t + n.act_s, (double)m, tw::NaN, 0, 0, 1, 1, 1e9, n.timeout_s};
    if (m == 10) { if (!have[0x20]) return bad("a position command without a position"); if (get(0x28, 0) >= 0 || get(0x29, 0) >= 0) return bad("the drive's own trajectory limits are not modelled; send -1"); double to = get(0x27, 0); if (to == 0) to = .1; if (std::fabs(to - n.timeout_s) < 1e-6) to = n.timeout_s; else if (!n.quick) return bad("level switch fixes the time-out at the start");
      double v[] = {w[0x20] * TURN, get(0x21, 0) * TURN, get(0x22, 0), get(0x23, 1), get(0x24, 1), get(0x25, tw::NaN), to}; std::copy(v, v + 7, c + 2); }
    else if (m) return bad("a mode our host does not send");
    tw_command(n.h, c); }
  if (ask.n && f->id & 0x8000) n.due.push_back(ask);
  return 0; }
int node_pop(void *p, double now, fast_frame *o) {
  auto &n = *(Node *)p; if (n.due.empty() || n.due.front().t > now + 1e-12) return 0; const Ask a = n.due.front(); n.due.pop_front(); double r[8]; tw_report(n.h, r);
  double v[16] = {r[0], r[2] / TURN, r[3] / TURN, r[4], r[5]}; v[0xc] = 1; v[0xd] = r[6]; v[0xe] = r[7]; v[0xf] = r[1]; int k = 0;
  for (int i = 0; i < a.n; ++i) { auto &s = a.s[i]; if (s.lng) { o->data[k++] = 0x20 | s.kind; o->data[k++] = s.count; } else o->data[k++] = 0x20 | s.kind | s.count; o->data[k++] = s.first; for (int x = s.first; x < s.first + s.count; ++x) { if (s.kind) f32(o->data + k, v[x]), k += 4; else o->data[k++] = (uint8_t)(int8_t)v[x]; } }
  o->len = padded(k); while (k < o->len) o->data[k++] = 0x50; o->t = a.t; o->id = n.id << 8 | a.host; return 1; }
int node_fault(void *p, int kind, int on, double v) { auto &n = *(Node *)p; if (tw_fault(n.h, kind, on, v)) { why = "this drive model cannot do that fault"; return -1; } return 0; }
void node_truth(void *p, double *o) { auto &n = *(Node *)p; tw_truth(n.h, o); o[4] *= n.sign; }
// The short model keeps a private supply: source Vs, wire Rs, capacitor Cb. A shared supply replaces the source and corrects the capacitor.
int node_power(void *p, fast_power *o) { auto &n = *(Node *)p; if (!n.quick) return -1; auto &s = n.quick->s; *o = {s.Rs, s.Cb, s.sb}; return 0; }
int node_set_power(void *p, double rail, double cap) { auto &n = *(Node *)p; if (!n.quick) return -1; auto &s = n.quick->s; s.vdt *= rail / s.Vs; s.Vs = rail; s.vb = cap; return 0; }      // the model divides its dead-time loss by Vs, so the loss is scaled along

// Host side. The maker's own Python library writes one example of each message at the start; here only the numbers in it change.
struct Words { int id, port; fast_frame move[4], stop[4], ask[4]; int at[4][7]; };
int words_command(void *p, int tag, const fast_command *c, fast_frame *o) { auto &w = *(Words *)p; *o = w.move[tag]; const double v[7] = {c->pos / TURN, c->vel / TURN, c->ff, c->kp_scale, c->kd_scale, c->max_torque, c->timeout_s}; for (int i = 0; i < 7; ++i) f32(o->data + w.at[tag][i], v[i]); return 0; }
int words_stop(void *p, int tag, fast_frame *o) { *o = ((Words *)p)->stop[tag]; return 0; }
int words_ask(void *p, int tag, fast_frame *o) { *o = ((Words *)p)->ask[tag]; return 0; }
int words_read(void *, const fast_frame *f, fast_state *o) {
  double v[16]; std::fill(v, v + 16, tw::NaN); bool have[16] = {}; int i = 0; const uint8_t *d = f->data;
  while (i < f->len) { const int k = d[i++]; if (k == 0x50) continue; if ((k & 0xf0) != 0x20) return -1; int c = k & 3; const int z = k & 0xc; if (!c) { if (i >= f->len) return -1; c = d[i++]; } if (i >= f->len) return -1; const int r = d[i++];
    for (int x = r; x < r + c; ++x) { if (x > 15 || i + size_of(z) > f->len || (z && z != 12)) return -1; v[x] = z ? f32(d + i) : (int8_t)d[i]; have[x] = true; i += size_of(z); } }
  if (!have[0]) return -1;
  static const int kind[] = {FAST_ENCODER, FAST_DRIVER, FAST_VOLTAGE, FAST_ENCODER, FAST_CONFIG, FAST_DRIVER, FAST_OVERTEMP, FAST_MOTION, FAST_VOLTAGE, FAST_CONFIG, FAST_ENCODER, FAST_ENCODER, FAST_DRIVER, FAST_CONFIG, FAST_DRIVER, FAST_CONFIG, FAST_CONFIG, FAST_MOTION, FAST_MOTION, FAST_OVERTEMP, FAST_OVERTEMP};      // 32 to 52, interface/drive.py
  auto fin = [](double x) { return std::isfinite(x) ? x : tw::NaN; }; const int m = (int)v[0], code = have[15] ? (int)v[15] : 0;
  *o = {fin(v[1] * TURN), fin(v[2] * TURN), fin(v[3]), fin(v[4]), fin(v[13]), fin(v[14]), m, code, m == 11 ? FAST_TIMEOUT : m == 1 ? (code >= 32 && code <= 52 ? kind[code - 32] : FAST_UNKNOWN) : FAST_OK, m == 10 ? FAST_RUNNING : m == 0 ? FAST_OFF : FAST_OTHER, have[0xb] + 2 * have[0xc]}; return 0; }
} // namespace
extern "C" {
void fm_drive(void *handle, int id, double sign, double reply_s, double act_s, double timeout_s, fast_drive *o) { auto *n = new Node{handle, id, sign, reply_s, act_s, timeout_s, dynamic_cast<Quick *>((Drive *)handle), {}}; *o = {n, node_advance, node_push, node_pop, node_fault, node_truth, node_power, node_set_power}; }
void fm_drive_free(fast_drive *d) { delete (Node *)d->self; }
// frames: move, stop, ask for each of the 4 tags; at: where the seven numbers sit in move
void fm_codec(const fast_frame *frames, const int32_t *at, fast_codec *o) { auto *w = new Words{}; for (int t = 0; t < 4; ++t) { w->move[t] = frames[3 * t]; w->stop[t] = frames[3 * t + 1]; w->ask[t] = frames[3 * t + 2]; std::copy(at + 7 * t, at + 7 * t + 7, w->at[t]); } *o = {w, 4, words_command, words_stop, words_ask, words_read}; }
void fm_codec_free(fast_codec *c) { delete (Words *)c->self; }
}
