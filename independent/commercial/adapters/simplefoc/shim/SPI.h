/* SPI bus with one 14-bit AMS-style magnetic encoder. SPDX-License-Identifier: MIT */
#pragma once
#include "Arduino.h"
#define SPI_MODE0 0
#define SPI_MODE1 1
#define SPI_MODE2 2
#define SPI_MODE3 3
struct SPISettings { long hz = 1000000; SPISettings() {} SPISettings(long h, int, int) : hz(h) {} };
struct SPIClass { SPISettings s; void begin() {} void end() {} void beginTransaction(SPISettings x) { s = x; } void endTransaction() {} uint16_t transfer16(uint16_t v); };
extern SPIClass SPI;
