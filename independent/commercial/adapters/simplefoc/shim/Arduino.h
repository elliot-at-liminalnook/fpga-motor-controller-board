/* Minimal Arduino core for a PC build of Arduino-FOC. SPDX-License-Identifier: MIT
 * Time is simulated: delay(), micros() and SPI transfers advance the sketch's own clock (adapter.cpp). */
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <string>
typedef uint8_t byte; typedef uint16_t word;
using std::abs; using std::max; using std::min;
#define HIGH 1
#define LOW 0
#define OUTPUT 1
#define INPUT 0
#define MSBFIRST 1
#define PROGMEM
unsigned long micros(); void delay(unsigned long ms); void delayMicroseconds(unsigned int us);
inline void pinMode(int, int) {}
inline void digitalWrite(int, int) {}
class __FlashStringHelper;
#define F(s) (reinterpret_cast<const __FlashStringHelper*>(s))
typedef std::string String; typedef std::string StringSumHelper;
struct Print {                    /* everything printed is kept, so a test can read the library's messages */
  std::string log;
  void add(const std::string& s) { if (log.size() < 16384) log += s; }
  void print(const char* s) { add(s); } void print(const __FlashStringHelper* s) { add(reinterpret_cast<const char*>(s)); }
  void print(const std::string& s) { add(s); } void print(char c) { add(std::string(1, c)); }
  void print(int v) { add(std::to_string(v)); } void print(long v) { add(std::to_string(v)); } void print(unsigned v) { add(std::to_string(v)); }
  void print(double v, int = 2) { add(std::to_string(v)); }          /* more digits than the real 2-decimal print */
  void println() { add("\n"); } template <class T> void println(T v) { print(v); println(); }
};
extern Print Serial;
