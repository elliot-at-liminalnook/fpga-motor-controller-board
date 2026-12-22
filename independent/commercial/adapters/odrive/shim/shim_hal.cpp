/* Board peripherals the vendor code talks to. SPDX-License-Identifier: MIT
 * STM32 register blocks are ordinary memory mapped at the chip's real addresses,
 * so the vendor timer, PWM and interrupt code writes the registers it always writes. */
#include <sys/mman.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include "odrive_main.h"
#include "freertos_vars.h"
#include "shim.hpp"
ShimState shim __attribute__((init_priority(101)));
uint32_t shim_primask = 0;
static void map_at(uintptr_t a, size_t n, int fill) {
  void* p = mmap((void*)a, n, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE, -1, 0);
  if (p != (void*)a) { fprintf(stderr, "odrive shim: cannot map 0x%lx\n", (unsigned long)a); abort(); }
  if (fill) memset(p, fill, n);
}
__attribute__((constructor(102))) static void map_chip() {
  map_at(0x40000000, 0x80000, 0); map_at(0x50000000, 0x61000, 0); map_at(0xE0000000, 0x100000, 0);
  map_at(0x1FFF0000, 0x10000, 0xff);           /* blank OTP: vendor falls back to its fake_otp */
}
uint64_t serial_number; char serial_number_str[13];
osThreadId usb_thread, uart_thread; const uint32_t stack_size_usb_thread = 0, stack_size_uart_thread = 0;
USBStats_t usb_stats_; I2CStats_t i2c_stats_;
USBD_HandleTypeDef hUsbDeviceFS; I2C_HandleTypeDef hi2c1; PCD_HandleTypeDef hpcd_USB_OTG_FS;
UART_HandleTypeDef huart4, huart2; SPI_HandleTypeDef hspi3; CAN_HandleTypeDef hcan1;
static DMA_HandleTypeDef spi_tx, spi_rx;
const uint32_t stack_size_default_task = 2048; osThreadId defaultTaskHandle;
uint32_t SystemCoreClock = 168000000;
/* fibre endpoints (USB/UART object tree) are not built: no mapping is ever valid */
namespace fibre { bool is_endpoint_ref_valid(endpoint_ref_t) { return false; } bool set_endpoint_from_float(endpoint_ref_t, float) { return false; } }
void uart_poll(void) { shim_mid_cycle(); }
void init_communication(void) { odrv.can_.start_server(&hcan1); }
void delay_us(uint32_t) {}
uint32_t micros(void) { return shim.ms * 1000; }
struct CanMsg { uint32_t id; uint8_t d[8], n; }; static std::deque<CanMsg> canq;
bool shim_can_push(uint32_t id, const uint8_t* d, uint8_t n) {
  CanMsg m{id, {}, n}; memcpy(m.d, d, n); canq.push_back(m); if (sem_can) osSemaphoreRelease(sem_can); return true;
}
extern "C" {
extern const unsigned char fw_version_major_ = 0, fw_version_minor_ = 5, fw_version_revision_ = 6, fw_version_unreleased_ = 1;
char _estack;
void SystemClock_Config(void) {}
uint32_t HAL_RCC_GetPCLK1Freq(void) { return 42000000; } uint32_t HAL_RCC_GetPCLK2Freq(void) { return 84000000; }
HAL_StatusTypeDef HAL_Init(void) { return HAL_OK; }
uint32_t HAL_GetTick(void) { return shim.ms; }
void HAL_NVIC_SetPriority(IRQn_Type, uint32_t, uint32_t) {} void HAL_NVIC_EnableIRQ(IRQn_Type) {} void HAL_NVIC_DisableIRQ(IRQn_Type) {}
void _Error_Handler(char* f, int l) { fprintf(stderr, "odrive shim: vendor Error_Handler %s:%d\n", f, l); abort(); }
void MX_GPIO_Init(void) { shim_user_config(); nFAULT_GPIO_Port->IDR |= nFAULT_Pin; } void MX_DMA_Init(void) {} void MX_SPI3_Init(void) { hspi3.hdmatx = &spi_tx; hspi3.hdmarx = &spi_rx; hspi3.Instance = SPI3; spi_tx.State = spi_rx.State = HAL_DMA_STATE_READY; }
void MX_UART4_Init(void) {} void MX_USART2_UART_Init(void) {} void MX_I2C1_Init(uint8_t) {} void MX_USB_DEVICE_Init(void) {}
void HAL_I2C_EV_IRQHandler(I2C_HandleTypeDef*) {} void HAL_I2C_ER_IRQHandler(I2C_HandleTypeDef*) {} void HAL_PCD_IRQHandler(PCD_HandleTypeDef*) {}
void HAL_GPIO_Init(GPIO_TypeDef*, GPIO_InitTypeDef*) {} void HAL_GPIO_DeInit(GPIO_TypeDef*, uint32_t) {}
void HAL_GPIO_WritePin(GPIO_TypeDef* p, uint16_t m, GPIO_PinState s) { if (s) p->ODR |= m; else p->ODR &= ~(uint32_t)m; }
/* ADC set-up writes nothing the control path reads; conversions are loaded by adapter.cpp */
HAL_StatusTypeDef HAL_ADC_Init(ADC_HandleTypeDef*) { return HAL_OK; }
HAL_StatusTypeDef HAL_ADC_ConfigChannel(ADC_HandleTypeDef*, ADC_ChannelConfTypeDef*) { return HAL_OK; }
HAL_StatusTypeDef HAL_ADCEx_InjectedConfigChannel(ADC_HandleTypeDef*, ADC_InjectionConfTypeDef*) { return HAL_OK; }
HAL_StatusTypeDef HAL_ADC_Start_DMA(ADC_HandleTypeDef*, uint32_t*, uint32_t) { return HAL_OK; }
HAL_StatusTypeDef HAL_DMA_Init(DMA_HandleTypeDef*) { return HAL_OK; } HAL_StatusTypeDef HAL_DMA_DeInit(DMA_HandleTypeDef*) { return HAL_OK; }
HAL_StatusTypeDef HAL_DMA_Start_IT(DMA_HandleTypeDef*, uint32_t, uint32_t, uint32_t) { return HAL_OK; }
HAL_StatusTypeDef HAL_DMA_Abort_IT(DMA_HandleTypeDef*) { return HAL_OK; } HAL_StatusTypeDef HAL_DMA_Abort(DMA_HandleTypeDef*) { return HAL_OK; }
/* SPI: two DRV8301 gate drivers and one AMS-style 14-bit encoder share SPI3 */
HAL_StatusTypeDef HAL_SPI_Init(SPI_HandleTypeDef*) { return HAL_OK; } HAL_StatusTypeDef HAL_SPI_DeInit(SPI_HandleTypeDef*) { return HAL_OK; }
static uint16_t spi_word(uint16_t tx) {
  for (int k = 0; k < 2; ++k) { uint16_t pin = k ? M1_nCS_Pin : M0_nCS_Pin; if (GPIOC->ODR & pin) continue;
    uint16_t reply = shim.drv_regs[k][shim.drv_addr[k] & 3], a = (tx >> 11) & 0xf;   /* reply belongs to the previous frame */
    if (!(tx & 0x8000) && (a == 2 || a == 3)) shim.drv_regs[k][a] = tx & 0x7ff;
    shim.drv_addr[k] = a; return reply; }
  if (!shim.enc_ok) return 0xffff;                               /* line stuck high: error flag bit reads 1 */
  uint16_t v = shim.enc14 & 0x3fff; return (uint16_t)(v | (__builtin_parity(v) << 15));
}
static HAL_StatusTypeDef spi_go(SPI_HandleTypeDef* h, uint8_t* tx, uint8_t* rx, uint16_t n) {
  for (int i = 0; i < n; ++i) { uint16_t t = 0, r; if (tx) memcpy(&t, tx + 2 * i, 2); r = spi_word(t); if (rx) memcpy(rx + 2 * i, &r, 2); }
  HAL_SPI_TxRxCpltCallback(h); return HAL_OK;
}
HAL_StatusTypeDef HAL_SPI_TransmitReceive_DMA(SPI_HandleTypeDef* h, uint8_t* t, uint8_t* r, uint16_t n) { return spi_go(h, t, r, n); }
HAL_StatusTypeDef HAL_SPI_Transmit_DMA(SPI_HandleTypeDef* h, uint8_t* t, uint16_t n) { return spi_go(h, t, nullptr, n); }
HAL_StatusTypeDef HAL_SPI_Receive_DMA(SPI_HandleTypeDef* h, uint8_t* r, uint16_t n) { return spi_go(h, nullptr, r, n); }
/* CAN: the vendor server thread and protocol decoder are real; the bus is a queue */
HAL_StatusTypeDef HAL_CAN_Init(CAN_HandleTypeDef*) { return HAL_OK; } HAL_StatusTypeDef HAL_CAN_Start(CAN_HandleTypeDef*) { return HAL_OK; }
HAL_StatusTypeDef HAL_CAN_Stop(CAN_HandleTypeDef*) { return HAL_OK; } HAL_StatusTypeDef HAL_CAN_ResetError(CAN_HandleTypeDef*) { return HAL_OK; }
uint32_t HAL_CAN_GetError(CAN_HandleTypeDef*) { return HAL_CAN_ERROR_NONE; }
HAL_StatusTypeDef HAL_CAN_ActivateNotification(CAN_HandleTypeDef*, uint32_t) { return HAL_OK; } HAL_StatusTypeDef HAL_CAN_DeactivateNotification(CAN_HandleTypeDef*, uint32_t) { return HAL_OK; }
HAL_StatusTypeDef HAL_CAN_ConfigFilter(CAN_HandleTypeDef*, CAN_FilterTypeDef*) { return HAL_OK; }
uint32_t HAL_CAN_GetTxMailboxesFreeLevel(CAN_HandleTypeDef*) { return 3; } uint32_t HAL_CAN_IsTxMessagePending(CAN_HandleTypeDef*, uint32_t) { return 0; }
HAL_StatusTypeDef HAL_CAN_AddTxMessage(CAN_HandleTypeDef*, CAN_TxHeaderTypeDef*, uint8_t*, uint32_t*) { return HAL_OK; }
uint32_t HAL_CAN_GetRxFifoFillLevel(CAN_HandleTypeDef*, uint32_t f) { return f == CAN_RX_FIFO0 ? canq.size() : 0; }
HAL_StatusTypeDef HAL_CAN_GetRxMessage(CAN_HandleTypeDef*, uint32_t, CAN_RxHeaderTypeDef* h, uint8_t* d) {
  if (canq.empty()) return HAL_ERROR; CanMsg m = canq.front(); canq.pop_front(); memset(h, 0, sizeof *h);
  h->StdId = m.id; h->IDE = CAN_ID_STD; h->RTR = CAN_RTR_DATA; h->DLC = m.n; h->FilterMatchIndex = (m.id >> 5) & 1; memcpy(d, m.d, 8); return HAL_OK;
}
/* configuration flash: always blank, writes discarded */
int NVM_init(void) { return 0; } int NVM_erase(void) { return 0; } size_t NVM_get_max_read_length(void) { return 0; } size_t NVM_get_max_write_length(void) { return 0; }
int NVM_read(size_t, uint8_t*, size_t) { return -1; } int NVM_start_write(size_t) { return -1; } int NVM_write(size_t, uint8_t*, size_t) { return -1; } int NVM_commit(void) { return -1; }
}
