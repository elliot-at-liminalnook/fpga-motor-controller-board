// SPDX-License-Identifier: MIT
// Minimal JSON reader. Every key a case supplies must be consumed, so a
// misspelled key is an error and never a silently ignored setting.
#pragma once
#include <cctype>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
struct J {
  enum T { NUL, BOOL, NUM, STR, ARR, OBJ } type = NUL;
  double n = 0; std::string s; std::vector<J> a;
  std::vector<std::pair<std::string, J>> o; mutable bool used = false;
  static J parse(const std::string &t) {
    size_t p = 0; J r = val(t, p); ws(t, p);
    if (p != t.size()) throw std::runtime_error("json: trailing text");
    return r;
  }
  const J *find(const char *k) const {
    for (auto &x : o) if (x.first == k) { x.second.used = true; return &x.second; }
    return nullptr;
  }
  bool has(const char *k) const { return find(k) != nullptr; }
  const J &at(const char *k) const { static const J empty = [] { J e; e.type = OBJ; return e; }();
    auto *x = find(k); return x && x->type != NUL ? *x : empty; }
  double num(const char *k, double d) const {
    auto *x = find(k); if (!x || x->type == NUL) return d;
    if (x->type != NUM && x->type != BOOL) throw std::runtime_error(std::string("json: number expected: ") + k);
    return x->n;
  }
  std::string str(const char *k, const char *d) const {
    auto *x = find(k); if (!x) return d;
    if (x->type != STR) throw std::runtime_error(std::string("json: string expected: ") + k);
    return x->s;
  }
  // Scalar broadcasts to all entries; array must have exactly n.
  void vec(const char *k, double *v, int n_) const {
    auto *x = find(k); if (!x || x->type == NUL) return;
    if (x->type == NUM) { for (int i = 0; i < n_; ++i) v[i] = x->n; return; }
    if (x->type != ARR || (int)x->a.size() != n_) throw std::runtime_error(std::string("json: vector length: ") + k);
    for (int i = 0; i < n_; ++i) v[i] = x->a[i].n;
  }
  const std::vector<J> &arr(const char *k) const {
    static const std::vector<J> none; auto *x = find(k);
    if (!x) return none;
    if (x->type != ARR) throw std::runtime_error(std::string("json: array expected: ") + k);
    return x->a;
  }
  void unused(const std::string &path, std::string &out) const {
    for (auto &x : o) {
      if (!x.second.used) out += " " + path + x.first;
      else x.second.unused(path + x.first + ".", out);
    }
    for (auto &x : a) x.unused(path, out);
  }
 private:
  static void ws(const std::string &t, size_t &p) { while (p < t.size() && std::isspace((unsigned char)t[p])) ++p; }
  static std::string qs(const std::string &t, size_t &p) {
    std::string r; ++p;
    while (p < t.size() && t[p] != '"') {
      if (t[p] == '\\') { ++p; if (p >= t.size()) break; char c = t[p++];
        r += c == 'n' ? '\n' : c == 't' ? '\t' : c; }
      else r += t[p++];
    }
    if (p >= t.size()) throw std::runtime_error("json: open string");
    ++p; return r;
  }
  static J val(const std::string &t, size_t &p) {
    ws(t, p); J r; if (p >= t.size()) throw std::runtime_error("json: end of text");
    char c = t[p];
    if (c == '{') { r.type = OBJ; ++p; ws(t, p); if (t[p] == '}') { ++p; return r; }
      for (;;) { ws(t, p); if (t[p] != '"') throw std::runtime_error("json: key");
        std::string k = qs(t, p); ws(t, p); if (t[p++] != ':') throw std::runtime_error("json: colon");
        for (auto &x : r.o) if (x.first == k) throw std::runtime_error("json: repeated key " + k);
        r.o.emplace_back(k, val(t, p)); ws(t, p);
        if (t[p] == ',') { ++p; continue; } if (t[p] == '}') { ++p; return r; }
        throw std::runtime_error("json: object"); } }
    if (c == '[') { r.type = ARR; ++p; ws(t, p); if (t[p] == ']') { ++p; return r; }
      for (;;) { r.a.push_back(val(t, p)); ws(t, p);
        if (t[p] == ',') { ++p; continue; } if (t[p] == ']') { ++p; return r; }
        throw std::runtime_error("json: array"); } }
    if (c == '"') { r.type = STR; r.s = qs(t, p); return r; }
    if (!t.compare(p, 4, "true")) { p += 4; r.type = BOOL; r.n = 1; return r; }
    if (!t.compare(p, 5, "false")) { p += 5; r.type = BOOL; return r; }
    if (!t.compare(p, 4, "null")) { p += 4; return r; }
    char *e; r.n = std::strtod(t.c_str() + p, &e);
    if (e == t.c_str() + p || !std::isfinite(r.n)) throw std::runtime_error("json: value");
    r.type = NUM; p = e - t.c_str(); return r;
  }
};
