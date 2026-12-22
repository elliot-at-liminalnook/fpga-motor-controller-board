#ifndef STM_SHIM_H
#define STM_SHIM_H
#include <stdint.h>
typedef struct { uint32_t CNT; } TIM_TypeDef;
extern TIM_TypeDef tim5_shim;
#define TIM5 (&tim5_shim)
#endif
