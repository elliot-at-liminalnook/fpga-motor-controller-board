/* Smallest Arduino stand-in the library's control sources need. Printing does nothing. SPDX-License-Identifier: MIT */
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <new>
typedef uint8_t byte; typedef uint16_t word; using std::max; using std::min;
#define HIGH 1
#define LOW 0
#define PROGMEM
#undef abs
#define abs(x) ((x) > 0 ? (x) : -(x))   /* as the Arduino core defines it */
unsigned long micros(); void delay(unsigned long); void delayMicroseconds(unsigned int);
class __FlashStringHelper; class StringSumHelper {}; 
#define F(s) (reinterpret_cast<const __FlashStringHelper*>(s))
struct Print { template <class... T> void print(T...) {} template <class... T> void println(T...) {} }; extern Print Serial;
