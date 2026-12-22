// SPDX-License-Identifier: MIT (the controller it loads keeps its own licence)
// Current-sensor front end between the bench and a controller. It belongs to the simulated BOARD, not to the controller.
// The bench hands over fine (20-bit) noiseless codes; this file adds each kind of noise, rounds to 12 bits like the
// real converter, and, for moteus, adds up conversions the way the STM32G4 oversampler does (RM0440 21.4.29).
// Kinds of noise, all in 12-bit codes RMS per phase:
//   adc   new for every conversion            amp   amplifier noise that needs `tau` seconds to change
//   cyc   one value per switching cycle       lf    1/f: this much in every factor of ten of frequency, `dec` of them from 1 Hz
#include <dlfcn.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <map>
#include <string>
#include "../../bench/bm_ext.h"
#ifndef INNER
#error "define INNER"
#endif
static const bm_api *in = nullptr; static const bm_ext *ix = nullptr; static bm_board B; static bm_ext X; static void *h = nullptr;
static std::map<std::string, double> q{{"n", 1}, {"dt", 0}, {"first", 0}, {"adc", 0}, {"amp", 0}, {"tau", 1e-9}, {"cyc", 0}, {"percyc", 1}, {"lf", 0}, {"dec", 0}, {"tone", 0}, {"tone_hz", 40}, {"inl", 0}, {"inlk", 5}, {"seed", 1}, {"max_duty", 0}, {"calcyc", 256}};
static int32_t buf[BM_EXT_MAX][3]; static int32_t word[3]; static double amp[3], cyc[3], lf[3][8], ev; static long tick; static int left;
static uint64_t rs = 1; static double u01() { uint64_t x = (rs += 0x9e3779b97f4a7c15ULL); x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL; x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return ((x ^ (x >> 31)) >> 11) * 0x1p-53; }
static double g() { return std::sqrt(-2 * std::log(1 - u01())) * std::cos(6.283185307179586 * u01()); }
static void load() { if (in) return; h = dlopen(INNER, RTLD_NOW | RTLD_LOCAL); in = ((const bm_api *(*)())dlsym(h, "bm_get_api"))(); if (auto f = (const bm_ext *(*)())dlsym(h, "bm_get_ext")) ix = f(); }
static void board(bm_board *b) { in->board(b); if (!ix) { b->sample_offset_s = q["first"] + (q["n"] - 1) * q["dt"]; if (q["max_duty"] > 0) b->max_duty = std::min(b->max_duty, q["max_duty"]); } b->adc_bits = 20; }
static double inl(double u, int l) { return q["inl"] * std::sin(6.283185307179586 * q["inlk"] * u / 4096 + 1.3 * l); }
static double slow(int l) { double s = 0; for (int k = 0; k < int(q["dec"]); ++k) s += lf[l][k]; return s + q["tone"] * std::sqrt(2.) * std::sin(6.283185307179586 * q["tone_hz"] * tick * ev + 2.1 * l); }
static int init(const bm_board *b, const bm_config *c) {
  B = *b; B.adc_bits = 12; bm_config C = *c; rs = uint64_t(q["seed"]) * 2654435761u + 99; tick = 0; left = 0; ev = b->control_halves * .5 / b->pwm_hz;
  for (int l = 0; l < 3; ++l) { amp[l] = q["amp"] * g(); cyc[l] = 0; for (int k = 0; k < 8; ++k) lf[l][k] = q["lf"] * g();
    // a zero learned by averaging `calcyc` switching cycles just before the run: it keeps the slow noise of that moment
    const double u = c->adc_offset_code[l] / 256.; C.adc_offset_code[l] = u + inl(u, l) + slow(l) + q["cyc"] / std::sqrt(q["calcyc"]) * g(); }
  return in->init(&B, &C); }
static void samples(const int32_t (*z)[3], int n) {
  const double keep = std::exp(-X.spacing_s / q["tau"]), fresh = std::sqrt(1 - keep * keep); int64_t sum[3] = {0, 0, 0}; ++tick;
  for (int l = 0; l < 3; ++l) { double f = 3.; for (int k = 0; k < int(q["dec"]); ++k, f *= 10) { const double a = std::exp(-6.283185307179586 * f * ev); lf[l][k] = a * lf[l][k] + std::sqrt(1 - a * a) * q["lf"] * g(); } if (!ix) amp[l] = q["amp"] * g(); }
  if (!ix) left = 0;   // moteus: one group per switching cycle
  for (int j = 0; j < n; ++j) { if (left-- <= 0) { for (double &v : cyc) v = q["cyc"] * g(); left = ix ? int(q["percyc"]) - 1 : 1 << 20; }
    for (int l = 0; l < 3; ++l) { amp[l] = keep * amp[l] + fresh * q["amp"] * g(); const double u = z[j][l] / 256.;
      buf[j][l] = int32_t(std::clamp(std::floor(u + inl(u, l) + amp[l] + cyc[l] + slow(l) + q["adc"] * g() + .5), 0., 4095.)); sum[l] += buf[j][l]; } }
  if (ix) ix->samples(buf, n); else for (int l = 0; l < 3; ++l) word[l] = int32_t(n > 16 ? (sum[l] + 1) >> 1 : sum[l]); }   // 32 conversions: one shift, rounded
static int step(const bm_obs *o, bm_out *u) { bm_obs p = *o; for (int l = 0; l < 3; ++l) p.adc_i[l] = ix ? buf[X.n_samples - 1][l] : word[l]; p.adc_vbus = int32_t(std::clamp(std::floor(p.adc_vbus / 256. + .5), 0., 4095.)); return in->step(&p, u); }
static int option(const char *k, double v) { if (!std::strncmp(k, "q_", 2)) { auto i = q.find(k + 2); if (i == q.end()) return -1; i->second = v; return 0; } return in->set_option ? in->set_option(k, v) : -1; }
static bm_api A;
extern "C" const bm_api *bm_get_api(void) { load(); A = *in; A.board = board; A.init = init; A.step = step; A.set_option = option; return &A; }
extern "C" const bm_ext *bm_get_ext(void) { load(); X = {BM_ABI, ix ? ix->n_samples : int(q["n"]), ix ? ix->spacing_s : std::max(1e-9, q["dt"]), samples}; return &X; }
