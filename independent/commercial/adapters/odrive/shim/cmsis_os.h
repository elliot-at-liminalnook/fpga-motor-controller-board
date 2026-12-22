/* Own replacement for the vendor FreeRTOS wrapper. SPDX-License-Identifier: MIT
 * Threads become coroutines in shim_rtos.cpp; time advances only in step(). */
#ifndef SHIM_CMSIS_OS_H
#define SHIM_CMSIS_OS_H
#include <stdint.h>
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef uint32_t StackType_t;
typedef enum { osPriorityIdle=-3, osPriorityLow=-2, osPriorityBelowNormal=-1, osPriorityNormal=0,
  osPriorityAboveNormal=1, osPriorityHigh=2, osPriorityRealtime=3, osPriorityError=0x84 } osPriority;
typedef enum { osOK=0, osEventSignal=8, osEventMessage=0x10, osEventTimeout=0x40, osErrorOS=0xFF } osStatus;
typedef void (*os_pthread)(void*);
typedef struct { const char* name; os_pthread pthread; osPriority tpriority; uint32_t instances, stacksize; } osThreadDef_t;
typedef struct shim_thread* osThreadId;
typedef struct shim_sem* osSemaphoreId;
typedef struct shim_queue* osMessageQId;
typedef struct { int x; } osSemaphoreDef_t;
typedef struct { uint32_t n; } osMessageQDef_t;
typedef struct { osStatus status; union { uint32_t v; void* p; int32_t signals; } value; } osEvent;
typedef void* xTaskHandle;
#define portCHAR char
#define osWaitForever 0xFFFFFFFFu
#define osKernelSysTickFrequency 1000u
#define configTOTAL_HEAP_SIZE 1024
#define osThreadDef(name, thread, priority, inst, stack) const osThreadDef_t os_thread_def_##name = {#name, (thread), (priority), (inst), (stack)}
#define osThread(name) &os_thread_def_##name
#define osSemaphoreDef(name) const osSemaphoreDef_t os_semaphore_def_##name = {0}
#define osSemaphore(name) &os_semaphore_def_##name
#define osMessageQDef(name, n, type) const osMessageQDef_t os_messageQ_def_##name = {(n)}
#define osMessageQ(name) &os_messageQ_def_##name
osThreadId osThreadCreate(const osThreadDef_t*, void*);
osPriority osThreadGetPriority(osThreadId);
osStatus osDelay(uint32_t ms);
osStatus osKernelStart(void);
uint32_t osKernelSysTick(void);
int32_t osSignalSet(osThreadId, int32_t);
osEvent osSignalWait(int32_t, uint32_t);
osSemaphoreId osSemaphoreCreate(const osSemaphoreDef_t*, int32_t);
int32_t osSemaphoreWait(osSemaphoreId, uint32_t);
osStatus osSemaphoreRelease(osSemaphoreId);
osMessageQId osMessageCreate(const osMessageQDef_t*, osThreadId);
osEvent osMessageGet(osMessageQId, uint32_t);
osStatus osMessagePut(osMessageQId, uint32_t, uint32_t);
void vTaskDelete(osThreadId);
uint32_t xTaskGetTickCount(void);
uint32_t xPortGetMinimumEverFreeHeapSize(void);
uint32_t uxTaskGetStackHighWaterMark(osThreadId);
#ifdef __cplusplus
}
#endif
#endif
