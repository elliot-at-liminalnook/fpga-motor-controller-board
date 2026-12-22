/* Host stand-in for ChibiOS types (types only, no kernel). */
#ifndef CH_SHIM_H
#define CH_SHIM_H
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
typedef uint32_t systime_t; typedef uint64_t stkalign_t; typedef struct { int x; } mutex_t;
typedef struct { int x; } thread_t; typedef struct { int x; } virtual_timer_t;
#define __NOP()
#endif
