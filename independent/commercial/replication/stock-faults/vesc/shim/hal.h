#ifndef HAL_SHIM_H
#define HAL_SHIM_H
#include "ch.h"
#include "stm32f4xx_conf.h"
typedef struct { int x; } stm32_gpio_t; typedef stm32_gpio_t* ioportid_t;
typedef struct { int x; } SPIDriver; typedef struct { int x; } SPIConfig;
typedef struct { int x; } SerialDriver; typedef struct { int x; } SerialConfig;
#endif
