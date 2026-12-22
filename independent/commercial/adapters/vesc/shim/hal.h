/* SPDX-License-Identifier: GPL-3.0-or-later
 * Host stand-in for the ChibiOS HAL. The STM32 register map is the VENDOR's own
 * CMSIS stm32f4xx.h; port.c maps ordinary memory at those addresses. */
#ifndef HAL_H
#define HAL_H
#define _HAL_H_
#include "ch.h"
#include "stm32f4xx.h"

typedef GPIO_TypeDef stm32_gpio_t;
typedef stm32_gpio_t *ioportid_t;
typedef uint32_t iomode_t;
#define PAL_LOW 0U
#define PAL_HIGH 1U
/* values from ChibiOS_3.0.5/os/hal/ports/STM32/LLD/GPIOv2/pal_lld.h:47-133 */
#define PAL_STM32_MODE_INPUT (0U << 0U)
#define PAL_STM32_MODE_OUTPUT (1U << 0U)
#define PAL_STM32_MODE_ALTERNATE (2U << 0U)
#define PAL_STM32_MODE_ANALOG (3U << 0U)
#define PAL_STM32_OTYPE_PUSHPULL (0U << 2U)
#define PAL_STM32_OTYPE_OPENDRAIN (1U << 2U)
#define PAL_STM32_OSPEED_LOWEST (0U << 3U)
#define PAL_STM32_OSPEED_MID (1U << 3U)
#define PAL_STM32_OSPEED_MID1 (1U << 3U)
#define PAL_STM32_OSPEED_MID2 (2U << 3U)
#define PAL_STM32_OSPEED_HIGHEST (3U << 3U)
#define PAL_STM32_PUDR_FLOATING (0U << 5U)
#define PAL_STM32_PUDR_PULLUP (1U << 5U)
#define PAL_STM32_PUDR_PULLDOWN (2U << 5U)
#define PAL_STM32_ALTERNATE(n) ((n) << 7U)
#define PAL_MODE_ALTERNATE(n) (PAL_STM32_MODE_ALTERNATE | PAL_STM32_ALTERNATE(n))
#define PAL_MODE_INPUT PAL_STM32_MODE_INPUT
#define PAL_MODE_INPUT_PULLUP (PAL_STM32_MODE_INPUT | PAL_STM32_PUDR_PULLUP)
#define PAL_MODE_INPUT_PULLDOWN (PAL_STM32_MODE_INPUT | PAL_STM32_PUDR_PULLDOWN)
#define PAL_MODE_INPUT_ANALOG PAL_STM32_MODE_ANALOG
#define PAL_MODE_OUTPUT_PUSHPULL (PAL_STM32_MODE_OUTPUT | PAL_STM32_OTYPE_PUSHPULL)
#define PAL_MODE_OUTPUT_OPENDRAIN (PAL_STM32_MODE_OUTPUT | PAL_STM32_OTYPE_OPENDRAIN)
void vesc_pad_mode(void *port, int pad, uint32_t mode);
void vesc_pad_write(void *port, int pad, int v);
int vesc_pad_read(void *port, int pad);
#define palSetPadMode(p, n, m) vesc_pad_mode((void *)(p), (n), (m))
#define palSetPad(p, n) vesc_pad_write((void *)(p), (n), 1)
#define palClearPad(p, n) vesc_pad_write((void *)(p), (n), 0)
#define palWritePad(p, n, v) vesc_pad_write((void *)(p), (n), (v))
#define palTogglePad(p, n) vesc_pad_write((void *)(p), (n), !vesc_pad_read((void *)(p), (n)))
#define palReadPad(p, n) vesc_pad_read((void *)(p), (n))

typedef uint32_t ioportmask_t;
#define PAL_GROUP_MASK(w) ((ioportmask_t)(1U << (w)) - 1U)
#define palWriteGroup(p, m, o, b) do { for (int i_ = 0; i_ < 16; i_++) if (((m) >> i_) & 1U) \
  vesc_pad_write((void *)(p), (o) + i_, ((b) >> i_) & 1U); } while (0)
typedef struct SPIDriver SPIDriver;
typedef void (*spicallback_t)(SPIDriver *);
typedef struct { spicallback_t end_cb; ioportid_t ssport; uint16_t sspad; uint16_t cr1; } SPIConfig;
typedef enum { SPI_UNINIT, SPI_STOP, SPI_READY, SPI_ACTIVE, SPI_COMPLETE } spistate_t;
struct SPIDriver { spistate_t state; const SPIConfig *config; SPI_TypeDef *spi; void *app_arg; void (*err_cb)(SPIDriver *); };
extern SPIDriver SPID1, SPID2, SPID3;
void spiStart(SPIDriver *d, const SPIConfig *c);
void spiStop(SPIDriver *d);
void spiSelect(SPIDriver *d);
void spiUnselect(SPIDriver *d);
#define spiSelectI(d) spiSelect(d)
#define spiUnselectI(d) spiUnselect(d)
void spiExchange(SPIDriver *d, size_t n, const void *tx, void *rx);
#define spiStartExchangeI(d, n, t, r) spiExchange(d, n, t, r)
void spiStartReceiveI(SPIDriver *d, size_t n, void *rx);
uint16_t spiPolledExchange(SPIDriver *d, uint16_t frame);

typedef enum { I2C_UNINIT, I2C_STOP, I2C_READY } i2cstate_t;
typedef enum { OPMODE_I2C = 1 } i2copmode_t;
typedef enum { STD_DUTY_CYCLE = 1, FAST_DUTY_CYCLE_2 = 2 } i2cdutycycle_t;
typedef struct { i2copmode_t op_mode; uint32_t clock_speed; i2cdutycycle_t duty_cycle; } I2CConfig;
typedef struct { i2cstate_t state; } I2CDriver;
extern I2CDriver I2CD1, I2CD2;
#define i2cAcquireBus(d) ((void)(d))
#define i2cReleaseBus(d) ((void)(d))
#define i2cStart(d, c) ((void)(c), (d)->state = I2C_READY)
#define i2cStop(d) ((d)->state = I2C_STOP)

typedef struct ICUDriver ICUDriver;
typedef uint32_t icucnt_t;
typedef void (*icucallback_t)(ICUDriver *);
typedef enum { ICU_INPUT_ACTIVE_HIGH, ICU_INPUT_ACTIVE_LOW } icumode_t;
typedef enum { ICU_CHANNEL_1, ICU_CHANNEL_2 } icuchannel_t;
typedef struct { icumode_t mode; uint32_t frequency; icucallback_t width_cb, period_cb, overflow_cb;
  icuchannel_t channel; uint32_t dier; } ICUConfig;
typedef enum { ICU_UNINIT, ICU_STOP, ICU_READY, ICU_WAITING, ICU_ACTIVE } icustate_t;
struct ICUDriver { const ICUConfig *config; icustate_t state; };
extern ICUDriver ICUD3, ICUD4;
#define icuStart(d, c) ((d)->config = (c))
#define icuStop(d) ((void)(d))
#define icuStartCapture(d) ((void)(d))
#define icuStopCapture(d) ((void)(d))
#define icuEnableNotifications(d) ((void)(d))
#define icuGetWidthX(d) ((void)(d), 0U)
#define icuGetPeriodX(d) ((void)(d), 0U)

typedef struct { uint32_t EID, SID; uint8_t DLC, RTR, IDE; uint8_t data8[8]; } CANTxFrame, CANRxFrame;
typedef struct { int d; } CANDriver, UARTDriver, USBDriver, SerialUSBDriver;
typedef struct { uint32_t speed; uint16_t cr1, cr2, cr3; } SerialConfig;
typedef struct { const SerialConfig *config; USART_TypeDef *usart; } SerialDriver;
extern SerialDriver SD1, SD2, SD3, SD4, SD5, SD6;
#define sdStart(d, c) ((d)->config = (c))
#define sdStop(d) ((void)(d))
#define sdGetTimeout(d, t) ((void)(d), (msg_t)MSG_TIMEOUT)

typedef void (*stm32_dmaisr_t)(void *p, uint32_t flags);
typedef struct { int id; } stm32_dma_stream_t;
#define STM32_DMA_STREAM_ID(dma, stream) ((((dma) - 1) * 8) + (stream))
extern stm32_dma_stream_t vesc_dma_streams[16];
#define STM32_DMA_STREAM(id) (&vesc_dma_streams[id])
bool dmaStreamAllocate(const stm32_dma_stream_t *s, uint32_t prio, stm32_dmaisr_t f, void *p);
void dmaStreamRelease(const stm32_dma_stream_t *s);
#define nvicEnableVector(n, p) ((void)(n))
#define nvicDisableVector(n) ((void)(n))
#endif
